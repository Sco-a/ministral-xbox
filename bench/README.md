# bench/

Benchmark suite for xllama. Results are stored as CSV files in `results/`.
Supported on Xbox One S Developer Mode. The project measures on One S.

## Probe list

Headless tok/s is the model bench (`bench.flag` / `xllama-cli`). The platform
probes are:

| Probe                  | Flag / CLI                   | What it measures                                |
| ---------------------- | ---------------------------- | ----------------------------------------------- |
| tok/s                  | `bench.flag`                 | Model prefill and decode throughput             |
| membw                  | `membw.flag` / `--membw`     | CPU STREAM DRAM ceiling                         |
| diskbw                 | `diskbw.flag` / `--diskbw`   | NVMe sequential and random read                 |
| ramceil                | `ramceil.flag` / `--ramceil` | Heap commit ceiling                             |
| gpubw                  | `gpubw.flag` / `--gpubw`     | D3D12 STREAM over VRAM                          |
| gpugemv                | `gpugemv.flag` / `--gpugemv` | Q4_K GEMV density                               |
| gpustep                | `gpustep.flag` / `--gpustep` | GGUF GPU decode step probe                      |
| d3d12 backend selftest | `d3d12be.flag`               | MUL_MAT, GET_ROWS, ADD, ROPE vs the CPU backend |

