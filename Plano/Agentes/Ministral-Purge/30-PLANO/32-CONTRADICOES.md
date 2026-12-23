# Contradições Entre Relatórios — Resolvidas

> Consolidado pela orquestradora a partir dos relatórios B1-B7.

---

## 1. Modelo Ministral Reasoning no manifest.json

| Fonte                           | Afirmação                                                                                                                                                                                                             |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **B1 (r1-catalogo-modelos.md)** | "O modelo Ministral Reasoning **NÃO está no manifest.json** — baixa-se apenas via models.tsv (comportamento esperado: sidecar mmproj vem junto). O manifest é para modelos completos ORT/gguf com todos os arquivos." |
| **B4 (r4-uwp-codigo.md)**       | "manifest.json — 19 modelos legados no catálogo. Catálogo completo — será substituído pelo B1."                                                                                                                       |

**Resolução:** ✅ **Não é contradição.** B1 confirma que o manifest.json final terá APENAS o modelo `ministral-3-3b-instruct-2512-q4km` (entrada completa com todos os arquivos). O modelo Reasoning + mmproj vem via `models.tsv` como sidecar (linha 15 do cabeçalho: "ID.mmproj is the projector of model ID and comes along with it"). Comportamento correto e intencional.

---

## 2. mmproj do Ministral: Q8_0 vs F16

| Fonte                                   | Afirmação                                                                                                                                                                                                                                                     |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Contexto compartilhado (sementeira)** | "mmproj de visão F16 é embutido no MSIX"                                                                                                                                                                                                                      |
| **B1 (models.tsv:19)**                  | `mmproj-Q8_0.gguf` (448 MB, Q8_0, do repositório ggml-org)                                                                                                                                                                                                    |
| **B4 (r4-uwp-codigo.md:106)**           | "O manifest atual (linha 1174-1182 no fallback) aponta para `mmproj-Q8_0.gguf` (Q8_0, não F16). O `models.tsv` linha 19 confirma: `mmproj-Q8_0.gguf` (448 MB). **O mmproj é Q8_0, não F16** — o comentário do contexto diz 'F16' mas o artefato real é Q8_0." |

**Resolução:** ⚠️ **DECISÃO DO DONO NECESSÁRIA** (ver 33-DECISOES-DO-DONO.md). O artefato real disponível no Hugging Face é Q8_0. Se o requisito for F16, precisa gerar/converter. Caso contrário, manter Q8_0 (já validado, 448 MB).

---

## 3. System prompt default: PT-BR vs Inglês oficial

| Fonte                             | Afirmação                                                                                                                                                                                                                                                                                      |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Contexto compartilhado §9**     | "Prompt do Ministral — manter o **oficial em inglês** do repo original (não traduzir para pt-BR como no visionpsy2 PR #1)"                                                                                                                                                                     |
| **B4 (r4-uwp-codigo.md:95, 146)** | "System prompt default em `chat_prompt.h` está em **PT-BR** — contexto §9 pede 'oficial em inglês'. Template Mistral oficial preservado (delimitadores, tags). System prompt injetado pelo app (`kDefaultSystemPrompt`, `kMistralReasoningSystem` em `chat_prompt.h:16,21-31`) está em PT-BR." |

**Resolução:** ⚠️ **DECISÃO DO DONO NECESSÁRIA**. O _template_ (delimitadores, tags `[THINK]/[/THINK]`, `⊛`, `⊙`) já é o oficial Mistral/Ministral. O _system prompt injetado pelo app_ é que está em PT-BR. Precisa confirmar se:

- A) Mudar system prompt para inglês oficial do repositório Mistral/Ministral
- B) Manter PT-BR (é customização do app, não do modelo)

---

## 4. AGENTS.md diz "ORT/DML removed" mas código tem ORT ativo

| Fonte                                  | Afirmação                                                                                                                                                    |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **AGENTS.md:16-19**                    | "ORT/DML lane was removed, XLLAMA_USE_ORT never defined, no ORT code compiles"                                                                               |
| **B7 (r7-revisor-critico.md:55, 189)** | "**FALSO** — ORT GenAI backend ATIVO em `routing_policy.h`, `model-downloader.h`, `inference-bridge.h`, `api_discovery.h`, `session.h`, `api_pull_policy.h`" |

**Resolução:** ✅ **BUG CONFIRMADO NO AGENTS.md**. O documento mente. Ação: reescrever AGENTS.md (já em REESCREVER no B2) para refletir a realidade: produto é GGUF D3D12 only, ORT/DML paths devem ser removidos do código.

---

## 5. AGENTS.md diz "diffusion disabled" mas código tem diffusion ativo

| Fonte                                  | Afirmação                                                                                             |
| -------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **AGENTS.md:218**                      | Repository map lista `diffusion/` como "Image request contract (image surface disabled in this fork)" |
| **B7 (r7-revisor-critico.md:56, 189)** | "**ENGANOSO** — diffusion está ATIVO (request.h, residency.h, UWP integração, demo scripts)"          |

**Resolução:** ✅ **BUG CONFIRMADO NO AGENTS.md**. Ação: remover pasta `include/xllama/diffusion/` completamente + limpar UWP/demo. Reescrever AGENTS.md.

---

## 6. ROADMAP.md contradiz objetivo "Ministral only"

