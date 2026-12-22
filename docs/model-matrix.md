# Model matrix — xllama inventory

**SSOT for "what have we tested / shipped / rejected" across text models.**
Performance _numbers_ for comparison rows remain generated in
[benchmarks.md](./benchmarks.md) from `bench/results/` +
`bench/benchmark-summary.json`. This page owns **status, roles, catalogue
ids, templates, licenses, and campaign notes** — not runtime contracts.

| Concern                                                        | Home                                                                                  |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Structure (`n_ctx`, `role`, ChatFormat, out-of-scope surfaces) | [architecture.md](./architecture.md)                                                  |
| How to add / select models                                     | [model-selection.md](./model-selection.md)                                            |
| Catalogue data                                                 | [`../models.tsv`](../models.tsv) (runtime; generated from `uwp/models/manifest.json`) |
| Tok/s tables                                                   | [benchmarks.md](./benchmarks.md) only                                                 |

Last updated: **2026-12-22**. Ministral 3B (Instruct/Reasoning Q4_K_M) is the sole product model.

## How to read the columns

| Column              | Meaning                                                                                                  |
| ------------------- | -------------------------------------------------------------------------------------------------------- |
| **Catalogue**       | Id in `uwp/models/manifest.json` (`—` = not shipped)                                                     |
| **Status**          | `shipping` / `catalogue` / `campaign-only` / `host-smoke` / `rejected`                                   |
| **Console metrics** | Xbox One S Developer Mode (no project measurements on Series X; see [benchmarks.md](./benchmarks.md)) |
| **H9**              | Deterministic 8-task suite (`2026-09-30-h9-rescore.jsonl`), temperature 0                                |
| **Template**        | `chat_format_for` selection                                                                              |
| **Role**            | Catalogue `role` (`coding` → denser token estimate + coding system default)                              |
| **n_ctx**           | Session context (0/omit → `kDefaultNCtx` 2048)                                                           |

Host figures are **not comparable** to console tok/s (different CPU, build type,
and thermal). They only prove _load + generate + template_.

---

## A. Shipping / catalogue text models (console)

### A1. Console-validated performance (One S)

Headline metrics match the generated table in [benchmarks.md](./benchmarks.md).
All rows below are **CPU-bound decode** (llama.cpp on D3D12 backend).

| Model                          | Catalogue                                | Params | Quant   | Backend  | Prefill | Decode | Peak MiB | H9    | Template       | Role | n_ctx | Evidence          |
| ------------------------------ | ---------------------------------------: | -----: | ------- | -------- | ------: | -----: | -------: | ----- | -------------- | ---- | ----: | ----------------- |
| Ministral 3 3B Reasoning 2512  | `ministral-3-3b-reasoning-2512-q4km`     | 3B     | Q4_K_M  | D3D12    | ~92     | ~12.1  | ~3071    | 6/8*  | Mistral/Ministral | —    | 2048 | One S validation  |
| Ministral 3 3B Instruct 2512   | `ministral-3-3b-instruct-2512-q4km`      | 3B     | Q4_K_M  | D3D12    | ~92     | ~12.1  | ~3071    | —     | Mistral/Ministral | —    | 2048 | One S validation  |

*H9 score for Ministral Reasoning to be filled after console validation run.

Notes:
- The Ministral 3B Reasoning variant is the **default chat model** (first `validated` row in `models.tsv`).
- The Ministral 3B Instruct variant is **experimental** (catalogue only, not default).
- Both share the same Q4_K_M quantization (~2.15 GB) and the Ministral chat template (Mistral official).
- Vision: the Reasoning model has an mmproj sidecar (`ministral-3-3b-reasoning-2512-q4km.mmproj`, Q8_0, 0.45 GB) for multimodal chat.

---

## B. Withdrawn / not shipped

| Model                 | Catalogue                      | Reason                              |
| --------------------- | ------------------------------ | ----------------------------------- |
| `qwen25-coder-3b`     | withdrawn                      | Non-commercial research licence     |

All other legacy models (LFM, Qwen, Gemma, Phi, SmolLM, embeddings, diffusion, MoE, speculative, LoRA, research) have been removed from the catalogue and codebase as of the Ministral product purge (2026-12-22).

---

## C. Capability matrix by architecture class

`can_shift` is a **runtime** property (`llama_memory_can_shift` && `n_swa == 0`) and
the app logs it on every load (`[xllama] session: can_shift=…`), so this column is
measured per GGUF arch instead of inferred from the family name.

| Arch class           | Examples in tree      | KV shift | KV tail rewind | ORT | GGUF | Notes |
| -------------------- | --------------------- | -------- | -------------- | --- | ---- | ----- |
| Ministral (dense)    | Ministral 3B          | yes      | yes            | no  | yes  |       |

---

## D. Product roles (picker intent)

| Role              | Catalogue id                                  | Product note                          |
| ----------------- | --------------------------------------------- | ------------------------------------- |
| Default chat      | `ministral-3-3b-reasoning-2512-q4km`          | First launch (product model)          |
| Experimental chat | `ministral-3-3b-instruct-2512-q4km`           | Catalogue only, not default           |
| Vision            | `ministral-3-3b-reasoning-2512-q4km.mmproj`   | Sidecar mmproj Q8_0 for multimodal    |

---

## E. Gaps still open

1. **H9 score for Ministral Reasoning** — to be measured on Xbox One S during console validation.
2. **Peak memory / decode tok/s on One S** — to be measured during console validation.
3. **Prefill / TTFT on One S** — to be measured during console validation.

---

## See also

- Generated tok/s table → [benchmarks.md](./benchmarks.md)
- Catalogue data → [`../uwp/models/manifest.json`](../uwp/models/manifest.json)
- Selection / add-your-own → [model-selection.md](./model-selection.md)
- Runtime structure → [architecture.md](./architecture.md)