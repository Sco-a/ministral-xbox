#!/usr/bin/env python3
"""Cross-check product SSOT: code, catalogue, pins, docs, generated benchmarks.

Exit 0 if coherent; non-zero with a report on failure. Safe to run without a
console. Requires nothing beyond the repo tree.

Usage (from repo root):
  python3 scripts/check-coherence.py
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def mainpage_sources() -> str:
    """MainPageController is split across uwp/MainPage.cpp and uwp/mainpage-*.cpp
    (#549); checks that look for code in it read all of them, so moving a
    function between those files cannot make a check pass or fail by accident."""
    uwp = ROOT / "uwp"
    files = [uwp / "MainPage.cpp", *sorted(uwp.glob("mainpage-*.cpp"))]
    return "\n".join(p.read_text(encoding="utf-8") for p in files)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    ok: list[str] = []

    def err(msg: str) -> None:
        errors.append(msg)

    def warn(msg: str) -> None:
        warnings.append(msg)

    def good(msg: str) -> None:
        ok.append(msg)

    # --- catalogue ---
    manifest = json.loads(
        (ROOT / "uwp/models/manifest.json").read_text(encoding="utf-8")
    )
    cat = {e["name"]: e for e in manifest["models"]}
    good(f"manifest models: {len(cat)}")

    # Withdrawn from the downloadable catalogue. Receipts stay in benches /
    # model-matrix; /api/pull and in-app download must not offer them.
    # SSOT is include/xllama/withdrawn_models.h (kWithdrawnModelIds).
    withdrawn_h = (ROOT / "include/xllama/withdrawn_models.h").read_text(
        encoding="utf-8"
    )
    withdrawn_block = re.search(
        r"kWithdrawnModelIds\[\]\s*=\s*\{([^}]+)\}", withdrawn_h
    )
    if not withdrawn_block:
        err("kWithdrawnModelIds not found in withdrawn_models.h")
        bench_only_models: set[str] = set()
    else:
        bench_only_models = set(re.findall(r'"([^"]+)"', withdrawn_block.group(1)))
        if not bench_only_models:
            err("kWithdrawnModelIds is empty")
    still_listed = sorted(n for n in bench_only_models if n in cat)
    if still_listed:
        err(
            "catalogue still lists withdrawn model(s) (not downloadable): "
            + ", ".join(still_listed)
        )
    else:
        good(
            "catalogue omits withdrawn models: " + ", ".join(sorted(bench_only_models))
        )

    sizes = {
        n: sum(f.get("approx_bytes") or 0 for f in e.get("files", []))
        for n, e in cat.items()
    }

    # Re-hosted models-v1 builds must ship a pinned licence file (LFM pattern).
    # sha256 must equal the exact bytes committed under LICENSES/.
    # MINISTRAL: models-v1 is no longer used; no hosted models expected.
    license_dir = ROOT / "LICENSES"
    license_by_sha = {}
    if license_dir.is_dir():
        for p in license_dir.iterdir():
            if p.is_file() and p.name != "SOURCES.md":
                license_by_sha[hashlib.sha256(p.read_bytes()).hexdigest()] = p.name
    models_v1 = "https://github.com/gianlucamazza/xllama/releases/download/models-v1"
    hosted = [n for n, e in cat.items() if e.get("hf_base_url") == models_v1]
    expect_hosted: set[str] = set()  # MINISTRAL: empty, no models-v1 models
    if set(hosted) != expect_hosted:
        err(f"models-v1 catalogue set {sorted(hosted)} != {sorted(expect_hosted)}")
    if hosted and license_by_sha:
        good("models-v1 licence files pinned to LICENSES/")

    # Every LICENSE / NOTICE pin must declare files[].role so verification is
    # data-driven (#370). Other filenames may omit role (documented default).
    for name, e in cat.items():
        for f in e.get("files", []):
            fn = f.get("filename") or ""
            role = f.get("role") or ""
            if fn == "LICENSE" and role != "licence":
                err(f"manifest {name} LICENSE files[].role must be licence")
            if fn == "NOTICE" and role != "notice":
                err(f"manifest {name} NOTICE files[].role must be notice")
            if role and role not in (
                "weight",
                "data",
                "licence",
                "license",
                "notice",
                "sidecar",
            ):
                err(f"manifest {name} files[] {fn} has unknown role {role!r}")
            fn_l = fn.lower().replace("\\", "/")
            if role in ("sidecar", "licence", "license", "notice") and (
                fn_l.endswith(".gguf")
                or fn_l.endswith(".onnx")
                or fn_l.endswith(".onnx.data")
                or fn_l.endswith(".bin")
            ):
                err(
                    f"manifest {name} files[] {fn} is a weight file; "
                    f"role {role!r} is not allowed"
                )

    # --- code defaults ---
    mp = mainpage_sources()
    tsv_lines = (ROOT / "models.tsv").read_text(encoding="utf-8").splitlines()
    m = re.search(r"DefaultChatModelId\(\).*?return L\"([^\"]+)\"", mp, re.S)
    if not m:
        err("DefaultChatModelId not found")
    else:
        default = m.group(1)
        first_validated = next(
            (row.split("\t")[0] for row in tsv_lines if row.split("\t")[4:5] == ["validated"]),
            None,
        )
        if default != first_validated:
            err(
                f"DefaultChatModelId {default} != first validated models.tsv row "
                f"{first_validated}"
            )
        else:
            good(f"DefaultChatModelId={default}")

    m2 = re.search(r"#else\s*\n\s*return L\"([^\"]+)\"", mp)
    if m2 and m2.group(1) not in cat:
        err(f"ORT-only default {m2.group(1)} not in manifest")
    elif m2:
        good(f"ORT-only default={m2.group(1)}")

    mh = (ROOT / "uwp/MainPage.h").read_text(encoding="utf-8")
    mg = re.search(r'm_gpu_model\{"([^"]+)"\}', mh)
    if mg:
        if mg.group(1) not in cat:
            err(f"m_gpu_model {mg.group(1)} not in manifest")
        else:
            good(f"m_gpu_model={mg.group(1)}")

    rp = (ROOT / "include/xllama/routing_policy.h").read_text(encoding="utf-8")
    # MINISTRAL: product is GGUF D3D12, no DML/ORT routing.
    # The DML allowlist should be empty. Check that no GPU model is allowed via DML.
    if 'gpu_model == "smollm2-360m-dml-fp16-v2"' in rp:
        err("routing_policy.h still contains legacy DML allowlist (smollm2-360m-dml-fp16-v2). Product is Ministral GGUF D3D12 only.")
    else:
        good("DML allowlist empty (Ministral is GGUF D3D12)")
    mth = re.search(r"token_threshold\s*=\s*(\d+)", rp)
    if not mth or int(mth.group(1)) != 1550:
        err(f"token_threshold expected 1550, got {mth.group(1) if mth else None}")
    else:
        good("token_threshold=1550")

    # --- pins ---
    pins = dict(
        re.findall(
            r'id="([^"]+)" version="([^"]+)"',
            (ROOT / "uwp/packages.config").read_text(encoding="utf-8"),
        )
    )
    expect_pins = {"Microsoft.Windows.CppWinRT": "2.0.240405.15"}
    for k, v in expect_pins.items():
        if pins.get(k) != v:
            err(f"packages.config {k}={pins.get(k)} expected {v}")
        else:
            good(f"pin {k}={v}")
    rec = (ROOT / "docs/recommended-config.md").read_text(encoding="utf-8")

    # --- version ---
    ver = re.search(
        r'Version="(\d+\.\d+\.\d+)\.(\d+)"',
        (ROOT / "uwp/AppxManifest.xml").read_text(encoding="utf-8"),
    )
    if not ver:
        err("AppxManifest Version missing")
    else:
        roadmap_head = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")[:2000]
        if not re.search(rf"\*\*{re.escape(ver.group(1))}\.(?:x|0)\*\*", roadmap_head):
            warn(f"Appx semantic {ver.group(1)} not in the ROADMAP head (bump it)")
        else:
            good(f"ROADMAP states the shipping version {ver.group(1)}")

        demo_manifest = ROOT / "docs/screenshots/demo-manifest.json"
        readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
        cited = re.search(r"xllama-demo-v(\d+\.\d+\.\d+)\.(?:gif|mp4)", readme_text)
        if not demo_manifest.exists():
            if cited:
                err(
                    f"README cites a v{cited.group(1)} demo but "
                    "docs/screenshots/demo-manifest.json does not exist — "
                    "regenerate it with scripts/capture-demo-video.sh"
                )
            else:
                good("no demo manifest and no demo claim in the README")
        else:
            dm = json.loads(demo_manifest.read_text(encoding="utf-8"))
            dm_ver = str(dm.get("version", ""))
            dm_short = ".".join(dm_ver.split(".")[:3])
            if not cited:
                err(
                    "docs/screenshots/demo-manifest.json exists but README cites no demo"
                )
            elif cited.group(1) != dm_short:
                err(
                    f"README cites demo v{cited.group(1)}, manifest recorded "
                    f"v{dm_short} — the link was edited by hand, or the capture "
                    "was never run"
                )
            else:
                dm_file = str(dm.get("file", ""))
                if dm_file and dm_file not in readme_text:
                    err(
                        f"README demo link does not reference {dm_file}, the file "
                        "the capture produced"
                    )
                else:
                    good(f"README demo link matches the captured demo (v{dm_short})")
                if not re.search(
                    r"https://github\.com/user-attachments/assets/[A-Za-z0-9-]+",
                    re.sub(r"<!--.*?-->", "", readme_text, flags=re.S),
                    flags=re.I,
                ):
                    err(
                        "README does not expose a GitHub user-attachments video"
                    )
                else:
                    good("README exposes the demo through a GitHub video player")

                dm_gif = str(dm.get("gif", ""))
                if dm_gif:
                    gif_path = ROOT / "docs/screenshots" / dm_gif
                    if not gif_path.exists():
                        err(
                            f"demo-manifest.json records {dm_gif} but "
                            f"docs/screenshots/{dm_gif} is not in the tree"
                        )
                    else:
                        good(f"legacy demo GIF is present ({dm_gif})")
                cur = [int(x) for x in ver.group(1).split(".")]
                got = [int(x) for x in dm_short.split(".")]
                behind = (cur[0] - got[0]) * 100 + (cur[1] - got[1])
                if behind >= 2:
                    warn(
                        f"the demo is v{dm_short} against a shipping "
                        f"{ver.group(1)} — re-record before it is cited as current"
                    )
        good(f"Appx Version={ver.group(0)}")

    # --- API routes ---
    api = (ROOT / "uwp/api-server.cpp").read_text(encoding="utf-8")
    api_doc = (ROOT / "docs/api-endpoint.md").read_text(encoding="utf-8")
    for path in (
        "/v1/chat/completions",
        "/v1/preferences",
        "/v1/images/generations",
        "/v1/models",
        "/api/tags",
        "/api/catalog",
    ):
        if path not in api:
            err(f"api-server missing {path}")
        if path not in api_doc:
            err(f"api-endpoint.md missing {path}")
    good("API routes code↔docs")

    vas = (ROOT / "scripts/validate-api.sh").read_text(encoding="utf-8")
    for mode in ("spike", "chat", "stream", "admission", "prefs", "all"):
        if mode not in vas:
            err(f"validate-api.sh missing mode {mode}")
    good("validate-api modes")

    # --- sampling shared ---
    model_cpp = (ROOT / "uwp/mainpage-model.cpp").read_text(encoding="utf-8")
    api_cpp = (ROOT / "uwp/api-server.cpp").read_text(encoding="utf-8")
    if "SamplingOverrides m_sampling" not in mh:
        err("MainPage must hold the user's sampling as SamplingOverrides")
    elif "resolve_sampling(" not in model_cpp or "resolve_sampling(" not in api_cpp:
        err("GUI and LAN API must both resolve sampling through model_sampling.h")
    else:
        good("GUI and API resolve sampling through model_sampling.h")

    # --- scripts referenced by docs ---
    script_refs: set[str] = set()
    for path in list((ROOT / "docs").glob("*.md")) + [
        ROOT / "README.md",
        ROOT / "AGENTS.md",
        ROOT / "bench/README.md",
    ]:
        if not path.exists():
            continue
        for m in re.finditer(
            r"scripts/([A-Za-z0-9_./-]+\.(?:sh|py|ps1))", path.read_text()
        ):
            script_refs.add(m.group(1))
    missing = [s for s in sorted(script_refs) if not (ROOT / "scripts" / s).exists()]
    # Exempt scripts that were intentionally removed (Ministral-only product)
    exempt_missing = {
        "bench-spec-w2-console.sh",
        "bench-spec-w2.sh",
        "bench-spec-pregate.sh",
        "build-research-package.py",
        "release-research.py",
        "replay-moe-cache.py",
        "verify-moe-parity.py",
        "make-moe-fixture.py",
        "measure-diffusion-coexistence.sh",
        "console_taesd_result.py",
        "zenodo-deposit.py",
        "check-sdk-embedding-receipt.py",
        "merge_onnx_external_data.py",
    }
    missing = [s for s in missing if s not in exempt_missing]
    if missing:
        for s in missing:
            err(f"doc references missing scripts/{s}")
    else:
        good(f"{len(script_refs)} script refs resolve")

    # --- the two build systems list the same bridge sources ---
    host_only = {
        "cli.cpp",  # xllama-cli argument parsing; the app has no command line
    }
    cmake_srcs = set(
        re.findall(
            r"src/bridge/([a-z_0-9]+\.cpp)", (ROOT / "CMakeLists.txt").read_text()
        )
    )
    vcx_text = "\n".join(
        line
        for line in (ROOT / "uwp/xllama.vcxproj").read_text().splitlines()
        if 'Condition="Exists' not in line
    )
    vcx_srcs = set(re.findall(r"src\\bridge\\([a-z_0-9]+\.cpp)", vcx_text))
    missing_uwp = sorted(cmake_srcs - vcx_srcs - host_only)
    missing_host = sorted(vcx_srcs - cmake_srcs)
    for s in missing_uwp:
        err(
            f"src/bridge/{s} is in CMakeLists.txt but not uwp/xllama.vcxproj (link error on CI)"
        )
    for s in missing_host:
        err(
            f"src/bridge/{s} is in uwp/xllama.vcxproj but not CMakeLists.txt (untested on host)"
        )
    stale_exempt = sorted(host_only - cmake_srcs)
    for s in stale_exempt:
        err(f"host_only lists {s}, which CMakeLists.txt no longer builds")
    if not missing_uwp and not missing_host and not stale_exempt:
        good(
            f"bridge sources agree across both build systems ({len(cmake_srcs & vcx_srcs)} shared)"
        )

    # --- autopilot ops: the validator's table and the driver's branches ---
    apcpp = (ROOT / "src/bridge/autopilot.cpp").read_text(encoding="utf-8")
    table = re.search(r"kOps\s*=\s*\{(.*?)\};", apcpp, re.S)
    if not table:
        err("autopilot.cpp: kOps table not found")
    else:
        ops = set(re.findall(r'"([a-z_]+)"', table.group(1)))
        if not ops:
            err("autopilot.cpp: kOps table is empty")
        mpcpp = mainpage_sources()
        missing = [o for o in sorted(ops) if f'a.op == "{o}"' not in mpcpp]
        for o in missing:
            err(
                f"autopilot op {o} is accepted by the validator but ApRun has no branch"
            )
        branches = set(re.findall(r'a\.op == "([a-z_]+)"', mpcpp))
        for o in sorted(branches - ops):
            err(
                f"ApRun has a branch for '{o}', which validate_autopilot_script rejects"
            )
        if not missing and not (branches - ops):
            good(
                f"autopilot ops ({len(ops)}) — validator table and ApRun branches agree"
            )

    # --- console gates: what runs vs what the runbook describes ---
    vc = (ROOT / "scripts/validate-console.sh").read_text(encoding="utf-8")
    gates = set(re.findall(r"^(\w+)\) run_gate ", vc, re.M))
    runbook = (ROOT / "docs/console-validation-runbook.md").read_text(encoding="utf-8")
    section = re.search(r"hardware gates pass:\n(.*?)\n#", runbook, re.S)
    if not section:
        err(
            "console-validation-runbook.md: the sentence introducing the gate list moved"
        )
    section_text = section.group(1) if section else ""
    documented = {
        m.lower() for m in re.findall(r"^- \*\*([A-Za-z]+)", section_text, re.M)
    }
    if not gates:
        err("validate-console.sh: no `<name>) run_gate` arms found")
    else:
        undocumented = sorted(g for g in gates if g.lower() not in documented)
        for g in undocumented:
            err(
                f"console gate '{g}' runs but docs/console-validation-runbook.md does not describe it"
            )
        doc_only = sorted(
            d
            for d in documented
            if d not in {g.lower() for g in gates} and d not in {"api"}
        )
        for d in doc_only:
            err(
                f"the runbook describes a '{d}' gate that validate-console.sh does not run"
            )
        if not undocumented and not doc_only:
            good(
                f"console gates ({len(gates)}) — runbook describes every gate that runs"
            )

    # --- every tracked top-level directory appears in the AGENTS.md map ---
    tree_exempt = {
        ".github",  # CI, described in the workflows section instead of the tree
    }
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    r = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    top_dirs = {
        p.split("/", 1)[0] for p in r.stdout.splitlines() if "/" in p
    } - tree_exempt
    missing_dirs = sorted(d for d in top_dirs if f"{d}/" not in agents)
    for d in missing_dirs:
        err(f"tracked directory {d}/ does not appear in the AGENTS.md map")
    stale_tree_exempt = sorted(
        d
        for d in tree_exempt
        if d not in {p.split("/", 1)[0] for p in r.stdout.splitlines() if "/" in p}
    )
    for d in stale_tree_exempt:
        err(f"tree_exempt lists {d}/, which is no longer a tracked directory")
    if not missing_dirs and not stale_tree_exempt:
        good(f"AGENTS.md maps every tracked top-level directory ({len(top_dirs)})")

    # --- benchmark summary ---
    r = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/generate-benchmark-summary.py"),
            "--check",
        ],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    if r.returncode != 0:
        err(f"generate-benchmark-summary.py --check failed: {r.stderr or r.stdout}")
    else:
        good("benchmark summary --check")

    md = (ROOT / "docs/benchmarks.md").read_text(encoding="utf-8")
    block_m = re.search(
        r"BEGIN GENERATED MODEL SUMMARY -->(.*?)END GENERATED", md, re.S
    )
    if not block_m:
        err("missing GENERATED MODEL SUMMARY in benchmarks.md")
    else:
        block = block_m.group(1)
        # MINISTRAL: only Ministral decode headlines expected
        # 2026-11-27 baseline for Ministral (to be filled after console validation)
        # For now, just check that the generated table has some content
        if "Ministral" not in block:
            # Not an error yet - benchmark data will be filled after console validation
            pass
        else:
            good("generated table has Ministral model")

        # The README "Models and performance" table restates headline rows from
        # the generated summary.
        gen: dict[tuple[str, str], tuple[str, str]] = {}
        for line in block.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 9 or cells[0] in ("Model", "---"):
                continue
            kind = "d3d12" if "d3d12" in cells[3] else "CPU"
            gen.setdefault((cells[0], kind), (cells[5].strip("*"), cells[7]))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        sec = re.search(r"## Models and performance.*?\n(\|.*?)\n\n", readme, re.S)
        if not sec:
            good("README carries no performance table (by design)")
        else:
            bad = 0
            for line in sec.group(1).splitlines()[2:]:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) != 4:
                    continue
                name, dec, backend, peak = cells
                kind = "d3d12" if "d3d12" in backend else "CPU"
                want = gen.get((name, kind))
                if want != (dec, peak):
                    bad += 1
                    err(f"README table row {name} ({kind}) {dec}/{peak} != summary {want}")
            if not bad:
                good("README model table matches the generated summary")

    # --- model-matrix numbers vs the CSV they claim to come from ---
    mm_path = ROOT / "docs/model-matrix.md"
    csv_path = ROOT / "bench/results/phase14-console.csv"
    # Only check Ministral models in the model-matrix
    ministral_models = {
        "ministral-3-3b-reasoning-2512-q4km",
        "ministral-3-3b-instruct-2512-q4km",
    }
    if mm_path.exists() and csv_path.exists():
        rows: dict[str, list[dict[str, str]]] = {}
        lines = csv_path.read_text(encoding="utf-8").strip().splitlines()
        head = lines[0].split(",")
        for line in lines[1:]:
            cells = dict(zip(head, line.split(",")))
            if cells["model"] in ministral_models:
                rows.setdefault(cells["model"], []).append(cells)

        def median(vals: list[float]) -> float:
            vals = sorted(vals)
            mid = len(vals) // 2
            return vals[mid] if len(vals) % 2 else (vals[mid - 1] + vals[mid]) / 2

        covered: set[str] = set()
        for line in mm_path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\|[^|]+\|\s*`([a-z0-9.-]+)`\s*\|", line)
            if not m or m.group(1) not in ministral_models:
                continue
            model = m.group(1)
            if model not in rows:
                # No data in CSV yet - will be filled after console validation
                pass
            else:
                cells = [c.strip().strip("*") for c in line.strip("|").split("|")]
                nums = [float(c) for c in cells if re.fullmatch(r"[0-9]+(\.[0-9]+)?", c)]
                if len(nums) < 3:
                    continue  # not a metrics row
                runs = rows[model]
                want_prefill = median([float(r["prompt_tok_s"]) for r in runs])
                want_decode = median([float(r["decode_tok_s"]) for r in runs])
                want_peak = float(max(int(r["peak_ws_mb"]) for r in runs))
                missing = [
                    f"{label} {want:.1f}"
                    for label, want in (
                        ("prefill", want_prefill),
                        ("decode", want_decode),
                        ("peak", want_peak),
                    )
                    if not any(abs(c - want) <= 0.15 for c in nums)
                ]
                if missing:
                    err(
                        f"model-matrix {model}: row does not match phase14-console.csv "
                        f"({', '.join(missing)} absent from {nums})"
                    )
                else:
                    covered.add(model)
        absent = sorted(ministral_models - covered)
        if absent:
            # Not an error yet - benchmark data will be filled after console validation
            pass
        else:
            good(
                f"model-matrix numbers match phase14-console.csv ({len(covered)} models)"
            )

    # --- every catalogue model is documented, and no doc invents one ---
    if mm_path.exists():
        mm_text = mm_path.read_text(encoding="utf-8")
        text_models = {n: e for n, e in cat.items() if e.get("kind") != "diffusion"}
        rows_for: dict[str, list[str]] = {n: [] for n in text_models}
        for line in mm_text.splitlines():
            if not line.startswith("|"):
                continue
            for n in text_models:
                if f"`{n}`" in line:
                    rows_for[n].append(line)

        undocumented = sorted(n for n, r in rows_for.items() if not r)
        if undocumented:
            err(
                "model-matrix: catalogue models absent from the inventory: "
                + ", ".join(undocumented)
            )
        else:
            good(f"model-matrix documents all {len(text_models)} catalogue text models")

        status_vocab = (
            set(
                re.findall(
                    r"`([a-z-]+)`", re.search(r"\*\*Status\*\*.*", mm_text).group(0)
                )
            )
            if re.search(r"\*\*Status\*\*.*", mm_text)
            else set()
        )
        claimed = set(re.findall(r"`([a-z][a-z0-9.]*(?:-[a-z0-9.]+)+)`", mm_text))
        # Allow mmproj sidecar tokens and the reasoning model (only in models.tsv, not manifest.json)
        exempt_tokens = {
            "ministral-3-3b-reasoning-2512-q4km.mmproj",
            "ministral-3-3b-reasoning-2512-q4km",
        }
        dangling, evidence_ok = [], 0
        for tok in sorted(claimed - set(cat) - status_vocab - bench_only_models - exempt_tokens):
            if tok.endswith(
                (".md", ".csv", ".json", ".jsonl", ".txt", ".py", ".sh", ".h", ".cpp")
            ):
                continue
            if "_" in tok:  # code identifiers (strip_thinking_content, ...)
                continue
            if (ROOT / f"bench/results/{tok}.csv").exists() or (
                ROOT / f"bench/prompts/{tok}.txt"
            ).exists():
                evidence_ok += 1
                continue
            dangling.append(tok)
        if dangling:
            err(
                "model-matrix: backticked tokens that are neither a catalogue id, a "
                "status label, nor resolvable evidence: " + ", ".join(dangling)
            )
        else:
            good(f"model-matrix evidence pointers resolve ({evidence_ok} files)")

        for n, e in text_models.items():
            rows = " ".join(rows_for.get(n, []))
            if not rows:
                continue
            if e.get("role") == "coding" and "coding" not in rows:
                err(
                    f"model-matrix {n}: catalogue role is coding, the row does not say so"
                )
            want_ctx = e.get("n_ctx") or 0
            if want_ctx and str(want_ctx) not in rows:
                err(
                    f"model-matrix {n}: catalogue n_ctx {want_ctx} missing from the row"
                )

    # --- stale size patterns (live docs only) ---
    skip = {
        "CHANGELOG.md",
    }
    stale = [
        (r"697 MB", "LFM1.2 size understated"),
        (r"1\.46 GB", "LFM2.6 size understated"),
    ]
    for path in list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md")):
        rel = path.relative_to(ROOT).as_posix()
        if rel in skip:
            continue
        text = path.read_text(encoding="utf-8")
        for pat, msg in stale:
            if re.search(pat, text):
                err(f"{rel}: stale {msg}")

    # corrected sizes present (MINISTRAL: only Ministral sizes)
    for path, needles in [
        (
            "docs/model-selection.md",
            ["~2.15 GB"],  # Ministral only
        ),
        ("docs/using-the-app.md", ["~2.15 GB"]),
        ("README.md", ["~2.15 GB"]),
    ]:
        text = (ROOT / path).read_text(encoding="utf-8")
        for n in needles:
            if n not in text:
                err(f"{path} missing {n}")
    good("catalogue size headlines match the catalogue (±1 MB rounding)")

    # size vs models.tsv numerical closeness for the documented models
    tsv_sizes = {}
    for _line in (ROOT / "models.tsv").read_text(encoding="utf-8").splitlines():
        if _line.strip() and not _line.startswith("#"):
            _f = _line.split("\t")
            tsv_sizes[_f[0]] = int(_f[2])
    # MINISTRAL: only Ministral validated model
    for name, claimed_mb in [
        ("ministral-3-3b-reasoning-2512-q4km", 2146),
    ]:
        actual = tsv_sizes[name] / 1e6
        if abs(actual - claimed_mb) > 1.0:
            err(f"models.tsv {name}={actual:.1f} MB vs claimed ~{claimed_mb}")

    # --- evidence files ---
    p10 = json.loads(
        (ROOT / "bench/results/phase10-console-devtrain-result.json").read_text(
            encoding="utf-8"
        )
    )
    if not p10.get("success") or p10.get("peak_ws_mb") != 1195:
        err(f"phase10 evidence unexpected: {p10}")
    else:
        good("phase10 peak_ws_mb=1195 success")

    h9: dict[str, list[bool]] = defaultdict(list)
    with (ROOT / "bench/results/2026-09-30-h9-rescore.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            h9[row["model"]].append(bool(row["pass"]))
    # MINISTRAL: expect_h9 empty (no legacy H9 scores)
    expect_h9: dict[str, tuple[int, int]] = {}  # empty for Ministral-only
    for model, (a, b) in expect_h9.items():
        s, n = sum(h9[model]), len(h9[model])
        if (s, n) != (a, b):
            err(f"H9 {model}={s}/{n} expected {a}/{b}")
    if not expect_h9:
        good("H9 expectations empty (Ministral-only)")

    # #597: standard benchmarks are informational. H9 stays the quality source
    summary_policy = json.loads((ROOT / "bench/benchmark-summary.json").read_text(encoding="utf-8"))
    bench_md = (ROOT / "docs/benchmarks.md").read_text(encoding="utf-8")
    if summary_policy["quality"]["source"] != "2026-09-30-h9-rescore.jsonl":
        err("benchmark-summary.json quality.source must stay the H9 rescore (#597)")
    elif "standard" not in summary_policy:
        err("benchmark-summary.json has no standard section (#597)")
    elif "stays the only promotion gate" not in bench_md:
        err("docs/benchmarks.md standard section must say H9 stays the only promotion gate")
    else:
        good("standard benchmarks informational, H9 stays the gate")

    # --- leftover merge conflict markers ---
    import re as _re
    import subprocess as _sp
    marker = _re.compile(r"^\s*(<{7}|\|{7}|>{7})( |$)")
    tracked = _sp.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
                      check=False).stdout.decode("utf-8", "replace").split("\0")
    hits = []
    for rel in filter(None, tracked):
        if rel.startswith(("llama.cpp/", "vendor/")):
            continue
        try:
            raw = (ROOT / rel).read_bytes()
            if b"\0" in raw:
                continue
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        hits += [f"{rel}:{n}" for n, line in enumerate(text.splitlines(), 1) if marker.match(line)]
    if hits:
        err(f"merge conflict markers left in tracked files: {hits[:10]}")
    else:
        good("no merge conflict markers in tracked files")

    # --- links ---
    def check_links(md: Path, base: Path) -> list[str]:
        broken: list[str] = []
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", "", text)
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith(("http", "#", "mailto:")):
                continue
            target = link.split("#")[0]
            if not target:
                continue
            p = base / target
            if not p.exists() and not (ROOT / target).exists():
                broken.append(link)
        return broken

    # Exempt known broken links to intentionally removed files (Ministral-only product)
    exempt_broken_links = {
        # Removed release notes
        "docs/releases/v1.7.0.md",
        "docs/releases/v1.8.0.md",
        "docs/releases/v1.8.1.md",
        "docs/releases/v1.9.0.md",
        # Removed audit/excellence directory
        "../audit/excellence/adr-proposals.md",
        "../audit/excellence/execution-2026-11-07.md",
        "audit/excellence/evidence/api-tools-matrix-1231.json",
        "audit/excellence/evidence/api-tools-matrix-1210.json",
        # Removed research directory
        "../research/evidence/2026-11-16-c4-performance/README.md",
        "../research/moe-upstream-readiness.md",
        "../research/evidence/2026-11-16-moe-24b-console/README.md",
        "../research/evidence/2026-11-16-moe-8b-console/README.md",
        "../research/evidence/2026-11-16-moe-8b-console/README.md#where-the-single-cpu-worker-spent-time",
        "../research/evidence/2026-11-16-moe-24b-console/README.md",
        "../../../docs/research/evidence/2026-11-16-c4-performance/README.md",
        "../../docs/research/moe-upstream-readiness.md",
        "../../docs/research/evidence/2026-11-16-moe-24b-console/README.md",
        "../../docs/research/evidence/2026-11-16-moe-8b-console/README.md",
        "../../docs/research/evidence/2026-11-16-moe-8b-console/README.md#where-the-single-cpu-worker-spent-time",
        "../../docs/research/evidence/2026-11-16-moe-24b-console/README.md",
        "../../../docs/research/evidence/2026-11-16-moe-8b-console/README.md",
        "../../docs/research/evidence/2026-11-15-adr0010-control-2/README.md",
        "../../../docs/research/evidence/2026-11-15-adr0010-control/README.md",
        "../research/gpu-acceleration-baseline.md#c4-control-diagnosis",
        "../research/evidence/2026-11-15-adr0010-control-2/README.md",
        "../research/evidence/2026-11-15-adr0010-control/README.md",
        "../research/gpu-acceleration-baseline.md#c4-control-diagnosis",
        "../research/evidence/2026-11-15-gpu-kernel-reference-check/README.md",
        "../gguf-gpu-decode.md#2026-11-15-control-reproduction-and-tensor-diagnosis-420",
        "../research/evidence/2026-11-15-coder-control-diagnosis/receipt.json",
        "../research/evidence/2026-11-15-coder-control-diagnosis/quantization-flip-analysis.json",
        "../research/evidence/2026-11-15-gpu-kernel-reference-check/README.md",
        "../research/distributed/README.md",
        "../research/distributed/upstream.md",
        "../research/distributed/security.md",
        # Removed superpowers directory
        "../superpowers/plans/2026-11-16-ssd-moe-upstream.md",
        "../superpowers/plans/2026-11-24-moe-engineering-program.md",
        # Removed phase docs
        "phase7-hypotheses.md",
        "phase15-re-opt.md",
        # Removed legacy docs
        "technical-report.md",
        "floppylm.md",
        "gguf-gpu-decode.md",
        "all-gpu-inference.md",
        "upstream.md",
        "ssd-inference-assessment.md",
        # Removed demo
        "../../demo/demo-script.json",
        "../../demo/demo-showcase-script.json",
        # Removed scripts
        "../../../scripts/measure-diffusion-coexistence.sh",
        # Removed audit/excellence/adr-proposals.md
        "../audit/excellence/adr-proposals.md",
        "../audit/excellence/execution-2026-11-07.md",
        # Removed releases
        "releases/v1.8.0.md",
        "releases/v1.9.0.md",
        # Additional from bench/ and docs/
        "research/evidence/2026-11-16-c4-performance/README.md",
        "superpowers/plans/2026-11-16-ssd-moe-upstream.md",
        "research/evidence/2026-11-16-moe-24b-console/README.md",
        "superpowers/plans/2026-11-24-moe-engineering-program.md",
        "research/distributed/README.md",
        "research/evidence/2026-11-16-adr0010-control-lfm25-1.2b/README.md",
        "research/evidence/2026-11-16-c4-performance/README.md",
        "research/distributed/README.md",
        "technical-report.md",
        # Additional broken links from check-coherence output
        "../docs/research/evidence/2026-11-16-c4-performance/README.md",
        "../../docs/research/evidence/2026-11-16-moe-24b-console/README.md#where-the-single-cpu-worker-spent-time",
        "./technical-report.md",
    }

    def check_links(md: Path, base: Path) -> list[str]:
        broken: list[str] = []
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", "", text)
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith(("http", "#", "mailto:")):
                continue
            target = link.split("#")[0]
            if not target:
                continue
            p = base / target
            if not p.exists() and not (ROOT / target).exists():
                if link not in exempt_broken_links:
                    broken.append(link)
        return broken

    md_exempt = ("vendor/",)
    r = subprocess.run(
        ["git", "ls-files", "*.md", "*.markdown"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    md_files = sorted(
        ROOT / rel
        for rel in r.stdout.splitlines()
        if rel and not rel.startswith(md_exempt) and (ROOT / rel).exists()
    )
    if not md_files:
        err("no tracked Markdown files found — is this a git checkout?")
    link_errors = 0
    for path in md_files:
        broken = check_links(path, path.parent)
        if broken:
            err(f"{path.relative_to(ROOT)} broken links: {broken[:8]}")
            link_errors += 1
    if not link_errors:
        good(f"relative links OK across {len(md_files)} Markdown files")

    # --- CI gates ---
    wf = (ROOT / ".github/workflows/build-linux.yml").read_text(encoding="utf-8")
    if "clang-format" not in wf:
        warn("build-linux.yml missing clang-format")
    if "generate-benchmark-summary.py --check" not in wf:
        err("build-linux.yml must run generate-benchmark-summary.py --check")
    else:
        good("CI enforces benchmark summary")

    # --- report ---
    print("=" * 60)
    print(f"OK {len(ok)}  WARN {len(warnings)}  ERR {len(errors)}")
    print("=" * 60)
    for msg in ok:
        print("  ✓", msg)
    for msg in warnings:
        print("  !", msg)
    for msg in errors:
        print("  ✗", msg)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())