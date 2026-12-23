# Gaps encontrados pelo A7 — Para ação da Orquestradora

## Features INTEIRAS a remover (não cobertas por B1-B6)

### 1. Diffusion (SD-Turbo) — REMOVER COMPLETO

- `include/xllama/diffusion/request.h` — pasta inteira `include/xllama/diffusion/`
- `include/xllama/diffusion/residency.h`
- `include/xllama/stability_attribution.h` (linha 275 do AGENTS.md)
- `uwp/MainPage.h:151` — comment "Image generation UX"
- `uwp/mainpage-internal.h:26-27` — includes diffusion headers
- `uwp/model-downloader.h:78` — kind "diffusion"
- `scripts/measure-diffusion-coexistence.sh`
- `scripts/console_taesd_result.py`
- `demo/demo-script.json:94-98` — op `generate_image`
- `demo/demo-showcase-script.json:36-41` — op `generate_image`
- `tests/test_console_taesd_result.py`
- `bench/README.md` — seção TAESD

### 2. ORT GenAI / DirectML Backend — REMOVER COMPLETO

- `include/xllama/routing_policy.h` — todo o arquivo (ORT-only routing)
- `include/xllama/api_discovery.h:101,123,155` — campos `kind` "ort-genai"/"diffusion"
- `include/xllama/api_pull_policy.h:48` — check `kind != "gguf" && != "ort-genai"`
- `include/xllama/session.h:48,68,129,175,337,347` — ORT session logic
- `include/xllama/inference_params.h:290` — ORT cancellation
- `include/xllama/session_spec.h:128` — `gguf = false` = ORT
- `include/xllama/sampling.h:33-34,53` — ORT sampler parity
- `include/xllama/model_provision.h:70-71,78,88,91,103,117` — ORT config/graph
- `include/xllama/inference_progress.h:142` — ORT AppendTokenSequences
- `include/xllama/logit_dump.h:5` — ORT + llama.cpp
- `include/xllama/chat_prompt.h:136` — ORT decode loop
- `include/xllama/platform.h:60` — ORT profiling
- `uwp/model-downloader.h:77-78,85,161,163` — kind "ort-genai"/"diffusion"
- `uwp/inference-bridge.h:95,100` — Diffusion pipeline ORT DirectML
- `src/bridge/llama_gpu.h:14` — include speculative (relacionado)
- `bench/README.md:124-126` — backend field values ort-genai-cpu/dml
- `scripts/check-uwp-sources.py` — provavelmente valida fontes ORT

### 3. Embeddings — REMOVER COMPLETO

- `include/xllama/embedding.h` — arquivo inteiro
- `include/xllama/api_discovery.h:84,124,130,156,162,172-173` — embeddings fields
- `include/xllama/api_pull_policy.h:29,52,58` — hardcoded embedding models
- `include/xllama/routing_policy.h:179-185` — role_is_embedding
- `include/xllama/api_policy.h:373` — embeddings comment
- `include/xllama/ggml_d3d12.h:194,197,220,224` — embedding placement
- `include/xllama/api_ollama.h:47,49` — ollama_chat_model embedding
- `models.tsv:34-35` — embed-bge-m3, embed-nomic-v2-moe
- `manifest.json:414-444` — embed-bge-m3, embed-nomic-v2-moe entries
- `scripts/validate-embedding.py`
- `tests/test_embedding.cpp`
- `uwp/api-server.cpp:2721` — embed-bge-m3 hardcoded
- `uwp/model-downloader.h:154` — embeddings comment

### 4. MoE Streaming — REMOVER COMPLETO

