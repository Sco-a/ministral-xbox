# Plano de Implementação — Ministral-Purge (Corrigido Pós-Crítica)

> Limpeza completa do repositório `Sco-a/ministral-xbox` e diretório local `~/Code/Projetos/XboxQwen35/` para produto **Ministral** no Xbox One S.
> Base: visionpsy2 PR #3 + relatórios B1-B7 + críticas C1-C6.

---

## Visão Geral

| Escopo                                            | Entregável                                                          |
| ------------------------------------------------- | ------------------------------------------------------------------- |
| **Repositório GitHub** `Sco-a/ministral-xbox`     | PR único com purga completa (catálogo, docs, CI, core, UWP, testes) |
| **Diretório local** `~/Code/Projetos/XboxQwen35/` | 2 checkouts limpos, sem branches stale, sem lixo                    |

**Critérios de Sucesso (Gate de Encerramento):**

1. `check-coherence.py` → 0 erros, 0 warnings
2. `prettier --check .` → passa
3. CI GitHub Actions (`build-linux.yml`, `build-uwp.yml`, `sanitizers.yml`, `codeql.yml`) → **verde**
4. Selftest 61/61 → passa (local + console)
5. Diretório local → 2 checkouts, ~515MB (sem build/), zero lixo

---

## Fase 1: Preparação (Orquestradora) — **AGORA**

### 1.1 Decisões do Dono — **CONFIRMADAS**

> Ver `33-DECISOES-DO-DONO.md`.

| #   | Decisão                   | Decisão Final                                                                                                                             |
| --- | ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | mmproj Q8_0 vs F16        | **Manter Q8_0** (atual, 448 MB, validado)                                                                                                 |
| 2   | System prompt PT-BR vs EN | **Trocar para inglês oficial** (filosofia neutra, projeto público MIT)                                                                    |
| 3   | routing_policy.h DML      | **Remover completo** (GGUF D3D12 only)                                                                                                    |
| 4   | Limpar `xllama-ci/build/` | **Limpar (remover)** — reduz para ~515MB                                                                                                  |
| 5   | AGENTS.md reescrita       | **Completa** (llama.cpp D3D12, Ministral models, Pithos UWP/web, LAN API, chat template, vision/mmproj, bench/probes, console validation) |
| 6   | ROADMAP.md reescrita      | **Ministral-only** (otimização D3D12 prefill/decode, visão multimodal, tool calling, console validation, performance tuning)              |
| 7   | `demo/` scripts           | **Remover completamente**                                                                                                                 |
| 8   | `bench/results/` limpeza  | **Remover completamente** (histórico no git)                                                                                              |

### 1.2 Diretrizes de Documentação (Dono)

1. **Sem meta-comentários** — não escrever "ministral only", "apenas Ministral", etc.
2. **Corrigir herança inútil** — ex.: link `github.com/Sco-a/xllama` no "About" (não existe).
3. **Limpar tudo herdado** de projetos base que não serve ao produto.
4. **Preservar funcionalidade 100%** — LLM executa, reasoning, multimodal, tool calling, streaming, prefill/decode, console validation.
5. **Documentação honesta e neutra** — reflete produto real, não aspirações nem configurações pessoais.

### 1.3 Setup do Branch de Trabalho

```bash
cd /home/sco/Code/worktrees/ministral-cleanup
git checkout -b chore/ministral-purge origin/main
# Branch baseada em origin/main (f250e53)
```

---

## Fase 2: Catálogo de Modelos — **Passo 1** (Atômico com Fase 4)

> **CRÍTICO:** Fase 2 + 4 devem ser **mesmo commit** (catálogo + check-coherence.py adaptado) para não quebrar CI intermediário.

### 2.1 `models.tsv` — Substituir por versão final (3 linhas + cabeçalho = 19 linhas total)

**Arquivo:** `/home/sco/Code/worktrees/ministral-cleanup/models.tsv`

```bash
cp models.tsv models.tsv.bak
cat > models.tsv << 'EOF'
# Models the app downloads at runtime. None of them is ever packaged in the
# MSIX: the Xbox build has a fixed app-storage budget and swaps models instead.
#
# One model per line, fields separated by TABs:
#   id  file  bytes  sha256  status  ram_gb  url  description
# - id: name passed to --download-model=ID (lower case, digits, '.', '-').
# - file: name it gets in the models directory (no folders).
# - bytes: exact file size; a download that does not match is never put in place.
# - sha256: exact file hash, checked after the transfer.
# - status: validated (checked against a reference) or experimental (loads and
#   runs, downloaded only when named). The first validated line is the default.
# - ram_gb: RAM needed for comfortable use.
# - url: HTTPS, revision-pinned when possible.
# - description: free text.
# - ID.mmproj is the projector of model ID and comes along with it.
#
# Regenerate with tools/gen-models-tsv.py after editing the catalogue.
ministral-3-3b-reasoning-2512-q4km	Ministral-3-3B-Reasoning-2512-Q4_K_M.gguf	2146496256	a2648395d533b6d1408667d00e0b778f3823f3f3179ba371f89355f2e957e42e	validated	3	https://huggingface.co/unsloth/Ministral-3-3B-Reasoning-2512-GGUF/resolve/main/Ministral-3-3B-Reasoning-2512-Q4_K_M.gguf	Ministral 3 3B Reasoning 2512 (Q4_K_M · GGUF · D3D12)
ministral-3-3b-reasoning-2512-q4km.mmproj	mmproj-Q8_0.gguf	448285088	f0e34ffcc888dfe1d05d6615426d6a5674b27d2e55a4043a1ec3964febaae0f7	validated	2	https://huggingface.co/ggml-org/Ministral-3-3B-Reasoning-2512-GGUF/resolve/main/mmproj-Ministral-3-3B-Reasoning-2512-Q8_0.gguf	Ministral 3 3B Reasoning 2512 (Q4_K_M · GGUF · D3D12) (mmproj)
ministral-3-3b-instruct-2512-q4km	Ministral-3-3B-Instruct-2512-Q4_K_M.gguf	2146497824	fd46fc371ff0509bfa8657ac956b7de8534d7d9baaa4947975c0648c3aa397f4	experimental	3	https://huggingface.co/unsloth/Ministral-3-3B-Instruct-2512-GGUF/resolve/main/Ministral-3-3B-Instruct-2512-Q4_K_M.gguf	Ministral 3 3B Instruct 2512 (Q4_K_M · GGUF · D3D12)
EOF
```

