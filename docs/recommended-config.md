# Recommended configurations (Xbox One S, this fork)

Fork settings for the Xbox One S: Ministral 3B is the default model and inference is
llama.cpp only. Upstream Series S measurements are history and are not repeated here. Product
limits live in [uwp-constraints.md](uwp-constraints.md), the catalogue in
[model-selection.md](model-selection.md), and the performance table in
[benchmarks.md](benchmarks.md).

## Runtime pins (do not drift)

| Package      | Version     | File                                  |
| ------------ | ----------- | ------------------------------------- |
| ORT/DirectML | not shipped | `uwp/packages.config` (CppWinRT only) |

Chat GPU inside XAML historically required the **#2280** patched `onnxruntime-genai.dll`. This
fork ships no ORT/DirectML runtime at all: the `-PatchedGenAI`/`-PatchedOrt` build switches and
the vendor patch scripts were removed with the lane, and plain
`./scripts/build-uwp.ps1 -Backend unified` is the whole recipe. Upstream:
[microsoft/onnxruntime-genai#2280](https://github.com/microsoft/onnxruntime-genai/pull/2280)
(historical).

## UWP build variants

| Variant                | CI artifact / command              | When to use                        |
| ---------------------- | ---------------------------------- | ---------------------------------- |
| **unified** (shipping) | `xllama-appx` from `build-uwp.yml` | GGUF via llama.cpp on D3D12        |
| **llamacpp**           | `xllama-appx-llamacpp`             | Bench A/B only — not for end users |

Both UWP lanes compile ggml with `GGML_USE_CPU_REPACK` (the repacked-weight GEMM path). On
Linux, `XLLAMA_NATIVE_OPT=ON` opts into host-tuned `-march=native` builds; the default is
portable AVX2.

## Chat models

The catalogue is the SSOT ([model-selection.md](model-selection.md)). Its current entries:

| Use case              | Catalogue `id`                              | Status              | Notes                                              |
| --------------------- | ------------------------------------------- | ------------------- | -------------------------------------------------- |
| **Default chat**      | `ministral-3-3b-reasoning-2512-q4km`        | validated (default) | Reasons by default; 2048 context; D3D12 GPU layers |
| **Vision projector**  | `ministral-3-3b-reasoning-2512-q4km.mmproj` | validated           | Comes with the Reasoning model (image input)       |
| **Experimental chat** | `ministral-3-3b-instruct-2512-q4km`         | experimental        | Answers directly, without a reasoning phase        |

The manifest carries sampling for the chat entries: `temperature` 0.15 and `top_p` 0.95; the
other fields keep the `sampling.h` defaults (`top_k` 40, repetition penalty 1.1). A request that
sets no sampling value gets the model's own. No Ministral console campaign is committed yet, so
no decode figure is claimed here; see [benchmarks.md](benchmarks.md).

GGUF thread default: llama.cpp auto-detect is capped at **6** on console
(`detect_threads_llama`). `gguf_n_threads.txt` in LocalState overrides the interactive count
(GUI and LAN API) up to 512; `bench_threads.txt` stays bench-only.

## App settings (`LocalState/settings.json`)

Defaults live in code (`DefaultChatModelId` = first validated `models.tsv` row) and in
`app_settings.h`.

| Key                  | Recommended                          | Notes                                                     |
| -------------------- | ------------------------------------ | --------------------------------------------------------- |
| `model`              | `ministral-3-3b-reasoning-2512-q4km` | First-launch default (first validated `models.tsv` row)   |
| `kv_reuse`           | `true`                               | Turn-2 prefill reuse (persistent `llama_context`)         |
| `routing`            | `0` (CPU)                            | No DirectML text asset; the GGUF model is the only target |
| `gpu_model`          | `(unused)`                           | Nothing ships or downloads for it                         |
| `sampling.*`         | unset                                | Follows the model; set only to override                   |
| `sampling.n_predict` | `512`                                | UI default                                                |

## Linux development

```bash
./scripts/apply-llama-patches.sh   # once per submodule checkout
cmake --preset linux-test
cmake --build build/linux-test -j$(nproc)
ctest --test-dir build/linux-test --output-on-failure
```

## Bench protocol

- Prompts: `bench/prompts/standard-512.txt`, `long-1k.txt`
- 2+ runs; drop run 1; median runs 2–3
- Console GGUF bench: `./scripts/bench-xbox-gguf.sh`

## Validation checklist

1. Deploy the default **`xllama-appx`** CI artifact (unified, llama.cpp only; version is
   `Major.Minor.Build` from `uwp/AppxManifest.xml` with the **Revision** stamped from the CI run
   number; see `CHANGELOG.md`). Launch the app once before provisioning (LocalState does not
   exist until first launch).
2. Provision models AFTER the install: `install-latest-build.sh` uninstalls first, wiping
   LocalState.
   `./scripts/provision-models.sh --all-test` seeds the Ministral Reasoning model (with its
   mmproj) and the Instruct model.
3. Remove `bench.flag` from LocalState if `install-latest-build.sh --bench` left it behind.
4. Run the automated gate:

   ```bash
   source ~/.config/xllama/xbox-env
   ./scripts/validate-console.sh all   # contracts and the gate list live in console-validation-runbook.md
   ```

5. Manual/debug path: [console-validation-runbook.md](console-validation-runbook.md).
