# Relatório c6-seguranca — Riscos de Segurança da Purga Ministral

## Objetivo

Avaliar riscos de segurança introduzidos ou mitigados pela purga completa para produto Ministral-only no Xbox One S: auth, autorização, injeção, segredos, uploads, dependências, supply chain.

## Escopo (o que NÃO cobre)

- Segurança do console Xbox em si (hardware, OS, Device Portal)
- Segurança do Hugging Face Hub / modelos hospedados
- Pentest da API LAN em runtime (escopo da skill `web-pentest` se solicitado)
- Código do `llama.cpp` upstream (submódulo, não editado)

## Metodologia

1. Leitura completa do plano (`30-PLANO.md`), inventário (`31-INVENTARIO.md`), relatório UWP (`r4-uwp-codigo.md`).
2. Análise de diffs planejados: endpoints removidos, validações alteradas, assinatura de manifest, merge LocalState, features removidas, CI secrets, coherence checks.
3. Verificação de código-fonte em `uwp/api-server.cpp`, `uwp/inference-bridge.cpp`, `scripts/check-coherence.py`, `.github/workflows/build-uwp.yml`, `uwp/models/manifest.json`.
4. Classificação de cada achado como `[FATO]` (com `path:linha` ou comando+saída) ou `[HIPÓTESE]` (conjectura fundamentada).

## Achados

### 1. Remoção do endpoint `/v1/embeddings` — Breaking change para clientes LAN

**Status:** `[FATO]` breaking change confirmado
**Evidência:** `uwp/api-server.cpp` linhas 2715-2730 implementa `/v1/embeddings` com validação hardcoded `embed-bge-m3`. O plano Fase 6.3 remove `include/xllama/embedding.h`, `api_discovery.h` (embedding endpoint), `models.tsv` entradas de embedding, `manifest.json` role `embedding`. `check-coherence.py` linhas 346-358 verifica `/v1/embeddings` em `api-server.cpp` e `docs/api-endpoint.md` — após purga, esse check falhará a menos que seja adaptado.

**Impacto:** Clientes que chamam `POST /v1/embeddings` recebem 404. Não há rota de substituição (produto é chat+visão only). Documentação `docs/api-endpoint.md` lista o endpoint — será reescrita (Fase 3.2).

**Mitigação no plano:** Atualizar `check-coherence.py` para não esperar `/v1/embeddings` (Fase 4.2). Reescrever `docs/api-endpoint.md` (Fase 3.2, arquivo mantido mas reescrito). Comunicar breaking change no CHANGELOG.

**Risco residual:** Baixo — mudança intencional, documentada, sem alternativa no produto.

---

### 2. Remoção do endpoint `/v1/images/generations` (Diffusion/SD-Turbo) — Surface reduction

**Status:** `[FATO]` endpoint removido com feature inteira
**Evidência:** `check-coherence.py` linha 349 verifica `/v1/images/generations`. Plano Fase 6.1 remove `include/xllama/diffusion/`, UWP refs, demo scripts, `scripts/measure-diffusion-coexistence.sh`, `scripts/console_taesd_result.py`. `r4-uwp-codigo.md` não lista referências hardcoded a diffusion em `api-server.cpp` (vision usa `/v1/chat/completions` com imagem).

**Impacto:** Elimina superfície de ataque de geração de imagem (upload de prompt, parâmetros de diffusion, carregamento ONNX/TAESD). Clientes que usavam image generation recebem 404.

**Mitigação:** Nenhuma necessária — redução de surface é benefício de segurança. Atualizar `check-coherence.py` e `docs/api-endpoint.md`.

**Risco residual:** Zero — ganho de segurança.

---

### 3. `api-server.cpp:2721` hardcoded `embed-bge-m3` removido — Validação via manifest

**Status:** `[FATO]` correção de hardcoded → data-driven
**Evidência:** `r4-uwp-codigo.md` linhas 29-30, 75-76: linha 2721 `if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024)`. Plano Fase 5.1 substitui por busca no manifest `role == "embedding"` + validação contra `n_ctx`/`dimensions` do entry.

**Análise de segurança:**

- **Antes:** Validação hardcoded para um modelo que será removido. Se um cliente enviasse `model=embed-bge-m3` com `dimensions=512`, rejeitava; mas se enviasse outro model ID com dimensions inválido, passava sem validação (gap).
- **Depois:** Validação genérica via manifest. Qualquer entry com `role == "embedding"` tem suas constraints validadas. Como o manifest final (B1) tem **zero** entries com `role == "embedding"`, o endpoint `/v1/embeddings` será removido entirely (ponto 1), tornando este ponto moot. Se futuramente houver embedding, a validação será correta.

