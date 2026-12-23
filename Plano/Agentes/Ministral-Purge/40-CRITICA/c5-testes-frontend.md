# Relatório c5-testes-frontend — Testes Frontend/UWP: Cobertura, Cenários e Validação Manual

## Objetivo

Validar a cobertura de testes UWP, model picker, chat, vision, settings e LAN API após a purga para Ministral-only. Identificar cenários de teste explícitos e o que precisa validação manual no console.

## Escopo (o que NÃO cobre)

- Testes de backend core (llama.cpp, D3D12 kernels) — fora do frontend/UWP.
- Testes de performance/benchmarks — cobertos no B6.
- Deploy/instalação MSIX — validação manual no console (Fase 10).

## Metodologia

1. Leitura completa do Plano Fase 5 (30-PLANO.md seções 5, 7) e relatório B4 (r4-uwp-codigo.md).
2. Análise do inventário consolidado (31-INVENTARIO.md seção 4 e 6) para testes UWP existentes.
3. Mapeamento de mudanças de código UWP (Fase 5) → impacto em testes.
4. Definição de cenários de teste por área: model picker, chat, vision, settings, LAN API, manifest merge.
5. Identificação de validações que só podem ocorrer no console Xbox real.

## Achados

### 1. Estado Atual dos Testes UWP (B4 + B6 + Inventário)

