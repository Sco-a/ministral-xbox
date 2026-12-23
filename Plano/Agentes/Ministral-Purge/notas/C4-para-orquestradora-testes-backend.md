# Notas C4 → Orquestradora: Testes a Adicionar/Verificar

## 1. Testes FALTANDO na lista de REMOÇÃO (Fase 7.1) — quebram build se feature removida

| Arquivo                                  | Feature                           | Linha CMakeLists.txt | Ação                                                             |
| ---------------------------------------- | --------------------------------- | -------------------- | ---------------------------------------------------------------- |
| `tests/test_embedding.cpp`               | Embeddings (Fase 6.3)             | 82                   | **REMOVER**                                                      |
| `tests/test_speculative.cpp`             | Speculative Decoding (Fase 6.5)   | 85                   | **REMOVER**                                                      |
| `tests/test_session_spec.cpp`            | LoRA (session_spec.h) (Fase 6.6)  | 35                   | **VERIFICAR/ADAPTAR** — testa `session_spec` que tem campos LoRA |
| `tests/test_granite_hybrid_snapshot.cpp` | Granite/XAB multi-modelo          | 66                   | **REMOVER** (produto Ministral-only)                             |
| `tests/test_xab_contract.py`             | XAB multi-modelo                  | — (script)           | **REMOVER**                                                      |
| `tests/test_apply_llama_patches.py`      | Patches model-specific (Fase 6.9) | — (script)           | **VERIFICAR** — se patches 0007/0008 removidos, teste quebra     |
| `tests/test_release_metadata.py`         | Research channel (Fase 6.7)       | — (script)           | **REMOVER** (B6 lista como misc OK, mas research vai embora)     |
| `tests/test_package_identity.py`         | Research channel                  | — (script)           | **REMOVER**                                                      |

## 2. Edições OBRIGATÓRIAS em `tests/CMakeLists.txt` (não no plano)

Remover estas linhas do `add_executable(xllama-tests ...)`:

- Linha 26: `test_stability_attribution.cpp` ✅ (já em plano)
- Linha 53: `test_moe_resident_operator.cpp` ✅
- Linha 54: `test_moe_streaming.cpp` ✅
- Linha 55: `test_moe_expert_cache.cpp` ✅
- Linha 82: `test_embedding.cpp` ❌ **FALTANDO**
- Linha 85: `test_speculative.cpp` ❌ **FALTANDO**
- Linha 35: `test_session_spec.cpp` ❌ **VERIFICAR** (pode ficar se remover só campos LoRA)
- Linha 66: `test_granite_hybrid_snapshot.cpp` ❌ **FALTANDO**
- Linha 75: `test_llama_patches.cpp` ❌ **VERIFICAR** (depende de patches)
- Linha 76: `test_debug_dashboard.cpp` ✅ (adaptar, não remover)
- Linha 60: `test_app_settings.cpp` ✅ (adaptar)
- Linha 27: `test_routing_policy.cpp` ✅ (adaptar)
- Linha 33: `test_chat_prompt.cpp` ✅ (adaptar)
- Linha 71: `test_reasoning_control.cpp` ✅ (adaptar)
- Linha 41: `test_tool_proposal.cpp` ✅ (adaptar)
- Linha 51: `test_model_provision.cpp` ✅ (adaptar)
- Linha 43: `test_manifest_merge.cpp` ✅ (adaptar)

**Também remover executáveis isolados se fontes removidas:**

- `test-decode-faults` usa `test_decode_faults.cpp` (mantém)
- `test-state-restore-memory` usa `test_state_restore_memory.cpp` (mantém)
- `test-admission-allocation` usa `test_admission_allocation.cpp` (mantém)
- `xllama-cpu-smoke` usa `cpu_smoke.cpp` (mantém — opt-in)
- `test-context-admission` usa `test_context_admission.cpp` (mantém)

## 3. Adaptações ESPECÍFICAS em `check-coherence.py` (além do plano Fase 4.2)

| Linha(s) | Check                             | Mudança necessária                                                                                                                                                                                  |
| -------- | --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 821-835  | `models.tsv` size closeness       | Substituir lista hardcoded por: `[("ministral-3-3b-reasoning-2512-q4km", 2146)]`                                                                                                                    |
| 880-889  | Standard benchmarks policy        | `benchmark-summary.json` reescrito → `standard` section deve ter Ministral ou ser removida; `quality.source` continua H9 rescore (mas H9 vazio → decidir se mantém gate)                            |
| 607-612  | `recommended-config.md` headlines | Atualizar para números Ministral (ou remover check se não há headlines)                                                                                                                             |
| 920-972  | Relative links                    | Após reescrita dos 9 arquivos, **rodar check e corrigir links quebrados** — não automático                                                                                                          |
| 567-770  | Benchmark summary headlines       | `benchmark-summary.json` só Ministral → números hardcoded (97.3, 39.7, etc.) **devem ser removidos ou substituídos por Ministral**                                                                  |
| 481-531  | Console gates                     | `validate-console.sh` remove gate `taesd` (diffusion) → `gates` set muda; `console-validation-runbook.md` reescrito → `documented` set muda; check deve passar automaticamente se ambos atualizados |