### 2.2 `uwp/models/manifest.json` — Substituir por versão final (1 entrada)

**Arquivo:** `/home/sco/Code/worktrees/ministral-cleanup/uwp/models/manifest.json`

```bash
cp uwp/models/manifest.json uwp/models/manifest.json.bak
cat > uwp/models/manifest.json << 'EOF'
{
  "_comment": "Model catalogue for xllama. Bundled at InstalledPath\\models\\manifest.json; a LocalState\\manifest.json (uploadable via Device Portal, no reinstall) is merged per entry: same-name entries replace the bundled one, new names are appended, unmentioned bundled entries stay. Entries without hf_base_url are USB/Device-Portal-provisioned only. approx_bytes drives the download progress bar; files[].sha256 is the lowercase SHA-256 integrity pin checked before promotion. kind: 'ort-genai' (default, chat picker, ORT backend), 'diffusion' (image dialog), or 'gguf' (chat picker, llama.cpp backend — CPU-only, KV-reuse enabled via a persistent llama_context, routing disabled). role: '' (general chat, default) or 'coding' (denser token estimate, coding system prompt on LAN API) or 'embedding' (hidden from chat picker, llama.cpp, not a chat model — LAN API only). files[].filename is the local path under models\\<name> (subdirs allowed); files[].remote is the flat asset name in the release (defaults to filename). files[].role marks a pin as weight/data (counts for installed-model verification) or licence/notice/sidecar (fetched independently; adding or changing it must not invalidate matching weights). files[].role is not the entry-level role (coding / embedding). Omitted files[].role uses the documented filename default in model_file_plan.h. C5 additive capability declarations: optional `reasoning_control` (bool) and `reasoning` object with `default` (level), `levels` (requestable levels), `switch` (template has both paths) and `budget_capable` (a thinking-token cap can be enforced). Absent means no declaration: clients ignore the keys and the legacy reasoning_control_unsupported 400 still applies. TAESD VAE (optional, Image dialog toggle): models-v1 asset sd-turbo-fp16_taesd_vae_decoder_model.onnx plus sd-turbo-fp16_taesd_LICENSE (MIT) — export via diffusion/export_taesd.py.",
  "models": [
    {
      "name": "ministral-3-3b-instruct-2512-q4km",
      "display": "Ministral 3 3B Instruct 2512 (Q4_K_M · GGUF · D3D12)",
      "kind": "gguf",
      "gpu_layers": 99,
      "n_ctx": 2048,
      "sampling": { "temperature": 0.15, "top_p": 0.95 },
      "hf_base_url": "https://huggingface.co/unsloth/Ministral-3-3B-Instruct-2512-GGUF/resolve/main",
      "files": [
        {
          "filename": "Ministral-3-3B-Instruct-2512-Q4_K_M.gguf",
          "approx_bytes": 2146497824,
          "sha256": "fd46fc371ff0509bfa8657ac956b7de8534d7d9baaa4947975c0648c3aa397f4"
        }
      ]
    }
  ]
}
EOF
```

### 2.3 Verificação Imediata

```bash
wc -l models.tsv          # Deve ser 19 (16 cabeçalho + 3 modelos)
grep -c '^ministral-' models.tsv  # Deve ser 3
python3 -c "import json; d=json.load(open('uwp/models/manifest.json')); print(f'Models: {len(d[\"models\"])}'); print([m['name'] for m in d['models']])"
# Models: 1 / ['ministral-3-3b-instruct-2512-q4km']
```

---

## Fase 3: Documentação — **Passo 2**

### 3.1 Remover Pastas/Arquivos Legados (18 entradas)

```bash
rm -rf docs/audit/ docs/research/ docs/superpowers/
rm -f docs/releases/v1.7.0.md docs/releases/v1.8.0.md docs/releases/v1.8.1.md docs/releases/v1.9.0.md
rm -f docs/phase1-runbook.md docs/phase7-hypotheses.md docs/phase15-re-opt.md docs/phase16-model-scouting.md
rm -f docs/technical-report.md docs/ssd-inference-assessment.md docs/floppylm.md docs/shape-gate-plan.md docs/all-gpu-inference.md docs/gguf-gpu-decode.md docs/upstream.md
```

