# Comandos de Limpeza — Diretório Local ~/Code/Projetos/XboxQwen35/

> Gerado por A5 (r5-diretorio-local). Executar **na ordem** após confirmar com o dono.
> Requer: permissão de push no `origin` (GitHub `Sco-a/ministral-xbox`) para apagar branches remotos.

---

## 1. Apagar branches remotos stale (12 branches)

```bash
# Em qualquer dos dois repos (mesmo remote origin)
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral

# Dry-run: lista o que seria apagado
git push origin --delete \
  bisect-48a86ed \
  chore/product-cleanup \
  debug/norm-weight-path \
  debug/selftest-baseline \
  feat/ones-gpu-vision-cols2 \
  fix/getrows-kv-hang \
  perf/fa-v2 \
  perf/fa-v3 \
  perf/gpu-decode-prefill \
  perf/mmv-persist \
  perf/mmv-rows8 \
  perf/port-stack
```

> **Nota**: `main` NÃO está na lista. `agy/ministral-gpu` não existe no remote (só local).

---

## 2. Apagar branches locais extras

### Em `xllama-agy-ministral/`

```bash
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral
git branch -d cleanup/ministral-purge   # já merged em main/agy/ministral-gpu
```

### Em `xllama-ci/`

```bash
cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci
git branch -d cleanup/ministral-purge
git branch -d agy/ministral-gpu         # duplicado; xllama-ci fica só em main
```

> Se `git branch -d` falhar (não merged), usar `-D` (force) após confirmar.

---

## 3. Apagar lixo na raiz (6 .msix + 2 .cer ≈ 130MB)

```bash
cd /home/sco/Code/Projetos/XboxQwen35
rm -f \
  up-cat2.msix \
  up-repack.msix \
  xllama_1.11.0.2203_x64.msix \
  xllama_1.11.1.0_dd3.msix \
  xllama_1.11.1.0_x64.msix \
  xllama_1.11.1.0_z45.msix \
  xllama-dev.cer \
  xllama-test.cer
```

---

## 4. (Opcional) Atualizar xllama-ci para origin/main

```bash
cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci
git pull --ff-only origin main
```

---

## 5. (Opcional) Limpar build/ se quiser reduzir de ~1.16GB para ~515MB

```bash
cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci
rm -rf build
# Regenera no próximo build CI ou local: cmake --preset=ones-gpu && cmake --build build
```

---

## 6. Verificação pós-limpeza

```bash
# Branches locais restantes
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral && git branch
# Esperado: agy/ministral-gpu, main

cd /home/sco/Code/Projetos/XboxQwen35/xllama-ci && git branch
# Esperado: main

# Branches remotos restantes
git ls-remote --heads origin
# Esperado: apenas main

# Worktrees
cd /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral && git worktree list
# Esperado: 3 worktrees (xllama-ci, xllama-agy-ministral, ministral-cleanup)

# Tamanho final
du -sh /home/sco/Code/Projetos/XboxQwen35/xllama-agy-ministral /home/sco/Code/Projetos/XboxQwen35/xllama-ci
# Esperado: ~61M + ~1.1G (ou ~515M se build/ removido)

# Lixo na raiz
ls -la /home/sco/Code/Projetos/XboxQwen35/*.msix /home/sco/Code/Projetos/XboxQwen35/*.cer 2>/dev/null || echo "OK: nenhum .msix/.cer restante"
```

---

## Resumo do que fica

| Item                    | Estado final                                     |
| ----------------------- | ------------------------------------------------ |
| `xllama-agy-ministral/` | 2 branches locais (`agy/ministral-gpu`, `main`)  |
| `xllama-ci/`            | 1 branch local (`main`)                          |
| Remote `origin`         | 1 branch (`main`)                                |
| Worktrees               | 3 (2 checkouts + 1 sessão)                       |
| Raiz `XboxQwen35/`      | Sem `.msix`, `.cer`, `crash.dmp`, `ci-artifact*` |
| Tamanho total           | ~1.16GB (ou ~515MB sem `build/`)                 |
