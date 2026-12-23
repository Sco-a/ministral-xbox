# Web frontend (Pithos)

`index.html` is the chat frontend of the Pithos project
(https://github.com/benmaster82/Pithos), MIT licensed, copyright (c) 2026
benmaster82. It is imported here so this fork presents the same frontend.

It is embedded into the UWP server by `tools/embed-web.py` (regenerating
`uwp/webui_html.h`; `python3 tools/embed-web.py --check` and
`scripts/check-coherence.py` verify the committed copy matches) and served by
the LAN API at `/`; the health JSON moved to `/health`.

Edits to the page should stay minimal and be marked with a comment, so the
upstream file can be re-imported later.
