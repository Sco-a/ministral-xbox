# Notas C6 → Orquestradora: Riscos de Segurança com Mitigação

> Resumo executivo para decisão da orquestradora. Base: `40-CRITICA/c6-seguranca.md`.

---

## Top 3 Riscos (ordenados por severidade residual)

### 1. Device Portal credentials = compromisso total do catálogo local

**Severidade:** Média (pré-existente, não introduzido pela purga)
**Descrição:** Quem tem `XBOX_USER`/`XBOX_PASS` (em `~/.config/xllama/xbox-env`) pode fazer upload de `LocalState/manifest.json` malicioso apontando para modelo arbitrário + sha256 matching. O app baixa, verifica sha256, promove. Assinatura do bundled manifest **não** protege o merge LocalState.
**Mitigação no plano:** Nenhuma (arquitetura do Device Portal). **Ação:** Documentar no `AGENTS.md` / `docs/device-portal.md` que credenciais Device Portal = admin do modelo. Rotacionar periodicamente.
**Decisão necessária:** Aceitar risco ou adicionar assinatura também no LocalState manifest (escopo extra).

### 2. `check-coherence.py` adaptação incompleta → falso senso de segurança

**Severidade:** Média (depende de execução correta da Fase 4.2)
**Descrição:** Script atual tem `expect_hosted` com 5 modelos legados, `expect_h9` com 10 modelos legados, DML allowlist `smollm2-360m-dml-fp16-v2`, stale sizes `lfm25-350m`/`lfm25-1.2b-instruct`/`qwen35-0.8b`. Se não adaptados **exatamente** conforme plano linhas 199-213, o check ou falha com erros falsos (bloqueia CI) ou passa silenciosamente checks obsoletos.
**Mitigação no plano:** Fase 4.2 obriga substituição completa do arquivo (830 linhas) pela versão adaptada do anexo A3. **Ação:** Verificar diff do `check-coherence.py` no PR antes de merge. Rodar localmente `python3 scripts/check-coherence.py` → deve retornar `ERR 0`.
**Decisão necessária:** Confirmar que anexo A3 está completo e testado.

### 3. Breaking change `/v1/embeddings` e `/v1/images/generations` sem migração

**Severidade:** Baixa (intencional, produto chat+visão only)
**Descrição:** Clientes LAN que usam embeddings ou image generation recebem 404. Não há rota de substituição nem modo compatibilidade.
**Mitigação no plano:** Atualizar `check-coherence.py` (remover checks desses endpoints), reescrever `docs/api-endpoint.md`, registrar no `CHANGELOG.md`. **Ação:** Comunicar breaking change no PR description e release notes.
**Decisão necessária:** Nenhuma — alinhado com objetivo "Ministral-only".

---

## Riscos Mitigados pela Purga (ganhos de segurança)

| Feature removida      | Surface eliminada                                                        | Ganho                             |
| --------------------- | ------------------------------------------------------------------------ | --------------------------------- |
| Diffusion (SD-Turbo)  | ONNX loading, TAESD VAE, image gen pipeline, prompt injection via params | ~3k LOC, dependência ONNX Runtime |
| ORT GenAI / DirectML  | ORT session, DML kernels, model discovery/pull API, backend routing      | ~5k LOC, dependência ORT + DML    |
| Embeddings            | `/v1/embeddings` endpoint, BGE-M3 model, dimensions validation           | ~1k LOC, endpoint attack surface  |
| MoE Streaming         | Expert cache, resident ops, distributed coordination                     | ~2k LOC, complex state machine    |
| Speculative Decoding  | Draft model, acceptance logic, extra KV                                  | ~1k LOC                           |
| LoRA Adapters         | Adapter loading, weight merging, dynamic rank                            | ~1k LOC, format parsing           |
| Research Channel      | Paper upload, Zenodo API, release bundle gen                             | ~2k LOC, external API calls       |
| Distributed Inference | Cross-device sharding, RPC                                               | ~1k LOC                           |

**Total estimado:** ~15k LOC removidos, 3 dependências pesadas (ORT, ONNX Runtime, DirectML) eliminadas.

---

## Checklist para a Orquestradora (antes de merge)

- [ ] `check-coherence.py` adaptado **completo** (diff mostra remoção de `expect_hosted`, `expect_h9` legados, DML allowlist, stale sizes)
- [ ] `docs/api-endpoint.md` reescrito sem `/v1/embeddings` e `/v1/images/generations`
- [ ] `CHANGELOG.md` registra breaking changes
- [ ] `build-uwp.yml` job `store` usa `secrets.XLLAMA_CATALOGUE_PRIVATE_KEY` corretamente (já está)
- [ ] `AGENTS.md` / `docs/device-portal.md` menciona que Device Portal credentials = admin do catálogo local
- [ ] PR roda `python3 scripts/check-coherence.py` → `ERR 0` localmente
- [ ] CI verde: `build-linux.yml`, `build-uwp.yml`, `sanitizers.yml`, `codeql.yml`

---

## Decisões Pendentes do Dono (já em `33-DECISOES-DO-DONO.md`)

Nenhuma decisão de segurança pendente. As decisões #1 (mmproj Q8_0), #2 (system prompt EN), #3 (routing_policy.h DML remove) são de produto/performance.

---

**Conclusão para a Orquestradora:** Purga reduz surface, nenhum risco novo introduzido. Dois riscos residuais pré-existentes (Device Portal = admin, check-coherence adaptação) requerem atenção operacional, não bloqueiam merge.
