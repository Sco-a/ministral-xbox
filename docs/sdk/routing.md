# Routing Policy

## `xllama::RoutingSettings`

Configuration for prompt-size routing.

| Field             | Default | Description                           |
| ----------------- | ------- | ------------------------------------- |
| `mode`            | CpuOnly | CpuOnly, GpuOnly, or Auto             |
| `token_threshold` | 1550    | Token count threshold for GPU routing |
| `cpu_model`       | ""      | CPU model id                          |
| `gpu_model`       | ""      | GPU model id                          |

## `xllama::RoutingDecision`

Result of a routing decision.

| Field          | Type        | Description                  |
| -------------- | ----------- | ---------------------------- |
| `active_model` | std::string | Selected model id            |
| `use_gpu`      | bool        | Whether GPU is active        |
| `token_count`  | int         | Token count at decision time |

## `xllama::RoutingPolicy` (SDK-configurable)

Bundles every routing gate behind `std::function` callbacks, so an SDK user can override a gate
without patching the header. The free functions below are thin wrappers around
`default_policy()` and keep the shipping defaults.

```cpp
struct RoutingPolicy {
    std::function<RoutingDecision(const RoutingSettings&, int, bool, bool)> decide_fn;
    std::function<bool(const std::wstring& kind)> allow_kind_fn;
    std::function<bool(const std::wstring& kind)> reuse_kv_kind_fn;

    // Convenience wrappers:
    RoutingDecision decide(const RoutingSettings& s, int n_tok, bool base_is_gguf,
                           bool gpu_available) const;
    bool routing_allowed_for_kind(const std::wstring& kind) const;
    bool kv_reuse_allowed_for_kind(const std::wstring& kind) const;
};
```

The default `allow_kind_fn` and `reuse_kv_kind_fn` accept `L"gguf"` only. The default
`decide_fn` keeps a GGUF base or `CpuOnly` on the CPU model, honours `GpuOnly` when a GPU is
available, and in `Auto` uses the GPU model when `n_tok > token_threshold`.

**Custom routing example:**

```cpp
xllama::RoutingPolicy policy;
policy.decide_fn = [](const xllama::RoutingSettings& s, int n, bool gguf, bool gpu) {
    xllama::RoutingDecision d;
    d.token_count = n;
    d.use_gpu = gpu;
    d.active_model = gpu ? s.gpu_model : s.cpu_model;
    return d;
};
```

**Free-function wrappers** (default behavior):

```cpp
auto& defaults = xllama::default_policy(); // same instance the wrappers use
auto decision = xllama::decide_routing(settings, n_tok, base_is_gguf, gpu_available);
bool allowed = xllama::routing_allowed_for_kind(L"gguf");
bool reuse = xllama::kv_reuse_allowed_for_kind(L"gguf");
```

## Prompt budget

The prompt constants live in the same header. Routing estimates from characters when no
tokenizer is resident; the exact trimmer (`fit_prompt`, `prompt_budget.h`) decides what the
model actually receives.

```cpp
inline constexpr double kEstimatedCharsPerToken = 5.0;       // measured 5.34, errs long
inline constexpr double kEstimatedCharsPerTokenCoding = 3.5; // denser coding text
inline constexpr int kMaxPromptTokens = 1800;                // sized against kDefaultNCtx
inline constexpr int kReservedGenerationTokens = 250;        // reply reserve, fit_prompt's
inline constexpr int kMinSessionNCtx = 512;
inline constexpr int kMaxUnadmittedNCtx = 8192;
```

- `resolve_n_ctx(requested)` applies the catalogue default and floor (0 → `kDefaultNCtx`).
- `session_n_ctx(requested)` is the session's own request (0 → default, no floor).
- `bound_gguf_n_ctx(requested, n_ctx_train)` caps at the model's trained context.
- `bound_unadmitted_n_ctx(requested)` caps a session that no memory admission checked.
- `catalogue_n_ctx(requested, gguf)` is what a catalogue entry asks for before the file is read.
- `max_prompt_tokens_for_n_ctx(n_ctx)` is the estimate ceiling the context puts on a prompt.
- `routing_prompt_tokens(counted, n_ctx)` clamps a count to that ceiling before routing.

`resolve_gguf_gpu_layers(catalogue_layers, knob)` resolves the GPU layer count:
`LocalState\gguf_gpu_layers.txt` wins when present (`kGgufGpuLayersKnobAbsent` = absent), else
the catalogue default.

`role_is_coding(role)` is true only for the catalogue role `coding`; `chars_per_token_for_role`
and `estimate_tokens_from_chars` turn that into a token estimate.
