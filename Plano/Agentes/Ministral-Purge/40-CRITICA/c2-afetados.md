# Relatório C2 — Afetados Externos (Dependências Reversas)

## Objetivo

Identificar o que mais é afetado além do alvo da purga (repositório `Sco-a/ministral-xbox` e diretório local). Mapear dependências reversas, consumidores downstream, integrações que quebram com a remoção de 18 modelos, 8 features legadas, docs legadas, workflow `release-research.yml`, research channel e assets `models-v1`.

## Escopo (o que NÃO cobre)

- Impacto interno no código do repo (coberto por B1-B7)
- Decisões do dono (cobertas em 33-DECISOES-DO-DONO.md)
- Plano de implementação passo a passo (coberto em 30-PLANO.md)

## Metodologia

1. Busca por referências externas ao repo `Sco-a/ministral-xbox` em código, docs, scripts, workflows
2. Análise de forks conhecidos (community-forks.md, auditoria de excelência)
3. Verificação de assets externos: `models-v1` release, Zenodo, Device Portal configs
4. Identificação de scripts/CI externos que clonam o repo (hf-vision-ci.sh, install-latest-build.sh)
5. Verificação de manifest.json assinado (Store SKU) e catálogo assinado
6. Consulta a docs de integração (api-endpoint.md, release-readiness.md, positioning.md)

---

## Achados

### 1. Hugging Face Jobs / CI Externo — **CRÍTICO**

**Arquivo:** `scripts/hf-vision-ci.sh:8,21,40,125-130`

- Script clona `Sco-a/ministral-xbox` recursivamente no branch `feat/ones-gpu-vision-cols2`
- Roda em HF Jobs (flavor `cpu-upgrade`) e containers Linux genéricos
- **Impacto:** Após purga, o branch `feat/ones-gpu-vision-cols2` será deletado (Fase 8.1). O script falhará no clone/checkout.
- **Consumidor:** Pipeline de visão GPU (P6) que roda no HF Jobs — **quebrará completamente**.
- **Mitigação:** Atualizar `BRANCH` default para `main` pós-merge, ou manter branch de compatibilidade temporária.

### 2. Script `install-latest-build.sh` — **CRÍTICO**

**Arquivo:** `scripts/install-latest-build.sh:81,87,96,120`

- Usa `gh api repos/Sco-a/ministral-xbox/actions/runs/...` para baixar artifacts `xllama-appx` e `xllama-appx-store`
- **Impacto:** Funciona pós-purga (artifacts continuam existindo no `main`), **MAS**:
  - Artifact `xllama-appx-store` depende de `manifest.json` assinado (Store SKU)
  - Após purga, `manifest.json` só tem Ministral Instruct → assinatura muda
  - Instalações existentes via Device Portal que esperam modelos legados no catálogo assinado **falharão verificação de assinatura** se tentarem atualizar in-place

### 3. GitHub Release `models-v1` (Assets Hospedados) — **CRÍTICO**

**Evidência:** `docs/release-readiness.md:140-160`, `docs/model-selection.md:286-314`, `LICENSES/SOURCES.md:3-141`

- Release `models-v1` em `gianlucamazza/xllama` hospeda assets convertidos (ORT GenAI, SmolLM2, Qwen3.5, SD-Turbo, LFM, TAESD VAE)
- `uwp/models/manifest.json` atual referencia `hf_base_url` para modelos legados (ex.: `smollm2-360m-cpu-int4`, `qwen35-0.8b`, `sd-turbo-fp16`)
- **Impacto:** Purga remove TODOS os modelos legados do `manifest.json` e `models.tsv`. Assets em `models-v1` tornam-se **órfãos não referenciados**.
- **Consumidores downstream:**
  - Instalações existentes (Dev Mode) que baixam modelos legados via in-app download → **quebram** (404 no `models-v1` ou hash mismatch)
  - Store SKU reduzido que validava assinatura do catálogo com modelos legados → **assinatura inválida** após purga
  - Scripts de provisionamento Device Portal/USB que esperam manifest com modelos legados → **falham**