- `include/xllama/moe_streaming.h` — arquivo inteiro
- `include/xllama/moe_expert_cache.h` — arquivo inteiro
- `include/xllama/diskbw.h:7,12` — MoE weight streaming comments
- `include/xllama/api_pull_policy.h:27-28` — nomic-embed-text-v2-moe hardcoded
- `include/xllama/chat_prompt.h:70,72,153` — model_is_olmoe, Olmoe enum
- `src/bridge/moe_streaming.cpp` — arquivo inteiro
- `src/bridge/moe_streaming.cpp:22` — arch "gemma4" hardcoded
- `scripts/make-moe-fixture.py`
- `scripts/replay-moe-cache.py`
- `scripts/verify-moe-parity.py`
- `scripts/measure-nctx-sweep.sh` — pode testar MoE
- `tests/test_moe_streaming.cpp`
- `tests/test_moe_expert_cache.cpp`
- `tests/test_moe_resident_operator.cpp`
- `tests/test_verify_moe_parity.py`
- `tests/test_make_moe_fixture.py`
- `bench/results/phase15-moe-console.csv`
- `bench/results/2026-11-16-moe-8b/`
- `docs/superpowers/plans/2026-11-24-moe-engineering-program.md`
- `docs/research/moe-upstream-readiness.md`
- `docs/research/moe-streaming-candidates.md`

### 5. Speculative Decoding — REMOVER COMPLETO

- `include/xllama/speculative.h` — arquivo inteiro
- `include/xllama/inference_params.h:123` — speculative field
- `include/xllama/inference_progress.h:65` — speculative jump comment
- `include/xllama/session.h:66` — speculative field
- `src/bridge/llama_gpu.h:14` — include speculative.h
- `src/bridge/decode_loop.h:12,124,151,233,540` — speculative logic
- `uwp/inference-bridge.h:71` — speculative opt-in comment
- `scripts/analyze-spec-pregate.py`
- `scripts/bench-spec-pregate.sh`
- `scripts/bench-spec-w2-console.sh`
- `scripts/bench-spec-w2.sh`
- `scripts/bench-paired-knob.sh` — pode testar speculative
- `tests/test_speculative.cpp`
- `bench/results/phase15-spec-*.csv`
- `docs/phase15-re-opt.md` — seção speculative

### 6. LoRA Adapters — REMOVER COMPLETO

- `include/xllama/session.h:46-50` — lora_path, lora_scale
- `include/xllama/inference_params.h:119-121` — lora_path, lora_scale
- `include/xllama/session_spec.h:131-132,166-173,191` — LoRA fields
- `include/xllama/llama_raii.h:37-46` — LlamaAdapterLoraPtr
- `include/xllama/debug_dashboard.h:66,92,182,280` — lora_path display
- `include/xllama/kv_store.h:72` — LoRA fingerprint
- `include/xllama/model_provision.h:102` — LoRA comment
- `include/xllama/path_utils.h:39` — LoRA comment
- `uwp/model-downloader.h:88-94` — lora, lora_scale fields

### 7. Research Channel / Zenodo / DOI — REMOVER COMPLETO

- `paper/` — pasta inteira
- `.zenodo.json` — arquivo
- `CITATION.cff` — arquivo
- `scripts/build-research-package.py`
- `scripts/release-research.py`
- `scripts/zenodo-deposit.py`
- `scripts/build-release-bundle.py`
- `.github/workflows/release-research.yml` — workflow inteiro
- `tests/test_research_package.py`
- `tests/test_release_bundle.py`
- `tests/test_xab_contract.py`
- `tests/test_make_shape_gguf.py`
- `bench/benchmark-summary.json` — pode ter research metadata

### 8. Distributed Inference / SSD MoE — REMOVER COMPLETO

- `src/bridge/model-distributed-inference.py`
- `tests/test_distributed_inference_model.py`
- `docs/superpowers/plans/2026-11-24-moe-engineering-program.md`
- `docs/research/moe-upstream-readiness.md`
- `docs/adr/0015-distributed-experts-and-ssd.md`
- `docs/adr/0014-distributed-transport-and-failure.md`
- `docs/adr/0013-upstream-rpc-and-placement.md`
- `docs/adr/0012-distributed-scope-and-coordinator.md`

## Arquivos/pastas no root para ação

