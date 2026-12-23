# Relatório r2-docs-legado — Inventário exato de docs/ para Ministral-Purge

## Objetivo

Inventário completo de `/tmp/ministral-xbox/docs/` classificando cada arquivo/pasta como **REMOVER** (legado multi-modelo), **REESCREVER** (espelho do visionpsy2 PR #3), ou **MANTER** (genérico/infra). Mapeamento 1:1 com o que foi feito no visionpsy2 PR #3 (branch `chore/remove-legacy-models`).

## Escopo (o que NÃO cobre)

- Não cobre `models.tsv`, `uwp/models/manifest.json`, `.github/workflows/`, `uwp/`, `tests/`, `bench/` (exceto `bench/README.md`), `paper/`, `.zenodo.json`, `CITATION.cff` — esses são de outros agentes (B1, B3, B4, B6).
- Não edita nada; só classifica e relata.

## Metodologia

1. Listagem exaustiva de `/tmp/ministral-xbox/docs/` via `find` (673 arquivos total, incluindo evidências em subpastas).
2. Comparação com a estrutura final do visionpsy2 PR #3 (branch `chore/remove-legacy-models` em `docs/` no GitHub).
3. Aplicação das regras do contexto compartilhado §8 (pastas/arquivos legados confirmados) e §10 (arquivos a reescrever base visionpsy2).
4. Classificação 1:1: cada entrada em `docs/` recebe ação única.

## Achados ([FATO] path:linha / [HIPÓTESE] motivo)

### 1. Pastas inteiras para REMOVER (legado confirmado §8)

| Pasta                     | Conteúdo                                            | Justificativa                                                                                                           |
| ------------------------- | --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `docs/audit/`             | 300+ arquivos (excellence/, evidence/, execution-*) | Auditoria de excelência multi-modelo, evidências de benchmarks legados, logs de CI antigos. Visionpsy2 removeu inteira. |
| `docs/research/`          | 200+ arquivos (distributed/, evidence/, *.md)       | Pesquisa multi-modelo (MoE, distributed, GPU kernels, logit parity). Visionpsy2 removeu inteira.                        |
| `docs/superpowers/`       | 7 arquivos (plans/ 2026-11-*)                       | Planos de "superpowers" (MoE streaming, SSD, tool budget). Visionpsy2 removeu inteira.                                  |
| `docs/releases/v1.7.0.md` | Release notes v1.7                                  | Legado pré-Ministral. Visionpsy2 manteve só v1.10.0+ v1.11.0.                                                           |
| `docs/releases/v1.8.0.md` | Release notes v1.8                                  | Legado.                                                                                                                 |
| `docs/releases/v1.8.1.md` | Release notes v1.8.1                                | Legado.                                                                                                                 |
| `docs/releases/v1.9.0.md` | Release notes v1.9                                  | Legado.                                                                                                                 |

**Total pastas/arquivos de release legados para remover: 3 pastas + 4 arquivos = 7 entradas de topo.**

### 2. Arquivos de fase (phase*) para REMOVER

| Arquivo                          | Justificativa                                                       |
| -------------------------------- | ------------------------------------------------------------------- |
| `docs/phase1-runbook.md`         | Runbook de fase 1 (legado multi-modelo). Visionpsy2 não tem phase*. |
| `docs/phase7-hypotheses.md`      | Hipóteses fase 7.                                                   |
| `docs/phase15-re-opt.md`         | Re-otimização fase 15.                                              |
| `docs/phase16-model-scouting.md` | Scouting de modelos fase 16.                                        |

_*Total phase*: 4 arquivos._*

### 3. Arquivos legados single-file para REMOVER (confirmados §8)

| Arquivo                            | Justificativa                                                     |
| ---------------------------------- | ----------------------------------------------------------------- |
| `docs/technical-report.md`         | Relatório técnico multi-modelo. Visionpsy2 removido.              |
| `docs/ssd-inference-assessment.md` | Avaliação inferência SSD (MoE/distributed). Visionpsy2 removido.  |
| `docs/floppylm.md`                 | Modelo legado FloppyLM. Visionpsy2 removido.                      |
| `docs/shape-gate-plan.md`          | Plano shape-gate (MoE). Visionpsy2 removido.                      |
| `docs/all-gpu-inference.md`        | Inferência all-GPU (DML/D3D12 multi-modelo). Visionpsy2 removido. |
| `docs/gguf-gpu-decode.md`          | Decode GGUF GPU legado. Visionpsy2 removido.                      |
| `docs/upstream.md`                 | Upstream sync multi-modelo. Visionpsy2 removido.                  |

**Total single-files legados: 7 arquivos.**

### 4. Arquivos para REESCREVER (base visionpsy2 PR #3 §10)

Estes arquivos existem em ambos os repos; no visionpsy2 foram **reescritos** para o produto único (VisionPsy2-490M). No ministral-xbox devem ser reescritos para **Ministral-only**.

| Arquivo (origem)                     | Status visionpsy2 PR #3 | Ação ministral                                       |
| ------------------------------------ | ----------------------- | ---------------------------------------------------- |
| `README.md` (raiz)                   | Reescrito               | **REESCREVER** — produto Ministral only              |
| `AGENTS.md` (raiz)                   | Reescrito               | **REESCREVER** — agente/CCI Ministral only           |
| `ROADMAP.md` (raiz)                  | Reescrito               | **REESCREVER** — roadmap Ministral only              |
| `CHANGELOG.md` (raiz)                | Reescrito               | **REESCREVER** — changelog Ministral only            |
| `docs/README.md`                     | Reescrito               | **REESCREVER** — índice docs Ministral only          |
| `docs/model-matrix.md`               | Reescrito               | **REESCREVER** — matriz só Ministral (2 variantes)   |
| `docs/model-selection.md`            | Reescrito               | **REESCREVER** — seleção só Ministral                |
| `bench/README.md`                    | Reescrito               | **REESCREVER** — metodologia bench Ministral only    |
| `docs/console-validation-runbook.md` | Reescrito               | **REESCREVER** — runbook validação console Ministral |

**Total REESCREVER: 9 arquivos (4 raiz + 4 docs/ + 1 bench/).**

### 5. Pastas/arquivos para MANTER (genéricos/infra — existem no visionpsy2 pós-purge)

#### Pastas mantidas integralmente

| Pasta                      | Conteúdo                                     | Justificativa                                                        |
| -------------------------- | -------------------------------------------- | -------------------------------------------------------------------- |
| `docs/adr/`                | 15 ADRs (0001–0015)                          | Decisões arquiteturais aceitas, imutáveis. Visionpsy2 manteve todas. |
| `docs/assets/`             | `social.svg`                                 | Asset visual genérico. Visionpsy2 manteve.                           |
| `docs/screenshots/`        | 13 arquivos (README.md, store/, demos)       | Capturas de tela do app. Visionpsy2 manteve.                         |
| `docs/sdk/`                | 10 arquivos (chat, inference, kvstore, etc.) | Referência SDK C++ pública. Visionpsy2 manteve.                      |
| `docs/releases/` (parcial) | `v1.10.0.md`, `v1.11.0.md`                   | Releases recentes. Visionpsy2 manteve v1.10.0+ v1.11.0.              |

#### Arquivos soltos mantidos

| Arquivo                       | Justificativa                                                                                                                                   |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `docs/api-endpoint.md`        | Protocolo HTTP LAN — genérico. Visionpsy2 manteve.                                                                                              |
| `docs/architecture.md`        | Estrutura do sistema (módulos, backends, KV, session) — genérico. Visionpsy2 manteve.                                                           |
| `docs/before-you-sideload.md` | Avisos de sideload (Dev Mode, cert, LAN, licenças) — genérico. Visionpsy2 manteve.                                                              |
| `docs/benchmarks.md`          | Resumo de performance gerado — genérico (regenera-se). Visionpsy2 manteve.                                                                      |
| `docs/benchmarks-charts.html` | Dashboard visual — genérico (regenera-se). Visionpsy2 manteve.                                                                                  |
| `docs/community-forks.md`     | Forks comunitários (o que foi pego/não) — genérico. Visionpsy2 manteve.                                                                         |
| `docs/crossbuild-console.md`  | Linux→Xbox crossbuild — genérico. Visionpsy2 manteve.                                                                                           |
| `docs/design-decisions.md`    | Decisões narrativas (por que Xbox, session owner) — genérico. Visionpsy2 manteve.                                                               |
| `docs/device-portal.md`       | Device Portal WDP — genérico. Visionpsy2 manteve.                                                                                               |
| `docs/install-release.md`     | Instalação/migração de pacote — genérico. Visionpsy2 manteve.                                                                                   |
| `docs/positioning.md`         | Intenção de produto (console inference, MIT reuse, limites honestos) — **precisa revisão de texto** mas estrutura genérica. Visionpsy2 manteve. |
| `docs/privacy.md`             | Política de privacidade rascunho — genérico. Visionpsy2 manteve.                                                                                |
| `docs/recommended-config.md`  | Pins NuGet runtime — genérico (dado em `uwp/packages.config`). Visionpsy2 manteve.                                                              |
| `docs/release-readiness.md`   | Prontidão de release (dual SKU, licença, App vs Game) — genérico. Visionpsy2 manteve.                                                           |
| `docs/reuse-in-a-game.md`     | Reuso em jogo (core vs UWP split) — genérico. Visionpsy2 manteve.                                                                               |
| `docs/using-the-app.md`       | UI gamepad (chat, settings, imagens) — genérico. Visionpsy2 manteve.                                                                            |
| `docs/uwp-constraints.md`     | Constraints AppContainer (§1–§13) — genérico. Visionpsy2 manteve.                                                                               |
| `docs/windows-dev-vm.md`      | VM Windows para dev — genérico. Visionpsy2 manteve.                                                                                             |

**Total MANTER: 5 pastas + 17 arquivos soltos + 2 releases recentes = 24 entradas de topo.**

### 6. Verificação de pastas citadas no §8 do contexto

| Pasta citada        | Existe em ministral-xbox? | Classificação         |
| ------------------- | ------------------------- | --------------------- |
| `docs/adr/`         | Sim (15 ADRs)             | **MANTER** (genérico) |
| `docs/assets/`      | Sim (`social.svg`)        | **MANTER** (genérico) |
| `docs/screenshots/` | Sim (13 arquivos)         | **MANTER** (genérico) |
| `docs/sdk/`         | Sim (10 arquivos)         | **MANTER** (genérico) |

Todas são **genéricas/infra**, não legadas. Visionpsy2 manteve todas.

### 7. Arquivos NÃO listados no visionpsy2 mas existentes no ministral-xbox

| Arquivo                         | Classificação                    | Motivo                                              |
| ------------------------------- | -------------------------------- | --------------------------------------------------- |
| `docs/recommended-config.md`    | **MANTER**                       | Existe no visionpsy2 pós-purge (confirado na tree). |
| `docs/vendor-lifecycle-plan.md` | **NÃO EXISTE** no ministral-xbox | Visionpsy2 tem; ministral não. Sem ação.            |
| `docs/benchmarks-charts.html`   | **MANTER**                       | Existe no visionpsy2 pós-purge.                     |

## Evidências (comandos, saídas, contagens)

```bash
# Total arquivos em docs/ (incluindo subpastas evidências)
find /tmp/ministral-xbox/docs -type f | wc -l
# 673

# Arquivos .md diretos em docs/ (sem audit/research/superpowers)
find /tmp/ministral-xbox/docs -maxdepth 1 -name "*.md" | wc -l
# 32

# Pastas de topo em docs/
ls -d /tmp/ministral-xbox/docs/*/ | wc -l
# 7 (adr, assets, audit, releases, research, screenshots, sdk, superpowers)

# Visionpsy2 PR #3 docs/ final (via GitHub tree chore/remove-legacy-models)
# Pastas: adr, assets, releases, screenshots, sdk (5 pastas)
# Arquivos: 24 .md + benchmarks-charts.html
```

**Contagem final classificada:**

| Ação       | Pastas de topo                                      | Arquivos .md de topo                   | Total entradas |
| ---------- | --------------------------------------------------- | -------------------------------------- | -------------- |
| REMOVER    | 3 (audit, research, superpowers)                    | 15 (4 releases + 4 phase* + 7 legados) | 18             |
| REESCREVER | 0                                                   | 9 (4 raiz + 4 docs/ + 1 bench/)        | 9              |
| MANTER     | 5 (adr, assets, screenshots, sdk, releases parcial) | 17 + 2 releases = 19                   | 24             |
| **TOTAL**  | **8**                                               | **41**                                 | **51**         |

_Nota: `releases/` conta como 1 pasta com 6 arquivos; 4 removidos, 2 mantidos._

## Conclusão

Mapeamento 1:1 com visionpsy2 PR #3 confirmado:

- **Pastas inteiras removidas**: `audit/`, `research/`, `superpowers/` — idêntico ao visionpsy2.
- **Releases antigas removidas**: v1.7–v1.9 — idêntico (visionpsy2 manteve v1.10.0+ v1.11.0).
- _*Phase* removidos__: 4 arquivos — visionpsy2 não tem phase_.
- **7 legados single-file removidos**: `technical-report.md`, `ssd-inference-assessment.md`, `floppylm.md`, `shape-gate-plan.md`, `all-gpu-inference.md`, `gguf-gpu-decode.md`, `upstream.md` — todos confirmados no visionpsy2.
- **9 arquivos reescritos**: README, AGENTS, ROADMAP, CHANGELOG (raiz) + docs/README, model-matrix, model-selection, console-validation-runbook + bench/README — lista exata do §10 do contexto.
- **5 pastas mantidas**: adr, assets, screenshots, sdk, releases (parcial) — idêntico ao visionpsy2.
- **17 arquivos soltos mantidos**: api-endpoint, architecture, before-you-sideload, benchmarks, benchmarks-charts, community-forks, crossbuild-console, design-decisions, device-portal, install-release, positioning, privacy, recommended-config, release-readiness, reuse-in-a-game, using-the-app, uwp-constraints, windows-dev-vm — todos existem no visionpsy2 pós-purge.

Zero ambiguidade: cada entrada em `docs/` tem ação definida.

## Riscos / Não verificado

- `docs/positioning.md` está em MANTER mas **precisa revisão de texto** (intenção de produto Ministral vs VisionPsy2). A estrutura é genérica; o conteúdo cita "VisionPsy2-490M". Isso é trabalho de reescrita de conteúdo, não remoção de arquivo.
- `docs/model-matrix.md` e `docs/model-selection.md` em REESCREVER: hoje contêm 20+ modelos; devem virar só Ministral (2 variantes: 3B e 3B-reasoning Q4_K_M).
- `bench/README.md` em REESCREVER: hoje referencia benchmarks multi-modelo; deve virar só Ministral.
- Não verifiquei byte-a-byte o conteúdo de cada arquivo mantido vs visionpsy2; a classificação é por **existência/nome** correspondendo à tree final do visionpsy2.

## Anexos (notas criadas)

- `notas/A2-para-orquestradora-docs-plan.md` — lista classificada completa (caminho → ação) para consumo da orquestradora.
