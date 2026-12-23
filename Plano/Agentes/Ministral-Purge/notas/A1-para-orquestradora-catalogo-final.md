# Catálogo Final — A1 para Orquestradora

## models.tsv FINAL (apenas Ministral)

```tsv
# Models the app downloads at runtime. None of them is ever packaged in the
# MSIX: the Xbox build has a fixed app-storage budget and swaps models instead.
#
# One model per line, fields separated by TABs:
#   id  file  bytes  sha256  status  ram_gb  url  description
# - id: name passed to --download-model=ID (lower case, digits, '.', '-').
# - file: name it gets in the models directory (no folders).
# - bytes: exact file size; a download that does not match is never put in place.
# - sha256: exact file hash, checked after the transfer.
# - status: validated (checked against a reference) or experimental (loads and
#   runs, downloaded only when named). The first validated line is the default.
# - ram_gb: RAM needed for comfortable use.
# - url: HTTPS, revision-pinned when possible.
# - description: free text.
# - ID.mmproj is the projector of model ID and comes along with it.
#
# Regenerate with tools/gen-models-tsv.py after editing the catalogue.
ministral-3-3b-reasoning-2512-q4km	Ministral-3-3B-Reasoning-2512-Q4_K_M.gguf	2146496256	a2648395d533b6d1408667d00e0b778f3823f3f3179ba371f89355f2e957e42e	validated	3	https://huggingface.co/unsloth/Ministral-3-3B-Reasoning-2512-GGUF/resolve/main/Ministral-3-3B-Reasoning-2512-Q4_K_M.gguf	Ministral 3 3B Reasoning 2512 (Q4_K_M · GGUF · D3D12)
ministral-3-3b-reasoning-2512-q4km.mmproj	mmproj-Q8_0.gguf	448285088	f0e34ffcc888dfe1d05d6615426d6a5674b27d2e55a4043a1ec3964febaae0f7	validated	2	https://huggingface.co/ggml-org/Ministral-3-3B-Reasoning-2512-GGUF/resolve/main/mmproj-Ministral-3-3B-Reasoning-2512-Q8_0.gguf	Ministral 3 3B Reasoning 2512 (Q4_K_M · GGUF · D3D12) (mmproj)
ministral-3-3b-instruct-2512-q4km	Ministral-3-3B-Instruct-2512-Q4_K_M.gguf	2146497824	fd46fc371ff0509bfa8657ac956b7de8534d7d9baaa4947975c0648c3aa397f4	experimental	3	https://huggingface.co/unsloth/Ministral-3-3B-Instruct-2512-GGUF/resolve/main/Ministral-3-3B-Instruct-2512-Q4_K_M.gguf	Ministral 3 3B Instruct 2512 (Q4_K_M · GGUF · D3D12)
```
