// Warp-tile Q4_K x F32 GEMM (DXC / SM 6.0, wave intrinsics) for prefill.
//
// EXPERIMENT, behind d3d12-gemm-wave.txt + d3d12-gemm-dxc.txt infra
// (patches-r11/0002). One warp (64 lanes) owns one 64x64 output tile;
// dispatch and root constants are IDENTICAL to the shipping FXC kernel
// (ggml_d3d12_gemm_q4_k_f32x.hlsl), so selection is a pure PSO swap.
// Lane grid 8x8 (laneRow=lane>>3, laneCol=lane&7); each lane accumulates
// an interleaved 8x8 fragment (rows laneRow+8*ar, cols laneCol+8*ac).
//
// No LDS, no barriers: per k, lane `lane` load-dequantizes row `lane`
// (W) and loads column `lane` (X); the other tiles' fragments arrive
// via WaveReadLaneAt broadcasts (sources are the owning lanes).
//
// Instruction counts per lane per tile-K (K_TILE=32), vs shipping
// per-thread counts from PerfGPU2 r2 (256 ds_read_b32 + ~90 load-phase
// instr / 512 FMA, total ~858, FMA fraction 59.6%):
//   groupshared:                    0 B  (shipping 16896 B), 0 barriers (2)
//   global loads:                   1xLoad4 W hdr + 8x dword W qs + 32x X
//   dequant ALU:                    ~12 + 32x~5 = ~170 (own row, full sub-block)
//   WaveReadLaneAt:                 16/k x 32 = 512
//   FMA:                            64/k x 32 = 2048
//   total ~2260 lane-instr for 2048 FMA (FMA fraction ~89% by count;
//   per workgroup tile-K: 64x2260 = 144640 vs shipping 256x858 = 219648,
//   i.e. -34% instructions, operand/FMA 0.25 vs 0.50). CAVEAT: GCN2
//   shuffle throughput (V_READLANE/ds_bpermute path) is not publicly
//   documented; if it costs more than ds_read, this loses. Accumulators
//   alone are 64 VGPRs (+qseg[8] + fragments): expect ~2 waves/SIMD.
//
// Numerics regime: k ASCENDING per output (tile-Ks sequential, k inside
// the tile ascending; identical dequant expression d1*nib-m1 copied
// from the shipping kernel), so no reassociation by construction. Not
// bit-exact vs FXC (different compiler contraction allowed); gate is
// the selftest rel_err <= kD3d12SelftestRelTol (1e-5).
//
// Gatekeeper (selftest, knob off vs on): shapes {3072,3072,64},
// {9216,3072,64}, {3072,9216,64}, {9216,3072,256}, {3072,9216,256}.
// Promote only if rel_err passes AND TFLOPS-equiv = 2*N*K*ncols/gpu_ms
// >= 1.0 on the FFN shapes (kernel target for 140 tok/s e2e prefill)
// AND packed_gbs >= 1.10x the shipping kernel on the same shapes.
//
// Root constants b0 (8 dwords), same as shipping fx_gemm path:
//   c[0]=n, c[1]=k_dim, c[2]=ncols, c[3]=w_row_bytes,
//   c[4]=x_stride BYTES, c[5]=y_stride floats, c[6]=nchunk (unused here:
//   blk derives from k0), c[7]=0. Dispatch(ceil(n/64), ceil(ncols/64), 1).

cbuffer Params : register(b0) {
    uint n;
    uint k_dim;
    uint ncols;
    uint w_row_bytes;
    uint x_stride;
    uint y_stride;
    uint nchunk;
    uint pad0;
};

ByteAddressBuffer W : register(t0);
RWByteAddressBuffer X : register(u1);
RWStructuredBuffer<float> Y : register(u0);

#define TILE 64u
#define K_TILE 32u

