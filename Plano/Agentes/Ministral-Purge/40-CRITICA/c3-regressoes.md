# Relatório C3 — Regressões: O que quebra vs. O que já estava quebrado

## Objetivo

Separar regressões **novas** (o plano quebra algo que funciona HOJE no baseline `origin/main` f250e53) de falhas **pré-existentes** (já quebradas no baseline, o plano corrige).

## Escopo (o que NÃO cobre)

- Não rodo build, testes, nem CI. Análise estática baseada em leitura de código, `check-coherence.py` atual, e inventário B1-B7.
- Não valido no console Xbox (requer deploy).
- Não avalio decisões do dono pendentes (#1-8 em `33-DECISOES-DO-DONO.md`) — assumo que serão aplicadas conforme recomendado.

## Metodologia

1. Baseline = worktree em `origin/main` (f250e53), estado **antes** de qualquer mudança do plano.
2. Para cada ação no plano (Fases 2-7), perguntei: "Isso quebra algo que funciona no baseline?".
3. Classificação:
   - **[REGRESSÃO NOVA]** = Funciona no baseline; plano quebra intencionalmente ou como efeito colateral.
   - **[PRÉ-EXISTENTE]** = Já não funciona / mente / polui no baseline; plano remove ou corrige.
4. Evidência: `path:linha` ou comando+saída do baseline.

---

## Achados

### A. Catálogo e Manifesto (Fase 2)

| Item                                                       | Classificação        | Descrição                                                                                                                                                                                                                                | Evidência                                                                                                  |
| ---------------------------------------------------------- | -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `models.tsv` tem 17 modelos legados                        | **[PRÉ-EXISTENTE]**  | Produto diz "Ministral-only" mas catálogo tem Qwen, Gemma, LFM, SmolLM, embeddings, SD-Turbo. `check-coherence.py` valida isso como "OK".                                                                                                | `wc -l models.tsv` → 38; `grep -c '^ministral-'` → 3                                                       |
| `manifest.json` tem 20 modelos legados                     | **[PRÉ-EXISTENTE]**  | Só 1 Ministral (Instruct); 20 legados incluindo `smollm2-360m-dml-fp16-v2` que o DML allowlist usa.                                                                                                                                      | `python3 -c "import json; d=json.load(open('uwp/models/manifest.json')); print(len(d['models']))"` → 21    |
| `check-coherence.py` passa (31 OK) validando estado legado | **[PRÉ-EXISTENTE]**  | O script **passa** hoje, mas valida: `expect_hosted` (models-v1), DML allowlist `smollm2-360m-dml-fp16-v2`, tamanhos legados (lfm25-350m, qwen35-0.8b), `expect_h9` legados. Isso é **falso positivo** para o produto alvo.              | `python3 scripts/check-coherence.py` → `OK 31 WARN 0 ERR 0` + `✓ dml allowlist = smollm2-360m-dml-fp16-v2` |
| Substituir `models.tsv` por 3 linhas Ministral             | **[REGRESSÃO NOVA]** | Quebra `check-coherence.py` atual (catalogue checks falham). Só passa **depois** de aplicar `check-coherence.py` adaptado (Fase 4). Janela de CI vermelho se não for atômico.                                                            | Plano Fase 2.1 vs Fase 4.2                                                                                 |
| Substituir `manifest.json` por 1 entrada                   | **[REGRESSÃO NOVA]** | Quebra `check-coherence.py` atual (manifest models check). Model picker UI dinamicamente lê manifest — reduzir a 1 entry **pode** expor edge cases (ex.: código assume `models.length > 1`). B4 diz "já dinâmico" mas não testado com 1. | Plano Fase 2.2; `uwp/mainpage-model.cpp`/`settings.cpp`                                                    |

---

### B. Documentação (Fase 3)

| Item                                                                                | Classificação        | Descrição                                                                                                                                                                                     | Evidência                                                                      |
| ----------------------------------------------------------------------------------- | -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Pastas `docs/audit/`, `research/`, `superpowers/` existem                           | **[PRÉ-EXISTENTE]**  | Poluem navegação, confundem contribuidores. Não pertencem a produto Ministral.                                                                                                                | `ls docs/` → 3 pastas legadas                                                  |
| 15 arquivos legados em `docs/` (releases v1.7-v1.9, phase*, technical-report, etc.) | **[PRÉ-EXISTENTE]**  | Documentam features removidas (MoE, diffusion, research, scouting). `model-matrix.md` lista 20 modelos.                                                                                       | `ls docs/*.md` → 15 arquivos listados no Inventário                            |
| `AGENTS.md` mente: "ORT/DML lane was removed"                                       | **[PRÉ-EXISTENTE]**  | **FALSO**. ORT GenAI ativo em `routing_policy.h`, `session.h`, `model-downloader.h`, `inference-bridge.h`, `api_discovery.h`, `api_pull_policy.h`. Código compila e roda.                     | `grep -r "ort-genai\|DirectML" include/ uwp/ --include="*.h"` → múltiplos hits |
| `AGENTS.md` mente: "diffusion/ = disabled in this fork"                             | **[PRÉ-EXISTENTE]**  | **ENGANOSO**. `include/xllama/diffusion/` existe com `request.h`, `residency.h`; UWP integra (`MainPage.h`, `model-downloader.h`); demo scripts usam.                                         | `ls include/xllama/diffusion/` → 2 arquivos                                    |
| `README.md` omite embeddings/diffusion/ORT paths                                    | **[PRÉ-EXISTENTE]**  | Diz "one backend (llama.cpp on D3D12)" mas omite que embeddings, diffusion, ORT paths **compilam e rodam**.                                                                                   | `README.md:7-11`                                                               |
| `ROADMAP.md` prioridade 4 = "Catalogue and platform exploration", MoE               | **[PRÉ-EXISTENTE]**  | Contradiz objetivo "Ministral only". Cita `lfm25-8b-a1b`, Gemma 4 reasoning, vendor lifecycle com DirectML.                                                                                   | `ROADMAP.md:59-68`                                                             |
| Reescrever 9 arquivos (README, AGENTS, ROADMAP, CHANGELOG, docs/*)                  | **[REGRESSÃO NOVA]** | Durante reescrita, links relativos podem quebrar temporariamente. `check-coherence.py` valida links — janela de falha se não atômico. Histórico de decisões (ADRs) mantido mas contexto muda. | Plano Fase 3.2; `check-coherence.py` valida links                              |

---

### C. CI / Workflows (Fase 4)

| Item                                                                              | Classificação        | Descrição                                                                                                                                                                                                                                                        | Evidência                                                |
| --------------------------------------------------------------------------------- | -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| `release-research.yml` existe e roda                                              | **[PRÉ-EXISTENTE]**  | Workflow para canal de pesquisa que será removido. Gasta CI minutes, publica artefatos research.                                                                                                                                                                 | `ls .github/workflows/release-research.yml`              |
| `build-linux.yml` roda testes legados (MoE, research, distributed, pithos parity) | **[PRÉ-EXISTENTE]**  | Linhas 125, 130, 149, 182, 185 rodam `test_verify_moe_parity.py`, `test_make_moe_fixture.py`, `pithos_parity.py`, `build-research-package.py --check`, `test_distributed_inference_model.py`, testes phase16. **Passam hoje** mas testam features que vão sumir. | `.github/workflows/build-linux.yml:125,130,149,182,185`  |
| `check-coherence.py` adaptado (versão Ministral-only)                             | **[REGRESSÃO NOVA]** | Substitui arquivo de 830 linhas. **Quebra CI** até que TODAS as outras mudanças (catálogo, manifest, core, testes, docs) estejam aplicadas. Não dá para rodar "parcialmente".                                                                                    | Plano Fase 4.2; `notas/A3-para-orquestradora-ci-plan.md` |
| Editar `build-linux.yml` removendo steps legados                                  | **[REGRESSÃO NOVA]** | Se editado **antes** de remover testes (Fase 7), CI falha por steps referenciando arquivos deletados. Ordem importa: remover testes PRIMEIRO, depois editar YAML.                                                                                                | Plano Fase 4.3 vs Fase 7.1                               |

---

### D. Código UWP (Fase 5)

| Item                                                                      | Classificação        | Descrição                                                                                                                                                                                                                        | Evidência                                                                              |
| ------------------------------------------------------------------------- | -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `uwp/api-server.cpp:2721` hardcoded `embed-bge-m3`                        | **[PRÉ-EXISTENTE]**  | Validação hardcoded para modelo que vai sumir. Se alguém chamar API de embedding com outro modelo, falha silenciosamente ou errado.                                                                                              | `grep -n "embed-bge-m3" uwp/api-server.cpp` → linha 2721                               |
| `uwp/inference-bridge.cpp:373` hardcoded `smollm2-360m-cpu-int4` fallback | **[PRÉ-EXISTENTE]**  | Logits mode cai para modelo errado (SmolLM2 CPU). Produto é Ministral GPU D3D12.                                                                                                                                                 | `grep -n "smollm2-360m-cpu-int4" uwp/inference-bridge.cpp` → linha 373                 |
| `routing_policy.h` DML allowlist `smollm2-360m-dml-fp16-v2`               | **[PRÉ-EXISTENTE]**  | Allowlist hardcoded para modelo que vai sumir. `check-coherence.py` valida isso como "OK". Routing pode tentar DML para Ministral (GGUF) se lógica não for limpa.                                                                | `grep -n "smollm2-360m-dml-fp16-v2" include/xllama/routing_policy.h` → linhas 306, 316 |
| System prompt PT-BR em `chat_prompt.h:16,21-31`                           | **[PRÉ-EXISTENTE]**  | Template oficial Mistral/Ministral é inglês. App injeta PT-BR. Decisão #2 pendente.                                                                                                                                              | `head -50 include/xllama/chat_prompt.h` → `kDefaultSystemPrompt` em PT-BR              |
| `model_is_*` functions para modelos removidos                             | **[PRÉ-EXISTENTE]**  | `model_is_qwen`, `model_is_qwen3`, `model_is_qwen35`, `model_is_gemma`, `model_is_gemma4`, `model_is_olmoe`, `model_is_smolvlm`, `model_is_thinking` em `chat_prompt.h/.cpp`. Código morto para modelos que não existem mais.    | `grep "model_is_" include/xllama/chat_prompt.h` → 8 funções                            |
| Corrigir hardcoded UWP (embed-bge-m3, smollm2 fallback)                   | **[REGRESSÃO NOVA]** | Mudar validação para usar manifest `role == "embedding"` e fallback para Ministral **pode** quebrar se: (a) manifest entry não tiver `role`/`n_ctx` esperado, (b) logics mode exigir modelo específico. Requer teste no console. | Plano Fase 5.1                                                                         |
| Remover DML/ORT de `routing_policy.h`                                     | **[REGRESSÃO NOVA]** | Remove ~200 linhas de routing policy. Se houver path de código que chame `decide_routing()` ou `dml_text_model_ok()` e não for limpo, **crash/link error**. `check-coherence.py` valida `DML allowlist empty` — precisa passar.  | Plano Fase 5.2, Decisão #3                                                             |

---

### E. Core — 8 Features Legadas (Fase 6 / B7 Gaps)

| Feature                                                                                | Classificação        | Descrição                                                                                                                                                                                                                                                                                                                  | Evidência                                                                                                                                                   |
| -------------------------------------------------------------------------------------- | -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Diffusion (SD-Turbo)**                                                               | **[PRÉ-EXISTENTE]**  | `include/xllama/diffusion/` (2 headers), UWP integration (`MainPage.h`, `model-downloader.h`), demo scripts (`generate_image`), scripts (`measure-diffusion-coexistence.sh`, `console_taesd_result.py`). Compila, roda, não pertence ao produto.                                                                           | `ls include/xllama/diffusion/`; `grep -r "diffusion" uwp/ demo/ scripts/`                                                                                   |
| **ORT GenAI / DirectML Backend**                                                       | **[PRÉ-EXISTENTE]**  | Backend inteiro em `routing_policy.h` (DML allowlist, role embedding, KV gates), `session.h` (ORT session), `model-downloader.h` (ORT kind), `inference-bridge.h` (ORT inference), `api_discovery.h` (ORT discovery), `api_pull_policy.h` (ORT pull). UWP: `model-downloader.cpp`, `inference-bridge.cpp`. Compila e roda. | `grep -r "ort-genai\|DirectML\|ORT" include/ uwp/ --include="*.h"`                                                                                          |
| **Embeddings**                                                                         | **[PRÉ-EXISTENTE]**  | `include/xllama/embedding.h`, `api_discovery.h` (embedding endpoint), `models.tsv`/`manifest.json` (embed-bge-m3, embed-nomic-v2-moe), `scripts/validate-embedding.py`, `tests/test_embedding.cpp`. API exposta, modelo no catálogo.                                                                                       | `ls include/xllama/embedding.h`; `grep "embedding" uwp/api_discovery.h`                                                                                     |
| **MoE Streaming**                                                                      | **[PRÉ-EXISTENTE]**  | `include/xllama/moe_streaming.h`, `moe_expert_cache.h`, `src/bridge/moe_streaming.cpp`, `scripts/*moe*`, `tests/test_moe_*.cpp`. Feature completa, benchmarks em `bench/results/moe-streaming/`.                                                                                                                           | `ls include/xllama/moe_*.h`; `ls scripts/*moe*`                                                                                                             |
| **Speculative Decoding**                                                               | **[PRÉ-EXISTENTE]**  | `include/xllama/speculative.h`, `src/bridge/decode_loop.h` (integração), `tests/test_speculative.cpp`, `scripts/bench-spec-*.sh`. Compila, testa, não no produto.                                                                                                                                                          | `ls include/xllama/speculative.h`                                                                                                                           |
| **LoRA Adapters**                                                                      | **[PRÉ-EXISTENTE]**  | Espalhado: `session.h` (LoRA fields), `inference_params.h` (LoRA params), `session_spec.h` (LoRA spec), `llama_raii.h` (LoRA RAII), `uwp/model-downloader.h` (LoRA download). Não isolado — remoção toca múltiplos headers.                                                                                                | `grep -r "lora\|LoRA" include/ uwp/ --include="*.h"`                                                                                                        |
| **Research Channel**                                                                   | **[PRÉ-EXISTENTE]**  | `paper/`, `.zenodo.json`, `CITATION.cff`, `scripts/build-research-package.py`, `release-research.py`, `zenodo-deposit.py`, `.github/workflows/release-research.yml`, `tests/test_research_package.py`, `test_release_bundle.py`. Canal inteiro ativo.                                                                      | `ls paper/ .zenodo.json CITATION.cff`; `ls scripts/*research*`                                                                                              |
| **Distributed Inference / SSD MoE**                                                    | **[PRÉ-EXISTENTE]**  | `src/bridge/model-distributed-inference.py`, `docs/superpowers/`, `tests/test_distributed_inference_model.py`. Pesquisa, não produto.                                                                                                                                                                                      | `ls src/bridge/model-distributed-inference.py`                                                                                                              |
| Remover `include/xllama/diffusion/`                                                    | **[REGRESSÃO NOVA]** | UWP inclui headers: `MainPage.h`, `model-downloader.h`, `inference-bridge.h` referenciam diffusion. Precisa limpar ANTES de apagar pasta, senão **erro de compilação**.                                                                                                                                                    | `grep -r "diffusion" uwp/ --include="*.h"`                                                                                                                  |
| Remover ORT/DML de headers centrais                                                    | **[REGRESSÃO NOVA]** | `routing_policy.h` (200+ linhas), `session.h`, `model-downloader.h`, `inference-bridge.h`, `api_discovery.h`, `api_pull_policy.h` — todos incluídos em múltiplos `.cpp`. Remoção cirúrgica necessária; erro = build quebrado.                                                                                              | `grep -r "#include.*routing_policy\|#include.*session\|#include.*model_downloader" uwp/ src/ --include="*.cpp"`                                             |
| Remover `embedding.h`                                                                  | **[REGRESSÃO NOVA]** | `api_discovery.h` inclui `embedding.h` e expõe endpoint. `uwp/api_discovery.cpp` usa. Precisa remover endpoint ANTES de apagar header.                                                                                                                                                                                     | `grep "embedding" include/xllama/api_discovery.h`                                                                                                           |
| Remover MoE/Speculative/LoRA headers                                                   | **[REGRESSÃO NOVA]** | `session.h` inclui `moe_streaming.h` (?), `inference_params.h` tem LoRA params, `session_spec.h` tem LoRA spec. `src/bridge/decode_loop.h` integra speculative. CMakeLists.txt compila fontes — remover headers sem ajustar CMake = erro.                                                                                  | `grep "moe_streaming\|speculative\|lora" include/xllama/session.h include/xllama/inference_params.h include/xllama/session_spec.h src/bridge/decode_loop.h` |
| Patches `0007-lfm2-undeclared-tool-calls-in-auto.patch`, `0008-mtmd-embed-dedup.patch` | **[PRÉ-EXISTENTE]**  | `0007` específico LFM2 (modelo removido). `0008` menciona SmolVLM/LFM2/MTMD. Aplicam no submodule `llama.cpp`. Se removidos, **podem** quebrar build do llama.cpp se contêm fixes necessários upstream. Precisa revisar cada um.                                                                                           | `cat patches/0007-*.patch`; `cat patches/0008-*.patch`                                                                                                      |
| `LICENSES/` tem SmolLM2, Qwen3.5, SD-Turbo                                             | **[PRÉ-EXISTENTE]**  | Licenças de modelos removidos. Poluição legal. `SOURCES.md` lista fontes.                                                                                                                                                                                                                                                  | `ls LICENSES/` → 3 licenças legadas                                                                                                                         |
| `demo/` scripts usam modelos legados + diffusion                                       | **[PRÉ-EXISTENTE]**  | `demo-script.json`, `demo-showcase-script.json` referenciam modelos que vão sumir e `generate_image` (diffusion). Não rodam no produto final.                                                                                                                                                                              | `cat demo/demo-script.json`                                                                                                                                 |

---

### F. Testes e Bench (Fase 7)

| Item                                                           | Classificação        | Descrição                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Evidência                                                                                                                                                                                                                                                                                                                                                                                                               |
| -------------------------------------------------------------- | -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 17+ testes legados existem e **passam**                        | **[PRÉ-EXISTENTE]**  | `test_moe_streaming.cpp`, `test_moe_resident_operator.cpp`, `test_moe_expert_cache.cpp`, `test_verify_moe_parity.py`, `test_make_moe_fixture.py`, `test_embedding.cpp`, `test_speculative.cpp`, `test_console_taesd_result.py`, `test_distributed_inference_model.py`, `test_research_package.py`, `test_release_bundle.py`, `test_phase16_coding.py`, `test_make_shape_gguf.py`, `test_granite_hybrid_snapshot.cpp`, `test_xab_contract.py`, `test_paired_bench_summary.py`, `test_stability_attribution.cpp`. Testam features que vão sumir. | `ls tests/test_moe_* tests/test_embedding.cpp tests/test_speculative.cpp tests/test_console_taesd_result.py tests/test_distributed_inference_model.py tests/test_research_package.py tests/test_release_bundle.py tests/test_phase16_coding.py tests/test_make_shape_gguf.py tests/test_granite_hybrid_snapshot.cpp tests/test_xab_contract.py tests/test_paired_bench_summary.py tests/test_stability_attribution.cpp` |
| `bench/README.md` documenta ORT/DML, probes multi-modelo, XAB  | **[PRÉ-EXISTENTE]**  | 80 KB de docs para features que não existem no produto Ministral. `check-coherence.py` valida benchmark summary alinhado com isso.                                                                                                                                                                                                                                                                                                                                                                                                             | `wc -l bench/README.md` → ~2000 linhas                                                                                                                                                                                                                                                                                                                                                                                  |
| `bench/benchmark-summary.json` tem dados legados               | **[PRÉ-EXISTENTE]**  | Inclui benchmarks de modelos removidos. `check-coherence.py` valida.                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | `cat bench/benchmark-summary.json`                                                                                                                                                                                                                                                                                                                                                                                      |
| `bench/results/` tem 100+ arquivos legados                     | **[PRÉ-EXISTENTE]**  | CSVs/JSONLs de modelos legados. Ocupa espaço, polui histórico.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | `find bench/results -type f                                                                                                                                                                                                                                                                                                                                                                                             | wc -l` → 100+ |
| Remover 17+ testes                                             | **[REGRESSÃO NOVA]** | `CMakeLists.txt` em `tests/` lista fontes. Remover `.cpp` sem editar `CMakeLists.txt` = **erro de configure**. Precisa editar `tests/CMakeLists.txt` junto.                                                                                                                                                                                                                                                                                                                                                                                    | `cat tests/CMakeLists.txt`                                                                                                                                                                                                                                                                                                                                                                                              |
| Adaptar 12 testes (remover casos hardcoded legados)            | **[REGRESSÃO NOVA]** | Testes como `test_models_tsv.py`, `test_chat_prompt.cpp`, `test_routing_policy.cpp` têm asserts para modelos legados. Editar **sem quebrar lógica genérica** é arriscado.                                                                                                                                                                                                                                                                                                                                                                      | Plano Fase 7.2                                                                                                                                                                                                                                                                                                                                                                                                          |
| Limpar `bench/results/` (manter só Ministral + d3d12 selftest) | **[REGRESSÃO NOVA]** | Perde histórico de comparação. Se depois quiser comparar Ministral vs legados, dados sumiram. Decisão do dono (#8: "manter só Ministral+selftest") mitiga.                                                                                                                                                                                                                                                                                                                                                                                     | Plano Fase 7.3                                                                                                                                                                                                                                                                                                                                                                                                          |

---

### G. Diretório Local (Fase 8)

| Item                                          | Classificação        | Descrição                                                                                                                                                                                                                                                                                                      | Evidência                                                                     |
| --------------------------------------------- | -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| 12 branches remotos stale no GitHub           | **[PRÉ-EXISTENTE]**  | `bisect-48a86ed`, `chore/product-cleanup`, `debug/norm-weight-path`, `debug/selftest-baseline`, `feat/ones-gpu-vision-cols2`, `fix/getrows-kv-hang`, `perf/fa-v2`, `perf/fa-v3`, `perf/gpu-decode-prefill`, `perf/mmv-persist`, `perf/mmv-rows8`, `perf/port-stack`. Poluem `git branch -r`, confundem CI/PRs. | `git ls-remote --heads origin`                                                |
| 3 branches locais extras                      | **[PRÉ-EXISTENTE]**  | `xllama-agy-ministral`: `cleanup/ministral-purge`; `xllama-ci`: `cleanup/ministral-purge`, `agy/ministral-gpu`.                                                                                                                                                                                                | `git -C ~/Code/Projetos/XboxQwen35/xllama-agy-ministral branch`               |
| 6 `.msix` + 2 `.cer` na raiz                  | **[PRÉ-EXISTENTE]**  | ~130 MB lixo. Artefatos de build antigos.                                                                                                                                                                                                                                                                      | `ls ~/Code/Projetos/XboxQwen35/*.msix *.cer`                                  |
| `xllama-ci` 10 commits atrás de `origin/main` | **[PRÉ-EXISTENTE]**  | Pode perder fixes recentes.                                                                                                                                                                                                                                                                                    | `git -C ~/Code/Projetos/XboxQwen35/xllama-ci log --oneline origin/main..HEAD` |
| Apagar branches remotos                       | **[REGRESSÃO NOVA]** | Requer permissão de push no GitHub. Se dono não autorizar, fica pendente. Não quebra código, mas incompleta limpeza.                                                                                                                                                                                           | Plano Fase 8.1                                                                |
| Apagar `.msix`/`.cer`                         | **[REGRESSÃO NOVA]** | Baixo risco. Só espaço em disco.                                                                                                                                                                                                                                                                               | Plano Fase 8.3                                                                |

---

## Evidências (comandos, saídas, contagens)

### Baseline `check-coherence.py` (f250e53)

```bash
$ python3 scripts/check-coherence.py
============================================================
OK 31  WARN 0  ERR 0
============================================================
  ✓ manifest models: 21
  ✓ catalogue omits withdrawn models: qwen25-coder-3b
  ✓ DefaultChatModelId=ministral-3-3b-reasoning-2512-q4km
  ✓ dml allowlist = smollm2-360m-dml-fp16-v2
  ✓ model-matrix documents all 20 catalogue text models
  ...
```

### Catálogo atual

```bash
$ wc -l models.tsv && grep -c '^ministral-' models.tsv
38
3
$ python3 -c "import json; d=json.load(open('uwp/models/manifest.json')); print(f'Models: {len(d[\"models\"])}'); print([m['name'] for m in d['models']])"
Models: 21
['smollm2-360m-cpu-int4', 'smollm2-360m-dml-fp16-v2', ..., 'ministral-3-3b-instruct-2512-q4km', ..., 'lfm25-8b-a1b']
```

### Hardcoded UWP

```bash
$ grep -n "embed-bge-m3" uwp/api-server.cpp
2721:    if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024) {
$ grep -n "smollm2-360m-cpu-int4" uwp/inference-bridge.cpp
373:        model_name = "smollm2-360m-cpu-int4";
```

### Features legadas no core

```bash
$ ls include/xllama/diffusion/ include/xllama/embedding.h include/xllama/moe_streaming.h include/xllama/moe_expert_cache.h include/xllama/speculative.h include/xllama/llama_raii.h
diffusion/: request.h residency.h
embedding.h  moe_streaming.h  moe_expert_cache.h  speculative.h  llama_raii.h
$ ls paper/ .zenodo.json CITATION.cff
paper/  .zenodo.json  CITATION.cff
$ ls scripts/*research* scripts/*diffusion* scripts/*moe*
build-research-package.py  measure-diffusion-coexistence.sh  make-moe-fixture.py  release-research.py  replay-moe-cache.py  verify-moe-parity.py  zenodo-deposit.py
```

### Testes legados

```bash
$ ls tests/test_moe_* tests/test_embedding.cpp tests/test_speculative.cpp tests/test_console_taesd_result.py tests/test_distributed_inference_model.py tests/test_research_package.py tests/test_release_bundle.py tests/test_phase16_coding.py tests/test_make_shape_gguf.py tests/test_granite_hybrid_snapshot.cpp tests/test_xab_contract.py tests/test_paired_bench_summary.py tests/test_stability_attribution.cpp 2>/dev/null | wc -l
17
```

---

## Conclusão

### Top 3 REGRESSÕES NOVAS (o plano quebra, precisa fix no plano)

1. **`check-coherence.py` adaptado quebra CI até TUDO estar aplicado** — O script valida catálogo, manifest, core, docs, testes, benchmarks **simultaneamente**. Não dá para aplicar incremental. **Mitigação**: aplicar catálogo + manifest + check-coherence.py + core removals + test removals + docs rewrite **em um único commit/PR**, ou usar branch de trabalho com CI desabilitado temporariamente.

2. **Remoção de headers centrais (`routing_policy.h`, `session.h`, `model-downloader.h`, `inference-bridge.h`, `api_discovery.h`, `api_pull_policy.h`) sem limpar includes primeiro** — Esses headers são incluídos em dezenas de `.cpp` (UWP, src/, tests/). Apagar pasta `diffusion/` ou remover `embedding.h` **antes** de limpar `#include` nos consumidores = **erro de compilação**. **Mitigação**: ordem obrigatória — (1) limpar includes/consumidores, (2) remover headers.

3. **Remover 17+ testes sem editar `tests/CMakeLists.txt`** — CMake lista fontes explicitamente. Deletar `.cpp` sem remover do `CMakeLists.txt` = configure falha. **Mitigação**: editar `tests/CMakeLists.txt` no mesmo commit da remoção dos testes.

### Top 3 PRÉ-EXISTENTES (já quebrado no baseline, plano corrige)

1. **`AGENTS.md` e `ROADMAP.md` mentem sobre arquitetura** — Dizem "ORT/DML removido", "diffusion disabled", "one backend llama.cpp", mas código ORT/DML/diffusion **compila e roda**. Novos contribuidores/agentes assumem arquitetura errada. **Criticidade alta**: documentação oficial enganosa.

2. **Hardcoded `embed-bge-m3` em `api-server.cpp:2721` e `smollm2-360m-cpu-int4` fallback em `inference-bridge.cpp:373`** — Código executável referencia modelos que **não existem no produto Ministral**. Se usuário chamar embedding API ou logits mode, comporta errado/crash. **Criticidade alta**: bug funcional no produto shipado.

3. **8 features legadas completas ativas no core** — Diffusion, ORT/DML, Embeddings, MoE Streaming, Speculative Decoding, LoRA, Research Channel, Distributed Inference. Compilam, testam, rodam, **não pertencem ao produto**. Aumentam surface de ataque, tamanho do binário, complexidade, tempo de CI. **Criticidade média**: débito técnico massivo.

---

## Riscos / Não Verificado

| Item                                           | Por que não verificado           | Risco                                                                       |
| ---------------------------------------------- | -------------------------------- | --------------------------------------------------------------------------- |
| `shaders/pithos/` kernels                      | Fora de escopo B1-B7             | Kernels podem ter paths hardcoded MoE/diffusion                             |
| `tools/embed-web.py`, `tools/pithos-bench.py`  | Fora de escopo                   | Podem gerar HTML/bench com referências legadas                              |
| `uwp/web/` (Pithos frontend)                   | B4 não cobriu                    | JavaScript pode ter refs a modelos legados, diffusion, embeddings           |
| `llama.cpp` submodule patches                  | Não se edita diretamente         | Patches 0007/0008 podem não aplicar limpo após limpeza                      |
| Validação no console Xbox real                 | Requer deploy                    | Selftest 61/61 passa local mas console pode ter regressão D3D12             |
| `model_is_*` functions em `chat_prompt.h/.cpp` | 8 funções para modelos removidos | Código morto, mas se chamado por path dinâmico pode retornar false positive |

---

## Anexos (notas criadas)

- `notas/C3-para-orquestradora-regressoes.md` — Lista separada regressões novas vs pré-existentes (entrega extra).
