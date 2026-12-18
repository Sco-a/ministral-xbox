// GQA decode FLASH_ATTN v2 (N == 1, F16 K/V + F32 Q/Out, dk == 128).
//
// One workgroup per (KV head, split): the RATIO = 4 query heads of the group
// share one K/V read, like the v1 GQA kernel, but the 32-KV chunk is organised
// as four stages (Q14):
//
//   S1  256 threads  K/V Load4 x2; 4 heads x 16 dims of dot product; V goes to
//                    LDS as four STS.128 with an XOR block swizzle.
//   S2  128 threads  (4 heads x 32 slots) sum the 8 QK partials, apply
//                    scale + mask, store pS.
//   S2b   4 threads  per-head running max and alpha (InterlockedMax instead
//                    under FA_V2_ATOMIC_MAX, which folds it into S3).
//   S3  128 threads  pW = exp(pS - m).
//   S4   64 threads  (one wave64) PV in float4: 2 heads x 4 dims, 8 accs, one
//                    LDS.128 + two LDS.32 per KV; the 4 l updates run beside.
//
// Dispatch(n_head_kv, splits, 1), 256 threads, with
// splits = clamp(ceil(n_kv / 256), 4, 16). The unnormalized O plus (m, l) go to
// the partial buffer bound as u0; the reduce shader combines the splits.
//
// b0: c[0]=n_kv c[1]=N c[2]=n_head c[3]=n_head_kv c[4]=dk=128 c[5]=scale
//     c[6]=q_nb1 c[7]=q_nb2 c[8]=k_nb1 c[9]=k_nb2 c[10]=v_nb1 c[11]=v_nb2
//     c[12]=mask_nb1 c[13]=has_mask c[14]=n_splits c[15]=flags
//
// cs_5_1 has no wave intrinsics (those are SM6), so the QK partials reduce
// through LDS and the softmax stages are explicit thread maps. The per-head max
// in S2b reads pS written by S2, hence its own barrier: 5 barriers per chunk by
// default, 4 under FA_V2_ATOMIC_MAX. Every chunk is masked explicitly, so a
// tail chunk never reads past kv_end: safe_kv clamps to n_kv - 1 like v1.
//
// Bit-exactness argument: for one output (head, dim) the QK sum, the max, the
// exp, the alpha rescale and the PV accumulation all run in the same order as
// v1 (chunks ascending, slots ascending inside a chunk, partials in sub order
// 0..7). The split boundaries coincide with v1 in the GQA regime (n_kv >= 1024
// makes both formulas ceil(n_kv / 256) capped at 16), so the partials are
// bit-identical and the shared reduce shader yields the same output. The
// console A/B proves it empirically (greedy 256 tokens byte-identical).

#ifndef NUM_THREADS
#define NUM_THREADS 256
#endif
#ifndef DIM
#define DIM 128
#endif
#if DIM != 128
#error flash_attn v2 is dk=128 only (4 GQA heads x 16 dims in registers)
#endif

cbuffer Params : register(b0) {
    uint n_kv;
    uint N;
    uint n_head;
    uint n_head_kv;
    uint dk;
    uint scale_bits;
    uint q_nb1;
    uint q_nb2;
    uint k_nb1;
    uint k_nb2;
    uint v_nb1;
    uint v_nb2;
    uint m_nb1;
    uint has_mask;
    uint kv_step_pad;
    uint flags;
};

ByteAddressBuffer Q : register(t1);
ByteAddressBuffer K : register(t2);
ByteAddressBuffer V : register(t3);
ByteAddressBuffer Mask : register(t4);
RWStructuredBuffer<float> Y : register(u0);

#define RATIO 4
#define KVS 32
#define DSUB (DIM / 8)
#define DPT 8
#define VBLK (DIM / 4)

