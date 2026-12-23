#!/usr/bin/env python3
"""Cross-check product SSOT: code, catalogue, pins, docs, generated benchmarks.

Exit 0 if coherent; non-zero with a report on failure. Safe to run without a
console. Requires nothing beyond the repo tree.

Usage (from repo root):
  python3 scripts/check-coherence.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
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

    # Ministral-only product: no legacy model families in the manifest.
    non_ministral = sorted(n for n in cat if not n.startswith("ministral-"))
    if non_ministral:
        err(f"manifest has non-Ministral catalogue entries: {non_ministral}")
    else:
        good(f"catalogue contains only Ministral entries ({len(cat)})")

    # models.tsv and uwp/models/manifest.json must agree row by row (D0).
    tsv_rows: list[list[str]] = []
    for lineno, line in enumerate(
        (ROOT / "models.tsv").read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("	")
        if len(cells) != 8:
            err(f"models.tsv:{lineno}: expected 8 tab-separated fields, got {len(cells)}")
            continue
        tsv_rows.append(cells)
    if not tsv_rows:
        err("models.tsv has no model rows")
    manifest_by_id: dict[str, tuple[dict, dict]] = {}
    for e in manifest["models"]:
        if e.get("kind") != "gguf" or not e.get("hf_base_url"):
            continue
        ggufs = [f for f in e.get("files", []) if (f.get("filename") or "").endswith(".gguf")]
        for idx, f in enumerate(ggufs):
            if idx == 0:
                fid = e["name"].lower()
            elif f.get("role") == "mmproj":
                fid = e["name"].lower() + ".mmproj"
            else:
                fid = f"{e['name'].lower()}.part{idx + 1}"
            manifest_by_id[fid] = (e, f)
    before = len(errors)
    matched = 0
    for row in tsv_rows:
        rid, _filename, nbytes, sha, _status, _ram, url, _desc = row
        hit = manifest_by_id.get(rid)
        if not hit:
            err(f"models.tsv row {rid} has no manifest.json entry")
            continue
        e, f = hit
        if int(nbytes) != int(f.get("approx_bytes") or -1):
            err(f"models.tsv {rid}: bytes {nbytes} != manifest {f.get('approx_bytes')}")
        if sha != f.get("sha256"):
            err(f"models.tsv {rid}: sha256 differs from manifest.json")
        remote = f.get("remote", f.get("filename", ""))
        if remote.startswith(("http://", "https://")):
            expected_url = remote
        else:
            expected_url = e["hf_base_url"].rstrip("/") + "/" + remote
        if url != expected_url:
            err(f"models.tsv {rid}: url {url} != manifest {expected_url}")
        matched += 1
    if matched != len(tsv_rows):
        err(f"models.tsv has {len(tsv_rows)} rows but {matched} matched manifest.json")
    if len(errors) == before:
        good(f"models.tsv and manifest.json agree ({matched} rows)")

    # models-v1 hosting is retired; no catalogue entry may point at it.
    models_v1 = "https://github.com/gianlucamazza/xllama/releases/download/models-v1"
    hosted = [n for n, e in cat.items() if e.get("hf_base_url") == models_v1]
    if hosted:
        err(f"retired models-v1 hosting is still referenced by {hosted}")
    else:
        good("no models-v1 catalogue URLs")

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
                "mmproj",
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
    m = re.search(r"DefaultChatModelId\(\).*?return L\"([^\"]+)\"", mp, re.S)
    if not m:
        err("DefaultChatModelId not found")
    else:
        default = m.group(1)
        first_validated = next(
            (row[0] for row in tsv_rows if row[4] == "validated"),
            None,
        )
        if default != first_validated:
            err(
                f"DefaultChatModelId {default} != first validated models.tsv row "
                f"{first_validated}"
            )
        else:
            good(f"DefaultChatModelId={default}")

    rp = (ROOT / "include/xllama/routing_policy.h").read_text(encoding="utf-8")
    # MINISTRAL: product is GGUF D3D12, no DML/ORT routing.
    # The DML allowlist should be empty. Check that no GPU model is allowed via DML.
    if 'gpu_model == "smollm2-360m-dml-fp16-v2"' in rp:
        err("routing_policy.h still contains legacy DML allowlist (smollm2-360m-dml-fp16-v2). Product is Ministral GGUF D3D12 only.")
    else:
        good("DML allowlist empty (Ministral is GGUF D3D12)")
    vcx_text = (ROOT / "uwp/xllama.vcxproj").read_text(encoding="utf-8")
    cmake_text = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
    ort_define = re.search(r"<XllamaOrtDefine>\s*([^<\s][^<]*?)\s*</XllamaOrtDefine>", vcx_text)
    if (
        ort_define
        or re.search(r"XLLAMA_USE_ORT|onnxruntime|DirectML", cmake_text, re.I)
    ):
        err("removed ORT/DirectML lane still configured in CMakeLists.txt or xllama.vcxproj")
    else:
        good("no ORT/DirectML lane in build files")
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
    extra_pins = sorted(set(pins) - set(expect_pins))
    if extra_pins:
        err(f"packages.config has unexpected packages: {extra_pins}")
    for k, v in expect_pins.items():
        if pins.get(k) != v:
            err(f"packages.config {k}={pins.get(k)} expected {v}")
        else:
            good(f"pin {k}={v}")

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

        readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
        if re.search(r"xllama-demo-v\d+\.\d+\.\d+\.(?:gif|mp4)", readme_text):
            err("README cites a removed demo video; this fork ships no demo pipeline")
        else:
            good("no demo manifest and no demo claim in the README")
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
    mh = (ROOT / "uwp/MainPage.h").read_text(encoding="utf-8")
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
    r = subprocess.run(
        ["git", "ls-files", "*.md", "*.markdown"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    for rel in r.stdout.splitlines():
        if rel.startswith(("llama.cpp/", "bench/results/")):
            continue
        path = ROOT / rel
        if not path.exists():
            continue
        for m in re.finditer(
            r"scripts/([A-Za-z0-9_./-]+\.(?:sh|py|ps1))", path.read_text(encoding="utf-8")
        ):
            script_refs.add(m.group(1))
    missing = [s for s in sorted(script_refs) if not (ROOT / "scripts" / s).exists()]
    if missing:
        for s in missing:
            err(f"doc references missing scripts/{s}")
    else:
        good(f"{len(script_refs)} script refs resolve across tracked Markdown")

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

    # --- every catalogue model is documented, and no doc invents one ---
    mm_path = ROOT / "docs/model-matrix.md"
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
        dangling, evidence_ok = [], 0
        for tok in sorted(claimed - set(cat) - status_vocab):
            if tok.endswith(
                (".md", ".csv", ".json", ".jsonl", ".txt", ".py", ".sh", ".h", ".cpp")
            ):
                continue
            if "_" in tok:  # code identifiers (strip_thinking_content, ...)
                continue
            if tok.endswith(".mmproj") and tok[: -len(".mmproj")] in cat:
                evidence_ok += 1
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

    # corrected sizes present and close to the catalogue's validated row
    before_sizes = len(errors)
    for path, needles in [
        ("docs/model-selection.md", ["~2.15 GB"]),
        ("docs/using-the-app.md", ["~2.15 GB"]),
        ("README.md", ["~2.15 GB"]),
    ]:
        text = (ROOT / path).read_text(encoding="utf-8")
        for n in needles:
            if n not in text:
                err(f"{path} missing {n}")
    tsv_sizes = {row[0]: int(row[2]) for row in tsv_rows}
    for name, claimed_mb in [("ministral-3-3b-reasoning-2512-q4km", 2146)]:
        actual = tsv_sizes[name] / 1e6
        if abs(actual - claimed_mb) > 1.0:
            err(f"models.tsv {name}={actual:.1f} MB vs claimed ~{claimed_mb}")
    if len(errors) == before_sizes:
        good("catalogue size headlines match the catalogue (±1 MB rounding)")

    # --- evidence files ---
    h9_rows = 0
    h9_path = ROOT / "bench/results/2026-09-30-h9-rescore.jsonl"
    h9_bad = None
    for lineno, line in enumerate(h9_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if (
            not isinstance(row.get("model"), str)
            or not row.get("model")
            or not isinstance(row.get("task_id"), str)
            or not isinstance(row.get("pass"), bool)
        ):
            h9_bad = lineno
            break
        h9_rows += 1
    if h9_bad is not None:
        err(f"H9 rescore row {h9_bad} is missing model/task_id/pass")
    elif not h9_rows:
        err("H9 rescore historical source is empty")
    else:
        good(f"H9 rescore evidence shape OK ({h9_rows} historical rows)")

    # #597: standard benchmarks are informational. H9 stays the quality source
    summary_policy = json.loads((ROOT / "bench/benchmark-summary.json").read_text(encoding="utf-8"))
    bench_md = (ROOT / "docs/benchmarks.md").read_text(encoding="utf-8")
    # For Ministral-only product, quality section is optional/empty
    if "quality" in summary_policy and summary_policy["quality"]["source"] != "2026-09-30-h9-rescore.jsonl":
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
    def md_slugs(text: str) -> set[str]:
        slugs: set[str] = set()
        counts: dict[str, int] = {}
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        for line in text.splitlines():
            for m in re.finditer(r'<a\s+(?:id|name)=["\']([^"\']+)["\']', line):
                slugs.add(m.group(1))
            if not line.startswith("#"):
                continue
            h = re.sub(r"^#+\s*", "", line)
            h = re.sub(r"\s+#+\s*$", "", h).strip().lower()
            h = re.sub(r"[^\w\s-]", "", h)
            h = re.sub(r"\s+", "-", h)
            n = counts.get(h, 0)
            counts[h] = n + 1
            slugs.add(f"{h}-{n}" if n else h)
        return slugs

    slug_cache: dict[Path, set[str]] = {}

    def get_slugs(path: Path) -> set[str]:
        if path not in slug_cache:
            slug_cache[path] = md_slugs(path.read_text(encoding="utf-8"))
        return slug_cache[path]

    def check_links(md: Path, base: Path) -> list[str]:
        broken: list[str] = []
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", "", text)
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith(("http", "mailto:")):
                continue
            target_part, _, frag = link.partition("#")
            if not target_part:
                if frag and frag not in get_slugs(md):
                    broken.append(link)
                continue
            p = base / target_part
            if not p.exists() and not (ROOT / target_part).exists():
                broken.append(link)
                continue
            target = p if p.exists() else ROOT / target_part
            if (
                frag
                and target.is_file()
                and target.suffix.lower() in (".md", ".markdown")
                and frag not in get_slugs(target)
            ):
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

    # --- embedded web asset ---
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools/embed-web.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode != 0:
        err(f"tools/embed-web.py --check failed: {r.stderr or r.stdout}")
    else:
        good("uwp/webui_html.h matches uwp/web/index.html")

    # --- CI gates ---
    wf = (ROOT / ".github/workflows/build-linux.yml").read_text(encoding="utf-8")
    if "clang-format" not in wf:
        warn("build-linux.yml missing clang-format")
    if "generate-benchmark-summary.py --check" not in wf:
        err("build-linux.yml must run generate-benchmark-summary.py --check")
    else:
        good("CI enforces benchmark summary")
    if "tests/test_models_tsv.py" not in wf:
        err("build-linux.yml must run tests/test_models_tsv.py")
    else:
        good("CI runs the catalogue TSV/manifest contract test")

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