# C2 → Orquestradora: Lista de Afetados Externos (path:linha)

## CRÍTICOS (Quebram Imediatamente)

### 1. Hugging Face Jobs / CI Externo

- `scripts/hf-vision-ci.sh:41` — `BRANCH="${BRANCH:-feat/ones-gpu-vision-cols2}"` (branch deletada Fase 8.1)
- `scripts/hf-vision-ci.sh:8,21,40` — Comentários e default `REPO_URL="https://github.com/Sco-a/ministral-xbox.git"`
- `scripts/hf-vision-ci.sh:125-130` — `git clone --depth 1 --branch "$BRANCH" --recurse-submodules "$REPO_URL"`

### 2. Script install-latest-build.sh

- `scripts/install-latest-build.sh:81` — `gh api "repos/Sco-a/ministral-xbox/actions/runs/${candidate}/artifacts"`
- `scripts/install-latest-build.sh:87` — `--repo Sco-a/ministral-xbox`
- `scripts/install-latest-build.sh:96` — `--repo Sco-a/ministral-xbox`
- `scripts/install-latest-build.sh:120` — `--repo Sco-a/ministral-xbox`

### 3. Catálogo Assinado (Store SKU) + models-v1 Assets

- `.github/workflows/build-uwp.yml:72-93` — Job `store` assina `uwp/models/manifest.json` com `XLLAMA_CATALOGUE_PRIVATE_KEY`
- `uwp/model-downloader.cpp` — Chave pública `release-v1` compilada (linha exata não verificada; busca por `release-v1` ou `XLLAMA_CATALOGUE_PUBLIC_KEY`)
- `uwp/models/manifest.json` (PRÉ-PURGA) — 21 entradas com `hf_base_url` para `models-v1` e HF
- `models.tsv` (PRÉ-PURGA) — 21 modelos; in-app download legados → 404 pós-purga
- GitHub Release `models-v1` (em `gianlucamazza/xllama/releases/tag/models-v1`) — Assets SmolLM2, Qwen3.5, SD-Turbo, LFM, TAESD órfãos

## MÉDIOS (Requerem Ação/Comunicação)

### 4. Forks Conhecidos (Community Forks)

- `docs/community-forks.md:11-23` — Tabela de 8 forks com dependências: EgbertJiang, maxmorrison74, christopherbearman, vetax-by, Chorss, bjoern2088, xdrury-du, SamirCharleston
- `docs/audit/excellence/standards-2026-11-27/forks-and-gpu.md:15-17` — 2 forks diretos auditados (EgbertJiang/xllama, maxmorrison74/xllama-on-steroids)

### 5. Zenodo / DOI / Research Channel

- `.zenodo.json:22` — `"identifier": "https://github.com/Sco-a/ministral-xbox"`
- `CITATION.cff:10-11` — `repository-code` e `url` idem
- `release.toml:8` — `repo_url = "https://github.com/Sco-a/ministral-xbox"` (válida, mas metadados research obsoletos)
- `paper/release.md:54` — `python3 scripts/zenodo-deposit.py --reserve-only`
- `paper/release.md:57` — `ZENODO_TOKEN` de `~/.config/xllama/zenodo.env`
- `paper/release.md:64` — `ZENODO_TOKEN=... python3 scripts/zenodo-deposit.py --upload-from-state`

### 6. CI Validação Research (Quebrará)

- `.github/workflows/build-linux.yml:188` — `python3 scripts/check-release-metadata.py` (valida DOI research)
- `.github/workflows/release-research.yml` — Workflow inteiro (removido Fase 4.1)
- `scripts/zenodo-deposit.py`, `scripts/build-research-package.py`, `scripts/release-research.py` — Removidos Fase 6.7

### 7. Device Portal / LocalState Manifest Merge

- `docs/device-portal.md:63` — "manifest.json uploaded via Device Portal is merged per entry: same-name entries replace the bundled one, new names are appended, unmentioned bundled entries stay"
- `docs/model-selection.md:145,173` — Provisionamento via Device Portal/USB usa manifest merge
- Comportamento: modelos legados no LocalState **não removidos** automaticamente → entradas órfãs no picker

## BAIXOS (Documentação/Histórico - Aceitável, Links Quebram)

### 8. Docs Legados Removidos (~50+ arquivos)

- `docs/audit/` (recursivo)
- `docs/research/` (recursivo)
- `docs/superpowers/` (recursivo)
- `docs/releases/v1.7.0.md`, `v1.8.0.md`, `v1.8.1.md`, `v1.9.0.md`
- `docs/phase1-runbook.md`, `phase7-hypotheses.md`, `phase15-re-opt.md`, `phase16-model-scouting.md`
- `docs/technical-report.md`, `ssd-inference-assessment.md`, `floppylm.md`, `shape-gate-plan.md`, `all-gpu-inference.md`, `gguf-gpu-decode.md`, `upstream.md`

### 9. Bench Results Legados (100+ arquivos)

- `bench/results/` — CSVs/JSONLs de modelos legados removidos Fase 7.3

### 10. Referências a models-v1 em Docs Mantidos (Precisam Reescrita)

- `docs/model-selection.md:15,96,286-314,390,421`
- `docs/release-readiness.md:140-160,410`
- `docs/device-portal.md:63`
- `docs/api-endpoint.md:802`
- `docs/privacy.md:36`
- `docs/recommended-config.md:48,88-89,169`
- `docs/using-the-app.md:27`
- `docs/before-you-sideload.md:31`
- `LICENSES/SOURCES.md:3-141`
- `CHANGELOG.md:496,500` (histórico, manter)
- `AGENTS.md:234` (reescrito completo Fase 3.2)

## O QUE FUNCIONA PÓS-PURGA (Não Afetado)

- `README.md`, `AGENTS.md`, `ROADMAP.md`, `CHANGELOG.md` — Reescritos Ministral-only, paths mantidos
- `docs/device-portal.md`, `docs/install-release.md`, `docs/privacy.md`, `docs/api-endpoint.md`, `docs/architecture.md`, `docs/uwp-constraints.md`, `docs/positioning.md` — Mantidos, paths iguais
- `scripts/wdp-curl-auth.sh`, `scripts/wdp-file-upload.sh` — Helpers Device Portal genéricos
- `scripts/validate-console.sh`, `scripts/bench-xbox-gguf.sh` — Validação/bench genéricos (adaptados Fase 7)
- `scripts/apply-llama-patches.sh`, `scripts/check-uwp-sources.py` — Build tooling
- `uwp/AppxManifest.xml`, `uwp/AppxManifest.store.xml` — Package manifests
- `CMakePresets.json`, `patches/` (genéricos), `shaders/` — Core build
- `tests/` genéricos (57+ mantidos) — Núcleo, sessão/KV, decoding, API, GPU/D3D12, selftest, streaming, autopilot
- Git history / tags / release artifacts — Preservam evidência histórica
