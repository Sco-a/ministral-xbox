# Model Selection Checklist

> **SSOT for the model catalogue and backend selection.** The catalogue data
> lives in [`models.tsv`](../models.tsv), the shipped catalogue;
> `uwp/models/manifest.json` is a legacy fallback the build does not deploy; this file
> is the narrative source of truth for limits, licensing, backend routing, and
> "add your own model". Performance numbers live in [`benchmarks.md`](benchmarks.md).

Models are made by their authors and used under their own licences. Most download
directly from the author's or a community quantizer's Hugging Face repository;
a few converted builds download from this repository's `models-v1` release, and
their upstream licences apply (see each model's source card). xllama doesn't
sell models or apps. Design limits for what the catalogue may contain are in
[CONTRIBUTING.md](../CONTRIBUTING.md#model-catalogue-design-limits).

Operational criteria for choosing or evaluating a model for the xllama UWP build
(Xbox One S Developer Mode). This build runs GGUF models through llama.cpp
only (D3D12 on console).

## Hard limits (must pass)

| Constraint                              | Limit                                                                       | Source                       |
| --------------------------------------- | --------------------------------------------------------------------------- | ---------------------------- |
| Format                                  | GGUF (`*.gguf`)                                                             | llama.cpp requirement        |
| On-disk size (single `.gguf` file)      | No per-file limit on GGUF (Developer Mode is 90 GB, `uwp-constraints.md §9`) | `uwp-constraints.md §9`      |
| Peak working set (One S Developer Mode) | ≤ 3584 MiB measured (`uwp-constraints.md §7`)                               | `uwp-constraints.md §7`      |
| Quantization                            | Q3_K_S / Q4_K_M / Q4_K_S preferred; Q2_M / IQ2_M risky (EOG on long prompts) | `benchmarks.md`              |
| Licence                                 | Must permit redistribution; verify before mirroring                         | Each model's source card     |

## Selection sequence

1. Identify a candidate (Hugging Face, etc.). Confirm format is GGUF (`.gguf`).
2. Download locally:
   ```bash
   huggingface-cli download <repo-id> --local-dir models/<name>
   ```
3. Check on-disk size against the Developer Mode disk budget (90 GB, `uwp-constraints.md §9`):
   ```bash
   du -sm models/<name>
   ```
4. Provision it on the console — either add a catalogue entry (see
   "Add your own model" below) and let the app download it, or upload directly:
   ```bash
   source ~/.config/xllama/xbox-env
   PFN=$(./scripts/deploy.sh pfn)
   ./scripts/deploy.sh upload-dir models/<name>/ "$PFN" "models\\<name>"
   ```
5. Launch and check the log:
   ```bash
   ./scripts/deploy.sh get-log
   ```
6. Benchmark and compare against the current baseline:
   ```bash
   ./bench-xbox-gguf.sh <model-name> --hardware xbox-one-s --runs 3 --out bench/results/ministral-validation.csv
   ```
   Store results in a campaign-specific CSV under `bench/results/`.

## Reference: tested models (GGUF, llama.cpp, D3D12)

| Model                          | Quant    | Disk size | Status                                                        |
| ------------------------------ | -------- | --------- | ------------------------------------------------------------- |
| Ministral 3 3B Reasoning 2512  | Q4_K_M   | ~2.15 GB  | ✅ **Default chat** (`ministral-3-3b-reasoning-2512-q4km`)    |
| Ministral 3 3B Instruct 2512   | Q4_K_M   | ~2.15 GB  | ✅ Experimental (`ministral-3-3b-instruct-2512-q4km`)         |
| Ministral 3 3B Reasoning mmproj| Q8_0     | ~0.45 GB  | ✅ Vision sidecar (`ministral-3-3b-reasoning-2512-q4km.mmproj`) |

All other legacy models (LFM, Qwen, Gemma, Phi, SmolLM, embeddings, diffusion, MoE, speculative, LoRA, research) have been removed from the catalogue.

## Add your own model (manifest override, no reinstall)

Downloaded catalogue files may declare a lowercase `sha256` value alongside
`filename`, `remote`, and `approx_bytes`. xllama verifies that digest against
the staged file before replacing an existing model and before writing the
`.complete` marker. Missing hashes remain supported only for legacy/custom
Developer Mode provisioning. The signed-catalogue build (`XLLAMA_STORE_SKU`) rejects a
catalogue without a valid signature envelope and any download entry without a
SHA-256 pin; the Developer Mode release build accepts an unsigned catalogue (a
signature, if present, is still verified).

The Settings ComboBox is populated from the model catalogue. A
`LocalState\manifest.json` uploaded via Device Portal is **merged per entry**
into the bundled catalogue (`uwp/model-downloader.cpp`, `LoadModelManifest`):
a same-name entry replaces the bundled one, new names are appended, and
bundled entries you don't mention stay available — so a minimal override file
with just your model is enough, and it keeps working when the bundled
catalogue grows:

1. Write a manifest with just your entry (or copy `uwp/models/manifest.json`):

   ```json
   {
     "models": [
       {
         "name": "my-model-dir",
         "display": "My Model (GGUF · CPU)",
         "kind": "gguf",
         "hf_base_url": "https://example.com/base/url",
         "files": [{ "filename": "model.gguf", "approx_bytes": 123456789 }]
       }
     ]
   }
   ```

   This build runs GGUF models only, so a model the app can load uses `"kind": "gguf"` and a `.gguf` file.

   With `hf_base_url` set, the app downloads `<hf_base_url>/<remote or filename>`
   for each file on selection. Without it, the entry expects the directory at
   `LocalState\models\<name>` (Device Portal upload) or USB `E:\xllama\models\<name>`.
   Optional fields: `kind` (`"gguf"` default; `"diffusion"` entries feed the
   Image dialog and are hidden from the chat picker); `n_ctx` (session context size,
   `0`/omit = shipping default 2048; coding models use `4096`); `role`
   (`""` or `"coding"` — denser prompt-token estimate + coding system default on
   the LAN API); and per-file `remote` (the flat asset name in the release when
   `filename` carries a subpath, e.g. `"filename": "unet/model.onnx"` +
   `"remote": "sd-turbo-fp16_unet_model.onnx"`). Per-file `role` marks a pin as
   `weight` / `data` (counts for installed-model verification) or `licence` /
   `notice` / `sidecar` (fetched on their own). When `role` is omitted, the
   documented filename default in `model_file_plan.h` applies: a basename stem
   of license / licence / notice / readme / copying / authors / copyright is a
   sidecar; everything else is a weight. `files[].role` is not the entry-level
   `role` (`coding` / `embedding`). Adding or changing a licence or notice
   row must not invalidate already-verified weights.

2. Upload the override and (if needed) the model files:

   ```bash
   source ~/.config/xllama/xbox-env
   PFN=$(./scripts/deploy.sh pfn)
   ./scripts/deploy.sh upload-file my-manifest.json "$PFN" ""   # rename to manifest.json first
   ./scripts/deploy.sh upload-dir ./my-model-dir/ "$PFN" "models\\my-model-dir"
   ```

3. Restart the app: the ComboBox now shows the new entry.

Constraints: `model.gguf` must fit the Developer Mode disk budget (90 GB, `uwp-constraints.md §9`) and peak working set (≤ 3584 MiB on One S, `uwp-constraints.md §7`). Quantization Q3_K_S / Q4_K_M preferred.

### Coding model entry (GGUF)

**Design (SSOT structure):** [architecture.md](./architecture.md) — catalogue
session policy + "inference surfaces". **No third backend.** Coding is chat on
the existing GGUF/`Session`/`ChatFormat` path with optional catalogue knobs.

```json
{
  "models": [
    {
      "name": "my-coding-model",
      "display": "My Coding Model (GGUF · CPU · coding)",
      "kind": "gguf",
      "role": "coding",
      "n_ctx": 4096,
      "hf_base_url": "https://huggingface.co/unsloth/My-Model-GGUF/resolve/main",
      "files": [
        {
          "filename": "My-Model-Q4_K_M.gguf",
          "approx_bytes": 986048032
        }
      ]
    }
  ]
}
```

| Field            | Effect                                                                                                                                         | Non-effect                                                                                                                                                 |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `role: "coding"` | Routing estimate 3.5 chars/token                                                                                                               | Does **not** rewrite Settings system prompt; does not pick backend/template; the LAN empty-`system` fill is the same `kDefaultSystemPrompt` for every role |
| `n_ctx: 4096`    | Session + routing ceiling (`resolve_n_ctx` / `max_prompt_tokens_for_n_ctx`)                                                                    | Does not change sampling or routing (GGUF has no EP routing)                                                                                               |
| Chat template    | `chat_format_for` by family — Qwen2.5-Coder = ChatML without Qwen3 no-think prefill; Granite 4.x = `ChatFormatKind::Granite` | Qwen3 only gets empty-`thinking` via `model_is_qwen3`                                                                                                     |

**Best practices before shipping a new GGUF (any role):**

1. Host **Release** smoke (`xllama-cli --chat --greedy`) — coherent output, peak RSS.
2. Console headless (`bench-xbox-gguf.sh`, set `--ctx` if non-default) → `bench/results/`.
3. Only then: a `models.tsv` row + inventory line in [model-matrix.md](./model-matrix.md).
4. Numbers go only through `benchmark-summary.json` → `generate-benchmark-summary.py`.
5. Prefer 0.5–3B Q3/Q4 on One S; reject 7B+ interactive for BW reasons.

**Shipped (Ministral product):** Ministral 3B (Instruct/Reasoning Q4_K_M) only.

### Runtime LoRA entry (GGUF only)

A `kind: "gguf"` entry can load a llama.cpp LoRA adapter without merging it
into the base model. Put both files in the same catalogue directory and declare
the adapter with `lora`; `lora_scale` is optional and defaults to `1.0`:

```json
{
  "models": [
    {
      "name": "my-model-lora",
      "display": "My Model + LoRA",
      "kind": "gguf",
      "lora": "adapter.gguf",
      "lora_scale": 1.0,
      "files": [
        { "filename": "model.gguf", "approx_bytes": 123456789 },
        { "filename": "adapter.gguf", "approx_bytes": 1234567 }
      ]
    }
  ]
}
```

The runtime resolves `lora` relative to `LocalState\models\<name>`. The base
file should be named `model.gguf`: when a directory contains both base and
adapter GGUFs, backend discovery deliberately prefers `model.gguf` over
`adapter.gguf`. Runtime LoRA is supported only by the llama.cpp/GGUF backend.

### Licensing notes (Ministral)

**Ministral 3B (Instruct/Reasoning 2512):** Apache-2.0 (unsloth GGUF). The
unsloth GGUF is Apache-2.0 — LICENSE + NOTICE downloaded alongside from the
Hugging Face repo.

The mmproj sidecar (`mmproj-Q8_0.gguf`) is from `ggml-org/Ministral-3-3B-Reasoning-2512-GGUF` (MIT).

**Licence files** are downloaded at runtime and pinned in `LICENSES/` by SHA-256
(`check-coherence.py` validates the pins).

### Why these limits

The disk and GPU limits derive from the UWP sandbox on Xbox consoles in Developer Mode.
This document records only observed behavior at the application boundary. See
`uwp-constraints.md §7` (GPU pool) and `uwp-constraints.md §9` (disk budget) for
what we measure. Do not treat any claim about the internal Xbox OS partition layout
as authoritative unless backed by a Microsoft source.