// Copied from ggml_d3d12_gemm_q4_k_f32x.hlsl (constant shifts only).
void get_scale_min_k4_sub(uint sub, uint4 hdr, out uint sc, out uint m) {
    const uint sc_word = (sub & 4u) != 0u
        ? ((hdr.w & 0x0F0F0F0Fu) | ((hdr.y >> 2) & 0x30303030u))
        : (hdr.y & 0x3F3F3F3Fu);
    const uint m_word = (sub & 4u) != 0u
        ? (((hdr.w >> 4) & 0x0F0F0F0Fu) | ((hdr.z >> 2) & 0x30303030u))
        : (hdr.z & 0x3F3F3F3Fu);
    const uint sc16 = (sub & 2u) != 0u ? (sc_word >> 16) : sc_word;
    const uint m16  = (sub & 2u) != 0u ? (m_word  >> 16) : m_word;
    sc = ((sub & 1u) != 0u ? (sc16 >> 8) : sc16) & 0xFFu;
    m  = ((sub & 1u) != 0u ? (m16  >> 8) : m16)  & 0xFFu;
}

[numthreads(64, 1, 1)]
void CSMain(uint tid : SV_GroupIndex, uint3 gid : SV_GroupID) {
    const uint lane = WaveGetLaneIndex();
    const uint laneRow = lane >> 3;  // 0..7
    const uint laneCol = lane & 7u;  // 0..7
    const uint row0 = gid.x * TILE;
    const uint col0 = gid.y * TILE;

    float acc[8][8];
    [unroll]
    for (uint ai = 0; ai < 8u; ++ai) {
        [unroll]
        for (uint aj = 0; aj < 8u; ++aj)
            acc[ai][aj] = 0.0f;
    }

    // This lane's own row (for W) and column (for X) inside the tile.
    // Clamped exactly like the shipping kernel; padded lanes only ever
    // feed stores that the epilogue guard drops.
    const uint rowW = min(row0 + lane, n - 1u);
    const uint colX = min(col0 + lane, ncols - 1u);

    for (uint k0 = 0u; k0 < k_dim; k0 += K_TILE) {
        const uint blk = k0 >> 8;                 // k0 / 256
        const uint sub = (k0 & 255u) >> 5;        // (k0 % 256) / 32, 0..7 = scale index
        const uint chunk = sub >> 1;              // 64-element chunk, 0..3
        const uint high = sub & 1u;               // low or high nibble half

        // Own row's header + the 32 qs bytes of this chunk half. Byte b
        // of the chunk holds the LOW nibble of element b and the HIGH
        // nibble of element b+32; this sub-block is the low half for
        // even sub, the high half for odd sub, so local k reads byte k.
        const uint bb = rowW * w_row_bytes + blk * 144u;
        const uint4 hdr = W.Load4(bb);
        const float d = f16tof32(hdr.x & 0xffffu);
        const float dmin = f16tof32(hdr.x >> 16);
        uint sc, m;
        get_scale_min_k4_sub(sub, hdr, sc, m);
        const float d1 = d * (float)sc;
        const float m1 = dmin * (float)m;
        const uint qs_base = bb + 16u + chunk * 32u;
        uint qseg[8];
        [unroll]
        for (uint i = 0u; i < 8u; ++i)
            qseg[i] = W.Load(qs_base + i * 4u);

        [unroll]
        for (uint k = 0u; k < K_TILE; ++k) {
            const uint wd = qseg[k >> 2];
            const uint nib = (wd >> ((k & 3u) * 8u + (high ? 4u : 0u))) & 0xFu;
            const float wval = d1 * (float)nib - m1;
            const float xval = asfloat(X.Load(colX * x_stride + (k0 + k) * 4u));

            float wr[8];
            float xc[8];
            [unroll]
            for (uint ar = 0; ar < 8u; ++ar)
                wr[ar] = WaveReadLaneAt(wval, laneRow * 8u + ar);
            [unroll]
            for (uint ac = 0; ac < 8u; ++ac)
                xc[ac] = WaveReadLaneAt(xval, laneCol * 8u + ac);
            [unroll]
            for (uint ar = 0; ar < 8u; ++ar) {
                [unroll]
                for (uint ac = 0; ac < 8u; ++ac)
                    acc[ar][ac] += wr[ar] * xc[ac];
            }
        }
    }

    [unroll]
    for (uint ar = 0; ar < 8u; ++ar) {
        [unroll]
        for (uint ac = 0; ac < 8u; ++ac) {
            const uint row = row0 + laneRow + 8u * ar;
            const uint col = col0 + laneCol + 8u * ac;
            if (row < n && col < ncols)
                Y[col * y_stride + row] = acc[ar][ac];
        }
    }
}
