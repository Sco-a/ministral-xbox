# Contexto Compartilhado — Ministral-Purge

## 1. Objetivo final (palavras do dono)

Limpeza completa do repositório ministral-xbox (GitHub Sco-a/ministral-xbox) e do diretório local ~/Code/Projetos/XboxQwen35, removendo tudo que não seja estritamente necessário para o produto Ministral no Xbox One S.

## 2. Repositórios e caminhos

- **Worktree da sessão**: `/home/sco/Code/worktrees/ministral-cleanup` (baseado em origin/main do xllama-ci)
- **Repo alvo GitHub**: `Sco-a/ministral-xbox` (clone de referência em `/tmp/ministral-xbox`)
- **Diretório local**: `~/Code/Projetos/XboxQwen35/` com:
  - `xllama-agy-ministral/` — repo ministral (branches: `agy/ministral-gpu`, `main`)
  - `xllama-ci/` — checkout principal (main)
  - Lixo: `crash.dmp`, `ci-artifact27/`, `ci-artifact28/`, 6 arquivos `.msix`, 2 `.cer`
- **Console Xbox**: 192.168.0.104 (credenciais em `~/.config/xllama/xbox-env`)
- **Não clone de novo**, não modifique nada fora do worktree da sessão, não crie worktree.

## 3. Mapa inicial (já verificado pela orquestradora)

### ministral-xbox (GitHub) — estrutura atual

- `models.tsv` — 20 modelos: Ministral (2), Qwen3.5, Gemma 3/4, LFM 2.5 (5), Llama 3.2, Qwen 2.5 Coder (2), Phi-4, Qwen3, embeddings (2), LFM 2.5 8B MoE, SmolVLM
- `uwp/models/manifest.json` — 15 modelos (SmolLM2 x3, Qwen3.5, Gemma 3/4, LFM 2.5 x3, Ministral Instruct, LFM2 2.6B, Llama 3.2, Qwen 2.5 Coder x2, Phi-4, Qwen3, LFM 2.5 Thinking, BGE-M3, Nomic Embed v2 MoE, SD-Turbo, LFM 2.5 8B MoE)
- `docs/` — 30+ arquivos incluindo legados: `audit/`, `research/`, `superpowers/`, `releases/v1.7-v1.9`, `phase*`, `technical-report.md`, `ssd-inference-assessment.md`, `floppylm.md`, `shape-gate-plan.md`, `dml-*`, `fp16-extdata-runbook.md`, `all-gpu-inference.md`, `gguf-gpu-decode.md`, `upstream.md`
- `paper/` — pasta de papers/pesquisa
- `.zenodo.json`, `CITATION.cff` — DOI/Zenodo
- `.github/workflows/` — inclui `release-research.yml`
- `llama.cpp/` — submódulo (não editar no lugar, usar `patches/`)

### Diretório local ~/Code/Projetos/XboxQwen35/

- `xllama-agy-ministral/` — 2 branches: `agy/ministral-gpu`, `main`
- `xllama-ci/` — main (worktree principal)
- Worktrees órfãos: nenhum listado além dos 2 acima
- Lixo confirmado: `crash.dmp` (~1.3GB total com MSIXs), `ci-artifact27/`, `ci-artifact28/` (~130MB), 6 arquivos `.msix` (~130MB cada), 2 `.cer`

## 4. Regras invioláveis (subagente)

Você trabalha **dentro do worktree da sessão**: `/home/sco/Code/worktrees/ministral-cleanup`.
Não crie worktree, não troque de branch e não faça commit/push.

1. **Git só para LER. NUNCA para mudar o estado do repositório.**
   - **PROIBIDO**: `git add`, `commit`, `checkout`, `switch`, `restore`, `stash`, `reset`, `clean`, `revert`, `rebase`, `merge`, `cherry-pick`, `push`, `pull`, `fetch`, `worktree add/remove`
   - **PERMITIDO**: `git status`, `git diff`, `git log`, `git show`, `git blame`, `git ls-files`, `git rev-parse`, `git describe`, `git worktree list`
   - **PROIBIDO VOLTAR O REPO NO PASSADO.** Nenhum comando pode mudar o que está commitado.

2. **NÃO edite nada fora de `Plano/Agentes/Ministral-Purge/`; somente leitura no resto.**
   - Escreva **só** no seu arquivo de relatório em `20-RELATORIOS/` ou notas em `notas/`.
   - Não edite código de produção, não rode build, não rode `pytest`, não rode `docker`.

3. **Um arquivo, um dono.** Se o arquivo existir, **ANEXE**; nunca reescreva.
   - Escreva incrementalmente desde o início. Não crie arquivos auxiliares avulsos na raiz.

4. **Subagente NUNCA pergunta ao usuário.** Proibido usar a ferramenta `question`.
   - Dúvida ou decisão pendente vai para o relatório/nota, e você devolve o turno.
   - A orquestradora lê, consolida e pergunta ao dono se precisar.

