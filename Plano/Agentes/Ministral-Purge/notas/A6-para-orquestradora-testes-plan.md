# A6 → Orquestradora: Plano de Testes e Benchmarks

## Resumo executivo

86 arquivos em `tests/`, 50+ em `bench/`. Ministral-only exige: **remover 17 testes**, **adaptar 12**, **manter 57+**. `bench/README.md` e `benchmark-summary.json` precisam reescrita completa. Selftest 61/61 passa após B1+B3+B6.

---

## TESTES A REMOVER (17 arquivos — hardcoded a modelos legados / MoE / benchmarks legados)

| #   | Arquivo                                | Motivo                                                                                                                               |
| --- | -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| 1   | `tests/test_moe_streaming.cpp`         | Testa arquiteturas MoE (gemma4, lfm2moe, etc.) — Ministral não é MoE                                                                 |
| 2   | `tests/test_moe_resident_operator.cpp` | MoE resident operator — remover                                                                                                      |
| 3   | `tests/test_moe_expert_cache.cpp`      | MoE expert cache — remover                                                                                                           |
| 4   | `tests/test_verify_moe_parity.py`      | Verificador de paridade MoE — remover                                                                                                |
| 5   | `tests/test_make_moe_fixture.py`       | Gera fixtures MoE — remover                                                                                                          |
| 6   | `tests/test_catalog_licenses.py`       | Valida licenças de 5 modelos models-v1 legados — **reescrever só Ministral**                                                         |
| 7   | `tests/test_paired_bench_summary.py`   | Bench A/B de lfm25-1.2b / qwen25-coder — remover                                                                                     |
| 8   | `tests/test_phase16_coding.py`         | Tasks genéricas mas benchmark de modelo legado (phase16 scouting) — remover                                                          |
| 9   | `tests/test_eval_standard.py`          | Host loglikelihood lane (#597) — script genérico, mas teste valida spec com datasets; **manter script, avaliar se teste necessário** |
| 10  | `tests/test_stability_attribution.cpp` | Hardcoded `lfm25-350m`, `smollm2-360m-cpu-int4` — remover                                                                            |
| 11  | `tests/test_manifest_merge.cpp`        | Entradas base: sd-turbo, gemma3, gemma4, smollm2, qwen25-coder — **adaptar para genérico ou remover**                                |
| 12  | `tests/test_debug_dashboard.cpp`       | Hardcoded `lfm25-350m`, `phi4-mini` — adaptar para Ministral                                                                         |
| 13  | `tests/test_app_settings.cpp`          | Hardcoded `lfm25-350m`, `smollm2-360m-dml-fp16-v2`, `qwen25-coder-1.5b` — adaptar para Ministral                                     |
| 14  | `tests/test_model_provision.cpp`       | Casos gemma-4, LFM, Ministral — **manter casos genéricos, remover legados**                                                          |
| 15  | `tests/test_routing_policy.cpp`        | Usa `smollm2-360m-cpu-int4` e `smollm2-360m-dml-fp16-v2` — adaptar para Ministral/genérico                                           |
| 16  | `bench/README.md`                      | **REESCRITA COMPLETA** — 50+ resultados legados, comandos com modelos legados, refs a docs legados                                   |
| 17  | `bench/benchmark-summary.json`         | **REESCRITA COMPLETA** — 33 rows para modelos legados (LFM, Gemma, SmolLM2, Qwen, Phi, Llama)                                        |

---

## TESTES A ADAPTAR (12 arquivos — remover casos hardcoded, manter lógica genérica)

| #   | Arquivo                            | O que mudar                                                                                                                                                                                                                                |
| --- | ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1   | `tests/test_models_tsv.py:54`      | Asserção `validated[0] == 'ministral-3-3b-reasoning-2512-q4km'` — **manter, já correto**                                                                                                                                                   |
| 2   | `tests/test_chat_prompt.cpp`       | Remover 15+ famílias em `model_is_qwen`, `model_is_qwen3`, `model_is_gemma`, `model_is_gemma4`, `model_is_llama`, `model_is_phi`, `model_is_granite`, `model_is_smollm3`, `model_is_thinking`, `chat_format_for` — **manter só Ministral** |
| 3   | `tests/test_reasoning_control.cpp` | Tabela `Row rows[]` com 30+ modelos — **manter só Ministral (reasoning e instruct)**                                                                                                                                                       |
| 4   | `tests/test_tool_proposal.cpp`     | Referências a `lfm25-350m`, `qwen3-4b`, `qwen35-0.8b`, `qwen25-coder-1.5b`, `phi4-mini`, `lfm25-1.2b-instruct`, `lfm25-8b-a1b`, `lfm25-1.2b-thinking` — **remover, usar genérico**                                                         |
| 5   | `tests/test_routing_policy.cpp`    | Settings `cpu_model`/`gpu_model` = smollm2 — **trocar para Ministral ou genérico**                                                                                                                                                         |
| 6   | `tests/test_app_settings.cpp`      | JSON de exemplo e asserções com modelos legados — **trocar para Ministral**                                                                                                                                                                |
| 7   | `tests/test_debug_dashboard.cpp`   | `resident_model_id = "lfm25-350m"`, `ticket.model("phi4-mini")` — **trocar para Ministral**                                                                                                                                                |
| 8   | `tests/test_model_provision.cpp`   | Casos `gemma-4-E2B-it-Q3_K_S.gguf`, `gemma-4-E2B-it-UD-IQ2_M.gguf`, `LFM2.5-350M-QAD-Q4_0.gguf` — **remover, manter só genérico + Ministral**                                                                                              |
| 9   | `tests/test_manifest_merge.cpp`    | Entradas base/override com modelos legados — **usar IDs genéricos**                                                                                                                                                                        |
| 10  | `scripts/check-coherence.py`       | Linhas 48-79 (catalogue), 170-212 (code defaults), 567-770 (model-matrix/benchmark), 837-889 (H9 evidence) — **adaptar para Ministral-only**                                                                                               |
| 11  | `bench/README.md`                  | Reescrita seguindo visionpsy2 PR #3 (bench/README.md final lá)                                                                                                                                                                             |
| 12  | `bench/benchmark-summary.json`     | Apenas rows de Ministral (text + vision mmproj), `quality.source` = H9 filtrado ou remover se não aplicável                                                                                                                                |

---

## TESTES A MANTER (57+ arquivos — genéricos, sem modelo hardcoded)

**Núcleo / Sessão / KV:**

- `test_main.cpp`, `test_cli.cpp`, `test_utf8.cpp`, `test_path.cpp`
- `test_session.cpp`, `test_kv_store.cpp`, `test_chat_history.cpp`
- `test_session_residency.cpp`, `test_session_spec.cpp`

**Decoding / Sampling:**

- `test_sampling.cpp`, `test_decode_loop.cpp`, `test_decode_faults.cpp`
- `test_model_sampling.cpp`, `test_speculative.cpp`
- `test_stop_filter.cpp`, `test_thinking_split.cpp`

**API / Política / Tools:**

- `test_api_policy.cpp`, `test_api_sampling.cpp`, `test_api_config.cpp`
- `test_api_activity.cpp`, `test_api_discovery.cpp`, `test_api_connection.cpp`
- `test_api_failure.cpp`, `test_api_pull.cpp`, `test_api_ollama.cpp`
- `test_reasoning_control.cpp` (parte genérica), `test_routing_policy.cpp` (parte genérica)
- `test_tool_proposal.cpp` (parte genérica), `test_tool_budget.cpp`
- `test_sse.cpp`, `test_http_framing.cpp`

**Embeddings / Paridade:**

- `test_embedding.cpp`, `test_compare_logits.py`, `test_logit_parity.cpp`

**GPU / D3D12 / Bandwidth:**

- `test_ggml_d3d12.cpp`, `test_gpustep.cpp`, `test_gpugemv.cpp`
- `test_gpubw.cpp`, `test_membw.cpp`, `test_diskbw.cpp`, `test_ramceil.cpp`

**Admissão / Progresso / Memória:**

- `test_inference_progress.cpp`, `test_startup_progress.cpp`
- `test_memory_admission.cpp`, `test_compute_admission.cpp`
- `test_admission_allocation.cpp`, `test_context_admission.cpp`
- `test_state_restore_memory.cpp`, `test_prefix_snapshot.cpp`
- `test_context_shift.cpp`, `test_tensor_capture.cpp`

**Selftest / CPU smoke:**

- `test_cpu_smoke.py`, `test_d3d12_selftest.py` (já tem `MINISTRAL` cases)
- `test_ggml_d3d12.cpp` (kernels, não modelos)

**Eval padrão (datasets/tasks genéricos):**

- `test_eval_standard_generative.py` (IFEval/GSM8K checks — genérico)
- `test_hellaswag_token_mean.py` (regra llama-perplexity — genérico)
- `test_phase16_coding.py` — **REMOVER** (benchmark de modelo legado, não tasks)

**Misc:**

- `test_autopilot.cpp`, `test_capture_probe.cpp`
- `test_local_knob.cpp`, `test_prompt_budget.cpp`
- `test_model_write.cpp`, `test_distributed_inference_model.py`
- `test_granite_hybrid_snapshot.cpp`
- `test_redact_recorded_path.py`, `test_adr0010_maincoder_declaration.py`
- `test_measure_api_ttfb.py`, `test_apply_llama_patches.py`
- `test_check_sanitizer_build.py`, `test_check_matmul_reference.py`
- `test_llama_patches.cpp`, `test_package_identity.py`
- `test_release_bundle.py`, `test_release_metadata.py`
- `test_console_run_log.py`, `test_console_settings_restore.py`
- `test_console_temp_chats.py`, `test_wdp_curl_auth.py`
- `test_xab_contract.py`

**Executáveis isolados (CMakeLists.txt):**

- `test-sdk-consumer`, `test-decode-faults`, `test-state-restore-memory`
- `test-admission-allocation`, `xllama-cpu-smoke`, `test-context-admission`

---

## BENCH/ — AÇÕES NECESSÁRIAS

| Item                                    | Ação                                                                                                                                             |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `bench/README.md`                       | **REESCREVER** — modelo: visionpsy2 PR #3 `bench/README.md` (só probes genéricos, prompts genéricos, Ministral-only)                             |
| `bench/benchmark-summary.json`          | **REESCREVER** — apenas rows de Ministral (text + vision), remover `standard` section ou manter vazio, `quality.source` = H9 filtrado ou remover |
| `bench/eval/phase7-h9.json`             | **MANTER** — tasks genéricas, não model-specific                                                                                                 |
| `bench/eval/standard-generative.json`   | **MANTER** — keys/datasets genéricos                                                                                                             |
| `bench/eval/standard-datasets.json`     | **MANTER** — datasets genéricos                                                                                                                  |
| `bench/eval/phase16-coding.json`        | **MANTER** — tasks genéricas                                                                                                                     |
| `bench/results/`                        | **LIMPAR** — remover 100+ CSVs/JSONL de modelos legados; manter apenas `d3d12-selftest-*.csv` e receipts                                         |
| `scripts/generate-benchmark-summary.py` | Funciona com novo `benchmark-summary.json` — sem mudança                                                                                         |
| `scripts/check-coherence.py`            | Verifica `generate-benchmark-summary.py --check` — passará com JSON reescrito                                                                    |

---

## SELFTEST 61/61 — PRÉ-REQUISITOS PARA PASSAR

O `scripts/check-coherence.py` executa ~61 checks. Passará **após**:

1. **B1 concluído**: `models.tsv` e `manifest.json` só com Ministral (2 entries + mmproj)
2. **B3 concluído**: `check-coherence.py` adaptado (catalogue validation, code defaults, H9 evidence, benchmark summary)
3. **B6 concluído**: `bench/README.md` e `benchmark-summary.json` reescritos
4. **B4 concluído**: Code defaults (`DefaultChatModelId`, `m_gpu_model`, `routing_policy.h`) apontam para Ministral

**Checks que FALHAM hoje com modelos legados:**

- `catalogue omits withdrawn models` (linha 77) — modelos legados ainda no manifest
- `DefaultChatModelId` (linha 181) — aponta para primeiro validated (hoje Ministral OK, mas manifest tem outros)
- `m_gpu_model` (linha 198) — `smollm2-360m-dml-fp16-v2` não estará no manifest
- `dml_text_model_ok` (linha 204) — allowlist hardcoded smollm2
- `benchmark summary --check` (linha 578) — `benchmark-summary.json` tem modelos legados
- `decode headlines code-doc aligned` (linha 607) — números de modelos legados
- `model-matrix numbers match phase14-console.csv` (linha 704) — CSV tem modelos legados
- `model-matrix documents all catalogue models` (linha 733) — modelos legados no manifest
- `H9 scores match docs` (linha 875) — `expect_h9` tem 10 modelos legados
- `standard benchmarks informational` (linha 889) — `quality.source` aponta para H9 com legados

---

## ORDEM SUGERIDA DE EXECUÇÃO

1. **B1** entrega `models.tsv`/`manifest.json` Ministral-only
2. **B4** atualiza code defaults (`DefaultChatModelId`, `m_gpu_model`, `routing_policy.h`)
3. **B3** adapta `check-coherence.py` (remove validações de legados, atualiza H9/benchmark)
4. **B6** (este relatório) — remove/adapta testes, reescreve `bench/README.md` e `benchmark-summary.json`
5. Rodar `python3 scripts/check-coherence.py` — deve dar 0 errors
6. Compilar e rodar `ctest` / `pytest` local — confirmar 0 falhas

---

## DÚVIDAS PARA ORQUESTRADORA

1. **`test_eval_standard.py`**: Manter ou remover? O script `eval-host-standard.py` é genérico e útil; o teste valida parsing do output do llama-perplexity. **Recomendo manter** (genérico).
2. **H9 para Ministral**: O Ministral 3B Reasoning tem H9 medido? Se não, `quality.source` no `benchmark-summary.json` deve apontar para quê? **Remover seção `quality` ou criar H9 mínimo?**
3. **`test_phase16_coding.py`**: Tasks são genéricas e úteis para regression de coding. **Manter tasks, remover teste de benchmark?** Ou mover tasks para `bench/eval/` genérico?
4. **Vision bench**: Ministral tem mmproj (vision). `bench/README.md` deve incluir probe de vision? **Sim, seguir visionpsy2 PR #3.**
5. **`test_catalog_licenses.py`**: Reescrever só para Ministral (2 entries: model + mmproj) ou remover? **Reescrever mínimo.**
