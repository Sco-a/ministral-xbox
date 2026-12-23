# C3 → Orquestradora: Regressões Novas vs. Pré-existentes

> Lista separada para priorização no plano. Base: baseline `origin/main` f250e53.

---

## REGRESSÕES NOVAS (o plano quebra algo que funciona HOJE)

### Críticas (precisam fix/ordem no plano)

| #    | Regressão                                                                                                                                                                           | Onde no plano   | Fix necessário                                                                                                                                                                            |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| RN1  | `check-coherence.py` adaptado falha até TODAS as mudanças aplicadas                                                                                                                 | Fase 4.2        | Aplicar catálogo + manifest + core removals + test removals + docs rewrite + check-coherence.py **em commit único** ou desabilitar CI temporariamente                                     |
| RN2  | Remover `include/xllama/diffusion/` antes de limpar includes em UWP/src = erro de compilação                                                                                        | Fase 6.1        | Ordem: (1) limpar `#include "diffusion/..."` em `uwp/MainPage.h`, `model-downloader.h`, `inference-bridge.h`, `demo/`, `scripts/`; (2) `rm -rf include/xllama/diffusion/`                 |
| RN3  | Remover ORT/DML de `routing_policy.h`, `session.h`, `model-downloader.h`, `inference-bridge.h`, `api_discovery.h`, `api_pull_policy.h` sem limpar consumidores = erro de compilação | Fase 6.2        | Ordem: (1) remover includes/usos em `.cpp`; (2) limpar headers; (3) remover headers se vazios                                                                                             |
| RN4  | Remover `embedding.h` antes de limpar `api_discovery.h` endpoint + `uwp/api_discovery.cpp` = erro                                                                                   | Fase 6.3        | Ordem: (1) remover embedding endpoint de `api_discovery.h/.cpp`; (2) `rm include/xllama/embedding.h`                                                                                      |
| RN5  | Remover MoE/Speculative/LoRA headers sem ajustar `session.h`, `inference_params.h`, `session_spec.h`, `decode_loop.h`, `tests/CMakeLists.txt` = erro                                | Fase 6.4-6.6    | Editar headers consumidores + `tests/CMakeLists.txt` no mesmo commit                                                                                                                      |
| RN6  | Remover 17+ testes sem editar `tests/CMakeLists.txt` = CMake configure falha                                                                                                        | Fase 7.1        | Editar `tests/CMakeLists.txt` removendo entradas junto com delete dos `.cpp`                                                                                                              |
| RN7  | Editar `build-linux.yml` removendo steps ANTES de deletar testes = CI falha steps missing                                                                                           | Fase 4.3 vs 7.1 | Ordem: (1) deletar testes; (2) editar `build-linux.yml`                                                                                                                                   |
| RN8  | Corrigir hardcoded UWP (`embed-bge-m3`, `smollm2` fallback) pode quebrar se manifest entry não tiver `role`/`n_ctx` esperado                                                        | Fase 5.1        | Validar `manifest.json` final tem `role: "embedding"` (não tem — só 1 entry gguf). Precisa decidir: (a) adicionar embedding entry no manifest, ou (b) remover embedding API completamente |
| RN9  | Reduzir `manifest.json` a 1 entry pode expor edge cases no model picker (assume `length > 1`)                                                                                       | Fase 2.2        | Testar `mainpage-model.cpp`/`settings.cpp` com 1 modelo; adicionar guard se necessário                                                                                                    |
| RN10 | Patches `0007`, `0008` removidos podem quebrar `llama.cpp` build se contêm fixes upstream necessários                                                                               | Fase 6.9        | Revisar cada patch: `git apply --check` no submodule; manter se fix genérico, remover se model-specific                                                                                   |

### Médias (janela de falha temporária)

