# Falhas do Plano — C1 para Orquestradora

Lista de falhas materiais com `path:linha` do 30-PLANO.md.

## Contradições com Decisões do Dono

1. **FALHA 1** — Fase 6.9 demo/ reescrever vs Decisão #7 remover: `30-PLANO.md:390-392` vs `33-DECISOES-DO-DONO.md:155`
2. **FALHA 2** — Fase 7.3 bench/results/ manter alguns vs Decisão #8 remover tudo: `30-PLANO.md:461-466` vs `33-DECISOES-DO-DONO.md:156`
3. **FALHA 3** — Fase 8.4 não remove xllama-ci/build/ vs Decisão #4 limpar: `30-PLANO.md:511-515` vs `33-DECISOES-DO-DONO.md:152`

## Gaps de Cobertura (B7 não endereçado)

4. **FALHA 4** — 11/17 itens B7 "LIMPEZAS ADICIONAIS" não no plano: `30-PLANO.md:379-399` vs `31-INVENTARIO.md:179-196`
   - model_is_* em chat_prompt.h/.cpp (188)
   - routing_policy.h role embedding, KV-reuse gate (189)
   - api_discovery.h, api_pull_policy.h (190)
   - docs/api-endpoint.md (194)
   - docs/uwp-constraints.md (195)
   - tools/embed-web.py, pithos-bench.py — só "Verificar" (395-396)
   - shaders/pithos/ — só "Verificar" (397-398)
   - patches review sem critério (382-384)
   - LICENSES/ sem mapeamento (386-388)

## Ações Incompletas/Ambíguas

5. **FALHA 5** — models.tsv wc -l expectativa errada (19 vs 20): `30-PLANO.md:120`
6. **FALHA 6** — build-linux.yml linha hardcoded (125,130,149,182,185) vs inventário (148-149,184-185): `30-PLANO.md:218-224` vs `31-INVENTARIO.md:84`
7. **FALHA 7** — api-server.cpp:2721 fix pseudocódigo sem implementação: `30-PLANO.md:246-257`
8. **FALHA 8** — inference-bridge.cpp:373 duas opções sem decisão: `30-PLANO.md:259-270`
9. **FALHA 9** — AGENTS.md reescrita escopo vago (só o que remover): `30-PLANO.md:155` vs `33-DECISOES-DO-DONO.md:88`
10. **FALHA 10** — ROADMAP.md reescrita escopo vago: `30-PLANO.md:156` vs `33-DECISOES-DO-DONO.md:105`
11. **FALHA 11** — test_catalog_licenses.py remover OU adaptar contraditório: `30-PLANO.md:442-443` vs `30-PLANO.md:452`
12. **FALHA 12** — 5 testes em REMOVER e ADAPTAR simultaneamente: `30-PLANO.md:453-454` vs `30-PLANO.md:452-456`
13. **FALHA 18** — patches review sem critério acionável: `30-PLANO.md:382-384`
14. **FALHA 19** — LICENSES/ sem mapeamento arquivo→modelo: `30-PLANO.md:386-388`
15. **FALHA 20** — tools/ e shaders/ "Verificar" sem ação se achar: `30-PLANO.md:395-398`

## Verificações Insuficientes

16. **FALHA 13** — Fase 6.10 só grep + check-coherence.py, sem build/teste: `30-PLANO.md:401-409`
17. **FALHA 17** — Prettier check falha silenciosa: `30-PLANO.md:555`
18. **FALHA 21** — Diffusion removal incompleto (demo/*.json): `30-PLANO.md:307-312` vs `31-INVENTARIO.md:170`
19. **FALHA 29** — Verificação Fase 3.1 lógica confusa mas funciona: `30-PLANO.md:173-175`
20. **FALHA 30** — Falta verificação remoção função dml_text_model_ok_fn: `30-PLANO.md:296-297` vs `33-DECISOES-DO-DONO.md:151`

## Ordem de Execução Perigosa

21. **FALHA 28** — Fase 6 (remove headers) antes de Fase 7 (testes usam headers): `30-PLANO.md:302-409` vs `30-PLANO.md:413-476`

## Comandos Errados/Inválidos

22. **FALHA 14** — Commit final gigante (10+ pastas em 1): `30-PLANO.md:585-586`
23. **FALHA 15** — Worktree remove comando errado (dir worktrees vs repo principal): `30-PLANO.md:612`
24. **FALHA 16** — Fase 10 não executável (gh CLI, Device Portal manual, scripts não confirmados): `30-PLANO.md:620-638`

## Suposições Não Validadas

25. **FALHA 22** — build-uwp.yml job store assume assina cegamente: `30-PLANO.md:226-227`
26. **FALHA 23** — Contexto diz mmproj F16, decisão/plano Q8_0: `00-CONTEXTO-COMPARTILHADO.md:31` vs `30-PLANO.md:79`
27. **FALHA 25** — .msix lista hardcoded frágil: `30-PLANO.md:508`
28. **FALHA 26** — agy/ministral-gpu em xllama-ci pode não existir: `30-PLANO.md:501-502`
29. **FALHA 27** — Fase 1 já feita (decisões respondidas): `30-PLANO.md:26-45` vs `33-DECISOES-DO-DONO.md:145-157`
30. **FALHA 24** — manifest.json sem Reasoning model (OK mas documentar): `30-PLANO.md:92-114` vs `31-INVENTARIO.md:41`
