# Design decisions

Why xllama is built the way it is. Accepted, dated decisions live in [adr/](adr/). Structure
lives in [architecture.md](architecture.md). This page is the narrative that used to sit on the
README.

## Why Xbox One S?

This fork targets the console the project runs on: an Xbox One S in Developer Mode. The UWP
sandbox has fixed memory and storage budgets ([uwp-constraints.md](uwp-constraints.md)), so the
design is shaped by them: one resident model, on-demand catalogue downloads, and a KV
snapshot pool with a byte cap.

## Why llama.cpp only?

This fork ships one backend: llama.cpp with GGUF, using D3D12 GPU layers on the console. The
upstream ORT GenAI/DirectML lane was removed. One backend means one sampler chain
(`sampler_chain.h`), one decode loop (`decode_loop.h`) and one prompt-budget home
(`prompt_budget.h`), so the CLI, the GUI and the LAN API cannot drift apart.

GGUF layers run on the d3d12 backend when the catalogue places them there
(`gpu_layers`); `gguf_gpu_layers.txt` overrides it for an operator, and `0` forces the CPU.
Logit-parity policy: [ADR 0010](adr/0010-logit-parity-reference-spread.md).

## Why single session owner?

Two models do not fit the console budget together ([uwp-constraints.md](uwp-constraints.md)
§7). Two models = OOM. One process-wide resident session makes this an invariant, not a
per-surface convention. GUI and API resolve the same load through
[ADR 0007](adr/0007-session-spec.md) and share a compute permit
([ADR 0008](adr/0008-process-compute-admission.md)).

## Why token-budget, not chars-per-token?

A chars-per-token estimate is not a safe stand-in for a token count: being wrong truncates the
reply or drops history that would have fit. The estimate survives only for routing, where being
wrong costs a decision, not an answer.

## Why consolidate duplicated loops?

Every copy in this codebase has eventually disagreed — silently. `decode_loop.h` and
`sampler_chain.h` are each the single home of their decision.
