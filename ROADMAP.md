# xllama Roadmap

## Current product state

The current Developer Mode release is **1.11.2.x**. Its package uses the
`Pithos.Xllama` identity. It targets the Xbox One S; upstream Series S/X
results are historical context in the
[positioning guide](docs/positioning.md#series-x).
See the [release notes](docs/releases/v1.11.0.md),
[installation guide](docs/install-release.md), and [changelog](CHANGELOG.md)
for released and unreleased changes.

xllama targets local inference for games and AI assistants. The app provides
a gamepad UI and an opt-in LAN integration surface. The
[model matrix](docs/model-matrix.md) tracks catalogue status, and the
[benchmark summary](docs/benchmarks.md) holds measured performance.

## Current follow-up priorities

1. **Engineering consolidation.** 1.11 shipped. Finish the reproducibility,
   runtime and client validation work. Open follow-ups:
   - Chat fields that are ignored instead of refused
   - A per-request reasoning token budget
   - Unreachable upstream runtime repositories
2. **Agent clients on the LAN API.** The tool path reasons only
   when the model does, a request can switch reasoning with `reasoning_effort`,
   `chat_template_kwargs.enable_thinking` or Ollama `think`,
   native Ollama `/api/chat`, `/api/generate` and `/api/ps` are served while
   the console app keeps its model,
   `/api/catalog` lists the downloadable catalogue, and a replayed
   tool call renders before its result. Still open:
   - Multi-step agent runs measured on Series S at the larger context
   Routes and residency rules are in the
   [LAN API reference](docs/api-endpoint.md).
3. **Release readiness.** Use the [release readiness plan](docs/release-readiness.md)
   for the Store SKU, licence review and App vs Game decision. Developer Mode
   is the supported installation path.
4. **D3D12 performance optimization.** Focus on:
   - Prefill/decode latency optimization
   - Vision multimodal pipeline
   - Tool calling integration
   - Console validation gates
   - Performance tuning for Xbox One S

## Hardware-aware performance engineering

The [performance engineering program](docs/architecture.md) coordinates the
performance report, hardware measurements, technology decisions, and benchmark
methodology. The numbered phases below organize evidence; each owner retains
its approval and numerical gates.

| Phase                     | Prerequisite / owner                                                                                                                                 | Deliverable and acceptance                                                                                                                                                                                                                                                                                 |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0. Discovery and baseline | Fixed source, model, package, OS, designation and device receipt.                                                                                    | Trace the timed intervals end to end. Reproduce archived baselines and classify evidence by host, operator/device, replay and hypothesis. Preserve null, refused and failed runs.                                                                                                                          |
| 1. Runtime efficiency     | Attributable phase trace, CPU reference and fail-closed measurements.                                                                                | Separate model open and prefill. Account for timed and untimed GPU work. Evaluate one dispatch/barrier/residency change per paired campaign with numerical, cleanup and reset checks.                                                                                                                      |
| 2. Memory and storage     | Session admission and current per-process budgets.                                                                                                   | Test simultaneous requests, model swap, context growth, cancellation, allocation refusal and a subsequent successful session. Keep Reader/cache bounded; require native resident/streamed logits before target-device acceptance. Use A2/B512 fixed-trace controls, then separate CPU and GPU device runs. |
| 3. Modern inference       | Exact pin/patch review, tokenizer and architecture support, sufficient admitted memory.                                                              | Rank changes per workload. Compare source/reference logits, generation, draft acceptance, quality and resource cost. Include open chat and repetitive code in decoding decisions. Reject an optimization on a failed declared cell.                                                                        |
| 4. Adaptive execution     | Measured profiles, deterministic defaults, manual precedence and a bounded search.                                                                   | Compare threads, ubatch, layers and supported KV types on representative and hold-out prompts. Version results by device/driver/designation, package, model and budget. Exercise expired/unsupported profile and memory-pressure fallback.                                                                 |
| 5. Consolidation          | Candidate tests, exact Linux/Windows build status, independent review and target-device receipts.                                                    | Archive matched A/A noise and A/B effect, publish missing counters, restore defaults, and qualify each SKU. Keep fork credit and local patch exit conditions. Maintainer review governs any merge, release or promotion.                                                                                   |

## Xbox GPU acceleration program

Complete attributable profiling and the matched
device matrix. Review upstream or fork candidates
against the [GPU baseline](docs/architecture.md) and
[GGUF GPU decode gates](docs/uwp-constraints.md) before proposing promotion.

## Definition of done

Runtime changes require host tests, the relevant Windows CI builds, and
on-console validation for hardware-specific behavior. Store measured evidence
under `bench/results/` and update the owning document listed in the
[documentation index](docs/README.md). Merge through the
[main branch ruleset](docs/adr/0002-main-branch-governance.md).

The [historical roadmap](https://github.com/gianlucamazza/xllama/blob/0432640904fcace3d7649455f29dded87a814153/ROADMAP.md)
preserves earlier phase checklists and decisions.