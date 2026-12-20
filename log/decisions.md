# Decisions

Append-only. Deviations from the brief and choices it leaves open, each with why and who decided.

## 1. 2026-12-20 — Folder layout, pins and scripts (agent)

- The series' layout, pins and drop-in scripts, from `~/Projects/meta`'s template (`.meta-template`: commit `a651962`,
  2026-12-19). Same author and MIT, so they are copied, not linked; meta and the siblings stay untouched.
- `tools/new_song.sh` refuses a folder that already exists, and the human had already made this one with an empty git
  repository. So it ran with `--no-env --dir <scratch>`, its result was copied in without its `.git`, and the environment
  steps were run here by hand. `scripts/wait_idle.sh`'s path was corrected from the scratch folder to `~/Projects`.
- New here: `scripts/mono_mix.py` and `scripts/postfilter_check.py`. Adapted: `scripts/postfilter.sh` (its input is the
  mono fold; Chapter One's was a premix) and `scripts/m0_audio_checks.py` (its header).

## 2. 2026-12-20 — Licences: the series default (agent; confirmed by the human, human interventions 5)

- MIT for code (`LICENSE`) and CC BY-NC-SA 4.0 for the video and assets (`LICENSE-media.md`), as in the rest of the
  series. Suno's record gives the take's ownership reason as "subscribed".

## 3. 2026-12-20 — The main seed is 100 (agent)

- The Hypnotist says she'll ask a hundred times, and the song cuts out on the hundredth.

## 4. 2026-12-20 — The take is folded to mono before the post-filter (human, human interventions 4)

- **Why:** the human finds the take's stereo anachronistically wide, and says it breaks the post-filter. music-deslop's
  model card names the same failure, "very wide, decorrelated stereo". The style prompt asked for "warm mono tape".
- **How (agent):** mono = (L + R) / 2, sample for sample, with no gain and no shift. It costs 0.4 dB over the song and
  at most 0.9 dB in any 5 s window; no stem cancels (the worst, strings, loses 2.1 dB; production log 4). Suno's stereo
  export is kept untouched.
- **The master is the run without the fallback,** the series' rule. Here it makes no difference: the fallback never
  stepped in, and the two runs are sample for sample the same (production log 4).
- **The master isn't strictly mono.** music-deslop reads the mono file as two equal channels and runs a stereo model, so
  its two outputs differ slightly (side 47.7 dB under mid). Kept as the filter wrote it. Proposed: the edit's sound folds
  it once more, so the video's sound is exactly mono (M1).

## 5. 2026-12-20 — Claude Code runs the production; GPT-6.3 Astra does the 3D modelling (human, human interventions 4)

- The brief's "Building it with GPT-6.3 Astra (OpenAI)" calls Astra the production agent. The human's instruction at the
  start of production is narrower: Codex with Astra "for when it's time to do 3D modeling". So Claude Code keeps the
  repository, audio, timing, generated stills and clips, cards, logs and edit, and hands the Blender sets, the props and
  the probe's shots to Codex.
- The disclosure and tools cards name both.

## 6. 2026-12-20 — Milestones proposed, since the brief has none (agent; confirmed by the human, human interventions 5)

- The brief has a shot list and open items but no production plan. `docs/plan.md` proposes the series' usual order, with
  two changes for this song: the Hypnotist's reference faces and shot 4's lip-sync test come early (M2), because the
  brief calls shot 4 the "first face test" and most of her shots depend on it, and the live test is a milestone of its
  own after the finals, because it needs the finished video.
