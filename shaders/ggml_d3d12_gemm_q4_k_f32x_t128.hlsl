// 128-thread variant of ggml_d3d12_gemm_q4_k_f32x.hlsl, same logical
// kernel with every thread mapping DERIVED from NUM_THREADS instead of
// hardcoded for 256. Registered only at NUM_THREADS=128 (see
// scripts/compile-gpugemv-fxc.ps1); the shipping 256-thread blob is
// untouched. At 128: thread grid 16x8, each thread owns 8 rows x 4
// cols (acc[8][4]); loaders: 2 threads/W-row x 16 k-values, 2
// threads/X-col x 16 k-values. At 256 the same derivations reproduce
// the shipping maps exactly (grid 16x16, 4 rows/thread, 4 threads per
// W row / X col, 8 k-values per loader thread).
//
// Root constants b0 (8 dwords), identical to shipping:
//   c[0]=n (rows of W), c[1]=k_dim (multiple of 256), c[2]=ncols,
//   c[3]=w_row_bytes, c[4]=x_stride (BYTES, K*4), c[5]=y_stride (floats),
//   c[6]=nchunk=k_dim/256, c[7]=0.
// Dispatch(ceil(n/64), ceil(ncols/64), 1) -- IDENTICAL to shipping:
// the group tile stays 64x64, only the division among threads changes.
//
// LDS accounting (cs_5_1 limit 32,768 B): sW 64x33x4 + sX 64x33x4 =
// 16,896 B, slack 15,872 B -- same as shipping. WG/CU by LDS (64 KB/CU
// assumption of the shipping header): 3 for both variants. Resident:
// 128-variant 3 WG x 128 thr = 384 threads/CU (6 wave64s) vs shipping
// 768 threads/CU (12 wave64s). VGPR estimate (NOT measured locally):
// acc32 + fragments12 + 16-wide loader temps ~64-76 vs shipping
// acc16 + fragments8 ~44-52. Wave-tail rounds are IDENTICAL for both
// variants (ceil over 36 WG slots/CU-system): no tail gain is claimed;
// any win must come from issue mix (12 LDS loads/32 FMA = 0.375 vs
// shipping 8/16 = 0.5; barriers per FMA halved; X-loader instr/FMA
// halved) and must survive halved wave occupancy. The reverted 4x8@128
// experiment (d1f2ed2, acc32, group 64x64) is the pessimistic
// precedent: if occupancy was its killer, this arm loses and the
// selftest gatekeeper kills it without a prompt bench.
//
// Bit-exactness proof (per output): with THREADS_Y = NUM_THREADS/16
// and ROWS_PT = 64/THREADS_Y, thread (tx,ty) owns rows ty*ROWS_PT+ar
// (ar<ROWS_PT) and cols tx+16*ac (ac<4). (tx,ty,ar,ac)->(row,col) is
// a bijection onto the 64x64 tile for both 128 and 256, so every
// output has exactly one owner thread. That thread accumulates its
// outputs over K tiles k0 ascending and k ascending inside -- the
// identical FMA sequence as shipping. Loader assignment differs but
// the stored sW/sX values are pure functions of (row,k) resp.
// (col,k) (same dequant expressions as shipping), so each FMA sees
// bit-identical operands. No split-K, no reassociation, no FP16.
//
// K_TILE=32, LDS stride 33, q4_K sub-block indexing: same as shipping
// (sub=(k0%256)/32, chunk=sub>>1, quarter base by sub parity, scale
// index exactly sub). Bank pattern per load instruction is unchanged:
// sW reads broadcast over the 16 tx lanes to 4 distinct row banks;
// sX reads use the shipping interleave (tx + 16*lc) onto 16 banks.

#ifndef NUM_THREADS
#define NUM_THREADS 128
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
#define LDS_STRIDE 33u
#define THREADS_Y (NUM_THREADS / 16u)
#define ROWS_PT (64u / THREADS_Y)
#define W_TPR (NUM_THREADS / 64u)
#define W_KPT (32u / W_TPR)
#define X_TPC (NUM_THREADS / 64u)
#define X_KPT (32u / X_TPC)

groupshared float sW[TILE][LDS_STRIDE];
groupshared float sX[TILE][LDS_STRIDE];

