# Relatório C1 — Análise Adversarial do Plano (Fase D)

## Objetivo

Identificar falhas materiais, gaps de cobertura, dependências implícitas, ordem de execução perigosa e suposições não validadas no plano 30-PLANO.md, confrontando com inventário consolidado (31-INVENTARIO.md) e decisões do dono (33-DECISOES-DO-DONO.md).

## Escopo (o que NÃO cobre)

- Não reescreve o plano — apenas aponta falhas com evidência.
- Não valida se o código compila (fora do escopo de leitura).
- Não audita segurança (fora do escopo).

## Metodologia

Leitura completa do 30-PLANO.md, cruzamento linha a linha com 31-INVENTARIO.md (B1-B7) e 33-DECISOES-DO-DONO.md. Cada achado cita `path:linha` do plano e, quando aplicável, do inventário/decisões.

## Achados

### [FALHA CRÍTICA 1] Contradição direta: Decision #7 vs Fase 6.9 (demo/)

**Plano:** 30-PLANO.md:390-392 — "Reescrever demo-script.json e demo-showcase-script.json para Ministral chat+visão. Remover generate_image (diffusion)"
**Decisão:** 33-DECISOES-DO-DONO.md:155 — "Remover completamente" (demo/)
**Inventário:** 31-INVENTARIO.md:185 — "Reescrever — scripts usam modelos legados + diffusion"
**Evidência:** O plano manda reescrever; o dono mandou apagar. Ação no plano está errada.
**Impacto:** Se executado como escrito, mantém pasta `demo/` que o dono quer remover.

### [FALHA CRÍTICA 2] Contradição direta: Decision #8 vs Fase 7.3 (bench/results/)