| Arquivo/Área                                       | Status Atual                                                              | Mudança Esperada Pós-Purga                  |
| -------------------------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------- |
| `uwp/model-downloader.cpp`                         | Fallback built-in **já é Ministral** ✓                                    | Nenhuma — já correto                        |
| `uwp/mainpage-model.cpp` / `mainpage-settings.cpp` | Model picker **100% dinâmico** via manifest ✓                             | Funciona com 1 modelo no manifest           |
| `uwp/mainpage-inference.cpp`                       | Chat template `chat_format_for()` dinâmico ✓                              | Template Ministral oficial (já correto)     |
| `uwp/api-server.cpp`                               | Vision/mmproj manifest-driven ✓; **embeddings hardcoded embed-bge-m3** ❌ | Remover embeddings endpoint; vision mantém  |
| `uwp/inference-bridge.cpp`                         | Bench `main_loop()` sem fallback ✓; **logits fallback smollm2** ❌        | Trocar para Ministral ou abortar            |
| `uwp/chat_prompt.cpp/h`                            | Template Ministral oficial ✓; system prompt default PT-BR ⚠️              | System prompt → inglês oficial (Decisão #2) |

**Testes UWP existentes (Inventário seção 6):**

- `test_chat_prompt.cpp` — **ADAPTAR**: remover casos hardcoded legados
- `test_reasoning_control.cpp` — **ADAPTAR**: só Ministral `[THINK]/[/THINK]`
- `test_tool_proposal.cpp` — **ADAPTAR**: tool calling Ministral
- `test_routing_policy.cpp` — **ADAPTAR**: remover modelos hardcoded, só GGUF D3D12
- `test_app_settings.cpp` — **ADAPTAR**: casos genéricos só
- `test_debug_dashboard.cpp` — **ADAPTAR**: casos genéricos só
- `test_model_provision.cpp` — **ADAPTAR**: IDs genéricos só
- `test_manifest_merge.cpp` — **ADAPTAR**: IDs genéricos só
- `test_models_tsv.py` — **ADAPTAR**: catálogo só Ministral

### 2. Model Picker com 1 Modelo (Ministral) — UI Quebra?

**Análise (B4 linhas 44-50, 59-65):**

- `SelectModel()` → `ApplyCatalogueModelKnobs()` lê `n_predict` do manifest entry ✓
- `ShowSettings()` popula ComboBox a partir de `LoadModelManifest()` — **dinâmico** ✓
- Filtra `kind == "diffusion"` e `role == "embedding"` ✓
- Modelo custom (Device Portal/USB) é appendado se não estiver no catálogo ✓

**Cenários de teste:**

| Cenário                                          | Entrada                                                    | Esperado                                                        | Validação                  |
| ------------------------------------------------ | ---------------------------------------------------------- | --------------------------------------------------------------- | -------------------------- |
| Manifest com 1 entrada Ministral Instruct        | `manifest.json` só com `ministral-3-3b-instruct-2512-q4km` | ComboBox mostra 1 item, seleção automática                      | Unit test + manual console |
| Manifest vazio (edge case)                       | `models` array vazio                                       | ComboBox vazio, fallback built-in (Ministral Reasoning) carrega | Unit test                  |
| LocalState manifest merge adiciona modelo custom | Upload via Device Portal `manifest.json` com modelo extra  | Modelo aparece no picker, não substitui bundled                 | **Manual console**         |
| Manifest corrompido/malformado                   | JSON inválido                                              | Fallback built-in carrega, erro logado                          | Unit test                  |

**Risco:** ComboBox vazio se manifest vazio E fallback built-in falhar. O fallback built-in em `model-downloader.cpp:1164-1184` **já é Ministral** — protege contra isso.

### 3. Chat Template com System Prompt Inglês — Rendering Correto?

**Análise (B4 linhas 88-95, 146-147):**

- `chat_format_for(model_id, thinking)` data-driven por arquitetura ✓
- Ministral template (linhas 333-363): delimitadores oficiais Mistral, `[THINK]/[/THINK]`, `strip_thinking_content=true` ✓
- **System prompt default** `kDefaultSystemPrompt` e `kMistralReasoningSystem` em `chat_prompt.h:16,21-31` estão em **PT-BR** ⚠️
- Decisão do dono #2: **"Mudar para inglês oficial"**

**Cenários de teste:**

| Cenário                               | Entrada                      | Esperado                                                         | Validação                          |
| ------------------------------------- | ---------------------------- | ---------------------------------------------------------------- | ---------------------------------- |
| Chat texto puro (reasoning desligado) | `thinking=false`             | Template: `[THINK][/THINK]\n\n` prefill vazio, system prompt EN  | Unit test `test_chat_prompt.cpp`   |
| Chat texto puro (reasoning ligado)    | `thinking=true`              | Template: `[THINK]`...`[/THINK]` preservado, system prompt EN    | Unit test                          |
| Vision chat (com imagem)              | `api-server.cpp` vision path | `chat_format_for(model, thinking)` chamado, media marker correto | Unit test + **manual console**     |
| Tool calling                          | Ministral nativo             | `tool_proposal` parseado, template suporta                       | Unit test `test_tool_proposal.cpp` |
| System prompt custom (Settings)       | User override em Settings    | Override respeitado, não hardcoded PT-BR                         | Unit test `test_app_settings.cpp`  |

**Gap crítico:** Nenhum teste verifica o **idioma do system prompt**. `test_chat_prompt.cpp` precisa de caso que assertiva `system_prompt.contains("You are")` ou similar em inglês.

### 4. Vision/mmproj — Q8_0 Carrega? Bundled no MSIX Funciona?

**Análise (B4 linhas 68-73, 100-107, 142):**

- `manifest_mmproj_file(*entry)` obtém projetor do manifest ✓
- `resolve_mmproj_path(model, mmproj_rel)` — tenta LocalState → InstalledPath (bundled) ✓
- `vision_load(gguf, mmproj)` — `mtmd` recebe paths explícitos ✓
- **mmproj é Q8_0 (448 MB), não F16** — models.tsv linha 19 e fallback confirmam ⚠️
- Decisão do dono #1: **A) Manter Q8_0** (validado, 448 MB)

**Cenários de teste:**

| Cenário                              | Entrada                                                                   | Esperado                                                                           | Validação                                  |
| ------------------------------------ | ------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------ |
| Vision com mmproj bundled (MSIX)     | Imagem + prompt, mmproj em `InstalledPath\models\mmproj\mmproj-Q8_0.gguf` | `resolve_mmproj_path` acha bundled, `vision_load` carrega, embedding visão correto | **Manual console** (requer MSIX instalado) |
| Vision com mmproj em LocalState      | Upload mmproj via Device Portal para `LocalState\models\mmproj\...`       | LocalState tem prioridade, carrega do LocalState                                   | **Manual console**                         |
| Vision sem mmproj (modelo sem visão) | Prompt com imagem, modelo Ministral Instruct (sem mmproj no manifest)     | Erro gracioso "vision not supported for this model"                                | Unit test + **manual console**             |
| mmproj Q8_0 vs F16 — carregamento    | Q8_0 (artefato real)                                                      | Carrega sem erro, embeddings corretos                                              | **Manual console** (validação visual)      |
| Vision + reasoning simultâneo        | Imagem + prompt com reasoning                                             | Ambos funcionam, template aplica `[THINK]` tags                                    | **Manual console**                         |

**Risco:** Unit tests não cobrem `vision_load` path real (requer GPU D3D12, mmproj físico). **Validação manual no console é obrigatória.**

### 5. Settings — Sampling, n_predict, KV Toggle com 1 Modelo

**Análise (B4 linhas 59-65):**

- `SamplingEdit`: `edit->model = model_values(m_model_filename)` — lê `sampling` do manifest entry ✓
- UI mostra "model's value" vs "your value" vs "default" por parâmetro ✓
- `n_predict` slider + catalogue override (thinking tier 1024) ✓
- KV-toggle sempre habilitado (GGUF agora suporta); EP routing desabilitado para GGUF ✓

**Cenários de teste:**

| Cenário                                  | Entrada                                      | Esperado                                                     | Validação                              |
| ---------------------------------------- | -------------------------------------------- | ------------------------------------------------------------ | -------------------------------------- |
| Abrir Settings com Ministral selecionado | Modelo ativo = Ministral Instruct            | Sliders mostram `temperature=0.15`, `top_p=0.95` do manifest | Unit test `test_app_settings.cpp`      |
| Override sampling (user muda temp)       | User define `temperature=0.7`                | "Your value" = 0.7, "Model's value" = 0.15, persistido       | Unit test                              |
| n_predict override (thinking tier)       | Modelo thinking, user define `n_predict=512` | Override respeitado, não clampado ao catalogue 1024          | Unit test                              |
| KV toggle ON/OFF                         | Toggle KKV reuse                             | Persistido, afeta `llama_context` persistente                | **Manual console** (verificar logs KV) |
| EP routing desabilitado para GGUF        | Qualquer modelo GGUF                         | Dropdown EP routing disabled/grayed                          | Unit test visual                       |

### 6. LAN API — Endpoints e Respostas Corretas

**Análise (B4 linhas 66-81, 135-136):**

- **Vision** `/v1/chat/completions` com imagem: delega para `api-server.cpp`, usa manifest mmproj ✓
- **Embeddings** `/v1/embeddings`: **HARDCODED `embed-bge-m3`** (linha 2721) ❌ — **REMOVER** (embeddings removidos do produto)
- **Chat completion** texto: `/v1/chat/completions` → `chat_format_for_decision` + `catalogue_session_policy` ✓
- **Models list** `/v1/models`: deve retornar só Ministral entries do manifest/catálogo ✓

**Mudança crítica:** Embeddings feature inteira removida (Fase 6.3, Inventário 166-172). Endpoint `/v1/embeddings` deve retornar 404 ou ser removido.

**Cenários de teste:**

| Cenário                                  | Entrada                                                                              | Esperado                                                                                 | Validação                                               |
| ---------------------------------------- | ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| `GET /v1/models`                         | Request sem auth (LAN)                                                               | JSON array com 1 modelo: `ministral-3-3b-instruct-2512-q4km` (ou 2 se Reasoning incluso) | Unit test API + **manual console**                      |
| `POST /v1/chat/completions` texto        | `{model: "ministral-...", messages: [...], thinking: false}`                         | Resposta streaming, template Ministral aplicado, reasoning tags se habilitado            | Unit test + **manual console**                          |
| `POST /v1/chat/completions` vision       | `{model: "ministral-...", messages: [{role:user, content:[{type:image_url, ...}]}]}` | mmproj carregado, embedding visão gerado, resposta coerente                              | **Manual console** (requer mmproj)                      |
| `POST /v1/embeddings`                    | Qualquer request                                                                     | **404 Not Found** ou 410 Gone (feature removida)                                         | Unit test API                                           |
| `POST /v1/chat/completions` tool calling | `tools` array no request                                                             | Tool proposal parseado, executado, resposta com tool result                              | Unit test `test_tool_proposal.cpp` + **manual console** |
| Auth/Rate limit                          | Múltiplos requests rápidos                                                           | Rate limit aplicado, headers corretos                                                    | Unit test                                               |

### 7. Device Portal / LocalState Manifest Merge — Funciona com Manifest Limpo?

**Análise (B4 linhas 36-42, Plano Fase 5.1):**

- `LoadModelManifest()`: `models.tsv` → `manifest.json` (bundled) → override LocalState (per-entry merge) → fallback built-in ✓
- Merge: same-name entries replace bundled, new names appended, unmentioned bundled stay ✓
- Manifest final (B1) tem **1 entrada** Ministral Instruct

**Cenários de teste:**

| Cenário                                         | Entrada                                                                              | Esperado                                                               | Validação                           |
| ----------------------------------------------- | ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- | ----------------------------------- |
| Manifest bundled só Ministral, LocalState vazio | Fresh install MSIX                                                                   | 1 modelo no picker, Ministral Instruct                                 | **Manual console**                  |
| LocalState manifest adiciona modelo custom      | Upload `manifest.json` com `ministral-3-3b-reasoning-2512-q4km`                      | 2 modelos no picker (Instruct bundled + Reasoning custom)              | **Manual console**                  |
| LocalState substitui bundled (mesmo nome)       | Upload `manifest.json` com `ministral-3-3b-instruct-2512-q4km` parâmetros diferentes | Parâmetros do LocalState prevalecem (sampling, n_ctx, etc.)            | **Manual console**                  |
| LocalState corrompido                           | JSON inválido em `LocalState\manifest.json`                                          | Log erro, usa apenas bundled, não crash                                | Unit test `test_manifest_merge.cpp` |
| Manifest sem `hf_base_url` (USB provisioned)    | Entry sem `hf_base_url`                                                              | Modelo aparece no picker, download desabilitado (só USB/Device Portal) | Unit test                           |

## Evidências

```bash
# B4 achados hardcoded
grep -n 'embed-bge-m3' uwp/api-server.cpp
# 2721:     if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024) {

grep -n 'smollm2-360m-cpu-int4' uwp/inference-bridge.cpp
# 373:         model_name = "smollm2-360m-cpu-int4";

# Fallback built-in já Ministral
sed -n '1164,1184p' uwp/model-downloader.cpp
# e.name = L"ministral-3-3b-reasoning-2512-q4km";
# e.mmproj = L"mmproj\\mmproj-Q8_0.gguf";

# Models.tsv mmproj Q8_0
grep mmproj models.tsv
# ministral-3-3b-reasoning-2512-q4km.mmproj	mmproj-Q8_0.gguf	448285088	...
```

## Conclusão

**Cobertura de testes UWP pós-purga:**

- **Unit tests adaptados (8 arquivos):** `test_chat_prompt.cpp`, `test_reasoning_control.cpp`, `test_tool_proposal.cpp`, `test_routing_policy.cpp`, `test_app_settings.cpp`, `test_debug_dashboard.cpp`, `test_model_provision.cpp`, `test_manifest_merge.cpp`, `test_models_tsv.py` — cobrem lógica dinâmica, template, settings, merge.
- **Gaps de unit test:** Nenhum testa system prompt EN, vision/mmproj load real, KV toggle persistência, LAN API auth/rate limit, manifest merge com LocalState corrompido.

**Validação manual no console OBRIGATÓRIA para:**

1. **Vision/mmproj bundled no MSIX** — carrega Q8_0, embeddings corretos, visão + reasoning simultâneo
2. **Model picker + LocalState manifest merge** — 1 modelo bundled, custom upload, substituição same-name
3. **LAN API endpoints reais** — `/v1/models`, `/v1/chat/completions` (texto + vision + tools), `/v1/embeddings` 404
4. **Settings persistência** — sampling override, n_predict, KV toggle logs
5. **Selftest 61/61** — gate de coerência final (Fase 10)

## Riscos / Não Verificado

1. **System prompt EN não testado** — `test_chat_prompt.cpp` precisa caso assertivo idioma.
2. **Vision unit test inexistente** — `vision_load` path requer GPU D3D12 + mmproj físico; só console valida.
3. **KV-reuse toggle** — unit test verifica UI, mas não verifica `llama_context` persistente real.
4. **Rate limit LAN API** — não há teste de carga automatizado.
5. **mmproj Q8_0 vs F16** — Decisão #1 mantém Q8_0, mas se houver regressão de qualidade visual, só console detecta.
6. **Manifest merge edge cases** — LocalState corrompido, permissões Device Portal, conflitos same-name.

## Anexos

- `notas/C5-para-orquestradora-testes-frontend.md` — Lista completa de cenários de teste UWP para orquestradora priorizar.
