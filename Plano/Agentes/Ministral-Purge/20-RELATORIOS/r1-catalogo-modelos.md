# Relatório r1-catalogo-modelos — Inventário Completo models.tsv e manifest.json

## Objetivo

Inventário completo do `models.tsv` e `uwp/models/manifest.json` — identificar o que fica (apenas Ministral), o que vai (todo o resto), mapeamento 1:1. Produzir versões finais contendo APENAS modelos Ministral.

## Escopo (o que NÃO cobre)

- Não edita arquivos de produção (somente leitura)
- Não roda build, testes ou CI
- Não analisa `docs/`, `uwp/` código, workflows ou diretório local (outros agentes)

## Metodologia

1. Leitura completa de `models.tsv` (worktree: `/home/sco/Code/worktrees/ministral-cleanup/models.tsv`)
2. Leitura completa de `uwp/models/manifest.json` (worktree: `/home/sco/Code/worktrees/ministral-cleanup/uwp/models/manifest.json`)
3. Identificação de entradas Ministral por prefixo `ministral-` no id/name
4. Construção dos arquivos finais mantendo cabeçalho/estrutura original
5. Verificação de mmproj de visão para Ministral

## Achados ([FATO] path:linha / [HIPÓTESE] motivo)

### models.tsv — 21 entradas (linhas 18-38)

[FATO] models.tsv:18-38 — 21 linhas de modelos (inclui 2 mmproj)

**Modelos Ministral (MANTÊM - 3 entradas):**

1. [FATO] models.tsv:18 — `ministral-3-3b-reasoning-2512-q4km` | validated | 3 GB | Ministral 3 3B Reasoning 2512 (Q4_K_M · GGUF · D3D12)
2. [FATO] models.tsv:19 — `ministral-3-3b-reasoning-2512-q4km.mmproj` | validated | 2 GB | mmproj para visão do modelo Reasoning
3. [FATO] models.tsv:26 — `ministral-3-3b-instruct-2512-q4km` | experimental | 3 GB | Ministral 3 3B Instruct 2512 (Q4_K_M · GGUF · D3D12)

**Modelos a REMOVER (18 entradas):**

- qwen35-0.8b (L20), gemma3-270m (L21), gemma4-e2b (L22)
- lfm25-230m (L23), lfm25-350m (L24), lfm25-1.2b-instruct (L25)
- lfm2-2.6b (L27), llama32-3b (L28), qwen25-coder-0.5b (L29)
- qwen25-coder-1.5b (L30), phi4-mini (L31), qwen3-1.7b (L32)
- lfm25-1.2b-thinking (L33), embed-bge-m3 (L34), embed-nomic-v2-moe (L35)
- lfm25-8b-a1b (L36), smolvlm-256m (L37), smolvlm-256m.mmproj (L38)

### manifest.json — 21 entradas (modelos name)

[FATO] manifest.json — 21 objetos no array `models`

**Modelo Ministral (MANTÉM - 1 entrada):**

1. [FATO] manifest.json:269-282 — `ministral-3-3b-instruct-2512-q4km` | kind:gguf | display: "Ministral 3 3B Instruct 2512 (Q4_K_M · GGUF · D3D12)" | gpu_layers:99 | n_ctx:2048

**Modelos a REMOVER (20 entradas):**

- smollm2-360m-cpu-int4 (L5), smollm2-360m-dml-fp16-v2 (L46), smollm2-1.7b-cpu-int4 (L91)
- qwen35-0.8b (L137), gemma3-270m (L172), gemma4-e2b (L186)
- lfm25-230m (L200), lfm25-350m (L220), lfm25-1.2b-instruct (L240)
- lfm2-2.6b (L286), llama32-3b (L306), qwen25-coder-0.5b (L320)
- qwen25-coder-1.5b (L336), phi4-mini (L352), qwen3-1.7b (L367)
- lfm25-1.2b-thinking (L388), embed-bge-m3 (L416), embed-nomic-v2-moe (L432)
- sd-turbo-fp16 (L448), lfm25-8b-a1b (L501)

### mmproj de visão para Ministral

[FATO] models.tsv:19 — Existe `ministral-3-3b-reasoning-2512-q4km.mmproj` (validated, 448 MB, Q8_0, do repositório ggml-org/Ministral-3-3B-Reasoning-2512-GGUF)
[FATO] manifest.json — **NÃO há entrada de mmproj** para Ministral (apenas o modelo Instruct texto)
[HIPÓTESE] O mmproj é sidecar baixado junto com o modelo Reasoning via `models.tsv` (linha 15: "ID.mmproj is the projector of model ID and comes along with it"), não precisa de entrada separada no manifest.json que é para modelos ORT/gguf completos

## Evidências (comandos, saídas, contagens)

```
$ wc -l /home/sco/Code/worktrees/ministral-cleanup/models.tsv
38 linhas total (17 cabeçalho + 21 modelos)

$ grep -c '^ministral-' /home/sco/Code/worktrees/ministral-cleanup/models.tsv
3

$ grep '"name":' /home/sco/Code/worktrees/ministral-cleanup/uwp/models/manifest.json | wc -l
21

$ grep '"name": "ministral' /home/sco/Code/worktrees/ministral-cleanup/uwp/models/manifest.json
1 match
```

## Conclusão

- **models.tsv final**: 3 linhas (2 modelos + 1 mmproj), cabeçalho mantido
- **manifest.json final**: 1 entrada (apenas Ministral Instruct), estrutura `_comment` e array `models` mantidas
- **mmproj de visão**: Existe no models.tsv para o modelo Reasoning; não há no manifest.json (comportamento esperado — sidecar via models.tsv)

## Riscos / Não verificado

- Não verifiquei se há referências hardcoded a modelos legados no código UWP (agente B4)
- Não verifiquei se check-coherence.py valida modelos específicos (agente B3)
- O modelo Ministral Reasoning não está no manifest.json — confirmar se é intencional (só baixa via models.tsv)

## Anexos (notas criadas)

- `notas/A1-para-orquestradora-catalogo-final.md` — arquivos finais completos prontos para aplicar