// 22064 B (22080 B with the atomic max): qkLds 4608, vTile4 16384,
// pS/pW 1024, mh/alpha/lh 48. cs_5_1 allows 32768 B.
groupshared float qkLds[RATIO][KVS][DPT + 1];
groupshared float4 vTile4[KVS * VBLK];
groupshared float pS[RATIO][KVS];
groupshared float pW[RATIO][KVS];
groupshared float mh[RATIO];
groupshared float alpha[RATIO];
groupshared float lh[RATIO];
#ifdef FA_V2_ATOMIC_MAX
groupshared uint mhKey[RATIO];
#endif

float ldf16_byte(ByteAddressBuffer B, uint byte_off) {
    const uint w = B.Load(byte_off & ~3u);
    const uint h = (byte_off & 2u) != 0u ? (w >> 16) : (w & 0xffffu);
    return f16tof32(h);
}

float4 h2f4(uint2 u) {
    return float4(f16tof32(u.x & 0xffffu), f16tof32(u.x >> 16), f16tof32(u.y & 0xffffu),
                  f16tof32(u.y >> 16));
}

// V tile block index: the row is VBLK float4 blocks; XOR the low two block bits
// with bits 3-4 of the flat block index so an 8-lane phase hits 8 distinct bank
// groups (phys = b ^ ((b >> 3) & 3)).
uint v_block(uint slot, uint blk) {
    const uint b = slot * VBLK + blk;
    return b ^ ((b >> 3) & 3u);
}

#ifdef FA_V2_ATOMIC_MAX
// Monotonic uint key for a float, for InterlockedMax (an unsigned max).
uint f32_key(float x) {
    const uint b = asuint(x);
    return (b & 0x80000000u) ? ~b : (b | 0x80000000u);
}
float key_f32(uint k) {
    return asfloat((k & 0x80000000u) ? (k & 0x7fffffffu) : ~k);
}
#endif