### 3.2 Remover `demo/` completamente (Decisão #7)

```bash
rm -rf demo/
```

### 3.3 Reescrever 9 Arquivos (Modelo: visionpsy2 PR #3 — sem meta-comentários)

**Arquivos raiz (4):**

- `README.md` → Produto: llama.cpp D3D12, Ministral 3B (Instruct/Reasoning Q4_K_M), Pithos UWP/web, LAN API, chat template, vision/mmproj, bench/probes, console validation
- `AGENTS.md` → Arquitetura real, agentes/CCI, remover herança inútil (ORT/DML/diffusion/MoE/embeddings/research/multi-model)
- `ROADMAP.md` → Otimização D3D12 (prefill/decode), visão multimodal, tool calling, console validation, performance tuning
- `CHANGELOG.md` → Histórico real do produto Ministral

**Arquivos docs/ (4):**

- `docs/README.md` → Índice: arquitetura, API, device portal, install, using the app, UWP constraints, crossbuild, SDK, ADRs, screenshots, releases recentes
- `docs/model-matrix.md` → Matriz: 2 variantes (3B Instruct experimental, 3B Reasoning validated Q4_K_M)
- `docs/model-selection.md` → Seleção: 2 variantes, download URLs, RAM, vision mmproj sidecar
- `docs/console-validation-runbook.md` → Runbook: selftest 61/61, texto greedy, vision embeddings, tool call parsing

**Arquivo bench/ (1):**

- `bench/README.md` → Metodologia: probes D3D12, benchmarks Ministral, console validation gates

> **Regra:** Para cada arquivo, usar visionpsy2 PR #3 como template, substituir "VisionPsy2-490M" pelos componentes reais. **Não** adicionar "apenas Ministral", "Ministral-only", etc. É óbvio pelo contexto.

### 3.4 Corrigir Herança Inútil Específica

```bash
# Exemplo: link github.com/Sco-a/xllama no README.md "About" — remover/substituir
# Buscar e corrigir em todos os 9 arquivos reescritos
grep -r "github.com/Sco-a/xllama" README.md AGENTS.md ROADMAP.md CHANGELOG.md docs/README.md docs/model-matrix.md docs/model-selection.md docs/console-validation-runbook.md bench/README.md
```

### 3.5 Verificação

```bash
for f in README.md AGENTS.md ROADMAP.md CHANGELOG.md docs/README.md docs/model-matrix.md docs/model-selection.md docs/console-validation-runbook.md bench/README.md; do
  [ -f "$f" ] && echo "OK: $f" || echo "FALHA: $f não existe"
done
python3 scripts/check-coherence.py 2>&1 | grep -E "(links|relative)"
```

---

## Fase 4: CI / Workflows + check-coherence.py Adaptado — **Passo 3** (Atômico com Fase 2)

> **Mesmo commit da Fase 2** — catálogo + check-coherence.py adaptado + CI limpo.

### 4.1 Remover `release-research.yml`

```bash
rm .github/workflows/release-research.yml
```

### 4.2 Adaptar `check-coherence.py` — **Versão Completa Ministral-only**

**Arquivo:** `/home/sco/Code/worktrees/ministral-cleanup/scripts/check-coherence.py`
**Fonte:** `notas/A3-para-orquestradora-ci-plan.md` (seção `check-coherence.py Adaptado`) + **correções C4 gaps**

**Mudanças obrigatórias além do anexo A3:**

- `expect_hosted = set()` ✅
- Remover validação DML allowlist `smollm2-360m-dml-fp16-v2` ✅
- Remover tamanhos legados `lfm25-350m`, `lfm25-1.2b-instruct`, `qwen35-0.8b` ✅
- `expect_h9 = {}` ✅
- `legacy_numbers = []` ✅
- `needles` tamanhos: só `["~2.15 GB"]` ✅
- **NOVO:** `models.tsv` size closeness (linhas 821-835) → só Ministral `("ministral-3-3b-reasoning-2512-q4km", 2146)`
- **NOVO:** Benchmark summary standard section → adaptar para Ministral ou remover
- **NOVO:** Relative links → garantir que arquivos reescritos não linkem para docs removidos
- **NOVO:** Stale size patterns → `skip` set atualizado (remover docs legados)

```bash
cp scripts/check-coherence.py scripts/check-coherence.py.bak
# Colar versão adaptada completa (830+ linhas) — usar anexo A3 + correções acima
```

### 4.3 Limpar `build-linux.yml` — **Remover steps por padrão, não por linha**

```bash
# Editar .github/workflows/build-linux.yml
# Remover TODAS as linhas que contenham:
# - test_verify_moe_parity.py
# - test_make_moe_fixture.py
# - pithos_parity.py
# - build-research-package.py
# - test_distributed_inference_model.py
# - test_embedding.cpp
# - test_speculative.cpp
# - test_moe_*
# - test_research_package.py
# - test_release_bundle.py
# - test_phase16_coding.py
# - test_granite_hybrid_snapshot.cpp
# - test_xab_contract.py
# - test_make_shape_gguf.py
# - test_apply_llama_patches.py (se patches model-specific removidos)
# - check-release-metadata.py (research metadata)

# MANTER: check-coherence.py, sanitizers, codeql, build steps, generate-benchmark-summary.py --check
```

