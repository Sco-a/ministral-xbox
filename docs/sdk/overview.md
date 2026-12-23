# xllama core library

The xllama core is a C++ library for running large language models on Xbox One S consoles,
Linux and Windows. This fork targets the Xbox One S and serves Ministral 3B GGUF models through
llama.cpp. It provides a unified C++ interface for inference, sessions and preference capture.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    xllama core                       │
│                                                      │
│  SessionHub ── Session ── Backend (llama.cpp)       │
│       │              │                               │
│       │          RoutingPolicy                      │
│       │              │                               │
│       │          KvStore / PromptFit                │
│       │                                              │
│  ┌────┴────┬──────────────┐                        │
│  │Inference│   Pref.      │                        │
│  │  Params │   Capture    │                        │
│  └────┬────┴──────────────┘                        │
│       │                                            │
│  InferenceResult                                   │
└─────────────────────────────────────────────────────┘
```

Public headers define contracts and inline helpers. Session and inference implementations are
compiled into `xllama` (a static archive), which links the configured backend:

- **llama.cpp** — GGUF on CPU, with D3D12 GPU layers on the console (Linux and UWP).

## Quick Start

```cpp
#include <cstdio>

#include "xllama/session.h"
#include "xllama/session_hub.h"

int main() {
    xllama::SessionHub hub;

    xllama::SessionParams sp;
    sp.model_path = "models/ministral-3-3b-reasoning-2512-q4km";
    sp.n_ctx = 2048;
    sp.n_threads = 0;

    std::string err;
    std::lock_guard<std::mutex> lock(hub.mtx);
    auto* session = hub.ensure_locked("ministral-3-3b-reasoning-2512-q4km", sp, &err);
    if (!session) return 1;

    xllama::GenerateParams gp;
    gp.prompt = "What is the capital of France?";
    gp.n_predict = 64;
    gp.reuse_kv = true;

    auto result = session->generate(gp);
    if (result.success) {
        std::printf("%s\n", result.output_text.c_str());
    }
}
```

## Build Configuration

Linux CMake consumers link the `xllama` target. Its usage requirements include C++17 and the
public llama/ggml headers used by the backend integration types. The upstream chat library,
backend implementation headers and generated shaders are private to the build.

### CMake Options

| Option                | Default | Description                                                                 |
| --------------------- | ------- | --------------------------------------------------------------------------- |
| `XLLAMA_BUILD_PROBES` | `ON`    | Build benchmarking probes (membw, diskbw, gpubw, gpugemv, gpustep, ramceil) |

### Build Presets

```bash
cmake --preset linux-release
cmake --build build/linux-release -j$(nproc)

cmake --preset linux-test
cmake --build build/linux-test -j$(nproc)
ctest --test-dir build/linux-test --output-on-failure
```

### Probe Builds (Optional)

When `XLLAMA_BUILD_PROBES=OFF`, the CLI still builds but probe commands are unavailable.

```bash
cmake --preset linux-release -DXLLAMA_BUILD_PROBES=OFF
cmake --build build/linux-release -j$(nproc)
```

## Testing

```bash
cmake --preset linux-test
cmake --build build/linux-test -j$(nproc)
ctest --test-dir build/linux-test --output-on-failure
```

Key test files:

- `tests/test_prompt_budget.cpp` — `fit_prompt` and tool-transcript budgeting
- `tests/test_sampling.cpp` — sampling config agreement between surfaces

## Model Support

### Supported Backends

| Backend   | Format | Platforms                                   |
| --------- | ------ | ------------------------------------------- |
| llama.cpp | GGUF   | Linux, Windows/UWP (CPU + D3D12 GPU layers) |

### Supported Models

The catalogue is the SSOT: [model-selection.md](../model-selection.md) and
[`models.tsv`](../../models.tsv). The default chat model is
`ministral-3-3b-reasoning-2512-q4km` (`DefaultChatModelId()` in `uwp/MainPage.cpp`).

## License

SPDX-License-Identifier: MIT

## Contributing

See [AGENTS.md](../../AGENTS.md) for coding conventions and build instructions.
