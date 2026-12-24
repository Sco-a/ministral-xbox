# Licence text sources

Exact upstream copies of licence texts redistributed with the MSIX
(`licenses/`). Do not paraphrase these files. `SOURCES.md` itself is not a
licence.

## llama.cpp — MIT

Statically linked into the shipping unified UWP binary. The MSIX copy is
`licenses/llama.cpp-LICENSE`.

- **Local file:** `LICENSES/llama.cpp-LICENSE`
- **Upstream file:** `LICENSE` at the `llama.cpp` submodule pin
  (`d81235049384534c167caea52b85a694f6103d14`,
  <https://github.com/ggml-org/llama.cpp>)
- **Licence:** MIT, Copyright (c) 2023-2026 The ggml authors

## Models (not in the MSIX)

The Ministral 3B weights are downloaded at runtime and are not part of this
repository or of the MSIX. Ministral 3B by Mistral AI is licensed under
Apache-2.0; the GGUF builds come from Hugging Face
(`unsloth/Ministral-3-3B-Reasoning-2512-GGUF` and
`unsloth/Ministral-3-3B-Instruct-2512-GGUF`); the projector is from
`ggml-org/Ministral-3-3B-Reasoning-2512-GGUF` (Apache-2.0). The model licence
is published with the upstream model card and is not bundled in this
repository or fetched by the app.
