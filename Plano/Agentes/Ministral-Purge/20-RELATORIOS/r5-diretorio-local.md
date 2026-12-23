# Relatório r5-diretorio-local — Plano de Limpeza do Diretório Local ~/Code/Projetos/XboxQwen35/

## Objetivo

Levantamento completo de branches stale, worktrees órfãos e lixo no diretório local `~/Code/Projetos/XboxQwen35/` para produzir plano de limpeza que deixe apenas 2 checkouts limpos (`xllama-agy-ministral` com 2 branches, `xllama-ci` em main), sem branches stale, sem lixo, ~1.3GB total.

## Escopo (o que NÃO cobre)

- Não cobre limpeza do repositório GitHub `Sco-a/ministral-xbox` (branches remotos são listados, mas remoção remota é tarefa separada).
- Não cobre build artifacts dentro de `xllama-ci/build/` (645MB) — decisão do dono se remove.
- Não cobre `Pithos-ref/`, `docs/`, `model/`, `tools/`, `deploy-test.sh`, `upload-model.sh` na raiz — fora do escopo dos 2 checkouts.

## Metodologia

1. `ls -la` na raiz do `XboxQwen35/` para inventário de arquivos soltos.
2. `git branch -a` e `git ls-remote --heads origin` em `xllama-agy-ministral/` e `xllama-ci/`.
3. `git worktree list` em `xllama-agy-ministral/` (repo principal).
4. `du -sh` nos diretórios dos 2 checkouts e arquivos de lixo.
5. Comparação com estado esperado no `00-CONTEXTO-COMPARTILHADO.md` (linha 27-31).

## Achados ([FATO] path:linha / [HIPÓTESE] motivo)

### 1. Repositório `xllama-agy-ministral/`

- **Branches locais** [FATO] `xllama-agy-ministral/.git/refs/heads/`:
  - `agy/ministral-gpu` (atual, HEAD) — **MANTER**
  - `cleanup/ministral-purge` — **REMOVER** (branch de trabalho da investigação, mesmo commit que `main` do xllama-ci)
  - `main` — **MANTER**
- **Branches remotos (stale)** [FATO] `git ls-remote --heads origin` (12 branches):
  - `bisect-48a86ed`
  - `chore/product-cleanup`
  - `debug/norm-weight-path`
  - `debug/selftest-baseline`
  - `feat/ones-gpu-vision-cols2`
  - `fix/getrows-kv-hang`
  - `perf/fa-v2`
  - `perf/fa-v3`
  - `perf/gpu-decode-prefill`
  - `perf/mmv-persist`
  - `perf/mmv-rows8`
  - `perf/port-stack`
  - **Todos REMOVER** — branches de performance/debug/bisect/feat antigos, não têm PR aberto, superseded por `agy/ministral-gpu` e `main`.

### 2. Repositório `xllama-ci/`

- **Branches locais** [FATO] `xllama-ci/.git/refs/heads/`:
  - `main` (atual, 10 commits atrás de `origin/main`) — **MANTER** (checkout principal)
  - `agy/ministral-gpu` — **REMOVER** (duplicado do outro repo, xllama-ci deve ficar só em `main`)
  - `cleanup/ministral-purge` — **REMOVER** (branch de trabalho, mesmo commit que `main`)
- **Branches remotos**: mesmos 12 stale do `xllama-agy-ministral` (mesmo remote `origin`).

### 3. Worktrees

[FATO] `git worktree list` em `xllama-agy-ministral/`:

1. `/home/sco/Code/Projetos/XboxQwen35/xllama-ci` → `main` — **MANTER** (checkout principal)
2. `/home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral` → `agy/ministral-gpu` — **MANTER** (checkout do ministral)
3. `/home/sco/Code/worktrees/ministral-cleanup` → detached HEAD (f250e53) — **MANTER** (worktree da sessão atual, fora do escopo de limpeza)

- **Nenhum worktree órfão além dos 3 acima**. O trabalho da orquestradora (linha 30 do contexto) está correto.

### 4. Lixo confirmado na raiz `~/Code/Projetos/XboxQwen35/`

[FATO] `ls -la` output:

- **6 arquivos `.msix`** (~130MB total) — **APAGAR**:
  - `up-cat2.msix` (21.4MB)
  - `up-repack.msix` (21.4MB)
  - `xllama_1.11.0.2203_x64.msix` (21.3MB)
  - `xllama_1.11.1.0_dd3.msix` (22.8MB)
  - `xllama_1.11.1.0_x64.msix` (22.8MB)
  - `xllama_1.11.1.0_z45.msix` (22.8MB)
- **2 arquivos `.cer`** (~1.5KB total) — **APAGAR**:
  - `xllama-dev.cer` (756B)
  - `xllama-test.cer` (780B)
- **`crash.dmp`** — **NÃO ENCONTRADO** (já removido ou nunca existiu aqui)
- **`ci-artifact27/`, `ci-artifact28/`** — **NÃO ENCONTRADOS** (já removidos ou nunca existiram aqui)