> **Seguro:** Usar `sed -i '/padrão/d'` ou editar manualmente — não confiar em números de linha.

### 4.4 `build-uwp.yml` — Sem edição necessária (Job `store` assina manifest novo automaticamente)

### 4.5 Corrigir `scripts/hf-vision-ci.sh` (C2 Afetado Crítico #1)

```bash
# Linha 41: BRANCH="${BRANCH:-feat/ones-gpu-vision-cols2}" → BRANCH="${BRANCH:-main}"
sed -i 's/BRANCH="${BRANCH:-feat\/ones-gpu-vision-cols2}"/BRANCH="${BRANCH:-main}"/' scripts/hf-vision-ci.sh
```

### 4.6 Verificação (após commit atômico Fase 2+4)

```bash
python3 scripts/check-coherence.py
# Deve retornar: OK XX  WARN 0  ERR 0
```

---

## Fase 5: Código UWP — **Passo 4**

### 5.1 Corrigir Referências Hardcoded (2 bloqueantes)

**`uwp/api-server.cpp:2721`** — Remover validação hardcoded `embed-bge-m3`, usar manifest

```cpp
// ANTES:
if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024) {

// DEPOIS: Validação via manifest entry role == "embedding"
auto entry = find_model_entry(model);  // Implementar busca no catálogo carregado
if (entry && entry->role == "embedding") {
    // Validar dimensions contra entry->n_ctx ou dimensions conhecido do modelo
    if (dimensions != 0 && dimensions != entry->embedding_dimensions) {
        return error_response(400, "Invalid dimensions for embedding model");
    }
}
```

**`uwp/inference-bridge.cpp:373`** — Fallback para Ministral (consistente com `main_loop()`)

```cpp
// ANTES:
model_name = "smollm2-360m-cpu-int4";

// DEPOIS:
model_name = "ministral-3-3b-reasoning-2512-q4km";
```

### 5.2 System Prompt — Inglês Oficial (Decisão #2)

**Arquivo:** `include/xllama/chat_prompt.h` (linhas 16, 21-31)

```cpp
// kDefaultSystemPrompt e kMistralReasoningSystem → textos oficiais Mistral/Ministral em inglês
// Template (delimitadores, tags [THINK]/[/THINK], ⊛, ⊙) já está correto
```

### 5.3 `routing_policy.h` — Remover DML/ORT Completo (Decisão #3)

**Arquivo:** `include/xllama/routing_policy.h`

- Remover: `dml_text_model_ok_fn`, includes ORT/DML, role embedding logic, KV-reuse gate por nome de modelo
- Manter: só GGUF D3D12 routing logic
- `check-coherence.py` valida `DML allowlist empty`

### 5.4 `model_is_*` Functions — Limpar para Modelos Removidos

**Arquivo:** `include/xllama/chat_prompt.h` e `src/bridge/chat_prompt.cpp`

- Remover: `model_is_qwen`, `model_is_qwen3`, `model_is_qwen35`, `model_is_gemma`, `model_is_gemma4`, `model_is_olmoe`, `model_is_smolvlm`, `model_is_thinking` (versão genérica mantida se usada por Ministral)
- Manter: `model_is_mistral` (detecta "mistral" ou "ministral"), `model_is_reasoning` (para Ministral reasoning)

### 5.5 Verificação

```bash
grep -r "smollm2-360m-cpu-int4\|embed-bge-m3\|sd-turbo-fp16" uwp/ --include="*.cpp" --include="*.h"
# Deve retornar ZERO (exceto comentários históricos)

python3 scripts/check-coherence.py 2>&1 | grep -E "(DefaultChatModelId|m_gpu_model|DML allowlist)"
# OK DefaultChatModelId=ministral-... / OK m_gpu_model=ministral-... / OK DML allowlist empty
```

---

## Fase 6: Core — Remoção de 8 Features Legadas — **Passo 5**

> **ORDEM OBRIGATÓRIA (C1 Falha 28, C3 RN2):**
>
> 1. **Limpar consumers** (UWP includes, src/ includes, tests/ includes) → 2. **Remover headers/fontes**

### 6.1 Diffusion (SD-Turbo) — Remoção Completa

```bash
# 1. Limpar includes nos consumidores ANTES
sed -i '/diffusion/d' uwp/MainPage.h uwp/model-downloader.h uwp/inference-bridge.h
sed -i '/diffusion/d' demo/demo-script.json demo/demo-showcase-script.json 2>/dev/null || true
# 2. Remover pasta
rm -rf include/xllama/diffusion/
# 3. Remover scripts
rm -f scripts/measure-diffusion-coexistence.sh scripts/console_taesd_result.py
```

### 6.2 ORT GenAI / DirectML Backend — Remoção Completa

