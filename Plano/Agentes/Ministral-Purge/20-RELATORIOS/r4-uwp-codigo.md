# Relatório r4-uwp-codigo — Mapeamento de uwp/ (referências legadas, model-downloader, chat template, vision/mmproj)

## Objetivo

Mapear `uwp/` — referências hardcoded a modelos legados, model-downloader, chat template do Ministral, vision/mmproj.

## Escopo (o que NÃO cobre)

- Testes (`tests/`) — estes são investigados no B6.
- `models.tsv` e `manifest.json` — já analisados no B1.
- `docs/` — investigado no B2.
- CI/workflows — investigado no B3.

## Metodologia

1. Busca por IDs de modelos legados (`smollm2`, `qwen35`, `gemma3`, `gemma4`, `lfm25`, `lfm2`, `llama32`, `qwen25-coder`, `phi4`, `qwen3`, `embed-bge`, `embed-nomic`, `sd-turbo`, `lfm25-8b`, `smolvlm`) em `uwp/*.{cpp,h,json}`.
2. Análise de `model-downloader.cpp` — uso do manifest, fallback hardcoded.
3. Análise de `mainpage-model.cpp` — model picker, exibição, seleção.
4. Análise de `mainpage-inference.cpp` — chat template, reasoning control, vision/mmproj handling.
5. Análise de `mainpage-settings.cpp` — configurações por modelo.
6. Análise de `api-server.cpp` — visão/LAN API, embeddings, chat completion.
7. Análise de `inference-bridge.cpp` — bench/logits mode fallbacks.
8. Verificação de `chat_format_for` e `model_is_*` em `chat_prompt.cpp/h`.
9. Verificação de `resolve_mmproj_path` e `manifest_mmproj_file`.

## Achados

### 1. Referências hardcoded a modelos legados (precisam limpeza)

| Arquivo                    | Linha | Referência                             | Tipo                                                                              |
| -------------------------- | ----- | -------------------------------------- | --------------------------------------------------------------------------------- |
| `uwp/api-server.cpp`       | 2721  | `model == "embed-bge-m3"`              | **HARDCODED** — validação de dimensions no endpoint `/v1/embeddings`              |
| `uwp/inference-bridge.cpp` | 373   | `model_name = "smollm2-360m-cpu-int4"` | **HARDCODED** — fallback no modo logits (`logits_model.txt`/`model.txt` ausentes) |
| `uwp/model-downloader.cpp` | 1132  | `sd-turbo-fp16` (comentário)           | Comentário histórico — não é código executável                                    |
| `uwp/models/manifest.json` | 5-522 | 19 modelos legados no catálogo         | Catálogo completo — será substituído pelo B1                                      |

**Nota:** `api-server.cpp:1805` usa `model_is_smolvlm(model)` — é verificação dinâmica baseada no basename, **não** hardcoded. Correto.

### 2. model-downloader.cpp — uso do manifest e fallback

- **Carregamento**: `LoadModelManifest()` lê `models.tsv` (catálogo principal) → `manifest.json` (fallback legado) → override LocalState (per-entry merge) → fallback built-in.
- **Fallback built-in** (linhas 1164-1184): **JÁ É MINISTRAL** — `ministral-3-3b-reasoning-2512-q4km` com mmproj Q8_0. ✓
- **models.tsv parsing** (`entries_from_catalog`): processa linhas `ID.mmproj` como projetor de visão anexado ao modelo base. ✓
- **Manifest mmproj**: campo `mmproj` explícito ou `files[].role == "mmproj"`. ✓
- **Provisioning**: `IsModelProvisioned` com `expected_files` do manifest (auto-upgrade de quant stale). ✓

### 3. mainpage-model.cpp — model picker, exibição, seleção

- `SelectModel()` → `ApplyCatalogueModelKnobs()` lê `n_predict` do manifest (ex.: thinking tier = 1024). ✓
- `ShowSettings()` (em `mainpage-settings.cpp`): popula ComboBox a partir de `LoadModelManifest()` — **dinâmico**, sem hardcoded. ✓
- Filtra `kind == "diffusion"` (Image dialog) e `role == "embedding"` (LAN API only). ✓
- Modelo custom (Device Portal/USB) é appendado se não estiver no catálogo. ✓

### 4. mainpage-inference.cpp — chat template, reasoning control, vision/mmproj

