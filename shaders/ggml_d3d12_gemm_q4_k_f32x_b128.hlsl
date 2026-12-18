// Tiled Q4_K x F32 GEMM for prefill, transposed-LDS b128 variant
// (d3d12-gemm-b128.txt). Same contract as ggml_d3d12_gemm_q4_k_f32x.hlsl:
// 64x64 tile, 256 threads, tx = tid%16, ty = tid/16, 4x4 output sub-tile per
// thread, K_TILE=32, the same 8 root constants and the same
// Dispatch(ceil(n/64), ceil(ncols/64), 1), so swapping the PSO is the whole
// integration.
//
// Layout (r2-gemm-issue.md section 3, R1): the two LDS tiles are stored
// TRANSPOSED as float4[k][row_or_col/4], so one vertical float4 fragment per
// operand per k feeds the outer product: 2 ds_read_b128 + 16 FMA per k
// instead of 8 ds_read_b32 + 16 FMA. Bit-exact by construction: same
// dequantization, same owner per output, same k-ascending FMA order; only
// the LDS address and the column mapping change (contiguous tx*4+lc instead
// of interleaved tx+16*lc). The epilogue writes the contiguous columns.
//
// History: the plain R1 (per-row stores, reads issued just-in-time) was
// measured on the console and lost 13-21% in every shape (Q15). This variant
// is the R1b retest declared after the diagnosis (r15-dxil-diagnostico.md,
// r2 section 11.4) and addresses the two named causes:
//   1. the per-row stores 4-way conflicted (bank = row_l for the 4 threads
//      sharing a row) -> flat store assignment, linear idx = tid + r*256,
//      so a wave stores consecutive addresses (no conflict, two phases);
//   2. ds_read latency exposed by just-in-time reads -> one fragment is
//      prefetched into registers before the 16 FMAs of the current k
//      (PrefetchLocalRead), so the b128 latency overlaps compute.
// Cost of (1): each thread now reads all eight qs dwords of its row's
// 32-element chunk and consumes one byte of each (the shipping kernel reads
// two dwords and consumes all eight bytes). Whether FXC/driver emit the b128
// reads at all is decided by the DXBC listing in CI (r15 section 5), not by
// this file.
//
// LDS accounting (all groupshared declarations in this file):
//   sWt: float4[32][16] = 512 float4 x 16 B = 8,192 B
//   sXt: float4[32][16] = 512 float4 x 16 B = 8,192 B
//   TOTAL = 16,384 B (cs_5_1 limit 32,768 B; slack 50%)
// vs 16,896 B for the shipping kernel: 4 workgroups/CU by LDS if VGPR/thread
// <= 64, otherwise the same 3 as today.
//
// Bank math (32 banks x 4 B; ds_read_b128 phase groups are {0-3,20-23},
// {4-7,16-19}, {8-11,28-31}, {12-15,24-27}, ...):
//   read sWt[k][ty]: float offset = 64k + 4ty -> bank 4ty; a phase holds a
//     consecutive ty pair, banks 4ty and 4ty+4, disjoint.
//   read sXt[k][tx]: bank 4tx; a phase holds tx = t..t+7 -> 4tx covers
//     {0,4,...,28} exactly once.
//   flat store idx = tid + 256r: consecutive lanes -> consecutive banks.
// No padding is needed.
//
// q4_K sub-block index is sub = (k0 % 256)/32 (0..7): chunk = sub>>1 (NOT
// sub/4) and the quarter base is 0 for even sub, 2 for odd sub. The scale
// index is exactly `sub`.

#ifndef NUM_THREADS
#define NUM_THREADS 256
#endif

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
#define LDS_VEC (TILE / 4u) // float4 fragments per k-slab

// Transposed LDS: element (row, k) lives at float offset k*64 + row, i.e.
// sWt[k][row>>2] component (row&3). The compute phase reads one float4
// fragment per operand per k.
groupshared float4 sWt[K_TILE][LDS_VEC];
groupshared float4 sXt[K_TILE][LDS_VEC];

// Constant shifts only: fxc /O2 miscompiles this unpack when the byte index is
// a variable.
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