## 4. Testes opt-in — Estratégia necessária (decisão do dono)

| Teste                                    | Var opt-in                | O que testa               | Opções pós-purga                                                                                                 |
| ---------------------------------------- | ------------------------- | ------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `xllama-cpu-smoke` / `test_cpu_smoke.py` | `XLLAMA_TEST_MODEL`       | CPU inference path real   | A) Baixar Ministral no CI (~2 GB, +5 min) B) Criar GGUF sintético mínimo (~10 MB) C) Desabilitar no CI, só local |
| `test_session.cpp` (KV reuse)            | `XLLAMA_TEST_MODEL`       | KV-cache reuse real       | Idem acima                                                                                                       |
| `test_embedding.cpp`                     | `XLLAMA_TEST_EMBED_MODEL` | Embeddings real           | **Feature removida** — teste vai embora junto                                                                    |
| `test_ggml_d3d12.cpp` (GPU path)         | `XLLAMA_TEST_MODEL`       | D3D12 prefill/decode real | Idem acima — **crítico para validação console**                                                                  |

**Recomendação:** Opção B (GGUF sintético) para CI; Opção A (Ministral real) para validação console manual. Documentar em `33-DECISOES-DO-DONO.md`.

## 5. Selftest 61/61 — Checks que PRECISAM de ação explícita (não automáticos)

| Check                                        | Por que não automático                                      | Ação                                                                 |
| -------------------------------------------- | ----------------------------------------------------------- | -------------------------------------------------------------------- |
| Benchmark summary headlines (linhas 607-612) | Números hardcoded de modelos legados                        | Substituir por Ministral ou remover                                  |
| `models.tsv` size closeness (linhas 821-835) | 4 modelos hardcoded                                         | Deixar só Ministral                                                  |
| Standard benchmarks policy (linhas 880-889)  | `standard` section tem lfm25-350m, lfm25-1.2b-instruct      | Reescrever `benchmark-summary.json` com Ministral ou remover section |
| Relative links (linhas 920-972)              | Links em 9 arquivos reescritos podem quebrar                | Rodar `check-coherence.py` após Fase 3 e corrigir                    |
| Console gates (linhas 481-531)               | `validate-console.sh` remove `taesd`; runbook reescrito     | Atualizar ambos consistentemente                                     |
| AGENTS.md map (linhas 533-565)               | Pastas `diffusion/`, `paper/`, `docs/audit/` etc. removidas | Reescrever AGENTS.md (Fase 3.2) → check passa                        |

## 6. Testes a ADICIONAR (não no plano) para cobertura Ministral-only

| Teste                             | Por quê                                                                                 |
| --------------------------------- | --------------------------------------------------------------------------------------- |
| `test_ministral_catalogue.py`     | Validar que `models.tsv` tem exatamente 3 entradas, `manifest.json` tem 1, IDs corretos |
| `test_ministral_routing.py`       | Validar que `routing_policy.h` só roteia GGUF D3D12, sem DML/ORT/embedding              |
| `test_ministral_chat_template.py` | Validar template Mistral oficial (system prompt EN, reasoning control)                  |
| `test_ministral_vision_mmproj.py` | Validar que mmproj Q8_0 carrega e vision funciona (precisa modelo real — opt-in)        |
| `test_ministral_tool_calling.py`  | Validar tool calling nativo (já coberto por `test_tool_proposal.cpp` genérico)          |

## 7. Checklist de verificação pós-Fase 7 (antes do PR)

- [ ] `tests/CMakeLists.txt` editado — todas as fontes removidas deletadas da lista
- [ ] `check-coherence.py` adaptado — TODAS as 8+ dependências hardcoded corrigidas
- [ ] `bench/benchmark-summary.json` reescrito — só Ministral, `standard` section Ministral ou vazia
- [ ] `bench/README.md` reescrito — zero referências a modelos legados, comandos Ministral
- [ ] 12 testes adaptados — compilar e passar (build local ou CI)
- [ ] 17+ testes removidos — CMake limpo, build passa
- [ ] `python3 scripts/check-coherence.py` → `OK 60+ WARN 0 ERR 0`
- [ ] Testes opt-in: decisão documentada, CI configurado conforme decisão
