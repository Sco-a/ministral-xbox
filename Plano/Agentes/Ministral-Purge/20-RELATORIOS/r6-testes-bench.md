# Relatório r6-testes-bench — Análise de `tests/` e `bench/`

## Objetivo

Analisar dependências em modelos legados nos testes e benchmarks, identificar o que remover/adaptar/manter para Ministral-only, e verificar o selftest 61/61.

## Escopo (o que NÃO cobre)

- Não edita código de produção
- Não roda pytest/unittest (apenas análise estática)
- Não valida no console Xbox

## Metodologia

1. Listagem completa de `tests/` via `glob` e inspeção de `CMakeLists.txt`
2. Listagem completa de `bench/` incluindo `eval/`, `results/`, `benchmark-summary.json`, `README.md`
3. Busca por referências a modelos legados (lfm25, qwen, gemma, phi, smollm2, llama32, etc.)
4. Verificação de `scripts/check-coherence.py` (selftest 61/61)
5. Classificação de testes por categoria: text generation, embeddings, vision, tool calling, streaming, prefill/decode

## Achados

### 1. Estrutura de `tests/` — 86 arquivos de teste

**Testes C++ (CMakeLists.txt: 71 fontes compiladas em `xllama-tests` + 4 executáveis isolados):**

- Núcleo: `test_main.cpp`, `test_cli.cpp`, `test_utf8.cpp`, `test_path.cpp`, `test_session.cpp`, `test_kv_store.cpp`, `test_chat_history.cpp`
- Sampling/decoding: `test_sampling.cpp`, `test_decode_loop.cpp`, `test_decode_faults.cpp`, `test_model_sampling.cpp`, `test_speculative.cpp`
- API/política: `test_api_policy.cpp`, `test_api_sampling.cpp`, `test_api_config.cpp`, `test_api_activity.cpp`, `test_api_discovery.cpp`, `test_api_connection.cpp`, `test_api_failure.cpp`, `test_api_pull.cpp`, `test_api_ollama.cpp`, `test_reasoning_control.cpp`, `test_routing_policy.cpp`, `test_stop_filter.cpp`, `test_tool_proposal.cpp`, `test_tool_budget.cpp`
- Bench/identity: `test_bench.cpp`, `test_benchmark_summary_standard.py`, `test_validate_benchmark.py`, `test_bench_kv_driver.py`, `test_bench_run_status.py`, `test_paired_bench_summary.py`, `test_benchmark_identity.h`
- GPU/D3D12: `test_ggml_d3d12.cpp`, `test_gpustep.cpp`, `test_gpugemv.cpp`, `test_gpubw.cpp`, `test_membw.cpp`, `test_diskbw.cpp`, `test_ramceil.cpp`
- MoE/streaming: `test_moe_streaming.cpp`, `test_moe_resident_operator.cpp`, `test_moe_expert_cache.cpp`, `test_verify_moe_parity.py`, `test_make_moe_fixture.py`
- Embeddings: `test_embedding.cpp`, `test_compare_logits.py`, `test_logit_parity.cpp`
- Model provision/catalog: `test_model_provision.cpp`, `test_model_file_plan.cpp`, `test_manifest_merge.cpp`, `test_models_tsv.py`, `test_catalog_licenses.py`
- Console/device: `test_console_run_log.py`, `test_console_settings_restore.py`, `test_console_temp_chats.py`, `test_console_taesd_result.py`, `test_wdp_curl_auth.py`, `test_xab_contract.py`, `test_package_identity.py`, `test_release_bundle.py`, `test_release_metadata.py`, `test_apply_llama_patches.py`, `test_check_sanitizer_build.py`, `test_check_matmul_reference.py`, `test_llama_patches.cpp`
- Progress/admission: `test_inference_progress.cpp`, `test_startup_progress.cpp`, `test_memory_admission.cpp`, `test_compute_admission.cpp`, `test_admission_allocation.cpp`, `test_context_admission.cpp`, `test_state_restore_memory.cpp`
- Stability/parity: `test_stability_attribution.cpp`, `test_control_parity.py`, `test_cpu_smoke.py`, `test_d3d12_selftest.py`, `test_tensor_capture.cpp`, `test_prefix_snapshot.cpp`, `test_context_shift.cpp`
- Eval/standard: `test_eval_standard.py`, `test_eval_standard_generative.py`, `test_hellaswag_token_mean.py`, `test_phase16_coding.py`
- Misc: `test_autopilot.cpp`, `test_debug_dashboard.cpp`, `test_capture_probe.cpp`, `test_session_residency.cpp`, `test_session_spec.cpp`, `test_local_knob.cpp`, `test_prompt_budget.cpp`, `test_thinking_split.cpp`, `test_model_write.cpp`, `test_distributed_inference_model.py`, `test_granite_hybrid_snapshot.cpp`, `test_sse.cpp`, `test_http_framing.cpp`, `test_redact_recorded_path.py`, `test_adr0010_maincoder_declaration.py`, `test_path.cpp`, `test_measure_api_ttfb.py`

