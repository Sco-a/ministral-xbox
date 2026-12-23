# A4 → Orquestradora: Referências legadas em uwp/ para limpeza

## Bloqueantes (hardcoded em código executável)

| Arquivo                    | Linha | Código                                                                  | Modelo legado           | Ação                                                                                                                                   |
| -------------------------- | ----- | ----------------------------------------------------------------------- | ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `uwp/api-server.cpp`       | 2721  | `if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024)` | `embed-bge-m3`          | Remover validação hardcoded; usar manifest entry `role == "embedding"` + `n_ctx`/`dimensions` do catálogo                              |
| `uwp/inference-bridge.cpp` | 373   | `model_name = "smollm2-360m-cpu-int4"`                                  | `smollm2-360m-cpu-int4` | Trocar para `ministral-3-3b-reasoning-2512-q4km` ou abortar com erro (consistente com `main_loop()` que aborta se `model.txt` ausente) |

## Comentários históricos (não bloqueiam, mas poluem)

| Arquivo                    | Linha | Conteúdo                                                                                |
| -------------------------- | ----- | --------------------------------------------------------------------------------------- |
| `uwp/model-downloader.cpp` | 1132  | Comentário menciona `sd-turbo-fp16` como exemplo de modelo que sumia com override stale |

## Catálogo (manifest.json / models.tsv) — fora do escopo deste agente (ver B1)

O `uwp/models/manifest.json` contém 19 modelos legados. O `models.tsv` contém 20 linhas (inclui 2 Ministral + 18 legados + SmolVLM). A limpeza do catálogo é entregável do **B1**.

## Verificações OK (não precisam mudança)

- `model-downloader.cpp` fallback built-in (linhas 1164-1184): **já é Ministral** ✓
- `mainpage-model.cpp` / `mainpage-settings.cpp`: model picker 100% dinâmico via `LoadModelManifest()` ✓
- `mainpage-inference.cpp`: `chat_format_for()` dinâmico por ID do modelo ✓
- `api-server.cpp:1805` `model_is_smolvlm(model)`: verificação dinâmica por basename, não hardcoded ✓
- Vision/mmproj: `manifest_mmproj_file()` + `resolve_mmproj_path()` manifest-driven ✓
- Ministral chat template: template Mistral oficial (delimitadores `[SYSTEM_PROMPT]`, `⊛`, `⊙`, `[THINK]/[/THINK]`) ✓

## Observação: System prompt default

`chat_prompt.h:16` e `21-31` definem `kDefaultSystemPrompt` e `kMistralReasoningSystem` em **PT-BR**. O contexto compartilhado §9 diz "Manter o oficial em inglês do repo original". Confirmar se:

- O **template** (já oficial Mistral) — OK
- O **system prompt injetado pelo app** — precisa virar inglês?

## Observação: mmproj Ministral

- `models.tsv` linha 19: `mmproj-Q8_0.gguf` (448 MB, Q8_0)
- `model-downloader.cpp` fallback linha 1174-1182: `mmproj-Q8_0.gguf` (Q8_0)
- Contexto menciona "mmproj F16" — o artefato real é Q8_0. Confirmar se intencional ou se deve ser F16.
