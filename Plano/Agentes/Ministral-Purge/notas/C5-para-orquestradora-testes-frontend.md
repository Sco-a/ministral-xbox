# C5 → Orquestradora: Cenários de Teste UWP para Priorização

## Resumo Executivo

Após purga para Ministral-only, **5 áreas críticas** exigem validação manual no console Xbox One S. Unit tests cobrem lógica dinâmica, mas **vision/mmproj, manifest merge, LAN API real, KV-reuse e selftest 61/61** só validam no hardware.

---

## 1. Unit Tests a Adaptar (8 arquivos — prioridade ALTA, automatizável)

| Arquivo                      | Mudança Principal                                                | Critério Pronto                                               |
| ---------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------- |
| `test_chat_prompt.cpp`       | Remover casos legados; **add caso system prompt EN**             | Template Ministral + `[THINK]` tags + system prompt em inglês |
| `test_reasoning_control.cpp` | Só Ministral `[THINK]/[/THINK]`; remover thinking levels legados | Reasoning ON/OFF + budget cap (C5) passa                      |
| `test_tool_proposal.cpp`     | Tool calling nativo Ministral; remover schemas legados           | Tool proposal parse + execução + resultado                    |
| `test_routing_policy.cpp`    | **Remover DML/ORT/embedding logic**; só GGUF D3D12 routing       | Roteamento correto para Ministral (gguf, 99 layers)           |
| `test_app_settings.cpp`      | Casos genéricos só; sampling/n_predict/KV com 1 modelo           | Override persiste, UI mostra model/user/default               |
| `test_debug_dashboard.cpp`   | Casos genéricos; remover probes multi-modelo                     | Dashboard carrega métricas Ministral                          |
| `test_model_provision.cpp`   | IDs genéricos; download/verify Ministral                         | Provisioning via models.tsv + manifest + LocalState           |
| `test_manifest_merge.cpp`    | IDs genéricos; merge per-entry (replace/append/keep)             | Bundled 1 modelo + LocalState custom = 2 no picker            |
| `test_models_tsv.py`         | Catálogo 3 linhas (Reasoning, Reasoning.mmproj, Instruct)        | Parse correto, mmproj anexado ao base                         |

**Estimativa:** 2-3h para adaptar + rodar `pytest`/`unittest` local.

---

## 2. Validação Manual no Console — CRÍTICA (ordem de prioridade)

### 🔴 PRIORIDADE 1: Vision/mmproj Bundled no MSIX

**Por que:** Unit test **não consegue** testar `vision_load(gguf, mmproj)` — requer GPU D3D12 + mmproj físico (448 MB Q8_0).
**Cenários:**

- [ ] Instalar MSIX limpo → enviar imagem + prompt → embedding visão gerado correto
- [ ] Vision + reasoning simultâneo (`thinking=true`) → `[THINK]` tags preservadas
- [ ] mmproj Q8_0 carrega sem erro (não F16) — Decisão #1 confirmada
- [ ] Modelo sem mmproj (Instruct) → erro gracioso "vision not supported"

### 🔴 PRIORIDADE 2: Model Picker + LocalState Manifest Merge

**Por que:** Merge per-entry (replace/append/keep) é lógica complexa com Device Portal; só console testa upload real.
**Cenários:**

- [ ] Fresh install: 1 modelo (Ministral Instruct) no picker
- [ ] Upload `manifest.json` via Device Portal com `ministral-3-3b-reasoning-2512-q4km` → 2 modelos no picker
- [ ] Upload mesmo nome (Instruct) com parâmetros diferentes → LocalState prevalece
- [ ] LocalState JSON inválido → log erro, usa bundled, não crash

### 🔴 PRIORIDADE 3: LAN API Endpoints Reais

**Por que:** `/v1/embeddings` removido (deve 404), `/v1/chat/completions` vision/tools, rate limit — só console valida rede real.
**Cenários:**

- [ ] `GET /v1/models` → `[{id: "ministral-3-3b-instruct-2512-q4km", ...}]`
- [ ] `POST /v1/chat/completions` texto → streaming, template Ministral, reasoning tags
- [ ] `POST /v1/chat/completions` vision → mmproj carrega, resposta coerente
- [ ] `POST /v1/chat/completions` tool calling → tool proposal parse + exec
- [ ] `POST /v1/embeddings` → **404/410** (feature removida)
- [ ] Rate limit headers + comportamento sob carga

### 🔴 PRIORIDADE 4: Settings Persistência + KV-Reuse

**Por que:** KV toggle afeta `llama_context` persistente; só logs console confirmam.
**Cenários:**

- [ ] Override sampling (temp 0.15→0.7) → persistido, usado na inferência
- [ ] n_predict override thinking tier (1024→512) → respeitado
- [ ] KV toggle ON → logs mostram `llama_context` reuse; OFF → novo context
- [ ] EP routing disabled para GGUF → UI grayed

### 🔴 PRIORIDADE 5: Selftest 61/61 (Gate Final)

**Por que:** Gate de coerência do Plano (Fase 10.2) — **obrigatório para PR merge**.
**Cenários:**

- [ ] `scripts/validate-console.sh` → 61/61 pass
- [ ] Texto greedy idêntico à referência
- [ ] Embeddings visão corretos (se vision testado)
- [ ] Tool call parseado corretamente

---

## 3. Testes que PODEM Ficar para Depois (P2/P3)

| Área                                 | Motivo                              |
| ------------------------------------ | ----------------------------------- |
| `bench/results/` limpeza             | Pós-merge, Fase 8/10                |
| `bench/README.md` reescrita          | Documentação, não bloqueia CI       |
| `docs/console-validation-runbook.md` | Reescrita baseada em validação real |
| Load testing LAN API                 | Não é gate de produto               |

---

## 4. Dependências Entre Cenários

```
MSIX build (CI)
    → Instala no console
        → PRIORIDADE 1 (vision) + PRIORIDADE 2 (manifest merge)
            → PRIORIDADE 3 (LAN API usa modelos do picker)
                → PRIORIDADE 4 (settings persiste)
                    → PRIORIDADE 5 (selftest 61/61)
```

**Bloqueador:** MSIX deve ser assinado (`build-uwp.yml` com `store_sku=true`) para Device Portal aceitar. Sem MSIX assinado, **nada valida no console**.

---

## 5. Recomendação para Orquestradora

1. **Parallelizar:** Unit tests (8 arquivos) + `check-coherence.py` adaptação podem rodar **agora** no worktree.
2. **Sequenciar:** Console validation **só após** MSIX assinado disponível (CI `build-uwp.yml` verde + artifact).
3. **Focar:** Prioridade 1-3 são **bloqueadoras de produto** — se vision falha, ou manifest merge quebra, ou LAN API retorna lixo, o produto não funciona.
4. **Documentar:** Cada validação manual → screenshot/log → anexar em `docs/console-validation-runbook.md` (Fase 3.2 reescrita).

---

## 6. Checklist de Entrega C5

- [x] Relatório `c5-testes-frontend.md` com achados, cenários, riscos
- [x] Esta nota `C5-para-orquestradora-testes-frontend.md` com priorização
- [ ] Unit tests adaptados (B6 executa)
- [ ] Validação manual console (Fase 10 executa)

**Próxima ação da orquestradora:** Disparar B6 (testes) para adaptar unit tests AGORA; agendar Fase 10 console validation pós-CI verde.