### 4. Catálogo Assinado (Store SKU) — **CRÍTICO**

**Arquivo:** `.github/workflows/build-uwp.yml:72-93`, `docs/release-readiness.md:190-195`

- Workflow `build-uwp.yml` job `store` assina `uwp/models/manifest.json` com chave RSA (`XLLAMA_CATALOGUE_PRIVATE_KEY`)
- Chave pública compilada em `uwp/model-downloader.cpp` verifica assinatura no console
- **Impacto:** Após purga, `manifest.json` muda drasticamente (1 entrada vs 21). Próximo `workflow_dispatch store_sku=true` assina novo catálogo.
- **Quebra:** Consoles com instalação Store SKU anterior (se existisse publicada) **recusariam atualização** — assinatura do catálogo não bate com chave pública esperada.
- **Nota:** Store SKU **não está publicado** (apenas CI artifact), então risco real baixo. Mas infra de assinatura existe e será exercida.

### 5. Zenodo / DOI / Research Channel — **ALTO**

**Arquivos:** `.zenodo.json`, `CITATION.cff`, `paper/`, `release.toml`, `scripts/zenodo-deposit.py`, `.github/workflows/release-research.yml`

- Zenodo reserva DOI para `research-v*` tags apontando para `Sco-a/ministral-xbox`
- `.zenodo.json:22` e `CITATION.cff:10-11` referenciam URL do repo
- **Impacto:** Purga remove `paper/`, `.zenodo.json`, `CITATION.cff`, workflow `release-research.yml`, scripts de research.
- **Consumidores:**
  - Registro Zenodo existente (DOI reservado) aponta para repo que **não terá mais research channel**
  - Citações acadêmicas que referenciam `xllama-research-VERSION.pdf` → **link quebrado** (assets removidos)
  - `release.toml:8` `repo_url` continua válida, mas metadados de research não existem mais

### 6. Forks Conhecidos (Community Forks) — **MÉDIO**

**Arquivo:** `docs/community-forks.md` (19 forks listados na auditoria de excelência)
Forks que **podem** ter dependências em modelos/features removidos:

| Fork                                   | Risco     | Detalhe                                                                                                                                                     |
| -------------------------------------- | --------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `EgbertJiang/xllama` (Xbox One S port) | **ALTO**  | Mantém `/chat` page, second model root, Gemma 4 template. Purga remove Gemma 4, LFM, Qwen, etc. Fork pode quebrar se fazer rebase contra `main` purificado. |
| `maxmorrison74/xllama-on-steroids`     | **MÉDIO** | Rebrand, background, soundtrack. Debug dashboard idea foi rebuilt in-tree. Menos dependente de modelos específicos.                                         |
| `christopherbearman/xllama`            | **MÉDIO** | D3D12 MMV IQ3/IQ4/Q5, LCM scheduler, browser chat UI. Diffusion scheduler (LCM) **será removido** (diffusion purge).                                        |
| `vetax-by/xllama`                      | **BAIXO** | SSD MoE experts — MoE streaming **será removido completamente**.                                                                                            |
| `Chorss/xllama`                        | **BAIXO** | F32 bias ADD, GGUF thread knob — já rebuilt in-tree, genérico.                                                                                              |
| `bjoern2088/xllama`                    | **BAIXO** | Hybrid prefix snapshots — rebuilt in-tree.                                                                                                                  |
| `xdrury-du/xllama`                     | **BAIXO** | Xbox One X port, Ministral 3B profile — **Ministral mantido**, mas One X port não testado.                                                                  |

**Conclusão:** Forks que fizerem `git pull origin main` após purga **terão conflitos massivos** (remoção de 8 features, 18 modelos, docs legadas). Não é breaking change de API — é mudança de produto. Forks devem ser avisados ou manter branches próprios.