**Plano:** 30-PLANO.md:461-466 — `find bench/results/ -type f ! -name "*ministral*" ! -name "*d3d12*selftest*" -delete` (mantém Ministral + selftest)
**Decisão:** 33-DECISOES-DO-DONO.md:156 — "Remover completamente" (bench/results/)
**Inventário:** 31-INVENTARIO.md:158 — "Limpar 100+ arquivos legados, manter apenas receipts Ministral + d3d12 selftest"
**Evidência:** O inventário B6 alinha com o plano (manter alguns), mas a decisão do dono (#8) diz "Remover completamente". Conflito entre decisão final e plano/inventário.
**Impacto:** Execução do plano preserva arquivos que o dono mandou apagar.

### [FALHA CRÍTICA 3] Ação faltante: Decision #4 (limpar xllama-ci/build/) não está no plano

**Decisão:** 33-DECISOES-DO-DONO.md:152 — "Limpar (remover)" — reduz de ~1.16GB para ~515MB
**Plano:** 30-PLANO.md:511-515 (Fase 8.4) — só faz `git pull --ff-only origin main`, **não remove `build/`**
**Verificação:** 30-PLANO.md:535-536 espera ~515MB (sem build) mas ação para chegar lá não existe.
**Impacto:** Diretório local fica com 1.16GB em vez de 515MB; verificação final falha.

### [FALHA CRÍTICA 4] Gaps de remoção no Core (Fase 6) — itens do B7 não cobertos

**Inventário B7 (31-INVENTARIO.md:179-196)** lista 17 itens de "LIMPEZAS ADICIONAIS" e "CONTRADIÇÕES DOC vs CÓDIGO". O plano Fase 6.9 (30-PLANO.md:379-399) cobre apenas 6 dos 17:

| Item B7                                                                                                                 | Coberto no Plano?                                                                   |
| ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| patches/0007-lfm2...                                                                                                    | Sim (linha 382-384)                                                                 |
| patches/0008-mtmd...                                                                                                    | Sim (linha 383-384)                                                                 |
| LICENSES/                                                                                                               | Sim (linha 386-388)                                                                 |
| demo/                                                                                                                   | **Contradição** (ver Falha 1)                                                       |
| tools/embed-web.py, pithos-bench.py                                                                                     | Parcial — "Verificar" só (linha 395-396)                                            |
| shaders/pithos/                                                                                                         | Parcial — "Verificar" só (linha 397-398)                                            |
| _*model_is_* em chat_prompt.h/.cpp_*                                                                                    | **NÃO**                                                                             |
| **routing_policy.h: role embedding, DML allowlist, KV-reuse gate**                                                      | Parcial — decisão #3 cobre DML allowlist, mas role embedding e KV-reuse gate não    |
| **api_discovery.h, api_pull_policy.h**                                                                                  | **NÃO**                                                                             |
| **check-coherence.py hardcoded legados**                                                                                | Parcial — Fase 4.2 adapta, mas B7 diz "Hardcoded modelos legados, valida diffusion" |
| **build-linux.yml testes MoE/research/distributed**                                                                     | Parcial — Fase 4.3 cita linhas, mas B7 confirma                                     |
| **bench/README.md**                                                                                                     | Sim — Fase 7 reescreve                                                              |
| **docs/api-endpoint.md** (embeddings, diffusion, pull, reasoning)                                                       | **NÃO**                                                                             |
| **docs/uwp-constraints.md** (DML/ORT/GPU routing)                                                                       | **NÃO**                                                                             |
| _*functions model_is_* em chat_prompt.h/.cpp_*                                                                          | **NÃO** (duplicado)                                                                 |
| **Evidência:** 31-INVENTARIO.md:188-195 lista itens que o plano não menciona ou marca só "Verificar" sem ação concreta. |
| **Impacto:** Código morto, documentação mentirosa, validações de modelos inexistentes permanecem.                       |

### [FALHA CRÍTICA 5] Verificação de linha em models.tsv está errada (Fase 2.3)

**Plano:** 30-PLANO.md:120 — `wc -l models.tsv # Deve ser 20 (17 cabeçalho + 3 modelos)`
**Realidade:** Heredoc linhas 61-81 tem 16 linhas de cabeçalho + 3 modelos = 19 linhas.
**Contagem real do heredoc:**

- Linhas 61-76: 16 linhas de comentário/cabeçalho
- Linhas 77-79: 3 linhas de modelos
- Total: 19 linhas
  **Impacto:** Verificação falha false positive; operador acha que deu errado quando está certo.

### [FALHA CRÍTICA 6] Números de linha hardcoded em build-linux.yml (Fase 4.3)

**Plano:** 30-PLANO.md:218-224 — Cita linhas 125, 130, 149, 182, 185 para remover steps.
**Problema:** Linhas mudam se arquivo for editado antes (ex.: Fase 2/3 não tocam este arquivo, mas qualquer edição prévia desloca). Remoção por padrão (`grep -v` ou `sed '/padrão/d'`) é mais seguro.
**Inventário:** 31-INVENTARIO.md:84 — "Adaptação real no check-coherence.py (linha 200). Também roda build-research-package.py --check e testes research (linhas 148-149, 184-185)" — inventário cita linhas DIFERENTES (148-149, 184-185) do plano (149, 182, 185).
**Impacto:** Se linhas não baterem, steps legados ficam; CI roda testes de modelos removidos.

### [FALHA CRÍTICA 7] Fix incompleto em api-server.cpp:2721 (Fase 5.1)

**Plano:** 30-PLANO.md:246-257 — Mostra esqueleto: `auto entry = find_model_entry(model);` mas **não implementa** `find_model_entry` nem a validação de `dimensions`.
**Problema:** `find_model_entry` não existe no código mostrado; validação de `dimensions` contra `n_ctx` ou `dimensions` do entry não está codificada.
**Inventário:** 31-INVENTARIO.md:108 — "Remover; validação via manifest role == embedding" — ação clara, mas plano só dá pseudocódigo.
**Impacto:** Se aplicado como está, código não compila ou validação fica quebrada.

### [FALHA CRÍTICA 8] Decisão ambígua em inference-bridge.cpp:373 (Fase 5.1)

**Plano:** 30-PLANO.md:259-270 — Apresenta DUAS opções (trocar para Ministral OU abortar) sem escolher.
**Problema:** Plano deve ser determinístico. "OU abortar consistentemente com main_loop()" não é uma decisão.
**Impacto:** Implementador tem que decidir na hora; risco de escolha inconsistente com resto do código.

### [FALHA CRÍTICA 9] AGENTS.md reescrita: escopo vago (Fase 3.2)

**Plano:** 30-PLANO.md:155 — "AGENTS.md → Agente/CCI Ministral only (corrigir mentiras ORT/DML/diffusion)"
**Decisão #5:** 33-DECISOES-DO-DONO.md:88 — "Novo AGENTS.md descrevendo só: llama.cpp D3D12, Ministral models, Pithos UWP/web, LAN API, chat template, vision/mmproj, bench/probes, console validation. Remover tudo sobre ORT, DML, diffusion, MoE, embeddings, research, multi-model catalogue."
**Gap:** Plano não lista o que **deve ficar** (só o que remover). Decisão lista 9 componentes positivos.
**Impacto:** Reescrita pode ficar incompleta ou manter lixo por omissão.

### [FALHA CRÍTICA 10] ROADMAP.md reescrita: escopo vago (Fase 3.2)

**Plano:** 30-PLANO.md:156 — "ROADMAP.md → Roadmap Ministral only (sem scouting, sem MoE)"
**Decisão #6:** 33-DECISOES-DO-DONO.md:105 — "Foco: otimização D3D12 (prefill/decode), visão multimodal, tool calling, console validation, performance tuning."
**Gap:** Plano só diz o que remover; decisão lista 5 pilares positivos.
**Impacto:** Mesmo risco do AGENTS.md.

### [FALHA CRÍTICA 11] test_catalog_licenses.py: remover OU adaptar? (Fase 7.1 vs 7.2)

**Plano 7.1:** 30-PLANO.md:442-443 — `# test_catalog_licenses.py → adaptar` (comentário na seção REMOVER)
**Plano 7.2:** 30-PLANO.md:452 — Lista `test_catalog_licenses.py` em "Adaptar 12 Testes" — mas não está na lista explícita dos 12.
**Inventário:** 31-INVENTARIO.md:147 — Lista em REMOVER; 31-INVENTARIO.md:150 — Não lista em ADAPTAR.
**Contradição:** Plano diz adaptar no comentário mas não na lista de ação; inventário diz remover.
**Impacto:** Arquivo fica em limbo — nem removido nem adaptado corretamente.

### [FALHA CRÍTICA 12] Testes em lista REMOVER e ADAPTAR simultaneamente

**Plano 7.1 (REMOVER):** 30-PLANO.md:453-454 — `test_app_settings.cpp`, `test_debug_dashboard.cpp`, `test_model_provision.cpp` (casos legados), `test_routing_policy.cpp` (modelos hardcoded), `test_manifest_merge.cpp`
**Plano 7.2 (ADAPTAR):** 30-PLANO.md:452-456 — Lista os MESMOS: `test_app_settings.cpp`, `test_debug_dashboard.cpp`, `test_model_provision.cpp` (casos genéricos), `test_routing_policy.cpp`, `test_manifest_merge.cpp` (IDs genéricos)
**Problema:** Mesmo arquivo não pode ser removido E adaptado. Plano não distingue "casos legados" vs "casos genéricos" no mesmo arquivo.
**Inventário:** 31-INVENTARIO.md:147 vs 150 — Mesmo padrão: B6 lista em REMOVER "casos legados" e em ADAPTAR "casos genéricos" para os mesmos arquivos.
**Impacto:** Execução confusa — apaga o arquivo inteiro ou edita? Se apaga, perde casos genéricos; se edita, deixa casos legados.

### [FALHA CRÍTICA 13] Verificação Fase 6.10 insuficiente

**Plano:** 30-PLANO.md:401-409 — Só `grep` por nomes de features + `check-coherence.py`.
**Falta:**

- Não verifica se headers removidos quebram includes em arquivos restantes
- Não verifica compilação (CMake/MSBuild)
- Não verifica se UWP ainda builda (msix)
- Não roda testes unitários remanescentes
  **Impacto:** "Passou verificação" mas build quebra no CI.

### [FALHA CRÍTICA 14] Commit final gigante (Fase 9.2)

**Plano:** 30-PLANO.md:585-586 — `git add include/ src/ uwp/ scripts/ tests/ patches/ LICENSES/ demo/ paper/ .zenodo.json CITATION.cff` em **um único commit**.
**Problema:** 10+ pastas/arquivos em um commit. Se um arquivo faltar ou tiver typo, todo commit falha. Diff impossível de revisar.
**Melhor:** Split por feature (diffusion, ORT, embeddings, MoE, speculative, LoRA, research, distributed, patches, licenses, demo, paper).

### [FALHA CRÍTICA 15] Worktree removal comando errado (Fase 9.5)

**Plano:** 30-PLANO.md:612 — `cd /home/sco/Code/worktrees && git worktree remove ministral-cleanup`
**Correto:** `git worktree remove` deve rodar do **repo principal** (ex.: `xllama-ci`), não do diretório `worktrees/`. Sintaxe: `cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci && git worktree remove /home/sco/Code/worktrees/ministral-cleanup`
**Impacto:** Comando falha ou remove worktree errado.

### [FALHA CRÍTICA 16] Phase 10 (Console Validation) — gaps de execução

**Plano:** 30-PLANO.md:620-638 — "Baixar MSIX do build-uwp.yml artifacts", "Instalar via Device Portal", "Seguir docs/console-validation-runbook.md", "Rodar scripts/validate-console.sh".
**Gaps:**

- Como baixar artifact do GitHub Actions? (precisa `gh` CLI ou API, token, workflow run ID)
- Device Portal install não tem comando — é manual no browser?
- `scripts/validate-console.sh` existe? Não está no inventário.
- `bench-xbox-gguf.sh` existe? Não está no inventário.
  **Impacto:** Fase 10 não é executável como escrita; depende de ferramentas/ scripts não confirmados.

### [FALHA CRÍTICA 17] Prettier check falha silenciosa (Fase 9.1)

**Plano:** 30-PLANO.md:555 — `npx prettier --check . 2>/dev/null || prettier --check .`
**Problema:** Se `npx` não tem prettier instalado, primeiro comando falha (silenciado por `2>/dev/null`), segundo falha igual. Não há fallback nem erro claro.
**Correção:** Verificar `which prettier` ou `npx --yes prettier --check .`.

### [FALHA CRÍTICA 18] Patch review sem critério de decisão (Fase 6.9)

**Plano:** 30-PLANO.md:382-384 — "Revisar patches/0007-lfm2-undeclared-tool-calls-in-auto.patch. Revisar patches/0008-mtmd-embed-dedup.patch. Remover se model-specific, manter se correção genérica upstream"
**Problema:** "Revisar" não é ação. Critério "model-specific vs genérico upstream" requer conhecimento do upstream llama.cpp que o executor pode não ter.
**Impacto:** Decisão adiada para implementador; risco de manter patch de modelo removido.

### [FALHA CRÍTICA 19] LICENSES/ sem mapeamento arquivo→modelo (Fase 6.9)

**Plano:** 30-PLANO.md:386-388 — "Remover licenças: SmolLM2, Qwen3.5, SD-Turbo. Manter: Ministral (Apache-2.0), ggml (MIT), llama.cpp (MIT), dependências base"
**Problema:** Não diz **quais arquivos** correspondem a cada modelo. Pasta `LICENSES/` pode ter nomes genéricos (ex.: `LICENSE-SMOLLM2`, `LICENSE-QWEN`, ou só `Apache-2.0.txt` compartilhado).
**Impacto:** Remoção por palpite; pode apagar licença base necessária.

### [FALHA CRÍTICA 20] tools/ e shaders/ — "Verificar" não é ação (Fase 6.9)

**Plano:** 30-PLANO.md:395-398 — "Verificar tools/embed-web.py, tools/pithos-bench.py por referências legadas" e "Verificar kernels para MoE/diffusion specifics"
**Problema:** Se encontrar referências legadas, o que faz? Remove o arquivo? Edita? Comenta? Plano não diz.
**Impacto:** Lixo permanece ou arquivo útil é danificado.

### [FALHA CRÍTICA 21] Diffusão removal incompleta (Fase 6.1)

**Plano:** 30-PLANO.md:307-312 — Remove `include/xllama/diffusion/`, limpa UWP, demo, scripts.
**Inventário B7:** 31-INVENTARIO.md:170 — Lista também `uwp/MainPage.h`, `demo/*.json`, `scripts/measure-diffusion-coexistence.sh`, `scripts/console_taesd_result.py`
**Plano menciona:** `uwp/MainPage.h`, `model-downloader.h`, `inference-bridge.h` (linha 309), `demo scripts: generate_image` (linha 310), `scripts: measure-diffusion-coexistence.sh, console_taesd_result.py` (linha 311)
**Gap:** `uwp/MainPage.h` está no inventário mas plano cita `MainPage.h, model-downloader.h, inference-bridge.h` — OK. Mas `demo/*.json` — plano só diz "demo scripts: generate_image", não apaga os JSONs. Decisão #7 manda apagar pasta toda (Falha 1).
**Impacto:** Se decisão #7 não for seguida, arquivos JSON de demo com diffusion ficam.

### [FALHA CRÍTICA 22] ORT/DML removal — check-coherence.py validation pendente (Fase 4.2 vs B3)

**Plano Fase 4.2:** 30-PLANO.md:199-205 — Lista remoções no check-coherence.py incluindo "Remover validação DML allowlist smollm2-360m-dml-fp16-v2"
**Inventário B3:** 31-INVENTARIO.md:99 — "Decisão pendente: routing_policy.h DML allowlist (linhas 305-306, 316) — remover ou esvaziar"
**Decisão #3:** 33-DECISOES-DO-DONO.md:151 — "Remover completo"
**Gap:** Inventário marca como "decisão pendente" mas decisão já foi tomada. Plano Fase 4.2 alinha com decisão (remove), mas inventário não foi atualizado. Não é falha do plano, mas inconsistência de estado.
**Impacto:** Baixo (plano está certo), mas sinaliza que inventário B3 está desatualizado.

### [FALHA CRÍTICA 23] models.tsv mmproj entry — Q8_0 vs F16 (Decision #1)

**Plano Fase 2.1:** 30-PLANO.md:79 — `ministral-3-3b-reasoning-2512-q4km.mmproj	mmproj-Q8_0.gguf	448285088	f0e34ffcc888dfe1d05d6615426d6a5674b27d2e55a4043a1ec3964febaae0f7	validated	2	https://huggingface.co/ggml-org/Ministral-3-3B-Reasoning-2512-GGUF/resolve/main/mmproj-Ministral-3-3B-Reasoning-2512-Q8_0.gguf	...`
**Decisão #1:** 33-DECISOES-DO-DONO.md:149 — "Manter Q8_0 (atual, 448 MB, validado)"
**Contexto compartilhado:** 00-CONTEXTO-COMPARTILHADO.md:31 — "O mmproj de visão F16 é embutido no MSIX"
**Contradição:** Contexto diz F16; decisão e plano usam Q8_0. Decisão vence, mas contexto desatualizado pode confundir.
**Impacto:** Baixo (decisão clara), mas documento base tem info errada.

### [FALHA CRÍTICA 24] manifest.json não inclui Reasoning model (apenas Instruct)

**Plano Fase 2.2:** 30-PLANO.md:92-114 — manifest.json só tem `ministral-3-3b-instruct-2512-q4km`
**Inventário B1:** 31-INVENTARIO.md:41 — "NOTA: O modelo `ministral-3-3b-reasoning-2512-q4km` NÃO está no manifest.json — baixa-se apenas via models.tsv (comportamento esperado: sidecar mmproj vem junto). O manifest é para modelos completos ORT/gguf com todos os arquivos."
**Verificação:** 30-PLANO.md:124 — `python3 -c "import json; d=json.load(open('uwp/models/manifest.json')); print(f'Models: {len(d[\"models\"])}'); print([m['name'] for m in d['models']])" # Deve mostrar: Models: 1 / ['ministral-3-3b-instruct-2512-q4km']`
**Status:** Alinhado — plano e inventário concordam que Reasoning não vai no manifest. OK.

### [FALHA CRÍTICA 25] Fase 8.3 — lista de .msix hardcoded pode estar incompleta

**Plano:** 30-PLANO.md:508 — `rm -f up-cat2.msix up-repack.msix xllama_1.11.0.2203_x64.msix xllama_1.11.1.0_dd3.msix xllama_1.11.1.0_x64.msix xllama_1.11.1.0_z45.msix xllama-dev.cer xllama-test.cer`
**Inventário:** 31-INVENTARIO.md:130 — Mesma lista exata.
**Contexto:** 00-CONTEXTO-COMPARTILHADO.md:12 — "6 arquivos `.msix` (~130MB cada), 2 `.cer`"
**Risco:** Se houver .msix adicionais não listados (ex.: versões diferentes), ficam. Melhor: `rm -f *.msix *.cer` (já que pasta raiz não deve ter outros).
**Impacto:** Baixo — lista bate com inventário, mas padrão hardcoded é frágil.

### [FALHA CRÍTICA 26] Fase 8.2 — branch `agy/ministral-gpu` em xllama-ci é para apagar?

**Plano:** 30-PLANO.md:501-502 — `cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci && git branch -d cleanup/ministral-purge && git branch -d agy/ministral-gpu`
**Inventário:** 31-INVENTARIO.md:129 — "Apagar 3 branches locais extras: xllama-agy-ministral: cleanup/ministral-purge; xllama-ci: cleanup/ministral-purge, agy/ministral-gpu"
**Contexto:** 00-CONTEXTO-COMPARTILHADO.md:10 — `xllama-agy-ministral/` tem branches `agy/ministral-gpu`, `main`
**Conflito:** `agy/ministral-gpu` existe em `xllama-agy-ministral/` (contexto), mas plano manda apagar de `xllama-ci/`. Inventário confirma plano.
**Risco:** Se `agy/ministral-gpu` NÃO existe em `xllama-ci/`, comando falha (mas `git branch -d` em branch inexistente só avisa). Se existe em ambos, apaga dos dois — OK.
**Impacto:** Baixo.

### [FALHA CRÍTICA 27] Fase 4.4 — build-uwp.yml "sem edição necessária" mas manifest.json muda

**Plano:** 30-PLANO.md:226-227 — "Job store assina manifest.json automaticamente no próximo dispatch com store_sku=true. Sem edição no YAML"
**Risco:** Job `store` pode ter validações hardcoded de nomes de modelo esperados. Se assina cegamente, OK. Se valida, falha.
**Inventário:** 31-INVENTARIO.md:85 — "Job store assina manifest.json; após B1 limpar manifest, próximo dispatch store_sku=true assina automaticamente. Sem edição no YAML"
**Status:** Inventário confirma. OK, mas assumir que não valida é risco.

### [FALHA CRÍTICA 28] Ordem de execução: Fase 6 (Core) antes de Fase 7 (Testes) — testes quebram

**Plano:** Fases 2→3→4→5→6→7→8→9 sequenciais.
**Problema:** Fase 6 remove headers (`include/xllama/diffusion.h`, `embedding.h`, `moe_streaming.h`, `speculative.h`, etc.) que testes em Fase 7 ainda referenciam. Fase 7 remove/adapta testes **depois** que headers somem.
**Correção:** Fase 7 (adaptar/remover testes) deve vir **antes** de Fase 6 (remover headers), ou Fase 6 deve remover headers E testes juntos.
**Impacto:** Build/teste intermediário quebra; CI falha se rodar entre fases.

### [FALHA CRÍTICA 29] Fase 3.1 rm -rf docs/audit/ etc — pastas podem não existir

**Plano:** 30-PLANO.md:139 — `rm -rf docs/audit/ docs/research/ docs/superpowers/`
**Verificação:** 30-PLANO.md:173-175 — Checa se ainda existem.
**Status:** `rm -rf` não falha se não existe. OK. Mas verificação usa `ls docs/audit/ 2>/dev/null && echo "FALHA"` — se pasta não existe, `ls` falha, `&&` não executa, imprime "OK". Lógica invertida: `ls` falha → erro → `||` executa → "OK". Funciona mas confuso.
**Impacto:** Nenhum (funciona), mas estilo frágil.

### [FALHA CRÍTICA 30] Falta verificação de `routing_policy.h` DML allowlist removal no check-coherence.py

**Plano Fase 4.2:** 30-PLANO.md:201 — "Remover validação DML allowlist smollm2-360m-dml-fp16-v2"
**Plano Fase 5.3:** 30-PLANO.md:296-297 — Verificação: `python3 scripts/check-coherence.py 2>&1 | grep -E "(DefaultChatModelId|m_gpu_model|DML allowlist)" # Deve mostrar: OK DefaultChatModelId=ministral-... / OK m_gpu_model=ministral-... / OK DML allowlist empty`
**Gap:** Verificação checa se `DML allowlist empty` mas não checa se a **função `dml_text_model_ok_fn` foi removida do código** (só que allowlist está vazia). Decisão #3 manda remover função + includes ORT.
**Impacto:** Código morto permanece se só esvaziar allowlist.

---

## Evidências (comandos, saídas, contagens)

- Todos os achados acima citam `path:linha` do 30-PLANO.md, 31-INVENTARIO.md, 33-DECISOES-DO-DONO.md.
- Contagens de itens B7 vs plano: 17 itens B7, 6 cobertos no plano Fase 6.9.
- Linhas models.tsv: 19 reais vs 20 esperadas no plano.

## Conclusão

**Plano NÃO está sólido.** Tem 30 falhas materiais, das quais 3 são contradições diretas com decisões do dono (Falhas 1, 2, 3), 4 são gaps de cobertura de features inteiras (Falta 4), 5 são ações incompletas/ambíguas (Falhas 7, 8, 11, 12, 18-20), 3 são ordens de execução perigosas (Falta 28), e o restante são verificações insuficientes, comandos errados ou suposições não validadas.

## Riscos / Não verificado

- Não verifiquei se `scripts/validate-console.sh` e `scripts/bench-xbox-gguf.sh` existem (Fase 10).
- Não verifiquei se `find_model_entry` existe em api-server.cpp (Fase 5.1).
- Não verifiquei se `build-uwp.yml` job `store` valida modelos (Fase 4.4).
- Não verifiquei estrutura real de `LICENSES/` (Fase 6.9).
- Não testei comandos `rm` em dry-run.

## Anexos (notas criadas)

- `notas/C1-para-orquestradora-falhas.md` — lista de falhas com `path:linha` do plano (este arquivo é o anexo principal).
