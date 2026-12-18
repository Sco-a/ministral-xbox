// GQA decode FLASH_ATTN v3 (N == 1, F16 K/V + F32 Q/Out, dk == 64/128).
//
// One workgroup per (KV head, split): the RATIO = 4 query heads of the group
// share one K/V read, exactly like the v1 GQA kernels. v3 keeps what beat the
// alternatives and removes what the v2 receipt showed costing more:
//
//   * Operands stay in LDS (v2's shuffle-delivered fragments cost more than
//     the LDS traffic they removed on GCN2). K is loaded once per thread and
//     dotted against all RATIO heads; V is staged once per chunk and served
//     from LDS to PV.
//   * The per-head max is folded into the exp stage: the 32 threads of a head
//     each scan the same 32 scores (LDS broadcasts) and keep the identical
//     max. That removes the barrier v1 needs between its 4-thread max stage
//     and the 128-thread exp stage: 4 barriers per chunk instead of 5.
//     No barrier sits under divergent control flow: the chunk loop, its
//     causal early-out and the head split are uniform across the workgroup.
//   * K and V are unpacked in Load4 groups so no 16-wide staging array stays
//     live: the Q slices are the only long-lived registers. Target is
//     <= 84 VGPR (the 3-workgroup bound at 256 threads on GCN2 is
//     65536 / (3 * 256) = 85.3 and allocation rounds to 4), with LDS at
//     21552 B (<= 21845 B, the 3-workgroup LDS bound; cs_5_1 allows 32768).
//   * The summation order of v1 is preserved bit for bit: QK partials are
//     summed in sub order 0..7, PV walks slots ascending and keeps one
//     accumulator chain per output, and the split count is unchanged. The
//     decode selftest rel_err must print the same value as v1.
//
// Structure of one 32-KV chunk (KVS = 32), 256 threads:
//   A  all    K slice in registers, V into LDS, 4 QK dots, qk[] partials.
//   B  128    sum the 8 partials per head/slot, mask + scale -> pS.
//   C   32    per-head max scan (redundant, exact), corr/alpha, exp in place.
//   D  all    PV (RATIO*dk outputs over the threads) and the (m,l) update.
// Barriers: after A, B, C and D. v1 has one more, after its max stage.
//
// b0: c[0]=n_kv c[1]=N c[2]=n_head c[3]=n_head_kv c[4]=dk c[5]=scale
//     c[6]=q_nb1 c[7]=q_nb2 c[8]=k_nb1 c[9]=k_nb2 c[10]=v_nb1 c[11]=v_nb2
//     c[12]=mask_nb1 c[13]=has_mask c[14]=n_splits c[15]=flags
//
// Dispatch(n_head_kv, splits, 1). The unnormalized O plus (m, l) go to the
// partial buffer bound as u0 ([split][head][dk floats O | m | l]); the reduce
// shader combines the splits with log-sum-exp. Every chunk is masked
// explicitly, so a tail chunk never reads past kv_end: safe_kv clamps to
// n_kv - 1 like v1.
//
// groupshared (dk = 128): qk 4096 + vTile 16896 + pS 512 + mh/lh/ah 48
// = 21552 B; dk = 64: 4096 + 8704 + 512 + 48 = 13360 B.

#ifndef NUM_THREADS
#define NUM_THREADS 256
#endif
#ifndef DIM
#define DIM 64
#endif
#if DIM != 64 && DIM != 128
#error flash_attn v3 is dk=64 or dk=128 (8 sub groups of DIM/8 dims)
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
#define DPT 8
#define DSUB (DIM / DPT)
#define PACC (RATIO * DIM / NUM_THREADS)
#define PAIRS (KVS / 2)

groupshared float qk[RATIO][KVS][DPT];
groupshared float vTile[KVS][DIM + 4u];
// Scores, then exp in place. float2 so PV reads two weights per LDS.64.
groupshared float2 pS[RATIO][PAIRS];
groupshared float mh[RATIO];
groupshared float lh[RATIO];
groupshared float ah[RATIO];