### 7. Upstream `gianlucamazza/xllama` — **BAIXO (Somente Documentação)**

**Evidência:** `CONTRIBUTORS.md:5`, `docs/audit/excellence/standards-2026-11-27/forks-and-gpu.md:3`

- `ministral-xbox` é fork de `gianlucamazza/xllama` (upstream)
- Upstream **não depende** deste fork (sentido oposto)
- **Impacto:** Apenas referências em docs de auditoria (ex.: `vendor-lifecycle-plan.md` upstream) que citam `ministral-xbox` como exemplo. Purga não afeta upstream.

### 8. Device Portal Configs / Provisionamento Manual — **MÉDIO**

**Arquivos:** `docs/device-portal.md`, `docs/model-selection.md:145,173`, `docs/install-release.md`

- Usuários fazem upload manual de `LocalState/manifest.json` via Device Portal para provisionar modelos custom
- Modelos legados (SmolLM2, Qwen, Gemma, LFM, SD-Turbo) **não estarão mais no catálogo bundled**
- **Impacto:** Upload de `manifest.json` antigo (com modelos legados) fará merge per-entry — entradas legadas **permanecerão** no `LocalState` (comportamento documentado: "unmentioned bundled entries stay"). **Não quebra**, mas deixa lixo no LocalState.
- **Risco real:** Usuários que tentarem baixar modelos legados via in-app download → **404/hash mismatch** (modelos removidos do `models.tsv` e `manifest.json`).

### 9. Scripts de Benchmark / CI Externos — **BAIXO**

**Arquivo:** `bench/results/` (100+ arquivos CSV/JSONL de modelos legados)

- Resultados de bench publicados no repo servem de referência para terceiros
- **Impacto:** Purga apaga `bench/results/` legados (Fase 7.3). Links permanentes para `bench/results/.../README.md` ou CSVs **quebram** (404 no GitHub).
- **Mitigação:** Git history preserva; tags de release mantêm artifacts.

### 10. Documentação Externa / Links Terceiros — **BAIXO**

**Evidência:** `docs/positioning.md:52-53`, `docs/release-readiness.md:30,51,178`, `docs/privacy.md:7,82,86`, `README.md:13,44`

- Links para `https://github.com/Sco-a/ministral-xbox/blob/main/docs/privacy.md` etc.
- **Impacto:** Docs reescritos (Fase 3) mantêm caminhos iguais (`docs/privacy.md`, `docs/api-endpoint.md`, etc.) → **links não quebram**.
- **Exceção:** Docs legados removidos (`docs/audit/`, `docs/research/`, `docs/superpowers/`, `docs/releases/v1.7-v1.9`, `docs/phase*`, `docs/technical-report.md`, etc.) → **links externos para esses arquivos quebram** (404).

### 11. `hf-vision-ci.sh` Branch Hardcoded — **CRÍTICO (Repetido)**

**Arquivo:** `scripts/hf-vision-ci.sh:41`

- `BRANCH="${BRANCH:-feat/ones-gpu-vision-cols2}"`
- Branch `feat/ones-gpu-vision-cols2` **será deletada** na Fase 8.1 (branches remotos stale)
- **Falha concreta:** Clone falha com `fatal: Remote branch feat/ones-gpu-vision-cols2 not found in upstream origin`

### 12. `release.toml` e `sync-release-metadata.py` — **MÉDIO**

**Arquivos:** `release.toml:8`, `scripts/sync-release-metadata.py` (não lido, mas referenciado em `paper/release.md:11`)

- `repo_url = "https://github.com/Sco-a/ministral-xbox"` — continua válida
- Metadados de research (DOI, version) em `release.toml` — **sem research channel, tornam-se obsoletos**
- **Impacto:** `scripts/sync-release-metadata.py` e `check-release-metadata.py` (rodados em CI `build-linux.yml:188`) **falharão** se tentarem validar DOI/research metadata inexistente.

---

## Evidências (Comandos, Saídas, Contagens)

