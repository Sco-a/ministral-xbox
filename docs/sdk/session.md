# Session API

## `xllama::Session`

The `Session` class owns a loaded model and tokenizer and supports multi-turn generation with
KV-cache reuse. This fork builds llama.cpp only, so `Backend::Auto` resolves to
`Backend::LlamaCpp`.

```cpp
struct Session { /* excerpt */
    static Backend backend_for(const SessionParams& params);
    static std::unique_ptr<Session> create(const SessionParams& params, std::string* err = nullptr);
    static std::optional<SessionMemory> estimate_memory(const SessionParams& params,
                                                        std::string* err = nullptr);

    virtual InferenceResult generate(const GenerateParams& params) = 0;
    uint64_t kv_epoch() const;
    virtual int count_tokens(const std::string& prompt) = 0;
    virtual int context_length() const;
    virtual int batch_size() const;
    virtual int ubatch_size() const;
    virtual bool can_context_shift() const;
    virtual bool save_state(const std::string& path, std::string* err = nullptr,
                            std::size_t max_bytes = 0);
    virtual bool load_state(const std::string& path, std::string* err = nullptr);
    virtual const void* resident_llama_model() const;
    virtual ~Session() = default;
};
```

`backend_for()` resolves the compiled backend without loading or replacing a session.
`estimate_memory()` is llama.cpp's no-alloc dry run: what a GGUF session with these parameters
would need (weights, context, compute), without loading it. `create()` admits against it
(`memory_admission.h`); it returns `nullopt` with `*err` for a non-GGUF session or when the dry
run fails.