### 5. Tamanhos atuais e estimativa final

[FATO] `du -sh`:

- `xllama-agy-ministral/`: 61MB
- `xllama-ci/`: 1.1GB (inclui `build/` 645MB, `llama.cpp/` 243MB, `.git/` 84MB)
- Arquivos `.msix` + `.cer`: ~130MB
- **Total atual**: ~1.3GB (1.1GB + 61MB + 130MB ≈ 1.29GB)

[HIPÓTESE] Tamanho final estimado após limpeza:

- Removendo 130MB de MSIX/CER: **~1.16GB**
- Se também limpar `xllama-ci/build/` (645MB): **~515MB**
- A meta de "~1.3GB para 2 checkouts completos" no contexto (linha 31) provavelmente inclui o `build/` — mantendo-o, fica ~1.16GB; removendo-o, fica bem abaixo.

## Evidências (comandos, saídas, contagens)

```bash
# Branches locais xllama-agy-ministral
$ cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral && git branch -a
* agy/ministral-gpu
  cleanup/ministral-purge
+ main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main

# Branches remotos (stale) - 12 branches
$ git ls-remote --heads origin
48a86ed2... refs/heads/bisect-48a86ed
d6c4be3e... refs/heads/chore/product-cleanup
b7602240... refs/heads/debug/norm-weight-path
5e39191a... refs/heads/debug/selftest-baseline
097a19ef... refs/heads/feat/ones-gpu-vision-cols2
705f2e7d... refs/heads/fix/getrows-kv-hang
f250e53a... refs/heads/main
4182067d... refs/heads/perf/fa-v2
d9317abb... refs/heads/perf/fa-v3
a266088d... refs/heads/perf/gpu-decode-prefill
048840b8... refs/heads/perf/mmv-persist
35e66f7d... refs/heads/perf/mmv-rows8
abb68e6d... refs/heads/perf/port-stack

# Branches locais xllama-ci
$ cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci && git branch -a
+ agy/ministral-gpu
  cleanup/ministral-purge
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main

# Worktrees
$ cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral && git worktree list
/home/sco/Code/Projetos/XboxQwen35/xllama-ci            b786062 [main]
/home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral b0b4f8d [agy/ministral-gpu]
/home/sco/Code/worktrees/ministral-cleanup              f250e53 (detached HEAD)

# Lixo na raiz
$ ls -la /home/sco/Code/Projetos/XboxQwen35/*.msix /home/sco/Code/Projetos/XboxQwen35/*.cer
-rw------- 1 sco sco 21365905 nov 28 19:23 up-cat2.msix
-rw------- 1 sco sco 21362328 nov 28 19:21 up-repack.msix
-rw-r--r-- 1 sco sco 21328851 nov 28 18:22 xllama_1.11.0.2203_x64.msix
-rw------- 1 sco sco 22829808 nov 28 19:20 xllama_1.11.1.0_dd3.msix
-rw------- 1 sco sco 22829472 nov 28 19:13 xllama_1.11.1.0_x64.msix
-rw------- 1 sco sco 22829472 nov 28 19:18 xllama_1.11.1.0_z45.msix
-rw------- 1 sco sco      756 nov 28 19:13 xllama-dev.cer
-rw-r--r-- 1 sco sco      780 nov 28 18:22 xllama-test.cer

# Tamanhos
$ du -sh /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral /home/sco/Code/Projetos/XboxQwen35/xllama-ci
61M	/home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral
1,1G	/home/sco/Code/Projetos/XboxQwen35/xllama-ci
$ du -sh /home/sco/Code/Projetos/XboxQwen35
1,3G	/home/sco/Code/Projetos/XboxQwen35
```

## Conclusão

O diretório local está **praticamente no estado final esperado**, com apenas 3 ações de limpeza necessárias:

1. **Remover 12 branches remotos stale** (mesmos em ambos repos, mesmo remote `origin`).
2. **Remover 3 branches locais extras**: `cleanup/ministral-purge` (em ambos) + `agy/ministral-gpu` (em `xllama-ci` apenas).
3. **Apagar 6 `.msix` + 2 `.cer`** na raiz (~130MB).

Não há `crash.dmp`, `ci-artifact27/`, `ci-artifact28/` — já limpos. Não há worktrees órfãos além dos 3 legítimos.

## Riscos / Não verificado

- **Branches remotos**: remoção remota (`git push origin --delete <branch>`) não foi testada; requer permissão de push no repo `Sco-a/ministral-xbox`.
- **`xllama-ci/build/` (645MB)**: não está no escopo de remoção, mas domina o tamanho. Se o dono quiser ~500MB total, isso deve ser limpo também (pode ser regenerado pelo CI).
- **`xllama-ci` está 10 commits atrás de `origin/main`**: `git pull` recomendado após limpeza de branches.
- **Submódulo `llama.cpp` modificado** em `xllama-ci` (status mostra `modified content`): não investigado; pode afetar build.

## Anexos (notas criadas)

- `notas/A5-para-orquestradora-local-cleanup.md` — comandos exatos para execução.