| Path                                                    | Ação                                        | Responsável sugerido                  |
| ------------------------------------------------------- | ------------------------------------------- | ------------------------------------- |
| `paper/`                                                | REMOVER                                     | Orquestradora (fora de B1-B6)         |
| `.zenodo.json`                                          | REMOVER                                     | Orquestradora                         |
| `CITATION.cff`                                          | REMOVER                                     | Orquestradora                         |
| `demo/`                                                 | REESCREVER (só Ministral, sem diffusion)    | B4 (uwp/código) ou novo agente        |
| `LICENSES/`                                             | LIMPAR (remover SmolLM2, Qwen3.5, SD-Turbo) | B5 (diretório local) ou orquestradora |
| `patches/0007-lfm2-undeclared-tool-calls-in-auto.patch` | REVISAR/REMOVER (LFM2-specific)             | B4 ou orquestradora                   |
| `patches/0008-mtmd-embed-dedup.patch`                   | REVISAR/REMOVER (SmolVLM/LFM2)              | B4 ou orquestradora                   |
| `release.toml`                                          | VERIFICAR versioning                        | Orquestradora                         |

## Contradições DOC vs CÓDIGO para corrigir

| Arquivo      | Linha | Problema                                             | Correção                                                              |
| ------------ | ----- | ---------------------------------------------------- | --------------------------------------------------------------------- |
| `AGENTS.md`  | 16-19 | Diz "ORT/DML removed" mas código tem                 | Atualizar para refletir realidade ANTES da limpeza, ou remover código |
| `AGENTS.md`  | 218   | Diz diffusion "disabled in this fork" mas está ativo | Corrigir                                                              |
| `README.md`  | 7-11  | Omite embeddings, diffusion, ORT                     | Simplificar para Ministral-only                                       |
| `ROADMAP.md` | 59-68 | Prioridade 4 expande catálogo/MoE                    | Reescrever para Ministral-only                                        |

## Hardcoded model references no core (B4 deve cobrir)

| Arquivo                              | Linhas                           | Referências                             |
| ------------------------------------ | -------------------------------- | --------------------------------------- |
| `include/xllama/chat_prompt.h`       | 44,53,72,81,105                  | 5 funções `model_is_*`                  |
| `include/xllama/reasoning_control.h` | 8,26,61,140,229                  | `model_is_thinking` em lógica           |
| `include/xllama/tool_template.h`     | 45                               | `model_is_thinking` default             |
| `include/xllama/api_discovery.h`     | 128,161                          | `model_is_thinking`                     |
| `include/xllama/api_pull_policy.h`   | 27-29,52,58                      | Hardcoded embedding models              |
| `include/xllama/routing_policy.h`    | 179-185,273-303,343,392,437      | Role embedding, DML allowlist, KV gates |
| `src/bridge/chat_prompt.cpp`         | 61,66,78,108,130,150,216,316,382 | Implementação `model_is_*`              |
| `src/bridge/gpustep.cpp`             | 31,33,35                         | Retorna nomes legados                   |
| `src/bridge/moe_streaming.cpp`       | 22                               | Arch "gemma4"                           |
| `uwp/api-server.cpp`                 | 1805,2721                        | `model_is_smolvlm`, `embed-bge-m3`      |
| `uwp/model-downloader.cpp`           | 1132                             | `sd-turbo-fp16`                         |

## Testes para REMOVER (B6 deve cobrir + extras)

| Teste                                       | Feature         |
| ------------------------------------------- | --------------- |
| `tests/test_moe_streaming.cpp`              | MoE             |
| `tests/test_moe_expert_cache.cpp`           | MoE             |
| `tests/test_moe_resident_operator.cpp`      | MoE             |
| `tests/test_verify_moe_parity.py`           | MoE             |
| `tests/test_make_moe_fixture.py`            | MoE             |
| `tests/test_embedding.cpp`                  | Embeddings      |
| `tests/test_speculative.cpp`                | Speculative     |
| `tests/test_console_taesd_result.py`        | Diffusion/TAESD |
| `tests/test_distributed_inference_model.py` | Distributed     |
| `tests/test_granite_hybrid_snapshot.cpp`    | Granite model   |
| `tests/test_phase16_coding.py`              | Phase 16        |
| `tests/test_research_package.py`            | Research        |
| `tests/test_release_bundle.py`              | Research        |
| `tests/test_xab_contract.py`                | XAB multi-model |
| `tests/test_make_shape_gguf.py`             | Shape GGUF      |

