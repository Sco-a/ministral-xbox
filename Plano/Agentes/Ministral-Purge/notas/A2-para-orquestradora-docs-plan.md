# Lista classificada completa — docs/ (caminho → ação)

Gerado por A2 para orquestradora. Base: visionpsy2 PR #3 (branch `chore/remove-legacy-models`).

## REMOVER — Pastas inteiras (recursivo)

```
docs/audit/                          → REMOVER (pasta inteira, 300+ arquivos)
docs/research/                       → REMOVER (pasta inteira, 200+ arquivos)
docs/superpowers/                    → REMOVER (pasta inteira, 7 arquivos)
```

## REMOVER — Releases legadas (v1.7–v1.9)

```
docs/releases/v1.7.0.md              → REMOVER
docs/releases/v1.8.0.md              → REMOVER
docs/releases/v1.8.1.md              → REMOVER
docs/releases/v1.9.0.md              → REMOVER
```

## REMOVER — Phase* (4 arquivos)

```
docs/phase1-runbook.md               → REMOVER
docs/phase7-hypotheses.md            → REMOVER
docs/phase15-re-opt.md               → REMOVER
docs/phase16-model-scouting.md       → REMOVER
```

## REMOVER — Legados single-file (7 arquivos)

```
docs/technical-report.md             → REMOVER
docs/ssd-inference-assessment.md     → REMOVER
docs/floppylm.md                     → REMOVER
docs/shape-gate-plan.md              → REMOVER
docs/all-gpu-inference.md            → REMOVER
docs/gguf-gpu-decode.md              → REMOVER
docs/upstream.md                     → REMOVER
```

## REESCREVER — Raiz (4 arquivos)

```
README.md                            → REESCREVER (produto Ministral only)
AGENTS.md                            → REESCREVER (agente/CCI Ministral only)
ROADMAP.md                           → REESCREVER (roadmap Ministral only)
CHANGELOG.md                         → REESCREVER (changelog Ministral only)
```

## REESCREVER — docs/ (4 arquivos)

```
docs/README.md                       → REESCREVER (índice docs Ministral only)
docs/model-matrix.md                 → REESCREVER (matriz só Ministral 2 variantes)
docs/model-selection.md              → REESCREVER (seleção só Ministral)
docs/console-validation-runbook.md   → REESCREVER (runbook validação console Ministral)
```

## REESCREVER — bench/ (1 arquivo)

```
bench/README.md                      → REESCREVER (metodologia bench Ministral only)
```

## MANTER — Pastas genéricas/infra (5 pastas)

```
docs/adr/                            → MANTER (15 ADRs 0001–0015, imutáveis)
docs/assets/                         → MANTER (social.svg)
docs/screenshots/                    → MANTER (13 arquivos + store/)
docs/sdk/                            → MANTER (10 arquivos SDK C++)
docs/releases/                       → MANTER PARCIAL (v1.10.0.md, v1.11.0.md ficam; v1.7–v1.9 vão)
```

## MANTER — Arquivos soltos genéricos/infra (17 arquivos)

```
docs/api-endpoint.md                 → MANTER
docs/architecture.md                 → MANTER
docs/before-you-sideload.md          → MANTER
docs/benchmarks.md                   → MANTER (regenera-se)
docs/benchmarks-charts.html          → MANTER (regenera-se)
docs/community-forks.md              → MANTER
docs/crossbuild-console.md           → MANTER
docs/design-decisions.md             → MANTER
docs/device-portal.md                → MANTER
docs/install-release.md              → MANTER
docs/positioning.md                  → MANTER (precisa revisão texto: VisionPsy2 → Ministral)
docs/privacy.md                      → MANTER
docs/recommended-config.md           → MANTER
docs/release-readiness.md            → MANTER
docs/reuse-in-a-game.md              → MANTER
docs/using-the-app.md                → MANTER
docs/uwp-constraints.md              → MANTER
docs/windows-dev-vm.md               → MANTER
```

## MANTER — Releases recentes (2 arquivos)

```
docs/releases/v1.10.0.md             → MANTER
docs/releases/v1.11.0.md             → MANTER
```

---

## Resumo contagem

| Ação       | Pastas | Arquivos | Total entradas |
| ---------- | ------ | -------- | -------------- |
| REMOVER    | 3      | 15       | 18             |
| REESCREVER | 0      | 9        | 9              |
| MANTER     | 5      | 19       | 24             |
| **TOTAL**  | **8**  | **43**   | **51**         |

_Nota: `docs/releases/` conta como 1 pasta com 6 arquivos (4 REMOVER + 2 MANTER)._

---

## Validação 1:1 com visionpsy2 PR #3

✅ Pastas removidas idênticas: `audit/`, `research/`, `superpowers/`
✅ Releases antigas removidas idênticas: v1.7–v1.9 (visionpsy2 manteve v1.10.0+ v1.11.0)
✅ Phase* removidos: visionpsy2 não tem phase*
✅ 7 legados single-file: todos confirmados removidos no visionpsy2
✅ 9 reescritos: lista exata do §10 contexto compartilhado
✅ 5 pastas mantidas: adr, assets, screenshots, sdk, releases (parcial) — idêntico visionpsy2
✅ 17 arquivos soltos mantidos: todos existem na tree final do visionpsy2

**Zero ambiguidade.** Cada entrada tem ação única definida.