float ldf16_byte(ByteAddressBuffer B, uint byte_off) {
    const uint w = B.Load(byte_off & ~3u);
    const uint h = (byte_off & 2u) != 0u ? (w >> 16) : (w & 0xffffu);
    return f16tof32(h);
}

// One score into the float2 slot without a read-modify-write of the pair.
void pS_set(uint h, uint s, float x) {
    if ((s & 1u) == 0u)
        pS[h][s >> 1].x = x;
    else
        pS[h][s >> 1].y = x;
}

float pS_get(uint h, uint s) {
    const float2 v = pS[h][s >> 1];
    return (s & 1u) == 0u ? v.x : v.y;
}

[numthreads(NUM_THREADS, 1, 1)]
void CSMain(uint tid : SV_GroupIndex, uint3 gid : SV_GroupID) {
    const uint kv_head = gid.x;
    const uint split = gid.y;
    const uint splits = max(1u, kv_step_pad);
    const uint chunk = (n_kv + splits - 1u) / splits;
    const uint kv_begin = split * chunk;
    const uint kv_end = min(n_kv, kv_begin + chunk);
    const float scale = asfloat(scale_bits);

    const uint slot = tid >> 3;
    const uint sub = tid & 7u;
    const uint d0 = sub * DSUB;

    // Q slices: RATIO heads x DSUB dims in registers (N == 1, token 0). These
    // are the long-lived registers; everything else has a short live range.
    const uint qh0 = kv_head * RATIO;
    float q0[DSUB], q1[DSUB], q2[DSUB], q3[DSUB];
    [unroll]
    for (uint i = 0u; i < DSUB; ++i) {
        const uint qo = (d0 + i) * 4u;
        q0[i] = asfloat(Q.Load((qh0 + 0u) * q_nb2 + qo));
        q1[i] = asfloat(Q.Load((qh0 + 1u) * q_nb2 + qo));
        q2[i] = asfloat(Q.Load((qh0 + 2u) * q_nb2 + qo));
        q3[i] = asfloat(Q.Load((qh0 + 3u) * q_nb2 + qo));
    }

    if (tid < RATIO) {
        mh[tid] = -1.0e30f;
        lh[tid] = 0.0f;
    }

    // PV accumulators: output o = tid + j*NUM_THREADS, head o/DIM, dim o%DIM.
    float acc[PACC];
    [unroll]
    for (uint j = 0u; j < PACC; ++j)
        acc[j] = 0.0f;

    GroupMemoryBarrierWithGroupSync();

    for (uint kv0 = kv_begin; kv0 < kv_end; kv0 += KVS) {
        if (has_mask != 0u && ldf16_byte(Mask, kv0 * 2u) < -60000.0f)
            break; // causal: everything from here on is masked too

        // ---- A: K/V loads, QK dots, V staged in LDS ----------------------
        const uint kv = kv0 + slot;
        const bool valid_kv = kv < kv_end;
        const uint safe_kv = min(kv, n_kv - 1u);
        const uint k_off = kv_head * k_nb2 + safe_kv * k_nb1 + d0 * 2u;
        const uint v_off = kv_head * v_nb2 + safe_kv * v_nb1 + d0 * 2u;

        // K unpacked eight halves per Load4; the dot chain per head stays v
        // ascending, so each partial is bit-identical to v1's.
        float s0 = 0.0f, s1 = 0.0f, s2 = 0.0f, s3 = 0.0f;
        [unroll]
        for (uint g = 0u; g < DSUB; g += 8u) {
            const uint4 ka = K.Load4(k_off + g * 2u);
            const float k0 = valid_kv ? f16tof32(ka.x & 0xffffu) : 0.0f;
            const float k1 = valid_kv ? f16tof32(ka.x >> 16) : 0.0f;
            const float k2 = valid_kv ? f16tof32(ka.y & 0xffffu) : 0.0f;
            const float k3 = valid_kv ? f16tof32(ka.y >> 16) : 0.0f;
            const float k4 = valid_kv ? f16tof32(ka.z & 0xffffu) : 0.0f;
            const float k5 = valid_kv ? f16tof32(ka.z >> 16) : 0.0f;
            const float k6 = valid_kv ? f16tof32(ka.w & 0xffffu) : 0.0f;
            const float k7 = valid_kv ? f16tof32(ka.w >> 16) : 0.0f;
            s0 += q0[g + 0u] * k0;
            s1 += q1[g + 0u] * k0;
            s2 += q2[g + 0u] * k0;
            s3 += q3[g + 0u] * k0;
            s0 += q0[g + 1u] * k1;
            s1 += q1[g + 1u] * k1;
            s2 += q2[g + 1u] * k1;
            s3 += q3[g + 1u] * k1;
            s0 += q0[g + 2u] * k2;
            s1 += q1[g + 2u] * k2;
            s2 += q2[g + 2u] * k2;
            s3 += q3[g + 2u] * k2;
            s0 += q0[g + 3u] * k3;
            s1 += q1[g + 3u] * k3;
            s2 += q2[g + 3u] * k3;
            s3 += q3[g + 3u] * k3;
            s0 += q0[g + 4u] * k4;
            s1 += q1[g + 4u] * k4;
            s2 += q2[g + 4u] * k4;
            s3 += q3[g + 4u] * k4;
            s0 += q0[g + 5u] * k5;
            s1 += q1[g + 5u] * k5;
            s2 += q2[g + 5u] * k5;
            s3 += q3[g + 5u] * k5;
            s0 += q0[g + 6u] * k6;
            s1 += q1[g + 6u] * k6;
            s2 += q2[g + 6u] * k6;
            s3 += q3[g + 6u] * k6;
            s0 += q0[g + 7u] * k7;
            s1 += q1[g + 7u] * k7;
            s2 += q2[g + 7u] * k7;
            s3 += q3[g + 7u] * k7;
        }
        // V staged with the same Load4 unpack; the tail stores 0.
        [unroll]
        for (uint gv = 0u; gv < DSUB; gv += 8u) {
            const uint4 va = V.Load4(v_off + gv * 2u);
            vTile[slot][d0 + gv + 0u] = valid_kv ? f16tof32(va.x & 0xffffu) : 0.0f;
            vTile[slot][d0 + gv + 1u] = valid_kv ? f16tof32(va.x >> 16) : 0.0f;
            vTile[slot][d0 + gv + 2u] = valid_kv ? f16tof32(va.y & 0xffffu) : 0.0f;
            vTile[slot][d0 + gv + 3u] = valid_kv ? f16tof32(va.y >> 16) : 0.0f;
            vTile[slot][d0 + gv + 4u] = valid_kv ? f16tof32(va.z & 0xffffu) : 0.0f;
            vTile[slot][d0 + gv + 5u] = valid_kv ? f16tof32(va.z >> 16) : 0.0f;
            vTile[slot][d0 + gv + 6u] = valid_kv ? f16tof32(va.w & 0xffffu) : 0.0f;
            vTile[slot][d0 + gv + 7u] = valid_kv ? f16tof32(va.w >> 16) : 0.0f;
        }
        qk[0][slot][sub] = s0;
        qk[1][slot][sub] = s1;
        qk[2][slot][sub] = s2;
        qk[3][slot][sub] = s3;
        GroupMemoryBarrierWithGroupSync();

        // ---- B: scores (128 threads) ------------------------------------
        if (tid < RATIO * KVS) {
            const uint h = tid >> 5;
            const uint s = tid & (KVS - 1u);
            float sum = 0.0f;
            [unroll]
            for (uint j = 0u; j < DPT; ++j)
                sum += qk[h][s][j];
            const uint kvs = kv0 + s;
            const bool okv = kvs < kv_end;
            float mv = -1.0e30f;
            if (okv)
                mv = (has_mask != 0u) ? ldf16_byte(Mask, kvs * 2u) : 0.0f;
            const bool keep = okv && mv > -60000.0f;
            pS_set(h, s, keep ? sum * scale + mv : -1.0e30f);
        }
        GroupMemoryBarrierWithGroupSync();

        // ---- C: per-head max + exp (32 threads) -------------------------
        // Eight threads per head each scan the head's 32 scores (LDS
        // broadcasts) and keep the identical, exact max; that removes the
        // barrier v1 puts between its 4-thread max and the 128-thread exp.
        // The 32 threads of this stage are one wave, so the in-place exp
        // cannot be observed by a slower lane: a wave runs the scan for every
        // lane before the first write instruction.
        if (tid < 32u) {
            const uint h = tid >> 3;
            const uint s8 = tid & 7u;
            // Two independent max chains: max is exact and order-free, so this
            // changes neither the max nor anything downstream, only latency.
            float m0 = mh[h], m1 = -1.0e30f;
            [loop]
            for (uint s2 = 0u; s2 < PAIRS; ++s2) {
                const float2 pp = pS[h][s2];
                m0 = max(m0, pp.x);
                m1 = max(m1, pp.y);
            }
            const float m = max(m0, m1);
            const float corr = (mh[h] > -1.0e29f) ? exp(mh[h] - m) : 0.0f;
            if (s8 == 0u) {
                mh[h] = m;
                ah[h] = corr;
            }
            [unroll]
            for (uint j = 0u; j < KVS / 8u; ++j) {
                const uint s = s8 * (KVS / 8u) + j;
                const float ps = pS_get(h, s);
                pS_set(h, s, ps > -1.0e29f ? exp(ps - m) : 0.0f);
            }
        }
        GroupMemoryBarrierWithGroupSync();

        // ---- D: PV and the (m,l) update ----------------------------------
        [unroll]
        for (uint j2 = 0u; j2 < PACC; ++j2) {
            const uint o = tid + j2 * NUM_THREADS;
            acc[j2] *= ah[o / DIM];
        }
        [unroll]
        for (uint s3 = 0u; s3 < PAIRS; ++s3) {
            const float vf0 = vTile[2u * s3][tid % DIM];
            const float vf1 = vTile[2u * s3 + 1u][tid % DIM];
            [unroll]
            for (uint j3 = 0u; j3 < PACC; ++j3) {
                const uint h = (tid + j3 * NUM_THREADS) / DIM;
                const float2 pp = pS[h][s3];
                acc[j3] += pp.x * vf0;
                acc[j3] += pp.y * vf1;
            }
        }
        // l update must see this chunk's weights before the next overwrite.
        if (tid < RATIO) {
            float l = 0.0f;
            [loop]
            for (uint s4 = 0u; s4 < PAIRS; ++s4) {
                const float2 pp = pS[tid][s4];
                l += pp.x;
                l += pp.y;
            }
            lh[tid] = lh[tid] * ah[tid] + l;
        }
        GroupMemoryBarrierWithGroupSync();
    }

    // Partial layout: [split][head][dk floats O | m | l].
    [unroll]
    for (uint j4 = 0u; j4 < PACC; ++j4) {
        const uint o = tid + j4 * NUM_THREADS;
        const uint h = o / DIM;
        const uint d = o - h * DIM;
        Y[(split * n_head + qh0 + h) * (DIM + 2u) + d] = acc[j4];
    }
    if (tid < RATIO) {
        const uint base = (split * n_head + qh0 + tid) * (DIM + 2u);
        Y[base + DIM + 0u] = mh[tid];
        Y[base + DIM + 1u] = lh[tid];
    }
}