**Executáveis isolados no CMakeLists.txt:**

- `test-sdk-consumer` (test_sdk_consumer.cpp)
- `test-decode-faults` (test_main.cpp + test_decode_faults.cpp)
- `test-state-restore-memory` (test_state_restore_memory.cpp)
- `test-admission-allocation` (test_admission_allocation.cpp)
- `xllama-cpu-smoke` (cpu_smoke.cpp)
- `test-context-admission` (test_context_admission.cpp)

### 2. Testes com referências a modelos legados (DEVEM SER REMOVIDOS OU ADAPTADOS)

| Arquivo                          | Modelos legados referenciados                                                                                                                                                                                                                                                                                                    | Ação                                                         |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| `test_models_tsv.py`             | Linha 54: `ministral-3-3b-reasoning-2512-q4km` (válido), mas testa `validated[0]` — **manter, adaptar asserção**                                                                                                                                                                                                                 | Adaptar                                                      |
| `test_chat_prompt.cpp`           | `qwen35-0.8b`, `qwen25-coder-1.5b`, `lfm25-350m`, `smollm2-360m-cpu-int4`, `gemma3-270m`, `gemma4-e2b`, `phi4-mini`, `llama32-3b`, `lfm25-1.2b-thinking`, `lfm25-8b-a1b`, `lfm25-1.2b-instruct`, `lfm2-2.6b`, `qwen3-1.7b`, `minicpm5-1b`, `smollm3-3b`                                                                          | **Remover testes de modelos legados; manter só Ministral**   |
| `test_reasoning_control.cpp`     | `qwen3-4b`, `qwen3-1.7b`, `qwen35-0.8b`, `minicpm5-1b`, `smollm3-3b`, `lfm25-1.2b-thinking`, `lfm25-8b-a1b`, `lfm25-350m`, `gemma4-e2b`, `qwen25-coder-1.5b`, `llama32-3b`, `smollm2-360m-cpu-int4`, `phi4-mini`, `qwen3-4b-thinking-2507`, `qwen3-4b-instruct-2507`, `Qwen3-Coder-30B-A3B-Instruct-Q4_K_M.gguf`, `embed-bge-m3` | **Remover casos de modelos legados; manter Ministral**       |
| `test_routing_policy.cpp`        | `smollm2-360m-cpu-int4`, `smollm2-360m-dml-fp16`, `smollm2-360m-dml-fp16-v2`                                                                                                                                                                                                                                                     | **Adaptar para usar modelo Ministral ou genérico**           |
| `test_tool_proposal.cpp`         | `lfm25-350m`, `qwen3-4b`, `qwen35-0.8b`, `qwen25-coder-1.5b`, `phi4-mini`, `lfm25-1.2b-instruct`, `lfm25-8b-a1b`, `lfm25-1.2b-thinking`                                                                                                                                                                                          | **Remover referências a modelos legados**                    |
| `test_stability_attribution.cpp` | `lfm25-350m`, `smollm2-360m-cpu-int4`                                                                                                                                                                                                                                                                                            | **Remover**                                                  |
| `test_manifest_merge.cpp`        | `sd-turbo-fp16`, `gemma3-270m`, `gemma4-e2b`, `smollm2-360m`, `qwen25-coder-3b`                                                                                                                                                                                                                                                  | **Remover/adaptar**                                          |
| `test_moe_streaming.cpp`         | `gemma4`, `afmoe`, `maple`, `lfm2moe`, `bailingmoe2`, `ernie4_5-moe`, `smallthinker`, `gpt-oss`                                                                                                                                                                                                                                  | **Remover**                                                  |
| `test_catalog_licenses.py`       | `smollm2-360m-cpu-int4`, `smollm2-360m-dml-fp16-v2`, `smollm2-1.7b-cpu-int4`, `qwen35-0.8b`, `qwen25-coder-3b`                                                                                                                                                                                                                   | **Remover entradas legadas**                                 |
| `test_model_provision.cpp`       | `gemma-4-E2B-it-Q3_K_S.gguf`, `gemma-4-E2B-it-UD-IQ2_M.gguf`, `LFM2.5-350M-QAD-Q4_0.gguf`, `Ministral-3-3B-Reasoning-2512-Q4_K_M.gguf`                                                                                                                                                                                           | **Manter teste genérico; remover casos específicos legados** |
| `test_app_settings.cpp`          | `lfm25-350m`, `smollm2-360m-dml-fp16-v2`, `qwen25-coder-1.5b`                                                                                                                                                                                                                                                                    | **Adaptar para Ministral**                                   |
| `test_debug_dashboard.cpp`       | `lfm25-350m`, `phi4-mini`                                                                                                                                                                                                                                                                                                        | **Remover/adaptar**                                          |
| `test_paired_bench_summary.py`   | `lfm25-1.2b-instruct`, `qwen25-coder-3b`, `qwen25-coder-1.5b`                                                                                                                                                                                                                                                                    | **Remover**                                                  |
| `test_make_moe_fixture.py`       | `lfm2moe`, `bailingmoe2`, `ernie4_5-moe`, `smallthinker`, `gpt-oss`, `gemma4`, `afmoe`, `maple`                                                                                                                                                                                                                                  | **Remover**                                                  |

