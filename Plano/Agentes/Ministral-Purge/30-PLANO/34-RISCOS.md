# Riscos e Regressões Conhecidas — Ministral-Purge

> Consolidado dos relatórios B1-B7. Classificados por severidade.

---

## 🔴 CRÍTICOS (Bloqueiam release se não resolvidos)

| #   | Risco                                                                       | Origem             | Impacto                                                                                                              | Mitigação                                                                                                                                                                                                                                     |
| --- | --------------------------------------------------------------------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R1  | **Código ORT/DML/Diffusion/MoE/Speculative/LoRA/Embeddings compila e roda** | B7                 | Produto não é "Ministral-only GGUF D3D12" — tem features legadas ativas no core. Usuário pode acessar via API/flags. | Remoção completa das 8 features (include/, src/, uwp/, scripts/, tests/). Verificação: `grep -r "ort-genai\|diffusion\|moe_streaming\|speculative\|lora\|embedding" include/ src/ uwp/ --include="*.h" --include="*.cpp"` deve retornar zero. |
| R2  | **`check-coherence.py` falha com catálogo atual**                           | B3, B6             | CI vermelho. Valida modelos legados (expect_hosted, DML allowlist, tamanhos, H9).                                    | Aplicar `check-coherence.py` adaptado (A3) ANTES de push. Rodar local: `python3 scripts/check-coherence.py`.                                                                                                                                  |
| R3  | **System prompt PT-BR vs requisito "inglês oficial"**                       | B4, Decisão #2     | UX inconsistente com especificação. Modelo usa template oficial mas app injeta PT-BR.                                | Decisão do dono → mudar `chat_prompt.h` para inglês oficial.                                                                                                                                                                                  |
| R4  | **mmproj Q8_0 vs requisito "F16"**                                          | B1, B4, Decisão #1 | Se F16 for hard requirement, visão não atende spec.                                                                  | Decisão do dono → manter Q8_0 (validado) ou converter para F16.                                                                                                                                                                               |
| R5  | **AGENTS.md e ROADMAP.md mentem sobre estado do código**                    | B7                 | Documentação oficial enganosa. Novos contribuidores/agentes assumem arquitetura errada.                              | Reescrita completa (B2) alinhada com visionpsy2 PR #3.                                                                                                                                                                                        |

---

## 🟡 ALTOS (Podem causar regressão funcional)

| #   | Risco                                                                 | Origem     | Impacto                                                                                                                                            | Mitigação                                                                            |
| --- | --------------------------------------------------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| R6  | **Referências hardcoded em UWP não limpas**                           | B4         | `api-server.cpp:2721` (embed-bge-m3), `inference-bridge.cpp:373` (smollm2 fallback) → crash/comportamento errado se modelos legados referenciados. | Aplicar correções B4 ANTES de limpar catálogo. Testar fallback logits mode.          |
| R7  | **`routing_policy.h` DML allowlist não removida**                     | B3, B4, B7 | `check-coherence.py` falha. Routing pode tentar DML para Ministral (GGUF).                                                                         | Decisão #3 → remover allowlist + código DML/ORT.                                     |
| R8  | **Testes legados não removidos do CI**                                | B3, B6, B7 | `build-linux.yml` roda testes MoE, research, distributed → falhas, tempo de CI desperdiçado.                                                       | Editar `build-linux.yml` removendo steps (linhas 125, 130, 149, 182, 185).           |
| R9  | **`build-research-package.py` e `check-release-metadata.py` quebram** | B3, B6     | Scripts esperam modelos legados/pesquisa. CI falha em steps que não foram limpos.                                                                  | Verificar e adaptar/remover scripts research. Ou remover steps do CI que os chamam.  |
| R10 | **`bench/README.md` e `benchmark-summary.json` não reescritos**       | B6         | `check-coherence.py` valida benchmark summary → falha. Docs enganosas.                                                                             | Reescrita completa (B2/B6) ANTES de push.                                            |
| R11 | **Model picker / chat template quebram com catálogo vazio**           | B4         | Se `manifest.json` ficar só com 1 entrada, UI pode assumir múltiplos.                                                                              | Verificar `mainpage-model.cpp`/`settings.cpp` com 1 modelo. Já dinâmico, mas testar. |