```bash
# Headers centrais: remover includes ORT/DML, role embedding, KV-reuse gate, DML allowlist
# Arquivos: routing_policy.h, session.h, model-downloader.h, inference-bridge.h, api_discovery.h, api_pull_policy.h
# UWP: model-downloader.cpp, inference-bridge.cpp — remover logic ORT/DML

# Editar cada header removendo blocos ORT/DML (não apagar headers inteiros — só o código morto)
# Exemplo routing_policy.h: remover dml_text_model_ok_fn, role embedding, KV gates por modelo
```

### 6.3 Embeddings — Remoção Completa

```bash
# 1. Limpar consumers
sed -i '/embedding/d' include/xllama/api_discovery.h
sed -i '/embedding/d' uwp/api_discovery.cpp uwp/api-server.cpp
# 2. Remover header + fontes
rm -f include/xllama/embedding.h
rm -f scripts/validate-embedding.py
# 3. Tests removidos na Fase 7
```

### 6.4 MoE Streaming — Remoção Completa

```bash
rm -f include/xllama/moe_streaming.h include/xllama/moe_expert_cache.h
rm -f src/bridge/moe_streaming.cpp
rm -f scripts/*moe*
# Tests removidos na Fase 7
```

### 6.5 Speculative Decoding — Remoção Completa

```bash
rm -f include/xllama/speculative.h
# Limpar integração em src/bridge/decode_loop.h
sed -i '/speculative/d' src/bridge/decode_loop.h
# Tests removidos na Fase 7
```

### 6.6 LoRA Adapters — Remoção Completa

```bash
# Limpar de: session.h, inference_params.h, session_spec.h, llama_raii.h, uwp/model-downloader.h
sed -i '/lora\|LoRA/d' include/xllama/session.h include/xllama/inference_params.h include/xllama/session_spec.h include/xllama/llama_raii.h
sed -i '/lora\|LoRA/d' uwp/model-downloader.h
# Tests removidos na Fase 7
```

### 6.7 Research Channel — Remoção Completa

```bash
rm -rf paper/
rm -f .zenodo.json CITATION.cff
rm -f scripts/build-research-package.py scripts/release-research.py scripts/zenodo-deposit.py
# Workflow já removido Fase 4.1
# Tests removidos na Fase 7
```

### 6.8 Distributed Inference / SSD MoE — Remoção Completa

```bash
rm -f src/bridge/model-distributed-inference.py
# docs/superpowers/ já removido Fase 3.1
# Tests removidos na Fase 7
```

### 6.9 Limpezas Adicionais (B7 Gaps)

**Patches — Critério de decisão claro:**

```bash
# 0007-lfm2-undeclared-tool-calls-in-auto.patch → LFM2 removido → REMOVER
# 0008-mtmd-embed-dedup.patch → menciona SmolVLM/LFM2/MTMD → REMOVER (model-specific)
# Se patch for correção genérica upstream (ex: fix CVE, fix build), MANTER
# Verificar cada patch: `cat patches/0007-*.patch` — se menciona modelo removido, apagar
```

**LICENSES/ — Mapeamento arquivo→modelo:**

```bash
# Listar arquivos
ls LICENSES/
# Remover arquivos correspondentes a: SmolLM2, Qwen3.5, SD-Turbo
# Manter: Ministral (Apache-2.0), ggml (MIT), llama.cpp (MIT), dependências base
# Se nomes genéricos (Apache-2.0.txt compartilhado), NÃO apagar
```

**tools/ — Ação concreta:**

```bash
# tools/embed-web.py → verificar referências legadas; se tiver, EDITAR para remover
# tools/pithos-bench.py → verificar MoE/distributed refs; se tiver, EDITAR
# Se arquivo só serve para features removidas → REMOVER
```

**shaders/pithos/ — Verificar kernels:**

```bash
# grep -r "moe\|diffusion\|speculative" shaders/pithos/
# Se kernels específicos de features removidas → REMOVER/EDITAR
# Kernels D3D12 genéricos (gemv, attention, layer norm) → MANTER
```

**docs/api-endpoint.md — Limpar (B7 gap):**

```bash
# Remover seções: embeddings, diffusion, pull API, reasoning control legacy
# Manter: chat completions, models, preferences, vision, tool calling
```

**docs/uwp-constraints.md — Limpar (B7 gap):**

```bash
# Remover seções: DML/ORT/GPU routing, embeddings, diffusion
# Manter: AppContainer constraints, memory, networking, storage
```

### 6.10 Verificação

```bash
# Grep por features removidas - deve retornar ZERO
grep -r "diffusion\|moe_streaming\|speculative\|embedding\.h\|ort-genai\|DirectML\|lora" include/ src/ uwp/ --include="*.h" --include="*.cpp" | grep -v ".bak" | grep -v test || echo "OK: features removidas"

python3 scripts/check-coherence.py
# Deve passar TUDO: OK 60+  WARN 0-2  ERR 0
```

---

## Fase 7: Testes e Bench — **Passo 6** (Antes da Fase 6 header removal)

> **ORDEM:** Fase 7 ANTES de Fase 6 remover headers (C1 Falha 28, C3 RN2/RN3)

### 7.1 Remover Testes Legados (17+ arquivos) + Editar `tests/CMakeLists.txt`