| #    | Regressão                                                                            | Onde     | Mitigação                                                            |
| ---- | ------------------------------------------------------------------------------------ | -------- | -------------------------------------------------------------------- |
| RN11 | Reescrever 9 docs + links relativos quebram `check-coherence.py` links check até fim | Fase 3.2 | Aplicar reescrita + `check-coherence.py` adaptado no mesmo commit    |
| RN12 | `bench/results/` limpeza perde histórico de comparação                               | Fase 7.3 | Decisão #8 já aceita; documentar que histórico legados foi arquivado |
| RN13 | `demo/` scripts reescritos — janela onde demo não roda                               | Fase 6.9 | Reescrever completo em um commit; não deixar parcial                 |
| RN14 | Apagar branches remotos requer permissão push GitHub                                 | Fase 8.1 | Dono deve autorizar; se não, item fica pendente (não quebra código)  |

### Baixas

| #    | Regressão                                                                   | Onde     |
| ---- | --------------------------------------------------------------------------- | -------- |
| RN15 | `xllama-ci` 10 commits atrás — `git pull` pode trazer conflitos com patches | Fase 8.4 |
| RN16 | Worktree da sessão temporária fica no disco se não removida                 | Fase 9.5 |

---

## PRÉ-EXISTENTES (já quebrado no baseline f250e53 — plano CORRIGE)

### Críticas (bugs funcionais / mentiras na doc oficial)