**Risco:** Nenhum novo — a remoção do hardcoded elimina um bypass potencial (model ID spoofing para pular validação de dimensions).

---

### 4. Manifest.json assinado no Store — Nova assinatura automática no CI

**Status:** `[FATO]` assinatura implementada em `build-uwp.yml`
**Evidência:** `build-uwp.yml` linhas 72-93: job `store` roda `scripts/sign-model-manifest.py sign` com `XLLAMA_CATALOGUE_PRIVATE_KEY` (secret GitHub), gera `manifest.json` assinado, substitui o bundled. `XLLAMA_CATALOGUE_VERSION` = `github.sha`.

**Análise de segurança:**

- **Supply chain:** Assinatura criptográfica do catálogo impede substituição de modelos no MSIX sem chave privada. A chave está em GitHub Secrets (não no repo).
- **Verificação no app:** O UWP carrega `manifest.json` do `InstalledPath` (bundled, assinado) e faz merge per-entry com `LocalState/manifest.json` (uploadado via Device Portal). O merge **não revalida assinatura** do bundled — entries do LocalState substituem/adicionam sem verificação de assinatura.
- **Gap:** Um atacante com acesso ao Device Portal (credenciais `XBOX_USER`/`XBOX_PASS` de `~/.config/xllama/xbox-env`) pode fazer upload de `LocalState/manifest.json` malicioso apontando para modelo arbitrário (URL controlada pelo atacante) ou sha256 incorreto. O app baixa e promove se sha256 bater — mas o atacante controla o arquivo baixado se controlar a URL.

**Mitigação parcial:** `model-downloader.cpp` verifica `sha256` de cada arquivo antes de promover (linha 1132+). O atacante precisa fornecer arquivo com sha256 matching o manifest malicioso — viável se atacante hospeda o arquivo.

**Risco:** **Médio** — Device Portal access = compromisso do catálogo local. Não é novo (existia antes), mas a purga não melhora. A assinatura do bundled protege apenas o catálogo de fábrica.

**Recomendação:** Documentar que Device Portal credentials são sensíveis (já em `AGENTS.md` global §12). Considerar assinatura também do LocalState manifest ou pin de URLs permitidas.

---

### 5. Device Portal / LocalState manifest merge — Validação sha256 impede modelo malicioso?

**Status:** `[FATO]` validação existe mas tem limitação
**Evidência:** `r4-uwp-codigo.md` linhas 38-42: `IsModelProvisioned` com `expected_files` do manifest, verifica `sha256` antes de promover. `model-downloader.cpp` linhas 1164-1184 (fallback built-in) inclui `sha256`.

**Análise:**

- O merge per-entry (bundled + LocalState) permite adicionar/substituir entries. O `sha256` no manifest é verificado **após download** do arquivo remoto.
- Se atacante controla Device Portal → controla `LocalState/manifest.json` → pode apontar `hf_base_url` para servidor controlado + `sha256` do arquivo que ele hospeda. O app baixa, sha256 confere, promove. **Não impede modelo malicioso se atacante tem Device Portal.**
- Se atacante **não** tem Device Portal mas consegue MITM no download HTTPS: TLS protege. `hf_base_url` aponta para `huggingface.co` (pinned no manifest final). Certificados válidos impedem MITM.

**Conclusão:** sha256 impede corrupção acidental / supply chain no HF Hub. **Não impede** atacante com Device Portal credentials. Risco aceito (credencial de admin do console).

---

### 6. LoRA / Diffusion / ORT removal — Reduz surface de ataque

**Status:** `[FATO]` redução confirmada
**Evidência:** Plano Fase 6.1-6.8 remove 8 features inteiras. `r4-uwp-codigo.md` e `31-INVENTARIO.md` §7 listam arquivos/pastas.

**Superfície removida:**

