# Building and deploying Pithos.Xllama onto the console

Two source paths: a **Windows host** with the UWP workload (shipping /
measured), and a **Linux crossbuild** using uwp-crossbuild + openappx (no
Windows VM). Companion notes: [uwp-constraints.md](uwp-constraints.md) and
[windows-dev-vm.md](windows-dev-vm.md).

## Windows host (MSVC)

This is the shipping and measurement path. Needs a Windows host with the UWP
workload (SDK 22621). Setup: [windows-dev-vm.md](windows-dev-vm.md).

```powershell
git clone --recursive https://github.com/gianlucamazza/xllama.git
.\scripts\build-uwp.ps1 -Configuration Release -Platform x64
```

Sideload the resulting MSIX with `scripts/deploy.sh` (command-line path in
[install-release.md](install-release.md#install-from-the-command-line)).

## Cross-building from Linux

End-to-end path using **uwp-crossbuild** + **openappx** (no Windows VM).

**Currency:** Linux launch observations date from 2026-08-08.

### One-page launch decision

| Goal                               | Path                                         | Status (upstream Series S observations)                                                                                                                                                  |
| ---------------------------------- | -------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Ship / measure product tok/s       | CI MSVC `build-uwp` → `xllama-appx` → deploy | **Launches.** See the latest app tag (`v*`) on the [releases page](https://github.com/gianlucamazza/xllama/releases) for package-bound validation.                                       |
| Compile + package from Linux       | uwp-crossbuild ≥ **0.5.4** + store `/MD`     | **Launches** (observed 2026-08-08 after 0.5.1's ntdll reroutes: window activated, GGUF model loaded). Unproven: first-boot provisioning, long uptime — product measurement stays CI MSVC |
| hello-uwp / non-filesystem samples | uwp-crossbuild `/MT` or store `/MD`          | Launches                                                                                                                                                                                 |

## Prerequisites

- `uwp-crossbuild` ≥ **0.5.4** installed or checkout with `scripts/` on `PATH`.
  0.5.4 compiles against one SDK version with that SDK's own UCRT, and honours
  per-source `ClCompile` metadata (`ggml_d3d12.cpp`'s include path); earlier
  versions stop in `llama.cpp/common/common.cpp` (`_putenv_s`) or in
  `ggml_d3d12.cpp`. The 0.5.1 ntdll reroutes remain the launch condition
  (0.5.0 compiles a PE that fails activation as `0x80040904`).
- `openappx` ≥ 0.6.3 (`pipx install 'openappx>=0.6.3'`)
- xwin splat at the SDK the projects target, version in full, then
  `fetch-sdk.sh`, `fetch-vclibs.sh` and `gen-msvcprt-app-static.sh`: see the
  uwp-crossbuild README. `uwp-check-deps` reports a splat at another SDK
  version, and `build.sh` refuses it.

  ```bash
  xwin --accept-license --arch x86_64 --sdk-version 10.0.22621 \
    --cache-dir ~/.cache/uwp-crossbuild/xwin-download \
    splat --output ~/.cache/uwp-crossbuild/xwin
  ```

- Device: `~/.config/xllama/xbox-env` and/or `~/.config/uwp-crossbuild/device-env`
- Signing: PFX whose subject equals `Identity/@Publisher` in
  `uwp/AppxManifest.xml` (`CN=xllama-dev` for the dev identity)

## Launchable package today (shipping path)

**CI MSVC (`build-uwp` → artifact `xllama-appx`) is the proven product path.** The latest app tag (`v*`) on the [releases page](https://github.com/gianlucamazza/xllama/releases)
identifies the exact MSIX and its validation gates.
Historical pre-release console and API checks for the 1.6.0 window used MSIX
`1.5.6.1037` and `1.5.6.1041`; see the source/package-bound
[validation record](../bench/results/2026-09-28-console-api-validation.json).
Historical **v1.5.4.0** evidence used `1.5.4.887` (10 gates including
`thinkdone`); **v1.5.3.0** used `1.5.3.873` (9 gates).
Earlier hybrid dual-CRT probes used `1.5.2.x` packages (upstream history).

## Architecture and crossbuild contract

This fork ships llama.cpp only: the UWP package has no `onnxruntime*.dll` and no
`onnxruntime-genai.dll`. The upstream ORT/GenAI dual-runtime packaging (an app-local desktop
CRT next to ORT) is history and is not reproduced here.

What the Linux crossbuild still must satisfy:

| Practice                                                                  | Class                         |
| ------------------------------------------------------------------------- | ----------------------------- |
| `WINAPI_FAMILY=APP`, static-lib family, partition guards, pe-import-audit | Architecture                  |
| Store `/MD` + `*_app` import libs for the **EXE**                         | Architecture                  |
| CreateFileW→CreateFile2 import shims                                      | **Debt — do not ship**        |
| Dual `XLLAMA_UWP \|\| PARTITION` guards                                   | **Debt — removed** from patch |
| Packaging Wine desktop CRT as product                                     | **Forbidden**                 |

Compile contract:

1. **Compile family = APP** (`--uwp`); static libs with `AppContainerApplication=true` get
   `--static-lib --uwp`.
2. **Guards = partition only** (`patches/0001-…`).
3. **Gate = pe-import-audit** (registry/affinity/desktop CRT **on the EXE**).
4. **Subsystem 6.02**; MTA held through `Application::Start` (gotcha 17).

```bash
# From the xllama repo root, with uwp-crossbuild on PATH (or UWP_CROSSBUILD_ROOT
# pointing at its checkout):
scripts/crossbuild-uwp.sh --out /tmp/xllama-layout --backend unified

# Fail closed on AppContainer-forbidden imports before pack/deploy
# (installed as uwp-pe-import-audit; pe-import-audit.sh in a uwp-crossbuild checkout)
uwp-pe-import-audit /tmp/xllama-layout/xllama.exe
```

`scripts/crossbuild-uwp.sh` is the entry point; do not call `build-project` directly. Before
it, the script applies the llama.cpp patches, pins C++/WinRT to `packages.config`, and writes
`uwp/generated/ggml-version.h` and `build-info.cpp`: the two actions
`uwp/generated-sources.targets` runs under MSBuild, which uwp-crossbuild lists and does not
evaluate. (`build-project` and `uwp-pe-import-audit` come from the **uwp-crossbuild** tooling
tree, not from a script under this repository.)

## Pack, sign, deploy

```bash
# Bump Version if an equal-or-higher package is already installed
# (edit layout AppxManifest Identity/@Version, e.g. 1.5.4.900)

openappx pack --root /tmp/xllama-layout --out /tmp/xllama.msix
openappx sign --package /tmp/xllama.msix --pfx ~/.config/uwp-crossbuild/dev.pfx
# or mint: openappx sign --make-test-cert 'CN=xllama-dev' --cert-out /tmp/xllama-dev-cert

source ~/.config/xllama/xbox-env
openappx deploy --device "https://${XBOX_IP}:${XBOX_PORT}" \
  --user "$XBOX_USER" --password "$XBOX_PASS" --insecure \
  --install-cert /tmp/xllama-dev-cert.cer   # once per cert
openappx deploy --device "https://${XBOX_IP}:${XBOX_PORT}" \
  --user "$XBOX_USER" --password "$XBOX_PASS" --insecure \
  --package /tmp/xllama.msix
```

> `openappx` takes credentials as flags, which are visible in `ps`; run it
> in a trusted shell. The signed package itself needs no password.

## Compile / link / launch matrix (xllama-specific)

| Issue                                   | Symptom                                     | Fix / status                                                                                     |
| --------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| `CACHE_LINE_SIZE` under clang-cl        | compile fail in ggml                        | `llama.cpp/ggml/src/ggml-cpu/ops.h` skips feature-test when clang-cl                             |
| VCLibs not declared                     | install OK, launch `0x80070002`             | `PackageDependency` Microsoft.VCLibs.140.00 in AppxManifest                                      |
| Store `/MD` + raw `libcpmt`             | LLD `FAILIFMISMATCH` RuntimeLibrary         | never mix MT archive into MD (gotcha 21)                                                         |
| Desktop family compile (old toolchain)  | PE imports registry/affinity → `0x8027025b` | uwp-crossbuild sets `WINAPI_FAMILY=APP`; apply AppContainer patch                                |
| Forbidden imports (registry / affinity) | `0x8027025b` after install                  | `./scripts/apply-llama-patches.sh` + uwp-crossbuild `pe-import-audit`                            |
| Product launch (proven)                 | —                                           | **CI MSVC** for shipping/measurement; crossbuild launch observed 2026-08-08 (≥ 0.5.1, GGUF path) |

### Pre-deploy import audit (uwp-crossbuild)

```bash
# After crossbuild-uwp.sh produces a layout (tool from uwp-crossbuild ≥ 0.5.0):
uwp-pe-import-audit /tmp/xllama-layout/xllama.exe
# Fail closed on RegOpenKey* / SetThreadAffinityMask / desktop CRT DLLs.
```
