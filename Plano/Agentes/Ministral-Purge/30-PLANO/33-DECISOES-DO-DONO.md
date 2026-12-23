# Decisões do Dono — Ministral-Purge

> Itens que exigem escolha do dono (não são decisões técnicas). A orquestradora recomenda; o dono decide.

---

## 1. mmproj do Ministral: Q8_0 (atual) vs F16 (requisito original)

**Contexto:**

- Artefato real no Hugging Face: `mmproj-Q8_0.gguf` (448 MB, Q8_0)
- Contexto compartilhado menciona "mmproj de visão F16 é embutido no MSIX"
- `models.tsv` e `model-downloader.cpp` fallback usam Q8_0
- Q8_0 já validado no catálogo (status `validated`)

**Opções:**

| Opção                      | Descrição                                                                                              | Custo                                             | Recomendação                                 |
| -------------------------- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------- | -------------------------------------------- |
| **A) Manter Q8_0** (atual) | Usar o artefato já validado e disponível. Q8_0 = 448 MB, qualidade suficiente para visão.              | Zero — já funciona                                | ✅ **Recomendada** — pragmatismo, zero risco |
| **B) Converter para F16**  | Gerar/converter mmproj para F16 (fp16), ~800+ MB. Precisa pipeline de conversão, validação no console. | Alto — dias de trabalho, risco de regressão visão | Só se F16 for requisito hard                 |

**Pergunta ao dono:** O requisito "F16" no contexto é um requisito real (qualidade/precisão) ou era descrição desatualizada? Se não for hard requirement, **manter Q8_0**.

---

## 2. System prompt default: PT-BR (atual) vs Inglês oficial

**Contexto:**

- Template Mistral/Ministral (delimitadores, tags `[THINK]/[/THINK]`, `⊛`, `⊙`) já é oficial ✓
- System prompt injetado pelo app (`kDefaultSystemPrompt`, `kMistralReasoningSystem` em `chat_prompt.h:16,21-31`) está em **PT-BR**
- Contexto §9: "Manter o oficial em inglês do repo original (não traduzir para pt-BR como no visionpsy2 PR #1)"

**Opções:**

| Opção                            | Descrição                                                                                                                      | Custo                             | Recomendação                                             |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | --------------------------------- | -------------------------------------------------------- |
| **A) Mudar para inglês oficial** | Substituir `kDefaultSystemPrompt` e `kMistralReasoningSystem` pelos textos oficiais do repositório Mistral/Ministral (inglês). | Baixo — edição em `chat_prompt.h` | ✅ **Recomendada** — alinhamento com "oficial em inglês" |
| **B) Manter PT-BR**              | O template do modelo está correto; o system prompt é customização do app para usuário BR.                                      | Zero                              | Só se dono preferir UX em PT-BR                          |

**Pergunta ao dono:** "Oficial em inglês" se refere ao _template_ (já oficial) ou ao _system prompt injetado_? Se for o system prompt, **mudar para inglês oficial**.

---

## 3. routing_policy.h DML allowlist: remover ou esvaziar?

**Contexto:**

- Produto é GGUF D3D12 only (não DML/ORT)
- `routing_policy.h:305-306,316` tem `gpu_model == "smollm2-360m-dml-fp16-v2"` hardcoded
- `check-coherence.py` adaptado valida que NÃO existe mais
- Código de routing DML/ORT deve ser removido completamente (B7)

**Opções:**

| Opção                                     | Descrição                                                                                      | Custo                     | Recomendação                                    |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------- | ----------------------------------------------- |
| **A) Remover allowlist + código DML/ORT** | Apagar `dml_text_model_ok_fn`, remover includes ORT, limpar `routing_policy.h` para GGUF-only. | Médio — toca routing core | ✅ **Recomendada** — limpeza completa, coerente |
| **B) Esvaziar allowlist (manter stub)**   | Deixar função retornando `false` sempre, manter stubs para não quebrar build.                  | Baixo                     | Débito técnico — código morto                   |

**Pergunta ao dono:** Dado que B7 recomenda remoção completa do backend ORT/DML (incluindo `routing_policy.h` paths), **Opção A** é o caminho natural. Confirmar?

---

## 4. Limpar `xllama-ci/build/` (645 MB) no diretório local?

**Contexto:**

- `xllama-ci/build/` = 645 MB
- Total atual ~1.3 GB; sem build/ = ~515 MB
- Build é regenerável pelo CI (cmake --preset=ones-gpu && cmake --build build)
- Diretório local deve ficar "2 checkouts limpos (~1.3GB é esperado para os 2 repos completos)"

**Opções:**

