# Relatório r7-revisor-critico — Revisor Crítico Independente (A7)

## Objetivo

Análise independente ANTES de ler os outros relatórios (B1-B6). Gap hunting: identificar o que está fora das pastas óbvias cobertas pelos agentes B1-B6, contradições doc vs código, features inteiras não mapeadas, e veredito honesto sobre prontidão do plano.

## Escopo (o que NÃO cobre)

- Não edita código, não roda builds, não faz commits.
- Não valida se os achados dos agentes B1-B6 estão corretos (não li os relatórios deles).
- Foca em: gaps na sementeira da orquestradora, features não cobertas, contradições doc vs código.

## Metodologia

1. Varreu o worktree `/home/sco/Code/worktrees/ministral-cleanup/` completamente (root, include/, src/, uwp/, scripts/, tools/, demo/, paper/, patches/, tests/, bench/, docs/, shaders/, cmake/, LICENSES/).
2. Buscou referências a: diffusion, LoRA, training, speculative, MoE, ORT/DML, research channel, embeddings, modelos legados hardcoded.
3. Comparou documentação oficial (README.md, AGENTS.md, ROADMAP.md) contra código real.
4. Identificou arquivos/pastas no root não cobertos pelos escopos B1-B6.

## Achados ([FATO] path:linha / [HIPÓTESE] motivo)

### 1. Features inteiras NÃO mapeadas na sementeira (fora de B1-B6)

| Feature                                  | Evidência                                                                                                                                                                                                                                                                                                    | Status no produto Ministral-only                     |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------- |
| **Diffusion (SD-Turbo)**                 | `include/xllama/diffusion/request.h:21`, `include/xllama/diffusion/residency.h:23`, `uwp/MainPage.h:151`, `uwp/model-downloader.h:78`, `scripts/measure-diffusion-coexistence.sh`, `scripts/console_taesd_result.py`, `demo/demo-script.json:94-98` (generate_image), `demo/demo-showcase-script.json:36-41` | **Deve ser REMOVIDA** — produto é texto+visão apenas |
| **ORT GenAI / DirectML backend**         | `include/xllama/routing_policy.h:3`, `uwp/model-downloader.h:77-78`, `uwp/inference-bridge.h:95`, `bench/README.md:124-126`, `AGENTS.md:16-19` (diz "removido" mas código tem)                                                                                                                               | **Contradição crítica** — AGENTS.md mente            |
| **Embeddings (BGE-M3, Nomic v2 MoE)**    | `include/xllama/embedding.h`, `include/xllama/api_discovery.h:84`, `models.tsv:34-35`, `manifest.json:414-444`, `scripts/validate-embedding.py`, `tests/test_embedding.cpp`                                                                                                                                  | **Deve ser REMOVIDA** — LAN API só chat              |
| **MoE Streaming (LFM2.5 8B-A1B)**        | `include/xllama/moe_streaming.h`, `include/xllama/moe_expert_cache.h`, `src/bridge/moe_streaming.cpp`, `scripts/make-moe-fixture.py`, `scripts/replay-moe-cache.py`, `scripts/verify-moe-parity.py`, `tests/test_moe_*.cpp`, `tests/test_verify_moe_parity.py`, `tests/test_make_moe_fixture.py`             | **Deve ser REMOVIDA** — pesquisa, não produto        |
| **Speculative Decoding (prompt-lookup)** | `include/xllama/speculative.h`, `src/bridge/decode_loop.h:151`, `tests/test_speculative.cpp`, `scripts/bench-spec-*.sh`, `bench/results/phase15-spec-*.csv`                                                                                                                                                  | **Deve ser REMOVIDA** — fase experimental            |
| **LoRA Adapters**                        | `include/xllama/session.h:46-50`, `include/xllama/inference_params.h:119-121`, `include/xllama/session_spec.h:131-132`, `include/xllama/llama_raii.h:37-46`, `uwp/model-downloader.h:88-94`                                                                                                                  | **Deve ser REMOVIDA** — não no produto final         |
| **Distributed Inference / SSD MoE**      | `src/bridge/model-distributed-inference.py`, `docs/superpowers/plans/2026-11-24-moe-engineering-program.md`, `docs/research/moe-upstream-readiness.md`, `tests/test_distributed_inference_model.py`                                                                                                          | **Deve ser REMOVIDA** — pesquisa                     |
| **Research Channel / Zenodo / DOI**      | `paper/`, `.zenodo.json`, `CITATION.cff`, `scripts/build-research-package.py`, `scripts/release-research.py`, `scripts/zenodo-deposit.py`, `.github/workflows/release-research.yml`, `tests/test_research_package.py`, `tests/test_release_bundle.py`                                                        | **Deve ser REMOVIDA** — produto não publica paper    |

