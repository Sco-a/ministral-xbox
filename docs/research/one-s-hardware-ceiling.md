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