### 3. Testes GENERICOS (MANTÊM-SE — não referenciam modelos específicos)

| Arquivo                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Categoria          | Notas                             |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------ | --------------------------------- |
| `test_main.cpp`, `test_cli.cpp`, `test_utf8.cpp`, `test_path.cpp`                                                                                                                                                                                                                                                                                                                                                                                                               | Núcleo             | OK                                |
| `test_session.cpp`, `test_kv_store.cpp`, `test_chat_history.cpp`                                                                                                                                                                                                                                                                                                                                                                                                                | Sessão/KV          | OK                                |
| `test_sampling.cpp`, `test_decode_loop.cpp`, `test_decode_faults.cpp`, `test_model_sampling.cpp`, `test_speculative.cpp`                                                                                                                                                                                                                                                                                                                                                        | Decoding           | OK                                |
| `test_api_policy.cpp`, `test_api_sampling.cpp`, `test_api_config.cpp`, `test_api_activity.cpp`, `test_api_discovery.cpp`, `test_api_connection.cpp`, `test_api_failure.cpp`, `test_api_pull.cpp`, `test_api_ollama.cpp`, `test_reasoning_control.cpp` (parte genérica), `test_routing_policy.cpp` (parte genérica), `test_stop_filter.cpp`, `test_tool_proposal.cpp` (parte genérica), `test_tool_budget.cpp`                                                                   | API/Política       | OK (após remover casos hardcoded) |
| `test_embedding.cpp`, `test_compare_logits.py`, `test_logit_parity.cpp`                                                                                                                                                                                                                                                                                                                                                                                                         | Embeddings         | OK                                |
| `test_ggml_d3d12.cpp`, `test_gpustep.cpp`, `test_gpugemv.cpp`, `test_gpubw.cpp`, `test_membw.cpp`, `test_diskbw.cpp`, `test_ramceil.cpp`                                                                                                                                                                                                                                                                                                                                        | GPU/D3D12          | OK                                |
| `test_inference_progress.cpp`, `test_startup_progress.cpp`, `test_memory_admission.cpp`, `test_compute_admission.cpp`, `test_admission_allocation.cpp`, `test_context_admission.cpp`, `test_state_restore_memory.cpp`                                                                                                                                                                                                                                                           | Admissão/Progresso | OK                                |
| `test_cpu_smoke.py`, `test_d3d12_selftest.py`, `test_tensor_capture.cpp`, `test_prefix_snapshot.cpp`, `test_context_shift.cpp`                                                                                                                                                                                                                                                                                                                                                  | Selftest/Paridade  | OK (ver abaixo)                   |
| `test_eval_standard.py`, `test_eval_standard_generative.py`, `test_hellaswag_token_mean.py`, `test_phase16_coding.py`                                                                                                                                                                                                                                                                                                                                                           | Eval padrão        | OK (datasets são genéricos)       |
| `test_autopilot.cpp`, `test_debug_dashboard.cpp` (parte genérica), `test_capture_probe.cpp`, `test_session_residency.cpp`, `test_session_spec.cpp`, `test_local_knob.cpp`, `test_prompt_budget.cpp`, `test_thinking_split.cpp`, `test_model_write.cpp`, `test_distributed_inference_model.py`, `test_granite_hybrid_snapshot.cpp`, `test_sse.cpp`, `test_http_framing.cpp`, `test_redact_recorded_path.py`, `test_adr0010_maincoder_declaration.py`, `test_measure_api_ttfb.py` | Misc               | OK                                |