```bash
# REMOVER (arquivos + entradas no CMakeLists.txt):
rm -f tests/test_moe_streaming.cpp
rm -f tests/test_moe_resident_operator.cpp
rm -f tests/test_moe_expert_cache.cpp
rm -f tests/test_verify_moe_parity.py
rm -f tests/test_make_moe_fixture.py
rm -f tests/test_embedding.cpp           # C4 Gap 3: feature Embeddings removida
rm -f tests/test_speculative.cpp          # C4 Gap 2: feature Speculative removida
rm -f tests/test_console_taesd_result.py
rm -f tests/test_distributed_inference_model.py
rm -f tests/test_research_package.py
rm -f tests/test_release_bundle.py
rm -f tests/test_phase16_coding.py
rm -f tests/test_make_shape_gguf.py
rm -f tests/test_granite_hybrid_snapshot.cpp
rm -f tests/test_xab_contract.py
rm -f tests/test_paired_bench_summary.py
rm -f tests/test_stability_attribution.cpp
rm -f tests/test_session_spec.cpp         # C4 Gap 6: LoRA feature removida

# EDITAR tests/CMakeLists.txt — remover linhas correspondentes aos arquivos acima
# (Não usa file(GLOB) — lista explícita linhas 16-87)
```

### 7.2 Adaptar Testes (Remover casos hardcoded legados, manter lógica genérica)

```bash
# Arquivos a editar (não remover):
# test_models_tsv.py           # asserção do default
# test_chat_prompt.cpp         # remover 15 famílias legadas (linhas 54-78, 96-113, 188-270)
# test_reasoning_control.cpp   # remover 30+ casos legados (linhas 53-78, 88-122)
# test_tool_proposal.cpp       # remover refs hardcoded (linhas 599, 724, 771, 776, 855, 898, 956)
# test_routing_policy.cpp      # usar Ministral genérico (linhas 14-43 usam smollm2)
# test_app_settings.cpp        # usar Ministral (linhas 24, 28, 42, 92)
# test_debug_dashboard.cpp     # usar Ministral (linhas 67, 75, 166, 189)
# test_model_provision.cpp     # remover casos gemma/LFM, manter Ministral (linhas 16-30, 109-123, 140-144)
# test_manifest_merge.cpp      # usar entradas genéricas (linhas 55-60, 86-91)
# test_catalog_licenses.py     # reescrever só para Ministral (B6 conclusão)
```

### 7.3 Bench — Reescrita Completa + Limpeza Total (Decisão #8)

```bash
# bench/README.md → reescrita completa (modelo visionpsy2 PR #3)
# bench/benchmark-summary.json → só Ministral (~3 rows)
# bench/results/ → REMOVER COMPLETAMENTE (Decisão #8)
rm -rf bench/results/
```

### 7.4 Corrigir Links Internos nos 9 Arquivos Reescritos (C4 Gap crítico)

```bash
# Após reescrever Fase 3.3, garantir que NENHUM dos 9 arquivos linka para:
# docs/audit/, docs/research/, docs/superpowers/, docs/releases/v1.7-v1.9, docs/phase*,
# docs/technical-report.md, docs/ssd-inference-assessment.md, docs/floppylm.md,
# docs/shape-gate-plan.md, docs/all-gpu-inference.md, docs/gguf-gpu-decode.md, docs/upstream.md
# docs/api-endpoint.md (seções removidas), docs/uwp-constraints.md (seções removidas)

grep -r "docs/audit\|docs/research\|docs/superpowers\|docs/releases/v1\.[789]\|docs/phase\|docs/technical-report\|docs/ssd-inference\|docs/floppylm\|docs/shape-gate\|docs/all-gpu-inference\|docs/gguf-gpu-decode\|docs/upstream" \
  README.md AGENTS.md ROADMAP.md CHANGELOG.md docs/README.md docs/model-matrix.md docs/model-selection.md docs/console-validation-runbook.md bench/README.md
# Deve retornar ZERO
```

### 7.5 Verificação

```bash
# CMake configure deve passar
cmake -S . -B build -DCMAKE_PRESET=ones-gpu 2>&1 | tail -20
# Testes restantes compila
cmake --build build --target xllama-tests 2>&1 | tail -20

python3 scripts/check-coherence.py 2>&1 | grep -E "(benchmark summary|model-matrix|test)"
# Deve passar
```

---

## Fase 8: Diretório Local — **Passo 7**

### 8.1 Apagar Branches Remotos Stale (12)

```bash
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral
git push origin --delete \
  bisect-48a86ed chore/product-cleanup debug/norm-weight-path debug/selftest-baseline \
  feat/ones-gpu-vision-cols2 fix/getrows-kv-hang perf/fa-v2 perf/fa-v3 \
  perf/gpu-decode-prefill perf/mmv-persist perf/mmv-rows8 perf/port-stack
```

### 8.2 Apagar Branches Locais Extras (3)

```bash
# xllama-agy-ministral
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral
git branch -d cleanup/ministral-purge

# xllama-ci
cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci
git branch -d cleanup/ministral-purge
git branch -d agy/ministral-gpu
```

### 8.3 Apagar Lixo na Raiz (6 .msix + 2 .cer)

```bash
cd /home/sco/Code/Projetos/XboxQwen35
rm -f *.msix *.cer
# Padrão seguro — pasta raiz não deve ter outros .msix/.cer
```