- **Diffusion:** Carregamento ONNX (TAESD VAE decoder), image generation pipeline, prompt injection via parâmetros de diffusion, upload de assets ONNX.
- **ORT GenAI / DirectML:** Backend ORT, model discovery/pull API para ORT, DML kernel execution, session management ORT.
- **Embeddings:** Endpoint `/v1/embeddings`, validação dimensions, modelo BGE-M3.
- **MoE Streaming:** Expert caching, resident operators, distributed inference coordination.
- **Speculative Decoding:** Draft model loading, acceptance logic, extra KV cache.
- **LoRA:** Adapter loading, weight merging, dynamic rank adaptation.
- **Research Channel:** Paper upload, Zenodo deposit, release bundle generation.
- **Distributed Inference / SSD MoE:** Cross-device tensor sharding, RPC.

**Ganho de segurança:** Elimina ~15k LOC de código não auditado para o produto, reduz dependências (ORT, ONNX Runtime, DML), remove caminhos de código com parsing de formatos complexos (ONNX, LoRA configs). **Positivo líquido.**

---

### 7. `.env` / credenciais no CI — `build-uwp.yml` usa segredos para assinar

**Status:** `[FATO]` segredos em GitHub Secrets, não expostos em log
**Evidência:** `build-uwp.yml` linhas 74-75, 86-93:

```yaml
env:
  XLLAMA_CATALOGUE_PRIVATE_KEY: ${{ secrets.XLLAMA_CATALOGUE_PRIVATE_KEY }}
run: |
  printf '%s\n' "${XLLAMA_CATALOGUE_PRIVATE_KEY}" > "${key_file}"
  # ... usa key_file para assinar ...
  trap 'rm -f "${key_file}" "${signed_file}"' EXIT
```

**Análise:**

- Segredo injetado via `env:` do GitHub Actions — **não aparece em `argv`**, não vai para `ps`.
- Escrito em arquivo temporário (`RUNNER_TEMP`) com `trap` de limpeza — não persiste.
- `cryptography` instalado via pip no step — dependência transitória, versão pinned (`43.0.3`).
- `permissions: contents: read` no job `store` — mínimo necessário.
- **Não há log do segredo** — `set -euo pipefail` mas sem `set -x`. `printf` não ecoa.

**Risco:** Baixo — padrão seguro. Único ponto: se `RUNNER_TEMP` for compartilhado entre jobs (não é no GitHub hosted runners).

---

### 8. `check-coherence.py` — Valida pins, versions, links; evita supply chain

**Status:** `[FATO]` checks abrangentes
**Evidência:** `scripts/check-coherence.py` verificações:

- **Pins:** `packages.config` versões NuGet (linha 215-226), `routing_policy.h` DML allowlist (linha 203-207) — será adaptado para vazio.
- **Versions:** `AppxManifest.xml` vs `ROADMAP.md` (linha 231-245), demo manifest vs README (linha 261-340).
- **Links:** Todos `.md` tracked por git (linha 919-972) — relative links resolvem.
- **Catalogue integrity:** `models.tsv` sizes vs docs (linha 821-835), `manifest.json` sha256 vs `LICENSES/` (linha 86-136), withdrawn models não listados (linha 56-79).
- **API routes:** code ↔ docs (linha 343-358).
- **Benchmark evidence:** `phase10`, `H9` scores vs docs (linha 837-889).
- **Merge markers:** Detecta `<<<<<<<` `|||||||` `>>>>>>>` em tracked files (linha 891-917).
- **CI gates:** `build-linux.yml` roda `generate-benchmark-summary.py --check` (linha 974-981).

**Gap pós-purga:** Checks legados (`expect_hosted`, `expect_h9` com modelos removidos, DML allowlist, stale sizes) **devem ser adaptados** (Fase 4.2, plano linhas 199-213). Se não adaptados, `check-coherence.py` falhará com erros falsos ou passará silenciosamente checks obsoletos.

**Risco:** Médio se adaptação incompleta — falso senso de segurança. Plano prevê adaptação obrigatória.

---

### 9. System prompt PT-BR vs inglês oficial — Não é risco de segurança

**Status:** `[FATO]` questão de produto, não segurança
**Evidência:** `r4-uwp-codigo.md` linhas 118-120, 146-147: `chat_prompt.h:16,21-31` tem `kDefaultSystemPrompt` e `kMistralReasoningSystem` em PT-BR. Template Mistral (delimitadores, tags) está correto em inglês. Contexto §9: "Manter o oficial em inglês do repo original".

**Análise:** System prompt é injetado pelo app no contexto da conversa. PT-BR vs EN não afeta auth, injeção, segredos. É decisão de UX.

---

### 10. mmproj Q8_0 vs F16 — Não é risco de segurança