Headers, kill gates and schemas: [architecture.md § Probe suite](../docs/architecture.md#probe-suite-bandwidth-heap-disk-gpu).

## Single source of truth

- `results/*.csv` and `results/*.jsonl` are the immutable measured evidence.
  A selector `source` may be a top-level file or a campaign path such as
  `2026-12-22-ministral-validation/ministral-3-3b-reasoning-2512-q4km-cpu-t6.csv`.
- `benchmark-summary.json` declares which atomic run represents each comparison
  row; it contains metadata and selectors, never copied metric values.
- `docs/benchmarks.md` and `docs/benchmarks-charts.html` contain generated blocks.
  Refresh them with `python3 scripts/generate-benchmark-summary.py`.
- CI runs the same command with `--check`; a result or selection-policy change
  cannot merge while either published surface is stale.

Never combine the best prefill, decode, or RAM values from different CSV rows.
Add a row to `benchmark-summary.json` when a newly measured configuration should
appear in the consolidated comparison.

When a PR changes the decode loop, prefill or a sampler chain
(`src/bridge/decode_loop*.h`, `src/bridge/inference.cpp`,
`src/bridge/session.cpp`, `src/bridge/sampler_chain.h`),
re-measure the headline models on the release package before that release ships,
and record the run under `bench/results/`. A host run or an earlier package's
numbers do not cover the change.

The CSV validator rejects duplicate headers, short or long rows, non-finite
metrics (including NaN and infinity), negative metrics, and invalid integer
settings. Historical schemas, single-field comment lines and empty optional cells
remain supported. Passing this structural check does not verify provenance or
reproduce a measurement.

## Methodology

- **Prompts**: fixed prompts in `bench/prompts/` (same across all runs for comparability).
- **Runs**: warmup run 1 (cold start) is discarded; runs 2..N are each recorded **individually** with a `run_index` column, not pre-averaged in the driver. `bench-xbox-gguf.sh --runs` defaults to 4 → 3 recorded measurement runs. `scripts/generate-benchmark-summary.py` derives the median and the decode min–max spread from the recorded runs; the previous behaviour appended a single median row, which destroyed the spread needed to tell a real change from run-to-run noise. A selector that resolves to only one row (every row written before this change) is reported as-is and marked _single run_ in the generated table.
- **Metrics**:
  - `prompt_tok_s`: tokens/second during prompt processing
  - `decode_tok_s`: tokens/second during generation (excluding prompt)
  - `peak_ws_mb`: peak working set / RSS in MiB
  - `load_ms`: elapsed model-open call in milliseconds. GGUF times `llama_model_load_from_file`; context creation, LoRA attachment, tokenization and prefill follow it. With mmap, later page faults are charged to the phase that touches those pages. GGUF packages built before this change, including the v1.11.0.0 release package 1.11.0.2203 and later `main` CI packages, used `llama_perf_context().t_load_ms`, which extends into the first evaluated batch. Compare those historical load figures only with the same implementation and prompt/batch settings.
  - `gpu_mem_mb` / `gpu_budget_mb`: per-process GPU memory CurrentUsage/Budget after model load (`QueryVideoMemoryInfo`, LOCAL segment); 0 on CPU-only runs and Linux builds
  - `n_prompt_tok`: prefill token count actually measured. Without it a row cannot be compared with one taken at another prompt length.
  - `n_gen_tok`: tokens actually generated. **Not** the requested `n_predict`: generation is capped by the context window (`prompt + new <= n_ctx`) and can stop early on EOG.
  - `run_index`: which recorded repetition of a configuration this row is. Written by the device from `bench_run_index.txt`. `0` = a single-run / legacy measurement; a non-zero value marks one of several repeats the summary aggregates into a median + spread.
- **CSV schema**: `model,quant,backend,n_ctx,n_threads,prompt_tok_s,decode_tok_s,peak_ws_mb,load_ms,gpu_mem_mb,gpu_budget_mb,n_prompt_tok,n_gen_tok,max_length,host,date,run_index,prefill_ms,ttft_ms`

  `backend` is `d3d12` for llama.cpp rows (`d3d12` = GGUF layers on the d3d12 backend, host tag `-gN`). `cpu` for Linux builds (llama.cpp path).

  `prefill_ms` is prompt-processing duration. `ttft_ms` is measured from prefill start until the first generated token is ready; zero means that no token was produced. The fields are appended after `run_index` to preserve positional compatibility with older bench scripts.

  A hung or timed-out run is recorded explicitly. `bench-xbox-gguf.sh` no longer skips a timeout and exits 0 with fewer rows than requested. The harness writes a row whose `host` carries `-timeout`, `-stall`, or `-hung`, then exits non-zero. `scripts/generate-benchmark-summary.py` ignores those hosts so a hang cannot enter a median. The in-app watchdog (default 180 s of no prefill or decode progress; 0 disables) logs the phase and position and writes `inference-stall.txt` so the last log line identifies where the run stuck. Cadence and timeout are portable: CLI flags, env vars (`XLLAMA_DECODE_PROGRESS_EVERY`, `XLLAMA_DECODE_PROGRESS_MS`, `XLLAMA_INFER_STALL_TIMEOUT_S`, `XLLAMA_BENCH_TIMEOUT_S`), and optional `bench_stall_timeout.txt` / `bench_decode_progress_every.txt` / `bench_decode_progress_ms.txt`. See `include/xllama/inference_progress.h`.

  A headline throughput claim also requires the exact model file size and quantization, fixed context/prompt/sampling settings, one discarded warm-up, and at least three recorded runs after a stable thermal state. Report the median and min–max spread, never the best row. Measure power externally at the console/UPS outlet and record idle, prefill, sustained decode watts, wattmeter model/firmware, sampling interval, ambient temperature, and the thermal-equilibrium rule in a sidecar report. Generate and validate the sidecar with `scripts/write-benchmark-sidecar.py`; validate raw CSVs with `scripts/validate-benchmark.py`. The schema-1 sidecar writer and validator share one validation policy: model, quantization, build, hardware, thermal rule and wattmeter identifiers must be non-empty; both hashes must be lowercase SHA-256; byte size, context and power sampling interval must be positive integers. Run counts must be integers meeting the warm-up/repetition minimum above. Sampling must be a JSON object without non-finite values; ambient temperature and power readings must be finite numbers, and power readings non-negative. Booleans do not qualify as numeric measurements or counts. Validation checks metadata, not whether a run actually happened or reached thermal equilibrium; retain the underlying raw evidence for review.

**Backend field values**:

- `d3d12`: UWP build (GGUF on D3D12 backend). Compile-time label; the runtime execution provider on Xbox One S is D3D12.
- `cpu`: Linux build (llama.cpp path).

## App settings (console validation)

Modern Xbox settings for routing: [`configs/settings-modern.json`](configs/settings-modern.json).
Upload via Device Portal or see [`docs/recommended-config.md`](../docs/recommended-config.md).

## Running benchmarks

### Xbox AI Benchmark (XAB)

Use the XAB wrapper to run the standard One S Developer Mode profile across one or more provisioned models. It composes the existing console harness and keeps one raw CSV per model; it does not publish a headline without a valid sidecar.

```bash
source ~/.config/xllama/xbox-env
./scripts/run-xab.sh --models ministral-3-3b-reasoning-2512-q4km --include text,kv,h9 --out bench/results/xab-2026-12-22
```

Use `--dry-run` to inspect the exact commands without contacting the console. The output manifest records the profile, prompt and requested repetitions.

### Hardware identity for new text campaigns

The text harness requires `--hardware xbox-one-s` (or `XLLAMA_BENCH_HARDWARE`). This is an explicit operator declaration, not hardware detection. New text rows carry `xbox-one-s-declared`, followed by the existing configuration tags. The package reads `bench_hardware.txt`; absent or invalid values produce `xbox-unknown`. The harness rejects a missing/mismatched echo, including old packages that still hardcode Series S. It removes the declaration on normal exit. This knob is disposable invocation state: every invocation replaces any preexisting value and deletes the file on exit. After a killed harness, remove the knob before a manual run.

### Xbox One S (automated)

```bash
source ~/.config/xllama/xbox-env
./bench-xbox-gguf.sh ministral-3-3b-reasoning-2512-q4km --hardware xbox-one-s --runs 3 --out bench/results/phase1-cpu.csv
```

`--threads N` swaps in `bench/configs/genai_config-threads-N.json`; `--gpu-sample` records GPU engine/memory telemetry on D3D12 rows. `--ctx N` and `--n-predict N` override the engine defaults (2048 / 512) via `bench_ctx.txt` / `bench_npredict.txt`; 0 keeps the default. `--prompt FILE` and `--out FILE` select the prompt and the results CSV. `--timeout S` (or `XLLAMA_BENCH_TIMEOUT_S`, default 300) is the harness wait for `bench-result.csv.done`. `--stall-timeout S`, `--decode-progress-every N`, and `--decode-progress-ms MS` upload the in-app watchdog / progress knobs.

### Xbox One S — prompt-length sweep

`scripts/bench-prompt-sweep.sh` drives `bench-xbox-gguf.sh` across a set of synthetic prompt lengths, one CSV row per point:

```bash
source ~/.config/xllama/xbox-env
./scripts/bench-prompt-sweep.sh --tokens "150 300 550 800 1100 1600" --runs 4 \
  --out bench/results/phase12-d3d12-crossover.csv
```

### Xbox One S — multi-turn TTFT (KV-cache reuse)

Measures the KV-reuse win: turn-2 prefill **with reuse** (append only the new turn) vs the **cold** baseline (full re-prefill of the 2-turn context), on one persistent session. Triggered when `bench_turns.txt` is present in LocalState (its content = the turn-2 user prompt; `prompt.txt` = turn 1). Upload both plus `model.txt` and `bench.flag`, then fetch `bench-kv-result.csv`:

`scripts/bench-xbox-kv.sh` drives this end-to-end (upload, restart, poll, fetch); the manual `curl` recipe it replaced is no longer needed:

```bash
source ~/.config/xllama/xbox-env
./scripts/bench-xbox-kv.sh ministral-3-3b-reasoning-2512-q4km \
  --hardware xbox-one-s --prompt bench/prompts/standard-512.txt \
  --runs 2 --out bench/results/my-kv.csv
```

The driver requires `--hardware xbox-one-s` (or `XLLAMA_BENCH_HARDWARE`). It uploads `bench_hardware.txt` and `bench_gpu_layers.txt`; `--gpu-layers N` requests GGUF offload (default `99`, GPU). The KV session receives that layer count, and its CSV host uses the shared `-declared` hardware label plus `-gN` for a positive GPU request. This is an operator declaration and requested configuration, not detected hardware or proof of GPU execution. Missing/invalid manual hardware declarations produce `xbox-unknown`. Both invocation-owned knobs are removed on normal exit; after a killed harness, remove them before a manual run. Use `--dry-run` to inspect these settings without console credentials or network requests.

Schema: `model,prefill1_ms,n_p1,prefill2_reuse_ms,n_p2_reuse,prefill2_cold_ms,n_p2_cold,speedup,decode_tok_s,n_ctx,host,date`.
`speedup = prefill2_cold_ms / prefill2_reuse_ms` is the headline number.

### Xbox One S — deterministic capability suite (H9)

`scripts/eval-xbox-models.sh` sends the fixed tasks in `bench/eval/phase7-h9.json` through the app's OpenAI-compatible LAN endpoint. It pins temperature 0 / seed 42 and records output, usage, latency and the machine-checkable verdict for every task:

```bash
source ~/.config/xllama/xbox-env
./scripts/validate-api.sh spike   # H9 needs the LAN API; bench mode never binds the port
./scripts/eval-xbox-models.sh \
  --models ministral-3-3b-reasoning-2512-q4km \
  --out bench/results/<date>-h9.jsonl
```

The script truncates `--out` before writing, so always write a new dated file. The published H9 column reads only the canonical file named by `quality.source` in `bench/benchmark-summary.json` (currently `results/2026-09-30-h9-rescore.jsonl`), and `scripts/check-coherence.py` pins its scores.

The suite covers Italian, arithmetic, JSON extraction, grounded QA, constrained summarisation, translation, multi-turn memory and abstention. It is a compact promotion gate, not a general-purpose model benchmark; preserve the task corpus unchanged when comparing new candidates to the committed baseline.

**Scorer limits.** Scoring is regex over the response text, so a semantically wrong answer that contains the required tokens can pass.

### Linux host — standard benchmarks (informational, #597)

`scripts/eval-host-standard.py` scores a GGUF on HellaSwag, WinoGrande, ARC-Challenge, ARC-Easy and MMLU with llama.cpp's `llama-perplexity` (loglikelihood of each choice, no generation). It measures the weights and the quant, so the same GGUF is comparable across catalogue models; it says nothing about One S speed, and the LAN API cannot run it (`logprobs` is null). H9 stays the promotion gate.

```bash
./scripts/apply-llama-patches.sh   # configure refuses an unpatched pin
cmake --preset linux-release && cmake --build build/linux-release -j"$(nproc)"
./scripts/eval-host-standard.py --fetch          # into ~/.cache/xllama/eval-datasets
./scripts/eval-host-standard.py --model ~/models/<model>.gguf \
  --hardware <host-label> --out bench/results/<date>-std-host.jsonl
```

Datasets, revisions, SHA256 and licences are pinned in `eval/standard-datasets.json`; a file that does not match is refused, and no dataset is committed. Task counts, `n_ctx` and `n_parallel` are pinned there too. `--out` appends, so one dated file can hold several models.

### Host and Series S — standard generative subsets (informational, #597)

`scripts/eval-standard-generative.py` sends 100 IFEval prompts and 100 GSM8K problems to any OpenAI-compatible `/v1/chat/completions` endpoint, either host `llama-server` or the console LAN API. It runs at temperature 0 and seed 42, and scores every reply in code. The subsets are frozen as key lists in `eval/standard-generative.json`. The datasets are pinned and cached the same way as in the loglikelihood lane.

```bash
./scripts/eval-standard-generative.py --fetch
# host reference
llama-server -m <model>.gguf --port 8080 --jinja &
./scripts/eval-standard-generative.py --base-url http://127.0.0.1:8080 --model <id> \
  --hardware <host-label> --endpoint-label "llama-server <pin>" \
  --out bench/results/<date>-std-gen.jsonl
# One S (LAN API on, console free)
source ~/.config/xllama/xbox-env
./scripts/eval-standard-generative.py --base-url "http://${XBOX_IP}:11434" --model <catalogue-id> \
  --hardware xbox-one-s --endpoint-label "xllama <version>" \
  --out bench/results/<date>-std-gen.jsonl
```

Each item row keeps the reply, `finish_reason`, usage and latency. Each task then gets one summary row with accuracy, binomial stderr, errors and `length` stops; IFEval also reports instruction-level accuracy.

**IFEval** reports strict prompt-level accuracy: every instruction in a prompt must hold. The checks are a stdlib port of `google-research/instruction_following_eval` (Apache-2.0), with two differences from upstream: Sentences are counted by splitting on terminal punctuation, not with nltk punkt. The case checks do not also detect English. The 31 prompts that need `langdetect` (`language:response_language`) are left out of the subset. Scores compare across runs of this script, not with published IFEval numbers.

**GSM8K** asks for a final `Answer: <number>` line and compares that number with the reference after `####`. If the reply has no such line, the last number in it is used.

For the same model and subset, host and console should agree within the stderr (about 5 points at 100 items). A larger gap is a shipped-path finding: chat template, stop sequences, `max_tokens` or thinking split. A run with `--limit` writes summary rows marked `"partial": true`; it is a smoke test, not a result.

#### Publishing standard results

A campaign directory under `results/` holds the JSONL files of both lanes. `benchmark-summary.json` names them under `standard`, with each model's label, GGUF filename and SHA256, and `generate-benchmark-summary.py` renders the informational section of `docs/benchmarks.md` from them. The generator fails on a missing or duplicate task, a GGUF hash that differs from the policy, and a `--limit` (partial) or short generative run. `quality.source` stays the H9 file; `check-coherence.py` pins that.

### Xbox One S — paired A/B campaigns

For a change that one LocalState knob switches on or off (e.g., `d3d12-prefill-columns.txt`), `scripts/bench-paired-knob.sh` runs matched pairs of `bench-xbox-gguf.sh` invocations: arm A without the knob, arm B with it, AB for odd pairs and BA for even ones, one dropped warmup per arm. After each arm it checks the lines the app log gained during that arm against `--expect-a/-b` and `--forbid-a/-b` regexes, so an arm that ran the wrong code path stops the campaign. Failed arms go to `ledger.jsonl` and are never replaced.

```bash
./scripts/bench-paired-knob.sh --model ministral-3-3b-reasoning-2512-q4km --prompt bench/prompts/long-1k.txt \
  --pairs 20 --knob d3d12-prefill-columns.txt --value 4 --out-dir bench/results/<campaign>/<cell> \
  --expect-a 'prefill_columns=1' --expect-b 'prefill_columns=4' \
  --hardware xbox-one-s --gpu-layers 99 --ignore-eog --n-predict 128
python3 scripts/paired-bench-summary.py bench/results/<campaign>/<cell> --gates prefill,decode,ttft,peak
```

The summary gives each gate's median paired ratio (or memory delta) with a paired percentile bootstrap 95 % interval and the preregistered margins. A gate whose interval crosses its margin is inconclusive. For a verdict, the ledger must identify all 20 complete pairs in alternating order, with exactly 20 measured CSV rows per arm, the campaign model, hardware tag and fixed run settings. Each ratio requires a positive observation in both arms. The peak-memory delta also requires two positive readings because the probe returns zero when the operating system cannot read the working set.

```bash
python3 -m unittest tests.test_paired_bench_summary.PairedSummaryTests.test_published_pairs_reproduce_the_six_frozen_verdicts
```

Use the separate model, prompt and configuration cells when assessing a change. The [campaign report](../docs/research/evidence/2026-11-16-c4-performance/README.md) records the original console, package, verification and measurement limits.

A knob that `bench-xbox-gguf.sh` owns (`--flash-attn`, `--ubatch`, `--kv-q8`) goes to one arm with `--b-arg` (or `--a-arg`), repeated once per word, instead of `--knob`: the harness rewrites those files on every run. `--retries N` reruns an arm whose harness call failed before writing a row, such as a Device Portal upload timeout; each such attempt is a `retry` line in the ledger, and the summary ignores it. An estimate with no preregistered margin uses `paired-bench-summary.py --report <gates>`: the same medians and intervals, without a verdict. Freeze the manifest before the first cell runs.

### Linux (manual)

```bash
cmake --preset linux-release
cmake --build build/linux-release -j

./build/linux-release/bin/xllama-cli \
    -m models/ministral-3-3b-reasoning-2512-q4km.gguf \
    -p "$(cat bench/prompts/standard-512.txt)" \
    -n 128
```

Timing is printed by the bridge's `write_bench_csv()` in `src/bridge/bench.cpp`. Capture output and append a CSV row to `results/phase1-cpu.csv`.

## Prompts

| File                       | Tokens (approx) | Purpose                                                       |
| -------------------------- | --------------- | ------------------------------------------------------------- |
| `prompts/standard-512.txt` | ~272            | General-purpose decode benchmark — the name is historical     |
| `prompts/short-32.txt`     | ~32             | Prompt-processing throughput                                  |
| `prompts/long-1k.txt`      | ~1000           | Long-prompt prefill; carries a literal ChatML wrapper (below) |

`standard-512.txt` measures **~272 tokens**, not 512 — the filename predates any measurement of it. Confirmed by the `n_prompt_tok` column now written by `write_bench_csv`, and by `docs/benchmarks.md`, which calls it "the 272-token declarative prompt".

`long-1k.txt` embeds `{{user}}`/`{{assistant}}` markup. The bench path re-applies the model's chat template (`uwp/inference-bridge.cpp`), so feeding it verbatim double-templates the prompt. `scripts/bench-prompt-sweep.sh` and `scripts/validate-console.sh` both strip the wrapper and use only the prose.

## Results files

**This table is not the index of every file in `results/`** — it currently annotates the key files; a file's absence from it is not a sign that the file is orphaned. The rule: a row exists where the _provenance_ needs explaining (an A/B whose two halves are only comparable under a stated condition, a measurement whose units are easy to misread, a negative result). Everything else is reachable through `benchmark-summary.json`, which declares which run backs which published row, and through the phase document that owns the campaign. Before quoting any CSV, check whether one of those explains what it means.

| File                                                                                      | Phase      | Backend         | Status                                                                            |
| ----------------------------------------------------------------------------------------- | ---------- | --------------- | --------------------------------------------------------------------------------- |
| `results/2026-12-22-ministral-validation/ministral-3-3b-reasoning-2512-q4km-d3d12-t6.csv` | Validation | D3D12 (One S)   | Ministral One S validation run                                                    |
| `results/2026-09-30-h9-rescore.jsonl`                                                     | 16+        | LAN API (One S) | **Canonical H9 source** (#243): full re-run on the corrected `grounded_qa` scorer |
| `results/phase10-console-devtrain-result.json`                                            | 10         | D3D12 (One S)   | Phase 10 evidence                                                                 |
| `results/phase14-console.csv`                                                             | 14         | D3D12 (One S)   | Phase 14 console validation                                                       |

## Prompts

| File                       | Tokens (approx) | Purpose                                                       |
| -------------------------- | --------------- | ------------------------------------------------------------- |
| `prompts/standard-512.txt` | ~272            | General-purpose decode benchmark — the name is historical     |
| `prompts/short-32.txt`     | ~32             | Prompt-processing throughput                                  |
| `prompts/long-1k.txt`      | ~1000           | Long-prompt prefill; carries a literal ChatML wrapper (below) |

`standard-512.txt` measures **~272 tokens**, not 512 — the filename predates any measurement of it. Confirmed by the `n_prompt_tok` column now written by `write_bench_csv`, and by `docs/benchmarks.md`, which calls it "the 272-token declarative prompt".

`long-1k.txt` embeds `{{user}}`/`{{assistant}}` markup. The bench path re-applies the model's chat template (`uwp/inference-bridge.cpp`), so feeding it verbatim double-templates the prompt. `scripts/bench-prompt-sweep.sh` and `scripts/validate-console.sh` both strip the wrapper and use only the prose.
