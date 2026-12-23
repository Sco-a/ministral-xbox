# Inventário Consolidado — Ministral-Purge

> Fonte: relatórios B1-B7 + notas dos agentes. Consolidado pela orquestradora.

---

## 1. Catálogo de Modelos (B1)

### models.tsv — FINAL (3 linhas + cabeçalho)

| #   | ID                                          | Status       | Arquivo                                   | RAM  | Descrição                                             |
| --- | ------------------------------------------- | ------------ | ----------------------------------------- | ---- | ----------------------------------------------------- |
| 1   | `ministral-3-3b-reasoning-2512-q4km`        | validated    | Ministral-3-3B-Reasoning-2512-Q4_K_M.gguf | 3 GB | Ministral 3 3B Reasoning 2512 (Q4_K_M · GGUF · D3D12) |
| 2   | `ministral-3-3b-reasoning-2512-q4km.mmproj` | validated    | mmproj-Q8_0.gguf                          | 2 GB | mmproj para visão do modelo Reasoning                 |
| 3   | `ministral-3-3b-instruct-2512-q4km`         | experimental | Ministral-3-3B-Instruct-2512-Q4_K_M.gguf  | 3 GB | Ministral 3 3B Instruct 2512 (Q4_K_M · GGUF · D3D12)  |

**REMOVIDOS (18 entradas):** qwen35-0.8b, gemma3-270m, gemma4-e2b, lfm25-230m, lfm25-350m, lfm25-1.2b-instruct, lfm2-2.6b, llama32-3b, qwen25-coder-0.5b, qwen25-coder-1.5b, phi4-mini, qwen3-1.7b, lfm25-1.2b-thinking, embed-bge-m3, embed-nomic-v2-moe, lfm25-8b-a1b, smolvlm-256m, smolvlm-256m.mmproj

### uwp/models/manifest.json — FINAL (1 entrada + estrutura)

```json
{
  "_comment": "...",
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
```

**REMOVIDAS (20 entradas):** smollm2-360m-cpu-int4, smollm2-360m-dml-fp16-v2, smollm2-1.7b-cpu-int4, qwen35-0.8b, gemma3-270m, gemma4-e2b, lfm25-230m, lfm25-350m, lfm25-1.2b-instruct, lfm2-2.6b, llama32-3b, qwen25-coder-0.5b, qwen25-coder-1.5b, phi4-mini, qwen3-1.7b, lfm25-1.2b-thinking, embed-bge-m3, embed-nomic-v2-moe, sd-turbo-fp16, lfm25-8b-a1b

**NOTA:** O modelo `ministral-3-3b-reasoning-2512-q4km` NÃO está no manifest.json — baixa-se apenas via `models.tsv` (comportamento esperado: sidecar mmproj vem junto). O manifest é para modelos completos ORT/gguf com todos os arquivos.

---

## 2. Documentação (B2)

### REMOVER (3 pastas + 15 arquivos = 18 entradas)

| Tipo                        | Caminhos                                                                                                                                                    |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Pastas inteiras (recursivo) | `docs/audit/`, `docs/research/`, `docs/superpowers/`                                                                                                        |
| Releases legadas            | `docs/releases/v1.7.0.md`, `v1.8.0.md`, `v1.8.1.md`, `v1.9.0.md`                                                                                            |
| Phase*                      | `docs/phase1-runbook.md`, `phase7-hypotheses.md`, `phase15-re-opt.md`, `phase16-model-scouting.md`                                                          |
| Legados single-file         | `docs/technical-report.md`, `ssd-inference-assessment.md`, `floppylm.md`, `shape-gate-plan.md`, `all-gpu-inference.md`, `gguf-gpu-decode.md`, `upstream.md` |

### REESCREVER (9 arquivos)

