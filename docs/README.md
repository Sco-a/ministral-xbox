# docs/

Technical notes and design decisions for Pithos.Xllama (Sco-a/ministral-xbox),
built on xllama by Gianluca Mazza and the Pithos frontend by benmaster82.

## Documentation principles

1. **One fact, one home (SSOT).** Every current fact has a single authoritative
   document. Other pages may explain a decision or quote a headline, but must
   **link** instead of maintaining a second table.
2. **Code wins over stale prose.** If a behaviour and a doc disagree, fix the
   doc in the same PR (or immediately after). CI gates numbers where automated
   (`generate-benchmark-summary.py --check`); narrative SSOT is human-owned.
3. **User vs operator vs engineer.** End-user steps live in `using-the-app.md` /
   `install-release.md`. Operator console harnesses live in runbooks. Structure
   and contracts live in `architecture.md` + domain SSOTs.
4. **Generated artefacts are not hand-edited.** Benchmark tables/charts come
   from raw evidence + policy; do not reflow them by hand.
5. **English only** for docs, code comments, and commit messages (project
   convention).

## Documentation ownership

| Concern                                                                                                 | Authoritative home                                                                                                                                                                                                                                        |
| ------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Product intent (console inference; MIT reuse; chat = demo; honest limits)                               | [positioning.md](./positioning.md)                                                                                                                                                                                                                        |
| Reuse of inference code in a game (core vs UWP split, caveats a studio owns)                            | [reuse-in-a-game.md](./reuse-in-a-game.md)                                                                                                                                                                                                                |
| System structure (modules, backends, KV, routing, provisioning, LAN)                                    | [architecture.md](./architecture.md)                                                                                                                                                                                                                      |
| Public C++ header API reference (no tok/s, no catalogue status)                                         | [sdk/](./sdk/) (numbers stay in [benchmarks.md](./benchmarks.md) / [model-matrix.md](./model-matrix.md))                                                                                                                                                  |
| Community forks (what was taken, what was not, and why)                                                 | [community-forks.md](./community-forks.md)                                                                                                                                                                                                                |
| Console API/writer/KV validation outcomes                                                               | [`../bench/results/2026-09-28-console-api-validation.json`](../bench/results/2026-09-28-console-api-validation.json), linked from model inventory/runbooks                                                                                                |
| Sideload warnings (Developer Mode, certificate, LAN, model licences)                                    | [before-you-sideload.md](./before-you-sideload.md)                                                                                                                                                                                                        |
| Narrative design decisions (why Xbox, upstream dual backend, session owner)                             | [design-decisions.md](./design-decisions.md); accepted ADRs stay in [adr/](./adr/)                                                                                                                                                                        |
| Demo capture provenance                                                                                 | [screenshots/README.md](./screenshots/README.md)                                                                                                                                                                                                          |
| Accepted structural decisions                                                                           | [adr/](./adr/), linked from architecture; accepted decisions remain immutable                                                                                                                                                                             |
| Raw performance evidence                                                                                | [`../bench/results/`](../bench/results/)                                                                                                                                                                                                                  |
| Comparison policy                                                                                       | [`../bench/benchmark-summary.json`](../bench/benchmark-summary.json)                                                                                                                                                                                      |
| Generated performance summary                                                                           | [benchmarks.md](./benchmarks.md) + [benchmarks-charts.html](./benchmarks-charts.html)                                                                                                                                                                     |
| Upstream Series S figures vs known hardware (effective bandwidth, published llama.cpp numbers)          | [benchmarks.md § GPU decode in context](./benchmarks.md#gpu-decode-in-context--known-hardware)                                                                                                                                                            |
| Bench methodology / CSV schema                                                                          | [`../bench/README.md`](../bench/README.md)                                                                                                                                                                                                                |
| Model catalogue (runtime downloads) + backend selection                                                 | [model-selection.md](./model-selection.md) (narrative) + [`../models.tsv`](../models.tsv) (data)                                                                                                                                                          |
| Full model inventory (tested / shipping / rejected, roles, H9, coding)                                  | [model-matrix.md](./model-matrix.md) (status SSOT; numbers still link to benchmarks.md)                                                                                                                                                                   |
| UWP/AppContainer constraints (§1–§13)                                                                   | [uwp-constraints.md](./uwp-constraints.md)                                                                                                                                                                                                                |
| Runtime NuGet pins                                                                                      | [recommended-config.md](./recommended-config.md) (narrative) + [`../uwp/packages.config`](../uwp/packages.config) (data)                                                                                                                                  |
| LAN HTTP protocol                                                                                       | [api-endpoint.md](./api-endpoint.md)                                                                                                                                                                                                                      |
| App gamepad UI (demo shell: chat, settings, images)                                                     | [using-the-app.md](./using-the-app.md)                                                                                                                                                                                                                    |
| Version / current product state                                                                         | [`../CHANGELOG.md`](../CHANGELOG.md) + [`../ROADMAP.md`](../ROADMAP.md)                                                                                                                                                                                   |
| User-facing app release notes                                                                           | [releases/](./releases/) (one file per cut; numbers still link to [benchmarks.md](./benchmarks.md))                                                                                                                                                       |
| Package identity / install & migration path                                                             | [install-release.md](./install-release.md) (user) + `AGENTS.md` Versioning (dev)                                                                                                                                                                          |
| Release readiness (dual SKU, licence matrix, App vs Game gate)                                          | [release-readiness.md](./release-readiness.md)                                                                                                                                                                                                            |
| Privacy policy (end-user draft)                                                                         | [privacy.md](./privacy.md)                                                                                                                                                                                                                                |
| Demo / screenshot capture and presentation edit                                                         | [`../scripts/capture-demo-video.sh`](../scripts/capture-demo-video.sh) + [`../scripts/edit-demo-video.sh`](../scripts/edit-demo-video.sh) + [`./screenshots/`](./screenshots/)                                                                                     |
| Agent / contributor quick map                                                                           | [`../AGENTS.md`](../AGENTS.md)                                                                                                                                                                                                                            |

The benchmark flow is intentionally one-way:

```text
raw CSV/JSONL evidence → comparison selectors → generated Markdown + dashboard
```

Run `python3 scripts/generate-benchmark-summary.py` after changing evidence or
selectors. CI runs it with `--check` and rejects drift. Dated
reports preserve interpretation and history; they are not current metric stores.

## Document index (paths only)

The ownership table above is the SSOT for _where facts live_. Below is only a
path checklist for discovery — descriptions are not repeated.

**Structure / product:** [positioning.md](./positioning.md) ·
[reuse-in-a-game.md](./reuse-in-a-game.md) ·
[architecture.md](./architecture.md) ·
[design-decisions.md](./design-decisions.md) ·
[using-the-app.md](./using-the-app.md) · [api-endpoint.md](./api-endpoint.md) ·
[model-selection.md](./model-selection.md) ·
[recommended-config.md](./recommended-config.md) · [sdk/](./sdk/)

**Constraints:** [uwp-constraints.md](./uwp-constraints.md) ·

**Ops / install:** [install-release.md](./install-release.md) ·
[before-you-sideload.md](./before-you-sideload.md) ·
[device-portal.md](./device-portal.md) · [windows-dev-vm.md](./windows-dev-vm.md) ·
[crossbuild-console.md](./crossbuild-console.md) (Windows host MSVC, or Linux → Xbox via uwp-crossbuild + openappx) ·
[console-validation-runbook.md](./console-validation-runbook.md) ·
[release-readiness.md](./release-readiness.md) · [privacy.md](./privacy.md) ·
[releases/v1.11.0.md](./releases/v1.11.0.md) ·
[releases/v1.10.0.md](./releases/v1.10.0.md) ·
[../bench/README.md](../bench/README.md)

**Evidence / history:** [benchmarks.md](./benchmarks.md) ·
[model-matrix.md](./model-matrix.md) ·
[../CHANGELOG.md](../CHANGELOG.md) · [../ROADMAP.md](../ROADMAP.md) ·

### Acceptable headline vs SSOT

| Kind of content                       | Allowed outside SSOT                                                                                                                              | Forbidden                                                                                                                                                     |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Product intent (console + reuse)      | One-liners that link [positioning.md](./positioning.md) and [reuse-in-a-game.md](./reuse-in-a-game.md)                                            | Claiming Microsoft affiliation / a game-runtime kit; inventing tok/s                                                                                          |
| Role / status one-liners              | Yes (e.g. README "default chat is <model>")                                                                                                       | Second full catalogue or perf table                                                                                                                           |
| Exact tok/s, peak RAM, speedups       | [benchmarks.md](./benchmarks.md) (generated) + raw `bench/results/`; README may quote a short Series S headline table that links here             | A second full perf table, or README / UI figures without a link to benchmarks.md                                                                              |
| Download / catalogue size             | Sum of `bytes` in `models.tsv`                                                                                                                    | Invented MB that drift from the catalogue                                                                                                                     |
| Hardware ceilings (GPU budget, etc.)  | [uwp-constraints.md](./uwp-constraints.md)                                                                                                        | Parallel ceilings elsewhere                                                                                                                                   |
| NuGet version pins                    | `uwp/packages.config` + recommended-config                                                                                                        | Parallel version tables                                                                                                                                       |
| Repo file tree                        | AGENTS.md (agents)                                                                                                                                | Full second tree in README                                                                                                                                    |
| Active priorities                     | [ROADMAP.md](../ROADMAP.md)                                                                                                                       | Repeating issue checklists or benchmark results                                                                                                               |
| Linux→Xbox package without Windows VM | [crossbuild-console.md](./crossbuild-console.md) (crossbuild launch observed 2026-08-08, uwp-crossbuild ≥ 0.5.1; product/measured path = CI MSVC) | Restating crossbuild launch status outside that SSOT, or claiming crossbuild bench/product parity (unproven: first boot, uptime)                              |

### Coherence check (automated)

```bash
python3 scripts/check-coherence.py   # code ↔ catalogue ↔ pins ↔ docs ↔ benchmarks
python3 scripts/generate-benchmark-summary.py --check
```

Both gates run in CI on every PR (`build-linux.yml`).

`check-coherence.py` fails closed on drift (default model, routing threshold,
NuGet pins, API routes, stale download sizes, H9 / Phase 10
evidence, generated decode headlines, broken doc links).