### 8.4 Atualizar xllama-ci para origin/main

```bash
cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci
git pull --ff-only origin main
```

### 8.5 Remover `xllama-ci/build/` (Decisão #4 — 645 MB)

```bash
cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci
rm -rf build
```

### 8.6 Verificação Final Local

```bash
# Branches
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral && git branch
# Esperado: agy/ministral-gpu, main

cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci && git branch
# Esperado: main

# Remote
git ls-remote --heads origin
# Esperado: apenas main

# Worktrees
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral && git worktree list
# Esperado: 3 worktrees (2 checkouts + sessão atual)

# Tamanho
du -sh /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral /home/sco/Code/Projetos/XboxQwen35/xllama-ci
# Esperado: ~61M + ~515M = ~576MB total

# Lixo
ls -la /home/sco/Code/Projetos/XboxQwen35/*.msix /home/sco/Code/Projetos/XboxQwen35/*.cer 2>/dev/null || echo "OK: nenhum .msix/.cer restante"
```

---

## Fase 9: Validação Final e PR — **Passo 8**

### 9.1 Checklist Pré-PR (Worktree da Sessão)

```bash
cd /home/sco/Code/worktrees/ministral-cleanup

# 1. check-coherence.py ZERO erros
python3 scripts/check-coherence.py
# OK XX  WARN 0  ERR 0

# 2. prettier
npx --yes prettier --check .  # --yes evita erro se não instalado

# 3. Git status — só arquivos modificados intencionais
git status --short
# Deve mostrar: models.tsv, manifest.json, docs/ removidos, workflows removidos, UWP corrigidos, core limpo, testes removidos/adaptados, bench limpo, hf-vision-ci.sh corrigido

# 4. Diff review por área
git diff --stat
```

### 9.2 Commits Organizados por Feature (Não commit gigante — C1 Falha 14)

```bash
# 1. Catálogo + check-coherence.py + CI (atômico para CI não quebrar)
git add models.tsv uwp/models/manifest.json scripts/check-coherence.py .github/workflows/
git commit -m "catalogue+ci: Ministral-only catalogue, adapted check-coherence.py, removed release-research.yml, cleaned build-linux.yml, fixed hf-vision-ci.sh branch"

# 2. Documentação
git add README.md AGENTS.md ROADMAP.md CHANGELOG.md docs/ bench/README.md
git commit -m "docs: purge legacy docs, rewrite 9 files for Ministral product, removed demo/"

# 3. UWP hardcoded fixes
git add uwp/api-server.cpp uwp/inference-bridge.cpp include/xllama/chat_prompt.h src/bridge/chat_prompt.cpp
git commit -m "uwp: removed hardcoded legacy model refs (embed-bge-m3, smollm2 fallback), system prompt to English official"

# 4. Core: Diffusion removal
git add include/xllama/diffusion/ uwp/MainPage.h uwp/model-downloader.h uwp/inference-bridge.h scripts/measure-diffusion-coexistence.sh scripts/console_taesd_result.py
git commit -m "core: removed Diffusion (SD-Turbo) feature"

# 5. Core: ORT/DML removal
git add include/xllama/routing_policy.h include/xllama/session.h include/xllama/model-downloader.h include/xllama/inference-bridge.h include/xllama/api_discovery.h include/xllama/api_pull_policy.h uwp/model-downloader.cpp uwp/inference-bridge.cpp
git commit -m "core: removed ORT GenAI / DirectML backend"

# 6. Core: Embeddings removal
git add include/xllama/embedding.h include/xllama/api_discovery.h uwp/api_discovery.cpp uwp/api-server.cpp scripts/validate-embedding.py
git commit -m "core: removed Embeddings feature"

# 7. Core: MoE Streaming removal
git add include/xllama/moe_streaming.h include/xllama/moe_expert_cache.h src/bridge/moe_streaming.cpp scripts/*moe*
git commit -m "core: removed MoE Streaming feature"

# 8. Core: Speculative Decoding removal
git add include/xllama/speculative.h src/bridge/decode_loop.h
git commit -m "core: removed Speculative Decoding feature"

# 9. Core: LoRA removal
git add include/xllama/session.h include/xllama/inference_params.h include/xllama/session_spec.h include/xllama/llama_raii.h uwp/model-downloader.h
git commit -m "core: removed LoRA Adapters feature"

# 10. Core: Research Channel removal
git add paper/ .zenodo.json CITATION.cff scripts/build-research-package.py scripts/release-research.py scripts/zenodo-deposit.py
git commit -m "core: removed Research Channel"

# 11. Core: Distributed Inference removal
git add src/bridge/model-distributed-inference.py
git commit -m "core: removed Distributed Inference / SSD MoE feature"

# 12. Patches, LICENSES, tools, shaders, docs cleanup
git add patches/ LICENSES/ tools/ shaders/pithos/ docs/api-endpoint.md docs/uwp-constraints.md
git commit -m "cleanup: patches model-specific removed, LICENSES cleaned, tools/shaders verified, docs api-endpoint/uwp-constraints cleaned"

# 13. Tests removal + CMakeLists.txt
git add tests/ tests/CMakeLists.txt
git commit -m "tests: removed 17+ legacy tests, adapted 10 for Ministral, updated CMakeLists.txt"

# 14. Bench cleanup
git add bench/README.md bench/benchmark-summary.json
git commit -m "bench: rewrote README.md and benchmark-summary.json for Ministral, removed bench/results/"

# 15. Local directory cleanup (fora do repo, executar separadamente)
# Ver Fase 8

# Push
git push origin chore/ministral-purge
```

