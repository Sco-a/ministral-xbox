# Relatório r3-ci-workflows — Análise de `.github/workflows/` e `check-coherence.py`

## Objetivo

Analisar workflows de CI, identificar jobs/steps que referenciam modelos legados, confirmar remoção do `release-research.yml`, adaptar `build-linux.yml` e `check-coherence.py` para Ministral-only.

## Escopo (o que NÃO cobre)

- Código UWP (`uwp/`) — coberto pelo agente B4
- `models.tsv` e `manifest.json` — cobertos pelo agente B1
- Testes e benchmarks — cobertos pelo agente B6

## Metodologia

1. Listagem de todos os arquivos em `.github/workflows/` (worktree da sessão)
2. Busca por referências a modelos legados (LFM, SmolLM2, Qwen, Gemma, Llama, Phi, embeddings, diffusion, MoE)
3. Análise detalhada de `release-research.yml`, `build-linux.yml`, `build-uwp.yml`, `sanitizers.yml`, `codeql.yml`
4. Análise completa de `scripts/check-coherence.py` — validações hardcoded
5. Verificação cruzada com `include/xllama/routing_policy.h` (DML allowlist)

## Achados

### 1. Lista completa de workflows em `.github/workflows/`

**[FATO] path:linha** — worktree da sessão `/home/sco/Code/worktrees/ministral-cleanup/.github/workflows/`:

- `build-linux.yml` (12.4 KB)
- `build-uwp.yml` (5.3 KB)
- `codeql.yml` (1.3 KB)
- `release-research.yml` (2.5 KB)
- `sanitizers.yml` (2.8 KB)

### 2. Jobs/steps com referências a modelos legados

#### `release-research.yml` — **REMOÇÃO COMPLETA**

**[FATO] `/home/sco/Code/worktrees/ministral-cleanup/.github/workflows/release-research.yml`** — Workflow inteiro dedicado a releases de pesquisa (`research-v*` tags). Não há modelo específico hardcoded, mas o propósito é publicar "research bundles" legados (papers, benchmarks de modelos removidos). O `paper/release.md` e `scripts/build-release-bundle.py` geram artefatos de pesquisa. **Critério: remover totalmente.**

#### `build-linux.yml` — **ADAPTAÇÃO NECESSÁRIA (via check-coherence.py)**

**[FATO] Linhas 145-146, 148-149, 184-185, 199-200** — Executa:

- `generate-benchmark-summary.py --check` (linha 146)
- `build-research-package.py --check` (linha 149)
- Testes de research package (linha 185)
- `check-coherence.py` (linha 200)

O workflow **não tem modelos hardcoded** — usa `models.tsv` e `manifest.json` como SSOT. A adaptação necessária é no `check-coherence.py` que ele executa.

**[HIPÓTESE]** `build-research-package.py` e testes associados podem gerar/validar pacotes de pesquisa legados — precisa verificação do agente B6.

#### `build-uwp.yml` — **ADAPTAÇÃO INDIRETA (manifest.json)**

**[FATO] Linhas 72-93, 95-100** — Job `store` assina `uwp/models/manifest.json` com chave privada. O manifest atual tem 15 modelos legados. A assinatura falhará se o manifest for alterado sem re-assinar. **Ação:** após B1 limpar `manifest.json` (só Ministral), o store SKU assinará o novo manifest automaticamente no próximo dispatch.

**[FATO] Linhas 17, 19, 44** — Matrix de variantes `llamacpp`/`unified` são **build variants**, não modelos. Mantêm-se.

#### `sanitizers.yml` — **MANTÉM (sem modelos hardcoded)**

**[FATO] Linhas 3-8, 12-26** — Comentários mencionam "llama.cpp", "llama-common", "ggml" — são **bibliotecas**, não modelos. Paths filtrados (linhas 12-26) não incluem modelos. **Nenhuma ação necessária.**

#### `codeql.yml` — **MANTÉM (sem modelos)**

**[FATO] Linha 5** — Comentário menciona `llama.cpp` submodule. Build-mode `none` não compila. **Nenhuma ação necessária.**

### 3. `check-coherence.py` — **ADAPTAÇÃO CRÍTICA**

#### Validações hardcoded de modelos legados (precisam remoção/adaptação):

| Linha   | Validação                        | Modelos Legados                                                                                                                          |
| ------- | -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 97-101  | `expect_hosted` (models-v1)      | `smollm2-360m-cpu-int4`, `smollm2-360m-dml-fp16-v2`, `smollm2-1.7b-cpu-int4`, `qwen35-0.8b`, `sd-turbo-fp16`                             |
| 204     | `routing_policy.h` DML allowlist | `smollm2-360m-dml-fp16-v2`                                                                                                               |
| 207     | Good message                     | `smollm2-360m-dml-fp16-v2`                                                                                                               |
| 828-831 | Tamanhos em `models.tsv`         | `lfm25-350m` (219 MB), `lfm25-1.2b-instruct` (696 MB), `qwen35-0.8b` (533 MB)                                                            |
| 858-869 | H9 scores (`expect_h9`)          | `lfm25-1.2b-instruct`, `lfm2-2.6b`, `lfm25-350m`, `llama32-3b`, `gemma4-e2b`, `lfm25-230m`, `lfm25-230m-qad`, `gemma3-270m`, `phi4-mini` |