- `chat_format()` → `chat_format_for(wstring_to_utf8(m_model_filename))` — **dinâmico** por ID do modelo. ✓
- `BuildPromptPlan()` lê `n_ctx` e `role` do manifest entry. ✓
- Vision: rota `/v1/chat/completions` com imagem delega para `api-server.cpp` (ver abaixo). ✓
- KV-reuse: `kv_reuse_supported_for_model(routed_model)` — GGUF (llama.cpp) tem KV-reuse via `llama_context` persistente; ORT não. ✓
- Reasoning: `decide_reasoning` + `chat_format_for_decision` — aditivo (C5). Ministral usa `[THINK]/[/THINK]`. ✓

### 5. mainpage-settings.cpp — configurações por modelo

- `SamplingEdit`: `edit->model = model_values(m_model_filename)` — lê `sampling` do manifest entry. ✓
- UI mostra "model's value" vs "your value" vs "default" por parâmetro. ✓
- `n_predict` slider + catalogue override (thinking tier 1024). ✓
- KV-toggle sempre habilitado (GGUF agora suporta); EP routing desabilitado para GGUF. ✓

### 6. api-server.cpp — visão/LAN API, embeddings, chat completion

- **Vision** (`/v1/chat/completions` com imagem):
  - `manifest_mmproj_file(*entry)` obtém projetor do manifest. ✓
  - `resolve_mmproj_path(model, mmproj_rel)` — tenta LocalState → InstalledPath (bundled). ✓
  - `vision_load(gguf, mmproj)` — carrega par GGUF+mmproj no llama.cpp. ✓
  - `chat_format_for(model, thinking)` para template de visão. ✓
  - `model_is_smolvlm(model)` (linha 1805) — ajusta posição do media marker para SmolVLM. **Dinâmico**, não hardcoded. ✓

- **Embeddings** (`/v1/embeddings`):
  - Linha 2721: `if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024)` — **HARDCODED** legado. Precisa remover ou generalizar via manifest (`role == "embedding"` + `n_ctx`).

- **Chat completion** (`/v1/chat/completions` texto):
  - `chat_format_for_decision(model, reasoning)` — usa decisão de reasoning (C5). ✓
  - `catalogue_session_policy(model)` — cache de `n_ctx`, `coding`, `gguf`, `embedding`, `sampling` do manifest. ✓

### 7. inference-bridge.cpp — bench/logits mode

- `main_loop()` (bench): lê `model.txt` e `prompt.txt` — **sem fallback** (aborta se ausentes). ✓
- `run_logits()`: fallback hardcoded `model_name = "smollm2-360m-cpu-int4"` (linha 373) quando `logits_model.txt` e `model.txt` ausentes. **HARDCODED** legado — deve virar Ministral ou abortar.

### 8. chat_prompt.cpp/h — chat_format_for e model_is_*

- `chat_format_for(model_id, thinking)` — **data-driven** por arquitetura (detecção por substring no basename). Suporta: ChatML (default), Gemma, Gemma4, Llama3, Phi3, Granite, OLMoE, SmolLM3, SmolVLM, Mistral/Ministral. ✓
- **Ministral template** (linhas 333-363):
  - `turn_open=""`, `turn_close=""`, `assistant_turn_close="⊙"`, `stop_sequences={"</s>"}`
  - Reasoning: `reasoning_open_tag="[THINK]"`, `reasoning_close_tag="[/THINK]"`, `preserved_tokens={"[THINK]", "[/THINK]"}`
  - `gen_suffix = "[THINK][/THINK]\n\n"` quando `!thinking` (prefill vazio)
  - `strip_thinking_content = true` quando thinking
  - **Oficial em inglês** (system prompt `kMistralReasoningSystem` em `chat_prompt.h:21-31` está em PT-BR — **atenção**: o system prompt default é PT-BR, mas o template do modelo é o oficial Mistral). O template em si (delimitadores, tags) está correto.

- `model_is_mistral` detecta "mistral" ou "ministral" no basename. ✓
- `model_is_thinking` detecta "reason" em mistral/ministral OU "thinking" no ID OU "a1b" (LFM2.5-8B-A1B). ✓

### 9. Vision/mmproj handling