### 9.3 Abrir PR no GitHub

- Base: `main` ← Head: `chore/ministral-purge`
- Título: `chore: Ministral product purge (mirror visionpsy2 PR #3)`
- Descrição: Referenciar este plano + visionpsy2 PR #3
- Reviewers: @Sco-a (dono)

### 9.4 Aguardar CI Verde

- Monitorar GitHub Actions: `build-linux.yml`, `build-uwp.yml`, `sanitizers.yml`, `codeql.yml`
- Se falhar: corrigir no worktree, commit `--amend` ou novo commit, force push

### 9.5 Merge e Limpeza Worktree

```bash
# Após CI verde + aprovação: merge (squash ou merge commit)
# Deletar branch remoto
git push origin --delete chore/ministral-purge

# Remover worktree da sessão (do repo principal)
cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci && git worktree remove /home/sco/Code/worktrees/ministral-cleanup
```

---

## Fase 10: Validação no Console (Pós-Merge)

### 10.1 Deploy no Xbox One S

```bash
# Na máquina de build/deploy (GitHub Actions artifacts)
# Baixar MSIX do build-uwp.yml artifacts (xllama-appx ou xllama-appx-store)
# Instalar via Device Portal em 192.168.0.104
# Credenciais: ~/.config/xllama/xbox-env (XBOX_IP, XBOX_USER, XBOX_PASS)
```

### 10.2 Executar Console Validation Runbook (P1-P5 C5)

```bash
# Seguir docs/console-validation-runbook.md (reescrito para Ministral)
# P1: Vision/mmproj bundled MSIX
# P2: Manifest merge Device Portal
# P3: LAN API endpoints (incl. embeddings 404)
# P4: Settings persistência + KV-reuse logs
# P5: Selftest 61/61 (gate final)
scripts/validate-console.sh
```

### 10.3 Benchmarks Ministral (Pós-Validação)

```bash
# Rodar scripts/bench-xbox-gguf.sh com Ministral
# Gerar bench/results/ novo
# Atualizar bench/benchmark-summary.json e docs/benchmarks.md via generate-benchmark-summary.py
```

---

## Testes Opt-in — Decisão Necessária (C4 Gap 5)

> **Adicionar ao `33-DECISOES-DO-DONO.md` se não decidido:**

| Opção | Descrição                                                                       | Recomendação                                          |
| ----- | ------------------------------------------------------------------------------- | ----------------------------------------------------- |
| A     | Baixar Ministral (~2 GB) no CI para testes opt-in                               | Lento, caro                                           |
| B     | Criar fixture GGUF mínima sintética para testes                                 | Trabalho extra, mas rápido no CI                      |
| C     | Desabilitar opt-in no CI (`-DXLLAMA_TEST_MODEL=OFF`), só rodar local no console | **Recomendada** — CI verde, validação real no console |

---

## Cronograma Estimado

| Fase                                  | Tempo Estimado | Dependências                              |
| ------------------------------------- | -------------- | ----------------------------------------- |
| 1: Preparação                         | 15 min         | Decisões confirmadas                      |
| 2+4: Catálogo + CI (atômico)          | 30 min         | —                                         |
| 3: Documentação                       | 45 min         | Fase 2                                    |
| 5: UWP                                | 20 min         | Fase 2                                    |
| 7: Testes (ANTES core headers)        | 45 min         | Fase 2, 4                                 |
| 6: Core (8 features, consumers first) | 60 min         | Fase 7                                    |
| 8: Diretório Local                    | 15 min         | PR merged                                 |
| 9: PR + CI                            | 30-60 min      | Fases 2-7                                 |
| 10: Console Validation                | 30 min         | Merge + deploy                            |
| **TOTAL**                             | **~4-5 horas** | Sequencial com paralelismo Fase 7 antes 6 |

---

## Rollback Plan

Se CI falhar ou console validation falhar:

1. `git revert` commits problemáticos no branch
2. Force push branch atualizado
3. CI re-roda
4. Se irreversível: `git checkout main` e recomeçar do worktree limpo (`origin/main` preservado)

---

## Referências

- Visionpsy2 PR #3: https://github.com/Sco-a/visionpsy2-xbox/pull/3
- Repo alvo: https://github.com/Sco-a/ministral-xbox
- Worktree da sessão: `/home/sco/Code/worktrees/ministral-cleanup`
- Relatórios B1-B7: `Plano/Agentes/Ministral-Purge/20-RELATORIOS/`
- Críticas C1-C6: `Plano/Agentes/Ministral-Purge/40-CRITICA/`
- Inventário consolidado: `30-PLANO/31-INVENTARIO.md`
- Contradições: `30-PLANO/32-CONTRADICOES.md`
- Decisões do dono: `30-PLANO/33-DECISOES-DO-DONO.md`
- Riscos: `30-PLANO/34-RISCOS.md`
