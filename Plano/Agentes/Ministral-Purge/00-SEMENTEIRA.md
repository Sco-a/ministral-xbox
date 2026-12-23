# Sementeira — Reconhecimento Inicial

> **Ponto de partida, não verdade final.** Agentes devem corrigir o que estiver errado.

## Objetivo final (palavras do dono)

Limpeza completa do repositório ministral-xbox (GitHub Sco-a/ministral-xbox) e do diretório local ~/Code/Projetos/XboxQwen35, removendo tudo que não seja estritamente necessário para o produto Ministral no Xbox.

## Repositórios e caminhos

- **Worktree da sessão**: `/home/sco/Code/worktrees/ministral-cleanup` (baseado em origin/main do xllama-ci)
- **Repo alvo GitHub**: `Sco-a/ministral-xbox` (clone em `/tmp/ministral-xbox` para referência)
- **Diretório local**: `~/Code/Projetos/XboxQwen35/` com:
  - `xllama-agy-ministral/` — repo ministral (branch agy/ministral-gpu + main)
  - `xllama-ci/` — checkout principal (main)
  - Lixo: `crash.dmp`, `ci-artifact27/`, `ci-artifact28/`, arquivos `.msix`, `.cer`
- **Console Xbox**: 192.168.0.104 (credenciais em `~/.config/xllama/xbox-env`)
- **Não clone de novo**, não modifique nada fora do worktree da sessão, não crie worktree.

## Mapa inicial confirmado (fatos com path:linha)

### ministral-xbox (GitHub) — estrutura atual

- `models.tsv` — 20 modelos (linhas 18-37): Ministral (2), Qwen3.5, Gemma 3/4, LFM 2.5 (5), Llama 3.2, Qwen 2.5 Coder (2), Phi-4, Qwen3, embeddings (2), LFM 2.5 8B MoE, SmolVLM
- `uwp/models/manifest.json` — 15 modelos (SmolLM2 x3, Qwen3.5, Gemma 3/4, LFM 2.5 x3, Ministral Instruct, LFM2 2.6B, Llama 3.2, Qwen 2.5 Coder x2, Phi-4, Qwen3, LFM 2.5 Thinking, BGE-M3, Nomic Embed v2 MoE, SD-Turbo, LFM 2.5 8B MoE)
- `docs/` — 30+ arquivos incluindo legados: `audit/`, `research/`, `superpowers/`, `releases/v1.7-v1.9`, `phase*`, `technical-report.md`, `ssd-inference-assessment.md`, `floppylm.md`, `shape-gate-plan.md`, `dml-*`, `fp16-extdata-runbook.md`, `all-gpu-inference.md`, `gguf-gpu-decode.md`, `upstream.md`
- `paper/` — pasta de papers/pesquisa
- `.zenodo.json`, `CITATION.cff` — DOI/Zenodo
- `.github/workflows/` — inclui `release-research.yml`
- `llama.cpp/` — submódulo (não editar no lugar, usar `patches/`)

### Diretório local ~/Code/Projetos/XboxQwen35/

- `xllama-agy-ministral/` — 2 branches: `agy/ministral-gpu`, `main`
- `xllama-ci/` — main (worktree principal)
- Worktrees órfãos: nenhum listado além dos 2 acima
- Lixo confirmado: `crash.dmp` (~1.3GB total com MSIXs), `ci-artifact27/`, `ci-artifact28/` (~130MB), 6 arquivos `.msix` (~130MB cada), 2 `.cer`

## O que manter (produto Ministral)

- Engine llama.cpp (D3D12 backend)
- Chat template / prompt oficial em inglês do Ministral
- Catálogo: apenas `ministral-3b` (instruct + reasoning se aplicável) + mmproj se houver visão
- Pithos frontend (uwp/web/)
- LAN API, session, D3D12, samplers, budget, routing, bench/probes, console validation

## O que remover (legado multi-modelo)

- Modelos: LFM, SmolLM2, Qwen2.5-Coder, Qwen3/3.5, Gemma, Llama, Phi, Granite, OlmoE, SmolLM3, SmolVLM, MiniCPM5
- Embedding catalogue, diffusion, LoRA, training, speculative, MoE, ORT/DML
- Research channel, paper/, Zenodo/DOI/CITATION, release-research workflow
- Docs legados listados acima
- Testes de modelos legados
- Branches stale no xllama-agy-ministral (perf/_, bisect-_, chore/_, debug/_, feat/_, fix/_, opt/*)

## Riscos antecipados

1. **models.tsv e manifest.json** precisam ficar consistentes — apenas Ministral
2. **check-coherence.py** pode referenciar modelos removidos — adaptar
3. **CI** (build-linux.yml) pode ter jobs para modelos legados — remover
4. **Docs** precisam reescrita completa para produto único (espelho do visionpsy2 PR #3)
5. **Prompt do Ministral** — manter oficial em inglês, não traduzir para pt-BR

## Hipóteses a verificar

- O mmproj de visão F16 é necessário para o produto final?
- Há código no uwp/ que faz referência hardcoded a modelos legados?
- O `bench/` e `tests/` têm dependências em modelos removidos?
- As branches `perf/*` no xllama-agy-ministral são realmente stale ou têm trabalho único?