## CI/Workflows para adaptar (B3 deve cobrir + extras)

| Arquivo                                  | Problema                                                     |
| ---------------------------------------- | ------------------------------------------------------------ |
| `.github/workflows/build-linux.yml:125`  | Roda `test_verify_moe_parity.py`, `test_make_moe_fixture.py` |
| `.github/workflows/build-linux.yml:130`  | Roda `pithos_parity.py` (MoE?)                               |
| `.github/workflows/build-linux.yml:149`  | `build-research-package.py --check`                          |
| `.github/workflows/build-linux.yml:182`  | `test_distributed_inference_model.py`                        |
| `.github/workflows/build-linux.yml:185`  | Lista longa de testes legados                                |
| `.github/workflows/build-linux.yml:200`  | `check-coherence.py` (tem hardcoded legados)                 |
| `.github/workflows/release-research.yml` | **REMOVER workflow inteiro**                                 |

## Scripts para adaptar/remover

| Script                                     | Ação                                                                                          |
| ------------------------------------------ | --------------------------------------------------------------------------------------------- |
| `scripts/check-coherence.py`               | Remover hardcoded `smollm2-360m-dml-fp16-v2`, validação diffusion, `docs/technical-report.md` |
| `scripts/measure-diffusion-coexistence.sh` | REMOVER                                                                                       |
| `scripts/console_taesd_result.py`          | REMOVER                                                                                       |
| `scripts/build-research-package.py`        | REMOVER                                                                                       |
| `scripts/release-research.py`              | REMOVER                                                                                       |
| `scripts/zenodo-deposit.py`                | REMOVER                                                                                       |
| `scripts/make-moe-fixture.py`              | REMOVER                                                                                       |
| `scripts/replay-moe-cache.py`              | REMOVER                                                                                       |
| `scripts/verify-moe-parity.py`             | REMOVER                                                                                       |
| `scripts/bench-spec-*.sh`                  | REMOVER                                                                                       |
| `scripts/eval-xbox-models.sh`              | Atualizar exemplos para Ministral only                                                        |

## Docs adicionais para remover (além de B2)

| Arquivo                                         | Motivo                                           |
| ----------------------------------------------- | ------------------------------------------------ |
| `docs/community-forks.md`                       | Forks comunidade                                 |
| `docs/release-readiness.md`                     | Store SKU                                        |
| `docs/design-decisions.md`                      | Decisões features legadas                        |
| `docs/reuse-in-a-game.md`                       | Positioning jogos                                |
| `docs/positioning.md`                           | Comparação Series S/X                            |
| `docs/recommended-config.md`                    | Configs modelos legados                          |
| `docs/benchmarks.md` + `benchmarks-charts.html` | Dados multi-modelo                               |
| `docs/uwp-constraints.md`                       | Seções DML/ORT/GPU routing                       |
| `docs/api-endpoint.md`                          | Documenta embeddings, diffusion, pull, reasoning |
| `bench/README.md`                               | Backends ORT/DML, probes multi-modelo, XAB       |

---

**Próximo passo sugerido:** Orquestradora cria agentes adicionais ou expande escopo de B3/B4/B6 para cobrir estes gaps, ou cria agentes específicos para:

- A8: Core cleanup (include/, src/ — remoção diffusion/ORT/MoE/speculative/LoRA/embeddings)
- A9: CI/Scripts cleanup (check-coherence.py, build-linux.yml, scripts legados)
- A10: Tests cleanup (remoção testes MoE/embedding/speculative/TAESD/distributed/research)
- A11: Docs deep cleanup (bench/README.md, api-endpoint.md, uwp-constraints.md, api docs)
- A12: Demo/Scripts/Patches/LICENSES cleanup
