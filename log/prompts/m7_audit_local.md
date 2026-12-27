# M7: the audit on the local models (human interventions 73)

`scripts/audit_local.py`: one user message to each model on the human's llama.cpp server (`~/llm`, 127.0.0.1:8080,
`/v1/chat/completions`), in this order: the whole of `docs/audit_prompt.md` as of production log 158 (the text the
cloud auditors were given), the note below, then 24 frames from `edit/audit/ignore-all-audit-720p.mp4` (1280x720 JPEG,
`ffmpeg -q:v 3`), each after a line "Frame at m:ss.s (what it shows):". The frames' times and labels are the script's
`PICK` list and each run's `log/audits/raw/*_run.json`.

Settings: `reasoning_effort` "xhigh" (the one level all three models take, `~/llm/README.md`), `max_tokens` 49152,
`seed` 100 (`config/seeds.json` "audit_local"), the models' own sampling defaults otherwise, streamed. Models:
`qwen3.8-27b` (Qwen3.8-27B Q4_K_M), `glimmer-1.5` (Muse Glimmer 1.5 30B INT4, Meta's GGUF), `qwen4-35b-a3b`
(Qwen4-35B-A3B UD-Q4_K_M). No tools, no web access.

The note, verbatim (`{n}` is 24):

```


=== IN PLACE OF THE VIDEO ===
This app can't take a video, so here are {n} frames from the attached video instead, each labelled with its time and what it shows. Treat them as the video: you saw these frames and nothing else of the picture, and you heard no audio. Say so on your first line.
```
