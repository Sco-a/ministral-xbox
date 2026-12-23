# Relatório C4 — Crítica de Testes Backend

## Objetivo

Validar a cobertura de testes do plano: o que testar no backend, que testes existentes mudam, se o plano remove/adapta testes suficientes para as 8 features removidas, se `check-coherence.py` adaptado cobre tudo, se `CMakeLists.txt` atualiza sozinho, como validar testes opt-in sem modelo real, e quais checks do selftest 61/61 dependem de modelos legados.

## Escopo (o que NÃO cobre)

- Não roda testes (regra do subagente)
- Não edita código de produção
- Não valida no console Xbox

## Metodologia

1. Leitura completa do plano (fases 2-7), inventário (seção 6), relatório B6 (r6-testes-bench.md)
2. Inspeção de `tests/CMakeLists.txt` (71 fontes em `xllama-tests` + 4 executáveis isolados)
3. Inspeção de `scripts/check-coherence.py` (61 checks do selftest)
4. Inspeção de `bench/README.md` e `bench/benchmark-summary.json`
5. Análise cruzada: features removidas vs testes existentes vs plano de remoção/adaptação

## Achados

### 1. O plano remove/adapta testes SUFICIENTEMENTE? — **NÃO COMPLETAMENTE**

#### 1.1 Testes explicitamente listados para remover (Fase 7.1) — 17 arquivos

O plano lista 17 arquivos para remover. Confrontando com B6 (tabela seção 2) e `tests/CMakeLists.txt`:

| Arquivo no plano                   | Em CMakeLists.txt?  | Status B6                                 | Gap                                                                                      |
| ---------------------------------- | ------------------- | ----------------------------------------- | ---------------------------------------------------------------------------------------- |
| `test_moe_streaming.cpp`           | Sim (linha 54)      | Remover                                   | ✅ Coberto                                                                               |
| `test_moe_resident_operator.cpp`   | Sim (linha 53)      | Remover                                   | ✅ Coberto                                                                               |
| `test_moe_expert_cache.cpp`        | Sim (linha 55)      | Remover                                   | ✅ Coberto                                                                               |
| `test_verify_moe_parity.py`        | Não (script Python) | Remover                                   | ✅ Coberto                                                                               |
| `test_make_moe_fixture.py`         | Não (script Python) | Remover                                   | ✅ Coberto                                                                               |
| `test_catalog_licenses.py`         | Não (script Python) | Reescrever só Ministral                   | ✅ Coberto                                                                               |
| `test_paired_bench_summary.py`     | Não (script Python) | Remover                                   | ✅ Coberto                                                                               |
| `test_phase16_coding.py`           | Não (script Python) | Remover                                   | ✅ Coberto                                                                               |
| `test_eval_standard.py`            | Não (script Python) | Manter script, remover teste se não usado | ⚠️ **Ambíguo** — `test_eval_standard.py` não está em CMakeLists.txt, é script standalone |
| `test_eval_standard_generative.py` | Não (script Python) | Manter                                    | ✅ Coberto                                                                               |
| `test_hellaswag_token_mean.py`     | Não (script Python) | Manter                                    | ✅ Coberto                                                                               |
| `test_stability_attribution.cpp`   | Sim (linha 26)      | Remover                                   | ✅ Coberto                                                                               |
| `test_manifest_merge.cpp`          | Sim (linha 43)      | Adaptar                                   | ✅ Coberto                                                                               |
| `test_debug_dashboard.cpp`         | Sim (linha 77)      | Adaptar                                   | ✅ Coberto                                                                               |
| `test_app_settings.cpp`            | Sim (linha 60)      | Adaptar                                   | ✅ Coberto                                                                               |
| `test_model_provision.cpp`         | Sim (linha 51)      | Manter genérico, remover legados          | ✅ Coberto                                                                               |
| `test_routing_policy.cpp`          | Sim (linha 27)      | Adaptar                                   | ✅ Coberto                                                                               |

**Gap crítico 1:** `bench/README.md` e `bench/benchmark-summary.json` estão listados em "ADAPTAR" (Fase 7.2) mas **não são arquivos de teste C++/Python** — são docs/dados. O plano mistura "testes" com "bench assets". Isso não é erro, mas confunde a contagem.

**Gap crítico 2:** `test_speculative.cpp` está em CMakeLists.txt (linha 85) e B6 lista como "genérico" (mantém), mas **Fase 6.5 remove a feature Speculative Decoding inteira** (`include/xllama/speculative.h`, `src/bridge/decode_loop.h`, `tests/test_speculative.cpp`). Se a feature vai embora, **o teste DEVE ser removido**, não mantido. O plano Fase 7.1 **não lista** `test_speculative.cpp` para remoção — **omissão**.