Thread safety: `generate()` must not be called concurrently. The GUI and LAN API serialize
turns through `SessionHub::mtx`. `context_length()` reports the context the session opened with,
which can be below `SessionParams::n_ctx` (capped at the model's trained context); budget
prompts against it, not against the request. `batch_size()` and `ubatch_size()` report the
sizes the resident llama.cpp context actually opened.

`save_state()` refuses a state larger than `max_bytes` (0 means the loader's 512 MB ceiling)
before it copies or writes anything. The chat UI passes the KV snapshot pool cap
(`kKvStoreMaxBytes`), so a long dense context is not saved; its next visit prefills normally.
`load_state()` refuses a snapshot whose model/context fingerprint does not match; treat a false
return as "no cache, prefill normally", never as a hard error.

The session also exposes the Pithos forward-path hooks (`pithos_backend()`,
`pithos_backend_reason()` and the adapter hooks). A build without `XLLAMA_USE_PITHOS` keeps the
ggml graph.

## `xllama::SessionHub`

The single process-wide owner of the resident model. Both the GUI and the LAN API lock it for
the duration of a turn.

```cpp
struct SessionHub {
    std::mutex mtx;
    Session* ensure_locked(const std::string& model_id, const SessionParams& sp,
                           std::string* err = nullptr);
    void reset_locked();
};
```

**SDK usage** — create your own instance:

```cpp
xllama::SessionHub hub;
std::lock_guard<std::mutex> lock(hub.mtx);
auto* session = hub.ensure_locked("my-model", params, &err);
// Keep the lock while using session; a reset/model swap invalidates the pointer.
```

**Global instance**:

```cpp
auto& hub = xllama::session_hub();
```

## `xllama::SessionParams`

Configuration for creating a persistent session.

| Field              | Default | Description                                                                |
| ------------------ | ------- | -------------------------------------------------------------------------- |
| `model_path`       | —       | Same semantics as `InferenceParams::model_path`                            |
| `n_ctx`            | 2048    | Context size (`kDefaultNCtx`); GGUF caps it at the model's trained context |
| `n_threads`        | 0       | Thread count (0=auto)                                                      |
| `n_batch`          | 0       | llama.cpp logical prefill batch (0=default 2048)                           |
| `n_ubatch`         | 0       | llama.cpp physical prefill chunk (0=default 512)                           |
| `backend`          | Auto    | Auto or LlamaCpp; Auto resolves to LlamaCpp in this fork                   |
| `n_gpu_layers`     | 0       | GGUF layers on the d3d12 backend (0=CPU)                                   |
| `kv_q8`            | false   | Quantize KV cache to q8_0 (forces flash attention)                         |
| `dml_warmup`       | true    | DirectML warm-up at load; ignored by the llama.cpp backend                 |
| `prefix_snapshots` | true    | Hybrid prefix snapshots; `false` or LocalState file `0` opts out           |
| `pithos_backend`   | false   | Opt-in Pithos forward path (ORed with `LocalState\pithos-backend.flag`)    |

On UWP, interactive GGUF chat (GUI and LAN API) reads `LocalState\gguf_n_threads.txt` through
`resolve_session_params`. Absent, 0, an invalid value, or one above `kGgufNThreadsMax` keeps
`n_threads` at 0 (auto). `bench_threads.txt` remains bench-only. Threads are a tuning knob, not
load identity ([ADR 0007](../adr/0007-session-spec.md)).

## `xllama::GenerateParams`

Parameters for a single generation turn.

| Field                      | Default    | Description                                                           |
| -------------------------- | ---------- | --------------------------------------------------------------------- |
| `prompt`                   | —          | Input text                                                            |
| `n_predict`                | 96         | Max tokens to generate                                                |
| `temperature`              | 0.8        | Sampling temperature                                                  |
| `top_p`                    | 0.9        | Top-p sampling                                                        |
| `top_k`                    | 40         | Top-k sampling                                                        |
| `repetition_penalty`       | 1.1        | Repetition penalty                                                    |
| `seed`                     | 0xFFFFFFFF | Random seed                                                           |
| `stop_sequences`           | []         | Stop strings, checked as substrings of the output                     |
| `preserved_tokens`         | []         | Special tokens emitted as text (a tool template's call markers)       |
| `reasoning_budget`         | -2         | Finite reasoning cap; -2 = template decides, 0 = closed block, >0 cap |
| `reasoning_open_tag`       | ""         | Template's reasoning opener (for the budget sampler)                  |
| `reasoning_close_tag`      | ""         | Template's reasoning closer                                           |
| `reasoning_open_prefilled` | false      | The prompt already ends inside the reasoning block                    |
| `grammar`                  | —          | A tool template's GBNF grammar (empty = unconstrained)                |
| `reuse_kv`                 | false      | Enable KV-cache reuse (continuous decoding)                           |
| `reset_kv`                 | false      | Reset KV cache for this turn                                          |
| `expected_kv_epoch`        | 0          | Continuation guard (`kv_epoch()`); 0 = off                            |
| `n_keep`                   | 0          | Tokens pinned across context shifts                                   |
| `turn_close`               | ""         | Turn terminator a shift evicts up to                                  |
| `on_token`                 | —          | Callback per generated token                                          |
| `on_status`                | —          | Callback for status changes                                           |
| `abort_flag`               | nullptr    | Atomic flag for early termination                                     |
| `decode_log_every_n`       | 64         | Decode progress log every N tokens (0 disables)                       |
| `decode_log_every_ms`      | 15000      | Decode progress log every T ms (0 disables)                           |
| `stall_timeout_s`          | 180        | Stall watchdog seconds (0=off)                                        |

`sampling()` builds a `SamplingConfig`; `progress()` builds the progress config and overlays
the environment.

### KV-cache reuse modes

| `reuse_kv` | `reset_kv` | Behavior                                                                |
| ---------- | ---------- | ----------------------------------------------------------------------- |
| `false`    | —          | Stateless turn: full context prefill                                    |
| `true`     | `false`    | Reuse supported prefix; hybrid tails restore a saved prefix if possible |
| `true`     | `true`     | Reset: full context prefill, subsequent turns reuse                     |

`Session::kv_epoch()` identifies the resident KV content. It is unique across sessions, changes
on every KV change that is not a continuation, and stays the same across successful
continuations. A caller that shares the session (the GUI next to the LAN API) records it after
its turn and passes it as `expected_kv_epoch` on the next continuation: on a mismatch `generate`
returns `success=false, retry_full_prompt=true` before touching the KV, and the caller retries
with the full prompt. A full prompt that cannot fit `n_ctx` is refused before the KV is rewound,
so it never costs the resident conversation.

A full-prompt turn (LAN API, regenerate) diffs the new tokens against the resident KV.
Non-hybrid caches rewind the divergent tail (#170a). Hybrid caches cannot always rewind: after
the prompt head the session keeps an in-memory prefix checkpoint, the partial state that
`seq_rm` cannot rebuild (the recurrent cells only; `PARTIAL_ONLY`). On a long prompt the
checkpoint sits a few tokens before the prompt end, then that tail prefills. If the new prompt
extends the checkpoint's tokens and the attention cells up to it are still resident, the
recurrent state is restored, the attention KV is truncated to the checkpoint and only the
suffix prefills, including an exact regenerate, whose output matches a cold run. A checkpoint
that does not apply is dropped and the full prompt prefills.

A continuation that would overflow `n_ctx` shifts the context (#169) when the cache supports
it: the oldest tokens after `n_keep` are evicted up to a complete `turn_close` boundary so whole
turns drop and never half a message or a template marker. Attention-only caches shift in-place
(`seq_rm` + `seq_add`); hybrid and recurrent caches rebuild from the longest saved prefix
checkpoint at or below `n_keep` (or clear) and re-prefill the kept window plus the delta so
evicted turns do not remain in the recurrent state (#723). Without a boundary that frees enough
room, or with an empty `turn_close`, the session sets `retry_full_prompt` (#173). The caller can
then refit the complete conversation if the request is still live. Zero decoded tokens alone do
not authorize retry after a backend error. `SessionParams::prefix_snapshots` defaults on;
`LocalState\hybrid-prefix-snapshots.txt` = `0` opts out. Disk `load_state` is still not a
delta-prefill guarantee: it includes generated tokens, so a hybrid tail that cannot rewind falls
back to a full prefill. See [KV architecture](../architecture.md#kv-cache-reuse) and the
separate prefix-reuse/fallback
[console probes](../console-validation-runbook.md#controlled-model-writer-and-kv-fallback-probes).