---

## 🟢 MÉDIOS (Débito técnico / qualidade)

| #   | Risco                                                   | Origem | Impacto                                                                                                                                    | Mitigação                                                                             |
| --- | ------------------------------------------------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------- |
| R12 | **Patches model-specific no `patches/`**                | B7     | `0007-lfm2-undeclared-tool-calls-in-auto.patch`, `0008-mtmd-embed-dedup.patch` referenciam LFM2/SmolVLM. Aplicam em `llama.cpp` submodule. | Revisar cada patch: remover se model-specific, manter se correção genérica upstream.  |
| R13 | **`LICENSES/` suja com licenças legadas**               | B7     | Licenças SmolLM2, Qwen3.5, SD-Turbo no repo. Confusão legal, poluição.                                                                     | Limpar `LICENSES/` mantendo só licenças relevantes (Ministral, ggml, llama.cpp base). |
| R14 | **`demo/` scripts quebrados**                           | B7     | Demo usa modelos legados + diffusion. Não roda, má impressão.                                                                              | Reescrever (Decisão #7) ou remover.                                                   |
| R15 | **`docs/api-endpoint.md` documenta features removidas** | B7     | Documenta embeddings, diffusion, pull API, reasoning control legados. Engana desenvolvedores.                                              | Reescrever/limpar na fase de docs (B2).                                               |
| R16 | **`docs/uwp-constraints.md` tem seções DML/ORT**        | B7     | Seções sobre GPU routing DML/ORT que não existem mais no produto.                                                                          | Limpar seções legadas.                                                                |
| R17 | **`docs/positioning.md` cita VisionPsy2-490M**          | B2     | Texto compara com VisionPsy2. Precisa revisão para Ministral.                                                                              | Revisão de texto (não remoção de arquivo).                                            |
| R18 | **Branches remotos stale no GitHub**                    | B5     | 12 branches poluem `git branch -r`, confundem CI/PRs.                                                                                      | `git push origin --delete <branches>` (Decisão do dono: permissão de push).           |

---

## 🔵 BAIXOS (Cosméticos / espaço)

| #   | Risco                                                  | Origem       | Impacto                                                    | Mitigação                                                                           |
| --- | ------------------------------------------------------ | ------------ | ---------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| R19 | **Arquivos `.msix` e `.cer` na raiz local**            | B5           | ~130 MB lixo. Não afeta produto.                           | `rm -f *.msix *.cer` (comando pronto em A5).                                        |
| R20 | **`xllama-ci` 10 commits atrás de `origin/main`**      | B5           | Pode perder fixes recentes.                                | `git pull --ff-only origin main` após limpeza.                                      |
| R21 | **Submódulo `llama.cpp` modificado em `xllama-ci`**    | B5           | `git status` mostra `modified content`. Pode afetar build. | Verificar se modificação é intencional (patches) ou sujeira.                        |
| R22 | **Worktree da sessão (`ministral-cleanup`) não limpa** | Orquestração | Worktree temporário fica no disco.                         | Remover ao final: `git worktree remove /home/sco/Code/worktrees/ministral-cleanup`. |

---

## Riscos de NÃO Verificado (Gaps de Cobertura)

| #   | Item                                                 | Por que não verificado         | Risco                                                                    |
| --- | ---------------------------------------------------- | ------------------------------ | ------------------------------------------------------------------------ |
| NV1 | `shaders/pithos/` kernels                            | B7 não verificou profundamente | Kernels podem ter paths hardcoded para modelos legados (MoE, diffusion)  |
| NV2 | `tools/embed-web.py`, `tools/pithos-bench.py`        | Fora de escopo B1-B6           | Podem gerar HTML/bench com referências legadas                           |
| NV3 | `uwp/web/` (Pithos frontend)                         | B4 não cobriu                  | JavaScript pode ter referências a modelos legados, diffusion, embeddings |
| NV4 | `llama.cpp` submodule patches                        | Não se edita diretamente       | Patches 0007/0008 podem não aplicar limpo após limpeza                   |
| NV5 | `test_cpu_smoke.py`, `test_session.cpp` opt-in tests | B6 não rodou (regra subagente) | Testes com `XLLAMA_TEST_MODEL` podem falhar sem modelo real              |
| NV6 | Validação no console Xbox real                       | Não rodado (requer deploy)     | Selftest 61/61 passa local mas console pode ter regressão D3D12          |

---

## Matriz de Mitigação por Fase

| Fase                             | Riscos Endereçados | Verificação de Saída                                                                                                     |
| -------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| **Implementação catálogo (B1)**  | R2, R10            | `models.tsv` e `manifest.json` só Ministral; `check-coherence.py` passa catalogue checks                                 |
| **Implementação docs (B2)**      | R5, R15, R16, R17  | `docs/` limpa; AGENTS.md/ROADMAP.md reescritos; links OK                                                                 |
| **Implementação CI (B3)**        | R2, R8, R9         | `release-research.yml` removido; `build-linux.yml` limpo; `check-coherence.py` adaptado passa                            |
| **Implementação UWP (B4)**       | R6, R7, R11        | Hardcoded removidos; routing DML limpo; model picker funciona com 1 modelo                                               |
| **Implementação core (B7 gaps)** | R1, R12, R13       | 8 features removidas; patches limpos; LICENSES limpo                                                                     |
| **Implementação testes (B6)**    | R8, R9, R10        | Testes legados removidos; CI verde; bench reescrito                                                                      |
| **Limpeza local (B5)**           | R18, R19, R20, R21 | Branches remotos apagados; lixo removido; `xllama-ci` atualizado                                                         |
| **Validação final**              | R3, R4, NV1-NV6    | Decisões do dono aplicadas; `check-coherence.py` 0 erros; prettier limpo; CI verde; console validation runbook executado |

---

## Critérios de "Pronto para PR"

Todos os abaixo devem ser **verificados** (não apenas assumidos):

- [ ] `models.tsv` = 3 linhas (2 modelos + 1 mmproj) + cabeçalho
- [ ] `uwp/models/manifest.json` = 1 entrada (Ministral Instruct) + estrutura
- [ ] `check-coherence.py` roda com **zero erros** (zero warnings ideal)
- [ ] `prettier --check .` passa (ou `prettier --write .` aplicado)
- [ ] `build-linux.yml` CI passa no GitHub Actions (sem jobs legados)
- [ ] `build-uwp.yml` CI passa (manifest assinado corretamente)
- [ ] `sanitizers.yml` e `codeql.yml` passam
- [ ] `docs/` não tem pastas `audit/`, `research/`, `superpowers/`, `releases/v1.7-v1.9`, `phase*`
- [ ] 9 arquivos reescritos (README, AGENTS, ROADMAP, CHANGELOG, docs/README, model-matrix, model-selection, console-validation-runbook, bench/README)
- [ ] `include/xllama/diffusion/` removido
- [ ] ORT/DML paths removidos de `routing_policy.h`, `session.h`, `model-downloader.h`, `inference-bridge.h`, `api_discovery.h`, `api_pull_policy.h`
- [ ] `embedding.h`, `moe_streaming.h/.cpp`, `speculative.h`, `llama_raii.h` (LoRA parts) removidos/limpos
- [ ] `paper/`, `.zenodo.json`, `CITATION.cff` removidos
- [ ] `scripts/*research*`, `scripts/*diffusion*`, `scripts/*moe*` removidos
- [ ] Testes MoE, embeddings, speculative, TAESD, distributed, research, phase16 removidos
- [ ] `patches/0007`, `0008` revisados/removidos
- [ ] `LICENSES/` limpo (só Ministral/ggml/llama.cpp base)
- [ ] `demo/` reescrito ou removido
- [ ] `bench/README.md` e `benchmark-summary.json` reescritos só Ministral
- [ ] Diretório local: 2 checkouts limpos, sem branches stale, sem lixo
- [ ] Decisões do dono (#1-8) aplicadas