[numthreads(NUM_THREADS, 1, 1)]
void CSMain(uint tid : SV_GroupIndex, uint3 gid : SV_GroupID) {
    const uint tx = tid & 15u;
    const uint ty = tid >> 4;
    const uint row0 = gid.x * TILE;
    const uint col0 = gid.y * TILE;

    float acc[4][4];
    [unroll]
    for (uint ai = 0; ai < 4u; ++ai) {
        [unroll]
        for (uint aj = 0; aj < 4u; ++aj)
            acc[ai][aj] = 0.0f;
    }

    // Flat store assignment: linear idx over the 2048-float tile is
    // tid + 256r, so row = idx & 63 is r-invariant and k = idx >> 6 walks
    // lane_q + 4r (lane_q = tid >> 6, 0..3). Consecutive lanes therefore
    // store to consecutive banks.
    const uint lane_row = tid & 63u;
    const uint lane_q = tid >> 6u;

    for (uint k0 = 0u; k0 < k_dim; k0 += K_TILE) {
        const uint blk = k0 >> 8;                 // k0 / 256
        const uint sub = (k0 & 255u) >> 5;        // (k0 % 256) / 32, 0..7 = scale index
        const uint chunk = sub >> 1;              // 64-element chunk, 0..3
        const uint high = sub & 1u;               // low or high nibble half

        // --- W tile: 8 dequantized weights for this row/quarter half --------
        {
            const uint row = min(row0 + lane_row, n - 1u);
            const uint bb = row * w_row_bytes + blk * 144u;
            const uint4 hdr = W.Load4(bb);
            const float d = f16tof32(hdr.x & 0xffffu);
            const float dmin = f16tof32(hdr.x >> 16);
            uint sc, m;
            get_scale_min_k4_sub(sub, hdr, sc, m);
            const float d1 = d * (float)sc;
            const float m1 = dmin * (float)m;
            // Each qs byte holds LOW nibble of l and HIGH nibble of l+32.
            // sub indexes one 32-element half: bytes 0..31 of chunk.
            const uint qs = bb + 16u + chunk * 32u;
            [unroll]
            for (uint r = 0u; r < 8u; ++r) {
                const uint idx = tid + r * 256u;
                // k = lane_q + 4r: dword k>>2 == r, byte k&3 == lane_q.
                const uint wd = W.Load(qs + r * 4u);
                const uint nib = (wd >> (lane_q * 8u + (high ? 4u : 0u))) & 0xFu;
                sWt[idx >> 6][(idx & 63u) >> 2][idx & 3u] = d1 * (float)nib - m1;
            }
        }

        // --- X tile: 8 raw F32 activations for this column/quarter half -----
        {
            // k0 already contains sub*32, so do NOT add sub*32 again here.
            const uint col = min(col0 + lane_row, ncols - 1u);
            const uint xb = col * x_stride + k0 * 4u;
            [unroll]
            for (uint r = 0u; r < 8u; ++r) {
                const uint idx = tid + r * 256u;
                sXt[idx >> 6][(idx & 63u) >> 2][idx & 3u] =
                    asfloat(X.Load(xb + (lane_q + 4u * r) * 4u));
            }
        }

        GroupMemoryBarrierWithGroupSync();

        // Register pipeline: fragment(k+1) is loaded before step k's 16 FMAs,
        // so the ds_read latency overlaps compute instead of gating it. The
        // per-output FMA sequence over k is unchanged -> bit-exact.
        float4 wr_next = sWt[0][ty];
        float4 xc_next = sXt[0][tx];
        [unroll]
        for (uint k = 0u; k < K_TILE; ++k) {
            const float4 wr = wr_next;
            const float4 xc = xc_next;
            if (k + 1u < K_TILE) {
                wr_next = sWt[k + 1u][ty];
                xc_next = sXt[k + 1u][tx];
            }
            [unroll]
            for (uint ar = 0; ar < 4u; ++ar) {
                [unroll]
                for (uint ac = 0; ac < 4u; ++ac)
                    acc[ar][ac] += wr[ar] * xc[ac];
            }
        }
        GroupMemoryBarrierWithGroupSync();
    }

    [unroll]
    for (uint sr = 0; sr < 4u; ++sr) {
        [unroll]
        for (uint sc = 0; sc < 4u; ++sc) {
            const uint row = row0 + ty * 4u + sr;
            const uint col = col0 + tx * 4u + sc; // matches the contiguous read
            if (row < n && col < ncols)
                Y[col * y_stride + row] = acc[sr][sc];
        }
    }
}
