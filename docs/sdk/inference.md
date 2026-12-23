# Inference API

## `xllama::InferenceParams`

Configuration for a single inference call. Used by the CLI, benchmarks and `run_inference()`.
`kDefaultNCtx` (2048, `inference_params.h`) is the shipping context size every surface that
opens a context reads.

| Field                 | Default    | Description                                                                 |
| --------------------- | ---------- | --------------------------------------------------------------------------- |
| `model_path`          | —          | Path to model (Linux: absolute; UWP: filename in LocalFolder)               |
| `prompt`              | —          | Input text                                                                  |
| `n_predict`           | 128        | Max tokens to generate                                                      |
| `n_ctx`               | 2048       | Context size (`kDefaultNCtx`)                                               |
| `max_length_override` | 0          | Override max_length (0=derive, -1=saturate to n_ctx, >0=explicit)           |
| `n_threads`           | 0          | Thread count (0=auto)                                                       |
| `run_index`           | 0          | Bench repetition index (0=not a bench)                                      |
| `n_batch`             | 0          | llama.cpp logical prefill batch (0=default 2048)                            |
| `n_ubatch`            | 0          | llama.cpp physical prefill chunk (0=default 512)                            |
| `kv_q8`               | false      | Quantize KV cache to q8_0 (forces flash attention)                          |
| `flash_attn`          | -1         | Flash attention: -1=auto, 0=off, 1=on (bench knob; sessions keep auto)      |
| `n_gpu_layers`        | 0          | GGUF layers whose matmuls run on the d3d12 backend (0=CPU)                  |
| `ignore_eog`          | false      | Bench only: decode exactly `n_predict` tokens, through end of generation    |
| `temperature`         | 0.8        | Sampling temperature                                                        |
| `top_p`               | 0.9        | Top-p sampling                                                              |
| `top_k`               | 40         | Top-k sampling                                                              |
| `repetition_penalty`  | 1.1        | Repetition penalty                                                          |
| `seed`                | 0xFFFFFFFF | Random seed                                                                 |
| `greedy`              | false      | Deterministic argmax decode                                                 |
| `system_prompt`       | ""         | System message (empty = built-in default)                                   |
| `dump_logits_path`    | ""         | Dump last prefill-token logits to this path (+ `.json` sidecar)             |
| `dump_logits_stride`  | 0          | Also dump every `stride`-th prompt position (ADR 0010); 0 = last token only |
| `tensor_capture_dir`  | ""         | Diagnostic tensor capture directory (both capture fields must be set)       |
| `tensor_capture_spec` | ""         | Tensor capture spec (`tensor_capture.h`); not combined with logit dumps     |
| `stop_sequences`      | []         | Stop strings; generation ends when the output ends with one                 |
| `chat_template`       | false      | Wrap `prompt` with the model's chat template                                |
| `run_membw`           | false      | Probe CPU memory bandwidth and exit                                         |
| `run_diskbw`          | false      | Probe disk read bandwidth and exit                                          |
| `run_gpubw`           | false      | Probe GPU STREAM bandwidth and exit (D3D12; unavailable off Windows)        |
| `run_gpugemv`         | false      | Probe Q4_K GEMV density and exit (D3D12 compute shader)                     |
| `run_gpustep`         | false      | GGUF GPU decode probe D1: print the cost-model projection and exit          |
| `gpustep_verdict_csv` | ""         | Evaluate this gpustep CSV against the D1 gates and exit                     |
| `run_ramceil`         | false      | Probe heap ceiling and exit                                                 |
| `on_status`           | —          | Callback for status changes (inference thread)                              |
| `on_token`            | —          | Callback per generated token piece (inference thread; copy before return)   |
| `echo_stdout`         | false      | Stream generated pieces to stdout (interactive CLI)                         |
| `abort_flag`          | nullptr    | Atomic flag set from the UI thread for early termination                    |
| `decode_log_every_n`  | 64         | Log decode progress every N tokens (0 disables)                             |
| `decode_log_every_ms` | 15000      | Log decode progress every T ms (0 disables)                                 |
| `stall_timeout_s`     | 180        | Abort if prefill/decode makes no progress for S seconds (0=off)             |