5. **Toda afirmação factual precisa de `path:linha` ou comando+saída.**
   - `[FATO]` sem evidência não conta. Conjectura deve ser marcada como `[HIPÓTESE]`.

6. **Formato do relatório** — cabeçalhos obrigatórios:

   ```markdown
   # Relatório <slug> — <título>

   ## Objetivo

   ## Escopo (o que NÃO cobre)

   ## Metodologia

   ## Achados ([FATO] path:linha / [HIPÓTESE] motivo)

   ## Evidências (comandos, saídas, contagens)

   ## Conclusão

   ## Riscos / Não verificado

   ## Anexos (notas criadas)
   ```

7. **background: true em toda chamada subagent** — nunca em foreground.

## 5. Protocolo de comunicação

- **Arquivos da orquestradora** (todos leem): `00-CONTEXTO-COMPARTILHADO.md`, `00-SEMENTEIRA.md`, `00-INDICE.md`, `30-PLANO/*`
- **Seu arquivo** (você escreve, todos leem): `20-RELATORIOS/r<N>-<slug>.md`
- **Notas** (qualquer agente cria, destinatário lê): `notas/<origem>-para-<destino>-<assunto>.md`
- **Ping ativo**: a orquestradora manda mensagem na sua sessão (`subagent` + `sessionID`) para cobrar entrega, rotear achado ou mudar escopo. Responda na sessão.

## 6. Divisão de trabalho (fase B — investigação profunda)

| #   | Slug / arquivo           | Escopo                                                                                                                                                                                               |
| --- | ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| B1  | `r1-catalogo-modelos.md` | Inventário completo do `models.tsv` e `manifest.json` — o que fica (Ministral), o que vai (todo o resto), mapeamento 1:1                                                                             |
| B2  | `r2-docs-legado.md`      | Inventário de `docs/` — lista exata de arquivos/pastas a remover, o que reescrever, o que manter                                                                                                     |
| B3  | `r3-ci-workflows.md`     | `.github/workflows/` — jobs de modelos legados, `release-research.yml`, adaptação `build-linux.yml`, `check-coherence.py`                                                                            |
| B4  | `r4-uwp-codigo.md`       | `uwp/` — referências hardcoded a modelos legados, model-downloader, chat template, vision/mmproj                                                                                                     |
| B5  | `r5-diretorio-local.md`  | `~/Code/Projetos/XboxQwen35/` — branches stale, worktrees órfãos, lixo (crash.dmp, ci-artifact*, msix, cer)                                                                                          |
| B6  | `r6-testes-bench.md`     | `tests/`, `bench/` — dependências em modelos legados, adaptação para Ministral only                                                                                                                  |
| B7  | `r7-revisor-critico.md`  | **Revisor crítico independente.** Análise independente ANTES de ler outros relatórios. Gap hunting: o que está fora das pastas óbvias? Doc vs código? Veredito honesto: "não está pronto" se faltar. |

## 7. O que cada agente deve entregar e critério de sucesso

- **B1**: Lista canônica `models.tsv` final (só Ministral) + `manifest.json` final (só Ministral). Sucesso: diff mostra apenas Ministral.
- **B2**: Lista de arquivos `docs/` a apagar, lista de arquivos a reescrever (README, AGENTS, ROADMAP, CHANGELOG, docs/README, model-matrix, model-selection, bench/README, console-validation-runbook). Sucesso: mapeamento 1:1 com visionpsy2 PR #3.
- **B3**: Lista de workflows/jobs a remover, `check-coherence.py` adaptado. Sucesso: CI verde só com Ministral.
- **B4**: Mapeamento de código UWP que referencia modelos legados. Sucesso: zero referências hardcoded a modelos removidos.
- **B5**: Plano de limpeza do diretório local. Sucesso: 2 checkouts limpos, sem branches stale, sem lixo.
- **B6**: Testes adaptados. Sucesso: `pytest`/`unittest` passam local, selftest 61/61.
- **B7**: Relatório de gaps, contradições, veredito. Sucesso: achados concretos com `path:linha`, não opinião.

## 8. Referência de produto (visionpsy2 PR #3)

- PR: https://github.com/Sco-a/visionpsy2-xbox/pull/3
- Produto final: VisionPsy2-490M only
- Docs reescritas: AGENTS.md, README.md, ROADMAP.md, CHANGELOG.md, docs/README.md, docs/model-matrix.md, docs/model-selection.md, bench/README.md, docs/console-validation-runbook.md
- Removidos: docs/audit/, docs/research/, docs/superpowers/, docs/releases/v1.7-v1.9, docs/phase*, docs/technical-report.md, docs/ssd-inference-assessment.md, docs/floppylm.md, docs/shape-gate-plan.md, docs/dml-*, docs/fp16-extdata-runbook.md, docs/all-gpu-inference.md, docs/gguf-gpu-decode.md, docs/upstream.md

## 9. Prompt do Ministral

- Manter o **oficial em inglês** do repo original (não traduzir para pt-BR como no visionpsy2 PR #1)