#### Validações que **devem permanecer** (Ministral-only):

- Linha 828: `("ministral-3-3b-reasoning-2512-q4km", 2146)` — **MANTER**
- Catalogue withdrawn models (linhas 57-79) — `qwen25-coder-3b` já está withdrawn
- API routes, version, pins, bridge sources, autopilot ops, console gates, AGENTS.md map, benchmark summary, model-matrix vs CSV, model-matrix coverage, stale sizes, evidence files, links, CI gates

#### `routing_policy.h` — **MUDANÇA NECESSÁRIA NO CÓDIGO (fora do escopo deste agente)**

**[FATO] Linhas 305-306, 316** — `dml_text_model_ok_fn` hardcoded para `"smollm2-360m-dml-fp16-v2"`. Como o produto Ministral é **GGUF D3D12** (não DML/ORT), o DML allowlist deve ficar **vazio** ou ser removido. O `check-coherence.py` valida isso na linha 204. **Decisão do dono necessária:** remover routing DML totalmente ou deixar allowlist vazio.

### 4. Workflows de `bench`, `release`, `publish`

- **`release-research.yml`**: Remover (já coberto acima)
- **`release.yml`**: Não existe na worktree (existe em `llama.cpp/` submodule e `Pithos-ref/`)
- **`publish`**: Não existe
- **`bench`**: Não existe como workflow separado; benchmarks rodam via `generate-benchmark-summary.py` no `build-linux.yml`

## Evidências

```bash
$ ls /home/sco/Code/worktrees/ministral-cleanup/.github/workflows/
build-linux.yml  build-uwp.yml  codeql.yml  release-research.yml  sanitizers.yml

$ grep -r "lfm\|smollm\|qwen\|gemma\|llama\|phi\|ministral" /home/sco/Code/worktrees/ministral-cleanup/.github/workflows/ --include="*.yml"
# Apenas falsos positivos (llama.cpp path, xllama-appx artifact names)

$ grep -n "smollm2-360m-dml-fp16-v2\|expect_hosted\|expect_h9" /home/sco/Code/worktrees/ministral-cleanup/scripts/check-coherence.py
97:         "smollm2-360m-cpu-int4",
98:         "smollm2-360m-dml-fp16-v2",
99:         "smollm2-1.7b-cpu-int4",
100:         "qwen35-0.8b",
101:         "sd-turbo-fp16",
204:     if 'gpu_model == "smollm2-360m-dml-fp16-v2"' not in rp:
207:         good("dml allowlist = smollm2-360m-dml-fp16-v2")
828:         ("ministral-3-3b-reasoning-2512-q4km", 2146),
829:         ("lfm25-350m", 219),
830:         ("lfm25-1.2b-instruct", 696),
831:         ("qwen35-0.8b", 533),
858:         "lfm25-1.2b-instruct": (6, 8),
859:         "lfm2-2.6b": (7, 8),
860:         "lfm25-350m": (4, 8),
862:         "gemma4-e2b": (6, 8),
865:         "lfm25-230m": (1, 8),
866:         "lfm25-230m-qad": (1, 8),
867:         "gemma3-270m": (3, 8),
869:         "phi4-mini": (6, 8),
```

## Conclusão

### Workflows a **REMOVER** (1):

1. `release-research.yml` — propósito de pesquisa legada, zero valor para produto Ministral

### Workflows a **ADAPTAR** (1 direto, 1 indireto):

1. `build-linux.yml` — **Indireto**: adapta-se o `check-coherence.py` que ele executa (linha 200)
2. `build-uwp.yml` — **Indireto**: job `store` assina `manifest.json`; após B1 limpar o manifest, o próximo `workflow_dispatch` com `store_sku=true` assinará o manifest limpo automaticamente

### Workflows a **MANTER SEM MUDANÇAS** (3):

1. `build-linux.yml` (estrutura — só o check-coherence.py muda)
2. `sanitizers.yml`
3. `codeql.yml`

### `check-coherence.py` — **ADAPTAÇÃO OBRIGATÓRIA**

- Remover `expect_hosted` (linhas 96-104) — models-v1 não será mais usado
- Remover validação DML allowlist `smollm2-360m-dml-fp16-v2` (linhas 204-207) — produto é GGUF D3D12
- Remover tamanhos legados `lfm25-350m`, `lfm25-1.2b-instruct`, `qwen35-0.8b` (linhas 829-831) — manter só Ministral
- Remover `expect_h9` legados (linhas 858-869) — manter vazio ou só Ministral se houver H9
- **Decisão pendente do dono:** routing DML (`routing_policy.h`) — remover allowlist ou deixar vazio?

## Riscos / Não verificado

- `build-research-package.py` e testes associados (linhas 148-149, 184-185) — podem falhar se esperarem modelos legados; precisa verificação do agente B6
- `scripts/check-release-metadata.py` (linha 188) — pode validar metadados de release legados
- `routing_policy.h` DML allowlist — mudança de código necessária, fora do escopo deste agente (B4 ou dono)

## Anexos

- `notas/A3-para-orquestradora-ci-plan.md` — Lista de workflows a remover/adaptar + `check-coherence.py` adaptado