**Gap crítico 3:** `test_embedding.cpp` está em CMakeLists.txt (linha 82). B6 classifica como "genérico — manter". Mas **Fase 6.3 remove Embeddings inteira** (`include/xllama/embedding.h`, `scripts/validate-embedding.py`, `tests/test_embedding.cpp`). O plano Fase 7.1 **não lista** `test_embedding.cpp` para remoção — **omissão**.

**Gap crítico 4:** `test_distributed_inference_model.py` — B6 lista como "misc — OK", mas **Fase 6.8 remove Distributed Inference**. O plano Fase 7.1 lista `rm -f tests/test_distributed_inference_model.py` ✅ coberto.

**Gap crítico 5:** `test_research_package.py` e `test_release_bundle.py` — Fase 6.7 lista remoção ✅ coberto.

**Gap crítico 6:** `test_granite_hybrid_snapshot.cpp` (linha 66), `test_xab_contract.py` — B6 lista como "misc — OK". Mas **Granite/XAB são multi-modelo legados**. Se o produto é Ministral-only, esses testes **devem ser removidos ou adaptados**. Plano não menciona — **omissão**.

**Gap crítico 7:** `test_apply_llama_patches.py` (linha 76), `test_check_sanitizer_build.py`, `test_check_matmul_reference.py`, `test_llama_patches.cpp` (linha 75) — testes de infra/llama.cpp. Podem ficar, mas `test_llama_patches.cpp` testa patches que incluem `0007-lfm2-undeclared-tool-calls-in-auto.patch` e `0008-mtmd-embed-dedup.patch` (Fase 6.9: revisar/remover se model-specific). Se patches forem removidos, teste quebra. Plano não menciona — **risco**.

#### 1.2 Testes para ADAPTAR (Fase 7.2) — 12 itens

