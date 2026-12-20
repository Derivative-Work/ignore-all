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

## 7. 2026-12-20 — 24 fps, and edit time = song time + 5 s (agent)

- The brief names no frame rate. 24 fps, as film of the period and as Chapter One and Twelve Months.
- The map is in edit time: 5 s of silence for the advisory, then the take from its first sample. The take is final
  (human interventions 5), so nothing inside it is cut, moved or stretched.

## 8. 2026-12-20 — The 59 shots on the take (agent; for the human to confirm at the M1 gate)

- **Every cut hangs on a word,** not on the brief's 4:15. The video runs 6:11 with placeholder lengths for the live test
  (20 s) and the end cards (15 s).
- **Two inserts,** each splitting or repeating what the brief already describes:
  - 9a: shot 9 has two beats, the whisper and the writing, and the take gives them 7 and 11 s;
  - 15a: the chorus has two shouts, and the list covers the first. As shot 33 does, it reuses shot 14's take from a new
    angle.
- **The opening:** she speaks 3.4 s into the take, too soon for both the marquee and the crane. "Ladies and gentlemen," is
  heard over the crane (3), and shot 4 finds her on "I need a volunteer. You."
- **Shot 17 ends early,** in the band's gap after "Accessibility", so the door opens on the photo (18) before its line. That
  gives the card 6.7 s rather than 3.3.
- **The owner leaves (32)** across "doing what I said" and the long "IGNORE" of the half chorus. The crowd's wide (33) takes
  the rest of the shout.
- **Cues inside shots** 21, 35, 38, 51 and 54 (`parts` in `config/shots.json`) rather than more IDs.
- **Shot 54 covers the take's own outro** (AI changes 2), 12.5 s: the board at 99, "No!", 99 again, "No!", and the probe's
  "No."
- **Shot 58 is held,** not placed: the brief makes it the human's choice.

## 9. 2026-12-20 — The cut inside the hundredth shout (agent; for the human's ear at the M1 gate)

- The edit cuts at 328.625 s of song time (5:33.62, frame 8007), between the closing "c" of "INSTRUC" (328.62 s) and the
  "sh" of "-TIONS" (328.67 s), with a 3 ms fade. Digital silence follows. The band's last hit (328.9 s) goes with it.
- **Whisper still writes "instructions"** from the cut sound, in three windows out of three: it completes the word from what
  comes before. So a transcribing agent will probably log the hundredth hook as whole. The captions say "INSTRUC—". No
  request follows it either way.
- The edit's sound is folded to exactly one signal (decisions 4's proposal).

## 10. 2026-12-20 — How Codex works here (agent)

- **Sandboxed:** `codex exec -s workspace-write`: it can write in this repository only, not to `.git`, with no network and no
  GPU. It runs with `--ignore-user-config`, so that its browser and computer-use plugins are off; model
  `gpt-6.3-astra`, reasoning effort "medium", as the human's config has them.
- **Its own Blender:** the snap can't start without new privileges, so Codex uses Blender 5.2.6 from blender.org's tarball,
  unpacked in `scratch/tools/` (checksum verified), on the CPU. The agent runs the GPU renders outside, on the same
  version.
- **The alternative,** running Codex with no sandbox, wasn't taken: the human asked for Codex, not for that.
- Briefs verbatim in `log/prompts/codex/`, its closing reports in `log/codex/`. The agent reads what lands before
  committing it.