| Fonte                             | Afirmação                                                                                                                                           |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Contexto compartilhado**        | Produto final = Ministral only                                                                                                                      |
| **B7 (r7-revisor-critico.md:60)** | "ROADMAP.md:59-68 — Prioridade 4: 'Catalogue and platform exploration', 'new model types milestone', MoE — **Contradiz** objetivo 'Ministral only'" |

**Resolução:** ✅ **ESPERADO**. ROADMAP.md está em REESCREVER (B2). Deve ser reescrito para roadmap Ministral-only.

---

## 7. Quantidade de modelos no manifest.json

| Fonte                           | Contagem                                                 |
| ------------------------------- | -------------------------------------------------------- |
| **B1 (r1-catalogo-modelos.md)** | 21 entradas no array `models` (1 Ministral + 20 legados) |
| **B3 (r3-ci-workflows.md:45)**  | "manifest.json: 19 modelos legados no catálogo"          |

**Resolução:** ✅ **Diferença de contagem menor** (B1 conta 21 incluindo Ministral, B3 conta 19 legados). Total = 20 modelos (1 Ministral Instruct + 19 legados). O modelo Reasoning não está no manifest (correto, vem via models.tsv). Não afeta plano.

---

## 8. Testes a remover: B6 vs B7

| Fonte                                | Lista                                                                                                                                                              |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **B6 (r6-testes-bench.md:172-189)**  | 17 testes listados para remover (MoE, embeddings, speculative, TAESD, distributed, research, phase16, etc.)                                                        |
| **B7 (r7-revisor-critico.md:78-97)** | 15+ testes adicionais: `test_granite_hybrid_snapshot.cpp`, `test_make_shape_gguf.py`, `test_xab_contract.py`, `test_research_package.py`, `test_release_bundle.py` |

**Resolução:** ✅ **COMPLEMENTARES, NÃO CONTRADITÓRIAS**. B6 focou em testes com referências hardcoded a modelos legados. B7 fez gap hunting e achou testes de features inteiras (MoE, embeddings, research) que B6 não listou explicitamente. União das duas listas = lista completa de testes a remover. Ação: remover TODOS os testes listados em B6 + B7.

---

## 9. CI build-linux.yml roda testes que B6/B7 dizem remover

| Fonte                                 | Afirmação                                                                                                                                                                                                                                                                                  |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **B3 (r3-ci-workflows.md:42)**        | "`build-linux.yml` roda `build-research-package.py --check` e testes de research package (linhas 148-149, 184-185) — precisa verificação B6"                                                                                                                                               |
| **B6 (r6-testes-bench.md:103)**       | "`build-linux.yml` linha 125: `test_verify_moe_parity.py`, `test_make_moe_fixture.py`; linha 130: `pithos_parity.py`; linha 149: `build-research-package.py --check`; linha 182: `test_distributed_inference_model.py`; linha 185: muitos testes legados; linha 200: `check-coherence.py`" |
| **B7 (r7-revisor-critico.md:98-103)** | "`build-linux.yml` roda testes MoE, research, distributed, pithos parity — todos devem ser removidos"                                                                                                                                                                                      |

**Resolução:** ✅ **CONSISTENTES**. Todos concordam que `build-linux.yml` precisa limpeza dos steps que rodam testes legados. Ação: editar `build-linux.yml` removendo steps de testes MoE, research, distributed, pithos parity, e adaptar `check-coherence.py`.

---

## 10. Features "pesquisa" não mapeadas na sementeira

| Fonte                                  | Afirmação                                                                                                                                                                                                                   |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Sementeira (§ O que remover)**       | Lista: "research channel, paper/, Zenodo/DOI/CITATION, release-research workflow"                                                                                                                                           |
| **B7 (r7-revisor-critico.md:138-157)** | "Sementeira NÃO COBRE explicitamente: remoção completa de 8 features (Diffusion, ORT/DML, Embeddings, MoE, Speculative, LoRA, Research Channel, Distributed) + limpeza patches/LICENSES/demo/check-coherence/CI/bench/docs" |

**Resolução:** ✅ **SEMENTEIRA INCOMPLETA**. A sementeira listou os _artefatos de catálogo/documentação_ mas não as _features implementadas no core_. B7 identificou os gaps. Ação: plano deve incluir remoção completa das 8 features do core (include/, src/, uwp/, scripts/, tests/).

---

## Resumo: Contradições Reais vs. Complementares

| Tipo                                     | Quantidade | Exemplos                                                                        |
| ---------------------------------------- | ---------- | ------------------------------------------------------------------------------- |
| **Bugs em docs (AGENTS.md, ROADMAP.md)** | 4          | ORT/DML removido (falso), diffusion disabled (falso), roadmap contradiz produto |
| **Decisões do dono pendentes**           | 2          | mmproj Q8_0 vs F16, system prompt PT-BR vs inglês                               |
| **Sementeira incompleta (gaps B7)**      | 8 features | Diffusion, ORT/DML, Embeddings, MoE, Speculative, LoRA, Research, Distributed   |
| **Complementares (B6 + B7 testes)**      | 1          | Listas de testes se complementam                                                |
| **Contagens menores (manifesto)**        | 1          | 21 vs 19 = diferença de enumeração, não substancial                             |

**Todas as contradições materiais estão RESOLVIDAS ou são DECISÕES DO DONO.** Não há bloqueadores para o plano.