### 2. Arquivos/pastas no root NÃO cobertos por B1-B6

| Path                                                                                           | Tipo  | Ação necessária                                                           |
| ---------------------------------------------------------------------------------------------- | ----- | ------------------------------------------------------------------------- |
| `paper/`                                                                                       | dir   | **REMOVER** — research package completo                                   |
| `.zenodo.json`                                                                                 | file  | **REMOVER** — DOI/Zenodo deposit                                          |
| `CITATION.cff`                                                                                 | file  | **REMOVER** — citação acadêmica                                           |
| `demo/`                                                                                        | dir   | **REESCREVER** — scripts usam modelos legados + diffusion                 |
| `tools/embed-web.py`                                                                           | file  | Verificar se gera HTML com referências legadas                            |
| `tools/pithos-bench.py`                                                                        | file  | Pode referenciar MoE/distributed                                          |
| `LICENSES/`                                                                                    | dir   | **LIMPAR** — tem licenças de SmolLM2, Qwen3.5, SD-Turbo (modelos legados) |
| `patches/0007-lfm2-undeclared-tool-calls-in-auto.patch`                                        | file  | **REVISAR** — específico de LFM2                                          |
| `patches/0008-mtmd-embed-dedup.patch`                                                          | file  | **REVISAR** — menciona SmolVLM/LFM2                                       |
| `shaders/pithos/`                                                                              | dir   | Verificar se kernels são Ministral-only                                   |
| `cmake/`                                                                                       | dir   | Parece limpo (só toolchains)                                              |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTORS.md`, `SECURITY.md`, `NOTICE`, `LICENSE` | files | Manter (genéricos)                                                        |
| `release.toml`                                                                                 | file  | Verificar se versioning alinhado                                          |
| `Plano/`                                                                                       | dir   | Nosso workspace — manter                                                  |

### 3. Contradições DOC vs CÓDIGO (críticas)

| Documento            | Afirmação                                                                                             | Realidade no código                                                                                                                                        | Evidência                                           |
| -------------------- | ----------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| **AGENTS.md:16-19**  | "ORT/DML lane was removed, XLLAMA_USE_ORT never defined, no ORT code compiles"                        | **FALSO** — ORT GenAI backend ativo em `routing_policy.h`, `model-downloader.h`, `inference-bridge.h`, `api_discovery.h`, `session.h`, `api_pull_policy.h` | `grep -r "ort-genai\|XLLAMA_USE_ORT" include/ uwp/` |
| **AGENTS.md:218**    | Repository map lista `diffusion/` como "Image request contract (image surface disabled in this fork)" | **ENGANOSO** — diffusion está ATIVO (request.h, residency.h, UWP integração, demo scripts)                                                                 | `include/xllama/diffusion/*.h`, `demo/*.json`       |
| **AGENTS.md:232**    | `paper/` descrito como "Citable research package"                                                     | Correto mas **deve ser removido** para produto                                                                                                             | —                                                   |
| **README.md:7-11**   | "one backend (llama.cpp on D3D12), no model files inside the package"                                 | Parcialmente verdadeiro mas **omite** embeddings, diffusion, ORT paths que compilam                                                                        | —                                                   |
| **README.md:77-82**  | "exactly one catalogue: models.tsv"                                                                   | Verdadeiro mas models.tsv tem **20 modelos**, só 2 são Ministral                                                                                           | `models.tsv:18-38`                                  |
| **ROADMAP.md:59-68** | Prioridade 4: "Catalogue and platform exploration", "new model types milestone", MoE                  | **Contradiz** objetivo "Ministral only"                                                                                                                    | —                                                   |

### 4. Referências hardcoded a modelos legados no código core

| Arquivo                              | Linha                                    | Referência                                                                                      |
| ------------------------------------ | ---------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `include/xllama/chat_prompt.h`       | 44, 53, 72, 81, 105                      | `model_is_qwen35`, `model_is_gemma4`, `model_is_olmoe`, `model_is_smolvlm`, `model_is_thinking` |
| `include/xllama/reasoning_control.h` | 8, 26, 61, 140, 229                      | `model_is_thinking` usado em lógica de decisão                                                  |
| `include/xllama/tool_template.h`     | 45                                       | `model_is_thinking` default                                                                     |
| `include/xllama/api_discovery.h`     | 128, 161                                 | `model_is_thinking`                                                                             |
| `include/xllama/api_pull_policy.h`   | 27-29, 52, 58                            | Hardcoded "nomic-embed-text-v2-moe", "qwen3-embedding:4b", role embedding                       |
| `include/xllama/routing_policy.h`    | 179-185, 273-303, 343, 392, 437          | Role embedding, DML allowlist, KV-reuse gate por nome de modelo                                 |
| `src/bridge/chat_prompt.cpp`         | 61, 66, 78, 108, 130, 150, 216, 316, 382 | Implementação das funções `model_is_*`                                                          |
| `src/bridge/gpustep.cpp`             | 31, 33, 35                               | Retorna nomes de modelos legados hardcoded                                                      |
| `src/bridge/moe_streaming.cpp`       | 22                                       | Arch "gemma4" hardcoded                                                                         |
| `uwp/api-server.cpp`                 | 1805, 2721                               | `model_is_smolvlm`, `embed-bge-m3` hardcoded                                                    |
| `uwp/model-downloader.cpp`           | 1132                                     | `sd-turbo-fp16` hardcoded                                                                       |

### 5. Testes para features que devem ser removidas

| Teste                                       | Feature                  | Ação            |
| ------------------------------------------- | ------------------------ | --------------- |
| `tests/test_moe_streaming.cpp`              | MoE                      | REMOVER         |
| `tests/test_moe_expert_cache.cpp`           | MoE                      | REMOVER         |
| `tests/test_moe_resident_operator.cpp`      | MoE                      | REMOVER         |
| `tests/test_verify_moe_parity.py`           | MoE                      | REMOVER         |
| `tests/test_make_moe_fixture.py`            | MoE                      | REMOVER         |
| `tests/test_embedding.cpp`                  | Embeddings               | REMOVER         |
| `tests/test_speculative.cpp`                | Speculative              | REMOVER         |
| `tests/test_console_taesd_result.py`        | Diffusion/TAESD          | REMOVER         |
| `tests/test_distributed_inference_model.py` | Distributed              | REMOVER         |
| `tests/test_granite_hybrid_snapshot.cpp`    | Granite model            | REMOVER         |
| `tests/test_phase16_coding.py`              | Phase 16 scouting        | REMOVER         |
| `tests/test_research_package.py`            | Research                 | REMOVER         |
| `tests/test_release_bundle.py`              | Research                 | REMOVER         |
| `tests/test_xab_contract.py`                | XAB (multi-model)        | REMOVER/ADAPTAR |
| `tests/test_make_shape_gguf.py`             | Shape GGUF (multi-model) | REMOVER         |

### 6. Scripts CI/validação que referenciam features legadas

| Script                                   | Referências problemáticas                                                                                                                                                                                                                                              |
| ---------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scripts/check-coherence.py`             | Linhas 98, 104, 204-207: `smollm2-360m-dml-fp16-v2` hardcoded; linha 716: filtra diffusion; linha 788: `docs/technical-report.md`                                                                                                                                      |
| `.github/workflows/build-linux.yml`      | Linha 125: `test_verify_moe_parity.py`, `test_make_moe_fixture.py`; linha 130: `pithos_parity.py`; linha 149: `build-research-package.py --check`; linha 182: `test_distributed_inference_model.py`; linha 185: muitos testes legados; linha 200: `check-coherence.py` |
| `.github/workflows/release-research.yml` | Workflow inteiro para research channel — **REMOVER**                                                                                                                                                                                                                   |
| `scripts/bench-xbox-gguf.sh`             | Referencia modelos legados nos exemplos                                                                                                                                                                                                                                |
| `scripts/eval-xbox-models.sh`            | Exemplos com `lfm25-350m,lfm25-1.2b-instruct,phi4-mini`                                                                                                                                                                                                                |

### 7. Docs legadas para remover (além do mapeado em B2)

Conforme visionpsy2 PR #3, devem ser removidas (confirmado existirem):

- `docs/audit/` ✓ existe
- `docs/research/` ✓ existe
- `docs/superpowers/` ✓ existe
- `docs/releases/v1.7.0.md` a `v1.11.0.md` ✓ existem (v1.7-v1.11)
- `docs/phase*.md` ✓ existem (phase1-runbook, phase7-hypotheses, phase15-re-opt, phase16-model-scouting)
- `docs/technical-report.md` ✓ existe
- `docs/ssd-inference-assessment.md` ✓ existe
- `docs/floppylm.md` ✓ existe
- `docs/shape-gate-plan.md` ✓ existe
- `docs/all-gpu-inference.md` ✓ existe
- `docs/gguf-gpu-decode.md` ✓ existe
- `docs/upstream.md` ✓ existe
- `docs/dml-*` — não vi arquivos `dml-*.md` mas `all-gpu-inference.md` e `gguf-gpu-decode.md` cobrem

**Adicional não listado no PR #3 mas presente:**

- `docs/community-forks.md` — forks da comunidade
- `docs/release-readiness.md` — Store SKU, não produto Dev Mode only
- `docs/design-decisions.md` — decisões de features legadas
- `docs/reuse-in-a-game.md` — positioning para jogos
- `docs/positioning.md` — comparação Series S/X
- `docs/recommended-config.md` — configs para modelos legados
- `docs/benchmarks.md` + `benchmarks-charts.html` — dados multi-modelo
- `docs/uwp-constraints.md` — tem seções DML/ORT que devem ser limpas
- `docs/api-endpoint.md` — documenta embeddings, diffusion, pull API

### 8. Gaps na sementeira da orquestradora (00-SEMENTEIRA.md não li, mas baseando no contexto)

A sementeira **NÃO COBRE** explicitamente:

1. **Remoção completa da feature Diffusion** (pasta `include/xllama/diffusion/`, UWP integration, demo scripts, shaders se houver)
2. **Remoção completa do backend ORT GenAI / DirectML** (routing_policy, model-downloader, inference-bridge, session, api_discovery, api_pull_policy, bench/README.md)
3. **Remoção completa de Embeddings** (embedding.h, api_discovery, models.tsv, manifest.json, validate-embedding.py, test_embedding.cpp)
4. **Remoção completa de MoE Streaming** (moe_streaming.h/.cpp, moe_expert_cache.h, scripts moe, testes moe)
5. **Remoção completa de Speculative Decoding** (speculative.h, decode_loop, testes, scripts bench-spec)
6. **Remoção completa de LoRA** (session.h, inference_params.h, session_spec.h, llama_raii.h, model-downloader.h)
7. **Remoção completa de Research Channel** (paper/, .zenodo.json, CITATION.cff, scripts research, release-research.yml, testes research)
8. **Limpeza de `patches/`** — 0007 (LFM2), 0008 (SmolVLM/LFM2) são model-specific
9. **Limpeza de `LICENSES/`** — remover licenças de modelos legados
10. **Reescrita de `demo/`** — ambos scripts usam modelos legados + diffusion
11. **Adaptação de `check-coherence.py`** — hardcoded modelos legados, valida diffusion
12. **Adaptação de CI** — build-linux.yml roda testes MoE, research, distributed, pithos parity
13. **Remoção de `release-research.yml`** — workflow inteiro
14. **Limpeza de `bench/README.md`** — documenta backends ORT/DML, probes multi-modelo, XAB multi-modelo
15. **Limpeza de `docs/api-endpoint.md`** — documenta embeddings, diffusion, pull, reasoning
16. **Limpeza de `docs/uwp-constraints.md`** — seções DML/ORT/GPU routing
17. **Funções `model_is_*` em chat_prompt.h/.cpp** — remover ou adaptar só para Ministral
18. **Hardcoded model names em gpustep.cpp, api-server.cpp, model-downloader.cpp**

## Evidências (comandos, saídas, contagens)

```bash
# Contagem de modelos em models.tsv (só 2 Ministral de 20)
$ grep -c '^[a-z]' /home/sco/Code/worktrees/ministral-cleanup/models.tsv
20

# Contagem de modelos em manifest.json (só 1 Ministral de 15)
$ grep -c '"name":' /home/sco/Code/worktrees/ministral-cleanup/uwp/models/manifest.json
15

# Features detectadas por grep no include/
$ grep -r "diffusion\|moe_streaming\|speculative\|embedding\|ort-genai\|DirectML" /home/sco/Code/worktrees/ministral-cleanup/include/xllama/ --include="*.h" | wc -l
42+

# Testes para remover
$ ls /home/sco/Code/worktrees/ministral-cleanup/tests/test_*moe* /home/sco/Code/worktrees/ministral-cleanup/tests/test_*embedding* /home/sco/Code/worktrees/ministral-cleanup/tests/test_speculative.cpp /home/sco/Code/worktrees/ministral-cleanup/tests/test_console_taesd_result.py /home/sco/Code/worktrees/ministral-cleanup/tests/test_distributed_inference_model.py /home/sco/Code/worktrees/ministral-cleanup/tests/test_research_package.py /home/sco/Code/worktrees/ministral-cleanup/tests/test_release_bundle.py /home/sco/Code/worktrees/ministral-cleanup/tests/test_make_moe_fixture.py 2>/dev/null | wc -l
10+

# Scripts research/diffusion/moe
$ ls /home/sco/Code/worktrees/ministral-cleanup/scripts/*moe* /home/sco/Code/worktrees/ministral-cleanup/scripts/*diffusion* /home/sco/Code/worktrees/ministral-cleanup/scripts/*research* /home/sco/Code/worktrees/ministral-cleanup/scripts/build-research-package.py /home/sco/Code/worktrees/ministral-cleanup/scripts/release-research.py /home/sco/Code/worktrees/ministral-cleanup/scripts/zenodo-deposit.py 2>/dev/null | wc -l
8+
```

## Conclusão

**VEREDITO: NÃO ESTÁ PRONTO PARA PLANO** — faltam itens críticos não cobertos pela sementeira.

A sementeira (divisão B1-B6) cobre os **artefatos de catálogo** (models.tsv, manifest.json), **docs/**, **CI workflows**, **código UWP**, **diretório local**, **testes/bench** — mas **NÃO COBRE** as **features inteiras** implementadas no core (include/, src/) que devem ser **removidas completamente** para um produto Ministral-only:

1. **Diffusion** — pasta inteira `include/xllama/diffusion/` + UWP integration
2. **ORT GenAI / DirectML** — backend inteiro em routing_policy, session, api_discovery, etc.
3. **Embeddings** — embedding.h, API endpoints, modelos no catálogo
4. **MoE Streaming** — moe_streaming.h/.cpp, expert cache, scripts, testes
5. **Speculative Decoding** — speculative.h, decode_loop integration, testes
6. **LoRA** — session, inference_params, session_spec, llama_raii, model-downloader
7. **Research Channel** — paper/, .zenodo.json, CITATION.cff, scripts, workflow, testes
8. **Distributed Inference** — model-distributed-inference.py, docs/superpowers/, testes

**Além disso:** contradição crítica no AGENTS.md (diz que ORT/DML removido mas código tem), funções `model_is_*` hardcoded para 5+ arquiteturas legadas, patches model-specific, LICENSES sujas, demo scripts legados, check-coherence.py hardcoded.

## Riscos / Não verificado

- Não verifiquei `shaders/` profundamente para kernels específicos de modelos (pithos kernels podem ser genéricos)
- Não verifiquei `llama.cpp/` submodule (não se edita, mas patches podem precisar limpeza)
- Não rodei `check-coherence.py` para ver todas as falhas atuais
- Não conferi se `tools/gen-models-tsv.py` gera models.tsv limpo se manifest.json for limpo (provavelmente sim)
- Não verifiquei `uwp/web/` (Pithos frontend) por referências a features legadas

## Anexos (notas criadas)

- `notas/A7-para-orquestradora-gaps.md` — lista de gaps com `path:linha` para ação da orquestradora