- **Manifest**: campo `mmproj` (ex.: `mmproj\mmproj-Q8_0.gguf`) ou `files[].role == "mmproj"`. ✓
- **Download**: `entries_from_catalog` processa linhas `.mmproj` do `models.tsv` e anexa ao modelo base. ✓
- **Bundled no MSIX**: mmproj do Ministral Reasoning vem no MSIX (InstalledPath). `resolve_mmproj_path` cai para bundled se não estiver em LocalState. ✓
- **Carregamento**: `vision_load(gguf, mmproj)` — `mtmd` recebe paths explícitos. ✓
- **Ministral mmproj F16**: o manifest atual (linha 1174-1182 no fallback) aponta para `mmproj-Q8_0.gguf` (Q8_0, não F16). O `models.tsv` linha 19 confirma: `mmproj-Q8_0.gguf` (448 MB). **O mmproj é Q8_0, não F16** — o comentário do contexto diz "F16" mas o artefato real é Q8_0.

## Evidências

```bash
# api-server.cpp:2721 - hardcoded embed-bge-m3
grep -n 'embed-bge-m3' uwp/api-server.cpp
# 2721:     if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024) {

# inference-bridge.cpp:373 - hardcoded smollm2 fallback
grep -n 'smollm2-360m-cpu-int4' uwp/inference-bridge.cpp
# 180:     // Both used to fall back to a hardcoded default — smollm2-360m-cpu-int4 and a
# 373:         model_name = "smollm2-360m-cpu-int4";

# model-downloader.cpp fallback (already Ministral)
sed -n '1164,1184p' uwp/model-downloader.cpp
# e.name = L"ministral-3-3b-reasoning-2512-q4km";
# ...
# e.mmproj = L"mmproj\\mmproj-Q8_0.gguf";

# models.tsv mmproj
grep mmproj models.tsv
# ministral-3-3b-reasoning-2512-q4km.mmproj	mmproj-Q8_0.gguf	448285088	f0e34ffcc888dfe1d05d6615426d6a5674b27d2e55a4043a1ec3964febaae0f7	validated	2	https://huggingface.co/ggml-org/Ministral-3-3B-Reasoning-2512-GGUF/resolve/main/mmproj-Ministral-3-3B-Reasoning-2512-Q8_0.gguf	Ministral 3 3B Reasoning 2512 (Q4_K_M · GGUF · D3D12) (mmproj)
```

## Conclusão

| Item                                                        | Status        | Ação necessária                                                     |
| ----------------------------------------------------------- | ------------- | ------------------------------------------------------------------- |
| `api-server.cpp:2721` embed-bge-m3 hardcoded                | ❌ Bloqueante | Remover; validação via manifest `role == "embedding"`               |
| `inference-bridge.cpp:373` smollm2 fallback                 | ❌ Bloqueante | Trocar para Ministral default ou abortar                            |
| `model-downloader.cpp` fallback                             | ✅ OK         | Já é Ministral                                                      |
| `mainpage-model.cpp` / `mainpage-settings.cpp` model picker | ✅ OK         | Dinâmico via manifest                                               |
| `mainpage-inference.cpp` chat template                      | ✅ OK         | `chat_format_for` dinâmico                                          |
| Vision/mmproj handling                                      | ✅ OK         | Manifest-driven, bundled fallback                                   |
| Ministral chat template (oficial inglês)                    | ✅ OK         | Template Mistral correto; system prompt default em PT-BR é separado |
| mmproj Ministral                                            | ⚠️ Atenção    | É Q8_0 (448 MB), não F16 — confirmar se intencional                 |

## Riscos / Não verificado

1. **System prompt default PT-BR** (`kDefaultSystemPrompt` e `kMistralReasoningSystem` em `chat_prompt.h:16,21-31`) — o template Mistral está correto (delimitadores oficiais), mas o system prompt injetado pelo app é em PT-BR. O contexto compartilhado §9 diz "Manter o oficial em inglês do repo original". Verificar se isso se refere ao template (já oficial) ou ao system prompt (precisa mudar para inglês).

2. **mmproj Q8_0 vs F16** — o manifesto e models.tsv usam Q8_0. Se o requisito for F16, o models.tsv e fallback precisam atualização.

3. **Testes** — `tests/` têm muitas referências legadas (fora do escopo deste agente, ver B6).

## Anexos

- `notas/A4-para-orquestradora-uwp-refs.md` — lista de arquivos/linhas com referências legadas para limpeza.
