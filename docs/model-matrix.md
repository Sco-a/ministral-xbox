# Model matrix: Ministral inventory

**SSOT for status and roles of the models in this product.** Performance
_numbers_ for comparison rows remain generated in [benchmarks.md](./benchmarks.md)
from `bench/results/` + `bench/benchmark-summary.json`. This page owns
**status, roles, catalogue ids, templates and licences**, not runtime
contracts.

| Concern                                                        | Home                                                 |
| -------------------------------------------------------------- | ---------------------------------------------------- |
| Structure (`n_ctx`, `role`, ChatFormat, out-of-scope surfaces) | [architecture.md](./architecture.md)                 |
| How to add / select models                                     | [model-selection.md](./model-selection.md)           |
| Catalogue data                                                 | [`../models.tsv`](../models.tsv) (shipped catalogue) |
| Tok/s tables                                                   | [benchmarks.md](./benchmarks.md) only                |

Last updated: **2026-12-23**. Ministral 3B (Instruct/Reasoning Q4_K_M) is the
product model.

**Status** vocabulary: `validated`, `experimental`, `default`.

- `validated`: checked against a reference on the console.
- `experimental`: loads and runs, downloaded only when named.
- `default`: the first validated catalogue row.

## How to read the columns

| Column        | Meaning                                              |
| ------------- | ---------------------------------------------------- |
| **Catalogue** | Id in `models.tsv` (`-` = no separate catalogue row) |
| **Status**    | See the vocabulary above                             |
| **Quant**     | GGUF quantization of the pinned file                 |
| **Role**      | What the app uses the entry for                      |
| **Template**  | `chat_format_for` selection                          |
| **n_ctx**     | Session context (0/omit means `kDefaultNCtx`, 2048)  |

Host figures are **not comparable** to console tok/s (different CPU, build type
and thermal state). They only prove load + generate + template.

## A. Shipping / catalogue models

| Model                           | Catalogue                                   | Quant  | Status         | Role             | Template          | n_ctx | Notes                                              |
| ------------------------------- | ------------------------------------------- | ------ | -------------- | ---------------- | ----------------- | ----: | -------------------------------------------------- |
| Ministral 3 3B Reasoning 2512   | `ministral-3-3b-reasoning-2512-q4km`        | Q4_K_M | `validated`    | Default chat     | Mistral/Ministral |  2048 | First validated row in `models.tsv`; `default`     |
| Ministral 3 3B Reasoning mmproj | `ministral-3-3b-reasoning-2512-q4km.mmproj` | Q8_0   | `validated`    | Vision projector | n/a               |     - | Sidecar of the Reasoning model; downloaded with it |
| Ministral 3 3B Instruct 2512    | `ministral-3-3b-instruct-2512-q4km`         | Q4_K_M | `experimental` | Alternative chat | Mistral/Ministral |  2048 | Catalogue only, not the default                    |

Notes:

- The Reasoning variant is the **default chat model**.
- The Instruct variant is **experimental**: it loads and runs, and is only
  downloaded when named.
- Both weight files are Q4_K_M, about 2.15 GB each. The projector is 0.45 GB.
- No model file ships in the MSIX; the app downloads and verifies it at runtime.

## C. Capability matrix by architecture class

`can_shift` is a **runtime** property (`llama_memory_can_shift` && `n_swa == 0`)
and the app logs it on every load, so it is measured per GGUF arch instead of
inferred from the family name.

| Arch class        | Examples in tree | KV shift         | KV tail rewind   | Backend | Notes                                                    |
| ----------------- | ---------------- | ---------------- | ---------------- | ------- | -------------------------------------------------------- |
| Ministral (dense) | Ministral 3B     | runtime property | runtime property | GGUF    | Logged on load; no separate console receipt is committed |

## D. Product roles (picker intent)

| Role              | Catalogue id                                | Product note                       |
| ----------------- | ------------------------------------------- | ---------------------------------- |
| Default chat      | `ministral-3-3b-reasoning-2512-q4km`        | First launch (product model)       |
| Experimental chat | `ministral-3-3b-instruct-2512-q4km`         | Catalogue only, not default        |
| Vision            | `ministral-3-3b-reasoning-2512-q4km.mmproj` | Sidecar mmproj Q8_0 for multimodal |

## E. Gaps still open

1. **H9 score for Ministral Reasoning** on the Xbox One S: not committed yet.
2. **Peak memory, decode tok/s and TTFT** on the One S: not committed yet.
3. **Prefill** on the One S: not committed yet.

No number is listed here until it has a receipt under `bench/results/` and a
row in [benchmarks.md](./benchmarks.md). The measurement procedure is in
[console-validation-runbook.md](./console-validation-runbook.md).

## See also

- Generated tok/s table: [benchmarks.md](./benchmarks.md)
- Catalogue data: [`../models.tsv`](../models.tsv)
- Selection / add-your-own: [model-selection.md](./model-selection.md)
- Runtime structure: [architecture.md](./architecture.md)
