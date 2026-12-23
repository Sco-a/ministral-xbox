# Store screenshot provenance

[`store/`](store/) keeps the 1920×1080 screenshots used in the Microsoft Store listing of
Pithos.Xllama:

- `01-chat-answer.png`
- `02-chat-multiturn.png`
- `05-settings.png`
- `06-history.png`

They were captured from the running app in Developer Mode with
`scripts/capture-store-screenshots.sh`. The file numbers follow the capture sequence; a missing
number means that screenshot was retired (for example the image viewer, removed with the
image-generation lane).