int sb8(uint v, uint shift) {
    int x = int((v >> shift) & 0xffu);
    return x >= 128 ? x - 256 : x;
}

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

    float acc[ROWS_PT][4];
    [unroll]
    for (uint ai = 0; ai < ROWS_PT; ++ai) {
        [unroll]
        for (uint aj = 0; aj < 4u; ++aj)
            acc[ai][aj] = 0.0f;
    }

    for (uint k0 = 0u; k0 < k_dim; k0 += K_TILE) {
        const uint blk = k0 >> 8;                 // k0 / 256
        const uint sub = (k0 & 255u) >> 5;        // (k0 % 256) / 32, 0..7 = scale index
        const uint chunk = sub >> 1;              // 64-element chunk, 0..3
        const uint high = sub & 1u;               // low or high nibble half

        // --- W tile: W_KPT dequantized weights for this row/quarter half
        {
            const uint row_l = tid / W_TPR;       // 64 rows
            const uint klocal = (tid % W_TPR) * W_KPT;
            const uint row = min(row0 + row_l, n - 1u);
            const uint bb = row * w_row_bytes + blk * 144u;
            const uint4 hdr = W.Load4(bb);
            const float d = f16tof32(hdr.x & 0xffffu);
            const float dmin = f16tof32(hdr.x >> 16);
            uint sc, m;
            get_scale_min_k4_sub(sub, hdr, sc, m);
            const float d1 = d * (float)sc;
            const float m1 = dmin * (float)m;
            // Each qs byte holds LOW nibble of l and HIGH nibble of l+32.
            // sub indexes one 32-element half: bytes klocal..klocal+W_KPT-1.
            const uint qs_off = 16u + chunk * 32u + klocal;
            uint4 qv;
            qv.x = W.Load(bb + qs_off);
            qv.y = W.Load(bb + qs_off + 4u);
            qv.z = W.Load(bb + qs_off + 8u);
            qv.w = W.Load(bb + qs_off + 12u);
            [unroll]
            for (uint i = 0u; i < W_KPT; ++i) {
                const uint wd = i < 4u ? qv.x : i < 8u ? qv.y : i < 12u ? qv.z : qv.w;
                const uint nib = (wd >> ((i & 3u) * 8u + (high ? 4u : 0u))) & 0xFu;
                sW[row_l][klocal + i] = d1 * (float)nib - m1;
            }
        }

        // --- X tile: X_KPT raw F32 activations for this column/half ------
        {
            const uint col_l = tid / X_TPC;       // 64 columns
            const uint klocal = (tid % X_TPC) * X_KPT;
            const uint col = min(col0 + col_l, ncols - 1u);
            // k0 already contains sub*32, so do NOT add sub*32 again here.
            const uint xb = col * x_stride + (k0 + klocal) * 4u;
            [unroll]
            for (uint i = 0u; i < X_KPT; ++i)
                sX[col_l][klocal + i] = asfloat(X.Load(xb + i * 4u));
        }

        GroupMemoryBarrierWithGroupSync();

        // The lane's rows/columns are fixed for the whole K loop. Columns
        // are interleaved (tx + 16*lc) as in shipping (bank analysis in
        // the header applies unchanged at both thread counts).
        const uint wr0 = ty * ROWS_PT;
        const uint xc0 = tx;
        [unroll]
        for (uint k = 0u; k < K_TILE; ++k) {
            float wr[ROWS_PT];
            float xc[4];
            [unroll]
            for (uint lr = 0; lr < ROWS_PT; ++lr)
                wr[lr] = sW[wr0 + lr][k];
            [unroll]
            for (uint lc = 0; lc < 4u; ++lc)
                xc[lc] = sX[xc0 + 16u * lc][k];
            [unroll]
            for (uint ar = 0; ar < ROWS_PT; ++ar) {
                [unroll]
                for (uint ac = 0; ac < 4u; ++ac)
                    acc[ar][ac] += wr[ar] * xc[ac];
            }
        }
        GroupMemoryBarrierWithGroupSync();
    }

    [unroll]
    for (uint sr = 0; sr < ROWS_PT; ++sr) {
        [unroll]
        for (uint sc = 0; sc < 4u; ++sc) {
            const uint row = row0 + ty * ROWS_PT + sr;
            const uint col = col0 + tx + 16u * sc; // matches the interleaved read
            if (row < n && col < ncols)
                Y[col * y_stride + row] = acc[sr][sc];
        }
    }
}