| Arquivo                              | Modelo (visionpsy2 PR #3)           |
| ------------------------------------ | ----------------------------------- |
| `README.md`                          | Produto Ministral only              |
| `AGENTS.md`                          | Agente/CCI Ministral only           |
| `ROADMAP.md`                         | Roadmap Ministral only              |
| `CHANGELOG.md`                       | Changelog Ministral only            |
| `docs/README.md`                     | Índice docs Ministral only          |
| `docs/model-matrix.md`               | Matriz só Ministral (2 variantes)   |
| `docs/model-selection.md`            | Seleção só Ministral                |
| `docs/console-validation-runbook.md` | Runbook validação console Ministral |
| `bench/README.md`                    | Metodologia bench Ministral only    |

### MANTER (5 pastas + 19 arquivos = 24 entradas)

| Tipo             | Caminhos                                                                                                                                                                                                                                                                                                                                                                                                        |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Pastas genéricas | `docs/adr/`, `docs/assets/`, `docs/screenshots/`, `docs/sdk/`, `docs/releases/` (parcial: v1.10.0, v1.11.0)                                                                                                                                                                                                                                                                                                     |
| Arquivos infra   | `api-endpoint.md`, `architecture.md`, `before-you-sideload.md`, `benchmarks.md`, `benchmarks-charts.html`, `community-forks.md`, `crossbuild-console.md`, `design-decisions.md`, `device-portal.md`, `install-release.md`, `positioning.md` (revisar texto), `privacy.md`, `recommended-config.md`, `release-readiness.md`, `reuse-in-a-game.md`, `using-the-app.md`, `uwp-constraints.md`, `windows-dev-vm.md` |

---

## 3. CI / Workflows (B3)

### REMOVER (1 workflow)

- `.github/workflows/release-research.yml` — workflow inteiro para research channel

### ADAPTAR (2 workflows — indireto)

| Workflow          | Ação                                                                                                                                                                              |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `build-linux.yml` | Adaptação real no `check-coherence.py` (linha 200). Também roda `build-research-package.py --check` e testes research (linhas 148-149, 184-185) — precisa limpeza dos testes (B6) |
| `build-uwp.yml`   | Job `store` assina manifest.json; após B1 limpar manifest, próximo dispatch `store_sku=true` assina automaticamente. **Sem edição no YAML**                                       |

### MANTER (3 workflows)

- `sanitizers.yml`, `codeql.yml`, `build-linux.yml` (estrutura)

### `check-coherence.py` — ADAPTAÇÃO OBRIGATÓRIA

**Remover:**

- `expect_hosted` (linhas 97-101) — models-v1 não usado
- Validação DML allowlist `smollm2-360m-dml-fp16-v2` (linhas 204-207)
- Tamanhos legados `lfm25-350m`, `lfm25-1.2b-instruct`, `qwen35-0.8b` (linhas 828-831)
- `expect_h9` legados (linhas 858-869) — esvaziar

**Manter:** validações de API, version, pins, bridge sources, autopilot, console gates, AGENTS.md map, benchmark summary, model-matrix, stale sizes, evidence, links, CI gates

**Decisão pendente:** `routing_policy.h` DML allowlist (linhas 305-306, 316) — remover ou esvaziar (produto é GGUF D3D12)

---

## 4. Código UWP (B4)

### BLOQUEANTES (hardcoded em código executável)

| Arquivo                    | Linha | Código                                 | Ação                                                        |
| -------------------------- | ----- | -------------------------------------- | ----------------------------------------------------------- |
| `uwp/api-server.cpp`       | 2721  | `model == "embed-bge-m3"`              | Remover; validação via manifest `role == "embedding"`       |
| `uwp/inference-bridge.cpp` | 373   | `model_name = "smollm2-360m-cpu-int4"` | Trocar para `ministral-3-3b-reasoning-2512-q4km` ou abortar |

### OK (já dinâmicos / já Ministral)

- `model-downloader.cpp` fallback built-in: já Ministral ✓
- Model picker (`mainpage-model.cpp`/`settings.cpp`): 100% dinâmico ✓
- Chat template: `chat_format_for()` dinâmico, template Mistral oficial ✓
- Vision/mmproj: manifest-driven ✓

### ATENÇÃO (decisões do dono)

1. **System prompt default PT-BR** (`chat_prompt.h:16,21-31`) — template oficial OK, mas system prompt injetado é PT-BR. Contexto §9: "oficial em inglês". Confirmar mudança.
2. **mmproj Q8_0 vs F16** — artefato real é Q8_0 (448 MB). Contexto menciona F16. Confirmar se intencional.

---

## 5. Diretório Local ~/Code/Projetos/XboxQwen35/ (B5)

### AÇÕES OBRIGATÓRIAS

| Ação                                         | Comando/Detalhes                                                                                                                                                                                                                                            |
| -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Apagar 12 branches remotos stale             | `git push origin --delete bisect-48a86ed chore/product-cleanup debug/norm-weight-path debug/selftest-baseline feat/ones-gpu-vision-cols2 fix/getrows-kv-hang perf/fa-v2 perf/fa-v3 perf/gpu-decode-prefill perf/mmv-persist perf/mmv-rows8 perf/port-stack` |
| Apagar 3 branches locais extras              | `xllama-agy-ministral`: `cleanup/ministral-purge`; `xllama-ci`: `cleanup/ministral-purge`, `agy/ministral-gpu`                                                                                                                                              |
| Apagar 6 .msix + 2 .cer na raiz              | `rm -f up-cat2.msix up-repack.msix xllama_1.11.0.2203_x64.msix xllama_1.11.1.0_dd3.msix xllama_1.11.1.0_x64.msix xllama_1.11.1.0_z45.msix xllama-dev.cer xllama-test.cer`                                                                                   |
| (Opcional) `git pull` em `xllama-ci`         | 10 commits atrás de `origin/main`                                                                                                                                                                                                                           |
| (Opcional) Limpar `xllama-ci/build/` (645MB) | Reduz de ~1.16GB para ~515MB                                                                                                                                                                                                                                |

### ESTADO FINAL ESPERADO

- `xllama-agy-ministral/`: 2 branches (`agy/ministral-gpu`, `main`)
- `xllama-ci/`: 1 branch (`main`)
- Remote `origin`: 1 branch (`main`)
- Worktrees: 3 (2 checkouts + sessão atual)
- Raiz: sem `.msix`, `.cer`, `crash.dmp`, `ci-artifact*`
- Tamanho: ~1.16GB (ou ~515MB sem `build/`)

---

## 6. Testes e Bench (B6)

### REMOVER (17 arquivos de teste)

`test_moe_streaming.cpp`, `test_moe_resident_operator.cpp`, `test_moe_expert_cache.cpp`, `test_verify_moe_parity.py`, `test_make_moe_fixture.py`, `test_catalog_licenses.py`, `test_paired_bench_summary.py`, `test_phase16_coding.py`, `test_eval_standard.py`, `test_stability_attribution.cpp`, `test_manifest_merge.cpp`, `test_debug_dashboard.cpp`, `test_app_settings.cpp`, `test_model_provision.cpp` (casos legados), `test_routing_policy.cpp` (modelos hardcoded), `bench/README.md`, `bench/benchmark-summary.json`

### ADAPTAR (12 arquivos)

`test_models_tsv.py`, `test_chat_prompt.cpp`, `test_reasoning_control.cpp`, `test_tool_proposal.cpp`, `test_routing_policy.cpp`, `test_app_settings.cpp`, `test_debug_dashboard.cpp`, `test_model_provision.cpp` (casos genéricos), `test_manifest_merge.cpp` (IDs genéricos), `scripts/check-coherence.py`, `bench/README.md` (reescrita total), `bench/benchmark-summary.json` (só Ministral)

### MANTER (57+ testes genéricos)

Núcleo, sessão/KV, decoding, API/política, embeddings, GPU/D3D12, admissão/progresso, selftest, streaming, prefix snapshot, context shift, autopilot, eval padrão, misc

### bench/ — REESCRITA

- `bench/README.md`: reescrita completa (modelo visionpsy2)
- `bench/benchmark-summary.json`: só Ministral
- `bench/results/`: limpar 100+ arquivos legados, manter apenas receipts Ministral + d3d12 selftest

---

## 7. Gaps Críticos (B7 — Revisor Crítico)

> **VEREDITO B7: NÃO ESTÁ PRONTO PARA PLANO** — faltam features inteiras não cobertas pela sementeira B1-B6.

### FEATURES INTEIRAS PARA REMOVER (fora de B1-B6)

| Feature                             | Evidências principais                                                                                                                                                                                                                 | Arquivos/pastas afetados                                                       |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| **Diffusion (SD-Turbo)**            | `include/xllama/diffusion/*.h`, `uwp/MainPage.h`, `demo/*.json`, `scripts/measure-diffusion-coexistence.sh`                                                                                                                           | `include/xllama/diffusion/`, UWP integration, demo scripts                     |
| **ORT GenAI / DirectML**            | `include/xllama/routing_policy.h`, `uwp/model-downloader.h`, `uwp/inference-bridge.h`, `uwp/api_discovery.h`, `uwp/api_pull_policy.h`                                                                                                 | Backend inteiro em routing_policy, session, model-downloader, inference-bridge |
| **Embeddings**                      | `include/xllama/embedding.h`, `include/xllama/api_discovery.h`, models.tsv, manifest.json, `scripts/validate-embedding.py`, `tests/test_embedding.cpp`                                                                                | API endpoints, catálogo, validação                                             |
| **MoE Streaming**                   | `include/xllama/moe_streaming.h`, `src/bridge/moe_streaming.cpp`, `scripts/*moe*`, `tests/test_moe_*.cpp`                                                                                                                             | Streaming MoE completo                                                         |
| **Speculative Decoding**            | `include/xllama/speculative.h`, `src/bridge/decode_loop.h`, `tests/test_speculative.cpp`, `scripts/bench-spec-*.sh`                                                                                                                   | Decoding especulativo                                                          |
| **LoRA Adapters**                   | `include/xllama/session.h`, `inference_params.h`, `session_spec.h`, `llama_raii.h`, `uwp/model-downloader.h`                                                                                                                          | LoRA em session, inference params, model-downloader                            |
| **Distributed Inference / SSD MoE** | `src/bridge/model-distributed-inference.py`, `docs/superpowers/`, `tests/test_distributed_inference_model.py`                                                                                                                         | Pesquisa distribuída                                                           |
| **Research Channel**                | `paper/`, `.zenodo.json`, `CITATION.cff`, `scripts/build-research-package.py`, `release-research.py`, `zenodo-deposit.py`, `.github/workflows/release-research.yml`, `tests/test_research_package.py`, `tests/test_release_bundle.py` | Canal de pesquisa completo                                                     |

### LIMPEZAS ADICIONAIS (B7)

| Item                                                    | Ação                                                                         |
| ------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `patches/0007-lfm2-undeclared-tool-calls-in-auto.patch` | Revisar — específico LFM2                                                    |
| `patches/0008-mtmd-embed-dedup.patch`                   | Revisar — menciona SmolVLM/LFM2                                              |
| `LICENSES/`                                             | Limpar — tem licenças SmolLM2, Qwen3.5, SD-Turbo                             |
| `demo/`                                                 | Reescrever — scripts usam modelos legados + diffusion                        |
| `tools/embed-web.py`, `tools/pithos-bench.py`           | Verificar referências legadas                                                |
| `shaders/pithos/`                                       | Verificar kernels Ministral-only                                             |
| `functions model_is_*` em `chat_prompt.h/.cpp`          | Remover/adaptar só para Ministral (qwen35, gemma4, olmoe, smolvlm, thinking) |
| `routing_policy.h`                                      | Remover role embedding, DML allowlist, KV-reuse gate por modelo              |
| `api_discovery.h`, `api_pull_policy.h`                  | Remover embedding, pull API legada                                           |
| `check-coherence.py`                                    | Hardcoded modelos legados, valida diffusion                                  |
| `build-linux.yml`                                       | Roda testes MoE, research, distributed, pithos parity                        |
| `bench/README.md`                                       | Documenta ORT/DML, probes multi-modelo, XAB                                  |
| `docs/api-endpoint.md`                                  | Documenta embeddings, diffusion, pull, reasoning                             |
| `docs/uwp-constraints.md`                               | Seções DML/ORT/GPU routing                                                   |

### CONTRADIÇÕES DOC vs CÓDIGO (B7)

| Documento          | Afirmação                                               | Realidade                                                                      |
| ------------------ | ------------------------------------------------------- | ------------------------------------------------------------------------------ |
| `AGENTS.md:16-19`  | "ORT/DML lane was removed"                              | **FALSO** — ORT GenAI ativo em routing_policy, session, model-downloader, etc. |
| `AGENTS.md:218`    | `diffusion/` = "disabled in this fork"                  | **ENGANOSO** — diffusion ATIVO (request.h, residency.h, UWP, demo)             |
| `README.md:7-11`   | "one backend (llama.cpp on D3D12)"                      | Parcial — omite embeddings, diffusion, ORT paths que compilam                  |
| `ROADMAP.md:59-68` | Prioridade 4: "Catalogue and platform exploration", MoE | **Contradiz** objetivo "Ministral only"                                        |