| Item                           | Status                         | Gap                                                      |
| ------------------------------ | ------------------------------ | -------------------------------------------------------- |
| `test_models_tsv.py`           | Adaptar asserção do default    | ✅ Claro                                                 |
| `test_chat_prompt.cpp`         | Remover 15 famílias legadas    | ✅ Claro (mas trabalhoso: linhas 54-78, 96-113, 188-270) |
| `test_reasoning_control.cpp`   | Remover 30+ casos legados      | ✅ Claro (linhas 53-78, 88-122)                          |
| `test_tool_proposal.cpp`       | Remover refs hardcoded         | ✅ Claro (linhas 599, 724, 771, 776, 855, 898, 956)      |
| `test_routing_policy.cpp`      | Usar modelo genérico/Ministral | ✅ Claro (linhas 14-43 usam smollm2)                     |
| `test_app_settings.cpp`        | Usar Ministral                 | ✅ Claro (linhas 24, 28, 42, 92)                         |
| `test_debug_dashboard.cpp`     | Usar Ministral                 | ✅ Claro (linhas 67, 75, 166, 189)                       |
| `test_model_provision.cpp`     | Remover casos gemma/LFM        | ✅ Claro (linhas 16-30, 109-123, 140-144)                |
| `test_manifest_merge.cpp`      | Usar entradas genéricas        | ✅ Claro (linhas 55-60, 86-91)                           |
| `bench/README.md`              | Reescrever completo            | ✅ Claro (modelo visionpsy2 PR #3)                       |
| `bench/benchmark-summary.json` | Reescrever só Ministral        | ✅ Claro (33 rows → ~3 rows)                             |
| `scripts/check-coherence.py`   | Adaptar validações             | ✅ Claro (catálogo, H9, benchmark summary)               |

**Gap:** `test_catalog_licenses.py` está em "REMOVER" na Fase 7.1 mas em "ADAPTAR" na conclusão do B6 (linha 198: "reescrever só para Ministral"). Contradição — **precisa decisão**.

### 2. Testes para as 8 features removidas — COBERTURA INCOMPLETA

| Feature removida (Fase 6) | Testes associados                                                                                                                                | No plano Fase 7.1?                                                                            |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| **Diffusion (SD-Turbo)**  | `test_console_taesd_result.py`                                                                                                                   | ✅ Listado (linha 428)                                                                        |
| **ORT GenAI / DirectML**  | `test_routing_policy.cpp` (parcial), `test_api_discovery.cpp` (vision flag)                                                                      | ⚠️ `test_routing_policy.cpp` em ADAPTAR, não REMOVER; `test_api_discovery.cpp` NÃO mencionado |
| **Embeddings**            | `test_embedding.cpp`, `test_compare_logits.py`, `test_logit_parity.py`                                                                           | ❌ **NÃO LISTADOS** para remoção (B6 diz "manter genéricos")                                  |
| **MoE Streaming**         | `test_moe_streaming.cpp`, `test_moe_resident_operator.cpp`, `test_moe_expert_cache.cpp`, `test_verify_moe_parity.py`, `test_make_moe_fixture.py` | ✅ Todos listados                                                                             |
| **Speculative Decoding**  | `test_speculative.cpp`                                                                                                                           | ❌ **NÃO LISTADO** (B6 diz "manter — genérico")                                               |
| **LoRA Adapters**         | `test_session_spec.cpp` (linha 35), `test_session.cpp` (LoRA fields)                                                                             | ❌ **NÃO LISTADOS**                                                                           |
| **Research Channel**      | `test_research_package.py`, `test_release_bundle.py`, `test_release_metadata.py`, `test_package_identity.py`, `test_apply_llama_patches.py`      | ✅ Parcial (2 primeiros listados)                                                             |
| **Distributed Inference** | `test_distributed_inference_model.py`, `test_granite_hybrid_snapshot.cpp`, `test_xab_contract.py`                                                | ⚠️ Só o primeiro listado                                                                      |

**Conclusão:** 3 das 8 features (Embeddings, Speculative, LoRA) têm testes **não listados para remoção** no plano. Se o código da feature for removido (Fase 6), esses testes **vão falhar na compilação/link** — o plano tem gap de execução.

### 3. `check-coherence.py` adaptado cobre tudo? — **NÃO, FALTAM ADAPTAÇÕES CRÍTICAS**

O plano Fase 4.2 lista mudanças no `check-coherence.py`:

- `expect_hosted = set()` (vazio) ✅
- Remover validação DML allowlist `smollm2-360m-dml-fp16-v2` ✅
- Remover tamanhos legados (lfm25-350m, lfm25-1.2b-instruct, qwen35-0.8b) ✅
- `expect_h9 = {}` (vazio) ✅
- `legacy_numbers = []` ✅
- `needles` tamanhos: só `["~2.15 GB"]` ✅

**MAS o script atual tem MAIS dependências hardcoded de modelos legados que o plano NÃO menciona:**

| Linha(s) | Check                               | Dependência legada                                                                                        | Ação necessária                                                                                                                          |
| -------- | ----------------------------------- | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 96-102   | `expect_hosted`                     | 5 modelos models-v1 (smollm2, qwen35, sd-turbo)                                                           | ✅ Plano cobre                                                                                                                           |
| 204-207  | DML allowlist                       | `smollm2-360m-dml-fp16-v2` em `routing_policy.h`                                                          | ✅ Plano cobre                                                                                                                           |
| 567-770  | Benchmark summary headlines         | 8 números hardcoded (97.3, 39.7, 18.1, 74.8, 41.2, 21.0, 34.3, 231.3) de modelos legados                  | ⚠️ Plano diz "benchmark summary — precisa reescrita" mas **não diz como adaptar este check**                                             |
| 607-612  | `recommended-config.md` headlines   | Mesmos 8 números                                                                                          | ⚠️ Igual acima                                                                                                                           |
| 647-706  | Model-matrix vs phase14-console.csv | CSV tem 10+ modelos legados                                                                               | ✅ Plano: limpar CSV, reescrever model-matrix                                                                                            |
| 708-785  | Catalogue models documented         | `text_models` filtra `kind != "diffusion"` mas itera `cat` (manifest) — com 1 entry Ministral, passa      | ✅ OK automático                                                                                                                         |
| 821-835  | `models.tsv` size closeness         | 4 modelos hardcoded (ministral, lfm25-350m, lfm25-1.2b-instruct, qwen35-0.8b)                             | ❌ **FALTA NO PLANO** — precisa mudar para só Ministral                                                                                  |
| 837-846  | Phase10 evidence                    | `phase10-console-devtrain-result.json` — pode ficar (evidência histórica)                                 | ✅ OK                                                                                                                                    |
| 848-875  | H9 scores                           | `expect_h9` com 10 modelos legados                                                                        | ✅ Plano: `expect_h9 = {}`                                                                                                               |
| 880-889  | Standard benchmarks policy          | `quality.source` = H9 rescore; `standard` section com 2 modelos legados (lfm25-350m, lfm25-1.2b-instruct) | ⚠️ Plano: reescrever benchmark-summary.json, mas **check valida `standard` section** — precisa adaptar para Ministral ou remover section |

**Gap crítico:** O check de _stale size patterns_ (linhas 786-819) tem `skip` set com `docs/technical-report.md`, `docs/benchmarks.md`, `docs/phase7-hypotheses.md`, `CHANGELOG.md` — **todos serão removidos/reescritos**. O check vai passar vazio, mas as `needles` corretas (linhas 807-819) referenciam `docs/model-selection.md`, `docs/using-the-app.md`, `README.md` com `~2.15 GB` — **isso está correto para Ministral**.

**Gap crítico:** O check de _relative links_ (linhas 920-972) usa `git ls-files *.md` — **após remoção de 18 arquivos docs/, os links quebrados neles somem, mas links EM arquivos mantidos que apontavam para removidos VÃO QUEBRAR**. Ex: `bench/README.md` referencia `docs/phase7-hypotheses.md`, `docs/uwp-constraints.md`, `docs/model-matrix.md`, `docs/phase15-re-opt.md`, `docs/release-readiness.md`, `docs/audit/excellence/README.md` — **maioria será removida**. O plano Fase 3.2 reescreve `bench/README.md` mas **não garante que links internos sejam corrigidos nos outros 8 arquivos reescritos**.

### 4. `CMakeLists.txt` atualiza sozinho ao remover fontes? — **NÃO**

`tests/CMakeLists.txt` lista **explicitamente 71 fontes** (linhas 16-87). **Não usa `file(GLOB)`**. Remover arquivos `.cpp` da pasta `tests/` **NÃO remove automaticamente do CMakeLists.txt** — o build vai falhar com "source not found".

O plano Fase 7.1 usa `rm -f tests/arquivo.cpp` mas **NÃO edita `tests/CMakeLists.txt`**. Isso **quebra o build**.

O mesmo vale para `src/bridge/` — Fase 6 remove `moe_streaming.cpp` mas `CMakeLists.txt` raiz (não lido) provavelmente lista explicitamente. Precisa verificação.

**Ação obrigatória:** Editar `tests/CMakeLists.txt` para remover entradas dos 17+ arquivos deletados. O plano **não prevê isso**.

### 5. Testes opt-in (`XLLAMA_TEST_MODEL`, `XLLAMA_TEST_EMBED_MODEL`) — **COMO VALIDAR SEM MODELO REAL?**

B6 (seção Riscos) identifica 4 testes opt-in não verificados:

- `test_cpu_smoke.py` / `xllama-cpu-smoke` — precisa `XLLAMA_TEST_MODEL` (GGUF real)
- `test_session.cpp` — testes opt-in `XLLAMA_TEST_MODEL` para KV reuse
- `test_embedding.cpp` — teste opt-in `XLLAMA_TEST_EMBED_MODEL`
- `test_ggml_d3d12.cpp` — teste opt-in `XLLAMA_TEST_MODEL` para GPU-path

**Problema:** O plano remove **todos os modelos legados** do catálogo. Ministral Q4_K_M (~2.15 GB) é o único modelo. Para rodar testes opt-in no CI:

1. Precisa baixar Ministral no CI (tempo + bandwidth)
2. Ou manter um modelo pequeno de teste (ex: smollm2-360m ~200 MB) — mas **conflita com "Ministral-only"**
3. Ou mockar/fake model — mas testes opt-in testam **comportamento real** (KV reuse, GPU path, embeddings)

**Gap no plano:** Nenhuma menção a como validar testes opt-in pós-purga. O CI `build-linux.yml` roda `xllama-tests` mas **não roda testes opt-in** (precisam modelo). Se o plano remove modelos legados, **perde a capacidade de rodar testes opt-in no CI** a menos que:

- Adicione download do Ministral no CI (lento, ~2 GB)
- Crie modelo sintético mínimo GGUF para testes (trabalho extra)
- Aceite que testes opt-in **só rodam local no console** (não no CI)

**Recomendação:** Documentar decisão no `33-DECISOES-DO-DONO.md` — opção A: baixar Ministral no CI; opção B: criar fixture GGUF mínima; opção C: desabilitar opt-in no CI, só local.

### 6. Selftest 61/61 — Quais checks dependem de modelos legados?

Contagem dos checks em `check-coherence.py` (linha 985: `OK {len(ok)}`):

| Categoria                                                         | Checks | Dependem de modelos legados?                                                    |
| ----------------------------------------------------------------- | ------ | ------------------------------------------------------------------------------- |
| Catalogue (manifest, withdrawn, sizes, licenses, hosted)          | ~15    | **SIM** — `expect_hosted`, `bench_only_models`, `expect_h9`, tamanhos hardcoded |
| Code defaults (DefaultChatModelId, m_gpu_model, routing_policy.h) | ~5     | **SIM** — `routing_policy.h` DML allowlist, `m_gpu_model` hardcoded smollm2     |
| Pins (packages.config)                                            | ~1     | NÃO                                                                             |
| Version (AppxManifest, ROADMAP, demo)                             | ~5     | Parcial (demo pode referenciar modelos legados)                                 |
| API routes                                                        | ~2     | NÃO                                                                             |
| Sampling shared                                                   | ~1     | NÃO                                                                             |
| Script refs                                                       | ~1     | **SIM** — `bench/README.md` referencia scripts legados                          |
| Bridge sources                                                    | ~1     | NÃO                                                                             |
| Autopilot ops                                                     | ~1     | NÃO                                                                             |
| Console gates                                                     | ~1     | **SIM** — `validate-console.sh` roda gates `taesd` (diffusion)                  |
| AGENTS.md map                                                     | ~1     | **SIM** — `AGENTS.md` lista pastas legadas (diffusion/, paper/, etc.)           |
| Benchmark summary                                                 | ~2     | **SIM** — `benchmark-summary.json` tem 33 rows legados                          |
| Model-matrix vs CSV                                               | ~2     | **SIM** — `phase14-console.csv` tem modelos legados                             |
| Catalogue documented                                              | ~3     | **SIM** — itera `cat` (manifest)                                                |
| Stale size patterns                                               | ~2     | Parcial (skip list inclui arquivos a remover)                                   |
| Evidence files (phase10, H9)                                      | ~2     | **SIM** — H9 tem 10 modelos legados                                             |
| Standard benchmarks policy                                        | ~2     | **SIM** — `standard` section tem modelos legados                                |
| Merge markers                                                     | ~1     | NÃO                                                                             |
| Relative links                                                    | ~1     | **SIM** — links para docs removidos                                             |
| CI gates                                                          | ~2     | NÃO                                                                             |

**Estimativa: ~35 dos 61 checks dependem direta ou indiretamente de modelos legados / arquivos a remover.**

O plano assume que após Fase 2 (catálogo), Fase 3 (docs), Fase 4 (CI/check-coherence), Fase 6 (core) — o selftest passa. **Correto, MAS só se TODAS as adaptações listadas acima forem feitas**. O plano **não lista todas** (ver gaps acima).

## Evidências

- `tests/CMakeLists.txt:16-87` — 71 fontes explicitamente listadas, sem `file(GLOB)`
- `scripts/check-coherence.py:96-102` — `expect_hosted` com 5 modelos legados
- `scripts/check-coherence.py:204-207` — DML allowlist hardcoded
- `scripts/check-coherence.py:607-612` — 8 números de headline hardcoded
- `scripts/check-coherence.py:821-835` — 4 modelos em size closeness
- `scripts/check-coherence.py:848-875` — `expect_h9` com 10 modelos
- `scripts/check-coherence.py:880-889` — `standard` section com 2 modelos legados
- `bench/README.md:143, 166, 209, 265, 439` — referencias a modelos legados em comandos
- `bench/benchmark-summary.json:5-306` — 33 rows, 0 Ministral
- `tests/test_chat_prompt.cpp:54-78,96-113,188-270` — 15 famílias de modelos
- `tests/test_reasoning_control.cpp:53-78,88-122` — 30+ casos
- `tests/test_routing_policy.cpp:14-43` — smollm2 hardcoded
- `tests/test_speculative.cpp` — existe em CMakeLists.txt:85, feature removida Fase 6.5
- `tests/test_embedding.cpp` — existe em CMakeLists.txt:82, feature removida Fase 6.3

## Conclusão

**O plano tem cobertura de testes INSUFICIENTE em 4 pontos críticos:**

1. **3 features removidas (Embeddings, Speculative, LoRA) têm testes NÃO listados para remoção** — vão quebrar build/link
2. **`tests/CMakeLists.txt` NÃO é editado no plano** — remoção de `.cpp` quebra CMake
3. **`check-coherence.py` tem 8+ dependências hardcoded NÃO cobertas pelo plano de adaptação** — selftest vai falhar
4. **Testes opt-in sem modelo real — sem estratégia no plano** — CI perde cobertura

**Testes a adicionar/verificar** anexados em `notas/C4-para-orquestradora-testes-backend.md`.

## Riscos / Não verificado

- Não compilei/testei — análise estática apenas
- `CMakeLists.txt` raiz (src/bridge) não inspecionado — mesmo problema provável
- `uwp/xllama.vcxproj` pode ter lista explícita de testes/fontes — não verificado
- `scripts/generate-benchmark-summary.py` adaptação não verificada

## Anexos

- `notas/C4-para-orquestradora-testes-backend.md` — lista detalhada de testes a adicionar/verificar