| #   | Falha pré-existente                                                                                                         | Evidência baseline                                                                                                      | Plano corrige em                |
| --- | --------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | ------------------------------- |
| PE1 | `AGENTS.md:16-19` mente: "ORT/DML lane was removed"                                                                         | `grep -r "ort-genai\|DirectML" include/ uwp/ --include="*.h"` → múltiplos hits                                          | Fase 3.2 (reescreve AGENTS.md)  |
| PE2 | `AGENTS.md:218` mente: "diffusion/ = disabled in this fork"                                                                 | `ls include/xllama/diffusion/` → 2 headers; UWP integra; demo usa                                                       | Fase 3.2 (reescreve AGENTS.md)  |
| PE3 | `README.md:7-11` omite embeddings/diffusion/ORT paths que compilam e rodam                                                  | `README.md` diz "one backend (llama.cpp on D3D12)"                                                                      | Fase 3.2 (reescreve README.md)  |
| PE4 | `ROADMAP.md:59-68` prioridade 4 = "Catalogue and platform exploration", MoE, DirectML                                       | Contradiz "Ministral only"                                                                                              | Fase 3.2 (reescreve ROADMAP.md) |
| PE5 | `uwp/api-server.cpp:2721` hardcoded `embed-bge-m3` validação                                                                | `grep -n "embed-bge-m3" uwp/api-server.cpp` → linha 2721                                                                | Fase 5.1                        |
| PE6 | `uwp/inference-bridge.cpp:373` hardcoded `smollm2-360m-cpu-int4` fallback                                                   | `grep -n "smollm2-360m-cpu-int4" uwp/inference-bridge.cpp` → linha 373                                                  | Fase 5.1                        |
| PE7 | `routing_policy.h` DML allowlist hardcoded `smollm2-360m-dml-fp16-v2`                                                       | Linhas 306, 316; `check-coherence.py` valida como OK                                                                    | Fase 5.2 (Decisão #3)           |
| PE8 | System prompt PT-BR em `chat_prompt.h:16,21-31` — template oficial é inglês                                                 | `head -50 include/xllama/chat_prompt.h`                                                                                 | Fase 5.2 (Decisão #2)           |
| PE9 | 8 features legadas completas ativas no core (diffusion, ORT/DML, embeddings, MoE, speculative, LoRA, research, distributed) | `ls include/xllama/diffusion/ embedding.h moe_streaming.h speculative.h llama_raii.h` + `paper/` + `scripts/*research*` | Fase 6 (remove todas)           |

### Altas (poluição / débito técnico)

| #    | Falha pré-existente                                                                                                  | Evidência                                                                                  | Plano corrige                         |
| ---- | -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------- |
| PE10 | `models.tsv` tem 17 modelos legados (Qwen, Gemma, LFM, SmolLM, embeddings, SD-Turbo)                                 | `wc -l models.tsv` → 38; só 3 Ministral                                                    | Fase 2.1                              |
| PE11 | `manifest.json` tem 20 modelos legados (só 1 Ministral)                                                              | `python3 -c "..."` → 21 models                                                             | Fase 2.2                              |
| PE12 | `check-coherence.py` passa (31 OK) validando estado **legado** como correto                                          | `python3 scripts/check-coherence.py` → OK 31, valida DML allowlist, 20 modelos, H9 legados | Fase 4.2 (adapta para Ministral-only) |
| PE13 | 18 entradas legadas em `docs/` (audit/, research/, superpowers/, releases v1.7-v1.9, phase*, technical-report, etc.) | `ls docs/`                                                                                 | Fase 3.1                              |
| PE14 | 17+ testes legados passam testando features removidas                                                                | `ls tests/test_moe_* test_embedding.cpp test_speculative.cpp ...`                          | Fase 7.1                              |
| PE15 | `bench/README.md` (80 KB) documenta ORT/DML, probes multi-modelo, XAB                                                | `wc -l bench/README.md`                                                                    | Fase 7.2 (reescreve)                  |
| PE16 | `bench/benchmark-summary.json` tem dados legados                                                                     | `cat bench/benchmark-summary.json`                                                         | Fase 7.2                              |
| PE17 | `bench/results/` 100+ arquivos legados                                                                               | `find bench/results -type f                                                                | wc -l`                                | Fase 7.3 |
| PE18 | Patches `0007` (LFM2-specific), `0008` (SmolVLM/LFM2) no `patches/`                                                  | `cat patches/0007-*.patch`                                                                 | Fase 6.9                              |
| PE19 | `LICENSES/` tem SmolLM2, Qwen3.5, SD-Turbo                                                                           | `ls LICENSES/`                                                                             | Fase 6.9                              |
| PE20 | `demo/` scripts usam modelos legados + diffusion                                                                     | `cat demo/demo-script.json`                                                                | Fase 6.9                              |
| PE21 | `model_is_*` functions (8) para modelos removidos em `chat_prompt.h/.cpp`                                            | `grep "model_is_" include/xllama/chat_prompt.h`                                            | Fase 6.9 (limpeza B7)                 |
| PE22 | 12 branches remotos stale no GitHub                                                                                  | `git ls-remote --heads origin`                                                             | Fase 8.1                              |
| PE23 | 3 branches locais extras                                                                                             | `git branch` nos checkouts locais                                                          | Fase 8.2                              |
| PE24 | 6 `.msix` + 2 `.cer` na raiz local (~130 MB)                                                                         | `ls ~/Code/Projetos/XboxQwen35/*.msix *.cer`                                               | Fase 8.3                              |
| PE25 | `xllama-ci` 10 commits atrás de `origin/main`                                                                        | `git log --oneline origin/main..HEAD`                                                      | Fase 8.4                              |

### Médias

| #    | Falha pré-existente                                                     | Evidência                                       |
| ---- | ----------------------------------------------------------------------- | ----------------------------------------------- |
| PE26 | `release-research.yml` roda workflow para canal removido                | `.github/workflows/release-research.yml` existe |
| PE27 | `build-linux.yml` roda testes MoE, research, distributed, pithos parity | Linhas 125, 130, 149, 182, 185                  |

---

## Resumo para Orquestradora

**Prioridade 1 (bloqueiam PR se não endereçados):**

- RN1, RN2, RN3, RN4, RN5, RN6, RN7 — ordem de execução crítica no plano
- PE1-PE9 — mentiras na doc oficial + bugs funcionais UWP + 8 features legadas ativas

**Prioridade 2 (devem estar no plano):**

- RN8, RN9, RN10, RN11 — validação UWP, model picker, patches, links
- PE10-PE21 — catálogo, manifest, check-coherence, docs, testes, bench, patches, licenses, demo, model_is_*

**Prioridade 3 (limpeza local / cosmético):**

- RN12-RN16, PE22-PE27 — branches, artefatos, worktree, CI workflows legados

**Decisões do dono que afetam regressões:**

- #1 (mmproj Q8_0 vs F16) → afeta manifest/catálogo coerência
- #2 (system prompt EN) → PE8
- #3 (routing_policy.h DML remover) → PE7, RN3
- #4 (manter build/) → RN15
- #7 (demo/ reescrever) → RN13
- #8 (bench/results limpar) → RN12