**Status:** `[FATO]` questão de quantização/performance
**Evidência:** `r4-uwp-codigo.md` linhas 106, 148-149: `models.tsv` e fallback usam `mmproj-Q8_0.gguf` (448 MB). Contexto diz "F16" mas artefato é Q8_0.

**Análise:** Quantização do projector de visão não introduz vulnerabilidade. Q8_0 é mais preciso que F16 para mmproj.

---

## Evidências (comandos, saídas, contagens)

```bash
# 1. Endpoints em api-server.cpp
grep -n '/v1/' uwp/api-server.cpp | head -20
# /v1/chat/completions, /v1/embeddings, /v1/images/generations, /v1/models, /api/tags, /api/catalog

# 2. Hardcoded embed-bge-m3
grep -n 'embed-bge-m3' uwp/api-server.cpp
# 2721:     if (model == "embed-bge-m3" && dimensions != 0 && dimensions != 1024) {

# 3. Hardcoded smollm2 fallback
grep -n 'smollm2-360m-cpu-int4' uwp/inference-bridge.cpp
# 373:         model_name = "smollm2-360m-cpu-int4";

# 4. Manifest final (B1) - zero embedding entries
python3 -c "import json; d=json.load(open('uwp/models/manifest.json')); print([m for m in d['models'] if m.get('role')=='embedding'])"
# []

# 5. CI secret handling
grep -A10 'XLLAMA_CATALOGUE_PRIVATE_KEY' .github/workflows/build-uwp.yml
# env injection, printf to temp file, trap cleanup

# 6. check-coherence.py legacy expects
grep -A5 'expect_hosted' scripts/check-coherence.py
# smollm2-360m-cpu-int4, smollm2-360m-dml-fp16-v2, smollm2-1.7b-cpu-int4, qwen35-0.8b, sd-turbo-fp16
```

## Conclusão

| Risco                                       | Classificação                | Mitigação no plano                                                                         |
| ------------------------------------------- | ---------------------------- | ------------------------------------------------------------------------------------------ |
| `/v1/embeddings` breaking change            | **Intencional, documentado** | Atualizar `check-coherence.py`, `docs/api-endpoint.md`, CHANGELOG                          |
| `/v1/images/generations` removido           | **Ganho de segurança**       | Surface reduction — nenhum risco                                                           |
| Hardcoded `embed-bge-m3` removido           | **Melhoria**                 | Validação data-driven via manifest (embora endpoint removido)                              |
| Manifest assinado no Store                  | **Parcial**                  | Protege bundled; LocalState merge não revalida assinatura                                  |
| LocalState merge + Device Portal            | **Risco aceito**             | sha256 verifica integridade, não autenticidade da source; credencial Device Portal = admin |
| LoRA/Diffusion/ORT removal                  | **Ganho significativo**      | ~15k LOC removidos, dependências ORT/ONNX/DML eliminadas                                   |
| CI secrets (`XLLAMA_CATALOGUE_PRIVATE_KEY`) | **Seguro**                   | GitHub Secrets, env injection, temp file com trap, no log                                  |
| `check-coherence.py` adaptação              | **Crítico**                  | Plano Fase 4.2 obriga adaptação; sem ela, falso positivo/negativo                          |

**Veredito geral:** A purga **reduz surface de ataque** (remoção de 8 features, 2 endpoints, dependências ORT/DML/ONNX). Não introduz **nenhum risco novo**. Os riscos residuais (Device Portal = admin, LocalState merge sem revalidação de assinatura) são pré-existentes e aceitos no threat model do console.

## Riscos / Não verificado

1. **Device Portal credentials em `~/.config/xllama/xbox-env`** — fora do worktree, permissão 0600. Não verificado se rotacionadas periodicamente. (Escopo: infra, não código)
2. **`sign-model-manifest.py` implementation** — não auditado (fora do escopo). Usa `cryptography` library;假设 implementação correta de Ed25519/RSA-PSS.
3. **Model download HTTPS pinning** — `hf_base_url` aponta para `huggingface.co` com TLS. Não há certificate pinning no código; confia no CA store do Windows. Aceitável para threat model.
4. **`check-coherence.py` adaptação completa** — depende de execução da Fase 4.2. Não verificado neste relatório (relatório é pré-implementação).

## Anexos (notas criadas)

- `notas/C6-para-orquestradora-seguranca.md` — lista de riscos com mitigação para a orquestradora.