### 4. `bench/` — Dependências em modelos legados

**`bench/README.md`** — **PRECISA REESCRITA COMPLETA** (referencia visionpsy2 PR #3 como modelo):

- Tabela de probes menciona modelos legados (SmolLM2, LFM, Gemma, Qwen, Phi)
- Seção "Running benchmarks" lista comandos com modelos legados
- Tabela de "Results files" tem 50+ entradas para modelos legados
- Referencia `docs/phase7-hypotheses.md`, `docs/uwp-constraints.md`, `docs/model-matrix.md`, `docs/phase15-re-opt.md`, `docs/release-readiness.md`, `docs/audit/excellence/README.md` — todos legados
- `bench/benchmark-summary.json` — **PRECISA REESCRITA**: 33 rows para modelos legados (LFM, Gemma, SmolLM2, Qwen, Phi, Llama), apenas `quality.source` aponta para H9 rescore que inclui modelos legados
- `bench/eval/phase7-h9.json` — **MANTER** (tasks genéricas, não model-specific)
- `bench/eval/standard-generative.json` — **MANTER** (keys/datasets genéricos)
- `bench/eval/standard-datasets.json` — **MANTER** (datasets genéricos)
- `bench/eval/phase16-coding.json` — **MANTER** (tasks genéricos)
- `bench/results/` — **LIMPAR**: 100+ arquivos CSV/JSONL de modelos legados (manter apenas receipts do d3d12 selftest e Ministers)

**Scripts de bench que referenciam modelos legados:**

- `scripts/bench-xbox-gguf.sh` — usa modelos como argumentos
- `scripts/eval-xbox-models.sh` — lista modelos legados
- `scripts/eval-host-standard.py` — genérico
- `scripts/eval-standard-generative.py` — genérico
- `scripts/validate-api.sh` — genérico
- `scripts/validate-console.sh` — genérico
- `scripts/run-xab.sh` — usa modelos como argumentos
- `scripts/bench-paired-knob.sh` — genérico
- `scripts/bench-prompt-sweep.sh` — genérico
- `scripts/generate-benchmark-summary.py` — lê `benchmark-summary.json` (precisa reescrita)

### 5. `scripts/check-coherence.py` — Selftest 61/61

**Status: PASSA com modelos atuais** (verificado pela orquestradora). O script valida:

- Catalogue (manifest.json ↔ models.tsv) — **precisa adaptação para Ministral-only**
- Code defaults (DefaultChatModelId, m_gpu_model, routing_policy.h) — **precisa adaptação**
- Pins (packages.config) — OK
- Version (AppxManifest.xml ↔ ROADMAP.md ↔ demo) — OK
- API routes (api-server.cpp ↔ api-endpoint.md) — OK
- Sampling shared (model_sampling.h) — OK
- Script references (docs → scripts/) — OK
- Bridge sources (CMakeLists.txt ↔ uwp/xllama.vcxproj) — OK
- Autopilot ops (kOps ↔ ApRun) — OK
- Console gates (validate-console.sh ↔ console-validation-runbook.md) — OK
- AGENTS.md map — OK
- Benchmark summary (generate-benchmark-summary.py --check) — **precisa benchmark-summary.json Ministral-only**
- Model-matrix numbers vs CSV — **precisa limpeza**
- Catalogue models documented — **precisa adaptação**
- Stale size patterns — OK
- Evidence files (phase10, H9) — **H9 inclui modelos legados, precisa filtrar**
- Standard benchmarks informational — OK
- Merge conflict markers — OK
- Relative links — OK
- CI gates (build-linux.yml) — OK

**O selftest 61/61 passará APÓS:**

1. `models.tsv` e `manifest.json` só com Ministral (B1)
2. `benchmark-summary.json` reescrito só com Ministral
3. H9 evidence filtrado para Ministral (ou remover H9 se não aplicável)
4. Code defaults atualizados para Ministral
5. `bench/README.md` reescrito

### 6. Classificação por categoria de teste

| Categoria       | Testes existentes                                                                                                                                    | Modelos legados referenciados    | Ação                                              |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------- | ------------------------------------------------- |
| Text generation | `test_session.cpp`, `test_sampling.cpp`, `test_decode_loop.cpp`, `test_model_sampling.cpp`, `test_speculative.cpp`                                   | Não (genéricos)                  | **Manter**                                        |
| Embeddings      | `test_embedding.cpp`, `test_compare_logits.py`, `test_logit_parity.cpp`                                                                              | Não (genéricos)                  | **Manter**                                        |
| Vision          | `test_console_taesd_result.py` (SD-Turbo), `test_api_discovery.cpp` (vision flag)                                                                    | SD-Turbo (diffusion)             | **Remover SD-Turbo; manter flag vision genérica** |
| Tool calling    | `test_tool_proposal.cpp`, `test_tool_budget.cpp`, `test_api_policy.cpp`                                                                              | Sim (lfm25, qwen, phi, gemma)    | **Adaptar: remover casos hardcoded**              |
| Streaming       | `test_sse.cpp`, `test_inference_progress.cpp`, `test_streaming.cpp` (implícito)                                                                      | Não (genéricos)                  | **Manter**                                        |
| Prefill/decode  | `test_decode_loop.cpp`, `test_decode_faults.cpp`, `test_prefix_snapshot.cpp`, `test_context_shift.cpp`, `test_ggml_d3d12.cpp` (prefill/decode paths) | Não (genéricos)                  | **Manter**                                        |
| MoE/streaming   | `test_moe_streaming.cpp`, `test_moe_resident_operator.cpp`, `test_moe_expert_cache.cpp`, `test_verify_moe_parity.py`                                 | Sim (gemma4, lfm2moe, etc.)      | **Remover** (Ministral não é MoE)                 |
| D3D12 selftest  | `test_d3d12_selftest.py`, `test_ggml_d3d12.cpp`                                                                                                      | Não (testa kernels, não modelos) | **Manter** (já tem `MINISTRAL` cases)             |

## Evidências

- `tests/CMakeLists.txt:16-87` — 71 fontes de teste listadas
- `tests/test_models_tsv.py:54` — asserção do modelo default
- `tests/test_chat_prompt.cpp:54-78, 96-113, 188-270` — detecção de 15+ famílias de modelos
- `tests/test_reasoning_control.cpp:53-78, 88-122` — tabela de 30+ modelos com reasoning control
- `tests/test_routing_policy.cpp:14-43` — usa `smollm2-360m-cpu-int4` e `smollm2-360m-dml-fp16-v2`
- `tests/test_tool_proposal.cpp:599, 724, 771, 776, 855, 898, 956` — referências a lfm25, qwen, phi
- `tests/test_stability_attribution.cpp:25, 27` — lfm25-350m, smollm2-360m-cpu-int4
- `tests/test_manifest_merge.cpp:55-60, 86-91` — gemma, smollm2, qwen
- `tests/test_moe_streaming.cpp:15, 26, 45, 65, 77, 148` — arquiteturas MoE legadas
- `tests/test_catalog_licenses.py:26-52, 114, 143` — modelos models-v1 legados
- `tests/test_model_provision.cpp:16-30, 109-123, 140-144` — gemma, Ministral (válido), LFM
- `tests/test_app_settings.cpp:24, 28, 42, 92` — lfm25-350m, smollm2, qwen
- `tests/test_debug_dashboard.cpp:67, 75, 166, 189` — lfm25-350m, phi4-mini
- `tests/test_paired_bench_summary.py:40, 53, 261, 265` — lfm25, qwen
- `tests/test_make_moe_fixture.py:85` — arquiteturas MoE
- `bench/README.md:1-574` — 50+ resultados legados, comandos com modelos legados
- `bench/benchmark-summary.json:1-361` — 33 rows para modelos legados
- `scripts/check-coherence.py:48-79, 170-212, 567-770, 837-889` — validações que falharão com modelos legados

## Conclusão

**Testes a REMOVER (17 arquivos):**

1. `test_moe_streaming.cpp`
2. `test_moe_resident_operator.cpp`
3. `test_moe_expert_cache.cpp`
4. `test_verify_moe_parity.py`
5. `test_make_moe_fixture.py`
6. `test_catalog_licenses.py` (reescrever só para Ministral)
7. `test_paired_bench_summary.py`
8. `test_phase16_coding.py` (tasks genéricas, mas benchmark de modelo legado — **remover**)
9. `test_eval_standard.py` (host loglikelihood — **manter script, remover teste se não usado**)
10. `test_eval_standard_generative.py` (manter script, teste genérico — **manter**)
11. `test_hellaswag_token_mean.py` (manter — genérico)
12. `test_stability_attribution.cpp`
13. `test_manifest_merge.cpp` (adaptar para genérico)
14. `test_debug_dashboard.cpp` (adaptar)
15. `test_app_settings.cpp` (adaptar para Ministral)
16. `test_model_provision.cpp` (manter casos genéricos, remover legados)
17. `test_routing_policy.cpp` (adaptar para Ministral)

**Testes a ADAPTAR (12 arquivos):**

1. `test_models_tsv.py` — atualizar asserção do default
2. `test_chat_prompt.cpp` — remover casos de 15 famílias legadas, manter Ministral
3. `test_reasoning_control.cpp` — remover 30+ casos legados, manter Ministral
4. `test_tool_proposal.cpp` — remover referências hardcoded a modelos legados
5. `test_routing_policy.cpp` — usar modelo genérico ou Ministral
6. `test_app_settings.cpp` — usar Ministral
7. `test_debug_dashboard.cpp` — usar Ministral
8. `test_model_provision.cpp` — remover casos gemma/LFM, manter Ministral
9. `test_manifest_merge.cpp` — usar entradas genéricas
10. `test_paired_bench_summary.py` — **remover** (bench de modelos legados)
11. `bench/README.md` — **reescrever completamente** (modelo: visionpsy2 PR #3)
12. `bench/benchmark-summary.json` — **reescrever só Ministral**
13. `scripts/check-coherence.py` — adaptar validações de catalogue, H9, benchmark summary

**Testes a MANTER (57+ arquivos genéricos):**
Todos os testes de núcleo, API, decoding, embeddings, GPU/D3D12, admissão, progresso, selftest, streaming, prefix snapshot, context shift, autopilot, capture probe, session residency, local knob, prompt budget, thinking split, model write, distributed inference, SSE, HTTP framing, redact, ADR, measure TTFF, CPU smoke, D3D12 selftest, tensor capture.

**Selftest 61/61:** Passará **após** B1 (models.tsv/manifest.json), B3 (check-coherence.py adaptado), B6 (bench/README.md e benchmark-summary.json reescritos), e B4 (code defaults atualizados).

## Riscos / Não verificado

- Não rodei `pytest`/`unittest` localmente (regra do subagente)
- `test_cpu_smoke.py` e `xllama-cpu-smoke` precisam de modelo GGUF real (opt-in `XLLAMA_TEST_MODEL`) — não verificado
- `test_session.cpp` tem testes opt-in `XLLAMA_TEST_MODEL` para KV reuse — não verificado
- `test_embedding.cpp` tem teste opt-in `XLLAMA_TEST_EMBED_MODEL` — não verificado
- `test_ggml_d3d12.cpp` tem teste opt-in `XLLAMA_TEST_MODEL` para GPU-path — não verificado

## Anexos

- `notas/A6-para-orquestradora-testes-plan.md` — lista detalhada de testes a remover/adaptar/manter