`sampling()` builds a `SamplingConfig` from the sampling fields; `progress()` builds the
`InferenceProgressConfig` from the three progress fields. Probe flags need
`XLLAMA_BUILD_PROBES=ON`.

## `xllama::InferenceResult`

Result of an inference call.

| Field               | Type              | Description                                                       |
| ------------------- | ----------------- | ----------------------------------------------------------------- |
| `success`           | bool              | Whether generation succeeded                                      |
| `t_load_ms`         | double            | Model load time (ms)                                              |
| `t_p_eval_ms`       | double            | Prefill time (ms)                                                 |
| `t_eval_ms`         | double            | Decode time (ms)                                                  |
| `t_first_token_ms`  | double            | Time to first generated token (interactive TTFT), in ms           |
| `n_p_eval`          | int               | Prefill tokens evaluated (less than `n_prompt` on KV reuse)       |
| `n_prompt`          | int               | Prompt length in tokens, reused or not; API `usage.prompt_tokens` |
| `n_eval`            | int               | Decode tokens generated                                           |
| `ended_with_stop`   | bool              | Stopped on a stop sequence                                        |
| `max_length`        | int               | Max length actually requested (0 = N/A on GGUF)                   |
| `peak_ws_mb`        | size_t            | Peak working set (MiB)                                            |
| `gpu_mem_mb`        | size_t            | Per-process GPU memory (0 = N/A)                                  |
| `gpu_budget_mb`     | size_t            | OS-granted GPU budget (0 = N/A)                                   |
| `gpu_layers`        | int               | GGUF layers actually placed on d3d12 (0 = CPU run)                |
| `output_text`       | std::string       | Generated text                                                    |
| `error_msg`         | std::string       | Error description on failure                                      |
| `stalled`           | bool              | The stall watchdog ended the run                                  |
| `termination`       | DecodeTermination | Terminal reason reported by the backend                           |
| `decode_rc`         | int               | Raw `llama_decode` status, including unknown backend errors       |
| `retry_full_prompt` | bool              | A continuation precondition refused the delta before decoding     |

Three helpers read the outcome: `hit_token_limit(requested)`, `user_cancelled(requested)` and
`completed_reply(cancel_requested)`. A racing cancel does not relabel a fatal decode or a
watchdog stall.

`DecodeTermination` values: `Unspecified`, `TokenLimit`, `EndOfGeneration`, `StopSequence`,
`Cancelled`, `NoKvSlot`, `BackendAbort`, `InvalidBatch`, `BackendFailure`, `RewindFailure`,
`Stalled`.

## `xllama::run_inference()`

Synchronous inference function.

```cpp
InferenceResult run_inference(const InferenceParams& params);
```

Path semantics:

- Linux: `model_path` is an absolute filesystem path.
- UWP: `model_path` is relative to `ApplicationData::LocalFolder\models\`.

## `xllama::write_bench_csv()`

Write a benchmark CSV row to the resolved local path.

```cpp
void write_bench_csv(const InferenceParams& params, const InferenceResult& res,
                     const char* host_label = nullptr);
```

## GGUF decode outcomes

At llama.cpp pin `d8123504`, `llama_decode` returns 1 when there is no KV slot, 2 on backend
abort, -1 on an invalid batch, and less than -1 on a fatal backend error. Abort and fatal errors
can leave processed ubatches resident. Both `Session::generate` and `run_inference` report a
nonzero return as `success == false`, preserve the raw value in `decode_rc`, and set
`termination` and `error_msg`. A resident session drops its sampler, KV cells, token bookkeeping
and prefix snapshots and advances its KV epoch. Retry with the full prompt.

On generation, `n_eval` counts sampled output tokens, including an emitted piece whose
subsequent KV write failed. History advances only after a successful write. A textual stop
retains its final token in the KV for continuation and strips the marker from the returned text.
EOG consumes no output token. The effective token limit, EOG, textual stop and a caller
cancellation observed between steps are distinct outcomes. A caller receiving a cancelled
generation can display the partial reply and must send the full prompt to resume. A stall fails
the run. A partial result on error retains text already generated.