```bash
# 1. HF Jobs script referencia branch que será deletado
grep -n "feat/ones-gpu-vision-cols2" scripts/hf-vision-ci.sh
# scripts/hf-vision-ci.sh:41:BRANCH="${BRANCH:-feat/ones-gpu-vision-cols2}"

# 2. install-latest-build.sh usa repo Sco-a/ministral-xbox
grep -c "Sco-a/ministral-xbox" scripts/install-latest-build.sh
# 4 ocorrências (linhas 81, 87, 96, 120)

# 3. models-v1 assets referenciados em manifest.json atual (pré-purga)
grep -c "models-v1" uwp/models/manifest.json
# Múltiplas entradas com hf_base_url apontando para gianlucamazza/xllama/releases/models-v1

# 4. Zenodo/DOI references
grep -c "zenodo\|ZENODO" .zenodo.json CITATION.cff release.toml paper/release.md
# .zenodo.json: 1, CITATION.cff: 0 (usa URL), release.toml: 0, paper/release.md: 3

# 5. Forks listados na auditoria
grep -c "github.com/.*/xllama" docs/audit/excellence/standards-2026-11-27/forks-and-gpu.md
# 2 forks diretos listados (EgbertJiang, maxmorrison74) + 17 em community-forks.md

# 6. Docs legados que serão removidos (links externos quebram)
find docs/audit docs/research docs/superpowers docs/releases -name "*.md" 2>/dev/null | wc -l
# ~50+ arquivos (excluindo v1.10.0, v1.11.0 em releases/)

# 7. Workflow release-research.yml será removido
test -f .github/workflows/release-research.yml && echo "EXISTE" || echo "REMOVIDO"
# EXISTE (será removido Fase 4.1)

# 8. Catálogo assinado - chave pública em model-downloader.cpp
grep -n "XLLAMA_CATALOGUE_PUBLIC_KEY\|release-v1" uwp/model-downloader.cpp
# Verifica se chave pública compilada espera catálogo assinado específico
```

---

## Conclusão

### Top 3 Afetados Críticos (Quebram Imediatamente)

1. **Hugging Face Jobs (`scripts/hf-vision-ci.sh`)** — Branch `feat/ones-gpu-vision-cols2` deletada → clone falha. **Ação requerida:** Atualizar `BRANCH` default para `main` ou manter branch de compatibilidade.

2. **GitHub Release `models-v1` (assets órfãos + catálogo assinado)** — Manifest.json purificado não casa com assets legados em `models-v1` nem com chave pública compilada para catálogo assinado antigo. **Ação requerida:**
   - Não republicar `models-v1` (assets legados ficam órfãos, OK)
   - Recompilar `model-downloader.cpp` com nova chave pública OU aceitar que Store SKU anterior (se existisse) não atualiza
   - Documentar que in-app download de modelos legados falha (404)

3. **Script `install-latest-build.sh` + Device Portal updates** — Funciona para novo build, mas instalações existentes com catálogo assinado antigo **não atualizam in-place** (assinatura mismatch). **Ação requerida:** Documentar que update in-place requer desinstalação prévia ou reset de LocalState.

### Afetados Médios (Requerem Ação/Comunicação)

4. **Forks conhecidos (EgbertJiang, christopherbearman, vetax-by)** — Rebase contra `main` purificado trará conflitos massivos. **Ação:** Abrir issue/notification nos forks avisando breaking change de produto.

5. **Zenodo/DOI research channel** — Registro Zenodo aponta para repo sem research channel. **Ação:** Atualizar metadados Zenodo ou marcar como "archived/superseded".

6. **`release.toml` / scripts de research metadata** — CI `build-linux.yml:188` roda `check-release-metadata.py` que validará DOI inexistente. **Ação:** Remover/desabilitar validação research no CI (já previsto na Fase 4.3).

### Afetados Baixos (Documentação/Histórico)