[numthreads(NUM_THREADS, 1, 1)]
void CSMain(uint tid : SV_GroupIndex, uint3 gid : SV_GroupID) {
    const uint kv_head = gid.x;
    const uint split = gid.y;
    const uint splits = max(1u, kv_step_pad);
    const uint chunk = (n_kv + splits - 1u) / splits;
    const uint kv_begin = split * chunk;
    const uint kv_end = min(n_kv, kv_begin + chunk);
    const float scale = asfloat(scale_bits);
    const uint qh0 = kv_head * RATIO;

    const uint slot = tid >> 3;
    const uint sub = tid & 7u;
    const uint d0 = sub * DSUB;

    // Q of the 4 GQA heads: 4 x 16 F32 in registers for the whole kernel.
    float q0[DSUB], q1[DSUB], q2[DSUB], q3[DSUB];
    [unroll]
    for (uint i = 0u; i < DSUB; ++i) {
        const uint qo = (d0 + i) * 4u;
        q0[i] = asfloat(Q.Load((qh0 + 0u) * q_nb2 + qo));
        q1[i] = asfloat(Q.Load((qh0 + 1u) * q_nb2 + qo));
        q2[i] = asfloat(Q.Load((qh0 + 2u) * q_nb2 + qo));
        q3[i] = asfloat(Q.Load((qh0 + 3u) * q_nb2 + qo));
    }

    // S4 accumulators: thread t < 64 owns 4 dims of the head pair t >> 5.
    float a0 = 0.0f, a1 = 0.0f, a2 = 0.0f, a3 = 0.0f;
    float a4 = 0.0f, a5 = 0.0f, a6 = 0.0f, a7 = 0.0f;

    if (tid < RATIO) {
        mh[tid] = -1.0e30f;
        lh[tid] = 0.0f;
#ifdef FA_V2_ATOMIC_MAX
        mhKey[tid] = f32_key(-1.0e30f);
#endif
    }
    GroupMemoryBarrierWithGroupSync();

    for (uint kv0 = kv_begin; kv0 < kv_end; kv0 += KVS) {
        if (has_mask != 0u && ldf16_byte(Mask, kv0 * 2u) < -60000.0f)
            break; // causal: everything from here on is masked too

        // ---- S1: K/V loads, QK dots, V into LDS ------------------------
        const uint kv = kv0 + slot;
        const bool valid_kv = kv < kv_end;
        const uint safe_kv = min(kv, n_kv - 1u);
        const uint k_off = kv_head * k_nb2 + safe_kv * k_nb1 + d0 * 2u;
        const uint v_off = kv_head * v_nb2 + safe_kv * v_nb1 + d0 * 2u;

        float kf[DSUB];
        {
            const uint4 ka = K.Load4(k_off);
            const uint4 kb = K.Load4(k_off + 16u);
            kf[0] = f16tof32(ka.x & 0xffffu);
            kf[1] = f16tof32(ka.x >> 16);
            kf[2] = f16tof32(ka.y & 0xffffu);
            kf[3] = f16tof32(ka.y >> 16);
            kf[4] = f16tof32(ka.z & 0xffffu);
            kf[5] = f16tof32(ka.z >> 16);
            kf[6] = f16tof32(ka.w & 0xffffu);
            kf[7] = f16tof32(ka.w >> 16);
            kf[8] = f16tof32(kb.x & 0xffffu);
            kf[9] = f16tof32(kb.x >> 16);
            kf[10] = f16tof32(kb.y & 0xffffu);
            kf[11] = f16tof32(kb.y >> 16);
            kf[12] = f16tof32(kb.z & 0xffffu);
            kf[13] = f16tof32(kb.z >> 16);
            kf[14] = f16tof32(kb.w & 0xffffu);
            kf[15] = f16tof32(kb.w >> 16);
        }
        {
            const uint4 va = V.Load4(v_off);
            const uint4 vb = V.Load4(v_off + 16u);
            float4 v0 = h2f4(va.xy);
            float4 v1 = h2f4(va.zw);
            float4 v2 = h2f4(vb.xy);
            float4 v3 = h2f4(vb.zw);
            // Tail positions past kv_end stage 0.0f, matching v1's guard
            // (a masked 0 * NaN would propagate, so the zero is explicit).
            if (!valid_kv) {
                v0 = float4(0.0f, 0.0f, 0.0f, 0.0f);
                v1 = float4(0.0f, 0.0f, 0.0f, 0.0f);
                v2 = float4(0.0f, 0.0f, 0.0f, 0.0f);
                v3 = float4(0.0f, 0.0f, 0.0f, 0.0f);
            }
            const uint b0 = d0 / 4u;
            vTile4[v_block(slot, b0 + 0u)] = v0;
            vTile4[v_block(slot, b0 + 1u)] = v1;
            vTile4[v_block(slot, b0 + 2u)] = v2;
            vTile4[v_block(slot, b0 + 3u)] = v3;
        }
        float s0 = 0.0f, s1 = 0.0f, s2 = 0.0f, s3 = 0.0f;
        [unroll]
        for (uint v = 0u; v < DSUB; ++v) {
            const float kk = valid_kv ? kf[v] : 0.0f;
            s0 += q0[v] * kk;
            s1 += q1[v] * kk;
            s2 += q2[v] * kk;
            s3 += q3[v] * kk;
        }
        qkLds[0][slot][sub] = s0;
        qkLds[1][slot][sub] = s1;
        qkLds[2][slot][sub] = s2;
        qkLds[3][slot][sub] = s3;
        GroupMemoryBarrierWithGroupSync();

        // ---- S2: scores (128 threads) ----------------------------------
        if (tid < RATIO * KVS) {
            const uint h = tid >> 5;
            const uint s = tid & (KVS - 1u);
            float sum = 0.0f;
            [unroll]
            for (uint j = 0u; j < DPT; ++j)
                sum += qkLds[h][s][j];
            const uint kvs = kv0 + s;
            const bool okv = kvs < kv_end;
            float mv = -1.0e30f;
            if (okv)
                mv = (has_mask != 0u) ? ldf16_byte(Mask, kvs * 2u) : 0.0f;
            const bool keep = okv && mv > -60000.0f;
            const float ps = keep ? sum * scale + mv : -1.0e30f;
            pS[h][s] = ps;
#ifdef FA_V2_ATOMIC_MAX
            InterlockedMax(mhKey[h], f32_key(ps));
#endif
        }
        GroupMemoryBarrierWithGroupSync();

#ifdef FA_V2_ATOMIC_MAX
        // ---- S3 (atomic max): the key already holds the running max -----
        if (tid < RATIO * KVS) {
            const uint h = tid >> 5;
            const uint s = tid & (KVS - 1u);
            const float m = key_f32(mhKey[h]);
            if (s == 0u) {
                alpha[h] = (mh[h] > -1.0e29f) ? exp(mh[h] - m) : 0.0f;
                mh[h] = m;
            }
            const float ps = pS[h][s];
            pW[h][s] = ps > -1.0e29f ? exp(ps - m) : 0.0f;
        }
#else
        // ---- S2b: per-head max (4 threads) -----------------------------
        if (tid < RATIO) {
            float m = mh[tid];
            [loop]
            for (uint s = 0u; s < KVS; ++s)
                m = max(m, pS[tid][s]);
            const float corr = (mh[tid] > -1.0e29f) ? exp(mh[tid] - m) : 0.0f;
            mh[tid] = m;
            alpha[tid] = corr;
        }
        GroupMemoryBarrierWithGroupSync();

        // ---- S3: weights (128 threads) ---------------------------------
        if (tid < RATIO * KVS) {
            const uint h = tid >> 5;
            const uint s = tid & (KVS - 1u);
            const float ps = pS[h][s];
            pW[h][s] = ps > -1.0e29f ? exp(ps - mh[h]) : 0.0f;
        }
#endif
        GroupMemoryBarrierWithGroupSync();

        // ---- S4: PV float4 (64 threads = one wave64) -------------------
        if (tid < 64u) {
            const uint dg = tid & 31u;
            const uint h0 = (tid >> 5) * 2u;
            const float c0 = alpha[h0];
            const float c1 = alpha[h0 + 1u];
            a0 *= c0;
            a1 *= c0;
            a2 *= c0;
            a3 *= c0;
            a4 *= c1;
            a5 *= c1;
            a6 *= c1;
            a7 *= c1;
            [unroll]
            for (uint s = 0u; s < KVS; ++s) {
                const float4 vv = vTile4[v_block(s, dg)];
                const float w0 = pW[h0][s];
                const float w1 = pW[h0 + 1u][s];
                a0 += w0 * vv.x;
                a1 += w0 * vv.y;
                a2 += w0 * vv.z;
                a3 += w0 * vv.w;
                a4 += w1 * vv.x;
                a5 += w1 * vv.y;
                a6 += w1 * vv.z;
                a7 += w1 * vv.w;
            }
        }
        // l update must see this chunk's pW before the next overwrite.
        if (tid < RATIO) {
            float l = 0.0f;
            [loop]
            for (uint s = 0u; s < KVS; ++s)
                l += pW[tid][s];
            lh[tid] = lh[tid] * alpha[tid] + l;
        }
        GroupMemoryBarrierWithGroupSync();
    }

    // Partial layout: [split][head][dk floats O | m | l].
    if (tid < 64u) {
        const uint dg = tid & 31u;
        const uint pair = tid >> 5;
        const uint base0 = (split * n_head + qh0 + pair * 2u) * (DIM + 2u) + dg * 4u;
        Y[base0 + 0u] = a0;
        Y[base0 + 1u] = a1;
        Y[base0 + 2u] = a2;
        Y[base0 + 3u] = a3;
        const uint base1 = base0 + (DIM + 2u);
        Y[base1 + 0u] = a4;
        Y[base1 + 1u] = a5;
        Y[base1 + 2u] = a6;
        Y[base1 + 3u] = a7;
    }
    if (tid < RATIO) {
        const uint base = (split * n_head + qh0 + tid) * (DIM + 2u);
        Y[base + DIM + 0u] = mh[tid];
        Y[base + DIM + 1u] = lh[tid];
    }
}
