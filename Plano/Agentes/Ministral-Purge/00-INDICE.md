# Índice de Agentes — Ministral-Purge

## Fase A: Exploração (agentes `explore`)

| Agente | Arquivo                               | Status                                          |
| ------ | ------------------------------------- | ----------------------------------------------- |
| A1     | `10-EXPLORACAO/e1-estrutura-repo.md`  | ✅ Concluído (pela orquestradora na sementeira) |
| A2     | `10-EXPLORACAO/e2-diretorio-local.md` | ✅ Concluído (pela orquestradora na sementeira) |

## Fase B: Investigação Profunda (agentes `Geral`)

| #   | Agente | Arquivo                                | Escopo                                                              | Status       |
| --- | ------ | -------------------------------------- | ------------------------------------------------------------------- | ------------ |
| B1  | A1     | `20-RELATORIOS/r1-catalogo-modelos.md` | models.tsv + manifest.json — inventário e versão final só Ministral | ✅ Concluído |
| B2  | A2     | `20-RELATORIOS/r2-docs-legado.md`      | docs/ — lista exata para apagar/reescrever/manter                   | ✅ Concluído |
| B3  | A3     | `20-RELATORIOS/r3-ci-workflows.md`     | .github/workflows/ + check-coherence.py                             | ✅ Concluído |
| B4  | A4     | `20-RELATORIOS/r4-uwp-codigo.md`       | uwp/ — referências hardcoded a modelos legados                      | ✅ Concluído |
| B5  | A5     | `20-RELATORIOS/r5-diretorio-local.md`  | ~/Code/Projetos/XboxQwen35/ — limpeza completa                      | ✅ Concluído |
| B6  | A6     | `20-RELATORIOS/r6-testes-bench.md`     | tests/ + bench/ — adaptação para Ministral only                     | ✅ Concluído |
| B7  | A7     | `20-RELATORIOS/r7-revisor-critico.md`  | Revisor crítico independente (gap hunting, doc vs código)           | ✅ Concluído |

## Fase C: Plano (orquestradora)

| Arquivo                           | Status                                      |
| --------------------------------- | ------------------------------------------- |
| `30-PLANO/30-PLANO.md`            | ✅ Concluído (corrigido pós-críticas C1-C6) |
| `30-PLANO/31-INVENTARIO.md`       | ✅ Concluído                                |
| `30-PLANO/32-CONTRADICOES.md`     | ✅ Concluído                                |
| `30-PLANO/33-DECISOES-DO-DONO.md` | ✅ Concluído                                |
| `30-PLANO/34-RISCOS.md`           | ✅ Concluído                                |

## Fase D: Crítica (agentes NOVOS)

| Arquivo                            | Status       |
| ---------------------------------- | ------------ |
| `40-CRITICA/c1-falhas.md`          | ✅ Concluído |
| `40-CRITICA/c2-afetados.md`        | ✅ Concluído |
| `40-CRITICA/c3-regressoes.md`      | ✅ Concluído |
| `40-CRITICA/c4-testes-backend.md`  | ✅ Concluído |
| `40-CRITICA/c5-testes-frontend.md` | ✅ Concluído |
| `40-CRITICA/c6-seguranca.md`       | ✅ Concluído |

## Fase E: Implementação (orquestradora)

| Passo                                      | Status                 |
| ------------------------------------------ | ---------------------- |
| Fase 2+4: Catálogo + CI (atômico)          | ⏳ Pronto para iniciar |
| Fase 3: Documentação                       | ⏳ Pendente            |
| Fase 5: UWP                                | ⏳ Pendente            |
| Fase 7: Testes (antes core headers)        | ⏳ Pendente            |
| Fase 6: Core (8 features, consumers first) | ⏳ Pendente            |
| Fase 8: Diretório Local                    | ⏳ Pendente            |
| Fase 9: PR + CI                            | ⏳ Pendente            |
| Fase 10: Console Validation                | ⏳ Pendente            |

## Fase E: Implementação (orquestradora + agentes)

| Passo                                          | Status      |
| ---------------------------------------------- | ----------- |
| PR ministral-xbox com purga completa           | ⏳ Pendente |
| Limpeza ~/Code/Projetos/XboxQwen35/            | ⏳ Pendente |
| Verificação check-coherence.py + prettier + CI | ⏳ Pendente |

## Notas

| Arquivo | De → Para | Assunto |
| ------- | --------- | ------- |
| (vazio) |           |         |