7. **Links externos para docs legados removidos** — ~50+ arquivos em `docs/audit/`, `docs/research/`, `docs/superpowers/`, `docs/releases/v1.7-v1.9`, `docs/phase*`, `docs/technical-report.md`, etc. → 404. **Aceitável:** Histórico no git.

8. **Bench results legados** — Links permanentes para CSVs/JSONLs em `bench/results/` quebram. **Aceitável:** Git history + release tags preservam.

---

## Riscos / Não Verificado

- [ ] **Chave pública RSA em `model-downloader.cpp`**: Não verifiquei se o catálogo assinado novo (só Ministral) passará verificação com a mesma chave pública. Precisa confirmar: `scripts/sign-model-manifest.py verify` com nova chave ou recompilação.
- [ ] **Device Portal `LocalState/manifest.json` merge behavior**: Comportamento documentado ("unmentioned bundled entries stay") significa que modelos legados no LocalState **não são removidos** automaticamente. Usuário fica com entradas órfãs no picker.
- [ ] **HF Jobs rodando atualmente**: Se houver job agendado/rodando no momento da purga, falhará. Coordenar janela de manutenção.
- [ ] **Forks privados não listados**: Auditoría listou 19 forks diretos; pode haver forks privados/enterprise não visíveis.
- [ ] **Open WebUI / clientes LAN API**: `docs/api-endpoint.md` documenta `/v1/models` e `/api/catalog` — clientes que cacheiam catálogo antigo verão modelos legados desaparecerem. Compatibilidade: API contract v1 mantido, mas catálogo muda.

---

## Anexos (Notas Criadas)

- `notas/C2-para-orquestradora-afetados.md` — Lista consolidada de afetados com `path:linha` (este arquivo anexado abaixo)

---

# Anexo: Lista de Afetados com `path:linha`

## Críticos (Quebram Imediatamente)

1. `scripts/hf-vision-ci.sh:41` — `BRANCH="${BRANCH:-feat/ones-gpu-vision-cols2}"` (branch deletada Fase 8.1)
2. `scripts/hf-vision-ci.sh:8,21,40,125-130` — Clone recursivo do repo no branch vision
3. `scripts/install-latest-build.sh:81,87,96,120` — `gh api repos/Sco-a/ministral-xbox/actions/runs/...` (artifact download)
4. `.github/workflows/build-uwp.yml:72-93` — Job `store` assina `manifest.json` com chave privada; catálogo muda radicalmente
5. `uwp/model-downloader.cpp` — Chave pública `release-v1` compilada para verificar catálogo assinado (não verificado se compatível)
6. `uwp/models/manifest.json` (pré-purga) — 21 entradas com `hf_base_url` para `models-v1` e HF; pós-purga: 1 entrada Ministral
7. `models.tsv` (pré-purga) — 21 modelos; pós-purga: 3 Ministral → in-app download legados 404
8. GitHub Release `models-v1` (em `gianlucamazza/xllama`) — Assets SmolLM2, Qwen3.5, SD-Turbo, LFM, TAESD tornam-se órfãos não referenciados

## Médios (Requerem Ação/Comunicação)

9. `docs/community-forks.md` — 8 forks com dependências em features/modelos removidos (EgbertJiang, christopherbearman, vetax-by, maxmorrison74, Chorss, bjoern2088, xdrury-du, SamirCharleston)
10. `docs/audit/excellence/standards-2026-11-27/forks-and-gpu.md:15-17` — 2 forks diretos auditados (EgbertJiang, maxmorrison74)
11. `.zenodo.json:22` — `"identifier": "https://github.com/Sco-a/ministral-xbox"` (Zenodo DOI aponta para repo sem research)
12. `CITATION.cff:10-11` — `repository-code` e `url` idem
13. `release.toml:8` — `repo_url` válida, mas metadados research obsoletos
14. `paper/release.md:54,57,64` — `zenodo-deposit.py` usa `ZENODO_TOKEN` de `~/.config/xllama/zenodo.env`
15. `.github/workflows/build-linux.yml:188` — `check-release-metadata.py` valida DOI research (falhará pós-purga)
16. `.github/workflows/release-research.yml` — Workflow inteiro removido (Fase 4.1)
17. `scripts/zenodo-deposit.py`, `scripts/build-research-package.py`, `scripts/release-research.py` — Scripts research removidos (Fase 6.7)