| Opção                 | Descrição                                    | Tamanho final | Recomendação                                             |
| --------------------- | -------------------------------------------- | ------------- | -------------------------------------------------------- |
| **A) Manter build/**  | ~1.16 GB total (dentro do "~1.3GB esperado") | ~1.16 GB      | ✅ **Recomendada** — evita rebuild local, dentro da meta |
| **B) Remover build/** | ~515 MB total (bem abaixo da meta)           | ~515 MB       | Só se espaço for crítico                                 |

**Pergunta ao dono:** A meta "~1.3GB para 2 checkouts completos" inclui o `build/`? Se sim, **manter (A)**. Se quiser mais enxuto, **remover (B)**.

---

## 5. Escopo da reescrita de AGENTS.md

**Contexto:**

- AGENTS.md tem bugs: diz "ORT/DML removed" (falso), "diffusion disabled" (falso)
- Produto final = Ministral-only GGUF D3D12
- AGENTS.md está em REESCREVER (B2)

**Opções:**

| Opção                                          | Descrição                                                                                                                                                                                                                                            | Recomendação                                                 |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| **A) Reescrever completo para Ministral-only** | Novo AGENTS.md descrevendo só: llama.cpp D3D12, Ministral models, Pithos UWP/web, LAN API, chat template, vision/mmproj, bench/probes, console validation. Remover tudo sobre ORT, DML, diffusion, MoE, embeddings, research, multi-model catalogue. | ✅ **Recomendada** — documento honesto, alinhado com produto |
| **B) Patch mínimo**                            | Corrigir só as mentiras (ORT/DML, diffusion), manter estrutura multi-modelo.                                                                                                                                                                         | Débito técnico — documento mente por omissão                 |

**Pergunta ao dono:** Confirmar **reescrita completa (A)** alinhada com visionpsy2 PR #3 (que reescreveu AGENTS.md para VisionPsy2-only)?

---

## 6. ROADMAP.md: reescrever para Ministral-only ou manter estrutura?

**Contexto:**

- ROADMAP.md atual tem prioridades para "Catalogue and platform exploration", "new model types milestone", MoE
- Contradiz produto Ministral-only
- ROADMAP.md está em REESCREVER (B2)

**Opções:**

| Opção                         | Descrição                                                                                                                                                            | Recomendação                            |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| **A) Roadmap Ministral-only** | Foco: otimização D3D12 (prefill/decode), visão multimodal, tool calling, console validation, performance tuning. Sem scouting de modelos, sem MoE, sem multi-modelo. | ✅ **Recomendada** — roadmap honesto    |
| **B) Roadmap "aspiracional"** | Manter estrutura mas marcar itens legados como "deprecated/removed".                                                                                                 | Confuso — mistura produto com histórico |

**Pergunta ao dono:** Confirmar **roadmap Ministral-only (A)**?

---

## 7. `demo/` scripts: remover ou reescrever?

**Contexto:**

- `demo/demo-script.json` e `demo/demo-showcase-script.json` usam modelos legados + diffusion (`generate_image`)
- B7: "Reescrever — scripts usam modelos legados + diffusion"

**Opções:**

| Opção                                 | Descrição                                                                 | Recomendação                                   |
| ------------------------------------- | ------------------------------------------------------------------------- | ---------------------------------------------- |
| **A) Reescrever para Ministral-only** | Demo de chat + visão com Ministral. Remover `generate_image` (diffusion). | ✅ **Recomendada** — demo funcional do produto |
| **B) Remover pasta `demo/`**          | Não é essencial para produto; docs/screenshots cobrem.                    | Aceitável se demo não for prioritária          |

**Pergunta ao dono:** Demo é necessária para validação/visualização? Se sim, **reescrever (A)**. Se não, **remover (B)**.

---

## 8. `bench/results/` — limpar tudo ou manter receipts Ministral?

**Contexto:**

- 100+ arquivos CSV/JSONL de modelos legados
- B6: "Limpar: manter apenas receipts do d3d12 selftest e Ministral"
- B7 confirma

**Opções:**

| Opção                                       | Descrição                                               | Recomendação                              |
| ------------------------------------------- | ------------------------------------------------------- | ----------------------------------------- |
| **A) Manter só Ministral + d3d12 selftest** | Apagar tudo que não seja Ministral ou selftest kernels. | ✅ **Recomendada** — evidência do produto |
| **B) Arquivar em branch/tag**               | `git tag legacy-benchmarks-<date>` antes de apagar.     | Extra — se quiser histórico               |

**Pergunta ao dono:** Confirmar **limpeza direta (A)**? Histórico fica no git de qualquer forma.

---

## Resumo das Decisões — **CONFIRMADAS PELO DONO**

| #   | Decisão                   | Decisão Final                             | Observação do Dono                                                                    |
| --- | ------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------- |
| 1   | mmproj Q8_0 vs F16        | **Manter Q8_0** (atual, 448 MB, validado) | —                                                                                     |
| 2   | System prompt PT-BR vs EN | **Trocar para inglês oficial**            | "Projeto era pessoal, agora público MIT — filosofia neutra, não configuração pessoal" |
| 3   | routing_policy.h DML      | **Remover completo**                      | GGUF D3D12 only                                                                       |
| 4   | Limpar `xllama-ci/build/` | **Limpar (remover)**                      | Reduz de ~1.16GB para ~515MB                                                          |
| 5   | AGENTS.md reescrita       | **Completa**                              | Remover herança inútil de projetos base                                               |
| 6   | ROADMAP.md reescrita      | **Ministral-only**                        | —                                                                                     |
| 7   | `demo/` scripts           | **Remover completamente**                 | —                                                                                     |
| 8   | `bench/results/` limpeza  | **Remover completamente**                 | Histórico fica no git                                                                 |

---

## Diretrizes Adicionais do Dono para Documentação

1. **Sem meta-comentários cringe** — não escrever "ministral only", "apenas Ministral", etc. É óbvio pelo contexto.
2. **Corrigir herança inútil** — ex.: link `github.com/Sco-a/xllama` no "About" do ministral-xbox (link não existe).
3. **Limpar tudo herdado de projetos base** que não serve ao produto final.
4. **Preservar funcionalidade 100%** — LLM executa, reasoning, multimodal, tool calling, streaming, prefill/decode, console validation.
5. **Documentação honesta e neutra** — reflete o produto real, não aspirações nem configurações pessoais.

---

**Próximo passo:** Lançar Fase D (Crítica) com 6 agentes novos para revisar o plano antes da implementação.
