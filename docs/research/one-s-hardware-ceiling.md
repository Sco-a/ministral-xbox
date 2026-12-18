# Xbox One S hardware ceiling for the prefill/decode targets

Measured inputs (console receipts in `bench/results/`, F32X default-on):

| Quantity                                  | Value                                | Source                                |
| ----------------------------------------- | ------------------------------------ | ------------------------------------- |
| Best end-to-end prefill                   | 73.25 tok/s                          | `bench-result` CSV, 2131-token prompt |
| Work per prefill                          | 2 x 3.3e9 params x 2131 ~ 14.1 TFLOP | arithmetic on the 3B parameter count  |
| System effective throughput               | ~0.48 TF                             | 14.1 TFLOP / 29.1 s                   |
| Best measured kernel (q4_k 1024x1024x512) | 0.72 TF                              | selftest `gpu_ms=1.4887`              |
| One S FP32 peak                           | ~1.31 TF                             | 12 CU x 64 lanes x 2 x 853 MHz        |
| Effective weight streaming                | ~12.8 GB/s                           | 6.72 tok/s at ~1.9 GB/token           |
| Measured bandwidth wall                   | ~23.5 GB/s                           | PerfGPU2 research                     |
| GDDR3 peak                                | ~68 GB/s                             | hardware                              |

## Prefill 150 tok/s

150 tok/s means 14.2 s per prefill, i.e. **0.99 TF of system
throughput**. With the kernel at its best measured 0.72 TF and mul_mat at
~96% of GPU time, the system ceiling is ~0.69 TF, about **108 tok/s**. Reaching
150 requires a GEMM at >=1.0 TF (76% of FP32 peak) with zero non-GEMM
overhead - no arm has demonstrated more than 0.72 TF, and the best paper
design in the PerfGPU3 research estimated 0.88-0.96 TF. The defensible target
is **~110-125 tok/s**; 150 is at or beyond the demonstrated ceiling of this
GPU plus compiler, though not a formal impossibility proof.

## Decode 15 tok/s

15 tok/s is 66.7 ms/token, which needs **~28.5 GB/s** of effective weight
streaming. Measured today is ~12.8 GB/s. The 23.5 GB/s wall is reachable and
the GDDR3 peak is 68 GB/s, so 15 is physically possible only with ~2.2x more
effective bandwidth: less traffic per token (fusion, caching) or better GPU
utilisation. This is the front with real headroom.

## Where the remaining time goes (decode profile)

mul_mat 64% of GPU time, flash_attn 36%, submission wait 21% of GPU time.

## Arms measured and archived (all knobs OFF)

| Arm                      | Verdict                                      | Receipt                                      |
| ------------------------ | -------------------------------------------- | -------------------------------------------- |
| wave-intrinsics GEMM     | dead by hardware (`wave_ops=0`, PSO refused) | none (never ran)                             |
| A7 persistent MMV        | -1.1% on k/v (gate +3%)                      | `2026-12-18-a7-mmv-persist-{off,on}.csv`     |
| FA decode v2 (shuffle)   | +22% slower                                  | `2026-12-18-fa-v2-{off,on}.csv`              |
| MMV in-graph plug        | no engagement in the LM graph                | `2026-12-18-mmv-plug-{off,on}.csv`           |
| FA decode v3 (fused LDS) | -1.2% (gate +5%)                             | `2026-12-18-fa-v3-{off,on}.csv`              |
| GEMM LDS b128            | +68% to +115% slower                         | `2026-12-18-gemm-b128-on.csv`                |
| graph double-buffering   | +1.5% decode median over 3 pairs (noise)     | `2026-12-18-double-buffer-{off,on}[-pN].csv` |

Kept gains: F32X default-on (14.78 -> 72.88 prefill, CI green) and KV ops
on GPU (+0.7%). Best measured state: prefill 73.25 tok/s, decode 6.72 tok/s.
The incremental-arm space is measured out; speculative decoding and weight
reduction were never evaluated and are the untested directions.