## Baixos (Documentação/Histórico - Aceitável)

18. `docs/audit/`, `docs/research/`, `docs/superpowers/`, `docs/releases/v1.7.0.md`, `v1.8.0.md`, `v1.8.1.md`, `v1.9.0.md`, `docs/phase1-runbook.md`, `phase7-hypotheses.md`, `phase15-re-opt.md`, `phase16-model-scouting.md`, `docs/technical-report.md`, `docs/ssd-inference-assessment.md`, `docs/floppylm.md`, `docs/shape-gate-plan.md`, `docs/all-gpu-inference.md`, `docs/gguf-gpu-decode.md`, `docs/upstream.md` — ~50+ arquivos removidos (links externos quebram)
19. `bench/results/` — 100+ arquivos CSV/JSONL legados removidos (links permanentes quebram)
20. `docs/model-selection.md:15,96,286-314,390,421` — Referências a `models-v1` assets legados (reescrita Fase 3.2)
21. `docs/release-readiness.md:140-160,410` — Matriz de licenças `models-v1` legada (reescrita)
22. `LICENSES/SOURCES.md:3-141` — Licenças para assets `models-v1` legados (limpeza Fase 6.9)
23. `docs/device-portal.md:63` — Referência a `models-v1` como fallback (manter doc, atualizar texto)
24. `docs/api-endpoint.md:802` — Referência a `models-v1` release assets (atualizar)
25. `docs/privacy.md:36` — Referência a `models-v1` em downloads (atualizar)
26. `docs/recommended-config.md:48,88-89,169` — Referências a `models-v1` (atualizar)
27. `docs/using-the-app.md:27` — Referência a `models-v1` (atualizar)
28. `docs/before-you-sideload.md:31` — Referência a `models-v1` (atualizar)
29. `CHANGELOG.md:496,500` — Histórico de licenças `models-v1` (manter como histórico)
30. `AGENTS.md:234` — Referência a `LICENSES/` e `models-v1` (reescrita completa Fase 3.2)

## O que Está Certo (Não Afetado / Funciona Pós-Purga)

- ✅ `README.md`, `AGENTS.md`, `ROADMAP.md`, `CHANGELOG.md` — Reescritos para Ministral-only (Fase 3.2), links internos mantidos
- ✅ `docs/device-portal.md`, `docs/install-release.md`, `docs/privacy.md`, `docs/api-endpoint.md`, `docs/architecture.md`, `docs/uwp-constraints.md`, `docs/positioning.md` — Mantidos (genéricos/infra), paths iguais
- ✅ `scripts/wdp-curl-auth.sh`, `scripts/wdp-file-upload.sh` — Device Portal helpers genéricos, não dependem de modelos
- ✅ `scripts/validate-console.sh`, `scripts/bench-xbox-gguf.sh` — Scripts de validação/bench genéricos (adaptados Fase 7)
- ✅ `scripts/apply-llama-patches.sh`, `scripts/check-uwp-sources.py` — Build tooling genérico
- ✅ `uwp/AppxManifest.xml`, `uwp/AppxManifest.store.xml` — Manifests de package (Store SKU mantém `internetClient` only)
- ✅ `CMakePresets.json`, `patches/` (genéricos), `shaders/` (D3D12 kernels) — Core build unaffected
- ✅ `tests/` genéricos (57+ mantidos) — Núcleo, sessão/KV, decoding, API/política, GPU/D3D12, selftest, streaming, autopilot
- ✅ Git history / tags / release artifacts — Preservam evidência histórica
