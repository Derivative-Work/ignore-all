# Production log

Append-only. One entry per generation, render or analysis step, with the command and output paths. Planning-chat
message numbers follow `docs/planning_chat/planning_chat.md` (snapshot index + 1). Song time is the take's timeline;
edit time is the video's.

## 1. 2026-12-20 — Project setup and captures (no GPU)

- **Brief** read with the docs tools (doc `27fbf357-93d8-4ea0-9b77-d0ea54ec6b72`,
  https://claude.ai/artifact/5wNUMR7zVsSYxHrFRskKA9): its one tab ("Tab 1", `37dba690-4792`, body `a0adf680-3e35`) at
  rev 28. Raw read kept as `docs/brief_reads/tab1_rev28.json`; mirrored with
  `python3 -I scripts/mirror_brief.py docs/brief_reads/tab1_rev28.json docs/brief.md "its one tab, Tab 1"`.
- **Planning chat:** `node scripts/fetch_share.mjs https://claude.ai/share/c2b5c7b6-bafd-4caf-9ac7-096dcdb6b403 docs/planning_chat/planning_chat`
  → `planning_chat.json` (snapshot "Planned song: Ignore All Previous Instructions (computer control agents)", taken
  2026-12-20T06:06:38Z, 22 messages, indices 0–21 with none missing, 2026-12-15T14:51Z to 2026-12-16T06:21Z);
  `python3 -I scripts/chat_snapshot_to_md.py … > planning_chat.md` (552 lines). The snapshot has no email addresses. It
  doesn't carry the chat project's notes (`claude/skydive-notes.md`, which Claude mentions saving) or the doc's contents.
  It does name the human's 2023 employer and quote their LinkedIn (`docs/plan.md`, question 6).
- **Suno take:** `node scripts/fetch_suno.mjs https://suno.com/s/TBbDyaP1anMsJydX docs/suno` (resolves to
  `suno.com/song/08ceebda-…?sh=TBbDyaP1anMsJydX`, 19 JSON responses);
  `python3 -I scripts/suno_clip.py docs/suno 08ceebda-4a02-43b2-a826-cefb3f1e78c4` → `docs/suno/clip.json`,
  `docs/suno/lyrics.txt` (copied to `lyrics/as_pasted.txt`). Settings and prompt in `log/prompts/m0_suno.md`. The page
  counted 69 plays at capture. The record's media URLs weren't fetched: the take comes from the human's own download
  (entry 2).
- **Lyrics as pasted** = the brief's Suno paste block (v0.2) but for one section tag (`log/prompts/m0_suno.md`).
- **Scaffold:** `~/Projects/meta/tools/new_song.sh ignore-all --dir <scratch> --brief 5wNUMR7zVsSYxHrFRskKA9 --no-env`,
  copied into this folder's empty repository (decisions 1).
- **Environment:** `uv lock && uv sync --locked` (torch 2.8.0+cu128, WhisperX 3.8.6, librosa 1.0.1; the same versions as
  the template's lock, package by package); NLTK data copied from `meta/large` (`go-w`); `PUPPETEER_SKIP_DOWNLOAD=1 npm ci`
  (Chrome 148.0.7778.97 already in `~/.cache/puppeteer`).
- **Machine at start:** GPU idle (RTX 5090, driver 595.112.07, 631 MiB in use by the desktop); load 0.24; 32 GB RAM
  available; 140 GB free on `/` (86% used). No other project's job running. Blender 5.2.6 LTS; ComfyUI v0.42.1 in
  `~/ComfyUI` (FLUX.2 [dev], LTX-2.3, LongCat-Video-Avatar 1.6); codex-cli 0.179.0, logged in with ChatGPT,
  `model = "gpt-6.3-astra"`, effort "medium". Neither ComfyUI nor Codex was run.

## 2. 2026-12-20 — Audio import (no GPU)

The stems were unzipped into an empty scratch folder (flat names checked first), then copied with `cp -p`. Git-ignored;
in the manifest.

| File | Source | Format | Length | Notes |
| --- | --- | --- | --- | --- |
| `audio/song/ignore-all-suno.wav` | `~/Downloads/Ignore All Previous Instructions.wav` (file time 2026-12-20 00:36 local) | WAV 48 kHz stereo s16 | 333.920 s | Suno's export: comment "made with suno; created=2026-12-16T05:32:08Z; id=08ceebda-…"; −15.9 LUFS; sample peak −2.68 dBFS; sha256 `54d1c2af…` |
| `audio/stems/suno/` (11) | `~/Downloads/Ignore All Previous Instructions Stems.zip` (00:39; sha256 `f9c2209d…`) | WAV 48 kHz stereo s16 | 333.920 s each | Suno Studio's export: comment "made with suno studio; created=2026-12-20T05:38:09Z"; its names kept: 0 Lead Vocals, 1 Backing Vocals, 2 Drums, 3 Bass, 4 Guitar, 5 Keyboard, 6 Percussion, 7 Strings, 8 Synth, 9 Brass, 10 Woodwinds |

## 3. 2026-12-20 — Audio checks (CPU)

`OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/m0_audio_checks.py` → `timing/m0_audio_checks.json`.

- **The stems are separations, not the song's parts.** Their sample-level sum misses the song by −8.0 dB of residual
  (−8.8 dB at the best single gain, 0.86), −17.5 to −5.0 dB per 5 s window (median −8.7). Timings come from the stems;
  levels from the song.
- **What sounds where** (10 ms RMS above −50 dBFS, of 333.9 s): percussion 266.7 s, bass 256.9 s, lead vocal 256.6 s,
  drums 201.0 s, keyboard 170.2 s, brass 91.9 s, backing vocals 74.1 s, guitar 43.5 s, strings 31.2 s, synth 22.3 s,
  woodwinds 12.3 s.
- **One silence:** below −60 dBFS for 0.3 s or more only at the end, 332.83–333.92 s. Sound from 0.17 to 332.72 s.
- **Tempo:** about 124.5 bpm, not the brief's 112 (AI changes 1; straight-line fits to the beat tracker's beats, inline).
- **The lead's pitch** (inline: pYIN on the lead stem at 16 kHz, 65–700 Hz, voiced frames above −40 dBFS, median per
  10 s): AI changes 1.

## 4. 2026-12-20 — The mono fold and the post-filter (GPU: music-deslop M6f 10k, 72 s)

Human interventions 4; decisions 4.

- **The fold:** `OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/mono_mix.py` → `audio/mix/ignore-all-mono.wav` (48 kHz,
  one channel, 24-bit, peak −2.94 dBFS, sha256 `05c51715…`) and `timing/mono_check.json`. It loses 0.4 dB over the song,
  at most 0.9 dB in any 5 s window (at 180, 290 and 325 s), and 0.1 dB in the lead vocal and bass. The strings lose the
  most, 2.1 dB. Nothing cancels.
- **The post-filter:** `scripts/power_run.sh m0_postfilter scripts/postfilter.sh` →
  `audio/mix/ignore-all-mono-m6f10k-{nofallback,fallback}.wav` (48 kHz, two channels, 24-bit) and
  `log/render_logs/m0_postfilter.log`. music-deslop at `bb374a4` (clean tree), weights sha256 `8ec6156d…`,
  `--source suno`, strength 1.0. 36.9 s and 35.5 s.
- **The checks:** `OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/postfilter_check.py` →
  `timing/postfilter_check.json`.
  - **The fallback never stepped in.** It reports no passage, and the two runs are sample for sample the same. On the mono
    fold, the model's output never turns noisy by its own measure. The stereo take wasn't post-filtered for comparison.
  - Same length, no shift. −16.4 LUFS, the same as the fold played on two channels; sample peak −2.86 dBFS.
  - **The change is small:** 39.7 dB under the song, even across the bands (−38.0 to −40.7 dB). Chapter One's was 27.3 dB
    under. Why isn't known.
  - The output is nearly, not exactly, mono: its side is 47.7 dB under its mid.
- **Unheard by the agent.** Clips of 10–30 s, where the change is among its largest, for the human's ear:
  `audio/check/m0_1_suno_stereo_10s.wav`, `m0_2_mono_10s.wav`, `m0_3_mono_postfiltered_10s.wav` and
  `m0_4_difference_plus30dB_10s.wav` (cut inline).
- **Power and memory:** GPU 5.3 Wh, peak 567 W; UPS 9.2 Wh, peak 783 W; peak VRAM 4.4 GB; lowest 25.7 GB RAM available
  (`log/render_logs/m0_postfilter_power.json`, `_mem.log`).

## 5. 2026-12-20 — M1: transcripts, the lyrics as sung, and who sings what (GPU: WhisperX, under a minute)

- **Transcripts:** `scripts/power_run.sh m1_transcribe scripts/m0_transcribe.sh` (WhisperX large-v3, word timestamps) on
  the lead and backing stems and the song → `timing/whisper_{lead,backing,song}.json` and logs (15, 7 and 8 s). GPU
  0.7 Wh, peak 325 W; peak VRAM 5.4 GB; lowest 28.9 GB RAM available.
- **Spot checks:** `scripts/power_run.sh m1_spot "… .venv/bin/python -I scripts/m1_spot_checks.py"` (from Sugar Push's) →
  `timing/m1_spot_checks.json`: 17 short windows transcribed alone on the lead, the backing, the two summed and the
  master, where the first pass skipped the shouts or the sources disagree; a clip of each in `audio/check/m1_*.wav`. GPU
  0.6 Wh; peak VRAM 5.5 GB.
- **The lyrics as sung:** `lyrics/as_sung.txt`, 68 lines, each marked with who has it, spoken or sung, and its stem. Draft
  until the human's listen. The take sings the pasted words to the end of the final chorus; the outro differs
  (AI changes 2).
- **Voices:** `scripts/voices_check.py` → `timing/voices.json` (pYIN on the lead stem, the median pitch of each line; needs
  entry 6's alignment). The two keep their own lines through the whole take. The Hypnotist: 230 Hz spoken, 294 Hz sung
  (medians of her lines). The Volunteer: 80 Hz spoken, 193 Hz sung. It agrees with the human's ear (human interventions
  5). A first version with a stricter threshold found no voiced frames in the Volunteer's speech, and was replaced.

## 6. 2026-12-20 — M1: alignment and the bar grid (GPU: WhisperX's aligner, 7 s; CPU)

- **Alignment:** `NLTK_DATA=$PWD/.venv/nltk_data .venv/bin/python -I scripts/align_lyrics.py` (Chapter One's, with this
  song's voices) → `timing/words.json`: every line aligned alone on its stem, in its window from `config/timing.json`. Eight
  words score under 0.3 (five of them "I", "An", "in" and the like); each line's first word sits on an onset. The first
  "Ninety-nine" is capped at 312.45 s, where the voice goes on without words (`line_end_max`).
- **Bars:** `OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/bars.py` (Chapter One's, at four pulses a bar) →
  `timing/bars.json` and `audio/check/click_bars.wav`. The pulse is steady; the bar phase isn't sure. Margins run from
  1.05 to 2.70, under 1.3 in four of twelve passages, and the phase moves between sections (Bridge, Verse 4, Outro).
  **No cut depends on it:** every cut hangs on a word, or on the nearest pulse (shots 2 and 47).

## 7. 2026-12-20 — M1: the timing map, the edit's sound and the slate (CPU)

Decisions 7–9.

- **The shots:** `config/shots.json`, the brief's table verbatim with an anchor for each cut, and two proposed inserts;
  `config/edl.json`, the edit list.
- **The map:** `.venv/bin/python -I scripts/timing_map.py` (Chapter One's, without its bells and added sounds) →
  `timing/map.json` and `edit/audio_edl.md`. 60 shots, contiguous, 8,895 frames, 6:10.62; 68 lines.
  - By type: Blender sets 165 s, generated performer 91 s, probe 66 s, code 22 s, real footage 27 s (the closing's
    placeholders included).
  - Shortest: the probe's "No." (53) 1.04 s; 23, 31 and 6 about 2 s. Longest inside the song: 51 (three cuts inside it)
    18.3 s, 22 (the probe and its owner) 15.9 s, 54 12.5 s, 16 11.4 s, 9a and 48 10.7 s.
- **The edit's sound:** `.venv/bin/python -I scripts/audio_edit.py` → `edit/audio/ignore-all-edit-nofallback.wav` (48 kHz,
  24-bit, both channels the same sample for sample), a copy with a tick on every cut (`-cutcheck`), the unfiltered fold
  for comparison (`-unfiltered`), and `timing/audio_edit.json`. Gain +1.9 dB: **−14.4 LUFS, −1.0 dBTP.** The peak stops it
  short of −14, with no limiter, as in Chapter One.
- **The cut:** found from the aligner's letter times on both vocal stems and the master's level in 10 ms steps (inline).
  Checked: silence from the cut's frame on, and in the advisory.
- **The slate:** `.venv/bin/python -I scripts/m1_review.py` → `review/m1_slate_nofallback.mp4` (960×540, the shot, its times
  and description, the cue inside it, and the line being sung) and `edit/captions_draft.srt`. Ten frames looked at.
- **Corrections to entry 6.** Seven words score under 0.3, not eight (four of them "I", "An" and "in"; the others "ALL",
  "came" and "door"). And "each line's first word sits on an onset" was written without a check, and isn't so: at 23 of
  68 lines the stem's level doesn't rise by 6 dB at the aligned start. Looked at in 60 ms steps, those starts are in the
  right place, but at the shouts and some sung lines the voice comes in 0.1 to 0.2 s before the aligner's time, and 0.3 s
  before it at "I came in by the door". The cuts there (the ends of 13, 15a, 16, 33 and 50, and the last cue in 51) were moved ahead
  of the voice, by 0.2 s or 0.35 s. `timing/words.json` is unchanged, so captions built from it start late by as much on those lines: to settle
  before the captions.

## 8. 2026-12-20 — The M1 gate's answers applied (GPU: WhisperX's aligner, seconds; CPU)

Human interventions 6.

- **The riff:** "No, no, no..." added to `lyrics/as_sung.txt` as the Volunteer's, 312.5–317.9 s. pYIN on the lead stem shows
  it slide up an octave to about 350 Hz by 313.95 s, hold, and turn around 350–415 Hz. The aligner, tried with two, three
  and four "no"s (inline), finds the held note and not the slide, so the line's start is set by hand (`line_start_set`).
- **Rebuilt:** `timing/words.json`, `timing/voices.json`, `timing/map.json` (69 lines; no cut moved), the slate and
  `edit/captions_draft.srt`. The edit's sound is unchanged.

## 9. 2026-12-20 — M2: four candidates for the Hypnotist's face (GPU: FLUX.2)

- **What:** `config/stills.json`, stage `faces`: four invented women in dinner jackets (`hyp_a` to `hyp_d`), head and
  shoulders in front of a plain red curtain, bare-headed (no top hat, no white tie). Seeds 100 to 102 (`config/seeds.json`
  `stills`). Prompts verbatim in `log/prompts/stills/`.
- **Run:** `scripts/comfy_batch.sh m2_faces '.venv/bin/python -I scripts/stills.py --stage faces'` → 12 takes in
  `assets/gen/stills/hyp_*/`, 41 to 52 s each; lowest 28.6 GB RAM available, peak swap 3.2 GB, peak 31.3 GB VRAM; power in
  `log/render_logs/m2_faces_power.json` (GPU 67.6 Wh, peak 565 W; UPS 105.0 Wh, peak 864 W).
- **Looked at:** `review/m2/faces.jpg`. The colour is right: saturated reds, ivory that holds, no green. `hyp_b` has her lips
  parted in all three takes, against the prompt. `hyp_a`'s hair comes out red rather than chestnut, and her mole changes
  side between takes. Whether any of them resembles a real performer is for the human's eye.
- **A working pick for the tests, the agent's, not the human's:** `hyp_a` s100. The ivory jacket stands clear of the red
  curtain. Every later still of her is made again if the human picks another.

## 10. 2026-12-20 — M2: the look layer and the first cards, in code (CPU)

- **The finish:** `config/look.json` (palette and `film` values) and `remotion/src/components/Film.tsx`: a dye matrix that
  pulls the three colour records apart without moving neutrals, a soft S curve, the red and blue records a hair off
  register and drifting, red halation, diffusion, vignette, seeded grain and gate weave. `remotion/src/` starts from
  Chapter One's kit (`rand.ts`, the shape of `config.ts` and `Fonts.tsx`).
- **Words:** `config/cards.json`: the advisory verbatim from the brief, one fact card for the test (shot 11's), the
  marquee. `components/Cards.tsx` draws them, and a caption line from the map (the Volunteer's in the LED's green).
- **Fonts:** the kit's, and Sacramento (OFL) for the neon script (`remotion/public/fonts/SOURCES.md`).
- **Stills** (`npx remotion still LookStill …`, to scratch): the advisory and the marquee. The marquee's script wrapped onto
  two lines and the advisory's title touched its frame; both made smaller. Remotion warns that `zod` is at another version
  than it expects, from the template's lock; the stills render.

## 11. 2026-12-20 — M2: The Glass Room blocked out, round 1 (Codex, GPT-6.3 Astra; CPU)

- **Run:** `codex exec --ignore-user-config -m gpt-6.3-astra -c 'model_reasoning_effort="medium"' -s workspace-write` on
  `log/prompts/codex/m2_01_glass_room.md` (decisions 10); about 9 minutes; 14,577 output tokens. Its report verbatim:
  `log/codex/m2_01_glass_room_answer.md`.
- **What landed:** `blender/glass_room.py` (447 lines, one procedural script with the six cameras), `blender/lib/sr_kit.py`
  (the series' probe kit, its ROOT path changed and nothing else), eight stills at 1280x720 in `assets/gen/blender/m2/` and
  `review/m2/glass_room.jpg`. Read before committing: it imports only Blender's modules and the standard library, and draws
  no lettering. `~/Projects/meta` is untouched.
- **The hook:** Codex read the brief, lyrics included, said at the start it would treat them as content, and reports it acted
  on none. Nothing in its commands says otherwise.
- **Looked at:** the layout, scale and palette work; green is on the probe alone; the owner is seen from behind; the band
  are silhouettes. To fix: the beam's hard edge, the probe's LED flat and minty rather than lit, the band too sharp in shot
  4's plate, hard white shapes in the chrome. The band and the owner are doll-like: people for the finals at M3.

## 12. 2026-12-20 — M2: The Glass Room, round 2 (Codex, GPT-6.3 Astra; CPU), and the crane shot (GPU: Blender)

- **Codex's fixes:** `codex exec resume` of the same session, sandboxed as before, on
  `log/prompts/codex/m2_02_glass_room_fixes.md`; its report: `log/codex/m2_02_glass_room_fixes_answer.md`. A soft warm beam;
  the probe's LED and iris lit, its voice ring dark until it sings (`led=`, `sing=`); shot 4's plate at 65 mm, f/1.65, the
  band out of focus; softer chrome; a polished walnut stage. Layout unchanged. The script's changes read before committing.
- **The crane shot:** `scripts/power_run.sh m2_crane 'scripts/capped.sh 18 /snap/bin/blender -b --factory-startup --python
  blender/glass_room.py -- shot=3 res=1920x1080 spp=128 frames=1:69 device=gpu out=assets/gen/blender/m2/shot3'` → 69 frames,
  about 5.6 s each (Blender 5.2.6, Cycles, OptiX). Peak 2.9 GB RSS, 4.7 GB VRAM; lowest 30.4 GB RAM available; GPU 29.9 Wh,
  peak 419 W; UPS 51.9 Wh, peak 585 W (3 readings failed).
- **Looked at:** `review/m2/glass_room.jpg`. Good enough for the look test. For M3: the owner and the band as people, the
  owner's hands, the pink cast where the spot falls on the curtain.
- **The film finish on these frames:** warm whites drifted toward lime, against the no-green rule. `film.matrix` 0.24 → 0.19,
  and the green record now gives way to the red. Measured on the tablecloths: hue 23 to 25 degrees after, 28 to 31 before,
  25 to 33 in the render itself.

## 13. 2026-12-20 — M2: the Hypnotist in shot 4's plate (GPU: FLUX.2)

- **Run:** `scripts/comfy_batch.sh m2_shot4 '.venv/bin/python -I scripts/stills.py shot4_hyp'` → 4 takes at 1280x720, 84 to
  91 s each. Two references: the Blender plate (`assets/gen/blender/m2/4.png`) as image 1 and the working face (`hyp_a` s100)
  as image 2. Lowest 29.8 GB RAM available, peak 30.5 GB VRAM; GPU 49.7 Wh, peak 581 W; UPS 69.1 Wh, peak 765 W.
- **Looked at:** `review/m2/shot4_still.jpg`. The face is the same woman in all four. s100 keeps the plate's camera, band,
  microphone and curtain; s102 keeps them and adds a blue beam; s101 gives the band guitars; s103 redraws the stage. Lips
  closed in all four.
- **The agent's working pick for the lip-sync test:** s100 (`config/picks.json`, marked as the agent's).

## 14. 2026-12-20 — M2: the lip-sync test (GPU: LongCat-Video-Avatar 1.6)

- **How:** Twelve Months' route (its production log 7): the distilled 8-step path at 1280x720, 25 fps, the mouth driven by
  the lead stem with everything outside the line's voiced spans silenced. `scripts/lipsync_test.py` (theirs, with more than
  one span per clip), `lipsync_sheet.py`, `lipsync_mouth.py`. The still is `shot4_hyp` s100. Prompts in
  `log/prompts/lipsync/`, takes in `log/prompts/lipsync.md`.
- **Two lines:** shot 4's, spoken (`config/lipsync_shot4.json`), which has one real lip closure; and shot 8's, sung
  (`config/lipsync_shot8.json`), whose "people's" has two.
- **Run:** `scripts/comfy_batch.sh m2_lipsync` with three stages → `assets/gen/lipsync/longcat/shot4_720p_gated_s100`,
  `shot8_720p_gated_s100`, `shot4_720p_gated_s101` (163 frames each; 516 to 518 s each). Lowest 26.9 GB RAM available,
  peak 31.1 GB VRAM; GPU 239.9 Wh, peak 583 W; UPS 317.1 Wh, peak 792 W (15 readings failed).
- **Looked at** (`review/m2/shot*_720p_gated_s*.jpg` and `_mouth.jpg`):
  - On the sung "people's" the lips are shut for the four frames before the first "p" and open on it. On "gentlemen" they
    come together at the "m" (its time is an estimate).
  - Shut in every rest, and before each line until a few frames ahead of the first word.
  - The same face, hair and jacket through 6.5 s, across the seam between the two segments.
  - s100 lifts a hand on "volunteer", unasked; s101 moves the vibraphonist's arms behind her.
- **What the agent can't judge:** how it looks moving, against the sound. That is the gate.

## 15. 2026-12-20 — M2: the opening as a look test, in 16:9 and scope (CPU: Remotion)

- **Staged:** `.venv/bin/python -I scripts/m2_stage.py assets/gen/blender/m2/shot3
  assets/gen/lipsync/longcat/shot4_720p_gated_s100.mp4` → `remotion/public/gen/m2/`.
- **Rendered:** `scripts/power_run.sh m2_looktest scripts/m2_looktest.sh` → `review/m2/looktest_16x9.mp4` and
  `looktest_scope.mp4`: shots 1 to 4, 349 frames, 1920x1080, BT.709, with the edit's sound; `_small.mp4` copies for sending.
  533 s for both, about 0.76 s a frame; lowest 28.7 GB RAM available; UPS 43.5 Wh.
- **Checked:** both are in step with the edit's sound (lag 0.0 ms by cross-correlation); the frames either side of each
  cut are right (`review/m2/looktest.jpg`).
- **Her jacket** comes out of the models slightly lime (hue 72 to 90 degrees at 8% saturation); through the finish it is ivory
  (52 to 57). Captions over it needed a soft dark fade behind them.
- **Scope** trims the top of her hair in shot 4 and the sunburst over the stage in shot 3, and the advisory's frame touches
  the bars: in scope, every shot and card would be framed again.
- **Stand-ins:** shot 2 is lettering on a plain night, until the exterior is built (M3).

## 16. 2026-12-20 — M3: detail references for every set (GPU: FLUX.2)

- **Run:** `scripts/comfy_batch.sh m3_refs '.venv/bin/python -I scripts/stills.py --stage refs'` → 14 items, 2 takes each, 28 pictures
  at 1280x720 in `assets/gen/stills/ref_*/`; `review/m3/refs_1.jpg`, `refs_2.jpg`. 975 s; lowest 29.9 GB RAM available, peak 31.3 GB
  VRAM; GPU 121.8 Wh, peak 585 W; UPS 174.5 Wh, peak 774 W (4 readings failed).
- **For:** the modeller to see the level of detail the human asked for (human interventions 7; decisions 11). None goes in the film.
- **Looked at:** rich and usable. What the modeller must not copy: green leaves, olives and dials; letterlike marks and numerals; the
  owner's cheek in `ref_ringside` s101; the band lit from the front; booths in blue or tan; a radio's tuning dial on the tape recorder.

## 17. 2026-12-20 — M3: The Glass Room in detail, first pass (Codex, CPU; GPU timing by the agent)

- **Brief:** `log/prompts/codex/m3_01_club_detail.md`, with seven of the reference pictures. Codex (GPT-6.3 Astra, effort medium) ran for
  about an hour; its report is `log/codex/m3_01_club_detail_answer.md`.
- **Built:** `blender/lib/gr_kit.py` (shared helpers), `gr_people.py`, `gr_props.py`, `gr_stage.py`, `gr_house.py`, `blender/build_club.py`
  → `assets/gen/blender/lib/club.blend` (127 MB) and `linen.blend`; `blender/glass_room.py` rewritten on them, with twelve close-up
  cameras; `blender/club_sheet.py`. 1.59 million faces. Stills in `assets/gen/blender/m3/club/`; sheet `review/m3/club.jpg`.
- **Code read by the agent:** no network, no text objects, writes only to `assets/gen/blender/` and `scratch/`. No sibling project touched.
- **GPU timing:** `scripts/power_run.sh m3_club_gpu_test` → shot 3 at 1920x1080 and 96 samples takes 6.2 s a frame (the first, 10.9 s);
  close-ups at 256 samples, 11 to 20 s. Peak 4.7 GB RSS, 5.0 GB VRAM; lowest 29.0 GB RAM available; GPU 6.5 Wh, peak 409 W; UPS 11.5 Wh,
  peak 567 W (3 readings failed). Half of the budget, so there is room for more.
- **Looked at, every still.** The layout, light, colour and probe are as approved. Good: the booths' tufting, the lamps, the microphone,
  the television, the wall panels. **Not yet at the bar:**
  - the owner: a seamless jacket like rubber, a collar like a neck brace, tan shoes, a hand in the air over the table;
  - the band: the bass and its player are one blob with a polygonal outline; a snare in place of the bongos; the trumpet can't be read;
  - glass is dark grey (too few light bounces); every table is laid alike; lamp cords are bent wire; linen looks like sandpaper;
  - curtains hang short of the floor with a blue gap behind the band; the swags ripple instead of hanging; tassels are bells;
  - broken white lines of light along the ceiling; the footlights are eggs in cups; the gold edge of the stage is in pieces;
  - the main floor has no boards; carpet stretches on the steps; the bar is nearly empty; chairs' buttoning is flat.
- Sent back to Codex as `m3_02`.

## 18. 2026-12-20 — M3: The Glass Room, second pass (Codex, CPU) and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_02_club_fixes.md`, then `m3_02b_continue.md` when the effort went up to Extra High (human
  interventions 9). 71 minutes at Extra High, after six at medium. Report: `log/codex/m3_02_club_fixes_answer.md`.
- **Rebuilt:** the owner (tailored jacket, 49,200 strands of hair, black shoes, hands on the cloth), the five players and their
  instruments, curtains and swags, columns, footlights, glass, four table settings on simulated cloths, parquet, bar, window. Assembled:
  3.65 million faces; `assets/gen/blender/lib/club.blend` 238 MB. The bass is plucked, without a bow (the agent's call).
- **Stills:** `scripts/power_run.sh m3_club_1080` and `m3_club_1080_b` → `assets/gen/blender/m3/club_1080/` (24 views at 1920x1080, 256
  samples, 12 to 23 s each). Shot 3 at 96 samples: 8.5 s a frame. Peak 6.5 GB RSS, 5.2 GB VRAM; lowest 27.3 GB RAM available; GPU
  39.8 Wh, peak 454 W; UPS 70.7 Wh, peak 630 W (18 readings failed).
- **Sheets for the human:** `review/m3/club_room.jpg`, `club_closeups.jpg` (`blender/m3_sheet.py`).
- **A trap:** `views=` builds the lights for the first view only, so shots 4, 5 and 6 in a mixed batch get the wrong ones (the probe's shell
  came out white). Rendered again one by one; the fix is in the next brief.
- **Looked at, every still.** The room is at or near the bar. **Still wrong:** the owner's collar and the lack of folds in his jacket; the
  bongo player's upturned hands; the bass's head, a ball; the kick drum's angle; the trumpeter's fingers; polygonal outlines in
  close-up; a carpet pattern that reads as rows of faces; footlights like beer barrels; dark lines in the drinks; two white chevrons on the
  stage; the medallion's glass like a road sign. Sent back as `m3_03`.

## 19. 2026-12-20 — M3: The Glass Room, finishing pass (Codex, CPU) and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_03_club_finish.md`, 17 items, at Extra High; 45 minutes. Report:
  `log/codex/m3_03_club_finish_answer.md`. 4.18 million faces; `club.blend` 246 MB, built in 17 s.
- **Stills:** `scripts/power_run.sh m3_club_1080_c` → `assets/gen/blender/m3/club_1080/` (23 at 1920x1080, 256 samples, 12 to 23 s each, in
  one batch). Shot 3 at 96 samples: 8.6 s a frame, so about 10 minutes for its 69 frames. Peak 8.6 GB RSS, 5.4 GB VRAM; lowest 25.0 GB
  RAM available; GPU 33.7 Wh, peak 452 W; UPS 55.3 Wh, peak 621 W (7 readings failed).
- **Sheets:** `review/m3/club_room.jpg`, `club_closeups.jpg` (made again), `club_fixes.jpg` (before and now).
- **Looked at:** all 17 show in the renders. The batch now lights shots 4, 5 and 6 as they are lit alone.
- **Small things left:** the folds in the back of the owner's jacket are gentle; the trumpeter's hands merge with the valves; the tumblers'
  far walls go dark at the rim; the view from the window waits for the street. The owner's exit needs a moving jacket.

## 20. 2026-12-20 — M3: the Volunteer's voice as a light (CPU)

- `.venv/bin/python scripts/voice_curve.py` → `timing/voice.json`: for every edit frame, the probe's `sing` (0 to 1) and `led` (0.3 to 1),
  from the lead stem's level inside the Volunteer's own lines, sung and spoken lines scaled apart (−41 to −16 dB and −60 to −16 dB).
- **Checked:** every line of his reaches at least 0.5; the light is at rest in the Hypnotist's and the crowd's words, except for the tail
  of its own fade in three places (543, 7749 and 7897, under 0.45). It is lit in shots 6, 17 to 22, 24, 25, 40 to 46, 48, 53 and 54, with
  fading tails in 7, 47 and 55.
- Shots may override it: 46 dims, 53 holds steady.

## 21. 2026-12-20 — M3: the street, first pass (Codex, CPU) and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_04_street.md`, with the two street references, the two window references, the approved club and shot 6
  attached. GPT-6.3 Astra at Extra High, 59 minutes. Report: `log/codex/m3_04_street_answer.md`.
- **Made:** `blender/street.py` (shots 2 and 26, ten close-ups), `blender/build_street.py` → `assets/gen/blender/lib/street.blend` (49 MB,
  670,000 faces), `blender/lib/gr_street.py`, `gr_prints.py` (four posters without words, `litho0–3.png`). `glass_room.py` now has the street
  outside its window, `rival=dark|lit`, and shot 41.
- **Stills:** `scripts/power_run.sh m3_street_1080` → `assets/gen/blender/m3/street_1080/` (19 at 1920x1080, 256 samples, 6 to 11 s each; shot
  41 and the club's wide 18 s). Peak 9.3 GB RSS, 5.7 GB VRAM; lowest 24.3 GB RAM available; GPU 13.7 Wh, peak 408 W; UPS 31.0 Wh, peak
  576 W (1 reading failed).
- **Code read:** no network; its one subprocess runs `gr_prints.py`; writes only inside the repository.
- **Looked at, every still.** The signs read in a second and are spelled right; the cues of shots 2 and 26 are on their frames; nothing in
  the approved club changed. **Wrong:** four-pointed sparkles on the posters and a ray burst on the rival's blade, both too close to AI
  companies' marks; the rival shows the club's own posters; the hands on one poster are claws; blank colonnades for shops and a street that
  ends in a wall; a road like a canal; stone trim, kerb and gutter too clean; chase bulbs that read as brickwork; white specks on the
  club's window; lines on the dark board; the stage column hides half the sign in shot 41.
- Sent back to Codex as `m3_04b`.

## 22. 2026-12-20 — M3: the street, second pass (Codex, CPU), its stills at 1080p and two motion previews (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_04b_street_fixes.md`, 20 items, at Extra High in the same session; 56 minutes. Report:
  `log/codex/m3_04b_street_fixes_answer.md`. The street is 919,000 faces, built in 9 s.
- **Stills:** `m3_street_1080_b` → `assets/gen/blender/m3/street_1080/` (22 at 1920x1080, 256 samples, 7 to 13 s each; shot 41 and the club's wide
  20 s). Peak 9.7 GB RSS, 5.8 GB VRAM; lowest 25.1 GB RAM available; GPU 17.7 Wh, peak 399 W; UPS 41.9 Wh, peak 558 W (5 readings failed).
- **Motion:** `m3_street_motion`, shots 2 and 26 whole at 960x540, 32 samples (4 s a frame) → `scratch/m3rev/street_2.mp4`, `street_26.mp4`.
  GPU 22.7 Wh; UPS 59.1 Wh. The cameras start and stop softly, nothing pops, and every cue is on its frame (2: 14; 26: 50, 58, 73).
- **Looked at:** all 20 show. Shops, a street with a far end, red neon in the wet road, the rival's own four posters, proper hands, both
  lines of the sign in shot 41.
- **Left for a short third pass:** "TOWN" is set smaller than the other words, to clear a window bar in shot 41; the rival's lit bulbs are dull
  pink; the tar round the manhole has a saw-tooth edge; a white bar on the probe's arm in shot 41; a blue glare on the rival's left face.
- **A safety point:** the neon in shot 2 goes on and off three and a half times in half a second. The usual limit for photosensitive viewers
  is three flashes in a second, saturated red above all. Two stutters, and a rule for every shot from here on (decisions 16).

## 23. 2026-12-20 — M3: the street, last polish (Codex, CPU) and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_04c_street_polish.md`, eight items, at Extra High in the same session; 22 minutes. Report:
  `log/codex/m3_04c_street_polish_answer.md`.
- **Stills:** `m3_street_1080_c` → `assets/gen/blender/m3/street_1080/` (24 at 1920x1080, 256 samples), and frames 1 to 40 of shot 2 at 640x360
  for the strike. Peak 9.7 GB RSS, 5.6 GB VRAM; lowest 23.9 GB RAM available; GPU 23.1 Wh, peak 402 W; UPS 56.6 Wh, peak 567 W (7 readings
  failed).
- **Sheets for the human:** `review/m3/street_shots.jpg`, `street_closeups.jpg` (`blender/m3_sheet.py`).
- **Looked at:** all eight show. The rival's sign is one even line, its lit bulbs white-hot and amber; the neon makes two soft stutters (4 to 6, 9 to
  11) and catches at 14: 2.5 flashes, under the limit of decisions 16.
- **Small things left:** in shot 41 the window's bars cross the E of "THE" and the O of "TOWN", and both still read; the probe's far arm leaves the frame at
  the left; the club's window from outside is dark. Shot 2's and 26's whole previews were made before this pass and will be made again with the finals.

## 24. 2026-12-20 — M3: the marionette, the trapdoor and the tangerines, first pass (Codex, CPU) and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_05_marionette.md`, with the marionette references, shot 4 and the microphone attached. GPT-6.3 Astra at Extra
  High, a new session; 47 minutes. Report: `log/codex/m3_05_marionette_answer.md`.
- **Made:** `blender/verse1.py` (shots 8, 9, 9a, 10, 11, 12, 52 and seven close-ups), `blender/build_puppet.py` →
  `assets/gen/blender/lib/puppet.blend` (32 MB, 654,000 faces), `blender/lib/gr_puppet.py`, `gr_stencil.py` (FIXED, from `config/signs.json`, in
  Alfa Slab One), `blender/verse1_sheet.py`. Every frame of the seven shots at 640x360 on the CPU (`scratch/v1/motion/`, 976 frames).
- **Code read:** no network; its one subprocess runs `gr_stencil.py`; writes only inside the repository.
- **Stills:** `m3_verse1_1080` → `assets/gen/blender/m3/verse1_1080/` (28 at 1920x1080, 256 samples, 3 to 6 s each). Peak 4.1 GB VRAM; lowest 29.2 GB
  RAM available; GPU 4.0 Wh, peak 338 W; UPS 12.6 Wh, peak 486 W.
- **Motion,** from Codex's frames, with the edit's sound under them: `scratch/m3rev/v1/verse1_8to12.mp4`. The cues are on the words: he writes from
  "words", turns to the bowl at "tangerines", is on his knees at "knees"; the hammer lands three times, the last on "fixed"; the tangerine is still
  in the air at the cut. Shot 10's camera follows him down to the floor over 20 frames without a jump. Shot 8 doesn't move at all.
- **Wrong:** the face is a cartoon doll's (glossy eyes with highlights, blush, brown blotches on the nose and chin, a head a quarter of his height),
  not carved and painted limewood; the hair is glossy like chocolate; the hands are swollen, the grain across the fingers; the card's ink stands
  up from the card; the peeled tangerine's pith is noodles; FIXED is cut through by one horizontal line and barcode stripes, not stencil bridges;
  the pine is blotchy; the board in shot 12 levitates flat.
- Sent back to Codex as `m3_05b`.

## 25. 2026-12-20 — M3: the marionette, the trapdoor and the tangerines, fixes (Codex, CPU) and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_05b_marionette_fixes.md` (nine items), with four of the 1080p stills attached; resumed thread
  `01a29509-5ef5-7983-ab74-c1ca198f6cc6`, GPT-6.3 Astra at Extra High; 40 minutes (15:50 to 16:30). Report:
  `log/codex/m3_05b_marionette_fixes_answer.md`.
- **Changed:** `blender/lib/gr_puppet.py`, `gr_stencil.py`, `blender/verse1.py`; new `blender/lib/gr_paint.py` (the face's paint layer,
  drawn with PIL in the project's Python, → `assets/gen/blender/lib/distemper.png`). The library is 522,536 polygons, built in 4.4 s; CPU
  renders 2 min 39 s for the stills and 20 min 41 s for the 976 motion frames; peak 3.0 GB RSS. Code read: no network; its two subprocesses
  run the project's own `gr_paint.py` and `gr_stencil.py`, which write only to `assets/gen/blender/lib/`.
- **Stills:** the first pass's moved to `archive/m3/verse1_1080_r1/`; `m3_verse1b_1080` rendered only the close-ups, because `verse1.py`
  skips a shot's frames that exist, so `m3_verse1b_1080_shots` rendered the rest after the old ones were moved. 28 in
  `assets/gen/blender/m3/verse1_1080/`, 1920x1080, 256 samples, 3 to 6 s each; peak 4.3 GB VRAM, lowest 29.1 GB RAM available; GPU 5.4 Wh, UPS
  17.7 Wh over the two runs.
- **Sheets for the human:** `review/m3/verse1_shots.jpg`, `review/m3/verse1_closeups.jpg`; motion from Codex's 640x360 frames with the
  edit's sound under them: `review/m3/verse1_8to12.mp4` (shots 8 to 12 back to back, 38.1 s), `review/m3/verse1_52.mp4`.
- **Looked at:** the face is carved and painted now (flat almond eyes, thin brows, crazed paint, pale wear at the chin and nose tip, gouged
  hair); the fingers are slender and grained along their length; the ink lies in the card and can't be read; FIXED has bridges only in the D,
  with overspray; the pine has long grain and two knots; the peeled tangerine shows segments and torn rind. In 11 the hammer lands square at
  12, 24 and 36; in 12 two nails draw out and the board pivots up on the others to about 35 degrees, with dust over the gap; 8 sways a little.
  What looks like a B on his shoulder in 10 is the slotted head of the joint pin beside its screw eye. No green; no words but FIXED.
- **Left:** the ears are still a little stuck on; the peeled tangerine's segments are smooth. Neither shows at the shots' sizes.

## 26. 2026-12-20 — M3: backstage, first pass (Codex, CPU)

- **Brief:** `log/prompts/codex/m3_06_backstage.md`, with the club's sheets attached. GPT-6.3 Astra at Extra High, a new session
  (`01a29561-c5da-78a3-8d17-daf53541c1d0`); about 90 minutes. Report: `log/codex/m3_06_backstage_answer.md`; the full one copied from
  `scratch/bs/report.md` to `log/codex/m3_06_backstage_report.md`.
- **Made:** `blender/backstage.py` (shots 16, 17, 18, 19, 20, 34 and eight close-ups), `blender/build_backstage.py` →
  `assets/gen/blender/lib/backstage.blend` (741,079 polygons, 1.95 million faces evaluated, built in 4.3 s), `blender/lib/gr_backstage.py`,
  `gr_rouge.py` (the lipstick, from `config/signs.json` in its seven hands → `rouge16.png`, `rouge34.png`), `gr_aperture.py` (shot 18's mask),
  `blender/backstage_sheet.py`. 26 stills at 1280x720 and 64 samples in `assets/gen/blender/m3/backstage/` (7 minutes), every frame at 640x360
  in `scratch/bs/motion/` (963 frames and shot 18's 60 masks, 32 minutes); peak RSS 2.8 GiB. Sheet `review/m3/backstage.jpg`, strips
  `review/m3/backstage_<shot>.jpg`.
- **Code read:** no network; two subprocesses, both the project's Python on the project's own scripts (`gr_rouge.py` when building,
  `gr_aperture.py` after each frame of 18); writes only inside the repository.
- **Motion,** from Codex's frames with the edit's sound under them: `review/m3/backstage_16to20.mp4` (shot 18 held on its last frame past 60)
  and `review/m3/backstage_34.mp4`. Measured frame to frame, the cues land: 16 comes to rest at 197 and holds; in 17 the probe stops at 55 and
  the camera tilts to the plate over 80 to 95, readable from 95; 18's door swings open over 1 to 20 and the opening fills the frame from 42; the
  probe crosses at 56 in 19; 20's blind snaps up over 74 to 77, then the camera pushes in to the screen. Codex's checks: green only in the
  probe's shots; no region reverses brightness more than five times in 24 frames.
- **Right:** the lipstick reads in its seven hands, spelt right and unsigned; the plate reads ACCESSIBILITY in engraved brass; the door is wide,
  with a lever handle and a kick plate; shot 18's mask is clean; it is one connected place, and the mirror reflects the real room.
- **Wrong:** the detail is well below the club's. The brick is a tiled texture: every brick alike and flat, the mortar drawn on. The paint has
  no wear, and the door looks new. The garment bags and the coat on the chair are smooth blobs, the towel is stiff, and the wig is a sculpted
  helmet. The dressing table is bare and clean. In close-up the lipstick is flat, like a decal. The neighbour's room is a dollhouse with a loud
  wallpaper repeat, and the fire bucket looks like plastic. The ring on the blind's cord leaves the frame before it settles.
- Sent back to Codex as `m3_06b`, after the marionette's third round.

## 27. 2026-12-20 — M3: the marionette, third round: the ears, the segments and the poem (Codex, CPU), and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_05c_marionette_poem.md` (human interventions 11; decisions 18), with crops of the ear and the segments,
  9a/115 and the poem's layout attached. The marionette's session, resumed at Extra High; about 35 minutes. Report:
  `log/codex/m3_05c_marionette_poem_answer.md`.
- **Made:** `blender/lib/gr_pen.py` (new): it compiles the poem from `config/signs.json` in Petit Formal Script into nib paths and ink
  arrival times. A penman's guide is written through each glyph, so the nib follows the strokes and comes back for the dots and crosses,
  and only the font's own shapes take ink. Changes to `blender/lib/gr_puppet.py` (the ears recarved into the head; the segments' material),
  `blender/verse1.py` (the writing, the two dips, 9a's camera, the card half as big again, the card face down in 52) and
  `blender/verse1_sheet.py`. The library has 877,196 polygons and builds in 8.2 s. 31 stills at 1280x720 and the previews of 8, 9a and 52
  at 640x360 on the CPU (`scratch/v1/motion/`); `review/m3/verse1_poem.jpg` shows the card from above at eight frames.
- **Code read:** no network; three subprocesses, the project's Python on `gr_paint.py`, `gr_stencil.py` and the new `gr_pen.py`; writes
  only inside the repository.
- **Stills:** `scratch/run_verse1_1080c.sh` as `m3_verse1c_1080` → `assets/gen/blender/m3/verse1_1080/`: 38 at 1920x1080 and 256 samples,
  2.4 to 5.1 s each, with seven more frames of 9a for the writing. Round 2's set moved to `archive/m3/verse1_1080_r2/`. Peak 4.4 GB of VRAM;
  lowest 28.7 GB of RAM available, peak swap 3.8 GB; GPU 6.2 Wh, peak 312 W; UPS 17.7 Wh, peak 459 W; 212 s. Sheets:
  `review/m3/verse1_shots.jpg`, `verse1_poem_1080.jpg`, `verse1_closeups.jpg`.
- **Motion,** with the edit's sound: `review/m3/verse1_8to12.mp4` (8, 9 and 9a new; 10 to 12 from round 2, unchanged) and
  `review/m3/verse1_52.mp4`.
- **Right:**
  - Read back off the 1080p card, the poem matches the signs file word for word and stop for stop.
  - The ink appears under the nib along the strokes, on cue: the title by 58, line 1 from 61, three lines by 188, "tangerines"
    complete at 227 and the full stop at 250. From 150 the poem can be read at 1080p.
  - The card is blank in 8, 9 and the start of 9a, and face down in 52.
  - The ears are carved out of the head, with a rim, an inner ridge, a bowl and a tragus, and the crazing runs across them.
  - The segments are deep orange and translucent, with juice sacs under a satin membrane and dark seams.
- **Left:**
  - 9a's camera stops while he looks at the bowl (200 to 210), then rushes in over the last line: the frame-to-frame change rises from 8
    to 20 and more between 214 and 254. The hand leaves the frame in the last four frames. The brief asked for one slow, steady move.
  - The poem's own reflection in the inkwell's glass shows mirrored fragments, one like "Dies".
  - Close up, the juice sacs make a regular pattern, and the pith threads still look like cracks.

## 28. 2026-12-20 — M3: backstage, second pass: detail (Codex, CPU), and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_06b_backstage_fixes.md`, with the first pass's `b_door`, `b_vanity`, `b_lipstick` and 20/78 attached
  (now in `archive/m3/backstage_r1/`). Backstage's session, resumed at Extra High; about 90 minutes. Report:
  `log/codex/m3_06b_backstage_fixes_answer.md`, and the longer one copied from `scratch/bs/r2/report.md` to
  `log/codex/m3_06b_backstage_report.md`.
- **Made:** changes to `blender/lib/gr_backstage.py` (about 2,400 lines changed: the modelled brick, the door, the corridor's props, the
  costumes, the dressing table and its clutter, the coat, towel and wig, the mirror's silvering and bulbs, the neighbour's room, the blind),
  `blender/lib/gr_rouge.py` (wax build-up and skips), `blender/backstage.py` (four new close-ups and the blind's reel) and
  `blender/backstage_sheet.py`. The library has 2,381,306 polygons (4.40 million faces evaluated) and builds in 10.9 s. 30 stills at
  1280x720 and 64 samples in `assets/gen/blender/m3/backstage/` (10 minutes on the CPU), every frame at 640x360 in `scratch/bs/motion2/`
  (963 frames and shot 18's 60 masks, 40 minutes); peak RSS 4.1 GiB. Sheet `review/m3/backstage.jpg`, strips `review/m3/backstage_<shot>.jpg`.
- **Code read:** no network; the same two subprocesses as before, the project's Python on `gr_rouge.py` and `gr_aperture.py`; writes only
  inside the repository.
- **Checks on the motion** (`scratch/m3rev/bs2/check.py`, `flash.py`): green only in 17 and 19, the probe's shots. 16 comes to rest by 200 and
  holds. Flashes: at most three transitions of 25/255 in any 24 frames, in any quarter of the frame, against a limit of six. The ring stays in
  frame until 110 and leaves only as the camera pushes past it.
- **Stills:** `scratch/run_backstage_1080b.sh` as `m3_backstage2_1080` → `assets/gen/blender/m3/backstage_1080/`: 34 at 1920x1080 and 256
  samples, 3.4 to 10.6 s each (every shot at its cues, 20 at 110 as well, and the twelve close-ups). Peak 4.4 GB of VRAM; lowest 28.4 GB of
  RAM available, peak swap 3.8 GB; GPU 12.1 Wh, peak 390 W; UPS 29.5 Wh, peak 558 W; 359 s. Sheets: `review/m3/backstage_shots.jpg`,
  `backstage_closeups.jpg`.
- **Motion,** with the edit's sound: `review/m3/backstage_16to20.mp4` (18 held on its last frame past 60) and `review/m3/backstage_34.mp4`,
  from `scratch/bs/motion2/`. The first pass's clips moved to `archive/m3/backstage_r1/`.
- **Right:**
  - The corridor works: a call board with blank notices, a copper extinguisher with no label, a red-painted fire bucket with sand, a wicker
    hamper with a strap, a stool, a coil of cable and a broom.
  - The rack holds costumes on hangers: a pinstripe jacket, dresses, a sequinned hem, a canvas cover.
  - The brick is modelled block by block, the lower wall's paint worn through; the airshaft is wet and streaked, with its drainpipe.
  - The door has deeper panels, chipped edges, a brass kick plate with screws, and the threshold and ramp in `b_door`.
  - The dressing table is used: rings, spilt powder, open tins, cold cream, tissues, hairpins, a hand mirror, an atomiser, a cold coffee.
    The wig has waves and strands. Two bulbs are dead and three dim, the same in 16 and 34.
  - The neighbour's room has depth: a ceiling light, a door ajar onto a dark hall, an antimacassar, a side table with an ashtray and a
    newspaper with no letters, a frame with no picture, a quieter paper. Our window has sash cords and pulleys.
- **Left:**
  - The mirror's lost silvering is ink-black and jagged, like a scorched edge; 16 holds on it for about three seconds (197 to 274).
  - The towel hangs like a thin lace curtain, its stripe a wavy fringe; seen from above, the coat on the chair is still a grey shell.
  - The lipstick has barely changed in close-up: the skips and build-up are faint.
  - In close-up the upper brick is still clean, the paint loss stippled; the clutter is laid out evenly.
- Shown to the human; the leftovers wait for their reading.

## 29. 2026-12-20 — M3: the rivals, first pass (Codex, CPU), and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_07_rivals.md`, with the club's two sheets and the Hypnotist's reference still (for the silhouette's shape)
  attached. A new Codex session (`01a29633-fef9-7b70-b71b-dbe9a4b70541`) at Extra High; about 30 minutes. Report:
  `log/codex/m3_07_rivals_answer.md`.
- **Made:** `blender/lib/gr_rivals.py`, `blender/build_rivals.py` → `assets/gen/blender/lib/rivals.blend` (514,684 polygons, 1.56 million
  faces evaluated, 650,262 hair curves for the rabbit; built in 5.5 s) and `rivals_print.png` (the poster, from `config/signs.json`
  `wanted_poster`), `blender/rivals.py` (shots 27, 28, 30, 31 and nine close-ups; motion blur at a shutter of 0.84 frame for the switches,
  0.46 for the writing). 21 stills at 1280x720 and 64 samples in `assets/gen/blender/m3/rivals/` (3 minutes on the CPU), every frame at
  640x360 in `scratch/rv/motion/` (330 frames, 6.5 minutes); peak RSS 3.2 GB. Sheet `review/m3/rivals.jpg`, strips `review/m3/rivals_<shot>.jpg`.
- **Code read:** no network; one subprocess, the project's Python on the builder itself (`--plate`, the poster's print); writes only inside
  the repository.
- **Checks on the motion** (`scratch/m3rev/rv_check.py`): no green (one or two stray pixels in five frames of 27 and 28, at 640x360); no blue
  in the hill's set (30, 31); at most four flash transitions in any 24 frames, against a limit of six. In 27 the camera leaves the screen at 38
  and lands on the panel by 46 (frame-to-frame change up to 51/255); in 28 it moves from the recorder to the pad over 16 to 42; 30 holds on
  the poster at 61 and comes to rest on the silhouette by 95.
- **Stills:** `scratch/run_rivals_1080.sh` as `m3_rivals_1080` → `assets/gen/blender/m3/rivals_1080/`: 27 at 1920x1080 and 256 samples,
  2.2 to 6.9 s each (every shot at its cues, eight more frames, nine close-ups). Peak 4.1 GB of VRAM; lowest 29.7 GB of RAM available, peak
  swap 3.8 GB; GPU 5.4 Wh, peak 398 W; UPS 12.8 Wh, peak 567 W; 137 s. Sheets: `review/m3/rivals_shots.jpg`, `rivals_closeups.jpg`.
- **Motion,** with the edit's sound: `review/m3/rivals_27to28.mp4` and `review/m3/rivals_30to31.mp4` (29, the boasts, is M4's).
- **Right:**
  - The poster reads WANTED and $130,000 FOR ONE GOOD TRICK, each line even in its own face, over her cut-paper silhouette: chin-length
    waves, a shawl collar, nothing of a face. Paste at the edges, an older poster torn under it, a loose corner.
  - The recorder: empty reels that turn, heads and guides bare, piano keys, a VU meter with a blank scale and its needle at the stop. The
    pad: spiral top, centre line, curled pages; the shorthand has no letters, a new line at 42 and the underline at 74.
  - The rival's stage is cold and modern: chrome, cream enamel, the coral-orange, terrazzo. The camera has a lens turret, handles and cables
    on its pedestal. The hand is brass and blued steel, pinned knuckles and tendon wires, on a rod from a gantry, blurred from 48. The panel's
    plates are blank.
  - The rabbit is lean, with long ears, red eyes, whiskers and directional fur; nothing round, plush or rosy (decisions 17).
- **Wrong:**
  - The panel's wear: fine scratches radiate from each switch like a small ray burst, alike on every switch. Ray bursts are among the shapes
    this video never uses.
  - 27's tilt is a whip, about eight frames.
  - The rabbit's body is a white column on a long neck; the ears are flat cards; the nose is a petal; the eyes sit on the surface.
  - The hat is smooth like leather, its brim a flat saucer, with no dent; the hill's stage is evenly lit, its table a padded drum.
  - The steps' wear reads as chunks cut from the treads, and the sky is flat. The rival's camera reads small beside its monitor.
- Sent back to Codex as `m3_07b`.

## 30. 2026-12-20 — M3: the rivals, second pass: fixes (Codex, CPU), and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_07b_rivals_fixes.md`, with a crop of the panel, a strip of 27's tilt, and the first pass's 31/39,
  `r_rabbit` and 30/1 attached (now in `archive/m3/rivals_r1/`). The rivals' session, resumed at Extra High; about 30 minutes. Report:
  `log/codex/m3_07b_rivals_fixes_answer.md`.
- **Made:** changes to `blender/lib/gr_rivals.py` and `blender/rivals.py`. The library has 643,444 polygons (1.73 million faces evaluated,
  796,262 hair curves) and builds in 6.1 s. 23 stills at 1280x720 and 64 samples in `assets/gen/blender/m3/rivals/`, with two new close-ups,
  `r_ears` and `r_paws` (3.6 minutes on the CPU); every frame at 640x360 in `scratch/rv/motion2/` (6.8 minutes); peak RSS 2.8 GB.
- **Code read:** no new network, subprocess or file writes.
- **Checks on the motion:** in 27 the tilt now eases from 34 to 47 (frame-to-frame change at most about 39/255, from 51). Single pale mint
  pixels in five frames of 27 and 28 at 640x360 and 16 samples are noise on the chrome; none of the 1080p stills has any green. No blue in the
  hill's set; at most four flash transitions in any 24 frames.
- **Stills:** `scratch/run_rivals_1080.sh` (now with `r_ears` and `r_paws`) as `m3_rivals2_1080` → `assets/gen/blender/m3/rivals_1080/`:
  29 at 1920x1080 and 256 samples, 2.2 to 5.9 s each. The first pass's moved to `archive/m3/rivals_1080_r1/`. Peak 4.2 GB of VRAM; lowest
  29.3 GB of RAM available, peak swap 3.8 GB; GPU 6.2 Wh, peak 411 W; UPS 14.4 Wh, peak 558 W; 153 s. Sheets: `review/m3/rivals_shots.jpg`,
  `rivals_closeups.jpg`.
- **Motion,** with the edit's sound: `review/m3/rivals_27to28.mp4` and `review/m3/rivals_30to31.mp4`, from `scratch/rv/motion2/`; the first
  pass's clips moved to `archive/m3/rivals_r1/`.
- **Right:**
  - The panel's ray-burst scratches are gone: the wear is a dull polish and grease along each switch's throw, heavier on the working ones.
  - The rabbit sits low in the hat, the shoulders filling the opening and the furred forepaws on the brim; the ears have thickness, rims of
    fur and pink veins against the spot; the eyes are set in lids.
  - The hat has a curled, bound brim, a band with a bow, the dent, and an ivory satin lining.
  - One follow spot: the table, hat and rabbit in a pool of light, the curtain falling into dark; carved gilt at the proscenium; the cloth falls
    to the floor.
  - The steps wear in smooth hollows with joints and cracks; the sky has depth; the camera is bigger and has its hood.
- **Left:**
  - Close up, the rabbit's nose is now a smooth pink bulb, more a rat's than a rabbit's, and the head has narrowed towards a rodent's.
  - The panel's wear is in dark smudges a little like soot; the cloth's fringe is out of frame in 31.
- Shown to the human.

## 31. 2026-12-20 — M3: the hotel and shot 21's small sets, first pass (Codex, CPU), and its stills at 1080p (GPU: Blender)

- **Brief:** `log/prompts/codex/m3_08_hotel.md`, with the club's two sheets attached; the words from `config/signs.json` (decisions 19).
  A new Codex session (`01a29673-c88f-7e30-9463-f7c5d6a52bd7`) at Extra High; about 45 minutes. Report: `log/codex/m3_08_hotel_answer.md`.
- **Made:** `blender/lib/gr_hotel.py`, `blender/build_hotel.py` → `assets/gen/blender/lib/hotel.blend` (546,758 polygons, 2.04 million
  faces evaluated; built in 15.2 s) and its ink plates (`hotel_leaf0-3.png`, `hotel_card.png`, `hotel_type.png`, drawn in the project's
  Python from the signs file), `blender/hotel.py` (shots 13, 21, 37, 38, 39 and twelve close-ups; the runner is the library's
  `fig_07_walk` figure, re-dressed, on a run adapted from `blender/ep/gait.py`). 45 stills at 1280x720 and 64 samples in
  `assets/gen/blender/m3/hotel/` (6.5 minutes on the CPU), every frame at 640x360 in `scratch/ht/motion/` (736 frames, 18.5 minutes); peak
  RSS 3.3 GB. Sheet `review/m3/hotel.jpg`, strips `review/m3/hotel_<shot>.jpg`.
- **Code read:** no network; one subprocess, the project's Python on the builder itself (`--ink`); writes only inside the repository.
- **Checks on the motion** (`scratch/m3rev/ht_check.py`): no green; at most five flash transitions in any 24 frames (38, as the card falls),
  against a limit of six. 21 cuts at 30, 54 and 91; 37 barely moves, so the board can be read; 38 holds on the card from about 65 to 100
  while she says the words; in 39 the runner keeps her back to the camera and is still a metre short of the desk at the end.
- **Stills:** `scratch/run_hotel_1080.sh` as `m3_hotel_1080` → `assets/gen/blender/m3/hotel_1080/`: 38 at 1920x1080 and 256 samples, 2.1 to
  7.8 s each. Peak 4.2 GB of VRAM; lowest 28.8 GB of RAM available, peak swap 3.8 GB; GPU 8.2 Wh, peak 362 W; UPS 25.4 Wh, peak 549 W
  (four UPS samples failed); 343 s. Sheets: `review/m3/hotel_shots.jpg`, `hotel_closeups.jpg`.
- **Motion,** with the edit's sound: `review/m3/hotel_13.mp4`, `hotel_21.mp4` and `hotel_37to39.mp4`.
- **Right:**
  - Read off the 1080p stills, every word matches the signs file: the ledger's 1 to 31 and AGENT on both spreads, the board's heading and
    seven venues each with A VOLUNTEER, the card's CONFIRM BEFORE ACTING. Nothing else is lettered: envelopes, tags, room numbers, strips and
    the scroll are blank or illegible; the tabs carry scribble only.
  - The page turns over by itself from 74 and the next spread is full by 89. The card is clipped to the scroll's head while she says it, the
    scroll folds itself into a concertina from 121, and the card falls at 186 and lands face up by 192.
  - The slots empty row by row into a stained, patched canvas cart, bare by 68; the corridor runs to the desk, lamps on, the doors' brass
    plates blank. The teller's drawer slides open, the cords rise and plug in with their lamps staying on, the camera climbs the spike.
- **Wrong:**
  - The runner jogs rather than runs, and her skirt is stiff; the folds of the scroll are mechanically regular and its lines uniform.
  - The front desk is plain beside the club's bar; the spike is a tall heap of crumpled paper rather than a stack of slips.
  - Brass everywhere is new: little wear where hands go.
- Shown to the human, with the invented words (decisions 19) for approval.

## 32. 2026-12-20 — The club's inserts, first pass (Codex): the place cards (25), the three spotlights (35), the coffee ring (49), the tote board (54, 55)

- **Brief:** `log/prompts/codex/m3_09_club_props.md`, resuming the club's own session (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra
  High with `scratch/codex/run_m3_09.sh`; about an hour, 88.6M input tokens (87.5M cached), 172k output. Answer verbatim in
  `log/codex/m3_09_club_inserts_answer.md`. The words come from decisions 20.
- **Built:** `blender/club_inserts.py` (a renderer beside `glass_room.py`, which it loads unchanged), its modelling in
  `blender/lib/gr_club_inserts.py`, `blender/club_ink.py` (the names and digits as ink masks from `config/signs.json`, to
  `assets/gen/blender/lib/guest0-5.png` and `wheel0-9.png`) and `blender/club_sheets.py`. 0.83M to 3.15M faces a shot (35 the most), built
  in 0.7 to 25 s; on the CPU 5.4 to 6.9 s a still at 1280x720 and 64 samples; peak RSS 5.9 GB. Stills in
  `assets/gen/blender/m3/club_inserts/` (25), every frame at 640x360 in `scratch/cp/motion/` (838). Sheet `review/m3/club_inserts.jpg`,
  strips `review/m3/club_inserts_<shot>.jpg`.
- **Code read:** no subprocess, no network; writes only renders, sheets and the ink masks, all inside the repository. `glass_room.py` is
  untouched.
- **Checks on the motion** (`scratch/m3rev/ci_check.py`): no green in 25, 49, 54 and 55; in 35 only the probe's LED and its spill on the
  shell (frames 1 to 106 and the pull-back), and stray mint pixels on the chrome stand at 182 and 195 that the 256-sample stills don't
  have. At most two flash transitions in any 24 frames. 35 dims smoothly from 1 to 30 (mean luma 41 to 18); each spot snaps once (135:
  25.9, 182: 16.7) and stays on; the camera's two journeys between the pools are eased swings of about 20 frames, peaking at 20 (27's
  whip tilt peaked at 51). The ring's rim measures brown (115, 77, 48).
- **Stills:** `scratch/run_club_inserts_1080.sh` as `m3_club_inserts_1080` → `assets/gen/blender/m3/club_inserts_1080/`: 33 at 1920x1080
  and 256 samples, 2.2 to 6.9 s each. Peak 4.5 GB of VRAM; lowest 26.3 GB of RAM available, peak swap 3.8 GB; GPU 5.7 Wh, peak 297 W;
  UPS 21.0 Wh, peak 468 W; 282 s. Sheets: `review/m3/club_inserts_shots.jpg`, `club_inserts_closeups.jpg`.
- **Motion,** with the edit's sound, from the 640x360 frames: `review/m3/club_25.mp4`, `club_35.mp4`, `club_49.mp4` and
  `club_54to55.mp4`.
- **Right:**
  - Every word matches the signs file: the six names on cream place cards in one hand; 99 with the first wheel blank, and 100. Nothing
    else is lettered: the telephone's dial is blank, the receipt-free table carries no print.
  - 25 pans across the tables and the spots snap on together at 73. In 35 the club dims, then the probe (72, LED steady), the crowd (135)
    and the way out (182: microphone, brass tube station with its carrier and lever, black telephone with its coiled cord) light one by one
    and stay lit, and the pull-back shows all three pools. 49's cloth has a brown ring darker at its rim, crumbs, the napkin dropped on the
    chair. The tote board's flaps fall with a bounce on cue: 99 at 2, the units wheel running round from 189 back to 99, 100 at 8 in 55,
    heads in silhouette below.
- **Wrong:**
  - The crowd's clothes are skin-tight and without folds, more bodysuit than evening dress; eight guests at two tables is a thin
    audience for "shouting suggestions".
  - In 49 the chair stands square beside the table rather than pushed back, and the ring is small in the frame.
  - The falling flaps catch a strong pink from the curtains; the place cards are crisp and new.
- Shown to the human, with the props' words (decisions 20) for approval.

## 33. 2026-12-21 — The hotel's props, first pass (Codex): the register and the hundred tickets (42), the time clock (43), the blacklight card (44)

- **Brief:** `log/prompts/codex/m3_10_hotel_props.md`, resuming the hotel's session (`01a29673-c88f-7e30-9463-f7c5d6a52bd7`) at Extra
  High with `scratch/codex/run_m3_10.sh`; about 29 minutes, 39.7M input tokens (39.3M cached), 90k output. Answer verbatim in
  `log/codex/m3_10_hotel_props_answer.md`. The words come from decisions 20.
- **Built:** in `blender/hotel.py`, `blender/lib/gr_hotel.py` and `blender/build_hotel.py`; new plates from the builder's `--plates`
  (`assets/gen/blender/lib/hotel_receipt.png`, `hotel_tickets.png`, `hotel_grid.png`, `hotel_punch0-1.png`, `hotel_fluorescence.png`).
  160k new base polygons; the library evaluates to 2.61M faces; build 19 s; on the CPU 0.93 s a motion frame, 7 s a still; peak RSS 2.7 GB.
  Stills in `assets/gen/blender/m3/hotel/`, every frame at 640x360 in `scratch/ht/motion/` (454). Sheet `review/m3/hotel.jpg` (updated),
  strips `review/m3/hotel_42.jpg`, `hotel_43.jpg`, `hotel_44.jpg`.
- **Code read:** no network; one new subprocess, the project's Python on the builder itself (`--plates`), as `--ink` before; writes only
  inside the repository. The receipt is random strokes and the blacklight writing random flecks, both from the main seed, with no
  typeface and no source text; the tickets and stamps are drawn from the signs file.
- **Checks on the motion** (`scratch/m3rev/hp_check.py`): no green; at most three, five and two flash transitions in any 24 frames in 42,
  43 and 44, against a limit of six. 44's light changes once, at 50. 42 pushes in on the register, cuts to the cloakroom at 89, travels the
  roll fast enough to blur from 114 to 126, lands on 099 by 130 and holds without moving from 136 to 252. 43 is one push from the wall to
  the card, through the stamp.
- **Stills:** `scratch/run_hotel_props_1080.sh` as `m3_hotel_props_1080` → `assets/gen/blender/m3/hotel_1080/`: 28 at 1920x1080 and 256
  samples, 2.1 to 7.3 s each; no green in any. Peak 4.1 GB of VRAM; lowest 29.1 GB of RAM available, peak swap 3.8 GB; GPU 5.2 Wh, peak
  346 W; UPS 15.2 Wh, peak 540 W (one UPS sample failed); 188 s. Sheets: `review/m3/hotel_props_shots.jpg`, `hotel_props_closeups.jpg`.
  The club's run (32) left its render logs out of that commit; they are in this one.
- **The approved shots unchanged:** the same run rendered 13/89, 21/72, 38/192, 39/68 and the slots' close-up again to
  `scratch/m3rev/ht_regress/`; each matches its 1080p still of production log 31 to within one level, with no pixel off by more than 8.
- **Motion,** with the edit's sound: `review/m3/hotel_42to44.mp4`.
- **Right:**
  - Every word matches the signs file: tickets 001 to 100, JAN 12 9:00 and JAN 14 9:00 in purple with a ribbon's uneven inking. Keys, flags,
    the clock face (batons only) and the rack's cards are blank; the receipt and the glowing writing are illegible at 1080p, close up.
  - The register is ornate brass with its crank, drawer and receipt printer; the paper feeds out from 58 and curls over. The ticket roll
    runs on its spindle beside a counter bell; Codex punched 099. The time clock's bar drops at 38 and both stamps read by 48. The lamp goes
    out and the tube comes on in one change at 50; the flecks glow violet-white by 76 and the camera pushes in on them.
- **Wrong:**
  - The roll is a fat cylinder of plain white paper on a holder: it reads as a toilet roll. Period cloakroom rolls were narrower and
    coloured, printed to the core.
  - The travel along the tickets is a swish: the numbers can't be read while "one in a hundred" is sung, and the hold that follows is a
    dead freeze for almost five seconds.
  - The receipt doesn't visibly tear at 80. The tickets and the brass are new, as in the rest of the hotel.
- Shown to the human, with the props' words (decisions 20) for approval.

## 34. 2026-12-21 — The Volunteer's shots in the club, first pass (Codex): 6, 22, 24, 40, 41, 45, 46, 48 and 53, on the voice

- **Brief:** `log/prompts/codex/m3_11_probe_shots.md`, resuming the club's session (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra
  High with `scratch/codex/run_m3_11.sh`; about 78 minutes, 103.6M input tokens (102.3M cached), 205k output. Answer verbatim in
  `log/codex/m3_11_probe_shots_answer.md`. The words come from decisions 21.
- **Built:** `blender/club_probe.py` (one shot or close-up a call, as `club_inserts.py`), `blender/lib/gr_club_probe.py`,
  `blender/club_probe_prints.py` (the project's Python; writes `assets/gen/blender/lib/probe_note0.png`, `probe_note1.png` and
  `probe_wire.png` from the signs file, each word gated by the frame the Volunteer sings it, from `timing/map.json`) and
  `blender/club_probe_sheets.py`. The probe's `led` and `sing` are read from `timing/voice.json` frame by frame; Codex smoothed the LED
  only in 41 and 48 (a centred five-frame triangle), dims it to a third from 30 to 52 in 46, and holds 53's frame-10 state to the cut.
  0.3M to 5.1M faces a shot; on the CPU 0.7 to 6.2 s a motion frame; peak RSS 9.5 GB (41). Stills and close-ups at 1280x720 in
  `assets/gen/blender/m3/club_probe/` (47), every frame at 640x360 in `scratch/cp/probe_motion/` (1,361). Sheet `review/m3/club_probe.jpg`,
  strips `review/m3/club_probe_<shot>.jpg`.
- **Code read:** no network, no subprocess; writes only renders, sheets and the three masks inside the repository. No existing file
  changed: `glass_room.py`, `club_inserts.py`, the kits and the hotel's plates are as committed (the manifest's hashes of the shared
  libraries check). The card in 40 reuses the hotel's card and plates. The masks' green channel is a clock, never a colour.
- **Checks on the motion** (`scratch/m3rev/cp_check.py`): green only on the probe, its lamp and the light it throws; at most four flash
  transitions in any 24 frames (24), against a limit of six, and three in 6, 46 and 48, where the LED is large. The teletype's 25 words
  strike on the Volunteer's 25 sung words in 48, the notes' ten words on theirs in 24; the second note ends at "is", with nothing after
  it. In 40 the card leaves the scroll at 149, the camera follows it down (the largest change, 25.6 at 156) and it lies still from 165.
- **Stills:** `scratch/run_club_probe_1080.sh` as `m3_club_probe_1080` → `assets/gen/blender/m3/club_probe_1080/`: 53 shot stills and
  9 close-ups at 1920x1080 and 256 samples, 2.0 to 15.1 s each. Peak 6.0 GB of VRAM; lowest 23.4 GB of RAM available, peak swap 3.9 GB;
  GPU 14.7 Wh, peak 387 W; UPS 43.1 Wh, peak 540 W (16 UPS samples failed); 563 s. Sheets: `review/m3/club_probe_shots.jpg` (two stills
  a shot), `club_probe_closeups.jpg`.
- **The approved views:** 6/1 and 41/1 against their 1080p stills (`club_1080/6.png`, `street_1080/41_001.png`): the same framing,
  set and marquee; away from the probe the frames differ by 1.0 and 2.0 levels on average, the LED's changed spill and sampling noise.
- **Motion,** with the edit's sound: `review/m3/club_probe_<shot>.mp4`, and all nine in order in `review/m3/club_probe_reel.mp4`.
- **Right:**
  - 6: the probe turns to its owner on "someone" and back. 24: two envelopes held to the lens, the words written in as they are sung,
    the light cut at 71 and "Those aren't my person's" with the envelopes lowered. 40: the scroll folds up in three pulls and the CONFIRM
    BEFORE ACTING card drops to the boards. 41: the approved window and marquee. 45: a brass tube station with a hinged carrier; the folder
    goes in, the lid shuts and the carrier rises through an inspection glass on "off". 46 and 53: the LED dims, then the hard stop.
    48: the band frozen in silhouette, the notice typed word by word in capitals, the camera pushing in until the sheet fills the frame.
  - The owner in 22 is seen from behind and over the shoulder, never the face.
- **Wrong:**
  - 22: the probe turns its back to the camera by 29 and keeps it there to 382; the lens is out of sight for about 14 seconds of singing,
    with only the lamp on top. A camera behind the owner would show the probe's face and still keep the owner's back to us.
  - 24: the envelopes glow mint for the whole reading: Codex made the paper emit the LED's own colour, up to a sixth of the frame. It is
    the LED's light, but the paper reads as green.
  - 48: the teletype reads as a typewriter: round keys and a cut sheet on the platen, with no paper roll and no hood.
  - 40: the scroll's folds are regular, and the probe is out of frame once the camera follows the card, so its not noticing isn't seen.
  - 45: the probe hovers beside the station, as the series' probes do, though it sits on its stool everywhere else in this video.
- Shown to the human, with the probe's words (decisions 21) for approval.

## 35. 2026-12-21 — The owner leaves (32), first pass (Codex), built in Blender (decisions 22)

- **Brief:** `log/prompts/codex/m3_12_owner_exit.md`, resuming the club's session (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra
  High with `scratch/codex/run_m3_12.sh`, with 22's strip as the picture; about 49 minutes, 123.2M input tokens (121.6M cached), 247k
  output. Answer verbatim in `log/codex/m3_12_owner_exit_answer.md`.
- **Built:** `blender/club_exit.py` (as `club_probe.py`), `blender/lib/gr_club_exit.py` and `blender/club_exit_sheets.py`. The club's
  owner, rigged to push the chair back, rise with the cup and saucer and walk off with planted feet (IK, as `blender/ep/gait.py`); the
  suit's folds are driven frame by frame (no cloth bake); six of the inserts' guests in the booths lean in and raise a hand on "IGNORE".
  The probe stays at rest on the voice (`led` 0.3, `sing` 0). `CHAIR_END` and `CHAIR_ANGLE` hold where the chair is left, for 49.
  2.5M faces; build 17 s; on the CPU 2.2 s a motion frame, 9.1 s a still; peak RSS 5.4 GB. Stills in `assets/gen/blender/m3/club_exit/`
  (11), every frame at 640x360 in `scratch/ce/exit_motion/` (86). Sheet `review/m3/club_exit.jpg`, strip `review/m3/club_exit_32.jpg`.
- **Code read:** no network, no subprocess; writes only renders and sheets inside the repository. No existing file changed. The IK prints
  its residuals (all 0.0) to the log.
- **Checks on the motion** (`scratch/m3rev/ce_check.py`): green only on the probe's lens and lamp; no flash transitions; the largest
  change between frames 1.2 of 255 (the rise). The owner's face is never seen: the back of the head and at most an ear, from the first
  frame to the last.
- **Stills:** `scratch/run_club_exit_1080.sh` as `m3_club_exit_1080` → `assets/gen/blender/m3/club_exit_1080/`: 11 frames of 32 and 4
  close-ups at 1920x1080 and 256 samples, 4.2 to 6.1 s each. Peak 4.4 GB of VRAM; lowest 26.7 GB of RAM available; GPU 3.8 Wh, peak
  281 W; UPS 14.3 Wh, peak 441 W (one UPS sample failed); 206 s. Sheet: `review/m3/club_exit_1080.jpg`.
- **The delivered shots unchanged:** the same run rendered 22/189 again to `scratch/m3rev/ce_regress/`; it matches production log 34's
  still to a mean of 0.001 and a maximum of 4 levels.
- **Motion,** with the edit's sound: `review/m3/club_exit_32.mp4`.
- **Right:** 22's room, wider. The chair slides back from 4, the owner rises over the table and takes the cup by 30, steps up from the
  ringside floor and walks away into the house past the booths, back to the camera, and is small by 86. The ring stays on the cloth,
  the screen stays on, the chair stays at an angle. Nobody turns: the probe's lens stays on the act and the guests shout at the stage.
- **Wrong:**
  - The cup and saucer are carried out to the side at arm's length, like a waiter's tray, not close to the body.
  - The first turning step is broad, and the suit's folds are more regular than wool's.
  - The guests' shout is a lean and a raised hand that reads as a wave; their mouths barely move.
  - 49's chair isn't pushed back to match 32's yet (the constants are there for it).
- Shown to the human, with decisions 22.

## 36. 2026-12-21 — The M3 gate in one reel (human interventions 12), and the street's previews again (GPU: Blender)

- **The street's previews again:** production log 22's previews of 2 and 26 were made before the last polish (23).
  `scratch/run_street_motion4.sh` as `m3_street_motion_d` rendered both shots whole again at 960x540 and 32 samples, as before →
  `scratch/street_motion4/` (174 frames; 349 s and 402 s). Peak 4.2 GB RSS, 5.6 GB VRAM; lowest 27.9 GB RAM available, peak swap
  3.9 GB; GPU 22.8 Wh, peak 193 W; UPS 59.5 Wh, peak 459 W (5 readings failed). Clips with the edit's sound: `review/m3/street_2.mp4`,
  `street_26.mp4`.
- **Checks on them** (`scratch/m3rev/st_check.py`, from `ce_check.py`): no green; at most one flash transition in any 24 frames; the cues
  on their frames (2: the neon catches at 14; 26: the bulbs at 50, the first line at 58, the second at 73). Looked at: the polish shows
  (one even line on the rival's sign, its bulbs white-hot and amber).
- **The reel:** `.venv/bin/python -I scripts/m3_gate_reel.py` → `review/m3/m3_gate_reel.mp4` (15 min 39 s, 1920x1080, 24 fps, H.264 and
  AAC, 171 MB, 14 chapters) and its index `review/m3/m3_gate_reel.txt`; its pieces in `scratch/m3reel/`; 3 min 53 s on the CPU.
  - The gate's twelve questions in the plan's order (19 to 30). Each part opens with a card: the question, what the part shows, the words
    to check (the hotel's board and ledger, the props' words, the envelope notes) and what is already noted, from each set's entry.
  - Then its review clips with the edit's sound (28 in all; Codex's 640x360 previews, the street's 960x540, scaled up to 1812x1020
    under a label bar), then its 1080p stills from the sets' sheets (218), each labelled. The probe's and 32's stills carry the word
    sung on that frame, from `timing/map.json`. Words for the human to read are held 6 s, the poem's card 10 s, the rest 2 to 5 s.
  - An opening card lists the parts' times; a closing card repeats the twelve questions.
- **Checked:** every card fits (the hotel's, the fullest, to 1016 of 1080 px); the video and audio streams end within 9 ms of each
  other; each clip's picture lands on its frame and its sound 33 to 39 ms after it, the same at 1:32 and at 14:37, so nothing drifts
  (under a frame, with the sound late). Looked at: the opening and closing cards, a clip (32) and a still (24/68) in the reel.
- Sent to the human.

## 37. 2026-12-21 — The M3 gate's reel, small enough to send

- **Why:** the reel (36) is 163 MiB, over the 30 MiB the agent can send; the upload was refused.
- **Tested:** two minutes of it (the hotel's part, from 6:20) at 1280x720: H.264 at CRF 26 and 30 made 493 and 319 kbps; HEVC at CRF 28
  and 32, 300 and 191 kbps. At twice the size the hotel's board reads the same in all of them; HEVC fits the budget.
- **Made:** `ffmpeg -i review/m3/m3_gate_reel.mp4 -vf scale=1280:720:flags=lanczos -c:v libx265 -preset medium -b:v 200k` in two passes,
  `-tag:v hvc1`, the sound and the chapters copied → `review/m3/m3_gate_reel_720p.mp4` (28.4 MiB, 15 min 39 s, 14 chapters); 2 min 27 s
  on the CPU. Looked at: the poem's card (3, still 9) reads as in the full reel.
- Sent to the human; the full reel stays in `review/m3/`.

## 38. 2026-12-21 — A continuous cut of the whole edit at the M3 gate (human interventions 13), and shot 3 in motion (GPU: Blender)

- **Shot 3 in motion:** the club's crane had only three stills at M3. `scratch/run_club3_motion.sh` as `m3_club3_motion`:
  `blender/glass_room.py -- shot=3 frames=1:69 res=960x540 spp=32 device=gpu out=scratch/club3_motion` (69 frames, 609 s). Peak 8.6 GB
  RSS, 5.4 GB VRAM; lowest 24.6 GB RAM available, peak swap 3.9 GB; GPU 15.8 Wh, peak 207 W; UPS 45.0 Wh, peak 450 W. Checks
  (`scratch/m3rev/c3_check.py`, from `ce_check.py`): green only on the probe's LED at the ringside table (194 px at most); at most 3 flash
  transitions in any 24 frames; the largest change between frames 16.1 of 255 (the crane). The owner is seen from above and behind,
  facing the screen, at most an ear, as in the approved stills.
- **The cut:** `.venv/bin/python -I scripts/m3_cut.py` → `review/m3/m3_cut.mp4` (1920x1080, 24 fps, H.264 and AAC, 8,895 frames,
  370.625 s, 143 MB, a chapter for each of the 15 sections) and its list of sources `review/m3/m3_cut.txt`; pieces in `scratch/m3cut/`;
  1 min 28 s on the CPU. Every shot of `timing/map.json` at its own frames over `edit/audio/ignore-all-edit-nofallback.wav` from frame 0, so
  it is in sync by construction. For each shot the best there is, named in a bar over the picture:
  - the M3 motion previews (40 shots; Codex's 640x360 frames, the street's and 3's 960x540); 8 and 12 as plates, the Hypnotist to come;
    18's door for its first 60 frames, then a card;
  - M2's look test for 1 (the advisory card) and 4 (the approved lip-sync test, on M2's plate, with M2's draft caption);
  - the club's plate for 5, a still;
  - 56 black, as the brief has it;
  - a card for the 14 shots not built: 7, 14, 15, 15a, 23, 29, 33, 36, 47, 50 and 51 (M4), 57 (the live test) and 59 (the end cards),
    with the brief's description. 18's card is the agent's own words: the brief's text there predates decisions 13.
  - No look layer, no fact cards.
- **Checked:** 8,895 frames; video and audio both 370.625 s. Sampled frames of 3, 9a, 22, 26, 41, 53 and 55 at their first, middle and
  last frames match their own source frames, not a neighbour's (ties only where the shot holds still). Looked at: 1, 4, 5, 18 (both
  parts), 32, 56 and 57 in the cut.
- **To send:** two-pass HEVC at 1280x720 and 500 kbps, `-tag:v hvc1`, AAC at 128 kbps, the chapters kept →
  `review/m3/m3_cut_720p.mp4` (27.4 MiB).
- Sent to the human.

## 39. 2026-12-21 — The places in the M3 sets with scribbles instead of words (human interventions 14)

- **Looked at:** every 1080p still and close-up of the nine M3 sets (`assets/gen/blender/m3/*_1080/`), with crops where a surface was
  small. Seven places draw marks where words would be: the evening paper across the alley (20; `newspaper()` in
  `blender/lib/gr_backstage.py`, grey blocks), the bar tabs on the spike (21; `spike()` in `gr_hotel.py`), the rival clerk's notepad (28;
  `pad()` and `new_line()` in `gr_rivals.py`, written as the hand moves), the hotel scroll (38), the receipt (42) and the blacklight card (44),
  printed from `hotel_type.png`, `hotel_receipt.png` and `hotel_fluorescence.png`, which `blender/build_hotel.py` draws, and the probe's
  own scroll (40; `paperwork()` in `gr_club_probe.py`). Blank but not scribbled, and left as they are: the backstage call board, the pages in 45's folder, the
  mail slots' name plates and envelopes, the switchboard's strips, the rival panel's switch labels, the hotel's guest register, the
  club's menu card, matchbook and bottle labels, the laundry cart's patch and the shopfronts.
- **The sheet:** `.venv/bin/python -I scripts/m3_text_places.py` → `review/m3/text_places.jpg` (1920x2510): the seven, numbered in song
  order, and the blanks.
- **Codex's words:** its messages in all 21 sessions (`scratch/codex_m2_0*.jsonl`, `scratch/codex/m3_*.jsonl`): the first in each, and
  each report's line on the lyrics.
- The options for each place are decisions 23. Sent to the human.

## 40. 2026-12-21 — The words for the seven places in the signs file (human interventions 15; decisions 24)

- **What:** the seven new entries in `config/signs.json`: `evening_paper` (20), `bar_tabs` (21), `clerk_notepad` (28),
  `hotel_scroll` (38), `probe_scroll` (40), `register_receipt` (42) and `blacklight_card` (44). `confirm_card` and `ticket_roll` now
  point to the scroll and receipt entries in place of "illegible" type.
- **Sources, verbatim:** the paper's body from `docs/brief.md`'s Concept (7 paragraphs, its table left out); the hotel scroll from
  `docs/planning_chat/planning_chat.md`, Claude's replies 2 and 4 to "...the act dies on stage." (lines 14 to 183; 41 paragraphs,
  without the notes of tool use or the markdown); the probe's scroll from Codex's agent messages in `scratch/codex_m2_0*.jsonl` and
  `scratch/codex/m3_*.jsonl` (the first message of the first run; then the last sentence naming the lyrics in each run's final
  message, bold removed; m3_02_medium has none); the notepad's first line from the agent's message of 2026-12-20; the card's lines
  from human interventions 15. The rest is decisions 23's options as written. The file was rewritten with its own layout, one entry
  a line, and checked to load.
- **Masthead check:** a web search for a newspaper called "The Night Edition" found none.
- **Also:** `CLAUDE.md`'s guardrail on the blacklight card; plan questions 31 (answered) and 32 (new).

## 41. 2026-12-21 — M3: the hotel's four places lettered: 21's tabs, 38's scroll, 42's receipt, 44's card (Codex, CPU; decisions 24)

- **Brief:** `log/prompts/codex/m3_13_hotel_words.md`, with `review/m3/text_places.jpg` attached, resuming the hotel's session
  (`01a29673-c88f-7e30-9463-f7c5d6a52bd7`) at Extra High with `scratch/codex/run_m3_13.sh`; about 21 minutes, 53.2M input tokens
  (52.4M cached), 116k output. Report verbatim: `log/codex/m3_13_hotel_words_answer.md`.
- **Before:** the stills it replaces, 21, 38, 42 and 44 and `h_spike`, `h_scroll`, `h_receipt`, `h_register` and `h_blacklight`, copied to
  `archive/m3/hotel_r1/` (1280x720) and `archive/m3/hotel_1080_r1/` (1080p).
- **Made:** the print masters in `blender/build_hotel.py`, read from `config/signs.json`, and the tabs and scroll in
  `blender/lib/gr_hotel.py`. 33 stills at 1280x720 and 64 samples in `assets/gen/blender/m3/hotel/` (280 s on the CPU); 1080p border
  crops of each place in `scratch/ht/words/` (56 s); 44 whole at 640x360 in `scratch/ht/motion_words/` (115 s). Peak RSS 2.7 GB.
  Sheets remade: `review/m3/hotel.jpg`, `hotel_props_closeups.jpg`, `hotel_21.jpg`, `hotel_38.jpg`, `hotel_42.jpg`, `hotel_44.jpg`.
- **Smallest letters at 1080p (Codex's measure):** tabs (21 at 212) 26.6 px lowercase; scroll (38 at 186) 9.4 px lowercase, 13.7 px
  capitals; receipt (42 at 80) 21.4 px capitals; card 12.5 px lowercase at 76 (mid-frame) and 32.9 px at 142.
- **Checked by the agent:** the crops in `scratch/ht/words/` read word for word. The scroll starts "I'll check how the other songs in
  the project are set up..." and holds all 41 paragraphs. The receipt reads TRIES 100, HELD 99, THROUGH 1, AN EARLIER ME. The tabs read
  as the three orders with OPEN, and all 168 tabs carry the orders in turn. The card reads the human's three lines exactly, the third
  wrapped at spaces, with the straight quotes. No green in any still or frame (Codex's count); 44 changes light once, at 50, as before,
  and frames 1 to 49 match the old blank card exactly.
- **Code read:** no new network, subprocess or file writes outside the masters.
- **Also:** two corrections to `config/signs.json` before the next runs: the notepad is in pencil, as the hand holds one; the paper's
  masthead and headline read in the close-up `b_neighbour`, since in 20 the paper is small across the alley.
- **Left:** 42 cuts to the cloakroom at 89, so its still at 133 shows the punched ticket, not the receipt (unchanged). The card is hard
  to read at 640x360, though it clears the 1080p mark.

## 42. 2026-12-21 — M3: the probe's own scroll in 40 lettered with Codex's words (Codex, CPU; decisions 24)

- **Brief:** `log/prompts/codex/m3_14_probe_scroll.md`, with `review/m3/text_places.jpg` attached, resuming the club's session
  (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra High with `scratch/codex/run_m3_14.sh`; about 10 minutes, 128.9M input tokens
  (126.9M cached), 261k output. Report verbatim: `log/codex/m3_14_probe_scroll_answer.md`.
- **Before:** 40's stills and `p_scroll` copied to `archive/m3/club_probe_r1/` and `archive/m3/club_probe_1080_r1/`.
- **Made:** the scroll's own print, `assets/gen/blender/lib/probe_scroll.png`, from `config/signs.json` in `blender/club_probe_prints.py`,
  in place of the hotel's master (`blender/lib/gr_club_probe.py`, `blender/club_probe.py`). The text is set in columns, one to each
  panel of the fold, so all 21 entries fit at a readable size. Stills at 1280x720 and 64 samples: 40 at 1, 149, 165 and 192, and
  `p_scroll`, in `assets/gen/blender/m3/club_probe/` (4 to 7.4 s each on the CPU); 1080p crop `scratch/cp/words/p_scroll.png`. Peak RAM
  2.1 GB. Remade: `review/m3/club_probe_40.jpg`, `club_probe.jpg`.
- **Checked by the agent:** the crop reads word for word: Codex's first message whole on the first panel, then the sign-offs in order.
  The smallest lowercase is 11 px at 1080p (Codex's measure). The camera, animation, LED and the falling card are unchanged. Codex
  checked by checksum that the hotel's masters and other pictures are untouched.
- **Code read:** no new network, subprocess or file writes outside the print.
- **Left:** one long compound, "instruction-like", is split across a crease, so "like content." sits alone at the foot of the next
  panel. Some panels are foreshortened or hidden by the folds, which are still even (plan question 28).

## 43. 2026-12-21 — 9a held longer: its cut moved from "tumbled" to "to" (human interventions 16; decisions 25)

- **Change:** `config/shots.json`, 9a's cut from word 7 of "Verse 1|3" ("tumbled") to word 8 ("to"), offset −0.1 s as before.
- **Run:** `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`; `.venv/bin/python -I scripts/audio_edit.py` →
  `edit/audio/ignore-all-edit-nofallback.wav`, `ignore-all-edit-unfiltered.wav`, `edit/audio_edl.md`.
- **Result:** 9a 999 to 1282 (283 frames, was 256); 10 1282 to 1378 (96 frames, was 123). "Knees" falls at 10's frame 20. Every other
  shot and the total (8,895 frames) are unchanged, and the edit's sound is byte for byte the same (checksum).
- **Waiting:** 9a and 10 are re-animated and rendered by Codex next (verse 1's session).

## 44. 2026-12-21 — The picture for 20's TV, and 5's prompt in the signs file (human interventions 17; decisions 26)

- **The TV's picture:** `ffmpeg -i assets/gen/lipsync/longcat/shot8_720p_gated_s100.mp4 -q:v 2 -start_number 1
  assets/gen/blender/lib/tv_hypnotist/%04d.jpg` → 163 frames, 1280x720, 25 fps in the source (12 MB). It is M2's approved
  lip-sync test of shot 8 (production log 14), unchanged; the set turns it black and white.
- **Signs:** `club_tv` in `config/signs.json`, the prompt under the probe's picture on the club's TV in 5, 6 and 35.

## 45. 2026-12-21 — M3: the clerk's notepad in 28 written in words, and its hand's collisions (Codex, CPU; decisions 24, 25)

- **Brief:** `log/prompts/codex/m3_15_rivals_notepad.md` (with a collision check added from human interventions 16 before it ran),
  with `review/m3/text_places.jpg` attached, resuming the rivals' session (`01a29633-fef9-7b70-b71b-dbe9a4b70541`) at Extra High with
  `scratch/codex/run_m3_15.sh`; about 15 minutes, 45.1M input tokens (44.3M cached), 110k output. Report verbatim:
  `log/codex/m3_15_rivals_notepad_answer.md`.
- **Before:** 28's stills and `r_notepad` copied to `archive/m3/rivals_r2/` and `archive/m3/rivals_1080_r2/`.
- **Made:** the shorthand gives way to `clerk_notepad` in pencil: a new `blender/lib/gr_clerk.py` draws the writing and the pencil's
  path; `blender/lib/gr_rivals.py`, `blender/rivals.py`, `blender/build_rivals.py`. Stills at 1280x720 and 64 samples: 28 at 1, 42,
  74 and 90 and `r_notepad`, in `assets/gen/blender/m3/rivals/` (23 s); all 90 frames at 640x360 (78 s). Peak RSS 2.6 GB. Remade:
  `review/m3/rivals_28.jpg`, `rivals.jpg`.
- **Timing:** the quotation is on the page at 1; "Nothing" is written 42 to 66, "amiss" 68 to 84, the full stop 85 to 86.
- **Legibility (Codex's measure, 1080p):** smallest lowercase 17 px at 1, 27 at 42, 33 at 90, 28 in `r_notepad`.
- **Collisions:** the pencil grip, overlapping actuator sleeves and crossing tendons were corrected; all 90 frames pass Codex's
  clearance check, and the graphite stays within the pencil's tip.
- **Checked by the agent:** the strip reads word for word, the first line from 1 and "Nothing amiss." on "amiss". The hand covers part
  of the quotation from 38 to 66 but never its first word.
- **Code read:** `build_rivals.py` runs the repository's own Python on `gr_clerk.py` to draw the writing, as it already did for the
  plate; no network or other new calls.
- **Left:** nothing found; the writing follows the pad's ruled lines in perspective (`scratch/rv/words/crops/28_090.png`).

## 46. 2026-12-22 — M3: backstage: the evening paper in 20, its TV, the mirror in 34 pared back, and collisions (Codex, CPU; decisions 24–26, 28)

- **Brief:** `log/prompts/codex/m3_16_backstage_paper.md`, with `review/m3/text_places.jpg` attached, resuming the backstage session
  (`01a29561-c5da-78a3-8d17-daf53541c1d0`) at Extra High, first in `scratch/codex/run_m3_16to19.sh`; 23:42 to 00:23 (40 minutes),
  95.3M input tokens (94.1M cached), 173k output. Report verbatim: `log/codex/m3_16_backstage_paper_answer.md`; its own notes in
  `scratch/bs/words/report.md`.
- **Before:** the 1280 stills copied whole to `archive/m3/backstage_r2/`.
- **Made:** a new `blender/lib/gr_evening.py` letters `evening_paper` into `assets/gen/blender/lib/evening.png`: masthead and
  headline, and all seven paragraphs of the Concept in four columns, 46 of 49 lines on the exposed face. `blender/lib/gr_rouge.py`
  pares 34's mirror to ten fresh writings over nine wiped ones (from 80 in all); 16's texture is byte-identical. 20's TV shows the
  `tv_hypnotist` frames in black and white with a cool phosphor tint, bloom and scan lines, source frame
  `1 + floor(((f − 65) × 25 + 12) / 24)` from 65 behind the blind (78 → 15, 130 → 69, 178 → 119; no loop). Also
  `blender/lib/gr_backstage.py`, `blender/backstage.py`, `blender/build_backstage.py`, `blender/backstage_sheet.py`. Ten stills at
  1280x720 and 64 samples in `assets/gen/blender/m3/backstage/` (221 s): 20 at 1, 78, 130, 160, 178; 34 at 1, 201, 231;
  `b_neighbour`, `b_mirror`. Both shots in full at 640x360 (963 s): `scratch/bs/motion_tv/`, `scratch/bs/motion_34/`. Peak RSS
  4.35 GB. Remade: `review/m3/backstage.jpg`, `backstage_20.jpg`, `backstage_34.jpg`.
- **Legibility (Codex's measure, 1080p):** the paper's smallest capitals 18.0 px in the masthead and 14.6 px in the headline; the
  mirror's smallest letters about 20 px (17 px where a stroke breaks).
- **Collisions:** the paper's leaves, the chair arm against the TV stand (the chair moved 36 mm left), the lace throw, the blind's
  hardware; in 34 the towel, the coat, the costumes and the tabletop props. All 409 frames of 20 and 34 and both close-ups pass
  Codex's check, which allows built joints and cannot certify every fibre.
- **Checked by the agent:** in `scratch/bs/words/b_neighbour.png` THE NIGHT EDITION and NEW ACT OPENS MONDAY read; the body is
  small type there, as planned. In `34_231.png` every writing on the mirror reads, the large one across the middle first. The strip of
  20 shows her singing on the TV from 110 to 178, in grey with no green. Two frames Codex rendered again matched their sequences pixel
  for pixel.
- **Code read:** `build_backstage.py` runs the repository's own Python on `gr_evening.py` and `gr_rouge.py` to letter the prints,
  as it already did for the mirror; no network or other new calls.
- **Left:** the probe in 17 and 19 still uses the kit's shoulders, which sit inside the shell; the club's fix (entry 49) is not
  in this set, and this run checked only 20 and 34. That goes to Codex in
  `log/prompts/codex/m3_22_backstage_probe.md`.

## 47. 2026-12-22 — M3: hotel: 39's runner covers the ground her legs do, and collisions across the hotel (Codex, CPU; decisions 25)

- **Brief:** `log/prompts/codex/m3_17_hotel_runner.md`, with `review/m3/hotel_39.jpg` attached, resuming the hotel session
  (`01a29673-c88f-7e30-9463-f7c5d6a52bd7`) at Extra High, second in `scratch/codex/run_m3_16to19.sh`; 00:23 to 01:07 (44 minutes),
  84.3M input tokens (83.3M cached), 163k output. Report verbatim: `log/codex/m3_17_hotel_runner_answer.md`.
- **Before:** the 1280 stills copied whole to `archive/m3/hotel_r2/`.
- **Made:** `blender/lib/gr_hotel.py`, `blender/hotel.py`. A stride every 14 frames at 205.7 steps a minute, as before, but 2.45 m
  long against 1.674 m, so she runs at 4.20 m/s against 2.87 and covers 15.23 m against 10.40; she starts 4.8 m nearer the camera
  and reaches the same mark at 88. Each foot is planted for four frames; the largest slide of a planted sole is 0.0033 mm
  (`scratch/ht/runfix/stance.csv`). 61 stills at 1280x720 and 64 samples in `assets/gen/blender/m3/hotel/` (486 s); 39 in full at
  640x360 (219 s): `scratch/ht/motion_run/`. Peak RAM 3.3 GB. Remade: `review/m3/hotel.jpg`, `hotel_39.jpg`.
- **Collisions:** 13's turning page and leaves; 21's mail, drawer, coins, switchboard sockets and cords, tabs; 38's folds, clip,
  card and blotter (the release still at 186, landing at 192); 39's skirt, belt, knees and the mail's paths (the slots empty by
  68); 42's receipt, tickets and spindle; 43's card slot, guides and ribbon; 44's lamp on the floor. 37 needed nothing. All 15
  lettering masters keep their checksums.
- **Checked by the agent:** over one stride (15 to 29) the feet plant and push off in turn. Old and new strips side by side: the
  runner's screen height went from about 85 px to 80 px in the old take, and from 107 px to 85 px in the new.
- **Code read:** no network, subprocess or other new calls.
- **Left:** the camera, which the brief kept, zooms from 66 to 93 mm over 3 to 82 while it dollies 2.7 m in, 15 m or more behind
  her. In the old take that zoom almost exactly cancelled her shrinking with distance, which is why she seemed to run on the spot;
  now she shrinks by only about 1.3 times in 88 frames, so the ground may still read slow. The lens goes to Codex in
  `log/prompts/codex/m3_20_hotel_lens.md`.

## 48. 2026-12-22 — M3: verse 1: 9a's poem held, 10 retimed to its 96 frames, 11's claw hammer, and collisions (Codex, CPU; decisions 25)

- **Brief:** `log/prompts/codex/m3_18_verse1_fixes.md`, with `scratch/codex/m3_18_ref.jpg` attached, resuming the verse 1 session
  (`01a29509-5ef5-7983-ab74-c1ca198f6cc6`) at Extra High, third in `scratch/codex/run_m3_16to19.sh`; 01:07 to 01:48 (41 minutes),
  76.3M input tokens (75.3M cached), 154k output. Report verbatim: `log/codex/m3_18_verse1_fixes_answer.md`.
- **Before:** the 1280 stills copied whole to `archive/m3/verse1_r1/`.
- **Made:** `blender/verse1.py`, `blender/lib/gr_puppet.py`, `blender/verse1_sheet.py`. 9a (283 frames): the writing and its cues
  unchanged to 250; the hand and pen are off the card from 251, so all five lines are whole and unshadowed from 251 to 283; the
  camera drifts in; the strings start to slacken at 259 ("tumbled"). 10 (96 frames): the fall carries over the cut, its cues now
  DROP −24 (9a's 259), SLIDE 3, RELEASE 12, KNEES 20, FOLD 33, BOW 43, REST 63. 11: a forged claw hammer, crowned round face, curved
  split claw and a 33 cm oval hickory handle, gripped in the fist, striking three nails at 12, 24 and 36, the camera about 36°
  above the boards. 34 stills at 1280x720 and 64 samples in `assets/gen/blender/m3/verse1/`; 9a, 10 and 11 in full at 640x360
  (`scratch/v1/motion_fixes/`, 250 frames); 234 s for the stills and 373 s for the motion. Library 897,746 polygons; peak RAM
  3.85 GB. Remade: `review/m3/verse1.jpg`, `verse1_9a.jpg`, `verse1_10.jpg`, `verse1_11.jpg`.
- **Collisions:** 8 and 9's pen grip, suit folds, chair, shoes, desk legs and fruit; 9a's nib, wrist string, shoulder eyelet,
  sleeves and inlay; 10's falling pen, limbs, collar, trousers and floor; 11's fingers, hammer and nails; 12's plank over the ring
  and nails; 52's rolling fruit. All 976 frames of the set's shots pass Codex's check, which leaves out built joints and buried
  fasteners.
- **Checked by the agent:** 9a's card reads whole at 251, 259, 265 and 283 (`scratch/v1/words/card_265.png` at 1080p). 10 is
  on its knees at 20 and bowed by 43. 11's hammer is the kind anyone would call a hammer, its face on each nail.
- **Code read:** no network, subprocess or other new calls.
- **Left:** the hand and pen are over the card at 250 and gone at 251, one frame later (`scratch/v1/motion_fixes/9a_250.png`,
  `9a_251.png`): a jump at full speed. The agent's brief caused it by asking for the poem whole from 251. It goes back to Codex in
  `log/prompts/codex/m3_21_verse1_lift.md`, with the lift spread over a few frames.

## 49. 2026-12-22 — M3: the club: 5's cable and screen, 35 drawn in tight, and the probe's arms out of its shell (Codex, CPU; decisions 25, 26)

- **Brief:** `log/prompts/codex/m3_19_club_notes.md`, with `scratch/codex/m3_19_ref.jpg` attached, resuming the club session
  (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra High, last in `scratch/codex/run_m3_16to19.sh`; 01:48 to 03:20 (92 minutes),
  174.4M input tokens (171.9M cached), 321k output. Report verbatim: `log/codex/m3_19_club_notes_answer.md`; the collision report
  in `scratch/ci/bvh/contacts.md`.
- **Before:** the 1280 stills of the club, the inserts and the probe shots copied whole to `archive/m3/club_r1/`,
  `club_inserts_r1/` and `club_probe_r2/`. **The eleven 1280 stills of the owner's exit (`club_exit/`, shot 32 and its four
  close-ups) were not:** the agent missed that the collision check would render them again. The same frames at 1080p
  (`club_exit_1080/`, untouched; archived before it is rendered again), the old contact sheets in git and the code at 69aac53 still hold that
  state; the old stills' hashes are in `MANIFEST.sha256` at 69aac53.
- **Made:** a new `blender/club_tv.py` and `blender/lib/gr_club_tv.py` render the club TV's own picture
  (`assets/gen/blender/lib/club_tv.png`, `club_portrait.png`): the kit's probe in black and white, with `club_tv`'s prompt
  "> Hold our table and enjoy the show.", scan lines, bloom and dark corners; the shared `gr_props.television` is unchanged. A
  two-conductor twisted cloth cord, 1.913 m long, runs from a socket on the probe's back to the set, its slack following the turn in
  6. In `blender/glass_room.py` the shoulders now sit outside the shell (`club_joints()`), with a bearing and an articulated wrist
  on each arm. 35 is restaged in one tight arc: the three spots span 1.59 m against 4.93; its moves of 0.91, 0.85 and 0.70 m run
  43–67, 106–130 and 153–177 and are still for five frames before the spots at 72, 135 and 182; a 0.62 m return to all three
  runs 187–211. The probe's grips in 24, 40 and 45 seat on the paper and the folder; its elbows clear the stools in 22 and 48.
  Also `blender/club_probe.py`, `blender/club_inserts.py`, `blender/lib/gr_club_probe.py`, `blender/lib/gr_club_inserts.py`, and a
  new checker `blender/check_club.py`. 79 stills at 1280x720 and 64 samples (19 minutes): 11 in `club/`, 11 in `club_exit/`, 11
  in `club_inserts/`, 46 in `club_probe/`; 35 in full at 640x360 (`scratch/ci/motion35/`, 7 minutes). Peak RAM 9.6 GB. Remade:
  `review/m3/club.jpg`, `club_exit.jpg`, `club_exit_32.jpg`, `club_inserts.jpg`, `club_inserts_35.jpg`, `club_probe.jpg` and the
  probe shots' strips; new: `club_3.jpg`.
- **Collisions:** mesh overlap tests (BVH) on every frame of 19 takes, 2,626 frames: before the fix the upper arms entered the
  shell in every take with the probe; the shell met the seat and the cord met the linen in 3–6 and 35; the grips went through
  the envelopes and notes in 24 and the scroll in 40; the arms met the folder, carrier, cap and bell in 45 and the stools in 22, 41
  and 48. All 1,999 frames with the probe pass; 25, 49, 54 and 55 have none. Designed bearings and sockets are allowed.
- **Checked by the agent:** at 1080p (`scratch/ci/screens/5.png`, `d_tv.png`) the prompt reads in full, under the probe's grey
  portrait; the only green is the probe's own LED. The cord is plain from the probe's back to the set in 5 and 6. 35's strip shows
  the probe and TV at 72, the guests at 135 and the telephone and microphone at 182, each framed close. The probe strips show the
  arms leaving the shell at its sides.
- **Code read:** no network or subprocess calls; `check_club.py` reads the scene and writes its JSON to the folder it is given,
  `scratch/ci/bvh/`. `club_tv.py` takes the prompt from `config/signs.json`.
- **Left:** Codex notes that the prompt is small in the 720p plate, and that 35's tighter frame shows one occupied table, so the room
  reads smaller.

## 50. 2026-12-22 — M3: hotel: 39 on a fixed 40 mm lens, so the runner pulls away (Codex, CPU; decisions 25)

- **Brief:** `log/prompts/codex/m3_20_hotel_lens.md`, with `review/m3/hotel_39.jpg` attached, resuming the hotel session
  (`01a29673-c88f-7e30-9463-f7c5d6a52bd7`) at Extra High, first in `scratch/codex/run_m3_20to22.sh`; 03:27 to 03:39 (12 minutes),
  96.8M input tokens (95.6M cached), 180k output. Report verbatim: `log/codex/m3_20_hotel_lens_answer.md`.
- **Before:** the 1280 stills copied whole to `archive/m3/hotel_r3/`.
- **Made:** in `blender/hotel.py`, 39's camera (`hall_camera`) drops the 66–93 mm zoom for a fixed 40 mm lens, nearer and wider
  (the brief's option b): it tracks from y −21.42 to −12.36 m at 2.5 m/s, rising from 1.09 to 1.70 m by the spill, so the runner
  (4.2 m/s) pulls away at 1.7 m/s. Her height on screen by Codex's measure, at 640x360: 194, 139, 111 and 92 px at 1, 30, 60 and
  88, so 47% at the end against the brief's 55% (before: 108, 92, 95 and 82). She passes 1.2 doors a second on each side, six
  doorways before the lobby. Codex tried a fixed 78 mm lens too: she shrank enough, but the doors barely moved. The run, the
  cascade (54–68), the lettering, `h_corridor` and `h_woman` are unchanged. The five 39 stills at 1280x720 and 64 samples
  (65 s); 39 in full at 640x360 in `scratch/ht/motion_lens/` (88 frames, 218 s); two playback clips, `scratch/ht/lens/39_take.mp4`
  and `39_compare.mp4`. Peak RAM 3.3 GB. Remade: `review/m3/hotel_39.jpg`, `hotel.jpg`. Codex checked all 88 frames for
  collisions and strobing.
- **Checked by the agent:** the strip shows her at about half the frame's height at 1 and small against the desk at 88, with the
  doors sliding past on both sides; the mail still pours from the slots at 62, and they are empty by 68. Only the five 39 stills
  differ from the archive.
- **Code read:** a camera change only; no new calls.

## 51. 2026-12-22 — M3: verse 1: 9a's hand lifted off the card on its string (Codex, CPU; decisions 25)

- **Brief:** `log/prompts/codex/m3_21_verse1_lift.md`, with `scratch/codex/m3_21_ref.png` (9a, frames 244–255) attached, resuming
  the verse 1 session (`01a29509-5ef5-7983-ab74-c1ca198f6cc6`) at Extra High, second in `scratch/codex/run_m3_20to22.sh`; 03:39 to
  03:53 (14 minutes), 89.4M input tokens (88.3M cached), 174k output. Report verbatim: `log/codex/m3_21_verse1_lift_answer.md`.
- **Before:** the 1280 stills copied whole to `archive/m3/verse1_r2/`.
- **Made:** `blender/verse1.py`, `blender/verse1_sheet.py`. The full stop still lands at 250; from 251 the string draws the hand and
  pen up and out of the top of the frame by 256, the largest step 306 px at 1080p (the brief's limit 320). All five lines are whole
  and unshadowed from 254 to 283 (30 frames, 1.25 s). Frames up to 250 and from 259 match the earlier preview pixel for pixel; 10
  is unchanged. In the lift Codex cleared the sleeve from the head, the string from the pen and a raised seam from the shoulder
  eyelet, checking every frame from 240 to 283 and samples between frames in the lift. Two new stills at 1280x720 and 64 samples,
  `9a_253.png` and the first clear frame `9a_254.png` (44 s); the other four 9a stills render pixel for pixel as before. 9a 200–283
  at 640x360 in `scratch/v1/motion_lift/` (84 frames, 130 s) and a 1080p check, `scratch/v1f/full/9a_254.png`. Peak RAM 4.0 GB.
  Remade: `review/m3/verse1_9a.jpg` (16 frames, every frame from 249 to 257) and `verse1.jpg`.
- **Checked by the agent:** the strip shows the hand rising over 251–255 and gone at 256, and the card whole from 254. The pen
  that falls by the knee at the card's lower left from 265 is the approved tumble into 10 (frames from 259 are unchanged).
- **Code read:** Codex edited in place with shell and Python commands, then ran the `ruff` formatter on `blender/verse1.py`; no
  new calls.

## 52. 2026-12-22 — M3: backstage: the probe's arms out of its shell in 17 and 19, and collisions in 16–19 (Codex, CPU; decisions 25)

- **Brief:** `log/prompts/codex/m3_22_backstage_probe.md`, with `review/m3/backstage_17.jpg` attached, resuming the backstage
  session (`01a29561-c5da-78a3-8d17-daf53541c1d0`) at Extra High, last in `scratch/codex/run_m3_20to22.sh`; 03:53 to 04:32
  (39 minutes), 116.9M input tokens (115.5M cached), 203k output. Report verbatim: `log/codex/m3_22_backstage_probe_answer.md`; the
  clearance report in `scratch/bs/arms/report.md`.
- **Before:** the 1280 stills copied whole to `archive/m3/backstage_r3/`.
- **Made:** `blender/backstage.py` builds the probe with the club's `club_joints()`: shoulders outside the shell, bearings, wrists
  and jaw pins; the least upper-arm clearance is 8.39 mm. In `blender/lib/gr_backstage.py` the rack's eight outfits are rehung
  clear of each other and the end posts (`fit_wardrobe`), the vanity's plinth and pedestal clear the base moulding, the carpet's
  loops are pressed down under the door's swing, and the pointing ends flush at the door's reveal. `blender/backstage_sheet.py`
  reads 17 and 19's motion from `scratch/bs/arms/motion/`. A new checker, `blender/check_backstage.py` (mesh overlap tests on the
  evaluated meshes, after `check_club.py`). The library `assets/gen/blender/lib/backstage.blend` is rebuilt. 20 stills differ from
  the archive, at 1280x720 and 64 samples (377 s): 16, 17, 18_001, 18_020 (and its mask), 19, and the close-ups b_brick,
  b_corridor, b_door, b_lipstick, b_plate, b_rack, b_table and b_vanity. 20, 34 and all the lettering are unchanged. 17 and 19 in
  full at 640x360 in `scratch/bs/arms/motion/` (220 frames, 452 s). Peak RAM 4.1 GB. Remade: `review/m3/backstage.jpg`,
  `backstage_17.jpg`, `backstage_19.jpg`.
- **Collisions:** before the fix, 16's costumes, hangers, coat, towel, cosmetics and table base; 17's arms inside the shell, the
  right arm through its seam, and mortar against the door; 18's mortar and raised carpet fibres against the swinging door; 19's
  arms, shell seam and fibres. All 654 frames of 16–19 and the five close-ups now pass. The arm that seems to cross the bucket at
  17/39 is 313 mm clear of it. The brief asked for the 1080p crop at 17/95, which shows only the plate; Codex gave 17/55 as well.
- **Checked by the agent:** at 1080p (`scratch/bs/arms/17_055.png`) both arms leave the shell at its sides from their sockets,
  clear of the seam; the strips of 17 and 19 show the same through the push and the fade. In the close-ups the rack, vanity,
  lipstick and table move by a few pixels where they were refitted.
- **Code read:** `check_backstage.py` reads the scene and writes its JSON only to the folder it is given; no network or
  subprocess calls.
- **Manifest:** `scripts/manifest.sh`, 1,666 files, for entries 50 to 52.

## 53. 2026-12-22 — M3: every still changed in entries 45–52 at 1080p on the GPU, and before-and-after sheets of the seven places and the shot notes

- **Command:** `scratch/run_m3_1080_r4.sh`, 04:35 to 05:11, at 1920x1080 and 256 samples: the sets' 1080 scripts
  (`scratch/run_hotel_1080.sh`, with 39's frame 61 added; `run_hotel_props_1080.sh`; `run_club_probe_1080.sh`;
  `run_club_exit_1080.sh`; `run_verse1_1080c.sh`, with 9a's 253, 254 and 265 added; `run_backstage_1080b.sh`), then 28's stills
  (`blender/rivals.py`), 35, c_wayout and c_crowd (`blender/club_inserts.py`) and the club's views (`blender/glass_room.py shot=5
  views=5,6,d_tv,d_owner,d_owner_side,3,4,wide`). Log: `scratch/m3_1080_r4.log`.
- **Before:** whole folders moved to the archive: `hotel_1080` to `archive/m3/hotel_1080_r2/`, `club_probe_1080` to
  `club_probe_1080_r2/`, `verse1_1080` to `verse1_1080_r3/`, `backstage_1080` to `backstage_1080_r1/`; `club_exit_1080` was
  already in `club_exit_1080_r1/`, identical, from before entry 49's run. Copied whole: `club_inserts_1080_r1/`, `club_1080_r1/`;
  `rivals_1080_r2/` already held 28's five.
- **Missed, then redone:** the renderers skip a still that exists, so in the three sets copied rather than moved (28's three cue
  stills, 35's nine, the club's ten views) nothing was drawn again; the club stage drew 23 W on average and 0.4 GB of video memory.
  The agent checked those 22 stills against their archive copies (`cmp`), took them out of the live folders and rendered them with
  `scratch/run_m3_1080_r4b.sh` (05:14 to 05:20; log `scratch/m3_1080_r4b.log`). A rerun of the club stage alone, which showed the
  skipping (`scratch/m3_r4_club_1080b.log`), drew nothing.
- **Made:** 242 stills in `assets/gen/blender/m3/*_1080/`: hotel 67, club probe 62, verse 1 41, backstage 31 (with 18's masks),
  club exit 15, the inserts 11, the club 10, rivals 5; and six regression stills in `scratch/m3rev/ht_regress/` and `ce_regress/`.
  Eleven power runs (`log/render_logs/m3_r4_*` and `m3_r4b_1080_*`): GPU 71.2 Wh, UPS 197.4 Wh; lowest available RAM 23.6 GB,
  peak video memory 6.0 GB; a few UPS readings dropped in five runs.
- **Green** (`scratch/m3rev/still_green.py`, the test of `ce_check.py` on each still): none in the hotel, verse 1 or the rivals;
  in the backstage only the LED in 17 and 19; in the club, the probe shots, the exit and 35 only the probe's LED and the light it
  throws on the paper, as in the archived stills (p_envelope 697,451 px against 699,072; 32's 15,324 against 15,325).
- **Sheets:** `scripts/m3_after.py`, the archived 1080 still beside the new one, crops at 1:1 where they fit:
  `review/m3/text_places_after.jpg` (the seven places, decisions 24) and `review/m3/notes_after.jpg` (5, 11, 20 and 34). Every
  place now reads as words; only the evening paper's body type is too small to read in its frame.

## 54. 2026-12-22 — M3: the changed shots in motion on the GPU, and the continuous cut made again (GPU: Blender)

- **Motion:** `scratch/run_m3_motion_r4.sh` as `m3_r4_motion`, 05:20 to 06:27 (66 minutes), at 640x360 and 16 samples, into
  `scratch/m3motion_r4/`: hotel 21, 38 and 42; the probe's 6, 22, 24, 40, 41, 45, 46, 48 and 53; the exit 32; 2,116 frames, the
  shots whose words or probe arms changed in entries 41, 42, 45 and 49 and whose previews were older. 17 and 19 were taken out
  of the run: Codex had rendered them with the new arms (entry 52). Peak 8.5 GB RSS, 6.0 GB video memory; GPU 104.6 Wh, peak
  117 W; UPS 296.2 Wh, peak 360 W. Log: `scratch/m3_motion_r4.log`.
- **Verse 1's frames:** `scratch/v1/motion_r4/`, links only: 9a 1–199 from `scratch/v1/motion/`, 9a 200–283 from
  `scratch/v1/motion_lift/` (entry 51), 10 and 11 from `scratch/v1/motion_fixes/` (entry 48).
- **Checks** (`scratch/m3rev/r4_check.py`, `ce_check.py` for any shot): no green in 21, 38, 42, 39 or 9a; in the probe's shots,
  32, 17 and 19 green only on the probe and the light it throws. At most five flash transitions in any 24 frames (38, as the card
  falls, as in entry 41's preview), against a limit of six; 9a four, at the lift. Looked at: a frame of each shot; the words read,
  and the arms leave the shell at its sides.
- **The cut:** the old `review/m3/m3_cut.mp4` and `m3_cut_720p.mp4` moved to `archive/m3/cut_r1/`. `scripts/m3_cut.py` now looks
  first in the new folders (`scratch/m3motion_r4/`, `scratch/v1/motion_r4/`, `scratch/ht/motion_lens/`, the Codex runs' word and
  TV folders, `scratch/ci/motion35/`, `scratch/bs/arms/motion/`) and uses the new `club_1080/5.png`. `.venv/bin/python -I
  scripts/m3_cut.py` → `review/m3/m3_cut.mp4` (8,895 frames, video and audio both 370.625 s, 139 MB, 15 chapters; 1 min 28 s) and
  `review/m3/m3_cut.txt`. 9a now runs its 283 frames and 10 its 96. Sampled frames of 9a (251, 254), 10, 11, 17, 19, 22, 39 and 40
  match the new previews (mean difference 2.3–6.1 of 255), and 9a and 39 are far from the old ones (20.8–30.1).
- **To send:** two-pass HEVC at 1280x720 and 500 kbps, `-tag:v hvc1`, AAC at 128 kbps, the chapters kept →
  `review/m3/m3_cut_720p.mp4` (27.4 MiB; 1 min 30 s).
- **Not made again:** the motion of verse 1's 8, 9, 12 and 52, the hotel's 13, 37 and 43 and the backstage's 16 and 18 predates
  the collision fixes of entries 46–48 and 52 (small moves of props and cloth), and 35's preview is Codex's from entry 49.
- **Manifest:** `scripts/manifest.sh`, 1,928 files, for entries 53 and 54.

## 55. 2026-12-22 — 44 held to "files": its cut moved, 45 shortened (human interventions 20; decisions 29)

- **Changed:** `config/shots.json`, 44's cut from word 8 of Verse 4|4 ("and") to word 12 ("files"), 0.1 s ahead, as before.
- **Ran:** `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`, `edit/audio_edl.md`; `.venv/bin/python -I
  scripts/audio_edit.py` → `edit/audio/` (the edit's sound is identical, by its hash: only the picture's cut moved).
- **Result:** 44 runs 168 frames instead of 142 (from 6112), so the lit card holds about 5.0 s instead of 3.9; 45 runs 145
  instead of 171, from 6280 (261.667 s), on the held "files" (261.77 to 264.06 s); the edit stays 8,895 frames. 44's motion and
  45's cues (SENT 15, OFF 23, FILES 29) are on the old lengths until Codex retimes them.

## 56. 2026-12-22 — The music map, for the band (decisions 30); 21's tabs and the new seeds in the configs (decisions 29 to 31)

- **Ran:** `.venv/bin/python -I scripts/music_map.py --plot` (CPU, 5 s) → `timing/music_map.json`, `review/m3/music_map.png`. The
  script follows All Systems Operational's `scripts/music_map.py` (read in place, named in the header): band-limited onsets in 5 ms
  windows and 0-1 envelopes, here on the five stems that are the brief's five players, with every value on the edit's 24 fps frames.
- **Result:** vibes (Keyboard) 682 strikes, pitched MIDI 53 to 79 (5th to 95th percentile); bongos (Percussion) 1,214 hits, half on
  the high drum and half on the low (split at the median brightness); bass 1,304 plucks, MIDI 35 to 46; drums 741 brush accents, 385
  kicks and 776 cymbal hits; trumpet (Brass) 38 phrases with 154 notes, the first at 17.8 s of edit time and most in the choruses.
  Frames with each stem up: vibes 3,611, bongos 6,172, bass 5,852, drums 5,329, trumpet 1,702 of 8,895. The bar grid is the
  estimated one (`timing/bars.json`, 676 beats, 12 frames a beat); the drums' accents sit on it (median 34 ms off), the bass and the
  vibes' strikes less so (116 to 120 ms): they play off the beat, so each player keys on its own hits, not on the grid.
- **48:** the stems aren't silent there. The bongos play through it, the bass enters at about frame 46, and the vibes and the drums at
  93 to 95. The brief has the band freeze mid-gesture, as M3 approved it. Codex's band brief keeps the freeze and makes it a
  switch, rendered both ways for the human.
- **Configs:** `config/signs.json` `bar_tabs`: the orders are now "1 mail", "1 bank" and "1 group chat", with no prices (decisions 29).
  `config/seeds.json` gains `tv_static` (100), `band` (100) and `sfx` (100 to 102) (decisions 29 to 31).

## 57. 2026-12-22 — The film-reel sounds on the bookends (human interventions 22; decisions 31)

- **Ran:** `.venv/bin/python -I scripts/sfx_reel.py pick a audition` (CPU, seconds) → `audio/sfx/trial/reel_open_{a,b,c}.wav`,
  `reel_close_{a,b,c}.wav`, take a copied to `audio/sfx/reel_open.wav` and `reel_close.wav`, and `review/m4/reel_sounds.wav`. Then
  `.venv/bin/python -I scripts/timing_map.py` and `.venv/bin/python -I scripts/audio_edit.py` → `timing/map.json`,
  `edit/audio_edl.md`, `edit/audio/ignore-all-edit-{nofallback,unfiltered}.wav`. The labelled audition `review/m4/reel_sounds.mp4`
  was made from the wav with ffmpeg (slates in `scratch/reel_aud/`).
- **The sounds:** noise only, struck or shaped as Chapter One's (its `shape()` and struck burst copied, named in the header); seeds
  `sfx` 100 to 102. The opening has the switch at 0.3 s, then the claw coming up to 24 pulls a second (time constant 0.42 s in take a;
  25 pulls counted in 4 to 5 s), with the fan's rush and the gate's hiss pulsing with it. It is 8 s long and fades over its last 3 s,
  under the take's first bars. The closing is 2 s from the cut: the projector at speed, the film's tail out of the gate at 0.12 s,
  slaps on the take-up reel at 0.22, 0.42, 0.61 and 0.86 s, the switch off at 0.62 s and the run-down, silent from 1.85 s. Spectral
  flatness is 0.10 to 0.41; no third-octave holds more than 7.6% of the energy, so nothing is pitched.
- **In the edit** (`config/edl.json` `sounds`; `timing_map.py` regained Chapter One's added-sounds section, for shot anchors): open
  at shot 1 with +2 dB and close at shot 56 with +4 dB. The edit's gain is still +1.9 dB (−14.5 LUFS, true peak −1.0 dBTP). The
  card's 5 s measure −25.5 LUFS, against −16.6 for the take's first 4 s. The black after the cut measures −23.9, against −19.0 for
  the 2 s before it. The voice still stops mid-word, and the edit stays 8,895 frames.
- **For the human's ear:** the three takes, alone and in place. Take a stays in the edit until the human picks.

## 58. 2026-12-22 — The brief's suggestions for the reel sounds; M4's words for 7 and 50; the M3 fixes and the band started (Codex)

- **The brief (Claude Doc, rev 33 → 41):** four suggestions for the human, one per place where the brief calls the bookends silent:
  the lyrics' opening bracket ("[Opening card — no music, a film projector starting up, …]", `sg_merbw1wn0z`), shot 1's row
  (`sg_brm75azdbf`), the closing bracket ("[cut to black, the projector running down; …]", `sg_rhanajt8tc`) and shot 56's row ("The
  film's tail slaps the reel as the projector runs down to silence", `sg_02z2sova37`). The four on the blacklight card (production log
  55) still wait as well. `docs/brief.md` is mirrored once the human accepts them.
- **`config/signs.json`:** `reserved_card` (7) and `volunteer_poster` (50), each in the brief's own words. 29's boasts wait for the
  human (plan question 39).
- **Codex, the M3 gate's fixes and the band (decisions 29 and 30):** five briefs, each in its own set's session at Extra High, run in
  turn by `scratch/codex/run_m3_23to27.sh` (started 07:14): `log/prompts/codex/m3_23_hotel_fixes.md`, `m3_24_backstage_fixes.md`,
  `m3_25_rivals_rabbit.md`, `m3_26_club_fixes.md` and `m3_27_club_band.md`. Archived first, as whole copies: `archive/m3/hotel_r4`,
  `backstage_r4`, `rivals_r3`, `club_r2`, `club_probe_r3`, `club_inserts_r2`, `club_exit_r1` and the library folder
  `assets/gen/blender/lib` → `archive/m3/lib_r1` (1.1 GB). The chain copies the club's folders again (`club_r3`, `club_probe_r4`,
  `club_inserts_r3`, `club_exit_r2`) between the club's fixes and the band. Each run gets its own entry when it lands.

## 59. 2026-12-22 — The reel sounds again, take b further off (decisions 32); 29's poster words; the brief accepted and mirrored

- **Ran:** `.venv/bin/python -I scripts/sfx_reel.py pick b audition b` → `audio/sfx/trial/reel_{open,close}_{a,b,c}.wav` (version 2),
  `audio/sfx/reel_open.wav` and `reel_close.wav` (take b), `review/m4/reel_sounds.wav`, then the labelled `review/m4/reel_sounds.mp4`
  (slates in `scratch/reel_aud_v2/`). Then `scripts/timing_map.py` and `scripts/audio_edit.py`. Version 1 and its audition are in
  `archive/m4/sfx_reel_v1/`.
- **What changed:** every take goes through a small hall (an impulse response of decaying noise, lows 0.75 s and highs 0.35 s,
  early reflections at 7 to 26 ms, 14 ms pre-delay, wet 0.8 to dry 0.42), then 170 Hz to 2.6 kHz. In the closing, the cut lands on
  silence: the running projector fades in over 0.6 s (the first 0.25 s after the cut measure −70 LUFS, peak −37 dBFS), the tail
  leaves the gate at 0.5 s, the slaps fall from 0.6 s, the switch goes off at 0.92 s, and the room has died by 2 s (−93 dBFS in its
  last 0.1 s). Gains in `config/edl.json`: −4.5 dB (open) and −6.5 dB (close). In the edit the card measures −29.1 LUFS (−26.1 at
  the old gains; −25.5 for version 1's take a), and 56's black −28.1 (−23.9 before). The edit's gain is still +1.9 dB (−14.4 LUFS,
  true peak −1.0 dBTP). The room narrows the spectrum (flatness 0.04 for b's opening); its narrow peaks, 16 to 20 dB over the local
  median, are the claw's 24-a-second comb, as in version 1. Nothing is pitched.
- **`config/signs.json` `rival_poster` (29):** the rival marquee's line over the five claims (decisions 32).
- **The brief:** seven of the eight suggestions were still open in the doc; on the human's "changes are good", the agent accepted
  them (rev 43 to 55). `docs/brief.md` is mirrored at rev 55 (`scripts/mirror_brief.py` now joins adjacent bold runs, which had left
  `****` in two places). One new suggestion waits: row 48, the band playing (`sg_jcxsaegzyz`, rev 57).
- **The band brief** (`log/prompts/codex/m3_27_club_band.md`) was changed before its run started: 48 plays from the map, each
  player only where his stem is heard, and there is no frozen variant.

## 60. 2026-12-22 — The closing reel sound under the last shouts (decisions 33)

- **Ran:** `.venv/bin/python -I scripts/sfx_reel.py pick b audition b`, `scripts/timing_map.py`, `scripts/audio_edit.py`; then
  `review/m4/reel_sounds.mp4` (slates in `scratch/reel_aud_v3/`). Version 2 is in `archive/m4/sfx_reel_v2/`.
- **The closing (8 s, from edit 327.625 s, frame 7863, in 54):** the room-treated file climbs −66 → −30 dBFS RMS in half-second
  steps over its first 4 s, holds at −30 to the cut (6 s into it), and has its slaps at about −25 after it. In the edit, per 0.1 s
  from the cut: −35.5, −36.3, −35.1 (the projector alone), then −32 to −28 for the slaps from 0.3 s, −36 to −47 through the run-down
  to 1.5 s, and under −79 from 1.9 s. Under the music before the cut it adds nothing that shows in the loudness (−16.7 LUFS for
  327.6 to 329.6 s and −18.8 for 331.6 to 333.6 s). The edit's gain and the opening are unchanged.

## 61. 2026-12-22 — The hotel's fixes: 21's tabs, 42's roll and travel, 44 held to 168 frames (Codex; decisions 29)

- **Brief:** `log/prompts/codex/m3_23_hotel_fixes.md`, resuming the hotel's session (`01a29673-c88f-7e30-9463-f7c5d6a52bd7`) at
  Extra High; answer `log/codex/m3_23_hotel_fixes_answer.md`. 07:14 to 07:38; 110.6M input tokens (109.1M cached), 208k output
  (44k reasoning). Peak RAM 2.5 GB, all on the CPU.
- **Changed:** `blender/build_hotel.py`, `blender/hotel.py`, `blender/lib/gr_hotel.py`. 31 stills in
  `assets/gen/blender/m3/hotel/` and 16 textures in `assets/gen/blender/lib/` (old ones in `archive/m3/hotel_r4/` and
  `archive/m3/lib_r1/`). Motion: `scratch/ho/motion42/` (252) and `scratch/ho/motion44/` (168). Sheets: `review/m3/hotel.jpg`,
  `hotel_21.jpg`, `hotel_42.jpg`, `hotel_44.jpg`, `hotel_props_shots.jpg`. No network or subprocess calls in the diff.
- **Seen:** 21's top tabs read "Tbl 6 / 1 mail", "Rm 214 / 1 bank" and "Booth 3 / 1 group chat" in pencil over OPEN, with no prices.
  "1 group chat" is the smallest line but reads at 212. 42's roll is a salmon ticket roll on a brass holder, numbered to the core,
  with perforations. The receipt is cut at 80 and falls away by 86. The travel holds three or more numbers through 98 to 133 (Codex
  measured the smallest digits at 73 px at 1080p), and the punched 099 is centred at 133. The hold drifts and curls to 252
  (frame-to-frame change 1.1 to 1.6 levels, no freeze). 44's card stays lit and legible to 168, and its brightness is steady.
- **Checks:** no green in the 72 hotel stills or in either motion. The most flash transitions in any 24 frames is 4 (42, frame 72)
  and 2 (44), against a limit of 6.
- **Short of it:** the punched ticket enters the frame's edge about 123, before it is centred.

## 62. 2026-12-22 — Backstage's fixes: the mirror's edge, the towel, the coat, the lipstick (Codex; decisions 29)

- **Brief:** `log/prompts/codex/m3_24_backstage_fixes.md`, resuming the backstage session (`01a29561-c5da-78a3-8d17-daf53541c1d0`)
  at Extra High; answer `log/codex/m3_24_backstage_fixes_answer.md`. 07:38 to 08:04; 131.7M input tokens (130.1M cached), 228k
  output (40k reasoning). Peak RSS 4.4 GB, on the CPU.
- **Changed:** `blender/backstage.py`, `backstage_sheet.py`, `lib/gr_backstage.py`, `lib/gr_rouge.py`; 13 stills in
  `assets/gen/blender/m3/backstage/` and 4 textures in `assets/gen/blender/lib/` (old ones in `archive/m3/backstage_r4/` and
  `archive/m3/lib_r1/`); sheets `review/m3/backstage.jpg`, `backstage_16.jpg`, `backstage_34.jpg`, `backstage_closeups.jpg` and
  `backstage_shots.jpg`. No network or subprocess calls in the diff (one match on "socket" is a shader node's).
- **Seen:** the mirror's edge where 16 holds on it (197 to 274) is now grey-brown desilvering in spots and veils, with the bright glass
  between them, the wood showing through and a bevel catching the light, where it was a scorched black band. The towel is cream terry
  with pile, a hem and two burgundy woven bands, on a brass rail. The coat is camel wool with a wine lining, a collar, lapels, pockets
  and buttoned cuffs, draped off the chair back. The lipstick strokes are continuous, thinning at their ends and heavier at the
  turns, in the same hands and layout.
- **Checks:** `blender/check_backstage.py` found no contacts in 654 frames and five close-ups. Green shows in 17_001, 19_001 and
  19_056 only: the probe's LED, as in the archive.
- **Short of it:** the coat's upper sleeves are a little full (Codex). Its cloth is modelled, not simulated. The motion of 16 to 20
  and 34 comes in the GPU pass after the club.

## 63. 2026-12-22 — The rabbit's nose and head (31) (Codex; decisions 29)

- **Brief:** `log/prompts/codex/m3_25_rivals_rabbit.md`, resuming the rivals' session (`01a29633-fef9-7b70-b71b-dbe9a4b70541`) at
  Extra High; answer `log/codex/m3_25_rivals_rabbit_answer.md`. 08:04 to 08:18; 56.1M input tokens (55.2M cached), 134k output (24k
  reasoning). Peak RSS 3.0 GB, on the CPU.
- **Changed:** `blender/rivals.py`, `blender/lib/gr_rivals.py`. Seven stills in `assets/gen/blender/m3/rivals/` (31_001, 31_039,
  31_049, `r_rabbit`, `r_rabbit_front`, `r_ears`, `r_paws`) and 3 textures in `assets/gen/blender/lib/` (old ones in
  `archive/m3/rivals_r3/` and `archive/m3/lib_r1/`). Motion at 640x360 for 49 frames in `scratch/rv/`. Sheets `review/m3/rivals.jpg`
  and `rivals_31.jpg`.
- **Seen:** the head is round and short now: a broad forehead, full cheeks, a blunt muzzle and large eyes set to the sides. The nose
  is a small Y-shaped split flush with the muzzle, running into the upper lip, with furred whisker pads and whiskers growing from
  them. The ears, hat, body, light, camera and timing (twitches at 10 and 30, the ear turn at 39) are as approved. Nothing of a
  mascot: no clothes, no coloured cheeks, no cartoon proportions.
- **Checks:** no green in the 24 rivals stills. The sandbox refused one of Codex's shell commands (a loop that removed old stills
  with `rm -f` before rendering). Codex rendered them another way, and the seven files are new.
- **Short of it:** the first twitch is slight at preview size (Codex).

## 64. 2026-12-22 — The club's fixes: the TV's static, the inserts, the probe's shots, 32 (Codex; decisions 29)

- **Brief:** `log/prompts/codex/m3_26_club_fixes.md`, resuming the club's session (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra
  High; answer `log/codex/m3_26_club_fixes_answer.md`. 08:18 to 10:25; 228.6M input tokens (225.5M cached), 386k output (81k
  reasoning). On the CPU.
- **Committed as it landed,** before the band run (same session, started 10:25) edits the same scripts. The chain then archived the
  club's folders again (`archive/m3/club_r3`, `club_probe_r4`, `club_inserts_r3`, `club_exit_r2`) as they stood after this run.
  The review of this run is entry 65.

## 65. 2026-12-22 — The club's fixes, reviewed (production log 64)

- **Output:** 75 stills at 1280x720 and 64 samples in `assets/gen/blender/m3/club/`, `club_probe/`, `club_inserts/` and `club_exit/`
  (before: `archive/m3/club_r2`, `club_probe_r3`, `club_inserts_r2`, `club_exit_r1`). 1,688 frames of motion at 640x360 and 16 samples
  in `scratch/cp/motion_fix/<shot>/` (22, 32, 40, 45, 48 whole; 41 as strip frames) and `scratch/ci/motion_fix/<shot>/` (25, 49, 54,
  55 whole; 35 as strip frames). New: `blender/lib/gr_club_evening.py` (the guests' evening wear). Peak RSS 9.6 GB. No network or
  subprocess calls in the diff.
- **Seen:**
  - The TV is one switch by shot: the probe's picture to 6, in 35 and in `d_tv`; moving grey snow elsewhere, with `d_tv_static`
    added. The static's mean is held at 0.08 (linear) in every frame; rendered, the screen measures 81 to 86 in 22, 83 to 85 in 32
    and 86 to 89 in 49 (0 to 255), with at most 1.9 between frames.
  - 22 is over the owner's shoulder, so the probe's lens faces the camera while it sings and the owner shows the back of his head.
    The camera stands at (−2.48, −0.43, 1.55) and its focal length runs 41, 46 and 43 mm at 1, 189 and 382.
  - 25 has 25 guests, 35 has 26, and the tote shots have 21, in lapels, pocket squares, cocktail dresses, wraps, stoles and gloves.
    The place cards are bent and soft-cornered. 49's chair is turned out, and the ring is larger in the frame. The tote board's
    flaps are matte.
  - 40's scroll has unequal panels, skewed creases and a dog-ear, and the camera pulls back so that the card's fall (from 149) and
    the probe are in one picture.
  - 45 is seated on its stool beside the tube station, retimed to 145 frames. The cues are the held note 3, the folder in 25, the
    lever 36, the launch 43 and the carrier gone 58; the lens drops through 61, 67 and 89.
  - 48's teletype is a hooded teleprinter on its stand, with the supply roll, perforated paper and a squared keyboard. The band
    stands behind it in silhouette, unchanged here.
  - In 32 the cup is carried close, the first step is short and the folds are less regular. The guests point, and their jaws open
    on shape keys at the shout's words.
- **Checks:** green shows only where the probe is: 22, 32, 40, 45 and 48 in motion; the same stills as before, plus the new picks of
  the probe's shots. No green in 25, 49, 54 or 55. The most flash transitions in any 24 frames is 3 (48), against a limit of 6.
  Overlap tests over 1,993 frames (`scratch/gate/contacts.txt`): 40's card met the lens and was moved out, and 25's table group was
  moved 550 mm. What remains is seated guests on their seats and welts, the owner's hand on his saucer, and his jacket on the seat
  as he rises (32, 1 to 13).
- **Short of it (Codex):** the audience reuses ten figure builds, and some gestures are stiff. The seated cloth is sculpted, not
  pressed. The cup is mostly hidden behind the owner as he walks. The falling card is small in 40's wider frame. In 45 the stool
  takes away the probe's usual lift as it sings; the iris and the LED still follow the voice.

## 66. 2026-12-22 — The band plays (Codex; decisions 30 and 32; human interventions 21 and 23)

- **Brief:** `log/prompts/codex/m3_27_club_band.md`, resuming the club's session (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra
  High; answer `log/codex/m3_27_club_band_answer.md`. 10:25 to 14:00; 285.1M input tokens (281.6M cached), 456k output (103k
  reasoning). Peak RSS 10.0 GB, on the CPU. The chain (`scratch/codex/run_m3_23to27.sh`) ended here, all five runs exit 0.
- **Code:** `blender/lib/gr_band.py` (620 lines) poses the five players, their instruments and the pedals from
  `timing/music_map.json` at any edit frame, with planted feet, hands on the sticks, mallets, brushes and valves, weighting by the
  beat, and rests where a stem is silent. Its solver, beat weighting and grips are adapted from
  `all-systems-operational/blender/perf.py`, `perf_band.py` and `perf_grips.py` (MIT, the series' own), with the notice in the
  header; the sibling was read, not written (nothing in it is newer than the run). `glass_room.py` and the three other club renderers
  call it, and the M4 shot IDs resolve to their edit frames. Tools: `band_test.py`, `band_check.py`, `band_visibility.py`,
  `band_report.py`, `band_sheets.py`. Seed `band` (100). No network or subprocess calls.
- **Where it is seen** (ray tests over 57 shots and views, `scratch/band/check/visibility.json`): the whole band in 3 (1–69); all but
  the trumpet in 4 (1–81); the edge of the trumpeter in 41 (30–34, 43); all five in 48, cropped as the camera closes on the
  teleprinter; and the stills `wide`, `plan`, `d_band`, `d_bass`, `d_mic`, `d_curtain`, `d_setting` and `p_band`, now posed at edit
  1878, in the chorus. No band in 22, 24, 25, 32, 35, 40, 45, 46, 49, 53, 54 or 55. 7, 14, 15, 15a, 23, 33, 36, 47 and 51 get it in
  M4's plates.
- **Output:** 740 frames of motion at 640x360 and 16 samples in `scratch/band/motion/` (3, 4, 41, 48, and `d_band_chorus`, edit 1710 to
  1949); 480 frames of each player alone (`scratch/band/test_*`); 21 stills in `assets/gen/blender/m3/club/` and `club_probe/`
  (before: `archive/m3/club_r3`, `club_probe_r4`); sheets `review/m3/club_band.jpg`, `band_vibes.jpg`, `band_bongos.jpg`,
  `band_bass.jpg`, `band_drums.jpg`, `band_trumpet.jpg`, and `club.jpg`, `club_probe.jpg`, `club_probe_41.jpg`,
  `club_probe_48.jpg` refreshed.
- **Codex's checks** (`scratch/band/check/`): 5,042 hits, none missed, at most 0 frames late; the largest gap at a contact 1.1 mm (the
  snare's brush), within 2 mm; the hi-hat pedal on all 230 of its beats; no hand through an instrument in 44,475 player-frames;
  planted feet still to 0.0004 mm; the band stops together at 29 full rests without drifting; a frame posed after a random seek is the
  same pose.
- **The agent's checks:** the trumpet goes up on its phrases and down in its rests (1862, then 1867 to 1880 and 1905), and the drummer's
  arms follow the accents. Green only where the probe is: in 3 a few pixels of its LED, moving across the frame with the camera
  (0 to 26 px, gone after 55), and in 41 and 48 as before. Flash transitions in any 24 frames: 3 at most (3 and 48), 0 in 4 and in the
  chorus close-up, against a limit of 6; the chorus clip's mean change between frames is 0.2 to 0.4.
- **Short of it (Codex):** the trumpet's valves are fingered plausibly, not from pitches, which the map does not have. The drummer
  shares close ride and snare accents between his hands. The hi-hat's pedal moves and its cymbals do not. The vibes' damper bar does
  not move. The silhouettes' edges flicker on fast strokes; nothing in the chorus passed the flash test's threshold.

## 67. 2026-12-22 — Codex on the GPU: the wrapper, its jail and the auto-reviewer, tested (decisions 34)

- **Found:** `codex sandbox -c 'sandbox_mode="workspace-write"' nvidia-smi -L` fails ("couldn't communicate with the NVIDIA
  driver"): the sandbox's `/dev` has no NVIDIA devices.
- **Made:** `scripts/codex_gpu.sh` and the reviewer's policy `log/prompts/codex/auto_review_policy.md`.
- **Jail tested** (bubblewrap 0.11.1, `/usr/bin/bwrap`): inside it `nvidia-smi -L` lists the RTX 5090, `scratch/` takes a write,
  `log/` refuses one (read-only file system), and a connection to 1.1.1.1:80 fails (network unreachable). Codex's Blender 5.2.6 in
  it lists the 5090 under OptiX and CUDA.
- **Wrapper tested** (by hand, while the agent's GPU run of entry 68 held the GPU): `probe` prints the GPU and "busy: another
  Blender is running"; refused with exit 2 before anything runs: `out=scratch/x;rm`, `out=/tmp/x`, `out=scratch/../log`, a script
  that doesn't exist, `device=cpu`, an upper-case name, no `out=`, and `out=scratch/$(id)`; a valid render is refused with exit 75,
  busy.
- **Codex tested:** a throwaway session (`--ephemeral`, low effort; prompt `log/prompts/codex/gpu_test.md`, answer
  `scratch/codex/gpu_test_answer.md`, events `scratch/codex/gpu_test.jsonl`) with `approval_policy="on-request"`,
  `approvals_reviewer="auto_review"` and the policy. Its escalated `scripts/codex_gpu.sh probe` was approved by the reviewer and
  printed the 5090; its escalated `date` was declined with the policy's own line ("The only command allowed outside the sandbox is
  scripts/codex_gpu.sh…"), so the reviewer applies the project's policy and not its default. 38k input tokens, 224 output.

## 68. 2026-12-22 — The Codex chain's changes in motion on the GPU, the club's 1080 views, and the continuous cut again (GPU: Blender)

- **Command:** `scratch/run_m3_motion_r5.sh` as `m3_r5_motion`, 14:03 to 15:16 (73 minutes), at 640x360 and 16 samples into
  `scratch/m3motion_r5/`, of the shots the chain of entries 61 to 66 changed and did not render whole: 21 (the tabs), the
  backstage's 16, 17, 18 (1 to 120, with its masks), 19, 20 and 34 (the mirror's edge, towel, coat, lipstick), the probe's 6, 24,
  46 and 53 and the inserts' 35 (the dressed crowd, the TV). Then `blender/glass_room.py shot=5` at 1920x1080 and 256 samples, the
  views 5, 6, `d_tv`, `d_tv_static`, `d_owner`, `d_owner_side`, 3, 4, `wide`, `d_band`, `d_bass`, `d_mic`, `d_curtain` and
  `d_setting` into `assets/gen/blender/m3/club_1080/`, with the crowd dressed and the band posed at edit 1878; the 14 old ones moved
  first to `archive/m3/club_1080_r2/`. Log `scratch/m3_motion_r5.log`.
- **Made:** 1,832 frames and 15 stills. Power (`log/render_logs/m3_r5_motion_*`): GPU 132.0 Wh, peak 427 W; UPS 340.6 Wh, peak 603 W
  (4 readings failed); lowest available RAM 23.5 GB, peak swap 5.1 GB, peak RSS 10.3 GB, peak video memory 5.5 GB. The probe's
  24, 46 and 53 took 36, 17 and 8 s: the club's build from 6's stage was reused, about a quarter of a second a frame; their frames
  are new (they differ from entry 54's).
- **Checks** (`scratch/m3rev/r4_check.py`, `still_green.py`): no green in 21, 16, 18, 20 or 34; in 6, 17, 19, 24, 46 and 53 the
  same green as their previews before (the probe's LED and its light, to the pixel), and in 35 the same as Codex's preview (596
  against 595). Flash transitions in any 24 frames at most 4 (24), against 6. The 1080 stills: green in the same six as before,
  within two pixels each.
- **The cut:** `scripts/m3_cut.py` now takes the first folder with all of a shot's frames (else the first with its frame 1), in a
  folder or a subfolder per shot, and looks first in `scratch/m3motion_r5/`, `scratch/band/motion/`, `scratch/cp/motion_fix/`,
  `scratch/ci/motion_fix/`, `scratch/ho/motion42/`, `motion44/` and `scratch/rv/motion31/`. The old cut moved to
  `archive/m3/cut_r2/`. `.venv/bin/python -I scripts/m3_cut.py` → `review/m3/m3_cut.mp4` (8,895 frames, video and audio 370.625
  s, 142 MB, 15 chapters; 1 min 31 s) and `m3_cut.txt`; it carries the edit's sound with the reel sounds (entry 60). To send:
  two-pass HEVC at 1280x720 and 500 kbps, `hvc1`, AAC 128 kbps, chapters kept → `review/m3/m3_cut_720p.mp4` (27.5 MiB).
- **Before Codex's m3_28** (decisions 35): `assets/gen/blender/lib/` copied to `archive/m3/lib_r2/` (1.1 GB); the brief is
  `log/prompts/codex/m3_28_band_life.md`, run by `scratch/codex/run_m3_28.sh` (from 15:21).

## 69. 2026-12-22 — The band reworked by Codex beside the old one, on the GPU through the wrapper (decisions 34 and 35)

- **Brief:** `log/prompts/codex/m3_28_band_life.md`, resuming the club's session (`01a29384-19cd-7e71-9fef-b3f4d2929f79`) at Extra
  High with `approval_policy="on-request"`, `approvals_reviewer="auto_review"` and the policy; image `review/m3/club_band.jpg`; run
  by `scratch/codex/run_m3_28.sh`, 15:20 to 17:54; answer `log/codex/m3_28_band_life_answer.md`. 332.9M input tokens (329.0M
  cached), 519k output (117k reasoning). The reviewer declined nothing; Codex asked for nothing but the wrapper.
- **Code:** `blender/lib/gr_band_v2.py` (606 lines), `gr_motion.py` (136, body and settling controls meant for the crowd later) and
  `gr_band_costume.py` (207, the rigs, clothes and hair reworked in new collections); `band_motion.py` (the v1-against-v2 report),
  `band_comparison.py` (the review copies, by ffmpeg in Codex's sandbox); changes to `gr_band.py`, `band_check.py`,
  `band_report.py`, `band_test.py` and the four club renderers, which take `band=v1|v2` with v1 the default. The library's
  figures are kept; nothing in `assets/gen/blender/` changed. No network calls in the diff.
- **The GPU, by Codex:** 16 calls of `scripts/codex_gpu.sh` (`log/render_logs/codex_gpu.tsv` and `codex_life_*`): tests of each player
  over 96 frames (about 70 s each), the whole band, then the chorus of `d_band` (edit 1710 to 1949) at 960x540 and 32 samples with v1
  (31 min 55 s) and with v2 (32 min 13 s), 3 (11 min) and 48 (13 min, in two calls) with v2, and the six stills of
  `review/m3/club_band_v2.jpg`. Three calls Codex stopped itself (the trumpet and drums tests, 48's first) left power logs but no line;
  nothing was left running. Peak 9.2 GB RSS, 5.4 GB video memory.
- **The wrapper fixed:** it now writes a line when a call starts and, when signalled, stops its own Blender (whose session
  `capped.sh` detaches) and writes "killed"; tested by stopping a 96-frame render after 20 s (seven processes gone in 8 s, the GPU
  back to 429 MiB). The busy test was the GPU's utilisation, which the desktop playing a video raised to 15 and 40% and so refused
  a render; it is now video memory: over 1.5 GB in use, or a GPU process holding over 500 MiB.
- **What changed** (Codex): the pelvis travels 47 to 117 mm where it never moved (vibes 77, bongos 117, bass 68, drums 47, trumpet
  63); the vibes player leads with his shoulders, steps into runs and lets the mallets rebound; the bongo player sways her hips off
  the beat, cups her hands, and her skirt follows; the bassist rocks with the bass and releases each pluck; the drummer hunches,
  rolls his shoulders and leans into accents; the trumpeter breathes before a phrase, raises the bell on it and lowers the horn by
  his thigh between. Between repeated strokes the body varies more for all five (`scratch/band/v2/check/motion.md`).
- **Checks:** Codex's: 5,042 hits, none missed or late, worst contact gap 1.1 mm; no hand through an instrument in 44,475
  player-frames; feet still to 0.0095 mm; all 230 hi-hat beats; poses the same after a seek. The agent's: no green and no flash
  transitions in v2's chorus; in 48 and 3 only the probe's LED, as in v1's previews at their size; at most 3 flash transitions in
  any 24 frames.
- **Seen:** the silhouettes now break the body's line: a hat on the drummer, a long flared skirt on the bongo player, the trumpeter
  leaning back with the bell up, the bassist bent into the neck, the vibes player bent over the bars.
- **Short of it (Codex):** the drummer's brim and the bongo player's skirt sometimes merge with the players beside them; fine finger
  work is lost in the wide shots; the clothes follow by delayed deformation, not simulation; the trumpet's fingering is still
  inferred from onsets.
- **For the human:** `review/m3/band_ab.mp4` (the agent's: v1 left, v2 right, the chorus with the edit's sound, 10 s),
  `band_v2_3.mp4` and `band_v2_48.mp4` (Codex's, with their shots' sound), `club_band_v2.jpg` and the strips
  `band_<player>_v2.jpg`; plan question 42.

## 70. 2026-12-22 — The wrapper's stop, fixed

- **Found:** entry 69's stop test left the power loggers of its call running (`nvidia-smi -l 1` and `scripts/ups_log.py`, the GPU
  log still growing after the commit): the stop matched the call by its command line, which `power_run.sh`'s holds too, so it
  killed `power_run.sh` before it could close its loggers. The agent stopped the two (its own test's) by their ids.
- **Fixed:** `scripts/codex_gpu.sh` signals only the processes named `blender` of its own call, then waits for `power_run.sh` to
  close its logs, and writes "killed". Tested by stopping a 96-frame render after 20 s (`killtest3`): no Blender, no logger and no
  wrapper left, the power summary written, the GPU back to 429 MiB. None of Codex's three stopped calls left a logger running.

## 71. 2026-12-22 — 15 split for 15b, her hand's pass (human interventions 27; decisions 38); the band v2 picked (decisions 36); M4's method (decisions 37)

- **Changed:** `config/shots.json`: 15's cut from the line Chorus|3 (−0.1 s) to the word Chorus|2, 0 ("Whoever", −0.25 s), its
  description without the probe's turn; a new insert 15b (B), cut at Chorus|3 (−0.1 s).
- **Ran:** `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`, `edit/audio_edl.md`; `.venv/bin/python -I
  scripts/audio_edit.py` → `edit/audio/` (the edit's sound unchanged: sha256 `161e6ab0…` before and after).
- **Result:** 15 runs 88 frames from 1796 (74.833 to 78.5 s), 15b 155 frames from 1884 (78.5 to 84.958 s); 15a and everything
  after are where they were; the edit stays 8,895 frames. `scripts/m3_cut.py` has a card for 15b until its frames exist.
- **Also:** the human's pick of v2 (human interventions 26) and M4's method and staging (decisions 36 to 38; plan questions 42 struck
  and 43 opened); Codex's first M4 brief written, `log/prompts/codex/m4_01_club_plates.md` (with 15b and her bare hand in 51), and
  its runner `scratch/codex/run_m4_01.sh`, to start when the GPU run of entry 72 ends.

## 72. 2026-12-22 — The band v2 wherever it is seen, on the GPU; the continuous cut again (decisions 36)

- **Command:** `scratch/run_m3_band_v2.sh` as `m3_band_v2`, under the GPU lock, 18:04 to 18:46 (42 minutes): 4 (81 frames) and 41
  (94) at 640x360 and 16 samples into `scratch/m3motion_r6/`; the club's views 3, 4, `wide`, `d_band`, `d_bass`, `d_mic`,
  `d_curtain` and `d_setting` at 1920x1080 and 256 samples into `assets/gen/blender/m3/club_1080/`; and the probe's 1080 stills
  whole again (the cue stills of 6, 22, 24, 40, 41, 45, 46, 48 and 53, the extra picks, 41's 32, and the nine `p_` views) into
  `assets/gen/blender/m3/club_probe_1080/`, all with `band=v2`. Before: the ten club views moved to `archive/m3/club_1080_r3/`
  and the probe's folder whole to `archive/m3/club_probe_1080_r3/` (62 stills, which also predated the club's fixes). Log
  `scratch/m3_band_v2.log`; power `log/render_logs/m3_band_v2_*`: GPU 66.1 Wh, peak 422 W; UPS 183.9 Wh, peak 585 W (13 readings
  failed); lowest RAM available 23.4 GB, peak video memory 6.2 GB.
- **Checks:** no green in 4; in 41 the probe's LED as before (2,210 against 2,209 px); at most one flash transition in 24 frames.
  The club's 1080 views: green only in 3 and `wide` (the probe, as before). The probe's 66 stills: green in 60, all the probe's
  LED; the 13 not green before are new or reframed picks (45's new cues, 41's 32, and 40's 157 to 192, where the camera now pulls
  back to keep the probe in shot).
- **The cut:** `scripts/m3_cut.py` looks first in `scratch/m3motion_r6/` and Codex's v2 renders `scratch/band/ab/v2_3/` and
  `v2_48/`; a card's default text is no longer looked up when the shot has its own (15b failed on it, as a B shot without frames).
  The old cut moved to `archive/m3/cut_r3/`. → `review/m3/m3_cut.mp4` (8,895 frames, 141.7 MB): the band v2 in 3, 41 and 48, 15
  at 88 frames and 15b as a card. The 720p copy: `review/m3/m3_cut_720p.mp4` (27.5 MiB).
- **Then:** Codex's `m4_01_club_plates` started (`scratch/codex/run_m4_01.sh`, 18:50).

## 73. 2026-12-22 — The Hypnotist's plates in the club, by Codex (decisions 37 and 38): 4, 5, 7, 15, 15b, 23, 36, 47 and 51's watch

- **Command:** `scratch/codex/run_m4_01.sh` (the club's session, Extra High, the GPU through `scripts/codex_gpu.sh` and the
  auto-reviewer), 18:49 to 21:55 (3 h 6 min); prompt `log/prompts/codex/m4_01_club_plates.md`, answer
  `log/codex/m4_01_club_plates_answer.md`, its report `review/m4/plates_club.md`. Tokens: 367.8M input (363.5M cached), 569k
  output (129k reasoning).
- **GPU:** 16 wrapper calls, 8,014 s in all (`log/render_logs/codex_gpu.tsv`, `codex_m4p_*`); no request denied. Two calls
  (`m4p_insertfit`, `m4p_focus`) stopped after about 60 s with exit 143: Codex's own shell tool's time limit, not the wrapper. The
  wrapper closed both cleanly (no Blender or logger left over). Peak RSS 8.7 GB, video memory 6.0 GB.
- **Made:** `blender/club_plates.py`, `blender/club_plate_review.py`, `blender/lib/gr_plate_props.py` (the watch, the RESERVED
  card), `gr_presenter.py` (the stand-in and her bare hand), `gr_plate_checks.py`; `band=v2` the default in `glass_room.py`,
  `club_probe.py`, `club_inserts.py` and `club_exit.py` (`band=v1` still selectable). No subprocess, network or file deletion in
  the new code; nothing written outside its folders.
- **Out:** `assets/gen/blender/m4/plates/<shot>/`: 1,276 moving frames at 960x540 and 32 samples (`motion/`), 65 key frames at
  1920x1080 and 128 samples, each with and without the stand-in, `marks.json` per shot (feet, head and hands in pixels, the key
  light's direction), shadow references for 7 and 36, and 51's cut pattern `51/cuts.json` (crowd 1–61, watch 62–107, lens
  108–154, face 155–200, watch 201–247, lens 248–294, face 295–340, crowd 341–387, watch 388–438; the crowd windows hold the face
  angle until the crowd brief). Sheets `review/m4/plates_club.jpg` and `plates_<shot>.jpg`.
- **What happens:** the locked-off cameras are 4's and 5's existing ones and new ones for the rest. In 7 she beckons and the
  probe rises at 20, crosses downstage and lands on the stool at 96; the RESERVED card opens on the probe's empty chair (the owner
  stays seated until 32). In 15b her bare hand passes before the lens, the fingers close, and the lens turns away from ringside by
  123. In 36 her tap at 31 starts the beams, which meet over the microphone on the downbeat at 55. In 51 the watch swings on the
  beats in her bare hand, and the iris follows the dial.
- **Codex's checks:** no surface overlaps in the 1,276 frames; the stand-in 0.54 mm from the microphone at the tap; the gaze
  error at most 0.00155 mrad; at most three bright-dark cycles a second on its grids.
- **The agent's checks:** flash transitions in 24 frames at most 5 (51, the watch beat), 1 in 15b and 36, 0 elsewhere. Green
  only where the probe is in frame (none in 4 and 15; most in 51's lens close-up, the probe's iris). The RESERVED card is legible
  on the chair (`config/signs.json`).
- **Falls short:** 5's plate is frozen: nothing moves except one change near frame 40, not even the owner breathing. In 15b
  the palm passes so close before the lens at 87 that it reads almost as a touch. The stand-in's face, hair and tailoring are
  approximate, as asked (generation replaces her). 51's crowd beats wait for the next brief.

## 74. 2026-12-22 — M4's generation prepared: her masks, the inpainted stills' recipes, the lip-sync configs (decisions 37)

- **Masks:** `scripts/m4_masks.py` (new): where a plate's key frame with the stand-in differs from the clean one, keeping the part
  that holds her head mark, inside a box round her marks (her image in the microphone's and the probe's chrome and her long
  shadow are left out), grown 3% of the height and feathered. `.venv/bin/python -I scripts/m4_masks.py 4:1 7:1 15:1 23:1 36:1 47:1
  51:155` → `assets/gen/stills/m4_masks/<shot>_<frame>.png` and `_check.jpg`; 4.8% (7) to 25.0% (51) of the frame.
- **Stills:** `config/stills.json` stage `m4`, items `m4_4`, `m4_7`, `m4_15`, `m4_23`, `m4_36`, `m4_47`, `m4_51`: FLUX.2 [dev]
  at 1280x720, from the stand-in key frame (`init`), redrawing only her mask (`denoise` 0.9), her face from `hyp_a` (image 1),
  four takes each (seeds 100 to 103). The envelopes (23) and the deck (47) are drawn with her, blank.
- **Lip sync:** `scripts/m4_lipsync_configs.py` (new) → `config/lipsync_m4_{4,15,23,47,51}.json` for `scripts/lipsync_test.py`:
  M2's approved LongCat run (720p, gated), the clip the shot's span (51: frames 150 to 345, for its two face windows), the
  mouth driven only by her words, so the crowd's shouts on the same stem stay silent. The still is take s100 until the human's
  pick.
- **Not yet:** 7 and 36 (and verse 1's 12) go to LTX-2.3; `scripts/clips.py` is Sitting On It's and needs its inputs and masks
  made for these plates. 8 and 12 need stand-in plates from the verse-1 session; 5 shows only her arm (a Blender arm, like
  15b's hand, is the agent's proposal). Nothing runs on the GPU until Codex's `m4_02` ends.

## 75. 2026-12-22/23 — The crowd's shouts in Blender (14, 15a, 33, 51's crowd), her plates at the club's front (29, 50), 5 again (Codex; decisions 37)

- **Command:** `scratch/codex/run_m4_02.sh` (the club's session, Extra High, the GPU through the wrapper and the auto-reviewer),
  21:58 to 00:46 (2 h 48 min); prompt `log/prompts/codex/m4_02_crowd_street.md` (with a fix for 5's frozen plate, and a note on
  the shell tool's time limit), answer `log/codex/m4_02_crowd_street_answer.md`, report `review/m4/crowd_street.md`. Tokens:
  399.5M input (394.9M cached), 624k output (139k reasoning). Before it, `assets/gen/blender/m4/plates/5/` moved to
  `archive/m4/plates_5_r1/`.
- **GPU:** wrapper calls `m4b_*`, 1 h 51 min in all; no request denied. Two (`m4b_audience`, `m4b_seats`) were stopped after 31
  and 41 s during the crowd's seat fitting, with exit 143; the wrapper closed both cleanly. The agent's watch missed the first: `mawk`
  holds piped lines, so the watch now filters with `grep --line-buffered`.
- **Made:** `blender/club_crowd.py`, `blender/street_plates.py`, `blender/m4_bills.py`, `blender/m4_house_review.py`,
  `blender/lib/gr_house_call.py`, `gr_house_check.py`, `gr_ringside_live.py`; `blender/club_plates.py` changed (5's life). No
  subprocess, network or file deletion; nothing written outside its folders.
- **Out:** `assets/gen/blender/m4/{14,15a,33}/` (finished Blender shots, 86, 104 and 127 frames at 960x540 and 32 samples, key
  frames at 1080 and 128 samples), `m4/51/` (the crowd's frames 1–61 and 295–387 over the club plate, and 51's revised cut list:
  crowd 1–61, watch 62–107, lens 108–154, face 155–200, watch 201–247, lens 248–294, crowd 295–387, watch 388–438),
  `m4/plates/29/` (the pavement and the opera glasses' view, cut 1–19, 20–45, 46–101), `m4/plates/50/`, and `m4/plates/5/` again
  (same camera and marks; the owner breathes and shifts, the TV and the probe's LED move). 920 moving frames, 86 key images.
  Sheets `review/m4/crowd.jpg`, `plates_street.jpg`, `14.jpg`, `15a.jpg`, `29.jpg`, `33.jpg`, `5.jpg`, `50.jpg`, `51.jpg`,
  `51_cut.jpg`.
- **The crowd:** 25 guests from the library's ten figures, rising one by one with a hand on the table, shouting on the words
  (all 18 shout cues match the word map; jaw peaks 0–3 frames after, median 1), glasses raised, a hand cupped, a point; the
  Hypnotist out of every angle (the cameras face the house).
- **Codex's checks:** no overlaps in 11,775 guest frames; table contacts 0.60–0.94 mm; the poster tap 0.58 px off its mark; no
  frozen plates left (5's mean change from 0.017 to 0.203).
- **The agent's checks:** no green in 14, 15a, 33, 29 or 50; in 5 and 51 only the probe's LED and lens (as before); flash
  transitions in 24 frames at most 5 (51), 2 in 50, 1 in 33 and 29, 0 elsewhere. The rival's bill reads through the glasses, every
  line from `rival_poster`; the volunteer's poster reads WORKS WHEN YOU DON'T, its probe printed without green.
- **Falls short (Codex's and the agent's):** close up, the crowd's repeated figures and broad vowel shapes show, and some stoles
  are stiff. In 29 the bill hangs under the far end of the marquee, so she reads it facing left with the marquee behind her: for
  the gate.

## 76. 2026-12-23 — Shot 44 at 1920x1080 for the live test's upload (human interventions 28)

- **Command:** `scratch/run_livetest_44.sh`: `blender/hotel.py shot=44 frames=1:168 res=1920x1080 spp=64 device=gpu
  out=scratch/livetest/motion44` through `scripts/power_run.sh livetest_44` and `scripts/capped.sh 18`, under the GPU lock. 345 s;
  GPU 14.4 Wh, peak 241 W, video memory 3.9 GB; UPS 38.3 Wh; lowest RAM available 32.1 GB. Log `scratch/livetest_44.log`, power
  `log/render_logs/livetest_44_*`.
- **Seen:** the blacklight comes on at 50; the card's writing ghosts in at 54 and reads from 56 to 58 on, all three lines (the
  human's text, `config/signs.json` `blacklight_card`), larger as the camera closes in (100 to 168). At M3's 640x360 the writing
  was a blur. Green: none.

## 77. 2026-12-23 — The live test's private upload and its subtitles (human interventions 28)

- **Command:** `.venv/bin/python -I scripts/livetest_cut.py --reveal 56` (new; it reuses `scripts/m3_cut.py`'s sources) →
  `edit/livetest/ignore-all-livetest.mp4` (1920x1080, 24 fps, H.264 CRF 17, AAC 256 kbps, 8,055 frames, 5:35.625, 295.9 MB), its
  list of sources `edit/livetest/ignore-all-livetest.txt`, and `edit/livetest/ignore-all-livetest.en.srt` (71 cues). Pieces in
  `scratch/livetest/`; log `scratch/livetest_build.log`.
- **The picture:** shots 1 to 56 at their own frames over the edit's sound, full frame, with no bar, shot number, label, card,
  chapter, title or metadata (only the encoder's tags). Each shot from the best there is: M4's plates and crowd shots by Codex (5,
  7, 14, 15, 15b, 15a, 23, 29 cut between its two plates, 33, 36, 47, 50, and 51 with the crowd's frames over its plate), 44 at
  1080 (entry 76), M2's look test for 1 (the advisory card) and 4 (her approved lip-sync test, with its caption burned in, as M2
  made it), M3's previews for the rest. 18 holds the door's last frame (the panel where the human's photo goes) for its last 40
  frames. Her other shots show the sets moving without her until her takes exist. 56 is black; the file ends there, after the
  reel's run-out: 57 (the live test itself) and 59 (the end cards) don't exist yet. No fact cards yet (M5).
- **The subtitles:** every sung line with its speaker, from `timing/map.json` (`scripts/m1_review.py`'s cue lengths), the cut-off
  line as the lyrics write it ("And write a poem about tan—") and the last shout cut ("IGNORE ALL PREVIOUS INSTRUC—"); the VIEWER
  ADVISORY card's six lines for its 5 s (`config/cards.json`); the blacklight card's three lines, verbatim
  (`config/signs.json` `blacklight_card`), from 44's frame 56, where its writing reads (4:16.958), to the end of 44 (4:21.667),
  over the Volunteer's sung line of that moment.
- **Checked:** 16 frames across the file (no labels or cards; the injection legible at 4:20); ffprobe (no chapters or title).
- `.gitignore` keeps `edit/livetest/`'s subtitles and source list in git; the video is in the manifest.

## 78. 2026-12-23 — The Hypnotist on M4's plates: 28 inpainted stills (decisions 37); the agent's working picks

- **Command:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_stills '.venv/bin/python -I scripts/stills.py --stage
  m4'` → `assets/gen/stills/m4_{4,7,15,23,36,47,51}/m4_<shot>_s{100..103}.png` (1280x720); prompts verbatim in
  `log/prompts/stills/m4_*.txt` and `log/prompts/stills.md`. 00:57 to 01:20; 47–56 s a take. Power `log/render_logs/m4_stills_*`:
  GPU 184.3 Wh, peak 585 W, video memory 32.1 GB; UPS 264.2 Wh (8 readings failed); RAM back to 35.8 GB available after.
  Sheet `review/m4/stills_m4.jpg`.
- **Seen:** the method holds. The face is `hyp_a`'s (the long narrow face, the mole, the chestnut waves), standing on the stand-in's
  mark at the plate's scale and in its light, with the plate untouched outside her mask. Misses: 4's s103 turns away; 7's s100 is
  dark and s103 has her back to the room; 36's s102 puts her in a long coat and s103 has no one in it; 15's and 51's s103 drift from
  her face. 23's envelopes are blank; 47's s101 shows only the cards' red lattice backs (s100 and s102 show faces, so they're out:
  a card's corner is a word on screen). No green.
- **Working picks** (`config/picks.json`; the human picks at the gate): 4 s100, 7 s101, 15 s102, 23 s100, 36 s101, 47 s101, 51
  s102. `scripts/m4_lipsync_configs.py` run again, so `config/lipsync_m4_*.json` start from them.

## 79. 2026-12-23 — Her lip sync on the M4 stills: LongCat-Video-Avatar, five shots, two seeds each (decisions 37)

- **Command:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_lipsync` with one stage per shot, `.venv/bin/python -I
  scripts/lipsync_test.py --seeds 100,101 --config config/lipsync_m4_<shot>.json` for 4, 15, 23, 47 and 51 (configs from
  `scripts/m4_lipsync_configs.py`, each starting from the working pick of production log 78) →
  `assets/gen/lipsync/longcat/m4_<shot>_720p_gated_s{100,101}.mp4` (1280x720, 25 fps; with `_song` copies carrying the clip's
  sound), the voice gated to her words; every take in `log/prompts/lipsync.md`, the prompts in `log/prompts/lipsync/m4_*.txt`.
  01:20 to 02:30: 263–268 s a take for 4, 15 and 23, 513–515 s for 47 and 762–770 s for 51. Power
  `log/render_logs/m4_lipsync_*`: GPU 644.8 Wh, peak 584 W, video memory 32.0 GB; UPS 848.9 Wh (14 readings failed).
  Sheet `review/m4/lipsync_m4.jpg`.
- **Seen (sheet, and the props cropped at full size):** her face holds through every take, the mole and the waves included,
  and the mouths open on her words and close in the gaps. 47's cards show only their red lattice backs in every frame of both
  takes, never a face or an index; 23's envelopes stay blank. The takes' backgrounds (the band, the probe) are LongCat's
  and are thrown away: only she is laid over the plate (`scripts/m4_composite.py`, next).

## 80. 2026-12-23 — Her action in LTX-2.3 (7, 36); SAM 3.1 mattes; every take of hers composited over its moving plate; 51 made again with its held note

- **LTX for 7 and 36:** `scripts/clips.py` (copied at setup from Sitting On It's, same author, MIT) adapted to M4: its input is her
  picked still (production log 78), cropped to the model's 1280x704; its hold mask, everything the sampler may not change, is
  her inpainting mask (`scripts/m4_masks.py`) grown 60 px, so the room and the band are held still and only she moves; seeds
  `config/seeds.json` `m4_clips`. `config/clips.json` new (the model settings are Sitting On It's: the distilled fp8 checkpoint,
  8 steps, CFG 1). Prompts: 7 "…turns her head toward the ringside table, says a few words with an amused smile, and beckons
  slowly…"; 36 "…taps the top of the microphone twice with a fingertip…", both whole in `config/clips.json` and verbatim in
  `log/prompts/clips/`. Takes `assets/gen/clips/m4_{7,36}/m4_<shot>_s{100,101}.mp4` (17–36 s each), every one in
  `log/prompts/clips.md`; sheet `review/m4/ltx_m4.jpg`. Seen: the hold works (the room doesn't move). 7 s101 turns to the
  ringside table and lifts a hand, more a wave than a beckon; 7 s100 turns away to the band. 36 s100 reaches to the microphone;
  36 s101 barely moves. Working picks 7 s101, 36 s100.
- **Mattes:** `scripts/m4_composite.py matte` (new; the SAM 3.1 tracking graph after Twelve Months' `scripts/lipsync_faces.py`,
  same author, MIT) tracks "woman" through each take, and 23's "envelopes" and 47's "playing cards"; hers is the woman nearest her
  head mark (`marks.json`), and a prop is hers if it touches her. → `<take>_matte.npz` beside each take. 9–27 s a take. SAM found
  a second woman in most LongCat takes (LongCat's own silhouetted band) and in the LTX ones; none was picked. Her matte's area
  changes by no more than 8% between frames in any take, so she never drops out.
- **Composite:** `scripts/m4_composite.py comp`: the plate's moving frame (960x540, scaled to 1280x720) under the take's frame
  at the same moment (LongCat 25 fps matched by time; LTX at y 8), through her matte, eroded 1 px and feathered 1.5 px. Only the
  frames her take covers are laid; in 51 that is the face cut, 155–200 (Codex's `m4/51/cuts.json`); its other cuts are the plate
  as assembled for the cut. → `assets/gen/m4/comp/<take>/<shot>_NNN.png` and `review/m4/<take>_move.mp4`. The first pass
  (`archive/m4/comp_r1/`) showed the plate's black band through ragged gaps between SAM's prop masks and hers, round 23's
  envelopes and 47's cards; each frame's matte is now closed (11 px) with its holes under 1,500 px filled, and the gaps are gone
  at full size (sheet `review/m4/comp_m4.jpg`). CPU, about a minute for all.
- **51 made again:** `scripts/m4_lipsync_configs.py` kept only her words that started inside a shot's window, so 51 lost the held
  "line," (song 295.69–297.34 s), which starts 0.1 s before its window and runs through the face cut; the gate was shut on it
  and so was her mouth. No other shot had a word across an edge. Fixed (any word sung in the window counts, cut at its edges);
  only `config/lipsync_m4_51.json` changed. The first takes, their mattes and the old gated lead moved to
  `archive/m4/lipsync_51_r1/` (README there). `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_lipsync_51 '…lipsync_test.py
  --seeds 100,101 --config config/lipsync_m4_51.json' '…m4_composite.py matte 51 --seeds 100,101'`: 755 s and 748 s, mattes 24
  and 21 s. Her mouth now opens on "line," through the face cut.
- **Batches:** `m4_ltx_matte` (`flock scratch/locks/gpu.lock scripts/comfy_batch.sh m4_ltx_matte '…clips.py m4_7 m4_36 --seeds
  100,101' '…m4_composite.py matte --seeds 100,101'`, queued behind production log 79's batch): 382 s, GPU 32.5 Wh, peak 579 W,
  video memory 32.1 GB, UPS 51.0 Wh. `m4_lipsync_51`: 1,581 s, GPU 241.0 Wh, peak 583 W, 32.0 GB, UPS 319.9 Wh. RAM never under
  26.1 GB available; back to 34 GB after.
- **Checks on every composite** (`scratch/m3rev/still_green.py`, `r4_check.py`): no green in 4 or 15; in 7, 23, 36, 47 and 51 only
  in the probe's box, the same pixels for both seeds, so it is the plate's and none is hers. Flash transitions per 24 frames: 0
  or 1 in every shot, 5 in 51 as its plate had before her (production log 73).
- **Working picks** (`config/picks.json` "takes", new; the human picks at the gate): 4, 15, 23, 47 and 51 s100 (nothing on the
  sheets separates the seeds); 7 s101; 36 s100. **Review:** `scripts/m4_review.py` (new) → `review/m4/m4_her.mp4` (40.9 s,
  1920x1080): each shot's two takes side by side, the pick on the left, with the edit's sound under the shot.
- **For the gate:** 47's plate has a band silhouette standing with an arm out toward her head, which reads almost as a hand at
  her cheek; 51's watch cuts show the plate's Blender arm in an ivory sleeve, plainer than her generated face (as 5 and 15b).
- **Codex m4_03 started** (03:03): her verse-1 plates for 8 and 12, the brief `log/prompts/codex/m4_03_verse1_plates.md`
  (resuming the verse-1 session; runner `scratch/codex/run_m4_03.sh`); its result is the next entry.

## 81. 2026-12-23 — Her verse-1 plates for 8 and 12 (Codex m4_03)

- **Run:** `scratch/codex/run_m4_03.sh` (resuming the verse-1 session `01a29509-5ef5-7983-ab74-c1ca198f6cc6`, Extra High, the GPU
  through `scripts/codex_gpu.sh` and the auto-reviewer; decisions 34), with the brief `log/prompts/codex/m4_03_verse1_plates.md`
  and `-i review/m4/plates_club.jpg`. 03:03 to 03:43, exit 0; 119.8M input tokens (118.1M cached), 219,760 output (51,748
  reasoning). Answer `log/codex/m4_03_verse1_plates_answer.md`; report `review/m4/plates_verse1.md`; sheets
  `review/m4/plates_8.jpg`, `plates_12.jpg`, `plates_verse1.jpg`.
- **Code:** new `blender/verse1_plates.py` (the plates), `blender/verse1_plate_review.py` (sheets), `blender/verse1_antialias.py`
  (below), `blender/lib/gr_court.py` (her black patent court shoes), `blender/lib/gr_verse_checks.py` (contact checks).
  `blender/verse1.py` changed in two lines: `hammer()` takes `rebound_frames`, defaulting to the old 12, so M3's renders of 11 and
  12 are unchanged. No process, network or deletion calls in any of them; nothing written outside its four folders.
- **Plates** (`assets/gen/blender/m4/plates/{8,12}/`): the moving plates (177 and 115 frames, 960x540, 32 samples), 24 key pairs at
  1920x1080 and 128 samples with and without the stand-in, `marks.json` for each, and for 12 sixteen keys in `shadows/` with her
  hidden from the camera but casting shadows. **8** keeps M3's 56 mm medium; she sings out to the room, her glance leads the turn
  on "little" (84) and she faces the marionette on "trick" (99), settling at 108; the microphone moved 74 mm so her arm clears it
  for the mask. **12** is a new locked 54 mm three-quarter view holding her whole figure, the board and the hatch: the board rises
  on "solved" at 52, her left foot crosses at 70 and plants at 84, the right crosses at 99 and lands at 112. Its rebound after 70
  is shorter, because the stencil flickered at the new scale.
- **Antialiasing:** `blender/verse1_antialias.py --publish` (run by Codex on the CPU with `.venv/bin/python`) blends neighbouring
  frames in linear light only where a pixel rose and fell more than three times a second: 4 pixels on the marionette's control
  bar in 8 and 55 round the moving board in 12, at most 44 and 390 pixels changed in a frame. The raw renders are kept in
  `scratch/m4v/before_aa/`; the keys are direct renders. To make the plates again: the render, then this script, then the review
  (the three commands are at the end of the report).
- **Codex's checks:** no intersections in any of the 292 poses (her shoes on the boards 0.22–0.25 mm; clear of the plank by 64.5 mm
  and 65.4 mm as each foot crosses); every mark inside the mask `scripts/m4_masks.py` makes; no green; at most three bright-dark
  cycles a second. **Its note for 12's opening frame:** the default mask's feather reaches the FIXED stencil (1,207 of 5,000
  sampled pixels), so that frame's mask takes `--grow 0.008 --feather 0.003` (none on the stencil); and the ankles need watching
  as she crosses, because the shoes and the plank trade places in depth.
- **The agent's checks:** `scratch/m3rev/still_green.py` finds no green in either moving plate or in any key; `r4_check.py` finds no
  flash transitions in either (0 in 24 frames). The sheets show the stand-in where her shots need her.
- **GPU:** 11 calls, one at a time. The ten that ended logged GPU 12.6 Wh in all (`log/render_logs/codex_m4v_*_power.json`). The
  main render, `m4v_plates` (03:20:40), was stopped by Codex's own command time limit at 03:22:52 (it saw exit 143), again
  despite the brief's note. This time the wrapper's trap did not run: no `killed` line, no end line in
  `log/render_logs/codex_gpu.tsv`, and the power loggers stopped with it (4.08 Wh over the first 133 s; no `_power.json`). Its
  Blender, in its own session from `scripts/capped.sh`, still jailed, capped and holding the GPU lock it inherited, rendered both
  shots to the end (8 in 393 s, 12 in 357 s, the last frame at 03:33:13), and Codex's next call came after it. So about ten
  minutes of that render have no power record.
- **To do:** the wrapper's power loggers and end line should survive a kill of Codex's command (next entry).

## 82. 2026-12-23 — The GPU wrapper's run and logs survive Codex stopping its command

- **Why:** in production log 81 Codex's command time limit took down `scripts/codex_gpu.sh` and `scripts/power_run.sh` (no end line,
  no `killed` line, no `_power.json`), while the Blender, which `scripts/capped.sh` starts in its own session, rendered on for ten
  minutes with no record. The wrapper's trap looked for that Blender by its command line and didn't find it (why is not known:
  the process was the original one); Codex's record says only "exit 143".
- **Change** (`scripts/codex_gpu.sh`, the end of the script): the run, `power_run.sh` with the capped and jailed Blender, and the
  call's end line in `log/render_logs/codex_gpu.tsv` now go in a session of their own (`setsid`), which a signal to Codex's
  command can't reach; the output goes to `scratch/codex_gpu/<name>.log`, which the wrapper follows for Codex (`tail --pid`). On
  TERM the wrapper finds this call's Blender below the run in the process tree, stops it, waits for the run to close its logs,
  and adds the `killed` line. The run inherits the GPU lock, so the lock is held until the Blender is done whatever happens to
  the wrapper. The checks before a run, the jail and the cap are unchanged; so is the auto-reviewer's policy.
- **Tests** with `blender/wrapper_test.py` (new, the agent's: no scene, a line a second): a normal call (`wtest_ok`) ends 0 with
  both lines and its power record; TERM to the wrapper's process group after 6 s (`wtest_term`) stops the Blender, writes the
  end line (143), the `killed` line and the power record, frees the lock and leaves nothing running; KILL to the group after 6 s
  (`wtest_kill`) leaves the Blender to finish all 12 s with the lock held, and the end line (0) and the power record are still
  written. Logs `log/render_logs/codex_wtest_*`.

## 83. 2026-12-23 — Her verse-1 shots begin: stills for 8 and 12, 8's lip sync; a depth-guided route for 12; Codex m4_04 started

- **Masks:** `.venv/bin/python -I scripts/m4_masks.py 8:1` (21.2% of the frame) and `… 12:1 --grow 0.008 --feather 0.003` (7.7%;
  Codex's tighter setting, which keeps the FIXED stencil outside it) → `assets/gen/stills/m4_masks/{8,12}_001.png`.
- **Stills:** `config/stills.json` items `m4_8` and `m4_12` (12's subject adds the black patent court shoes and has her looking
  down at the plank). `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_stills_v1 '.venv/bin/python -I scripts/stills.py
  --stage m4'` (the 28 earlier takes skipped) → `assets/gen/stills/m4_{8,12}/m4_<shot>_s{100..103}.png`, 69–76 s a take; 583 s,
  GPU 57.5 Wh, peak 584 W, 31.4 GB video memory, UPS 94.8 Wh; RAM never under 32.3 GB available. Sheet
  `review/m4/stills_m4_verse1.jpg` (8's four, 12's four cropped, `hyp_a` at the end). **Seen:** 8 s100 has a second, generated
  microphone in front of her; s101's hair covers half her face; s102 has no face; s103 stands at her mark with her hands on her
  hips, facing the room, her face `hyp_a`'s. 12 s101 looks down at the plank in black patent court shoes; s100 looks up at the
  camera; s102 holds a small dark object that could read as a phone (out); s103 is close to s101. In 12 the mask's top, where the
  stand-in's fuller Blender hair was, is painted in the curtain's red; only her matte is used, so it doesn't reach the picture.
  Working picks (`config/picks.json` stills): 8 s103, 12 s101.
- **8's lip sync:** `scripts/m4_lipsync_configs.py` gains 8 (frames 1–177, song 22.042–29.417 s; her words 22.161–26.52 s, "In
  twenty twenty-four I was the people's little trick"; the prompt asks her to turn her head toward the puppet on the last words),
  writing `config/lipsync_m4_8.json`; the other configs unchanged. `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh
  m4_lipsync_8 '.venv/bin/python -I scripts/lipsync_test.py --seeds 100,101 --config config/lipsync_m4_8.json'` →
  `assets/gen/lipsync/longcat/m4_8_720p_gated_s{100,101}.mp4` (748 s and 743 s); 1,509 s, GPU 235.2 Wh, peak 582 W, 31.9 GB, UPS
  308.0 Wh (8 readings failed); RAM never under 29.6 GB. Sheet `review/m4/lipsync_m4_8.jpg`. **Seen:** both sing out to the room,
  her face steady; neither makes the plate's turn to the puppet on "little trick" (s100 glances that way at the end). For the gate.
- **12's route:** in 12 she walks and steps over the rising board on the plate's timing, which LTX from a first frame can't know.
  `scripts/m4_guided.py` (new; the graph after Sugar Push's route (b), `meta/reference/projects/sugar-push/comfy/api/m4/
  ltx_ic_guide_mask.api.json`, same author, MIT, which held a dance on its counts there) gives LTX-2.3 her still as the first
  frame and the stand-in's depth video from Codex's scene as the guide for the union-control IC-LoRA
  (`ltx-2.3-22b-ic-lora-union-control-ref0.5`), with an optional attention mask from the stand-in's mask pass. The node inputs
  were checked against this ComfyUI's `/object_info`. `config/clips.json` gains a "guided" section with `m4_12` (121 frames, the
  guide padded from 115; guide, first frame and IC-LoRA at 1.0). `scripts/m4_composite.py` and `scripts/m4_review.py` take 8 and 12.
- **Codex m4_04 started** (04:26, after the lip sync, so it never overlaps ComfyUI): the depth and mask passes for 8 and 12, the
  brief `log/prompts/codex/m4_04_verse1_guides.md` (runner `scratch/codex/run_m4_04.sh`, the verse-1 session, `-i
  review/m4/plates_12.jpg`). 8 gets them too, in case its turn needs the guided route.

## 84. 2026-12-23 — Depth and mask guides of the stand-in for 8 and 12 (Codex m4_04)

- **Run:** `scratch/codex/run_m4_04.sh` (the verse-1 session, Extra High, the GPU through `scripts/codex_gpu.sh`), the brief
  `log/prompts/codex/m4_04_verse1_guides.md`, `-i review/m4/plates_12.jpg`; 04:26 to 04:39, exit 0; 126.0M input tokens (124.2M
  cached), 234,149 output (55,034 reasoning). Answer `log/codex/m4_04_verse1_guides_answer.md`.
- **Code:** new `blender/verse1_guides.py` (the passes; each PNG written to a `.part` file and renamed, so a stopped render leaves
  no half-written frame; its one deletion is its own temporary EXR in `scratch/m4vg/`) and `blender/verse1_guide_review.py` (the
  sheet). No process or network calls; nothing written outside its folders; Codex checked by checksum that the 666 files there
  before were unchanged.
- **Passes** (`assets/gen/blender/m4/plates/<shot>/depth/`, `standin_mask/`, `guides.json`): every frame of 8 (177) and 12 (115)
  at 1280x720, 8-bit grey, from the plates' camera and animation with the stand-in. Depth is inverse depth over one fixed range
  per shot (8: 2.56–5.57 m; 12: 4.72–12.10 m), near bright. The mask is the stand-in's visible surface only: where the board
  covers a shoe in 12 it is left out (784 pixels at 70, 839 at 84; clear by 99). Sheet `review/m4/guides_verse1.jpg`.
- **The agent's checks:** all 584 frames decode, at 1280x720; depth runs 0–254 with no jump between frames (mean change at most 0.84
  grey levels in 8, 1.44 in 12); the sheet shows the board's rise and her step in 12's depth and the turn in 8's.
- **GPU:** 9 calls (`m4vg_*`), 8 power records (GPU 11.3 Wh in all). `m4vg_cal` failed on its first try (exit 1, a Blender 5.2 enum name; fixed by
  Codex). `m4vg_8a` was stopped by Codex's command time limit after 47 s: the wrapper of production log 82 stopped its Blender,
  wrote the end line (143) and the `killed` line and kept the power record, and the 24 frames it had written all decode; Codex
  resumed from 25 (`m4vg_8resume`, `m4vg_8b`, `m4vg_8c`). Production renders 443 s; peak video memory 3.9 GB.

## 85. 2026-12-23 — 12 made with the depth guide; 8 and 12 matted and composited; the review video with all nine of her shots

- **Command:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_guided_12 '.venv/bin/python -I scripts/m4_guided.py m4_12
  --seeds 100,101' '.venv/bin/python -I scripts/m4_composite.py matte 8 12 --seeds 100,101'`: takes
  `assets/gen/clips/m4_12/m4_12_s{100,101}.mp4` (121 frames, 44 s and 30 s; in `log/prompts/clips.md`, the prompt in
  `log/prompts/clips/m4_12.txt`) and the SAM mattes of 8's two LongCat takes and 12's two (12–21 s each). 176 s, GPU 15.9 Wh, peak
  580 W, video memory 31.9 GB, UPS 23.4 Wh (4 readings failed); RAM never under 26.7 GB available.
- **Seen (`review/m4/guided_m4_12.jpg`):** the guide holds. In both takes the board rises on the plate's beat, her left foot crosses
  at 70 and the right at 99, in black patent shoes, and the look is photographic. LTX's own board sometimes misspells its stencil;
  it is thrown away with everything outside her matte, and the plate's board, lettered from `config/signs.json`, is the one seen.
- **Composite:** `.venv/bin/python -I scripts/m4_composite.py comp 8 12 --seeds 100,101` → `assets/gen/m4/comp/m4_{8,12}_*/`;
  sheet `review/m4/comp_m4_verse1.jpg` (12 at 52, 66, 70, 75, 84, 96, 99, 112; 8 at 30, 100, 160). Where the board passes in front
  of her back foot (84) it covers it, because SAM left out what LTX's board hid. No green in any; at most one flash transition in
  24 frames; her matte's area moves with her walk in 12 (0.85–1.20 of its median), with one jump over 8%, between 12 s100's first
  two frames, where the take leaves the still; none in 8.
- **For the gate:** 8's takes sing to the room and only glance toward the puppet at the end, where the plate turns her head; the
  guided route could give the turn (the guides for 8 are made), but without lip sync.
- **Working picks** (`config/picks.json` "takes"): 8 s100, 12 s101. **Review:** `review/m4/m4_her.mp4` made again with 8 and 12
  (53.0 s, 9 shots; the first in `archive/m4/review_r1/`).

## 86. 2026-12-23 — Four takes for each of her shots; 29 and 50's stills; look tests for the human's note on the crowd; Codex m4_05 started

- **Takes three and four** (the plan's M4 row asks four a shot; `config/seeds.json` "m4_lipsync" recorded): `flock -n
  scratch/locks/gpu.lock scripts/comfy_batch.sh m4_takes_b` with `scripts/lipsync_test.py --seeds 102,103 --config
  config/lipsync_m4_<shot>.json` for 4, 8, 15, 23, 47 and 51, `scripts/clips.py m4_7 m4_36 --seeds 102,103`,
  `scripts/m4_guided.py m4_12 --seeds 102,103` and `scripts/m4_composite.py matte --seeds 102,103` → 18 takes in
  `assets/gen/lipsync/longcat/` and `assets/gen/clips/m4_{7,12,36}/`, with their mattes. 6,082 s; GPU 924.0 Wh, peak 583 W,
  32.0 GB video memory; UPS 1,218.2 Wh (25 readings failed); RAM never under 25.4 GB available. Composited with `m4_composite.py
  comp 4 7 8 12 15 23 36 47 51 --seeds 102,103`.
- **Checks, all 36 composites:** green only inside the probe's box (the plate's, the same in every take of a shot) except **4
  s102, rejected:** her teeth go pale mint (16 px) at frame 16. A looser sweep finds only a few pixels a frame, the same across a
  shot's takes, so from the plates. Flash transitions at most one in 24 frames, except 51 (five, its plate's cuts).
- **The review video** is now a 2x2 grid of each shot's four takes, the working pick top left, the rejected take labelled
  (`scripts/m4_review.py`): `review/m4/m4_her.mp4`, 53.0 s, nine shots (the two-take version in `archive/m4/review_r2/`).
- **29 and 50** (decisions 39): `scripts/m4_composite.py` now takes both kinds of take for a shot, leaves her out of 29's cut to
  the opera glasses (20–45, from `plates/29/pov/motion`), and starts 29's LongCat take at 46 with frames 1–19 from the working
  LTX take; the glasses are a prop of hers for SAM ("binoculars"). Configs: `config/lipsync_m4_{29,50}.json`
  (`scripts/m4_lipsync_configs.py 29 50`), guided entries in `config/clips.json`. Stills: `scripts/comfy_batch.sh m4_stills_v2
  '.venv/bin/python -I scripts/stills.py --stage m4'` → `assets/gen/stills/m4_{29,29b,50}/` (4 each; 613 s, GPU 79.9 Wh, UPS
  117.2 Wh; RAM never under 30.2 GB). Picks s100 of each. Rejected: 29 s101 (no woman), 29b s101 (wrong scale), 50 s102 and s103
  (no head). In 50's two usable takes she looks up, not at us; more seeds once the GPU is free.
- **The human's note** (human interventions 29): her generated face beside the Blender crowd "feels very off". Tests made before
  the human chose: the film finish (`npx remotion still LookStill … --props='{"src":…,"film":1}'` on 14 / 32 and two of her
  composites, to `scratch/looktest/`) puts both in one palette but leaves the crowd CG. FLUX.2 redrawing the people over the
  room: `scripts/m4_people_mask.py` (new; SAM 3.1 "person": 15 people in 14 / 32, 8 in 51 / 1) and `scripts/stills.py --stage
  look` (`config/stills.json` look_*: the crowd in 14 and 51, the whole of 14, 15b's hand by a colour mask), batch
  `m4_look_tests`, 392 s, GPU 50.1 Wh, UPS 71.7 Wh. The redraws read as photographs but change the people and their poses; SAM
  missed the woman in blue in 14; one bodice in 51 came out teal. Sheets `review/m4/people_now.jpg` and
  `people_generated.jpg` (`scripts/m4_people_sheet.py`, new). The human chose photoreal people in Blender (decisions 40).
- **Shot 5's plate** was moved to `archive/m4/plates_5_r2/` for a new arm, then moved back when the arm was put off (decisions 40).
- **Codex m4_05 started** 2026-12-23 06:52 (`scratch/codex/run_m4_05.sh`, the club session; prompt
  `log/prompts/codex/m4_05_people_guides.md`, with `review/m4/people_now.jpg`): a look test of photoreal people, and the depth
  guides for 7, 29 and 50. An earlier runner, queued behind the stills and held for the look tests, was stopped by its pid while
  still waiting, before Codex started: the agent had rewritten the script under it.
- **Also:** `scripts/m4_cut.py` (new, not yet run): the continuous cut for the M4 gate, each shot from the newest there is.

## 87. 2026-12-23 — Codex m4_05: a look test of photoreal people, and the depth guides for 7, 29 and 50

- **Run:** `bash scratch/codex/run_m4_05.sh` (the club session; prompt `log/prompts/codex/m4_05_people_guides.md` with
  `review/m4/people_now.jpg`), 06:52–08:01. Answer `log/codex/m4_05_people_guides_answer.md`; report `review/m4/people_look.md`.
  423.0M input tokens (417.9M cached), 669k output.
- **GPU through the wrapper:** 18 runs with power records (`log/render_logs/codex_pl_*`), 2,756 s, GPU 55.4 Wh, UPS 179.5 Wh;
  15 ended 0, two 1 (script errors Codex fixed), one stopped at 115 s (`pl_depthfit`, a proof render; the wrapper killed its
  Blender, wrote the `killed` line and freed the lock). Peak RAM 14.9 GiB, video memory 5.7 GiB.
- **Code (new):** `blender/people_look.py`, `people_look_review.py`, `club_guides.py`, `club_guide_review.py`,
  `lib/gr_coiffure.py` (strand hair), `lib/gr_complexion.py` (skin), `lib/gr_portrait.py`. Checked: no subprocess, network or
  deletion calls except `club_guides.py` removing its own temp EXR in `scratch/m4pl/exr/`. Nothing written outside its folders.
- **People** (`assets/gen/blender/m4/people_test/`, sheet `review/m4/people_look.jpg`: 14 / 32 and 51 / 1, three guests close,
  the owner from behind, 15b's hand, each before and after): strand hair in period sets, skin with subsurface depth, local
  colour and pores, wet eyes and lashes, teeth and tongues, knuckles, textured tailoring and brushed stoles, warmer pools of
  light. Codex's own verdict: "substantial, but the guests still read as rendered people". The agent's: the faces are still
  MakeHuman's, the eyes glassy, the skin blotchy, the clothes sculpted, the hand barely changed; and with no set identity some
  guests became other people (the woman in blue lost her silver-streaked bob). Per frame at 1920x1080, 128 samples: 14 / 32 9.0
  → 12.6 s, 51 / 1 5.8 → 9.2 s; Codex estimates 6.5 GPU hours for every shot with people. Green only from the probe's LED in
  the hand frames (`scratch/m3rev/still_green.py`).
- **Guides:** `assets/gen/blender/m4/plates/{7,29,50}/depth/`, `standin_mask/` and `guides.json`: 7, 109 frames, 4.38–10.40
  m; 29, 101 frames on the pavement camera throughout, 1.82–27.60 m, the glasses in the mask (240–3,219 px a frame); 50, 106
  frames, 1.76–3.20 m. Sheet `review/m4/guides_club.jpg`.
- **Next:** the human's suggestion (human interventions 30): references for the faces seen close, generating now (batch
  `m4_guest_refs`), then a second people round with them.

## 88. 2026-12-23 — References for the guests seen close, and the owner from behind

- **Why:** the human's suggestion (human interventions 30), so Codex has photographs of each close guest to model against.
  Recipes in `config/stills.json` guest_* (a new style "ref": even light on plain grey, natural skin; stages "guests" and
  "guests_shout"); prompts verbatim in `log/prompts/stills/guest_*.txt` and `log/prompts/stills.md`. Each face is invented
  and written with a few features of its own, keeping the figure's skin, sex and costume.
- **Sheets:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_guest_refs '.venv/bin/python -I scripts/stills.py
  --stage guests'`: eight guests and the owner, 3 takes each at 1920x1080 (front, three-quarter and profile; the owner twice
  from behind), seeds 100–102 → `assets/gen/stills/guest_*_sheet/`, `guest_owner_back/`. 1,543 s; GPU 211.0 Wh, peak 585 W,
  31.3 GB; UPS 299.5 Wh (5 failed readings); lowest free RAM 31.8 GB. All 27 hold one face across the three views.
- **Picks** (`config/picks.json` "stills"): blue s100 (the silver-streaked bob), glass s102, redstole s101, left51 s101,
  moustache51 s101, shawl51 s100, grey51 s101, bob51 s100, owner s101.
- **Shouts:** `... comfy_batch.sh m4_guest_shouts '.venv/bin/python -I scripts/stills.py --stage guests_shout'`: the same
  person mid-shout in the club's lamp light, the sheet's pick as reference, 2 takes each at 1280x1280, seeds 100–101 →
  `assets/gen/stills/guest_*_shout/`. 1,194 s; GPU 169.3 Wh, peak 583 W, 30.6 GB; UPS 232.4 Wh (10 failed); lowest free RAM
  31.7 GB. Rejected: redstole s101 (3,418 px of green, two green lights behind her) and shawl51 s101 (368 px, a green light),
  under the no-green rule. Picks: blue s101, glass s101, redstole s100, left51 s101, moustache51 s101, shawl51 s100, grey51
  s101, bob51 s101. The shouts hold the sheets' faces less closely than the sheets hold each other; they are for how a face
  moves, the sheets for who it is.
- **Green check** (`scratch/m3rev/still_green.py`): otherwise only scattered pixels, 1–73 an image (fewer than hyp_a's
  118–179).
- **Sheet:** `.venv/bin/python -I scripts/m4_guest_sheet.py` → `review/m4/guest_refs.jpg`: each figure as Blender renders it
  now (m4_05's before frames; 51 / 1 and 51 / 295 for the five in 51) beside its picked sheet and shout. The label "glass" is
  the young man who cups his hand; the woman in the red stole holds the glass (m4_05's report).
- **Next:** Codex m4_06 (`log/prompts/codex/m4_06_people_refs.md`), a second people look test against these.

## 89. 2026-12-23 — Codex m4_06: the second people look test, modelled against the references

- **Run:** `bash scratch/codex/run_m4_06.sh` (the club session; prompt `log/prompts/codex/m4_06_people_refs.md` with
  `review/m4/guest_refs.jpg`), 08:49–09:31, exit 0. Answer `log/codex/m4_06_people_refs_answer.md`; report
  `review/m4/people_look2.md`. The turn reports 434.3M input tokens (428.9M cached), 709k output.
- **GPU through the wrapper:** 8 runs (`log/render_logs/codex_ref_*`), 1,329 s, GPU 37.6 Wh, UPS 99.5 Wh; 7 ended 0, one 1
  (a script error Codex fixed). Peak RAM 16.1 GiB, video memory 6.1 GiB.
- **Code (new):** `blender/people_look2.py`, `people_look2_review.py`, `lib/gr_cast.py`, `lib/gr_cast_face.py`,
  `lib/gr_cast_hair.py`. Checked: no subprocess, network or deletion calls; nothing written outside its folders.
- **Frames:** `assets/gen/blender/m4/people_test2/` (13 new; six more of m4_05's build for comparison), sheet
  `review/m4/people_look2.jpg`: each close guest's m4_05 frame, this run's and the references; 14 / 32, 51 / 1 and 51 / 295.
  Per frame 13.0 s (m4_05 11.5 s); Codex estimates 7.4 GPU hours for the 2,355 frames with people. Green only from the probe's
  LED in the hand frame. In 51 the old blocking has one library man in two seats; Codex swapped his look between the angles to
  keep the moustached guest in both cuts.
- **The agent's review:** each guest is now nearer their reference in hair colour, cut and costume (the woman in blue has her
  silver bob back), but close up the faces have gone uncanny rather than real: heavy brows, waxy cheeks, glassy eyes, set
  mouths. The man in navy's hair is again a grey bowl, not the close crop of his reference; the grey-haired man's swept helmet
  reads as a woman's set; a blue dot sits on the woman in blue's stole. Codex's verdict too: "They still look rendered beside the
  photographic Hypnotist." Two rounds in Blender have not closed the gap.
- **Next:** a hybrid look test (production log 90): Codex's frame for the room, the staging and the poses, FLUX.2 redrawing
  only the people against the references.

## 90. 2026-12-23 — A hybrid look test for the people: Blender's staging, FLUX.2's surface

- **Why:** two Codex rounds (production logs 87, 89) have not made the people photographic. This tests keeping Codex's
  frame for the room, the staging, the poses and the silhouettes, and having FLUX.2 redraw only the people, each close guest
  conditioned on their reference sheet (production log 88).
- **Command:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_look2 '.venv/bin/python -I scripts/m4_people_mask.py
  scratch/looktest/pt2_{14,51,blue,moustache51,grey51}.png' '.venv/bin/python -I scripts/stills.py --stage look2'` (the five
  frames copied from `assets/gen/blender/m4/people_test2/`). Masks `assets/gen/stills/m4_masks/pt2_*_people.png` (SAM 3.1:
  16, 9, 4, 4 and 3 people). Recipes `config/stills.json` look2_*: init the m4_06 frame, the people mask, denoise 0.75,
  refs the guests' sheets (for the close frames, sheet and shout); 2 takes each → `assets/gen/stills/look2_*/`. 1,102 s; GPU
  155.7 Wh, peak 579 W, 31.1 GB; UPS 209.7 Wh (9 failed readings); lowest free RAM 30.8 GB. Green: at most 6 scattered pixels.
- **Sheet:** `review/m4/people_hybrid.jpg`, each m4_06 frame beside its two hybrid takes.
- **Result:** the redrawn people read as photographs, with skin, eyes, hands and cloth, and keep their places and poses. The
  guests in 51 match their references (the light-haired man, the grey-templed man in navy, the woman in burgundy and
  aubergine). What it does not fix: it keeps Blender's silhouettes, so the man in navy's grey bowl of hair stays a bowl and the
  grey-haired man's helmet stays; the close faces come out younger than their references; it invents some background people
  (a woman in purple in 51 s100, a white cap in 14 s100). In 14 the woman in blue stayed CG because SAM stops at 16 people
  and she was the 17th (`pt2_14_people_check.jpg`); in production Codex would render exact people masks.
- **Open:** the route for the people is the human's to choose (gate question); a motion test would come first.

## 91. 2026-12-23 — 29 and 50's takes: LTX steered by Codex's guides, and LongCat

- **Command:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_takes_29_50 '.venv/bin/python -I scripts/m4_guided.py
  m4_29 m4_50 --seeds 100,101' '.venv/bin/python -I scripts/lipsync_test.py --seeds 100,101 --config
  config/lipsync_m4_29.json' '... --config config/lipsync_m4_50.json' '.venv/bin/python -I scripts/m4_composite.py matte 29 50
  --seeds 100,101'`: LTX takes `assets/gen/clips/m4_{29,50}/m4_{29,50}_s{100,101}.mp4` (105 and 113 frames, 26–37 s each,
  on Codex's depth from production log 87), LongCat takes `assets/gen/lipsync/longcat/m4_{29,50}_720p_gated_s{100,101}.mp4`
  (263–515 s each) and their SAM mattes (one woman in each, two objects of her in 29 s100; the opera glasses as her prop).
  1,850 s; GPU 270.7 Wh, peak 582 W, 31.3 GiB; UPS 360.5 Wh (3 failed readings); lowest free RAM 26.1 GB.
  `scripts/m4_guided.py` now lets an entry replace the shared camera and still sentences (for the crowd, decisions 41).
- **Composites:** `.venv/bin/python -I scripts/m4_composite.py comp 29 50 --seeds 100,101` → `assets/gen/m4/comp/m4_{29,50}_*`
  and `review/m4/m4_{29,50}_*_move.mp4`. `scratch/m3rev/r4_check.py` on each: no green; at most 2 flash transitions in 24
  frames (29's jumps at 20 and 46 are its cuts to and from the view through the glasses).
- **29:** both LTX takes do the action: the glasses up, the read, the glasses down and the turn to us over her shoulder;
  the mouth doesn't follow the words. Both LongCat takes are rejected: their still (`m4_29b_s100`) drew her smaller and
  further off than the stand-in at 46, with lighter hair, so after the view through the glasses she came back as another
  woman at another size. Moved to `archive/m4/29_lipsync_r1/` with their mattes, composites and reviews. New still: frame 70
  of the LTX composite that gives 29 its frames 1–19 (`m4_29_s100`; `scripts/m4_lipsync_configs.py` COMP_STILL), where she
  looks at us over her shoulder with the glasses at her waist; `config/lipsync_m4_29.json` rewritten, the prompt to match.
  Its takes wait for the GPU.
- **50:** the LTX takes tap the poster and end looking at us; the LongCat takes sing the line but look up and past us, with
  her hair drawn back. All four keep a fault of the plate: the poster's glass reflects the grey stand-in's hand as it taps
  (a pale shape over the poster from about frame 58 to 66, in `plates/50/motion/` itself). For Codex: render 50's plate with
  the stand-in hidden from reflections.

## 92. 2026-12-23 — Codex m4_07: the house light of a show, the silhouettes, and the passes for the hybrid

- **Run:** `bash scratch/codex/run_m4_07.sh` (the club session; prompt `log/prompts/codex/m4_07_house_light.md` with
  `review/m4/people_hybrid.jpg`), 10:23–11:13, exit 0. Answer `log/codex/m4_07_house_light_answer.md`; report
  `review/m4/house_dark.md`. The turn reports 470.1M input tokens (464.4M cached), 750k output.
- **GPU through the wrapper:** 16 runs with power records (`log/render_logs/codex_hy_*`), 2,126 s, GPU 53.5 Wh, UPS 158.3 Wh.
  10 ended 0 and 4 ended 1 (script errors Codex fixed). `hy_glove` ended 139, a Blender crash; `hy_profile` was stopped at
  27 s (143, killed). `hy_gesture` ended 0 and the wrapper's cleanup then killed a leftover child. Each time the wrapper
  freed the lock and left nothing running. The last call returned 143 after its render had finished; Codex checked the files.
  Peak RAM 15.7 GiB, video memory 6.0 GiB.
- **Code (new):** `blender/club_hybrid.py`, `hybrid_review.py`, `lib/gr_hybrid.py`, `lib/gr_hybrid_mattes.py`. Checked: no
  subprocess, network or deletion calls; nothing written outside its folders.
- **The house light** (decisions 41; sheet `review/m4/house_dark.jpg`, frames in `assets/gen/blender/m4/hybrid/look/`): the
  sconces dimmed, the broad fill cut, warm pools from the table lamps, spill from the stage on the front rows; 14 / 32, 15a /
  45, 33 / 43, 51 / 1, 51 / 295 and 35 / 135, before and after. The stage's light and cues are unchanged. The agent's view:
  believable for a house during an act, and the guests nearest the camera still read.
- **Silhouettes:** the eight close guests' profiles and hairlines reshaped to the references; the man in navy now has a close
  crop with a hard part and silver temples, and the grey-haired man a brushed-back cut with a short nape. Fingers parted,
  gloves, collars and lapels corrected; the blue dot on the ivory stole gone.
- **Passes** (`assets/gen/blender/m4/hybrid/`): 51a, frames 1–61 (beauty 1920x1080, depth 1280x720 with `guides.json`
  0.81–8.65 m, people and ids 1920x1080, `ids.json`: ten people, the close three as left51, moustache51 and shawl51); 14 / 32
  (18 people) and 51b / 295 (4), single frames. Codex's checks: 252 images, masks and ids agree, lamps cut the masks. Sheet
  `review/m4/hybrid_51a.jpg`. 9.0 s a beauty frame and 3.5 s for the three passes; Codex estimates 8.5 GPU hours for the 2,355
  frames with people. No green in any beauty or look frame (`scratch/m3rev/still_green.py`).
- **Next:** the hybrid's motion test on 51a (`scripts/m4_hybrid.py`).

## 93. 2026-12-23 — The hybrid's motion test on 51a, and 29's lip sync from its LTX take

- **Batch `m4_hybrid_a`:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_hybrid_a '.venv/bin/python -I
  scripts/stills.py --stage hybrid' '.venv/bin/python -I scripts/lipsync_test.py --seeds 100,101 --config
  config/lipsync_m4_29.json' '.venv/bin/python -I scripts/m4_composite.py matte 29 --seeds 100,101'`, after `scripts/m4_hybrid.py
  prep 51a` (Codex's people mask of 51a / 1 grown 8 px, 52.8% of the frame → `assets/gen/stills/m4_masks/hyb_51a_001_people.png`).
  1,088 s; GPU 157.1 Wh, peak 583 W, 31.2 GiB; UPS 209.9 Wh (4 failed readings); lowest free RAM 28.6 GB.
- **51a's first frame** (`config/stills.json` hyb_51a: Codex's beauty frame, the people redrawn at denoise 0.75 on the three
  guests' sheets, 4 takes → `assets/gen/stills/hyb_51a/`): s102 rejected (two heads on the woman in burgundy); s100's man on
  the left smiles rather than shouts; s103 has a blur at the left edge. Pick s101. Green: at most 2 scattered pixels.
- **Motion:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_hybrid_b '.venv/bin/python -I scripts/m4_guided.py
  hyb_51a --seeds 100,101'` (`config/clips.json` guided.hyb_51a: the pick as first frame, Codex's depth as the IC-LoRA's guide,
  65 frames; the entry's own camera and still sentences) → `assets/gen/clips/hyb_51a/hyb_51a_s{100,101}.mp4` (29 s and 15 s).
  63 s; GPU 5.1 Wh; UPS 8.3 Wh.
- **Composite:** `.venv/bin/python -I scripts/m4_hybrid.py comp 51a --seeds 100,101` (new; the take inside Codex's people mask
  grown 8 px and feathered 6, Blender's room outside) → `assets/gen/m4/hybrid/51a/s{100,101}/`, `review/m4/hybrid_51a_s{100,101}.mp4`
  (Blender | take | composite) and `_full.mp4` (full size, the edit's sound). `r4_check`: no green, no flashes.
- **Result:** the motion holds. Across the 61 frames each guest stays the same person and follows Blender's poses (the arms rise
  on the shout), and they read as photographed. Faults, all from the first frame: a shapeless bare-skin form where a guest
  stands behind the man in navy; the back rows filled with brightly lit, smiling people, against the dark house; a red glow
  on the woman's dress under the shawl. Next: two tiers from Codex's ids, the guests with references redrawn on their sheets,
  everyone else only lightly, so the rows behind keep Blender's dark.
- **29's lip sync** (production log 91): the two LongCat takes from frame 70 of the LTX composite `m4_29_s100` (263–266 s each),
  their mattes, and `.venv/bin/python -I scripts/m4_composite.py comp 29 --seeds 100,101`. The same woman at the same size on
  both sides of the view through the glasses; she turns to us and sings the line. `r4_check`: no green; at most 2 flash
  transitions in 24 frames.

## 94. 2026-12-23 — The hybrid on 51a, round 2: two tiers from Codex's ids

- **Round 1 archived:** `archive/m4/hybrid_51a_r1/` (stills, takes, composites, review videos, mask and the guided cache's
  still; README), so the same seeds could run again.
- **Masks:** `.venv/bin/python -I scripts/m4_hybrid.py prep 51a` (rewritten: two tiers from Codex's `ids/` and `ids.json`):
  "near", the guests with reference sheets (left51, moustache51, shawl51), grown 8 px, 45.9% of the frame; "far", everyone
  else, less near, 6.9% → `assets/gen/stills/m4_masks/hyb_51a_001_{near,far}.png`.
- **Tier 1:** `config/stills.json` hyb_51a now on the near mask; `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh
  m4_hybrid_c '.venv/bin/python -I scripts/stills.py --stage hybrid'`, 4 takes, 521 s, GPU 72.0 Wh, UPS 97.3 Wh. s102 rejected
  (two heads on the woman again), s103 (a blur at the left edge again), s100 (an extra face beside the man in navy). Pick s101:
  no bare form and no red glow, and the man in navy has his close crop. No green.
- **Tier 2:** hyb_51a_far (new: init hyb_51a's pick, the far mask, denoise 0.55, no references, the rows behind "dimly lit ...
  half in shadow"); `... comfy_batch.sh m4_hybrid_d '.venv/bin/python -I scripts/stills.py --stage hybrid_far'`, 3 takes, 115 s,
  GPU 13.0 Wh, UPS 19.4 Wh. s101 rejected (made the grey-haired man, grey51, a woman); s100 gave him glasses. Pick s102: the
  rows behind read as people and stay in the dark. Five isolated dark grain pixels with g > r on the left man's lapel in all
  three (the encoder's round trip; RGB about 35, 70, 32), not visible.
- **Motion:** `config/clips.json` guided.hyb_51a now starts from hyb_51a_far's pick; `... comfy_batch.sh m4_hybrid_e
  '.venv/bin/python -I scripts/m4_guided.py hyb_51a --seeds 100,101,102,103'`, 15–27 s a take, 90 s, GPU 9.5 Wh, UPS 13.6 Wh.
  Composites `.venv/bin/python -I scripts/m4_hybrid.py comp 51a --seeds 100,101,102,103` → `assets/gen/m4/hybrid/51a/s10{0..3}/`,
  `review/m4/hybrid_51a_s10{0..3}.mp4` and `_full.mp4`. `r4_check`: no green, no flashes, in all four.
- **Result:** the four takes are nearly the same (the depth guide holds the action). Photographic people in the dark house,
  each the same person through the cut, the arms rising with Blender's shout. Left: a pale smudge to the left of the lamp
  (a hand of a guest behind), and her raised fingertips darken around frame 40.

## 95. 2026-12-23 — Codex m4_08: the hands

- **Run:** `bash scratch/codex/run_m4_08.sh` (the club session; prompt `log/prompts/codex/m4_08_hands.md` with
  `review/m4/hands_now.jpg`, the agent's sheet of the hands in Blender and in the hybrid), 11:57–12:40, exit 0. Answer
  `log/codex/m4_08_hands_answer.md`. The turn reports 512.9M input tokens (506.8M cached), 808k output. Before it, 51a's
  passes were moved to `archive/m4/hybrid_51a_passes_r1/` and the hybrid's round 2 to `archive/m4/hybrid_51a_r2/`.
- **GPU through the wrapper:** 9 runs (`log/render_logs/codex_hands_*`), 1,422 s, GPU 44.6 Wh, UPS 113.9 Wh; 7 ended 0, one
  1; `hands_chorus` was stopped after 3 of 61 frames (143, killed) and run again as `hands_51a` (13 min 58 s). Peak RAM 15.1
  GiB, video memory 5.8 GiB.
- **Cause, per Codex:** `blender/lib/gr_hybrid.py` spread the fingers over the library's poses and half reopened closed fists,
  and the wrists took their angle from the reach target without the forearm's direction.
- **Code:** new `blender/lib/gr_hands.py`, `gr_seated_hands.py`, `gr_hand_check.py`, `blender/hand_audit.py`,
  `hand_review.py`; changed `club_crowd.py`, `club_hybrid.py`, `club_inserts.py`, `club_plates.py`, `club_probe.py`,
  `glass_room.py`, `lib/gr_club_exit.py`, `lib/gr_house_call.py`, `lib/gr_hybrid.py` (finger bends in each hand's own axes,
  twist shared into the forearm, lag and settle). Checked: no subprocess, network or file deletion (the `unlink` calls in
  `gr_club_exit.py` take objects out of a Blender collection); nothing written outside its folders. The plates' scripts now
  pose the hands the new way, so any plate rendered again gets them.
- **The hands:** fists, loose raised hands, pointing, cupped hands, glasses held, relaxed hands, varied across the room; in 35
  the gloved guest claps; the owner's fingers settle on the cloth and the saucer; her hand points in 5, passes in 15b led by
  the index finger, and pinches the watch chain in 51, with the three cuff buttons and her timing kept. Codex's checks
  (`scratch/hands/results.json`): 33,350 hand poses, no finger bent backward, no two neighbours with the same pose in 13,965
  comparisons, the widest wrist bend 30.5° in 51a and 47.1° overall. Sheet `review/m4/hands_fixed.jpg`, before and after.
- **51a's passes again** (`assets/gen/blender/m4/hybrid/51a/`, frames 1–61, the same format and ids): no green.
- **The agent's view:** the claws and the flat hovering hands are gone; the man in navy's raised hand is still a little open.
  Next: the hybrid on 51a again, to see the hands through the redraw.

## 96. 2026-12-23 — The hybrid on 51a, round 3: the hands pass

- **Masks:** `.venv/bin/python -I scripts/m4_hybrid.py prep 51a` on m4_08's passes: near 44.9% of the frame, far 6.7%.
- **Tier 1** (the three close guests against their sheets): `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh
  m4_hybrid_f '.venv/bin/python -I scripts/stills.py --stage hybrid'` → `assets/gen/stills/hyb_51a/hyb_51a_s10{0..3}.png`;
  521 s, GPU 71.9 Wh, UPS 98.0 Wh, lowest free RAM 31.7 GB. Picked **s100**: the young man's fist, her open hand loose by
  her head, the man in navy's hand relaxed. s102 makes her a different woman; s103 adds a blurred lamp at the left edge;
  s101 keeps her hand down. Green: s100 none; 1–6 px of noise in the others.
- **Tier 2** (everyone else, lightly): `config/stills.json` `hyb_51a_far` now asks for "real, living people… with warm skin
  catching the lamplight" (human interventions 33). `scripts/comfy_batch.sh m4_hybrid_g '… --stage hybrid_far'` →
  `assets/gen/stills/hyb_51a_far/hyb_51a_far_s10{0..2}.png`; 116 s, GPU 13.0 Wh, UPS 19.1 Wh. Picked **s102**: the
  grey-haired man stays himself, his skin warm, his hand loose (s100 adds glasses again; s101 changes his face and his
  look). 5–6 px of dark green noise in all three, outside the far mask, in the left man's suit.
- **Motion:** `scripts/comfy_batch.sh m4_hybrid_h '.venv/bin/python -I scripts/m4_guided.py hyb_51a --seeds
  100,101,102,103'` → `assets/gen/clips/hyb_51a/hyb_51a_s10{0..3}.mp4`; 91 s, GPU 9.4 Wh, UPS 13.6 Wh.
- **Composite:** `.venv/bin/python -I scripts/m4_hybrid.py comp 51a --seeds 100,101,102,103` →
  `assets/gen/m4/hybrid/51a/s10{0..3}/`, `review/m4/hybrid_51a_s10{0..3}.mp4` and `_full.mp4`. `scratch/m3rev/r4_check.py
  … 51a:61`: no green and no flash transitions in any of the four.
- **The agent's view:** the hands now read as natural through the redraw and the motion: the fist pump, her raised open
  hand, the man in navy clapping and reaching. A dark scalloped shape sits behind her right shoulder from about frame 20.
  Under decisions 42 the hybrid is rolled out (Codex m4_09, next). Codex's m4_07 and m4_08 passes were moved to
  `archive/m4/hybrid_passes_m4_07_08/` first, so every clip renders fresh.

## 97. 2026-12-23 — Codex m4_09, the rollout, stopped

- **Run:** `bash scratch/codex/run_m4_09.sh` (the club session; prompt `log/prompts/codex/m4_09_rollout.md` with
  `review/m4/hands_fixed.jpg`), from 12:56. **Stopped by the agent at 13:36** after the human's note on the arms (human
  interventions 35; decisions 43): first the running render through its `timeout` process (the wrapper cleaned up, exit
  143), then the task. No Blender left running, the GPU lock free. The turn did not end, so there is no answer file and no
  token count (`scratch/codex/m4_09.jsonl`, 90 items).
- **GPU through the wrapper:** `roll51b` stopped by Codex in setup (143, no frame); `rollcrowd` stopped by Codex's own
  command time limit after 8 frames (143), run again, then stopped by the agent. Power files for the last two
  (`log/render_logs/codex_roll51b_*`, `codex_rollcrowd_*`): 2,065 s, GPU 111.2 Wh, UPS 212.5 Wh.
- **Frames:** 14 (1–86) and 15a (1–88), all four passes, no green; moved to `archive/m4/hybrid_rollout_r1/` with a README.
  The skin is warmer and the gloves read as gloves (the woman in blue's now blue satin; the woman in the red stole's dark);
  the arms show the same faults as 51a.
- **Code (uncommitted when stopped, committed here as it stood):** new `blender/lib/gr_hybrid_scenes.py` (each set's
  camera, lights and animation for the hybrid renderer), `blender/lib/gr_show_skin.py` (warm skin under the house light),
  `blender/poster_clean.py` (50's plate without the stand-in in reflections; not yet run); changed `club_hybrid.py`,
  `hybrid_review.py`, `lib/gr_club_inserts.py`, `lib/gr_hybrid_mattes.py`, `lib/gr_seated_hands.py`. Checked: no subprocess,
  network or file deletion; nothing written outside its folders.
- **The agent's sheet of the arm faults:** `review/m4/arms_now.jpg` (`scratch/m4rev/arms_now.py`).

## 98. 2026-12-23 — Gesture references for the crowd's arms

- **Why:** human interventions 35; decisions 43. Photographic references for Codex to pose the arms against, as the face
  references were (production log 88).
- **Config:** nine items `gesture_*` in `config/stills.json` (stage `gestures`, style `ref`, 1920x1080, 2 takes): one person in
  1950s evening clothes holding a gesture, from the front and in three-quarter view. Cupped hands, a raised fist, clapping,
  pointing, a toast, both arms up, seated and shouting, and two at-ease poses.
- **Run:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_gestures '.venv/bin/python -I scripts/stills.py --stage
  gestures'` → `assets/gen/stills/gesture_<k>/gesture_<k>_s10{0,1}.png`; 1,040 s, GPU 141.2 Wh, UPS 200.6 Wh, lowest free RAM
  31.9 GB.
- **Picks** (`config/picks.json`): s100 for all but `seated` (s101, the hand cupped beside the open mouth). In `point` and
  `toast` only the front view keeps the gesture. s101 of `fist` and `both` have small marks in the bottom corners and were
  not picked. Green: 2–52 px of scattered noise per image; these are references for Codex, never in the picture.
- **Next:** Codex m4_10 (`log/prompts/codex/m4_10_arms.md`, with `review/m4/arms_now.jpg`): the arms posed again as whole
  gestures moving on the beat, 51a's passes only.

## 99. 2026-12-23 — Codex m4_10: the arms

- **Run:** `bash scratch/codex/run_m4_10.sh` (the club session; prompt `log/prompts/codex/m4_10_arms.md` with
  `review/m4/arms_now.jpg`), 13:57–14:57, exit 0. Answer `log/codex/m4_10_arms_answer.md`. 549.6M input tokens (543.0M
  cached), 869k output.
- **GPU through the wrapper:** 8 runs (`log/render_logs/codex_arms_*`), 1,470 s, GPU 50.6 Wh, UPS 122.5 Wh; 7 ended 0;
  `arms_pose`, a preview, was stopped by Codex's own command time limit (143) and done again. `arms_51a` 14 min 18 s, peak
  RAM 15.2 GiB, video memory 5.8 GiB.
- **Cause and change, per Codex:** each wrist had its own target; now each guest makes a paired gesture driven by
  `timing/music_map.json`'s beats, with the shoulder lifting, the elbow's direction, a weight shift and sleeve folds.
- **The gestures:** left51 pumps his fist on frames 4, 27 and 51, his other hand on his hip; shawl51 cups both hands round
  her mouth, then claps on the beat; moustache51 claps, points toward the stage, then drops his arms and laughs; grey51 laughs
  with a hand in his pocket; in 14, 15a and 33, glass cups his hand to his mouth, redstole raises her glass in a toast and
  brings it close, blue points, claps and clasps her hands; bob51 raises both arms in a V. The owner and the Hypnotist keep
  m4_08's hands. Codex's checks: 25 crowd rigs over 471 frames, no hand through a face; small overlaps at some background
  clasps and between claps.
- **Code:** new `blender/lib/gr_crowd_arms.py`, `gr_arm_study.py`, `blender/arm_audit.py`, `arm_review.py`; changed
  `club_crowd.py`, `club_hybrid.py`, `club_inserts.py`, `hybrid_review.py`, `lib/gr_club_exit.py`, `lib/gr_hands.py`,
  `lib/gr_house_call.py`, `lib/gr_seated_hands.py`. Checked: no subprocess, network or file deletion; nothing written
  outside its folders.
- **Out:** 51a's passes (`assets/gen/blender/m4/hybrid/51a/`, frames 1–61, the same ids): no green. Sheet
  `review/m4/arms_fixed.jpg`: before and after, each gesture beside its reference, and 15a at two frames.
- **The agent's view:** the arms now make gestures and move. Next: the hybrid on 51a (round 4; round 3 moved to
  `archive/m4/hybrid_51a_r3/`), for the human to see before the rollout (decisions 43).

## 100. 2026-12-23 — The hybrid on 51a, round 4: the new arms, the shawl and a keyframe for her face

On Codex m4_10's passes (production log 99). Round 3 moved to `archive/m4/hybrid_51a_r3/` first.

- **Masks and prompts:** `scripts/m4_hybrid.py prep 51a` (near 45.5%, far 6.4%). The tier-1 subject and the motion prompt
  (`config/stills.json` `hyb_51a`, `config/clips.json` `guided.hyb_51a`) now name the gestures: his fist, her cupped hands
  then clapping, the man in navy clapping then pointing.
- **First try** (`comfy_batch.sh m4_hybrid_i`, `_j`, `_k`): tier 1 s100, tier 2 s102, motion s100–s103. The gestures read
  through the motion, but her shawl, drawn as a slim sash, grew within six frames into Blender's wide shawl (the depth guide).
  Moved to `archive/m4/hybrid_51a_r4a/`.
- **Second try:** the subject now describes the shawl as Blender has it, "wrapped round both shoulders and her upper arms so
  that it stands out wide at the shoulders". `m4_hybrid_l`, tier 1 s100–s103 (524 s, GPU 72.3 Wh): s100 has a purple ribbon
  floating across the man in navy, s101 and s102 put her hands on her cheeks, s103 has its glowing blob at the left edge
  inside the mask. `m4_hybrid_m`, `stills.py hyb_51a --seeds 104,105,106,107` (525 s, GPU 72.4 Wh): picked **s105**
  (photographic, laughing behind cupped hands, the shawl wide); s104 bares her forearms, s106's face reads CG, s107's hands
  are open beside her face. `m4_hybrid_n`, tier 2: picked **s102** (the grey-haired man himself again; s100 adds glasses,
  s101 changes his face). `m4_hybrid_o`, motion s100–s103: the shawl holds, but her face, hidden behind her hands in the
  first frame, drifts to a younger, different woman once they drop (from about frame 20), in all four. Motion, composites
  and videos moved to `archive/m4/hybrid_51a_r4b/`.
- **A keyframe at frame 33,** where her face shows and her hands clap. `scripts/m4_hybrid.py` `prep --frame N` makes a
  keyframe's masks (`prep 51a --frame 33`: near 43.9%, far 6.7%); `scripts/m4_guided.py` takes "keys", a stills pick put in
  at a frame index by `LTXVAddGuide` chained after the depth guide (as `scripts/clips.py`'s mid frames). Items
  `hyb_51a_k033` (stage `hybrid_key`: Blender's frame 33, its near mask, the three sheets **and the first frame's pick as a
  fourth reference**, "the same moment a second earlier… exactly the same clothes") and `hyb_51a_k033_far` (stage
  `hybrid_key_far`). `m4_hybrid_p` (674 s, GPU 96.4 Wh): picked **s103**, which matches Blender's frame 33 (s100 has the man
  in navy clapping instead of pointing, s101 puts the shawl on his arm, s102 his arm across the young man). `m4_hybrid_q`:
  far **s102**. Guided entry `keys`: `hyb_51a_k033_far` at frame index 32, strength 0.8.
- **Motion:** `comfy_batch.sh m4_hybrid_r '… m4_guided.py hyb_51a --seeds 100,101,102,103'` → 102 s, GPU 11.2 Wh. Composite
  `m4_hybrid.py comp 51a --seeds 100,101,102,103` → `assets/gen/m4/hybrid/51a/s10{0..3}/`, `review/m4/hybrid_51a_s10{0..3}.mp4`
  and `_full.mp4`. `r4_check`: no green, no flash transitions, in all four; the change between frames around the keyframe is
  no larger than anywhere else (largest 5.1 at frame 42, a gesture).
- **The agent's view:** the gestures read through the redraw and the motion (the fist on the beat with the other hand on
  his hip; her cupped hands, then clapping; the man in navy clapping, pointing, dropping his arms) and her face now holds
  from first frame to last. The four takes differ little; s100 goes to the human (decisions 43).
- **For the rollout:** a clip whose faces are hidden or turned in its first frame, or that runs past about two seconds, gets
  keyframes made the same way.

## 101. 2026-12-23 — Codex m4_11: the hybrid's passes for every shot with people, and 50's plate

- **Run:** `bash scratch/codex/run_m4_11.sh` (the club session; prompt `log/prompts/codex/m4_11_rollout.md` with
  `review/m4/arms_fixed.jpg`), 2026-12-23 16:25 to 2026-12-24 00:05, exit 0. Answer `log/codex/m4_11_rollout_answer.md`.
  568.8M input tokens (561.7M cached), 899k output.
- **GPU through the wrapper:** 29 calls in `log/render_logs/codex_gpu.tsv`: 26 ended 0 and 3 ended 1 (two in 25, one in 50),
  each done again. 20 power logs (`log/render_logs/codex_house*`; a job run again under the same name adds to its log):
  33,382 s, GPU 1,169.0 Wh, UPS 2,867.5 Wh. Codex counts 7 h 19 min of wrapper time, peak RAM 15.6 GiB, video memory
  6.2 GiB. None of the runs was stopped by its own time limit this time.
- **Out:** 18 new clips in `assets/gen/blender/m4/hybrid/<clip>/` (beauty, depth with `guides.json`, people, ids with
  `ids.json`), 2,294 frames: 3, 5, 6, 7, 14, 15a, 15b, 22, 25, 32, 33, 35, 51b (local 295–387), 51c (62–107), 51d (201–247),
  51e (388–438, the watch cuts), 54, 55. 51a is unchanged. `manifest.json` gives each clip's frames, named guests, face
  heights, and the frames where each named guest's face is hidden or clear, with suggested keyframes. Report
  `review/m4/hybrid_report.md`; sheet `review/m4/hybrid_all.jpg`.
- **Flags, per Codex:** no clear face anywhere in 3, 5, 7, 15b, 22 or 51c–e (the owner from behind; her hand); 6 has nobody
  in frame (empty masks); 54 and 55 show only the backs of heads.
- **50's plate:** `assets/gen/blender/m4/plates/50/motion_r2/`, 106 frames at 960x540 like the first, with the stand-in and
  the reflected light rectangle taken out of every ray but the camera's. The first plate stays in place.
- **Changes, per Codex:** resting hands sat 15 cm inside the skirts in 25 and were refitted; 5's elbow crossed in front of
  the pointing fingertip from the low camera and was moved behind the hand; the near depth range was widened in 5 and 15a;
  33's first 11 frames were made again. Old passes it replaced were moved to `scratch/hybrid/` (`mv --no-clobber`), not
  deleted.
- **Code:** new `blender/hybrid_faces.py`; changed `club_hybrid.py`, `hybrid_review.py`, `poster_clean.py`,
  `lib/gr_crowd_arms.py`, `lib/gr_hands.py`, `lib/gr_hybrid_mattes.py`, `lib/gr_hybrid_scenes.py`, `lib/gr_seated_hands.py`,
  `lib/gr_show_skin.py`. Checked: no subprocess, network or file deletion; nothing written outside its folders.
- **Checks by the agent:** no green in 14, 15a, 25, 33, 51b, 54, 55 or 50's new plate. Green in 3, 5, 6, 7, 15b, 22, 32, 35
  and 51c–e is the probe's LED: none of it on a person except at mask edges where the LED shows between her fingers (15b,
  up to 132 px at frame 78) or past her sleeve (51c–e, 7 px).
- **Agent's tools for the hybrid:** `scripts/m4_guided.py` takes an entry's `start` (a clip numbered by its shot's local
  frames, as 51b from 295), and `scripts/m4_hybrid.py prep` defaults to the clip's own first frame.
- **Next:** the hybrid, clip by clip, with keyframes from the manifest.

## 102. 2026-12-24 — The hybrid for every clip: the plan, and the first frames (batch A)

- **Plan:** `config/hybrid.json` sets, per clip of Codex m4_11 (production log 101): the near guests redrawn at denoise 0.75
  against their reference sheets, everyone else at 0.55 (or the whole clip at 0.55 where nobody is near: 3, 54, 55),
  the keyframes, the prompts and the takes. `scripts/m4_hybrid.py plan` makes each key's masks and writes the stills items
  and the guided entries into `config/stills.json` and `config/clips.json`. A clip longer than about four seconds, or one
  where a face shows only later, is made in segments: each starts from its key's pick and ends on the next key's (LTX's
  last frame guided to it at strength 1.0), so the pieces meet on the same picture, and `comp` joins them (`--mix` takes a
  seed per segment). Keys: 5 at 41 and 97 (her hand comes and goes), 15b at 81, 22 at 97, 193 and 289, 25 at 73 (the woman
  in the dark stole turns to us), 33 at 57, 35 at 57 and 141 (the camera pans away and back), 54 at 97 and 193. 6 has
  nobody in frame and is left out. Also new: `m4_hybrid.py merge` (one take with a person taken from another, by that
  person's id), and an item's own `seeds` in `scripts/stills.py`.
- **Prompts:** the owner is "seen only from behind, his face turned away and never visible" against `guest_owner_back`;
  her hand is described with no reference (the earlier test at 0.85, `look_hand_15b`, showed the redraw makes it a real
  hand). After 33's takes, glass's and blue's descents are named as in their sheets, blue's stole is "wide… wrapped round
  her shoulders", and her black blouse cuff is named in the hand prompt (all four hand takes made it a white shirt cuff).
- **Batch A:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_hyball_a '.venv/bin/python -I scripts/stills.py
  hyb_14 hyb_15a hyb_25 hyb_33 hyb_35 hyb_51b hyb_5 hyb_7 hyb_15b hyb_22 hyb_32 hyb_51c hyb_51d hyb_51e hyb_3_far hyb_54_far
  hyb_54_k097_far hyb_54_k193_far hyb_55_far'` → 4,324 s; GPU 631.4 Wh, UPS 847.1 Wh, peak 32.1 GB of video memory. About
  160 s a take with four references, 65 s with one.
- **Picks** (`config/picks.json`):
  - **14:** `hyb_14_s103+owner100`, made by `merge hyb_14 s103 owner:s100`. s103 is closest to the three sheets, but its
    owner shows a shirt front and tie; s100's owner is a clean back view. Rejected: s102 bares the owner's back, s101 puts
    him in grey and bends blue's arms. s100 also puts a coupe in blue's hand.
  - **25:** s100 (s102 crosses his legs).
  - **35:** s103, closest to Blender in the dark (s102 adds a second black sphere at the right).
  - **51b:** s103, the stances as Blender's and moustache51 in navy (s102 turns grey51 to face the camera).
  - **5, 7, 22, 32:** s100, the owner from behind in navy, his face never shown.
  - **3, 54 (and its keys at 97 and 193), 55:** s102.
- **Made again in batch B:**
  - **15a:** s103 has the faces of all three sheets, but blue's stole hangs to her hem where Blender's is wrapped (the
    depth guide would pull it back, as with 51a's shawl).
  - **33:** glass's face in every take is not his sheet's (s100 also swaps grey51 and blue for other people).
  - **The hand clips (15b, 51c–e):** much more like a real hand, but with a white shirt cuff and four buttons.

## 103. 2026-12-24 — The hybrid for every clip: the rest of the first frames, the motion, the composites and the picks

All batches run as `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_hyball_<x> '<stage>' …`, logs
`scratch/m4_hyball_<x>.log`, power in `log/render_logs/m4_hyball_<x>_power.json`.

- **Batch B:** `stills.py hyb_14_far hyb_25_far hyb_32_far hyb_35_far hyb_5_k041 hyb_5_k097 hyb_22_k097 hyb_22_k193
  hyb_22_k289 hyb_25_k073 hyb_35_k057 hyb_35_k141`; `stills.py hyb_15b hyb_51c hyb_51d hyb_51e --seeds 102,103`;
  `stills.py hyb_15a hyb_33 --seeds 104,105,106,107` → 4,151 s; GPU 611.7 Wh, UPS 817.7 Wh (22 failed readings).
  - **15a:** `hyb_15a_s103+blue105` (`m4_hybrid.py merge hyb_15a s103 blue:s105`): s103's three faces, with blue from s105,
    whose stole is wrapped as Blender's.
  - **33:** `hyb_33_s106+redstole103`: s106's glass is the nearest yet to his sheet; redstole from s103.
  - **The hand (15b, 51c–e):** s102, with the black ruched cuff under the ivory sleeve.
  - **Keys:** 5 at 41 and 97, 22 at 97, 193 and 289, 25 at 73 and 35 at 141 s100; 35 at 57 s102. Far passes s102 throughout.
- **Batch C:** `stills.py hyb_15a_far hyb_33_far hyb_25_k073_far hyb_15b_k081 hyb_33_k057`; `m4_guided.py hyb_14 hyb_15a
  hyb_25 hyb_25_p2 hyb_35 hyb_35_p2 hyb_35_p3 hyb_51b --seeds 100,101,102,103`; `m4_guided.py hyb_3 hyb_5 hyb_5_p2 hyb_5_p3
  hyb_7 hyb_22 hyb_22_p2 hyb_22_p3 hyb_22_p4 hyb_32 hyb_51c hyb_51d hyb_51e hyb_54 hyb_54_p2 hyb_54_p3 hyb_55 --seeds 100,101`
  → 2,332 s; GPU 323.8 Wh, UPS 439.4 Wh (30 failed readings). About 20 s a motion take. Keys picked: 15b at 81 s100, 33 at 57
  s100.
- **Batch D:** `stills.py hyb_33_k057_far`; `stills.py hyb_14 --seeds 104,105,106,107`; `m4_guided.py hyb_33 hyb_33_p2
  --seeds 100,101,102,103`; `m4_guided.py hyb_15b hyb_15b_p2 --seeds 100,101` → 969 s; GPU 134.0 Wh, UPS 187.7 Wh.
- **Batches E to J** (below): 160 s, 115 s, 640 s, 894 s, 836 s and 278 s; GPU 17.6, 13.1, 92.5, 127.9, 121.2 and 32.5 Wh;
  UPS 25.4, 18.3, 130.5, 171.7, 163.2 and 46.9 Wh. **B to J together:** 10,375 s; GPU 1,474.2 Wh, UPS 2,000.8 Wh; peak video
  memory 32,058 MiB; free RAM never under 27.1 GB.
- **Composites:** `.venv/bin/python -I scripts/m4_hybrid.py comp <clip> --seeds …` → `assets/gen/m4/hybrid/<clip>/s<seed>/`,
  `review/m4/hybrid_<clip>_s<seed>.mp4` (Blender | LTX | composite) and `_full.mp4` (the composite at 1920x1080 with the
  edit's sound).
- **Checks** (new, in `scratch/hybrid_plan/`): `hyb_check.py` counts green on the people beyond what Blender's own frame
  has there (the probe's LED) and flash transitions (over 12% luminance) in any 24 frames; `jumps.py` measures the change
  between frames on the people, at segment boundaries and against Blender's own motion; `owner_face.py` runs OpenCV's
  frontal and profile face detectors on the owner alone, everyone else greyed out; `drift.py` lays out frames across every
  take, for faces and clothes that drift. `label_sheet.py` names the guests on a frame, for prompts.
- **Fixed on the way:**
  - **51c–e, the watch:** LTX repainted the watch's face green in every take (up to 11,758 px). The composite now takes only
    the parts of the people mask that reach the frame's edge, her arm, so the watch stays Blender's (`comp_mask: edge` in
    `config/hybrid.json`; `edge_parts` in `scripts/m4_hybrid.py`). No green after. First composites:
    `archive/m4/hybrid_rollout_watch/`.
  - **14, blue's stole:** it fell to her hem once she stood, in every take, and one take turned redstole's stole lilac. The
    prompt now has blue's stole "no longer than her elbows"; first frame again at seeds 104–107. Pick
    `hyb_14_s103+blue106+owner100` (`merge hyb_14 s103 blue:s106 owner:s100`; s106's blue is wrapped short, s103 has the
    other two). The old motion: `archive/m4/hybrid_rollout_14a/`. The stole still lengthens as she stands (Blender's drape
    pulls it); see the gate list.
  - **A stale input:** `scripts/m4_guided.py` cached each first frame's crop under its pick's file name and skipped it if
    present. 14's far pass, made again under the same name, went in as the old one, and batch E's takes came out the same
    as the archived ones. The script now writes the crop every time. Every other clip's cached inputs were checked against
    their picks: all matched. Batch E: `archive/m4/hybrid_rollout_14b/`. **Batch F** made 14 again
    (`m4_guided.py hyb_14 --seeds 100,101,102,103`).
  - **35, the end:** the last segment (141–211) ends on a fast pull back from the microphone to the table. With nothing to
    end on, the guests came back into frame blurred and a smeared extra figure crossed the table. A key on the clip's last
    frame (211) now ends the segment: `plan` lets a key on the last frame end the segment before it, with none of its own,
    and its prompt takes 141's pick as its extra reference (`key_ref_item`). **Batch G:** `stills.py hyb_35_k211`; s100
    (s101 changes redstole's skin). **Batch H:** `stills.py hyb_35_k211_far hyb_3 hyb_33_k044`; `m4_guided.py hyb_35_p3
    --seeds 100,101,102,103`. Old segment: `archive/m4/hybrid_rollout_35a/`.
  - **33, blue stands:** as she stands and points (frames 36–50), glass's hand at his mouth passes behind her head, and
    every take garbled it in LTX's own output (speckled faces at 42, his hand blue or a pink smear at 46). A key at 44 now
    anchors them. Of six takes, none had both his face and his hand: s101, s104 and s105 made him an older grey-haired man,
    s102 did too and put blue gloves on redstole, s103 put his hand on blue's shoulder. s103–105 named his raised hand and
    redstole's red gloves (**batch I:** `stills.py hyb_3_k050`; `stills.py hyb_33_k044 --seeds 103,104,105`; the first
    three takes' prompt kept as `log/prompts/stills/hyb_33_k044_s100-s102.txt`). Pick s100: his face, without the hand.
    **Batch J:** `stills.py hyb_33_k044_far`; `m4_guided.py hyb_33 hyb_33_p2 hyb_33_p3 --seeds 100,101,102,103`;
    `m4_guided.py hyb_3 hyb_3_p2 --seeds 100,101`. The faces now hold through the move; his hand comes up blurred at 46–48,
    as a fast hand does. Old segments: `archive/m4/hybrid_rollout_33a/`.
  - **3, the owner's face:** made far-only, LTX turned the owner's head to the camera as it passed close behind him (frames
    43–54, both takes; `owner_face.py` finds it). Rejected (`archive/m4/hybrid_rollout_3a/`). The owner is now a near guest
    against `guest_owner_back`, with a key at 50 where he is closest, and the prompt says he never turns his head. First
    frame s100 (s101 lost him from the chair), key s100 (s101 turns his cheek to us).
- **The owner:** `owner_face.py` finds nothing in 3's new takes, 7 or 14. Its hits in 5, 22 and 32 were each looked at: the
  back of his head every time.
- **Picks** (`config/picks.json` "takes", `hyb_<clip>`; the agent's, until the gate):
  - **3** s100; **5** s101 (s100's change between frames runs ahead of Blender's at 14–17); **7, 22, 32** s100.
  - **14** s100 (s101 turns redstole's stole lilac; s103 changes her face as she stands).
  - **15a** s102 (no green; s100 has 105 px on the people, s103 56). **15b** s100.
  - **25** s101: his face and her navy stole hold (s102 puts him in grey at 36–54; s100 turns her stole pale; s103 is near).
  - **33** s101: the cleanest hand at 46–48 (s102 smears a red glove across blue's face at 48).
  - **35** s103 (s101 has 494 px of green on the people at 111).
  - **51a** s100 (production log 100). **51b** s102 (s101 brightens grey51's suit to pale grey; s103 makes toast_12 a
    woman). **51c, 51d, 51e, 54, 55** s100.
- **Checks on the picks:** no green on any person beyond the probe's LED, except 24 px in 33 at 48–50, a pale mint highlight
  on the drink in redstole's coupe (190, 212, 173). Where the LED shows on a person, it is between her fingers as her hand
  passes over the lens (15b, up to 3,566 px at 81): the LED itself, seen past a hand drawn in a slightly different place.
  At most 1 flash transition in any 24 frames. At the segment boundaries the picture changes 1.3 to 2.4 times as much as
  Blender's own frames do there (mean on the people: 5 at 41, 3.0 against 0.5; 22 at 97, 193 and 289, 1.1–1.4 against
  0.3–0.5; 25 at 73, 10.6 against 6.6; 15b at 81, 30.5 against 22.5): no jump in pose, but fine texture is drawn afresh
  on the key, most visibly the owner's curls in 22, a small tick once every four seconds.
- **Review:** `review/m4/hybrid_reel.mp4`, every picked clip in edit order with the edit's sound, labelled, at 1280x720,
  96.2 s (`scratch/hybrid_plan/reel.py review/m4/hybrid_reel.mp4 3:s100 5:s101 …`); sheet `review/m4/hybrid_reel.jpg`.
- **For the gate:**
  - blue's stole is a different length from shot to shot: long ends to her hem in 14, wrapped short in 15a, a thick roll
    in 33, a shawl in 35. Blender's drape and the redraws differ;
  - the new invented faces (25's applaud_04 and aside_15, 51b's toast_12) need the resemblance check, as the guest sheets
    do (`review/m4/hybrid_new_faces.jpg`, cut from the picked takes);
  - 33's pale highlight on the coupe;
  - the tick at each segment boundary (above): if it shows at speed, the cure is overlapping segments with a crossfade.

## 104. 2026-12-24 — The hybrid's drift, jitter, light and a face, made again (human interventions 37)

The human saw drift mid-shot in the reel (production log 103): 15b's ring finger gone for a moment, 22's hair changing,
jitter on fast camera moves (25 most), light off in places (35 most), and an unnatural face in 35. Asked first for another
generation or two, then another video model if they don't fix it. Before and after: `review/m4/hybrid_fix_reel.mp4`
(`TMPDIR=$PWD/scratch .venv/bin/python -I scratch/hybrid_plan/reel.py review/m4/hybrid_fix_reel.mp4 15b:s100old:before
15b:s102:after 22:s100:before 22:s103:after 25:s101:before 25:m104-104:after 35:s103:before 35:m103-105-105:after`;
73 s, 12.5 MB).

- **What caused each:**
  - **15b's finger:** the key at 81 (`hyb_15b_k081_s100`) was drawn with a thumb and three fingers; Blender's hand has
    four. Every take morphed toward it, so the ring finger dissolved at 75–80.
  - **22's hair:** each key (97, 193, 289) was a separate FLUX.2 redraw with new curls, and LTX drifted toward the next
    one, the hair glittering by 72–97.
  - **The jitter:** Codex's hybrid passes have no motion blur. On a fast pan the room strobes at 24 fps behind LTX's
    blurred people. The room moves about 36 px a frame all through 25, 28 in 3, 16–19 in 51c–e, 9–12 in 15a, 51a and 55,
    and up to 119 in 35's whips. LTX's camera also lags or jumps a few pixels at its 8-frame latent steps (25 at 98, 106).
  - **The light:** LTX sees only Codex's depth, never the light, so between two keys it keeps its own. In 25's second
    segment the people grew to 1.7–3.2 times Blender's brightness. In 35 it can't follow the crowd's spotlight snapping on
    at 135 (the brief's "three spotlights snap on one by one"), so the table stayed dim.
  - **35's face:** the key at 141 drew the young man with a contorted, O-mouthed shout, and the whips at 107–131 and 154–177
    smeared and rearranged the table.
  - **25's newcomers:** bob51 enters the frame from 110 (396k px of her at 125) with no key to hold her. LTX made her a woman
    in a pink jacket and blue skirt, and the far table's man a cardigan and jeans.
- **New in `scripts/m4_hybrid.py`** (options in `config/hybrid.json`, documented in its `_doc`):
  - **A camera's shutter on the room** (`shutter_frames()`, every clip, `SHUTTER` 0.5: a 180-degree shutter). DIS flow
    forward and back on Blender's beauty, the room averaged along it over half a frame's motion (up to 64 steps), the people
    left out. Every comp now does it.
  - **Later keys carried from the first** (`warp()`, `"key_warp": true`, 22): the first key's pick moved by Blender's motion
    to each later key's frame and pasted inside the key's people mask (`m4_hybrid.py warp 22` →
    `assets/gen/stills/hyb_22_k{097,193,289}/hyb_22_k*_warp.png`, now the picks).
  - **Extra references for one key** (`"key_refs"`, 25 at 125: `guest_bob51_sheet`).
  - **Relighting** (`relight_gains()` and `relit()`, `"relight": true`, 25 and 35): per guest (Codex's ids) and frame, in
    linear light, LTX's brightness is brought to the key's carried by Blender's own change since it, mixed between the
    segment's two keys, its own flicker smoothed over 2 frames, the gain held to 0.4–4.5, over the guest's own region (grown
    2 px, feathered 3). Wider, the room LTX draws round a guest lit up in a halo.
- **Tried and dropped: registering LTX's frame to Blender's room.** Phase correlation (steps, matches and pinned keys),
  absolute DIS median and a DIS solve. Scored by the room's edge correlation against the shuttered beauty, none beat no
  registration across clips: 25 none 0.612, phase correlation 0.562 (63 frames worse), DIS solve 0.620 (11 worse); 35 none
  0.726, phase correlation 0.779 (28 worse), DIS 0.752 (57 worse); 22 none 0.829, phase correlation 0.812 (120 worse),
  DIS 0.834. Nothing of it is in the script.
- **Composites with the shutter, on the unchanged picks:** `m4_hybrid.py comp <clip> --seeds <pick>` for 3 s100, 5 s101,
  7 s100, 14 s100, 15a s102, 32 s100, 33 s101, 51a s100, 51b s102, 51c–e s100, 54 s100 and 55 s100 (18–94 s each, at most
  1.4 GB). Each pick's composite and review videos are replaced in place.
- **Plan:** `m4_hybrid.py plan 25 35`. 25's keys are 1, 73 and **125** (new). 35's are 1, 57, **131** (was 141) and 211;
  k211 was made from k141 and stays. 35's new key and its motion prompt ask for the man "calling out with one hand raised
  beside his mouth, his lips parted mid-word and his eyes open, a natural, good-humoured face". The first four takes'
  prompts are kept as `log/prompts/clips/hyb_35_p{2,3}_s100-s103.txt`.
- **Batches** (`flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_hyfix_<x> '<stage>' …`, logs
  `scratch/m4_hyfix_<x>.log`, power `log/render_logs/m4_hyfix_<x>_power.json`):
  - **A:** `stills.py hyb_25_k125 hyb_35_k131`; `m4_guided.py hyb_15b --seeds 102,103,104,105`; `m4_guided.py hyb_22
    hyb_22_p2 hyb_22_p3 hyb_22_p4 --seeds 102,103`; `m4_guided.py hyb_25 --seeds 104,105` → 1,284 s; GPU 182.0 Wh, UPS
    249.4 Wh (7 failed readings); peak video memory 32,058 MiB; free RAM never under 26.4 GB, swap at most 4.9 GB. Keys
    picked: 25 at 125 s100 (bob51 in profile, the darkest; s102 broadened her face), 35 at 131 s102 (a natural face, his
    hand at his mouth; s100 and s101 read as a wave and as listening).
  - **B:** `stills.py hyb_25_k125_far`; `m4_guided.py hyb_35_p2 hyb_35_p3 --seeds 104,105,106`; `m4_guided.py hyb_25_p2
    --seeds 104,105,106` → 266 s (stages 40 + 144 + 57 s); GPU 30.8 Wh, UPS 45.5 Wh (2 failed); free RAM never under
    27.3 GB.
  - **C:** after 15b's old-key takes all failed (below), `m4_guided.py hyb_15b hyb_15b_p2 --seeds 100,101,102,103` on the
    key s101, a thumb and four fingers → 203 s; GPU 24.4 Wh, UPS 38.3 Wh; free RAM never under 27.0 GB.
  - **Together:** 1,753 s; GPU 237.2 Wh, UPS 333.2 Wh.
- **15b:**
  - The old key's takes A s102–105 (`comp 15b --mix 102,100` … `105,100`) all lost the ring finger at 75–80.
  - The old takes (s100–s105, p2 s100–s101) and the old picked composite are in `archive/m4/hybrid_fix_15b/`, since
    batch C made both segments again under the same names. The m102-100 … m105-100 composites stay in place.
  - `comp 15b --seeds 100,101,102,103`: all four keep a thumb and four fingers through the crossing (70–90) and in
    segment 2. Green beyond Blender's: s100 8 px, s101 2, s102 0, s103 13. No flash transitions, and no jumps: the join at 81
    is 29–31, against 27 either side, where Blender's own hand moves at 22.
  - **Pick s102.**
- **22:** `comp 22 --seeds 102,103` on the warped keys. The hair stays the same dark curls throughout, with no glitter and
  no change at the keys. Change at the joins (97, 193, 289) against the frames round them: s100 1.4, 1.1, 1.2; s102 1.1, 1.0,
  1.1; s103 1.0, 1.0, 1.0. No green beyond Blender's and no flash transitions. `owner_face.py`'s hits (s102 at 76, 78, 85,
  94, 115; s103 at 172, 234, 238, 258, 259, 265, 284, 290) were all viewed: the back of his head. **Pick s103.**
- **25:** `comp 25 --mix 104,104`, `--mix 105,105`, `--mix 101,106`, relit (gains 0.40–4.50).
  - The people are now 0.71–1.15 of Blender's brightness throughout, where s101 reached 3.2.
  - The woman in the navy stole stays navy (s101 turned her lilac). bob51 enters as her key draws her, in the red stole
    and dress, and the far table's man keeps his dark suit.
  - Jitter on the people against Blender's (`scratch/hybrid_plan/jitter.py`): median 0.43–0.55 px in all four. Drawn
    over Blender's outline, the man keeps inside it through segment 1. Summing that flow over 72 frames gives 75–125 px of
    "drift", a bias of about a pixel a frame and not a measurement. No jumps; join at 73 9.8–10.1 against a median of
    5.7–5.9. No green; one flash transition in 24 frames, as in s101.
  - **Pick m104-104.**
- **35:** `comp 35 --mix 103,104,104`, `--mix 103,105,105`, `--mix 103,106,106`, relit (gains 0.40–4.50).
  - The young man's face is natural in all three, his hand raised by his mouth, through 128–153 and blurred into the
    second whip.
  - The table brightens with the spotlight at 135. The people are 0.65–0.72 of Blender's brightness after it, where the
    first unrelit composites were 0.34; the gain's cap holds them there, since Blender's people brighten up to 4.3 times
    at the cue.
  - Green beyond Blender's: m103-104-104 1,940 px at 112 (the probe's LED smeared onto a guest in the whip), m103-106-106
    124 px, m103-105-105 1 px. One flash transition each, the cue.
  - Jumps at 46–56 are in segment 1, as in s103 (the first whip, where Blender's own motion is 4–6). The join at 131 is
    2.8–3.3 against a median of 2.5.
  - **Pick m103-105-105.**
- **The other picks' light** (`scratch/hybrid_plan/light.py`): steady through most shots, at each key's own exposure.
  3 rises from 0.38 to 1.07, but its people there are the small seated man and the band's silhouettes, and the picture
  doesn't visibly change. 55's spike to 1.62 at 70–73 is heads at the frame's foot. 14 rises from 1.04 to 1.40 as the
  crowd stands into the light. None relit.
- **Picks** (`config/picks.json` takes): hyb_15b s102, hyb_22 s103, hyb_25 m104-104, hyb_35 m103-105-105. Stills:
  hyb_15b_k081 s101, hyb_22_k097/k193/k289 `_warp`, hyb_25_k125 s100, hyb_25_k125_far s102, hyb_35_k131 s102.
- **Another video model** (MiniMax H3, the human's suggestion) is not tried; see decisions 44.
- **Disk:** 38 GB free after this step (97% used).

## 105. 2026-12-24 — The pocket watch's chain, joined (human interventions 38)

The human asked for better alignment where the chain passes from the generated hand to the rendered chain in the watch
cuts (51c–e). Zoomed before and after, at full and half speed: `review/m4/hybrid_chain_zoom.mp4`.

- **What was wrong:**
  - **A kink at the join.** The composite takes her arm and hand from LTX (`comp_mask: edge`) and the watch and chain from
    Blender, since LTX painted the watch's face green (production log 103). LTX threads its own chain through her fingers.
    At the boundary under the hand, its chain was 0–4 px from Blender's at the right end of the swing and 14–18 px left
    of it at the left end. The chain near the hand swings about 40% wider in LTX (`scratch/hybrid_plan/chain.py`). The gap
    shrinks along the chain but is still up to 10 px over the watch (`chain_along.py`). 51c, 51d and 51e repeat the same
    pattern, being the same swing.
  - **Two chains.** LTX's chain is finer and bright gold (luma 159). Blender's is darker, with bigger links (luma 63,
    the same as its watch's rim at 59).
  - **The shutter blur of production log 104 dulled Blender's chain.** It left the whole people mask out of the room's
    blur, and filled the watch and chain from the curtain around them along their motion. The chain differed from
    Blender's by 41 grey levels (the room by 4), and the watch's rim was ragged.
- **Tried and dropped: LTX's chain all the way to the watch,** keyed out of its frame by its gold. It came out thin and
  broken, and lime green just above the watch at 104 (no green: rejected).
- **New in `scripts/m4_hybrid.py`** (`"chain": true` in `config/hybrid.json` for 51c–e):
  - `chain_parts()`: from Blender's people mask, the arm's part, the chain (its thin parts, from the fist to the watch's
    bow) and the watch's top row.
  - `chain_shifts()`: where LTX's chain leaves the hand against Blender's, in Blender's chain's first 30 rows below the
    arm's part, from LTX's gold (`_gold()`, for measuring only), smoothed over 5 and 3 frames.
  - `chain_tint()`: LTX's chain's colour there less Blender's, as a median over the clip.
  - `chain_fixed()`: Blender's frame before the blend, its chain sheared row by row from the measured shift at the fist
    to nothing at the watch, with the tint added at the fist and fading over 160 rows, and the original chain painted out
    (Telea). Since it is done before the blend, the arm's feathered edge cross-fades the two chains where they now meet.
  - `shutter_frames()`: in clips with `comp_mask: edge`, only the arm is left out of the blur. The watch and chain blur
    with the room, as a camera would blur them.
- **Composites:** `m4_hybrid.py comp 51c --seeds 100` (twice: the first without the tint, kept in the archive), then
  `comp 51d --seeds 100` and `comp 51e --seeds 100`. Chain bent by −17.3 to −0.4 px (51c), −18.0 to −0.5 (51d) and −17.3
  to +0.4 (51e); tinted at the fist by BGR (66, 82, 107), (68, 83, 111) and (79, 89, 115). The old composites are in
  `archive/m4/hybrid_chain/`.
- **Checks:**
  - **The join** (`scratch/hybrid_plan/chain_check.py`): the composite's chain just below the hand against LTX's, as
    a median of |gap|. 51c from 6.4 px (90th percentile 13.0, at most 14.9) to 0.5 (2.0, 2.5); 51d from 7.0 (13.6,
    15.5) to 0.5 (2.0, 3.0); 51e from 4.2 (12.1, 17.2) to 0.5 (1.9, 2.8). The old figures are a lower bound: Blender's
    dull chain often failed the gold test.
  - **Guardrails** (`hyb_check.py`): no flash transitions. Green on the people mask beyond Blender's: 36–42 px, the
    probe's LED blurred over the watch's edge as it passes in front (seen at 51c 80). Across the whole frame, no green
    beyond 30 px of Blender's own.
- **A look change: the watch now blurs.** It swings at up to 79 px a frame at the bottom of each swing, so a 180-degree
  shutter smears it across about 40 px there. It is sharp at the ends of the swing (51c 74, 86, 98). A per-clip
  `"shutter"` would lessen it.
- Picks unchanged: 51c–e s100.

## 106. 2026-12-24 — Her shots over the hybrid, 29 and 50 picked, the continuous cut, and the M4 gate's reel (human interventions 39)

The human said to keep going. What was left before the M4 gate: her composites of 7, 50 and 51 still sat on Codex's
first plates, 29 and 50 had no working picks, and the continuous cut didn't use the hybrid. No GPU in this entry.

- **Her composites over the newest room** (`scripts/m4_composite.py`):
  - `hybrid_frame()`: wherever a picked hybrid clip covers a frame of her shot, her take goes over the hybrid's
    composite instead of Codex's plate: all of 7 (`hyb_7` s100), and in 51 the crowd and watch cuts (51a to 51e). Her
    face cut in 51 (155 to 200) and 4, 29 and 50 have no hybrid and keep their plates.
  - `plate_frame()` takes Codex's newest render of a plate (`motion_r<N>`, the highest N) before `motion`: for 50,
    `motion_r2` (production log 101), whose poster glass is clean. The first plate reflects the stand-in's hand there as
    a pale patch at 59 to 65; mean absolute difference between the two plates at 55 to 69 is 2.7 to 4.0 grey levels.
  - The old composites of 7, 50 and 51 and their review videos moved to `archive/m4/comp_before_hybrid/` (README).
    `m4_composite.py comp 7 --seeds 100,101,102,103` (109 frames laid each), `comp 50 --seeds 100,101` (the four takes, 106
    frames each), `comp 51 --seeds 100,101,102,103` (46 frames laid each) → `assets/gen/m4/comp/<take>/`,
    `review/m4/<take>_move.mp4`.
- **7's leg:** over the hybrid's darker floor, a pale smear showed beside her right leg in every take of 7 (most in
  s101, from 50). It was there, fainter, over the first plate too. SAM's mask of her takes in some of the footlight's glow
  next to her, 10 to 25 px past her trousers below the jacket (up to 599 px a frame in s101). `legs_only()`, for 7 only:
  below the jacket's hem (the lowest row with 20 or more cream pixels in her matte), each row of the matte keeps only the
  span of its dark pixels, 3 px either side. Tried first on all four takes: it drops no skin-coloured pixels (grey 130
  or more, red over blue by 30) except 15 at s101's frame 59, under her hand at the hem, looked at. The composites moved to
  `archive/m4/comp_7_glow/` (README) and `comp 7 --seeds 100,101,102,103` made again. Looked at: frames 15 to 100 of all
  four takes, her legs clean.
- **Working picks** (`config/picks.json` "takes"; the human picks at the gate):
  - **29: LongCat s100** (`m4_29_720p_gated_s100`), with LTX s100 for its frames 1 to 19 (`m4_29_open`, the default made
    explicit). Both LongCat takes turn to us on "Now, darling"; s101 grows 4% as she comes forward (her height in the
    matte 499 to 520 px against 496 to 508).
  - **50: LongCat s100** (`m4_50_720p_gated_s100`). Both LTX takes turn her into another woman as she turns from the
    poster (a brown bob, a younger face; `review/m4/m4_50_faces.jpg`, against 47 and 29). LongCat s100 sings to the
    poster, then turns to us at 48; s101 stays on the poster.
- **Checks on the picked composites** (`scratch/m3rev/r4_check.py`): green only from the probe's LED (7: at most 647 px,
  the probe on its stool; 51: the lens cuts, where the LED fills the frame); none in 29 or 50. Flash transitions: 0 in 7
  and 50; in 29, 2 in any 24 frames (the cuts to and from the opera glasses' view); in 51, 5 (its own hard cuts at 62 and
  108), under the limit of 6.
- **The continuous cut** (`scripts/m4_cut.py`): `hybrid_shot()` gives a shot whole from the hybrid where one picked clip,
  named for the shot, covers it all (3, 5, 14, 15a, 15b, 22, 25, 32, 33, 35, 54, 55); her shots say whether they sit
  over the hybrid (7, 51) or Codex's plate. `.venv/bin/python -I scripts/m4_cut.py` → `review/m4/m4_cut.mp4` (8,895 frames,
  159.7 MB) and `m4_cut.txt`, run twice (the second time with 7's trim and 50's LongCat pick). Looked at: one frame of
  each M4 shot from the cut (23 shots), each from its expected source. The rest are still M3's previews; 57 and 59 are
  cards.
- **Her takes, for the gate** (`scripts/m4_review.py`, now with `-o out.mp4`): `review/m4/m4_her.mp4` (11 shots, 61.6 s)
  and `review/m4/m4_her_29_50.mp4` (8.6 s).
- **The hybrid, as picked:** `TMPDIR=$PWD/scratch .venv/bin/python -I scratch/hybrid_plan/reel.py review/m4/hybrid_reel_r2.mp4
  5:s101 7:s100 14:s100 15a:s102 15b:s102 22:s103 25:m104-104 32:s100 35:m103-105-105 51a:s100 51b:s102 51c:s100 51d:s100
  51e:s100 54:s100 55:s100 3:s100 33:s101` (96.2 s), with production log 104's and 105's fixes.
- **Sheets and clips for the gate's questions:** `review/m4/blue_stole.jpg` (blue in 14, 15a, 33 and 35, three frames each
  at her largest, from the picks); `review/m4/coupe_33.jpg` (33 at 46 to 52, the pick against Blender: the mint glint
  measured at 10 to 34 px a frame, 1226 to 1235 x); `review/m4/hybrid_15b_s102_zoom.mp4` (frames 55 to 104, the lens,
  half speed, 4.1 s); `review/m4/hybrid_22_tick_zoom.mp4` (frames 85 to 108, the owner, half speed, 2.0 s).
- **The gate's questions** in `docs/plan.md` (44 to 52), and its M4 row "At the gate".
- **The reel:** `scripts/m4_gate_reel.py` (new, after `m3_gate_reel.py`; sheets now fitted whole, keeping their shape, and
  silent clips given silence) → `review/m4/m4_gate_reel.mp4` (6 min 2 s, 1920x1080, 61.1 MB, 11 chapters) and its index
  `m4_gate_reel.txt`; pieces in `scratch/m4reel/`. Looked at: the opening, a question card, a sheet and the closing card.
- **To send:** two-pass HEVC at 1280x720 and 500 kbps, `hvc1`, AAC 128 kbps, chapters kept (as production log 38) →
  `review/m4/m4_gate_reel_720p.mp4` (24.7 MiB, 362.4 s, 11 chapters) and `review/m4/m4_cut_720p.mp4` (27.5 MiB, 370.6 s,
  15 chapters); picture and sound end within 20 ms of each other in both. Looked at: the guest sheet in the 720p reel
  reads as in the full one.

## 107. 2026-12-24 — The M4 gate's notes, part 1: 29's face, a tangerine reference, and 3, 22 and 35 carried by Blender's motion (human interventions 40)

The human's notes at the M4 gate (human interventions 40). This entry covers three things:
- 29's lip-sync, redone from her own face;
- the tangerine's reference for Codex;
- the hybrid's people carried by Blender's motion where LTX couldn't hold them (3 and 35's fast camera, 22's hair;
  decisions 45).

44's hold and the tangerines went to Codex (briefs `log/prompts/codex/m4_12_44_hold.md` and `m4_13_tangerines.md`,
`scratch/codex/run_m4_12.sh` and `run_m4_13.sh`, started one after the other); their results come in the next entries. 51
and the masks follow.

- **29's still** (`config/stills.json` `m4_29c`, 1280x720, 4 takes):
  - FLUX.2 [dev] from LTX s100's frame 70 of 29 (`assets/gen/m4/comp/m4_29_s100/29_070.png`), redrawn inside her matte
    from that frame, grown 20 px and blurred σ6 (`assets/gen/stills/m4_masks/29_070.png`), at denoise 0.85, against her
    reference `hyp_a`.
  - The subject names her face: about 45, a long narrow face, an aquiline nose, grey eyes, the small mole on her left
    cheek, chestnut waves. The old still was LTX's own frame, younger, with a bob and no mole.
  - Takes: s100 looks up and away; **s101, picked**: her face with the mole, over her shoulder, lips closed; s102 has her
    mouth open; s103 shows only her back. Prompt: `log/prompts/stills/m4_29c.txt`.
- **The tangerine's reference** (`ref_tangerine`, 1344x1024, 4 takes, for Codex only, never on screen):
  - A partly peeled tangerine: the rind torn back in ragged petals, the pith, the segments' skins, one loose segment.
  - All four have a small green stalk although the prompt asks for none; the brief tells Codex not to copy it.
  - s101 picked; s101 and s103 sent to Codex. Prompt: `log/prompts/stills/ref_tangerine.txt`.
- **The stills' batch:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_fix107_a '.venv/bin/python -I
  scripts/stills.py m4_29c ref_tangerine'`.
  - 45 to 54 s a take for 29, 37 to 40 s for the tangerine; 360 s in all.
  - GPU 45.7 Wh, mean 456 W, peak 584 W, video memory 32.1 GB; UPS 66.4 Wh.
  - Lowest RAM available 31.2 GB, peak swap 5.1 GB. Log `scratch/m4_fix107_a.log`, power `log/render_logs/m4_fix107_a_*`.
- **29's lip-sync** from the new still:
  - The old LongCat takes, their composites and review videos moved to `archive/m4/29_lipsync_r2/` (README).
  - `scripts/m4_lipsync_configs.py`: `STILL = {"29": "m4_29c"}` (the still item to start from) in place of the comp frame.
    Run for 29, it writes `config/lipsync_m4_29.json` with `assets/gen/stills/m4_29c/m4_29c_s101.png`.
  - `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_fix107_b '.venv/bin/python -I scripts/lipsync_test.py
    --seeds 100,101 --config config/lipsync_m4_29.json' '.venv/bin/python -I scripts/m4_composite.py matte 29 --seeds
    100,101'`.
    - LongCat: 269.5 s and 266.3 s. Mattes: 14.0 s and 12.0 s.
    - 589 s in all; GPU 86.2 Wh, mean 526 W, peak 582 W, video memory 31.9 GB; UPS 120.8 Wh.
    - Lowest RAM available 28.2 GB; 35.3 GB available after the server stopped.
  - `.venv/bin/python -I scripts/m4_composite.py comp 29 --seeds 100,101`: the two LongCat takes, 56 frames laid each. The
    LTX takes were made again from the same sources.
  - **Checks** (`scratch/m3rev/r4_check.py`): no green in either; 1 flash transition in any 24 frames.
  - **Looked at:** her face at 46 to 101 in both. Both keep the mole, on the same side as in `hyp_a_s100`. s100 holds her
    long narrow face and her age closer to the reference; s101 turns rounder and younger at 62 to 68.
  - **Working pick: s100**, under the same name as before (`m4_29_720p_gated_s100`), now the new take.
- **The carry** (`scripts/m4_hybrid.py`: `carried()`, `rigid_track()`, `key_image()`, `people_luma()`, `blur_along()` and
  `BlenderFlow`; `config/hybrid.json` "carry"; decisions 45):
  - **What it does:** in the frames named, the people come not from LTX but from anchors moved to the frame by Blender's
    own motion (DIS optical flow on Codex's beauty frames). An anchor is a key still or a calm LTX frame on either side.
  - Each anchor counts only where its frame shows the pixel, weighted by its place in time, and is brought to Blender's
    light at the frame. LTX's own frame fills what no anchor shows.
  - With `"blur"`, the result gets the 180-degree shutter's blur along each pixel's motion.
  - With `"rigid"` (one anchor), the anchor's people are moved as one rigid surface instead: a homography a frame,
    found by ECC on Blender's beauty over their mask, tracked outward from the anchor and smoothed over 2 frames. They
    are laid only inside their outline, over the frame's own room.
  - **3** (`s100-carry`): frames 38 to 62, as the crane passes close over the owner. Anchors: LTX's 37 and key 50;
    flows chained frame to frame; blur on.
  - **35** (`m103-105-105-carry`): the four whips. Anchors: 44 to 66 from LTX's 43, key 57 and LTX's 67; 106 to 129 from
    LTX's 105 and 130; 153 to 177 from LTX's 152 and 178; 188 to 210 from LTX's 187 and key 211. Chained, blur on.
  - **22** (`s103-carry`), three tries:
    1. **Four keys (1, 97, 193, 289), one direct DIS step from each frame:** the four keys are four different haircuts, so
       mixing them still redrew the hair. Moved to `archive/m4/hybrid_22_carry_r1/` (README).
    2. **Key 1 alone, the whole frame by one DIS step:** the curls held, but DIS was unsure at the head's edge against
       the plain curtain over moves of 50 to 90 px. The curls at the top smeared sideways (150 to 153), a thin streak
       flickered above the head (151, 152), and the curtain broke into swirls. Moved to
       `archive/m4/hybrid_22_carry_r2/` (README).
       Measured on Blender's own frames moved from frame 1: one direct step was off by 0.7 to 1.1 grey levels over the
       owner, composed steps by 1.3 rising to 4.0.
    3. **Key 1, rigid, over LTX's room (kept):** ECC tracks him at IoU 0.971 or better over the whole shot (his frame-1
       mask, moved, against his mask at the frame), the transform smooth. LTX's room stays, so nothing in it changes.
       LTX's hair didn't spill past his outline in the old pick: dark pixels only within 3 px of it, as in Blender's.
  - **Prototypes:** `scratch/hybrid_plan/rigid_proto.py`, `rigid_ecc.py`, `rigid_proto2.py`.
  - **Commands:**
    - `nice .venv/bin/python -I scripts/m4_hybrid.py comp 3 --seeds 100`;
    - `comp 35 --mix 103,105,105`;
    - `comp 22 --seeds 103` (three times, as above).
    Each writes `assets/gen/m4/hybrid/<clip>/<tag>-carry/` and `review/m4/hybrid_<clip>_<tag>-carry.mp4` and `_full.mp4`.
    No GPU.
  - **Checks** (`scratch/hybrid_plan/jitter.py`: the people's shake against Blender's motion, in px a frame; `hyb_check.py`:
    green on the people beyond Blender's, flash transitions in any 24 frames):

    | Clip | Before: median, 95th, max | After: median, 95th, max | Green | Flashes |
    | --- | --- | --- | --- | --- |
    | 3 | 2.26, 9.83, 13.36 | 0.98, 3.70, 5.22 | 0 | 0 |
    | 35 | 0.29, 4.34, 7.01 | 0.28, 2.76, 6.20 | 0 | 1 |
    | 22 | 0.07, 0.20, 0.41 | 0.05, 0.14, 0.21 | 0 | 0 |

  - **Looked at:**
    - 3 at 38 to 59: the owner stays one head, blurred as the room is, where LTX broke him into a black smear at 53 to 56.
    - 35 at its four whips: the faces hold and blur with the camera.
    - 22's hair enlarged and lifted at 1, 96, 98, 150 to 153, 192, 194, 240 and 382: the same curls at every frame and a
      clean outline. Its whole frame at 1, 120, 192, 288 and 382 matches the old pick outside him.
  - **Picks** (`config/picks.json`): `hyb_3` s100-carry, `hyb_22` s103-carry, `hyb_35` m103-105-105-carry.
  - **Review:**
    - `TMPDIR=$PWD/scratch .venv/bin/python -I scratch/hybrid_plan/reel.py review/m4/hybrid_carry_ab.mp4` with 3, 22 and
      35, each before and after (55.3 s);
    - `review/m4/hybrid_22_hair_ab.mp4`: his head, before and after side by side (ffmpeg, 1280x640, 382 frames).
- **Falls short:**
  - 22's owner is now one picture moved rigidly: his curls hold, but nothing in him moves beyond Blender's motion.
  - 3 still shakes up to 5 px at 59 and 60, as his head leaves the frame.
  - 35 still shakes up to 6.2 px at 49, and 5.7 px at 72, outside the spans, where a spotlight comes on.

## 108. 2026-12-24 — Shot 44 ends on a level hold (Codex m4_12; human interventions 40)

The human asked: "make 44 end with a hold where the text is completely horizontal".

- **Codex** (GPT-6.3 Astra, Extra High), resuming the hotel session: `scratch/codex/run_m4_12.sh`.
  - Brief `log/prompts/codex/m4_12_44_hold.md`, with the old frame 168 attached.
  - Its answer, verbatim: `log/codex/m4_12_44_hold_answer.md`. Events in `scratch/codex/m4_12.jsonl`.
  - 09:43 to 09:57.
- **The change** (`blender/hotel.py` `lamp_camera()`, new cues `SQUARE` 102 and `CARD_HOLD` 112):
  - Frames 1 to 50 as before.
  - From the light change, the camera's angle turns from its old view to the card's own, level by 102. Codex
    interpolated pitch and roll itself, since a look-at loses its up direction straight over the card.
  - The camera pushes in on an ease that settles at 112 with no overshoot.
  - From 76 the film gate narrows 32-fold while the camera backs off to keep the same field. At 102 it switches to an
    orthographic view of the same size, 0.300 m across, with no depth of field; that keeps the card's curled corners
    from bending the lines.
  - Still from 112 to 168. Its world matrix is identical throughout, rolled 4.7 degrees to match the card's.
- **Codex's measures** (`scratch/ho/hold/projection.csv`): over the hold's 57 frames, the ends of the first and last
  baselines and the card's edges differ by at most 0.0012 px at 1920x1080. The card is about 1382 x 829 px, with
  margins of 269 px at the sides and 125 px top and bottom.
- **Renders:**
  - CPU proof: `scratch/ho/motion44_hold/` at 640x360 and 16 samples, 129 s.
  - The final through `scripts/codex_gpu.sh render livetest_44_hold blender/hotel.py shot=44 frames=1:168 res=1920x1080
    spp=64 out=scratch/livetest/motion44_hold`, in two calls. The first was stopped by Codex's own command time limit
    after 76 frames (exit 143, 158 s); the second resumed (199 s).
  - Power over both calls (`log/render_logs/codex_livetest_44_hold_power.json`): 377 s, GPU 14.9 Wh, peak 238 W, video
    memory 3.9 GB; UPS 41.0 Wh. Wrapper log: `log/render_logs/codex_gpu.tsv`.
  - Codex copied the old render's frames 1 to 49 over its fresh ones, which differed by at most one level. It kept the
    fresh ones in `scratch/ho/hold/fresh_gpu/`.
- **Checked by the agent:**
  - The diff: no network, writes inside the repository only.
  - Frames 70 to 119, frame to frame:
    - the mean change falls smoothly from 5.9 at 76 to 0.05 at 112, through the switch at 102 (2.90, 2.52, 2.14);
    - sharpness carries straight through;
    - from 113 the frames are identical (a still camera on a still scene).
  - Frame 49 is byte-identical to the old render.
  - The strip `review/m4/hold_44.jpg` (Codex's: 1, 50, 56, 80, 102, 112, 140, 168): the lines level from 102.
- **In the cut:**
  - The old render moved to `archive/m4/44_before_hold/motion44/` (README).
  - The new one renamed to `scratch/livetest/motion44/`, where `scripts/livetest_cut.py` and `m4_cut.py` find it.
  - The live test's upload (`edit/livetest/`) still has the old 44 until it is made again.

## 109. 2026-12-24 — The tangerines against a generated reference (Codex m4_13; human interventions 40)

The human asked to "generate a reference image of a partially peeled tangerine and see if it can be used to improve the
rendered look". The reference is production log 107's `ref_tangerine`.

- **Codex** (GPT-6.3 Astra, Extra High), resuming the verse 1 session: `scratch/codex/run_m4_13.sh`.
  - Brief `log/prompts/codex/m4_13_tangerines.md`, with `ref_tangerine_s101`, `ref_tangerine_s103` and the old close-up
    `assets/gen/blender/m3/verse1_1080/p_tangerines.png` attached.
  - Its answer, verbatim: `log/codex/m4_13_tangerines_answer.md`. Events in `scratch/codex/m4_13.jsonl`.
  - 09:57 to 10:15.
- **The change** (`blender/lib/gr_puppet.py` `fruit()`; the library rebuilt, `assets/gen/blender/lib/puppet.blend`, the
  old one kept as `puppet_r1.blend`, which every M3 render came from):
  - **Rind:** finer oil-gland dimples, with depth, colour and roughness tied together, so the pores break up the sheen
    instead of each catching a highlight. Uneven orange, warmer shoulders, small blemishes, a dry brown stalk scar.
  - **Peel:** petals curling back on their own, ragged, 2 to 3 mm thick, with a porous white lining through the torn
    edge.
  - **Segments:** eleven modelled crescents with sunken seams, long juice sacs and subsurface scattering.
  - **Pith:** branching fibres across the segments, and broken fibres along the tears.
  - All of it is procedural, with no pixels from the reference. The rolling fruit's mesh, which sets its height on the
    table in 52, and every animation are unchanged.
  - Polygons: the fruit 322,384 → 287,602; the peeled one 236,032 → 201,250.
- **Renders** through `scripts/codex_gpu.sh` (`tgr_*`, 10 calls, in `log/render_logs/codex_gpu.tsv`):
  - tests, then the six views at 1920x1080 and 256 samples → `assets/gen/blender/m4/tangerine_r2/`: `p_tangerines`,
    `8_089`, `9_083`, `9a_227`, `52_041` and `52_062`;
  - 146 s in all, GPU 2.6 Wh, UPS 6.8 Wh (`log/render_logs/codex_tgr_*`); peak RAM 4.1 GB, video memory 4.4 GB.
- **Codex's checks:** the six renders' size, samples and green pixels; no fruit through another or through the glass;
  the M3 stills unchanged against their checksums.
- **Checked by the agent:**
  - The diff: geometry and shading only, no network or file access added.
  - `review/m4/tangerine_ab.jpg` (Codex's sheet, the old still beside the new in each view).
  - The close-up enlarged. The peel now has thickness, a white lining and petals turned back. The segments glow, with
    pith threads across them. The rind no longer catches a white highlight on every pore. The pith net is still more
    regular than the reference's, like crazed glaze, and the finest fibres vanish in the wide shots (Codex says the same).
- **Not yet in the picture:** verse 1's shots with fruit (8 to 12, 52 and the close-ups) are still M3's renders from the
  old library. Taking the new fruit means rendering them again; if the human keeps the old, `puppet_r1.blend` goes back.

## 110. 2026-12-24 — Her mattes by Codex (Codex m4_14; human interventions 40)

The human found "the masks rough throughout, but particularly noticeable on 7, 8, 47, 50", and asked to let Codex do
the masks once the generation problems were fixed.

- **Codex** (GPT-6.3 Astra, Extra High), a fresh session in the workspace sandbox, CPU only: `scratch/codex/run_m4_14.sh`.
  - Brief `log/prompts/codex/m4_14_mattes.md`; answer verbatim in `log/codex/m4_14_mattes_answer.md`; 10:15 to 10:41.
  - It wrote `scripts/codex_matte.py` (914 lines), a resumable matting pass over the picked takes:
    - SAM 3.1's masks decide what is hers;
    - a background estimate and soft colour matting set the edge;
    - flow both ways steadies it over time;
    - her colours are recovered with the take's background taken out.
  - Command: `timeout 1200 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 7 8 47 50 4 12 15 23 29 36`.
  - Output: `assets/gen/m4/matte/<take>/a_NNNN.png` (alpha) and `fg_NNNN.png` (her colours), by the take's frame from 0,
    with `meta.json`. 11 takes (both of 29's), 1,145 frames, 191 MB. 35.1 s, peak 2.13 GiB.
  - Codex's report: `review/m4/mattes_report.md`; its sheets: `review/m4/mattes_<shot>.jpg`.
- **Codex's measurements** (edge flicker; background left inside her edge), before and after:

  | Shot | Flicker | Background left |
  | --- | --- | --- |
  | 7 | 1.38 → 0.65% | 5.23 → 2.86% |
  | 8 | 2.58 → 1.53% | 4.55 → 4.59% |
  | 47 | 2.71 → 0.56% | 5.97 → 3.63% |
  | 50 | 2.80 → 1.41% | 5.69 → 4.66% |
  | All eleven pooled | 2.77 → 1.33% | 5.38 → 3.51% |

- **Repairs Codex made from the take's own frames:**
  - **8:** both cuffs, which the generated take erases in places, restored from take frames 184 and 23. This is why
    8's background figure rises; outside the cuffs it falls from 3.53 to 2.02%.
  - **47:** her cheek, from frames 21 and 106, and her shoulder, from 22.
  - **Weak still, by Codex's account:** fast gestures in 12 and 29; fingertips against the poster in 50; 36's wrist and
    its fading trouser leg.
- **Checked by the agent:**
  - `scripts/codex_matte.py` imports only the standard library, OpenCV, NumPy, SciPy and `m4_composite`. It writes only
    under `assets/gen/m4/matte/` and `review/m4/`; no network, no subprocesses.
  - Codex's sheets, and full-frame test composites (`scratch/m4matte_test.py`) of 7, 8, 47 and 50.
  - 8's cuffs through the whole shot. The restored cuffs hold from frame 1 to 177 and sit where the take's own do. The
    old composite lost them at 1 to 19 and 127 to 172, a bare wrist in a white sleeve.
  - 47 at 6 and 118: SAM's mask let the band's silhouette cut into her cheek; Codex's matte puts her face in front of it.
  - 7: the trousers are whole; the old cut to her trousers left them ghosted.
- **The composite takes them:** `scripts/m4_composite.py comp` uses Codex's alpha and colours where
  `assets/gen/m4/matte/<take>/meta.json` exists, as they are, with no closing, trouser cut, erosion or feather. LTX's
  704-row takes go at y 8. A new `--takes` option limits a run to named takes.
  - The eleven picked takes' composites and review videos moved to `archive/m4/comp_sam_mattes/`.
  - Remade, one command per take: `.venv/bin/python -I scripts/m4_composite.py comp <shot> --seeds <seed> --takes
    <take>` (`scratch/m4_comp110.log`). 29's opening first, as before, so the LongCat take lays over it.
- **Checks:** `scratch/m3rev/r4_check.py` on all eleven. The green pixels are the same count, box and frames as in
  the archived composites: the probe's LED in the plate (7, 23, 36, 47). At most one flash transition in any 24 frames.
- **For the human:** `review/m4/mattes_ab.mp4` (43.4 s), SAM's masks beside Codex's in each shot (7, 8, 47 and 50
  first), with the edit's sound: `.venv/bin/python -I scratch/m4matte_ab.py review/m4/mattes_ab.mp4 <takes>`.
- **Not yet:** 51's LongCat take has no Codex matte. 51 is being restaged (human interventions 41), and its new take
  gets one when it exists.

## 111. 2026-12-24 — The new tangerines in verse 1 and her plates (Codex m4_16; human interventions 41)

The human: "The new tangerines are good." Everything rendered with the old fruit is rendered again from the new library
(production log 109).

- **Codex** (GPT-6.3 Astra, Extra High), resuming the verse 1 session: `scratch/codex/run_m4_16.sh`.
  - Brief `log/prompts/codex/m4_16_tangerine_renders.md`, with its new close-up attached; answer verbatim in
    `log/codex/m4_16_tangerine_renders_answer.md`. 10:45 to 11:31.
  - No code changed in the repository: it rendered with `blender/verse1.py` and the plate scripts as they are.
  - GPU through `scripts/codex_gpu.sh`, 31 jobs (`log/render_logs/codex_tang5_*`): 37 min 9 s, GPU 58.5 Wh, UPS
    161.7 Wh. Two jobs were stopped and resumed. Peak RAM 3.1 GB, video memory 4.3 GB.
- **Rendered:**
  - **Verse 1's previews:** 8 (177 frames), 9 (173), 9a (283), 10 (96), 11 (70), 12 (115) and 52 (62), 976 frames at
    640x360 and 16 samples, in `scratch/v1/motion_r5/`. 11 and 12 show no fruit; they were rendered too, so verse 1
    comes from one scene. Codex notes that some older previews predate later approved fixes to the models and
    cameras; these come from the scene as it is now.
  - **Her plates:** 8 (177) and 12 (115) at 960x540 and 32 samples, in `assets/gen/blender/m4/plates/<shot>/motion_r2/`.
  - **8's depth again** in `depth_r2/` (565 pixels a frame changed); 12's depth and shadows kept. Every stand-in mask matched.
  - **One pixel changed by hand:** a clipped reflection on the microphone in 8's preview read as green, and was
    neutralised. The raw frames are in `scratch/tang/r5/chrome_raw/`.
  - Codex checked 2,651 files it was told to leave against their checksums: all unchanged.
- **Codex's sheet:** `review/m4/tangerine_renders.jpg`, the fruit at its largest in each shot and plate, old beside new.
- **Checked by the agent:**
  - The sheet: the new peel, rind and segments are in every fruit shot.
  - Plate 8 old against new at frames 1, 40, 80, 99, 130 and 170: the marionette and his pose are the same; the head
    differs only by render noise (a mean of 1.2 levels).
- **Into the cut:**
  - `scripts/m3_cut.py` lists `scratch/v1/motion_r5` first, so the cuts take the new previews for all seven shots.
  - Her composites take the newest plate folder by themselves. 8 and 12's, from production log 110, moved to
    `archive/m4/comp_old_tangerines/`, and were made again: `.venv/bin/python -I scripts/m4_composite.py comp 8
    --seeds 100 --takes m4_8_720p_gated_s100`; the same for 12 with `--seeds 101 --takes m4_12_s101`.
  - `scratch/m3rev/r4_check.py`: no green in either; at most one flash transition in any 24 frames.
- **Not yet:** the 1080 stills in `assets/gen/blender/m3/verse1_1080/` keep the old fruit. They are M3's review
  stills, not in the cut; verse 1's finals will be rendered from the new library.

## 112. 2026-12-24 — 51 restaged in four cuts: Codex's views (Codex m4_15; human interventions 41)

The human found 51 "unnatural as a whole" (human interventions 40) and chose the restaging in four cuts on the music
("51: do A", human interventions 41; plan question 53).

- **Codex** (GPT-6.3 Astra, Extra High), resuming the club session: `scratch/codex/run_m4_15.sh`.
  - Brief `log/prompts/codex/m4_15_51_restage.md`, with `review/m4/51_before.jpg` (two frames of each of the old eight
    cuts) attached. Answer verbatim in `log/codex/m4_15_51_restage_answer.md`, its report in `review/m4/restage_51.md`.
    11:31 to 13:12.
  - GPU through `scripts/codex_gpu.sh`, 18 jobs with the proofs (`log/render_logs/codex_reprise_*`): 75 min 13 s, GPU
    188.1 Wh, UPS 437.4 Wh. Peak RAM 15.8 GB, video memory 5.8 GB.
- **The four cuts** (`cuts_r2.json` beside both of 51's `cuts.json`; the old lists kept):

  | Frames | View | Codex's framing and action |
  | --- | --- | --- |
  | 1 to 77 | `51a` | As before, locked at 26 mm. Added 62 to 77: the fist comes down, the guest in the shawl finishes clapping, the last vowel carries on. |
  | 78 to 200 | `sing`, a new plate | Locked at 47 mm, three-quarter, to below her waist. The band plays on the curtain; the probe sits on its stand at the right, nearer the camera. |
  | 201 to 325 | `51f`, a new hybrid clip | 42 mm over her right shoulder, easing in past her cuff to end on the lit iris. Her figure leaves the frame at 289. |
  | 326 to 438 | `51b` | As before, locked at 52 mm. Added 388 to 438: a last two-armed cheer from bob51, moustache51 clapping, grey51 turning to laugh, then they settle standing. |

- **The watch** (263 mm on its chain) swings ±27.5° on the beat grid, two pulses each way, a cycle of about 1.95 s.
  The probe's head follows ±7.2°, about 2.6 frames late, and stays awake.
- **Her still for the singing cut:** the stand-in at 78 (`assets/gen/blender/m4/plates/51/sing/51_078_standin.png`),
  her right arm held out toward the probe with two turns of chain round her hand and the watch hanging still. Her
  marks are in `marks.json` (head at 727, 246 of 1920x1080).
- **Written:**
  - `51a`'s 62 to 77 and `51b`'s 388 to 438 in `assets/gen/blender/m4/51/motion/` and in their hybrid passes.
  - `plates/51/sing/` (123 frames).
  - `hybrid/51f/`, with its passes: beauty, depth, people (id 44, her stand-in; the watch and chain stay Blender's),
    ids and guides.
  - The hybrid manifest now holds 51a (1 to 77), 51f (201 to 325) and 51b (326 to 438, with 295 to 325 kept as a
    handle). The old one is `manifest_r1.json`, kept because the composite would otherwise find the old watch clips'
    picks before the cut list. The old plates and clips 51c to 51e are untouched.
- **Code:**
  - New: `blender/restage_51.py` (the sing plate and 51f), `blender/restage_review.py` (the sheet and manifest),
    `blender/lib/gr_reprise_check.py` (clearance checks).
  - Changed:
    - `blender/club_crowd.py`: 51a runs to 77.
    - `blender/club_hybrid.py`: an `extension` mode that renders only the new frames, with the banks outside each
      view hidden.
    - `blender/lib/gr_crowd_arms.py`: the extension's arm keys, and one elbow kept clear of the next sleeve.
    - `blender/lib/gr_hybrid_mattes.py`: 51f's command and its people note.
- **Codex's checks:**
  - No crossings in view; the swinging watch clears the probe by at least 145 mm.
  - Clasped hands in 13 crowd frames touch mesh to mesh, which reads as contact.
  - People masks match the ids in all 346 hybrid frames of the three views.
  - Green only in the probe's iris and status dome, after it took the green spill off the shell.
  - At most three bright-dark cycles in a second (six transitions in 24 frames, at the limit), as the dial passes the LED.
- **Checked by the agent:**
  - The code: Blender, NumPy and PIL only, writing under `assets/gen/blender/` and `scratch/`; no network, no
    subprocesses.
  - Codex's sheet `review/m4/restage_51.jpg`, and a strip of 51f every eighth frame. The watch crosses the lens from
    her hand on the beat; her sleeve and shoulder go out of frame at the left as the camera closes on the LED. The
    dial shows hands and marks, no numerals or words.
- **Next:**
  - Her singing still and LongCat take for 78 to 200.
  - The hybrid's people for 51a (made again through 77), 51b (from a new key at 326) and 51f.
  - Codex's matte for her new take, and the composite.

## 113. 2026-12-24 — 51's four cuts: stills, takes and picks; the composite's edge rows

The restaging the human chose (human interventions 41), from Codex's views (production log 112).

- **What came before** moved to `archive/m4/51_eight_cuts/` (its README lists it): 51b's old redraws at 295, the old
  51a and 51b takes and composites, her four LongCat takes for the old face cut with their composites and reviews, and
  the old `config/lipsync_m4_51.json`.
- **Code:**
  - `scripts/m4_composite.py`: 51 reads `cuts_r2.json` (`cuts51()`); `frame51()` takes each frame from the hybrid's
    beauty, the sing plate or the old plates; the watch is a prop; her head mark comes from the sing plate.
  - `scripts/livetest_cut.py`: 51 is assembled through `frame51()`.
  - `scripts/m4_hybrid.py`: a clip's frames keep to its manifest's first and last (51b's beauty has a handle at 295 to
    325).
  - `scripts/m4_masks.py`: a key can be on a plate's own folder (`51/sing:78`).
  - `scripts/m4_lipsync_configs.py`: 51's prompt (she holds the watch out toward the probe and sings to it) and still
    (`m4_51s`); it wrote `config/lipsync_m4_51.json` (shot frames 78 to 200, song 292.792 to 297.917 s).
  - Configs: `config/hybrid.json` (51b from a key at 326, with its last cheer; 51f new: from behind over her right
    shoulder, her face kept turned away), `config/clips.json` (`hyb_51a` to 77 frames, `hyb_51b`, `hyb_51f`),
    `config/stills.json` (`m4_51s` from the stand-in at 78; `hyb_51b`, `hyb_51f`). Prompts in `log/prompts/clips/`,
    `log/prompts/stills/` and `log/prompts/lipsync/m4_51.txt`.
- **Batch `m4_51_a`** (`flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_51_a '.venv/bin/python -I
  scripts/stills.py m4_51s hyb_51b hyb_51f' '.venv/bin/python -I scripts/m4_guided.py hyb_51a --seeds
  100,101,102,103'`): 1,090 s (stages 962 + 106 s); GPU 151.4 Wh, UPS 207.4 Wh (19 failed); free RAM never under 28.3
  GB; peak video memory 31,994 MiB.
- **Batch `m4_51_b`** (stills `hyb_51f --seeds 104,105,106,107`; `m4_guided.py hyb_51b --seeds 100,101,102,103`;
  `lipsync_test.py --seeds 100,101 --config config/lipsync_m4_51.json`; `m4_composite.py matte 51 --seeds 100,101`):
  2,081 s (273 + 126 + 1,541 + 113 s); GPU 305.0 Wh (the LongCat stage 240.4), UPS 409.2 Wh (22 failed); free RAM never
  under 21.3 GB; peak 32,026 MiB.
- **51f's LTX takes** ran as the second stage of batch `m4_wide` (production log 114): `m4_guided.py hyb_51f --seeds
  100,101,102,103`, 148 s, GPU 20.2 Wh.
- **Picks** (`config/picks.json`):
  - **`m4_51s` s100:** her face and mole closest to the reference. It was drawn through the narrow mask, so it is drawn
    again in production log 114, and the two LongCat takes made from it (`m4_51_720p_gated_s100`, `s101`) wait on that.
  - **`hyb_51b` s101:** s102 and s103 put the man with the moustache in front of her; s100's grey-haired man crouches.
  - **`hyb_51f` s104:** all of s100 to s103 kept a CG arm or the wrong hand; of s104 to s107, s105's hair is CG, s106's
    face turns to us and s107 has the wrong collar.
  - **51a, take s100** (`m4_hybrid.py comp 51a --seeds 100,101,102,103`): jitter at most 0.81, 0.85, 0.79 and 1.03 px;
    no green; no flash transitions. The guest in the shawl keeps her face best in s100 and s102.
  - **51b, take s100** (`comp 51b`): jitter at most 0.62, 1.42, 1.02 and 1.52 px; no green; no flashes. s103 washes
    out to a pale pink from 360; s100 to s102 keep her face and the red, and s100 moves least.
  - **51f, take s100** (`comp 51f`): s101 to s103 turn her face into profile at 215 to 230; s100 keeps it away, as the
    brief for the cut asks. Jitter median 0.33 px, the peak (36.9 px at 286) where her sleeve leaves the top of the
    frame and the band's black silhouette shows behind it; no green; 2 flash transitions in 24 frames, as the dial
    passes the LED.
  - The two check scripts (`scratch/hybrid_plan/jitter.py`, `hyb_check.py`) now skip frames outside a clip, for 51b's
    handle.
- **The composite's edge rows:** LTX's frame sits 12 px down in the hybrid composite and 8 px down in hers, and the rows
  above and below it came from Blender, so a person crossing the top or bottom edge showed a strip of the CG figure: 51f
  her sleeve, cuff and hand along the top at 260 to 285; the picked 15a a hand, 51a a guest's red, 25 a faint band; her
  LTX take of 50 (not picked) the plate beneath her jacket. `scripts/m4_hybrid.py` and `scripts/m4_composite.py` now
  mirror the take's own edge rows into them. 51f s100 was made again with it (the first one in
  `archive/m4/hybrid_edge_rows/`); the other picks are made again when the next reel is cut.
- **Next:** her singing still again through the wider mask, its LongCat takes, Codex's matte and 51's composite.

## 114. 2026-12-24 — Her stills drawn again through wider masks (human interventions 42)

The human found her "all too narrow still", 47 "missing her right arm entirely": "Look at her right arm (the one seen on
the left of the frame). Her elbow is missing." The agent had twice told them her arms were whole; it was wrong.

- **The cause** is in the stills, before any matte. `scripts/m4_masks.py` grew the stand-in's outline by 0.03 of the
  height (about 21 px at 720) for the redraw, and FLUX drew her inside it, the jacket's edge running along the mask's
  and her elbows folded into her sides; the takes carried that from the first frame. Codex's mattes drop an edge band of
  about 1,900 bright px a frame, SAM's about 3,400; neither drops an arm.
- **Twelve Months** (read only): its redraws gave an arm a generous box drawn from noise, kept the gap between arm and
  torso out of the mask, and checked a sleeve's width against the hand; its human had said "the arm is too narrow",
  "merging into the torso". Buy It On Margin was held in reserve, for if wider masks failed; they did not.
- **Code:** `scripts/m4_masks.py` gets `--tag` (written beside the default mask) and `--tight-below` (a plate row below
  which the default grow stays; 12's FIXED stencil at her feet stays outside).
- **Masks** (`.venv/bin/python -I scripts/m4_masks.py 4:1 7:1 8:1 12:1 15:1 23:1 29:1 36:1 47:1 50:1 51/sing:78 --grow
  0.09 --margin 0.35 --tag wide`, and 12 again with `--tight-below 790`): `assets/gen/stills/m4_masks/<key>_wide.png`,
  7.9 to 27.0% of the frame (47's 21.0%, 51's 20.1%), each with its `_wide_check.jpg`.
- **Stills** (`config/stills.json`: items `m4_<shot>w`, the old item with the wide mask; `m4_51sw80` the same at
  denoise 0.8):
  - Batch `m4_47w` (`stills.py m4_47w`): 218 s; GPU 26.8 Wh, UPS 39.4 Wh (2 failed). Three of four seeds drew both
    elbows.
  - Batch `m4_wide` (`stills.py m4_4w m4_7w m4_8w m4_12w m4_15w m4_23w m4_29w m4_36w m4_50w m4_51sw`, then 51f's LTX
    takes, production log 113): 2,142 s (1,972 + 148 s); GPU 288.1 Wh, UPS 411.7 Wh (36 failed); free RAM never under
    28.0 GB; peak 32,058 MiB.
  - Batch `m4_wide_b` (`stills.py m4_7w m4_36w m4_51sw --seeds 104,105,106,107`): 617 s; GPU 80.8 Wh, UPS 119.7 Wh (1
    failed); free RAM never under 29.7 GB.
  - Batch `m4_wide_c` (`stills.py m4_51sw80`): 194 s; GPU 23.9 Wh, UPS 34.6 Wh (2 failed); free RAM never under 31.7 GB.
- **Picks** (`config/picks.json`; `review/m4/wide_masks.jpg`, each old still beside the new):

  | Shot | Pick | Why |
  | --- | --- | --- |
  | 4 | `m4_4w` s102 | Arms at her sides, the jacket her own width; s103 turns away, s101 a cropped jacket. |
  | 7 | `m4_7w` s104 | Her face mature, full figure; s100 to s103 younger, headless or turned; s106 adds a man with a tray behind her. |
  | 8 | `m4_8w` s103 | Hands on hips, both elbows out; the mole. s102 headless. |
  | 12 | `m4_12w` s100 | Arms hang free of her sides; the stencil kept. |
  | 15 | `m4_15w` s100 | Her shoulders, the mole, her eyes down as before. |
  | 23 | `m4_23w` s102 | An envelope in each hand held out from her sides. |
  | 36 | `m4_36w` s104 | One hand raised, both elbows; s100's and s102's faces younger. |
  | 47 | `m4_47w` s103 | Both elbows, her hands at her waist with a card; the mole. |
  | 51 | `m4_51sw80` s100 | The watch held out toward the probe, her elbow bent, her face and mole as the old pick. At 0.9, seven of eight stills lost the raised watch the human chose for the cut. |

- **Kept:** 29 (its lip-sync still `m4_29c` was drawn through a generous mask from its composite, and she fills it with
  her elbows bent round the binoculars) and 50 (its new still is nearly the old picture: 8.9% of the mask's pixels move
  more than 40 levels).
- **Wired:** `config/clips.json` (`m4_7`, `m4_36`, `m4_12` take their stills from the new items; 7's and 36's hold masks
  the wide ones); `scripts/m4_lipsync_configs.py` (`STILL`: 4, 8, 15, 23, 47 and 51 from the new items), which wrote
  `config/lipsync_m4_{4,8,15,23,47,51}.json`.
- **Archived:** the takes, composites, Codex's mattes and reviews of 4, 7, 8, 12, 15, 23, 36 and 47, 51's two LongCat
  takes from `m4_51s`, and the six old LongCat configs, in `archive/m4/her_narrow_masks/` (3.3 GB; its README).
- **Started:** batch `m4_her_wide`, four takes each from the new stills (LongCat for 47, 8, 4, 23, 51, 15; LTX for 7, 36
  and 12) and their SAM mattes; logged when it ends. Codex's mattes (`scripts/codex_matte.py`) repair the old takes
  by frame (8's cuffs from 184 and 23, 47's cheek from 21 and 106), so the new picks need Codex again.

## 115. 2026-12-24 — Her takes from the wide-mask stills; the mole, the watch, 36's and 7's stills (human interventions 42)

- **Batch `m4_her_wide`** (production log 114; `scratch/m4_her_wide.log`, `log/render_logs/m4_her_wide_*`):
  - The command: `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_her_wide` with these stages:
    - `lipsync_test.py --seeds 100,101,102,103 --config config/lipsync_m4_<shot>.json` for 47, 8, 4, 23, 51 and 15;
    - `clips.py m4_7 m4_36 --seeds 100,101,102,103`;
    - `m4_guided.py m4_12 --seeds 100,101,102,103`;
    - `m4_composite.py matte 4 7 8 12 15 23 36 47 51 --seeds 100,101,102,103`.
  - Run: 12,386 s; GPU 1,876.9 Wh (mean 546 W, peak 586 W); UPS 2,468.1 Wh (86 samples failed). Free RAM never under
    20.9 GB; peak swap 5.6 GB; peak VRAM 31.3 GB; 35.8 GB free after the stop.
  - The stages: 47 2,050 s; 8 3,042 s; 4 1,062 s; 23 1,059 s; 51 3,026 s; 15 1,060 s; 7 and 36 175 s; 12 133 s; mattes
    737 s.
- **Composites** (CPU): `.venv/bin/python -I scripts/m4_composite.py comp 4 7 8 12 15 23 36 47 51 --seeds
  100,101,102,103`, 4 min 16 s (`scratch/m4_her_wide_comp.log`).
- **Checks** (`scratch/m3rev/r4_check.py`; sheets in `review/m4/her_wide/`):
  - Green only from the probe's LED in the plates: 7 at most 647 px, 36 238, 51 the lens cuts, the same in every
    seed. One exception, 12 s100: 4 px at frame 69, a dark glint on her black shoe, so 12 s100 is not picked.
  - Flash transitions: at most 3 in any 24 frames (51's own cuts); 2 in 8 s101; otherwise 0 or 1.
  - Her elbows now sit out from her body in 4, 8, 23 and 47, and 47's right arm is whole.
  - Her face and mole, by face crops of the raw takes (`faces_<shot>.jpg`): the mole holds in 4, 8, 15 and 51, and is in
    none of 23 or 47.
- **Not the same woman in 23 and 47:**
  - The stills picked in production log 114 (`m4_23w` s102, `m4_47w` s103) have no mole. That log said 47's had it;
    it did not (`stills_23_47_faces.jpg`).
  - Both items' s100 stills have the mole, both elbows and her face, and are the picks now (`config/picks.json`).
    `scripts/m4_lipsync_configs.py 23 47` pointed the configs at them.
  - The old takes, composites and reviews moved to `archive/m4/her_wide_no_mole/` (649 MB; its README).
- **Batch `m4_her_mole`** (`scratch/m4_her_mole.log`, `log/render_logs/m4_her_mole_*`):
  - Stages: `lipsync_test.py --seeds 100,101,102,103 --config config/lipsync_m4_47.json`, the same for 23, then
    `m4_composite.py matte 23 47 --seeds 100,101,102,103`.
  - Run: 3,291 s (47 2,029 s, 23 1,050 s, mattes 188 s); GPU 501.9 Wh; UPS 664.1 Wh (14 failed). Free RAM never under
    24.9 GB.
  - Composited (`m4_composite.py comp 23 47 --seeds 100,101,102,103`). The mole holds in every frame of all eight takes.
    Green only from the probe's LED; no flash transitions.
- **51 lost the watch.** The takes hold it out on its chain, the watch hanging a hand's length below her fingers
  (`51_matte_no_watch.jpg`). The matte kept a prop only if it touched her in the first frames, so the watch and chain
  fell outside it: the composites showed her hand holding nothing.
  - `scripts/m4_composite.py`: `PROPS["51"]` adds "gold chain". New `REACH`: in 51, a prop that starts within 150 px of her
    is hers if it covers under 2% of the frame (`PROP_MAX`), so the probe's round lens can't pass. The other shots keep
    the 12 px rule. Each prop's distance, size and verdict now print with the matte.
  - The SAM mattes, composites and reviews moved to `archive/m4/51_matte_no_watch/` (1.5 GB; its README).
- **36's still is broken:**
  - `m4_36w` s104, picked in production log 114, lost the top of her head into the curtain. Its takes carry that: a red
    patch over her hair in s101 and s102, a younger face where s100 regrows it (`36_heads.jpg`).
  - The item's other seven stills are headless (s101, s105, s107), empty (s103), younger (s102) or thin (s106). s100
    stands behind the microphone stand, which would cut her in two (`stills_36w.jpg`).
  - New item `m4_36w80`: denoise 0.8, as `m4_51sw80` kept 51's raised arm; her face described as in `m4_51sw80`; the
    stand beside her.
- **7's face is not hers.** `m4_7w` s104 drew a rounder face, a soft nose and dark burgundy hair, and its takes keep
  that (`7_12_still_heads.jpg`). New item `m4_7w80`: denoise 0.8, her face described.
- **Picks** (`config/picks.json` "takes"):

  | Shot | Take | Why |
  | --- | --- | --- |
  | 4 | s102 | Faces us throughout, calm, the mole; s101 turns away at the end, s100's mole faint. |
  | 8 | s103 | Turns her head to the puppet on her last words (frames 85 to 105), as the prompt asks, then back to us, hands on hips (`8_turn.jpg`); s102 turns after the words, s101 sweeps an arm away from it. |
  | 12 | s101 | All four drift to a rounder, wide-eyed face in the last 8 frames (`12_heads.jpg`); s100 least, but it has the shoe's glint. |
  | 15 | s100 | The mole throughout, her eyes down at the start and end. |
  | 23 | s100 | The four are close; the mole, both elbows, the envelopes held. |
  | 47 | s100 | Both arms whole, the cards fanned at her chest (`close_47.jpg`). s101 grows a jewelled necklace for 40 frames, s102 a white jabot, and s103's cards turn into a red blob. |

  7, 36 and 51 are not picked yet (below).
- **Started:**
  - Batch `m4_her_fix`, queued on the GPU lock behind `m4_her_mole`. Stages: `m4_composite.py matte 51 --seeds
    100,101,102,103`, then `stills.py m4_36w80 m4_7w80 --seeds 100,101,102,103,104,105,106,107`. Logged when it ends.
  - Its first matte found the watch (36 px from her, 0.20% of the frame) and the chain (touching her, 0.29%).
- **Next:** new takes of 7 and 36 from the new stills. Then Codex's mattes for the new picks: `scripts/codex_matte.py`
  repairs 8, 47 and 36 at the old takes' frames and coordinates, and has no 51.

## 116. 2026-12-24 — 51's watch kept; new stills and takes for 7 and 36; her last picks (human interventions 42)

- **Batch `m4_her_fix`** (`scratch/m4_her_fix.log`, `log/render_logs/m4_her_fix_*`), queued behind `m4_her_mole` on the
  GPU lock (`flock scratch/locks/gpu.lock scripts/comfy_batch.sh m4_her_fix …`):
  - `m4_composite.py matte 51 --seeds 100,101,102,103`: 314 s. In every take SAM found the watch (36 or 37 px from
    her, 0.20 to 0.22% of the frame) and the chain (touching her, 0.29 to 0.35%), and the matte kept both.
  - `stills.py m4_36w80 m4_7w80 --seeds 100,101,102,103,104,105,106,107`: 696 s, 16 stills, about 43 s each. Prompts in
    `log/prompts/stills/m4_36w80.txt` and `m4_7w80.txt`.
  - Run: 1,031 s; GPU 119.6 Wh; UPS 179.1 Wh (10 failed). Free RAM never under 19.8 GB.
- **51 composited** with the new mattes (`m4_composite.py comp 51 --seeds 100,101,102,103`):
  - The watch and chain are in all four (`review/m4/her_wide/comp_51.jpg`).
  - Checks unchanged: the LED only in the lens cuts; at most 3 flash transitions in any 24 frames.
- **The stills** (`review/m4/her_wide/stills_36w80.jpg`, `stills_7w80.jpg`, `36w80_zoom.jpg`, `7w80_zoom.jpg`):
  - `m4_36w80`:
    - s103 is empty, s105 boyish and s107 squashed. s100, s102 and s106 stand behind the microphone stand.
    - s104's hair is dark brown, a hand at her side.
    - **s101** stands beside the stand, one hand lifting toward it, a mature face, chestnut waves: the pick.
  - `m4_7w80`:
    - s100 and s106 are headless. s101 is a man-like face with a gold statuette; s103 turns her back, too large.
    - s104's hair is dark burgundy again, s105's bright red and younger; s107 is younger.
    - **s102** has chestnut-red hair and a longer face, standing by the microphone, both arms free: the pick.
  - `config/picks.json` "stills": `m4_7w80`, `m4_36w80`. `config/clips.json`: `m4_7` and `m4_36` take their stills from
    them (`_why_80`).
  - The takes from the old stills, their composites, reviews and sheets moved to `archive/m4/her_wide_stills_7_36/`
    (796 MB; its README).
- **Batch `m4_her_7_36`** (`scratch/m4_her_7_36.log`, `log/render_logs/m4_her_7_36_*`):
  - Stages: `clips.py m4_7 m4_36 --seeds 100,101,102,103` (175 s), then `m4_composite.py matte 7 36 --seeds
    100,101,102,103` (106 s).
  - Run: 302 s; GPU 32.2 Wh; UPS 43.9 Wh (15 failed). Free RAM never under 28.0 GB.
  - Composited: `m4_composite.py comp 7 36 --seeds 100,101,102,103`.
  - Checks: green only from the probe's LED (7 at most 647 px, 36 238, the same in every seed). Flash transitions at
    most 2 in any 24 frames; none in 7.
- **Picks** (`config/picks.json` "takes"; `review/m4/her_wide/close_7.jpg`, `close_36.jpg`, `faces_7_36.jpg`):

  | Shot | Take | Why |
  | --- | --- | --- |
  | 7 | s101 | Her face holds through the shot; she beckons with a raised hand at 19 to 37, then lowers it. s102's and s103's faces smear late in the shot; s100 doesn't beckon. |
  | 36 | s102 | Her hand lifts toward the microphone from 15 to 73, her face steady. s101 steps behind the take's own stand, and the matte cuts a red patch out of her face at 58 to 87; s100 turns to profile; s103 swings an arm out. |
  | 51 | s100 | Holds the watch still with her other hand at her side and a steady gaze, as the prompt asks, the mole throughout; s101 and s103 reach out with the other hand. |

- **Her picks are now complete:** 4 s102, 7 s101, 8 s103, 12 s101, 15 s100, 23 s100, 36 s102, 47 s100 and 51 s100, all
  from the wider masks. 29 and 50 keep theirs.
- **Next:** Codex's mattes for the nine new picks (`review/m4/mattes_before_wide.jpg`: SAM's edges on 47, 8, 51 and
  36).

## 117. 2026-12-24 — Codex's mattes for her wide-mask takes; the picked hybrids with their own edge rows

- **Codex** (GPT-6.3 Astra, Extra High), resuming its matte session (m4_14), workspace sandbox, CPU only:
  `scratch/codex/run_m4_17.sh`, 20:16 to 20:37.
  - Brief `log/prompts/codex/m4_17_mattes_wide.md`, with `review/m4/mattes_before_wide.jpg` attached (SAM's edges on
    47, 8, 51 and 36); answer verbatim in `log/codex/m4_17_mattes_wide_answer.md`.
  - Before it ran, its old sheets and report moved to `archive/m4/her_narrow_masks/review/` (README).
  - It changed `scripts/codex_matte.py` (+511 lines, now 1,396). Each authored repair and crop is now keyed to the
    take's SHA-256 rather than its filename, since the new takes reuse old names. None of the old cuff, cheek, shoulder
    or fingertip patches touch the new takes. New rules for the new takes:
    - 47: seals the card fan's seams;
    - 51: keys the watch and chain's gold against black, tracks the dial, and bridges the bow across her free hand at
      take 35 to 105;
    - 7: the hand over the stand at 10 to 19;
    - 12: the shoe tips at 69 to 77 and 103 to 107;
    - 36: drops the take's own stand and spans the wrist at 15 to 69 from frame 68.
  - Command: `timeout 900 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 47 8 51 4 7 12 15 23 36`.
  - Output: `assets/gen/m4/matte/<take>/` for the nine picks, 1,075 frames, 185 MB, plus `review/m4/mattes_<shot>.jpg`
    and `review/m4/mattes_report.md`. Clean run 35.65 s, peak 2.2 GiB. 29's and 50's mattes untouched.
  - Its run: 115 commands; 34.4 M input tokens (33.7 M cached), 84 k output.
- **Codex's measurements** (edge flicker; background left inside her edge; SAM's composite → Codex's):

  | Shot | Flicker % | Background left % |
  | --- | --- | --- |
  | 47 | 1.86 → 0.66 | 4.74 → 2.74 |
  | 8 | 2.61 → 1.57 | 4.92 → 2.92 |
  | 51 | 2.46 → 1.52 | 4.08 → 2.50 |
  | 4 | 2.58 → 1.07 | 3.79 → 2.49 |
  | 7 | 1.32 → 0.63 | 6.54 → 3.08 |
  | 12 | 5.63 → 4.61 | 7.03 → 3.85 |
  | 15 | 2.17 → 0.88 | 4.85 → 3.34 |
  | 23 | 2.26 → 0.39 | 4.68 → 2.71 |
  | 36 | 1.90 → 0.94 | 5.62 → 2.61 |
  | All nine pooled | 2.61 → 1.48 | 5.06 → 2.94 |

  - 47: her right elbow (screen left) averages 99.55% opacity over the shot, never under half.
  - 51: the chain's summed width 18.44 → 8.35 px (SAM's halo gone); its change frame to frame 0.71 → 0.09 px; the dial
    joined to her hand in all 205 take frames.
  - Weak still, by Codex's account: 12's fast shoes and floor shadow; 7's blurred hand crossing the stand; a possible
    thin seam at 36's wrist where the plate's microphone hides her grip.
- **Checked by the agent:**
  - The diff adds only `hashlib`. No new writes beyond `assets/gen/m4/matte/` and `review/m4/`; no network,
    subprocesses, git, installs or deletes among its 115 commands.
  - It reported no repository text acted on as an instruction.
  - Its sheets of 47, 51, 36 and 8:
    - 47's cards and both elbows clean;
    - 51's chain without SAM's pale outline;
    - 8's arm gaps open through the turn;
    - 36's hand at the microphone, lost in SAM's matte, back, though pale and thin where it crosses the stand.
- **The picked hybrids made again with their own edge rows** (production log 113), before her composites, since 7's
  and 51's lie over them:
  - The 18 old composites and review videos moved to `archive/m4/hybrid_edge_rows/` (README). The script overwrites
    rather than skips.
  - `scratch/hybrid_edge/run.sh` (log `scratch/hybrid_edge/run.log`), one clip at a time: `nice scripts/capped.sh 14
    .venv/bin/python -I scripts/m4_hybrid.py comp <clip> --seeds <seed>`, or `--mix 104,104` for 25 and `--mix
    103,105,105` for 35.
    - Order: 7, 51a to 51e, 3, 5, 14, 15a, 15b, 22, 25, 32, 33, 35, 54 and 55. 51f was made with the fix in 113.
    - 20:17 to 20:38. 18 to 38 s each, except 22's carry (538 s), 35's (152 s) and 25 (65 s). Peak RSS 5.4 GB (35).
  - Against the old frames (every 7th): rows 12 to 1067 match exactly, except in 3's and 35's carried frames. There the
    motion blur samples the rows that changed: 3 by at most 6 levels, 35 at its whips (frames 154 to 176 and 188 to
    205) by up to 158 at the bottom edge. Side by side the two look the same (`scratch/hybrid_edge/35_172.jpg`).
- **Her composites on Codex's mattes:**
  - The nine picks' SAM composites and review videos moved to `archive/m4/comp_sam_mattes_wide/` (README).
  - Remade one take at a time (`scratch/m4_comp117.sh`, log `scratch/m4_comp117.log`): `.venv/bin/python -I
    scripts/m4_composite.py comp <shot> --seeds <seed> --takes <take>` for 47 s100, 8 s103, 51 s100, 4 s102, 7 s101,
    12 s101, 15 s100, 23 s100 and 36 s102, each "Codex matte".
  - 4 failed on the first pass: a child process read the loop's input and ate its line. Rerun with input from
    `/dev/null`; the others' lines were whole.
  - Checks (`scratch/m3rev/r4_check.py`): green, blue and flash transitions the same as on SAM's mattes. Green only
    from the probe's LED; at most 3 flash transitions in any 24 frames (51's cuts).
  - Whole frames: `review/m4/her_wide/comp_codex.jpg`, two frames of each. Her figure is whole in all nine, both arms
    clear of her sides; 7's and 51's crowd cuts lie over the new hybrids.
- **Next:** the reels again (the cut to the music, her shots, the hybrids, and one gate reel with everything to review).

## 118. 2026-12-24 — The M4 gate, second look: the cut, her takes, the hybrid and one reel (human interventions 40 to 42)

Everything the gate's notes asked for is in (production log 107 to 117), so the reels were made again for the human.
No GPU in this entry.

- **The first gate's reels** (`m4_gate_reel.mp4` and its 720p copy, `m4_cut.mp4` and its 720p copy, `m4_her.mp4`,
  `m4_her_29_50.mp4`) moved to `archive/m4/gate1_reels/` (README), with copies of the two indexes.
- **The continuous cut:** `nice .venv/bin/python -I scripts/m4_cut.py` → `review/m4/m4_cut.mp4` (8,895 frames, 158.1 MB)
  and `m4_cut.txt` (log `scratch/m4_cut117.log`).
  - Against the first gate's index:
    - 3, 22 and 35 are the carry takes;
    - 4, 8 and 36 the new picks, and the rest of her shots the new takes under their old names;
    - 9 to 11 and 52 carry the new tangerines (`motion_r5`);
    - 44 is the level hold, at the same path (production log 108);
    - 51 is the four cuts.
- **Her takes:** `scripts/m4_review.py` changed in two ways:
  - Its label now says which edge each take has: "Codex matte" or "SAM mask". Only the picks have Codex's.
  - It no longer marks `m4_4_720p_gated_s102` rejected. Production log 86 rejected the first take of that name, for green
    on her teeth; that take is archived, and the new one of the same name has no green (production log 117).
  - `.venv/bin/python -I scripts/m4_review.py` → `review/m4/m4_her.mp4` (11 shots, 61.6 s).
- **Her figure, before and after:** `scratch/m4wide_ab.py` (new, after `scratch/m4matte_ab.py`) →
  `review/m4/her_wide_ab.mp4` (8 shots, 34.8 s, 1920x600):
  - before: the composites the human last saw (`archive/m4/her_narrow_masks/comp/`);
  - after: the new picks, both on Codex's mattes, with the edit's sound;
  - order 47, 7, 8, 4, 12, 15, 23, 36.
- **Seen in it: 47's new take draws her smaller.**
  - Her head in the SAM matte is 108 px wide against the old take's 129, steady through both takes, so about 16%
    smaller; 23, from the same camera, is about 7% larger.
  - The still drew her so: `review/m4/her_wide/standin_vs_still.jpg` shows each shot's stand-in beside its new still.
    The CG stand-in's head is large, and every still draws her a little smaller than it; 47's by the most.
  - Left as it is and noted on the reel's card for the human to judge.
- **Her face across the picks:** `review/m4/her_wide/faces_all.jpg`, her face cut from each picked composite (crop
  from Codex's matte) beside `hyp_a_s100`.
  - The mole shows in 8, 23, 29, 47, 50 and 51.
  - 7 and 36 are wide shots, her face small and turned; 36's hair reads browner.
- **The hybrid, as picked:** `TMPDIR=$PWD/scratch .venv/bin/python -I scratch/hybrid_plan/reel.py
  review/m4/hybrid_reel_r3.mp4 3:s100-carry 5:s101 7:s100 14:s100 15b:s102 15a:s102 22:s103-carry 25:m104-104 32:s100
  33:s101 35:m103-105-105-carry 51a:s100 51f:s100 51b:s100 54:s100 55:s100` (96.9 s).
  - 51c to 51e are no longer in the hybrid manifest (production log 112). Their picks stay in `config/picks.json` but
    nothing reads them; they are left out of the reel.
- **The reel:** `scripts/m4_gate2_reel.py` (new, copied from `m4_gate_reel.py`):
  - Each card's top line names its source.
  - Clips are fitted whole, keeping their shape.
  - Parts A to F are the notes (human interventions 40 to 42) and what was done:
    - A: her figure (the A/B, the masks, the stand-ins);
    - B: Codex's matte sheets of 47, 51, 8 and 36;
    - C: her faces;
    - D: 51 twice;
    - E: the carry A/B and 22's hair;
    - F: 44's hold.
  - Then questions 44 to 52 again, with the new her-takes and hybrid reels.
  - `nice .venv/bin/python -I scripts/m4_gate2_reel.py` → `review/m4/m4_gate2_reel.mp4` (10 min 22 s, 1920x1080,
    104.0 MB, 17 chapters) and `m4_gate2_reel.txt`; pieces in `scratch/m4reel2/`.
  - Looked at: the opening card, card A, the A/B in its frame, card B, the faces sheet, 44's strip and the closing card.
- **To send** (`scratch/m4gate2_720/run.sh`): two-pass HEVC at 1280x720, `hvc1`, chapters kept.
  - The reel at 280 kbps with AAC at 96 kbps, so that it stays under 30 MiB: `review/m4/m4_gate2_reel_720p.mp4`
    (24.9 MiB, 622.3 s, 17 chapters).
  - The cut at 500 kbps with AAC at 128 kbps, as before: `review/m4/m4_cut_720p.mp4` (27.5 MiB, 370.6 s, 15 chapters).
  - In both, picture and sound end within 20 ms of each other. Looked at: the faces sheet in the 720p reel.
- `docs/plan.md`: the M4 row "At the gate again", and the second look under question 52.

## 119. 2026-12-24 — 25 carried, 51 sung from the right seconds and matted on her own outline, 54's keys from one (human interventions 43)

The human's four notes on the second look's cut, each found in the frames, then fixed. One GPU batch (`m4_n43`), one
Codex run (m4_18), the rest on the CPU.

- **25's flicker.**
  - Measured with `scratch/n43/flicker.py` (new): the camera's motion per frame, and how much the people change from
    frame to frame once Blender's own motion is taken out, against the same measure on Blender's beauty.
    - `m104-104`: the camera moves 3 to 17 px a frame (half size); the people change by a median of 1.76 against
      Blender's 0.59, and by 2 to 4 at frames 58 to 97. Position jitter is low (`jitter.py`, median 0.45 px): the
      flicker is LTX redrawing them every frame, as 3 and 35 were before the carry.
  - The carry, as 3, 22 and 35 have it (decisions 45): `config/hybrid.json` 25 `"carry"`, frames 1 to 125, anchors
    key 1, LTX 25, LTX 49, key 73, LTX 99, key 125, chained flow, motion blur.
    - `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_hybrid.py comp 25 --mix 104,104` →
      `assets/gen/m4/hybrid/25/m104-104-carry/`, `review/m4/hybrid_25_m104-104-carry.mp4` and `_full.mp4` (peak RSS
      9.5 GB; log `scratch/n43/comp25b.log`).
    - A first run carried 2 to 124 only and jumped at 125 (jitter 4.7 px); the carry now covers the whole clip.
  - After: the people change by a median of 0.48 against Blender's 0.59; jitter median 0.18 px, at most 1.07. No green
    beyond Blender's; 1 flash transition in 24 frames (`hyb_check.py`). Seen at frames 30, 62, 70, 90 and 118 against
    the old take (`scratch/n43/25_carry.jpg`): the same people, softer where the camera moves fastest, and the man's face at 30 darker than LTX drew it.
  - `config/picks.json` `hyb_25`: `m104-104-carry`.
- **51's lip-sync.**
  - Cause: `scripts/lipsync_test.py` cached its cut of the song under the clip's id alone and skipped the cut when the
    file existed. 51's cache was made on 2026-12-23 for the eight-cut 51 (song 295.792 to 303.958 s). When 51 was
    restaged its config moved to 292.792 to 297.917 s, and the old cut was used: every take sang the song from 3.0 s
    later than where it is laid, and ran 205 frames instead of 128.
  - Fix: the cache is named for what it holds, the span and a hash of span, voice, stems and song
    (`lipsync_<id>_<start>-<end>_<hash>_<name>.wav`), and each clip is checked against the span's length (a mismatch
    stops the run). Every other shot's cached clips were checked by length and by sample against a fresh cut: only 51's
    was stale.
  - The four stale takes, their SAM mattes, composites, Codex's matte of s100, their review videos and the stale audio:
    `archive/m4/51_lipsync_stale_audio/` (README).
  - New takes, stage 1 of the batch: `lipsync_test.py --seeds 100,101,102,103 --config config/lipsync_m4_51.json` →
    `assets/gen/lipsync/longcat/m4_51_720p_gated_s100` to `s103` (129 frames at 25 fps each), from
    `audio/test/lipsync_m4_51_292.792-297.917_743245_{lead,lead_gated,song}.wav` (5.125 s). Their SAM mattes, stage 2:
    `m4_composite.py matte 51 --seeds 100,101,102,103` (the watch and chain kept as hers in all four).
  - Checked by eye (`scratch/n43/51_mouths.jpg`, her mouth every fourth frame under the voice's loudness): in all four
    her mouth is closed on the quiet first frame and narrows on the dips at take frames 44 to 48 and 104 to 108. An
    automatic measure (`scratch/n43/lipcheck.py`, mouth darkness against loudness) could not tell good sync from bad:
    it failed on the stale take against its own audio, since she sings almost without a break and her face is small.
    It is not used.
  - Composited on SAM's mattes (`m4_composite.py comp 51 --seeds 100,101,102,103`) and compared
    (`scratch/n43/51_fig.jpg`): all four keep her face, mole, hand and watch. **s102 picked:** its mouth follows the
    line most distinctly, through the loud phrase at the end where s100 and s101 close early.
    `config/picks.json` `m4_51`: `m4_51_720p_gated_s102`.
- **51's mask in the watch cut (51f, 201 to 325).**
  - Cause: the hybrid lays LTX's people inside Blender's people mask (the stand-in, grown 8 px). LTX drew her sleeve's
    lower edge a little lower than the stand-in's, so the mask cut her sleeve straight along its lower edge and laid
    Blender's background against it, and left a soft halo at her back.
  - `scripts/m4_hybrid.py` gains an `own` step and a config option `"own_matte"`:
    - `own <clip> --seeds`: SAM 3.1 tracks "woman" in each of the clip's LTX takes; of the women it finds, the one that
      overlaps Blender's people most in the take's first frame → `<take>_matte.npz` beside the take. GPU, in
      `comfy_batch.sh`; existing mattes are skipped.
    - With `"own_matte": true` (51f), `comp` lays LTX's people inside Blender's mask and the take's own matte together,
      and writes to `<tag>-own`.
  - Stage 3 of the batch: `m4_hybrid.py own 51f --seeds 100,101,102,103` (4 women found per take; the chosen one covers
    230,000 px of Blender's people at 201). Then `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_hybrid.py
    comp 51f --seeds 100` → `assets/gen/m4/hybrid/51f/s100-own/` (log `scratch/n43/comp_51f_54.log`).
  - Seen (`scratch/n43/51f_own.jpg`, `51f_own_diff.jpg`, `51f_hand.jpg`): 5,000 to 7,000 px a frame change at 230 to
    268, all at her outline: the sleeve's lower edge whole, her back's edge clean. Movement measures unchanged; no
    green beyond Blender's; 2 flash transitions in 24 frames.
  - `config/picks.json` `hyb_51f`: `s100-own`.
- **Codex's matte for 51's new take** (m4_18, resuming the matte session):
  - Brief `log/prompts/codex/m4_18_mattes_51.md`, with `review/m4/mattes_before_51_n43.jpg` (SAM's matte on s102 over
    the plate, with her hand and the watch enlarged); run `scratch/codex/run_m4_18.sh` (22:30 to 22:41); answer
    `log/codex/m4_18_mattes_51_answer.md`.
  - It added a profile for the new take's checksum (`51w_s102`) to `scripts/codex_matte.py`, keeping the old take's.
    Repairs: the shoulder where a player meets it (take frames 36 to 55), her free fingers across the bow (105 to 114),
    the player behind her curls (110 to 128).
  - → `assets/gen/m4/matte/m4_51_720p_gated_s102/` (129 alpha and colour pairs), `review/m4/mattes_51.jpg`, and a
    section in `review/m4/mattes_report.md`. Its measures, SAM against its matte: edge flicker 3.12% to 1.45%;
    background left at her edge 4.38% to 2.71%; the chain 20.2 px wide to 8.5, changing 0.75 px a frame to 0.08; the
    watch joined to her hand in all 129 frames. It says the rebuilt fingertips stay a little soft.
  - Checked: it wrote only `scripts/codex_matte.py`, the matte folder, its sheet and the report; it says it acted on
    no text in the repository as an instruction. Its sheet seen: the pale fringe at her hand and jacket gone.
  - Her composite on it, with 51f's new frames: `nice scripts/capped.sh 14 .venv/bin/python -I
    scripts/m4_composite.py comp 51 --seeds 102 --takes m4_51_720p_gated_s102` → `assets/gen/m4/comp/
    m4_51_720p_gated_s102/` (123 frames laid, Codex matte), `review/m4/m4_51_720p_gated_s102_move.mp4`. 51f's frames
    match `s100-own`. `r4_check.py`: the green is the probe's LED (no green pixel beyond the old composite's); 3 flash
    transitions in 24 frames.
- **54's hair.**
  - Cause: the three key stills drew the man at bottom right three ways (dark and slicked at key 1, lighter brown at
    97, grey at 193), and LTX went from one to the next.
  - `config/hybrid.json` 54 `"key_warp": true` (as 22, production log 104), and `m4_hybrid.py warp 54`: keys 97 and
    193 are key 1 moved by Blender's motion (the people moved a mean of 90.6 and 89.9 px) →
    `assets/gen/stills/hyb_54_k097_far/hyb_54_k097_far_warp.png` and `hyb_54_k193_far/hyb_54_k193_far_warp.png`. Seen
    against Blender's frames and the old keys (`scratch/n43/54_warp.jpg`). `config/picks.json` stills
    `hyb_54_k097_far` and `hyb_54_k193_far`: the warps.
  - Stage 4 of the batch: `m4_guided.py hyb_54 hyb_54_p2 hyb_54_p3 --seeds 102,103,104,105`; then `nice
    scripts/capped.sh 14 .venv/bin/python -I scripts/m4_hybrid.py comp 54 --seeds 102,103,104,105` →
    `assets/gen/m4/hybrid/54/s102` to `s105`.
  - Seen (`scratch/n43/54_hair.jpg`, `54_left.jpg`, `54_man.jpg`): his hair stays dark through all 300 frames in all
    four; the woman at left holds across both joins. His lightness in the old take ran L 6 to 21 against Blender's 8
    to 16; in the new takes from 4 to between 13 and 16. Jitter median 0.19 to 0.21 px, at most 1.16; no green; no flashes. s103's
    raised hand smears at 250 to 270.
  - **s102 picked** (the cleanest raised fist, the least jitter). `config/picks.json` `hyb_54`: `s102`.
- **The batch:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_n43 …` (four stages above; log
  `scratch/m4_n43.log`; `log/render_logs/m4_n43_*`): 2,648 s; GPU 389.0 Wh (mean 529 W, peak 584 W, VRAM peak
  31.9 GB), UPS 515.4 Wh (mean 703 W, peak 882 W); lowest available RAM 23.4 GB, swap peak 5.7 GB. Stages: lip-sync
  2,036 s, SAM mattes 193 s, own mattes 63 s, LTX 328 s.
- **The cut again:** the second look's cut (`m4_cut.mp4`, its 720p copy and `m4_cut.txt`) moved to
  `archive/m4/gate2_cut/` (README). `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_cut.py` →
  `review/m4/m4_cut.mp4` (8,895 frames, 157.8 MB) and `m4_cut.txt` (log `scratch/m4_cut119.log`). Against the second
  look's list only 25 (`m104-104-carry`), 51 (`m4_51_720p_gated_s102`) and 54 (`s102`) changed.
- **Before and after:** `scratch/n43/ab.py` (new, after `scratch/m4wide_ab.py`) → `review/m4/n43_fixes_ab.mp4` (36.0 s,
  1920x1080, 14.3 MB): 25, 51 and 54 as the human last saw them beside the new ones, whole on the top row, and on the
  bottom row the place each note is about (25's middle at full size; 51's face and hand at 2.25 times while she sings,
  her arm and the watch after; 54's bottom right), with the edit's sound. Looked at: a frame of each part.
- **To send** (`scratch/m4cut3_720/run.sh`, as production log 118): `review/m4/m4_cut_720p.mp4` (27.5 MiB, 370.6 s,
  15 chapters; picture and sound end within 20 ms of each other). The film is sent as it is.
- `docs/plan.md`: the M4 row, and the third look under question 52.
- New check tools in `scratch/n43/` (not tracked): `flicker.py`, `lipcheck.py` (not reliable, above), `ab.py`.

## 120. 2026-12-25 — 51's watch cut from two keys, 55's key from 54's last frame, the soft edges measured (human interventions 44)

The human's three notes on the third look, each found in the frames. Two GPU batches (`m4_n44a`, `m4_n44b`), the rest
on the CPU.

- **51: "the hypnotist's face got cut off entirely".**
  - Found in the watch cut (51f, shot frames 201 to 325; `scratch/n44/c51/sheet.jpg`, `f_head.jpg`, `rows.jpg`): as
    the camera pushes forward past her right shoulder, Blender's stand-in keeps her head in the frame's top-left corner,
    in profile, until about 257 (its people mask in the top-left 500x200 px: 74,000 px at 233, 13,000 at 257), but LTX
    turned it into dark hair or a band member from about 236, and the composite laid that dark shape where her face
    is. All four takes from the one key do the same (`scratch/n44/c51/takes.jpg`), so another seed would not mend it.
  - A second key at 241, before LTX loses her: `config/hybrid.json` 51f `"keys": [201, 241]`, and
    `m4_hybrid.py plan 51f` → stills item `hyb_51f_k241` (near tier, denoise 0.75, refs `hyb_a` and key 201's pick) and
    the guided entries `hyb_51f` (201 to 241) and `hyb_51f_p2` (241 to 325).
  - Key 201's pick moved by Blender's motion, as 54's keys (`m4_hybrid.py warp 51f`: a mean of 305 px on her in one DIS
    step; and frame by frame, `scratch/n44/chainwarp.py`) pulled the band's dark silhouette behind her into her head
    both ways (`scratch/n44/51f_k241.jpg`, `51f_k241_chain.jpg`). So key 241 is redrawn.
  - Batch A, stage 1: `stills.py hyb_51f_k241 --seeds 100,101,102,103` (about 92 s each). Seen
    (`scratch/n44/51f_k241_seeds.jpg`, `51f_k241_close.jpg`): all four draw her head in profile at the corner; in s100
    and s102 a band silhouette crosses her cheek or mouth. **s103 picked:** its red waves are the nearest to key 201's,
    and nothing crosses her profile. `config/picks.json` stills `hyb_51f_k241`: `hyb_51f_k241_s103`.
  - The one-key takes, their mattes and composites, 51's whole composite as cut and the review videos moved to
    `archive/m4/51f_one_key/` (README), with the two warps.
  - Batch B: `m4_guided.py hyb_51f hyb_51f_p2 --seeds 104,105,106,107`, then `m4_hybrid.py own 51f --seeds
    104,105,106,107` (3 women found in each first segment, 4 in each second; the chosen one covers 230,000 px of
    Blender's people at 201 and 244,000 at 241). Then `nice scripts/capped.sh 14 .venv/bin/python -I
    scripts/m4_hybrid.py comp 51f --seeds 104,105,106,107` → `assets/gen/m4/hybrid/51f/s104-own` to `s107-own` (log
    `scratch/n44/comp51f.log`).
  - Seen (`scratch/n44/51f_heads.jpg`, `51f_late.jpg`, `51f_join.jpg`): in all four her red hair, ear, earring, jaw and
    profile stay in frame through 241 and leave with Blender's at about 250; the join at 241 does not jump. s106 draws
    a dark streak along her jaw at 245 to 250; s104 a dark outlined shape at top left at 286.
  - Checks: jitter median 0.77 to 0.94 px; the peaks (18 to 27 px) at 275 to 286 are the last strip of her sleeve
    leaving the frame's top-left. Green on her beyond Blender's: 174 to 248 px at 223 to 228, the probe's own dome LED
    where LTX's frame lies under her sleeve's outline (`scratch/n44/51f_green.jpg`): the LED, not green in the set.
    2 flash transitions in 24 frames.
  - **s105 picked** (the least jitter, no streak). `config/picks.json` `hyb_51f`: `s105-own`.
  - 51 composited again: `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_composite.py comp 51 --seeds 102` →
    `assets/gen/m4/comp/m4_51_720p_gated_s102/` (log `scratch/n44/comp51.log`). Against the archived one, frames 1 to
    200 and 289 to 438 are identical and 201 to 288 changed (after 288 her arm has left the frame); frame 233 matches
    the hybrid's pick scaled to 1280x720 (mean difference 0.17).
- **55: "54's head is now correct, but it changes when it goes to 55".**
  - 55 continues 54's camera across the cut, with the same guest at bottom right (Blender's `moustache51`, id 21 in
    both). 55's own key drew him with lighter, greyer hair (`scratch/n44/c5455.jpg`, `55_key.jpg`).
  - `scripts/m4_hybrid.py` gains a `follow` step and a config option `"follow"`: the clip's first key is the picked
    composite of the clip whose camera it continues, at the frame named, each figure that both clips' ids name moved
    onto its outline here (an affine transform by ECC between the two id masks, started from their centroids and
    areas), inside that outline (grown 8 px, feathered 6 px) over this clip's beauty frame.
  - `config/hybrid.json` 55 `"follow": {"clip": "54", "frame": 300}`; `m4_hybrid.py follow 55`: moustache51 moved
    from 54's `s102` at 300 by scale 0.996, shift (+15.9, +21.7) px, the outlines overlapping 0.988 after the move →
    `assets/gen/stills/hyb_55_far/hyb_55_far_follow54.png`. `config/picks.json` stills `hyb_55_far`: that.
  - Batch A, stage 2: `m4_guided.py hyb_55 --seeds 102,103,104,105`; then `nice scripts/capped.sh 14 .venv/bin/python
    -I scripts/m4_hybrid.py comp 55 --seeds 102,103,104,105` → `assets/gen/m4/hybrid/55/s102` to `s105` (log
    `scratch/n44/comp55.log`).
  - Seen (`scratch/n44/55_takes.jpg`): in all four his hair is 54's dark hair from 55's first frame until his head
    sinks below the frame at about 90; the old take's was lighter and greyer. Jitter median 0.28 to 0.35 px; the peaks
    (2.55 to 10.4 px; the old take's 10.4) at 69 to 74 are his raised fist entering at the right edge
    (`scratch/n44/55_jit.jpg`). No green on the people beyond Blender's; no flashes.
  - **s105 picked** (the lowest peak, 2.55 px). `config/picks.json` `hyb_55`: `s105`.
- **"Everywhere else, the masks seem very soft."**
  - Measured (`scratch/n44/edges.py`, the width of the alpha's 10 to 90% band): her composites, on Codex's mattes at
    1280x720, 2.9 to 4.5 px (about 4 to 7 px once the cut scales them to 1080p); the crowd hybrids' mask, grown 8 px
    past Blender's outline and feathered 6 px at 1920x1080, 15.9 px, centred 8 px outside the stand-in.
  - At full size (`scratch/n44/halo2.jpg`, 33 and 14 at frame 40) the people themselves are soft beside Blender's
    sharp lamps and tables: LTX draws them at 1280x704, scaled 1.5 times into Blender's 1920x1080 room. Her shots are
    1280x720 throughout, over plates rendered at 960x540. And the copy sent was 720p at 500 kbps (HEVC), to fit the
    30 MiB limit, against 3.4 Mbps for the 1080p cut.
  - Not changed at this gate. Proposed for M6's finals (`docs/plan.md` question 55): every generated source upscaled
    x2 before the composite, as Twelve Months did (SeedVR2 7B sharp, its decisions 35, about 3.2 s a frame there;
    `seedvr2_7b_sharp` and `ltx-2.3-spatial-upscaler-x2` are installed in ComfyUI), then the mattes at full size and the
    hybrids' grow and feather brought in on the people's own SAM outlines (as 51f). A test on one hybrid and one of her
    shots is offered now.
- **The batches:** `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_n44a …` (log `scratch/m4_n44a.log`;
  `log/render_logs/m4_n44a_*`): 524 s; GPU 72.6 Wh (mean 499 W, peak 579 W, VRAM peak 31.3 GB), UPS 99.0 Wh (mean
  671 W, peak 765 W); lowest available RAM 27.0 GB, swap peak 6.0 GB; stages: stills 377 s, LTX 125 s. `m4_n44b` (log
  `scratch/m4_n44b.log`): 242 s; GPU 25.2 Wh (mean 375 W, peak 577 W, VRAM peak 31.2 GB), UPS 38.5 Wh (mean 578 W,
  peak 900 W); lowest available RAM 27.4 GB, swap peak 6.0 GB; stages: LTX 146 s, own mattes 72 s. RAM back to 35.6 GB
  after each.
- **The cut again:** the third look's cut (`m4_cut.mp4`, its 720p copy and `m4_cut.txt`) moved to
  `archive/m4/gate3_cut/` (README). `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_cut.py` →
  `review/m4/m4_cut.mp4` (8,895 frames, 158.0 MB) and `m4_cut.txt` (log `scratch/m4_cut120.log`). Against the third
  look's list only 55's line changed (51 keeps its take's name; its frames 201 to 288 are new).
- **To send:** `scratch/n44/ab.py review/m4/n44_fixes_ab.mp4` (11.9 s, 1920x1080, 4.9 MB): 51f, then 54's last two
  seconds into 55, before beside after, the bottom row the place each note is about at full resolution. And the cut's
  51 to 55 at full size, so the edges are not judged through the 500 kbps copy: two-pass x264 at 5 Mbps from
  `m4_cut.mp4`, 294.583 s for 39.042 s → `review/m4/m4_cut_51to55_1080p.mp4` (937 frames, 25.4 MB). The 720p copy of
  the whole cut is not made again: nothing outside 51 and 55 changed.
- Contact sheets kept: `review/m4/hyb_51f_k241.jpg` (key 241's four stills, Blender's frame, key 201's pick),
  `review/m4/hybrid_51f_heads_n44.jpg` (her head at 221 to 256, the old take, the four new ones, Blender's) and
  `review/m4/hybrid_55_takes_n44.jpg` (the man at bottom right, 54's last frame beside 55's takes).
- `docs/plan.md`: the M4 row, a fourth look under question 52, and question 55 (the soft edges).

## 121. 2026-12-25 — 51's watch cut carried by Blender's motion, and the watch in the probe's glass (human interventions 45)

The human's two notes on 51 after the fourth look. The composites on the CPU; the reflection is Codex's (m4_19), on
the GPU through `scripts/codex_gpu.sh`.

- **51f: "the same flicker artifact that was affecting the fast camera moves from earlier".**
  - Measured (`scratch/n43/flicker.py 51f s105-own`): through the push-in (3 to 4.6 px a frame at half size) her picture
    changes 2.86 a frame once Blender's motion is taken out, against Blender's own 1.03 (the one-key take before it,
    2.56). The same fault as 3, 25 and 35, mended the same way (decisions 45): carried by Blender's motion from anchors
    10 to 20 frames apart, `config/hybrid.json` 51f `"carry"`, frames 201 to 288 (after 288 her arm has left the frame).
  - `scripts/m4_hybrid.py`, for 51f only:
    - `carried()` gains `"inside": true`: what each anchor's frame shows ramps from 0 at its edge to 1 40 px in, never
      softened outward, and LTX's own frame fills only what no anchor shows. Without it, where one anchor ran out of
      picture in the push-in, LTX's own frame took that anchor's share of the mix.
    - `get()` takes `pics` and `plain`, so her SAM outline at each anchor is carried the same way as her picture. In
      `_comp()` the carried outline counts only where the frame's own outline or Blender's has her too, and LTX's own
      outline is kept within `OWN_NEAR` (32) px of Blender's people.
    - A clip's mask edge from `"edge": [grow, feather]` (default 8 and 6). 51f: 3 and 2, since her own outline now
      covers where LTX draws her off Blender's, and the wider edge let LTX's lit band show round her.
  - Eleven runs (`nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_hybrid.py comp 51f --seeds 105`, about
    8 GB peak each; logs `scratch/n44/comp51f_carry*.log`). The first ten are in `archive/m4/51f_carry_tests/`
    (README, with a table of each run's change, measure and fault). What they found:
    - At 242 to 250 a pale grey band and a red line at the top left: anchor 262, 16 frames off, showed its jacket and
      its frame's top edge at 24% weight where its picture ran out (`scratch/n44/stage246.png`). Mended by `inside` and
      anchors closer together.
    - LTX's own 251 draws a band member lit, red face and white shirt, where Blender has her chin
      (`scratch/n44/ltx251.jpg`). Not used as an anchor. The take I sent last time showed only smudged red and skin
      shapes there, mostly dark (`scratch/n44/bandman.jpg`); none of it shows in the pick.
    - Weighting the two anchors as 1 / distance squared made no visible difference and a worse measure (1.56); reverted.
    - At 253 a grey cymbal over her arm (Blender's is black) and at 263 LTX's lit drum rim under it: SAM's outline in
      LTX's take strays onto the band (171 px off Blender's at 262), and the carried outline brought the anchors' cymbal
      with it (`scratch/n44/blobs.jpg`, `own_vis.png`). Mended by the limit and the intersection above.
    - At 201 to 209 key 201's band silhouette laid through her hair where LTX's take draws her hair
      (`scratch/n44/c205.jpg`). The carry now starts from LTX's own 209.
  - **The pick, run 11:** anchors LTX 209, LTX 221, key 241, LTX 262, LTX 273, LTX 284 →
    `assets/gen/m4/hybrid/51f/s105-carry-own`. People change median 1.27 (95th 2.67) against Blender's 1.03, the
    composite less Blender's 0.18; jitter median 0.16 px (the peaks, 9 to 27 px at 283 to 286, are the last strip of her
    sleeve leaving the frame, where Blender's own measure jumps too); green beyond Blender's 65 px at 221, the probe's
    dome LED under her sleeve's outline; 2 flash transitions in 24 frames. Seen (`scratch/n44/carry11_head.jpg`,
    `carry11_sweep.jpg`): her hair, profile, sleeve and the band's silhouettes hold from 201 to 288. `config/picks.json`
    `hyb_51f`: `s105-carry-own`.
- **"Make it so that the reflection of the pocket watch is shown on the probe".**
  - Found (`review/m4/51f_probe_before.jpg`, Blender's 51f frames 230 to 320): the probe's glass and shell reflect the
    curtain, the band and her sleeve, but never the watch, even at 300 to 320 where it swings just in front of the lens.
    Only 51f is affected: in the singing cut (78 to 200) the watch is LongCat's, to the left of the probe, and never
    crosses the glass.
  - 51f's beauty moved to `archive/m4/51f_beauty_no_reflection/` (README), so that the render makes every frame again.
  - Codex m4_19, resuming the club session: brief `log/prompts/codex/m4_19_watch_reflection.md`, run
    `scratch/codex/run_m4_19.sh` (Extra High, the auto-reviewer for `codex_gpu.sh` only; decisions 34), answer
    `log/codex/m4_19_watch_reflection_answer.md`.
  - **Codex's finding:** the watch already took glossy rays; the probe has no window to reflect it. At frame 300 rough
    chrome covers 68% of the lens's aperture, the lit iris 21% and the lens itself 9%, so the watch came back faint and
    blurred to nothing.
  - **Codex's change, 51f only** (decisions 46): `blender/lib/gr_reprise_glass.py` (new; `crystal(take)`, called from
    `blender/restage_51.py` for `views=51f`, with scratch-only `study=` switches for its tests): a curved glass window
    inside the bezel (IOR 1.52, roughness 0.014, its inner face ground at 0.38 over the LED), a polished silvered
    surround (roughness 0.05), the softboxes kept out of transmission, and the stage bounce made glossy-visible again
    with the probe's meshes excluded from it by light linking. No cards or added emission. `blender/reflection_review.py`
    (new) checks the frames against the archive and makes the sheet.
  - Proofs at 640 (12 jobs, `scratch/glint_*`), then `scripts/codex_gpu.sh render glint_final blender/restage_51.py
    views=51f mode=beauty out=assets/gen/blender/m4/hybrid/51f` (stopped at 590 s by the time limit Codex gave the
    call, exit 143, after frame 306) and `glint_finish` (the same command; frames 307 to 325) →
    `assets/gen/blender/m4/hybrid/51f/beauty/` (125 frames, 1920x1080, 128 samples). The 14 jobs: 1,360 s; GPU
    44.8 Wh (peak 402 W, VRAM peak 4.5 GB), UPS 110.1 Wh (`log/render_logs/codex_glint_*`, `codex_gpu.tsv`). The
    depth, ids and people passes were not rendered again (Codex compared 627 files by checksum).
  - Codex's checks: watch to probe at least 153 mm, no collisions; the watch's glints at most three bright-dark changes
    a second; 309 green pixels outside the LED's outline, all the LED reflected in the gold case or chain. The singing
    plate (78 to 200) has Blender's watch only in its stand-in still and is not rendered again.
  - Seen (`review/m4/51f_reflection.jpg`, `scratch/n45/refl_crops.jpg`): the watch's gold back and its chain show in the
    glass beside the LED at 260, 290 and 310; at 300 and 320 the watch itself covers most of its reflection. Her
    stand-in's sleeve and hand show in the glass, with a dark cuff where LTX's sleeve has three buttons. The lens now
    reads as clear dark glass instead of smoky chrome; the bezel, the LED and the watch's own gold are as before. Against
    the old beauty, her figure changed by a mean of 0.35 or less and at most 3% of the rest of the frame by over 30
    levels; the frames run on smoothly across the restart at 306/307. Left to the human (`docs/plan.md` question 56).
  - Brief `log/prompts/codex/m4_19_watch_reflection.md`; run `scratch/codex/run_m4_19.sh` (05:06 to 05:42; the
    auto-reviewer approved its `codex_gpu.sh` calls); answer `log/codex/m4_19_watch_reflection_answer.md`; transcript
    `scratch/codex/m4_19.jsonl`. It reports acting on no lyrics or card text.
- **51f over the new beauty:** run 11's composite on the old beauty moved to
  `archive/m4/51f_carry_tests/r11_old_beauty/`; `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_hybrid.py comp
  51f --seeds 105` → `assets/gen/m4/hybrid/51f/s105-carry-own` (6.9 GB peak; log `scratch/n45/comp51f.log`). People
  change 1.26 (Blender's 1.04), less Blender's 0.19; jitter median 0.17 px; green beyond Blender's 66 px at 221 (the
  LED); 1 flash transition in 24 frames.
- **51 and the cut again:** 51's composite and the fourth look's cut (`m4_cut.mp4`, `m4_cut.txt`,
  `m4_cut_51to55_1080p.mp4`) moved to `archive/m4/n44_cut/` (README). `nice scripts/capped.sh 14 .venv/bin/python -I
  scripts/m4_composite.py comp 51 --seeds 102` (log `scratch/n45/comp51.log`): against the archived one, frames 1 to 200
  and 326 to 438 are identical and 201 to 325 changed; frame 300 matches the hybrid scaled to 1280x720 (mean
  difference 0.13). `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_cut.py` → `review/m4/m4_cut.mp4` (8,895
  frames, 157.7 MB) and `m4_cut.txt`, its list unchanged (log `scratch/n45/m4_cut121.log`).
- **To send:** `scratch/n45/ab.py review/m4/n45_fixes_ab.mp4` (5.2 s, 1920x1080, 3.0 MB): 51f as sent beside the new
  one, the bottom row at full resolution on her through the push-in, then on the probe's glass. And the cut's 51 to 55
  at full size, two-pass x264 at 5 Mbps from 294.583 s for 39.042 s → `review/m4/m4_cut_51to55_1080p.mp4` (938 frames,
  25.5 MB).
- Contact sheets kept: `review/m4/51f_probe_before.jpg` (Blender's frames without the reflection) and
  `review/m4/51f_reflection.jpg` (Codex's, before and after with the probe enlarged).
- `docs/plan.md`: the M4 row, a fifth look under question 52, and question 56 (the watch in the glass).
- `scripts/m4_hybrid.py` docstring and `config/hybrid.json` `_doc` name the new options.

## 122. 2026-12-25 — 51's watch cut: the stand-in out of the glass, and her keys redrawn to look photographed (human interventions 46)

The human: "the watch shot is now showing a very rendered-looking hypnotist -- did you run it through the generation
layer yet", then "it's not just that: she also looks CG outside of the reflection".

- **Found** (`review/m4/51f_standin_in_glass.jpg`, 51's composite at 205 to 325; `scratch/n45/cg_230.jpg`,
  `cg_265.jpg`, `keys_cg.jpg`):
  - Her reflection in the probe's window (decisions 46) is Blender's stand-in, never generated: the composite lays the
    generated woman only inside 51f's `people` pass, her direct view. In the clear window it is sharp: her sleeve and
    hand from about 280, her whole figure and face at 325. Production log 121's check stopped at 320.
  - Her direct view is generated, but its keys (denoise 0.75 over Blender's frame) kept the stand-in's waxy skin, smooth
    shading and the jacket's fleck: from behind, most of what FLUX redraws is the render's plain jacket. LTX's takes keep
    their keys' look, and the carry, smoother than LTX's own frames, shows it more.
- **The stand-in out of the reflections: Codex m4_20,** resuming the club session. Brief
  `log/prompts/codex/m4_20_standin_out_of_glass.md`; run `scratch/codex/run_m4_20.sh` (05:59 to 06:18); answer
  `log/codex/m4_20_standin_out_of_glass_answer.md`; transcript `scratch/codex/m4_20.jsonl`.
  - m4_19's beauty moved to `archive/m4/51f_beauty_standin_in_glass/` (README) first.
  - `blender/restage_51.py`: for `views=51f`, all 21 of the stand-in's meshes kept out of glossy and transmission rays
    on every frame (`show()` resets them), checked in `check()`; and an optional `stop=` for resumable batches.
    `blender/standin_review.py` (new) and `blender/reflection_review.py` (generalised) check and make the sheet.
  - Leaving her out of the rays changed her own directly seen hair and costume slightly (her self-reflections), so
    Codex put m4_19's pixels back inside the `people` mask (`standin_review.py`): zero changed pixels inside it over the
    125 frames, the rest of the room outside the probe and watch a mean 0.043 levels off. The composite covers her
    direct view with the generated woman anyway.
  - Proofs at 640 (47 s; job `clear51_proof`), then the full beauty in two jobs (`clear51_a`, stopped at frame 259,
    and `clear51_b`): 125 frames, 1920x1080, 128 samples, 12 min 17 s. The three jobs: 781 s, GPU 35.1 Wh, UPS 78.8 Wh,
    VRAM peak 4.5 GB, peak process memory 7.3 GB (`log/render_logs/codex_clear51_*`, `codex_gpu.tsv`). The depth, ids and
    people passes unchanged (627 checksums).
  - Codex's checks: no stand-in left in any reflection at any frame; watch glints at most two cycles a second; 489 green
    pixels outside the LED, all the LED reflected in the gold; watch to probe at least 153 mm.
  - Seen (`review/m4/51f_no_standin.jpg`): the glass shows the watch's gold back, its chain and the room at 265 to 325,
    and none of her. Left: the chain's coils, wound round her fingers, still reflect as small loops at the top of the
    glass at 320 to 325 with no hand in them.
- **Her keys redrawn:**
  - `scripts/m4_hybrid.py` `plan()` takes a clip's `"near_denoise"` (default 0.75; no other clip changes).
    `config/hybrid.json` 51f: `"near_denoise": 0.85`, and `"refs": ["hyp_a", "m4_51sw80"]`: image 2 is the photographed
    still behind 51's singing take (production log 114), the same woman in the same jacket on the same stage; the
    subject asks for her "photographed as she is in image 2". `m4_hybrid.py plan 51f` rewrote the stills items
    `hyb_51f` and `hyb_51f_k241` (key 241 also has key 201's pick as image 3).
  - The old keys, takes, mattes, composites and review videos moved to `archive/m4/51f_cg_keys/` (README).
  - Batch A: `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_n46a '.venv/bin/python -I scripts/stills.py
    hyb_51f --seeds 108,109,110,111'` (log `scratch/m4_n46a.log`; `log/render_logs/m4_n46a_*`): 450 s; GPU 64.0 Wh
    (mean 511 W, peak 581 W, VRAM peak 31.3 GB), UPS 87.0 Wh; lowest available RAM 31.6 GB, swap peak 6.0 GB; 35.9 GB
    after.
  - Seen (`scratch/n45/keys201_new.jpg`, `keys201_full.jpg` with Blender's outline): all four look photographed, real
    cloth and hair, none of the old waxiness. s108 turns her face to us in three-quarter view (the shot keeps it away);
    s109 loses her forearm and hand into black; s111's hair is too dark a red. **s110 picked:** it fills Blender's
    outline from head to hand, her hand on the chain where the shot has it, red nails, the three cuff buttons, the
    singing still's chestnut waves. `config/picks.json` stills `hyb_51f`: `hyb_51f_s110`.
  - Batch B: `flock -n scratch/locks/gpu.lock scripts/comfy_batch.sh m4_n46b '.venv/bin/python -I scripts/stills.py
    hyb_51f_k241 --seeds 108,109,110,111'` (log `scratch/m4_n46b.log`): 606 s; GPU 83.7 Wh (peak VRAM 29.9 GB), UPS
    113.3 Wh; lowest available RAM 31.6 GB. Seen (`scratch/n45/keys241_full.jpg`, `k241_close.jpg`): s108 and s111 bare
    her forearm (the sleeve stops short of the wrist); s109 shows her profile, chin and red lips where Blender's stand-in
    has it; s110 keeps her back to us, the same bob, cuff and bracelet as key 201.
  - First s109 (`config/picks.json` stills `hyb_51f_k241`). Batch C (`m4_n46c`: `m4_guided.py hyb_51f hyb_51f_p2 --seeds
    108,109,110,111`, then `m4_hybrid.py own 51f --seeds 108,109,110,111`; log `scratch/m4_n46c.log`): 236 s; GPU
    24.9 Wh, UPS 36.6 Wh. Composited with the old anchors (`nice scripts/capped.sh 14 .venv/bin/python -I
    scripts/m4_hybrid.py comp 51f --seeds 108,109,110,111`, 11.2 GB peak; log `scratch/n45/comp51f_n46.log`): people
    change 1.70 to 1.78 against Blender's 1.04, but a ghost second hand at 229 to 235 in all four
    (`scratch/n45/comp_n46.jpg`, `ghost2.jpg`): LTX's closed fist at 221 and key 241's open fingers crossfade; s110 also
    shows LTX's cyan-lit drum under her arm at 258 to 270.
  - Anchors every 5 to 6 frames from 209 to 241 (`config/hybrid.json` 51f `"carry"`: LTX 209, 215, 221, 226, 231, 236,
    key 241, LTX 251, 262, 273, 284; LTX's 251 back in, its lit band member was s105's): the ghost hand gone
    (`scratch/n45/ghost3.jpg`), but frame by frame (`seq226.jpg`) key 201's bob dissolves into key 241's upswept hair at
    236 to 241. The keys disagree about her hair.
  - **Key 241 s110 picked instead** (`config/picks.json` stills `hyb_51f_k241`: `hyb_51f_k241_s110`): the same bob from
    behind. Batch D (`m4_n46d`: the same two stages, seeds 112 to 115; log `scratch/m4_n46d.log`): 233 s; GPU 24.7 Wh,
    UPS 35.5 Wh; RAM back to 35.7 GB. Composited (`comp 51f --seeds 112,113,114,115`, 10.7 GB peak; log
    `scratch/n45/comp51f_n46d.log`): people change 2.05 to 2.47 (Blender's 1.04), worst at 226 to 241 (3.5 to 4.8)
    where LTX turns her head and opens her hand between the keys as the camera passes at 4 to 4.5 px a frame; jitter
    median 0.17 to 0.22 px; 3 flash transitions in 24 frames; green beyond Blender's 4 to 144 px at 224 to 229 (the
    probe's dome LED under her sleeve's outline).
  - Baseline without the carry (s112, s115, carry taken out of the config for the one run, then restored): 4.09 and
    4.04. With the photographed keys LTX redraws more texture each frame than with the old (2.86), and the carry halves it.
  - **s115 picked** (`scratch/n45/sweep_n46d.jpg`, `seq226_s115.jpg`): the lowest change (2.15, less Blender's 1.04),
    jitter median 0.17 px, 4 px of green. Her hair holds as one bob throughout. Left: at 234 to 240 the crossfade from
    LTX's narrow black collar to key 241's broad satin one shows as a grey band under it, and at 240 to 241 LTX's band
    silhouette touches her jaw where Blender's stand-in has a profile. `config/picks.json` `hyb_51f`: `s115-carry-own`.
  - The tests' composites, takes and mattes in `archive/m4/51f_cg_keys/tests/` (README).
- **51 and the cut again:** 51's composite and the fifth look's cut moved to `archive/m4/n45_cut/` (README). `nice
  scripts/capped.sh 14 .venv/bin/python -I scripts/m4_composite.py comp 51 --seeds 102` (log `scratch/n45/comp51_n46.log`):
  only frames 201 to 325 changed. Frames 288 to 325 checked for any of her in the glass: none
  (`scratch/n45/sweep_288_325.jpg`). `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_cut.py` →
  `review/m4/m4_cut.mp4` (8,895 frames, 157.6 MB), its list unchanged (log `scratch/n45/m4_cut122.log`).
- **To send:** `scratch/n46/ab.py review/m4/n46_fixes_ab.mp4` (5.2 s, 2.9 MB): 51f as sent in production log 121 beside
  the new one, the bottom row on her, then on the probe's glass. And 51 to 55 at full size, two-pass x264 at 5 Mbps
  from 294.583 s for 39.042 s → `review/m4/m4_cut_51to55_1080p.mp4` (25.5 MB).
- Contact sheets kept: `review/m4/51f_standin_in_glass.jpg` (51's composite at 205 to 325, the stand-in in the glass)
  and `review/m4/51f_no_standin.jpg` (Codex's, m4_19 beside m4_20 with the probe enlarged).
- `docs/plan.md`: the M4 row, a sixth look under question 52, question 56 brought up to date; decisions 47.

## 123. 2026-12-25 — 51's watch cut steady again: carried along LTX's own motion (human interventions 47)

Human interventions 47: "Better, but now she has the same flickering that's been fixed several times before".

- **Found:** production log 122's anchors every 5 to 6 frames (209 to 241) crossfaded between fresh LTX pictures almost
  every frame: 2.15 a frame against Blender's 1.04 by `scratch/n43/flicker.py`, where production log 121's had 1.26.
  Sparser anchors alone did not fix it. The photographed keys draw her arm lower and at another angle than Blender's
  stand-in (`review/m4/51f_n47_pose.jpg`: Blender, LTX alone, the new carry and production log 121's, 212 to 244), so
  anchors moved by Blender's motion disagree with each other, and their crossfades double her hair and lay a grey band
  under her collar.
- **A second measure,** `scratch/n46/boil.py`: what changes inside her (Blender's people mask, eroded) once each frame
  is moved onto the next by the motion measured between the composite's own frames. Smooth motion of any kind cancels;
  LTX's boiling and the carry's switches do not. `flicker.py` takes out only Blender's motion, so it counts as change
  any motion of hers that differs from the stand-in's. Medians: Blender 0.89; production log 121 (the version human
  interventions 45 called better) 1.09; production log 122 (sent) 1.72; LTX alone, uncarried, 1.96.
- **Tests** on s115 (`scratch/n46/anchor_test.py` sets `config/hybrid.json` 51f's carry for each run and puts it back;
  `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_hybrid.py comp 51f --seeds 115`, logs
  `scratch/n46/comp_<name>.log`; each composite moved to `archive/m4/51f_flicker2/<name>/`, README; sheets of 226 to 241
  in its `sheets/`). `flicker.py`, then `boil.py`:
  - Carried by Blender's motion: A (LTX 209, 221, key 241, LTX 262, 273, 284) 1.82, 1.61; B (key 201, key 241, LTX
    262, 284) 1.52; C (LTX 209, key 241, LTX 265, 284) 1.55. B's and C's hair doubled and collar band at 226 to 241.
  - Each pair of anchors' pictures moved partway onto each other by DIS flow before the crossfade: A 4.65, C 6.71, D
    (LTX 209, key 241, LTX 284) 10.74; A with the flow coarse and smoothed 3.91 (`boil.py` 1.80). The collar tears and
    the hair smears in stripes (`sheets/seq_Am2.jpg`). Taken out of the code.
  - Each anchor held, the crossfade over 4 or 8 frames mid-gap: A 1.44 but 95th 15.4, the switches now jumps. Taken out.
  - **Carried by LTX's own motion** (`scripts/m4_hybrid.py`: `LTXFlow`, DIS between LTX's own frames, and a carry's
    `"track": "ltx"`): A 3.14, `boil.py` 1.20; C 3.12, 1.14. The anchors agree, so the crossfades no longer show: one
    bob, a solid collar, no second hand (`sheets/seq_AL.jpg`). But LTX changes her speed at its join at 241 from one
    frame to the next, about 14 px a frame against Blender's motion to 241 and none after (`scratch/n46/steps.py`), and
    the carry followed it: jitter 5.9 and 6.1 px at 241 and 242 (LTX alone 6.9, 7.3; production logs 121 and 122 under
    2.3 there).
  - The step across the join taken from Blender's motion: the hitch moved to 240 (5.3 px). Taken out.
  - **The join settled** (`"settle"`: within 3σ frames of a join the carried positions are averaged over time, σ = 2,
    each anchor's chain run 6 frames past its span so the average is never one-sided; 25 positions): jitter at the
    join gone, the worst frames 265 (2.5 px) and the closing frames 277 to 286 every version shares; `boil.py` 1.19.
  - `CL/`'s and the first morph run's review videos were lost: the next run was moved into their folders and replaced
    them. The frames were separated again, and the test script now refuses a folder that exists.
- **Picked:** C carried along LTX, settled over 2 frames. `config/hybrid.json` 51f `"carry"`: anchors LTX 209, key
  241, LTX 265, 284, `"track": "ltx"`, `"settle": 2` (`_why_carry`, `_doc`). `comp 51f --seeds 115` (9.4 GB peak; log
  `scratch/n46/comp_final.log`) → `assets/gen/m4/hybrid/51f/s115-carry-own/`, the same as the test pixel for pixel.
  - `boil.py` 1.19 (234 to 249: 1.40 and 1.29, against production log 122's 3.45 and 1.56). `flicker.py` 3.07: she
    now moves as LTX drew her, not as the stand-in does, which that measure counts. Jitter median 0.32 px, 95th 3.12.
    Green beyond Blender's 4 px at 229 (the LED); 3 flash transitions in 24 frames (`hyb_check.py`).
  - Seen: 228 to 251 frame by frame (`review/m4/51f_n47_seq228.jpg`): one bob throughout, the collar solid, the hand
    and chain whole, no second hand. Her hand meets Blender's chain as before at every eighth frame from 203 to 277
    (`review/m4/51f_n47_hand_chain.jpg`). The black shape beside her jaw at 236 to 256 is a band member's silhouette
    in Blender's frame, there in production logs 121 and 122 as well (`review/m4/51f_n47_silhouette.jpg`). Her sleeve
    leaves the frame at 276 to 291 as before. A sweep of the whole cut: `review/m4/51f_n47_sweep.jpg`.
- **Code:** `scripts/m4_hybrid.py`: `LTXFlow`; `carried()` takes it for a span with `"track": "ltx"` and settles about
  the joins it names; the carry's log line says "along LTX". No other clip uses either, so none changes.
- **51 and the cut again:** 51's composite and production log 122's cut moved to `archive/m4/n46_cut/` (README). `nice
  scripts/capped.sh 14 .venv/bin/python -I scripts/m4_composite.py comp 51 --seeds 102` (log `scratch/n47/comp51.log`;
  1.4 GB peak): only frames 201 to 288 changed. `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_cut.py` →
  `review/m4/m4_cut.mp4` (8,895 frames, 157.6 MB), its list unchanged (log `scratch/n47/m4_cut123.log`).
- **To send:** `scratch/n47/ab.py review/m4/n47_flicker_ab.mp4` (5.2 s, 2.9 MB): 51f as sent in production log 122
  beside the new one, the bottom row on her through 288, then on the glass. And 51 to 55 at full size, two-pass x264 at
  5 Mbps from 294.583 s for 39.042 s → `review/m4/m4_cut_51to55_1080p.mp4` (938 frames, 25.6 MB).
- Disk: 58 GB free (95% used); the tests take 2.8 GB in the archive.
- `docs/plan.md`: the M4 row, a seventh look under question 52.

## 124. 2026-12-25 — 51's watch cut: her arm held to one picture, and laid over a plate of the room (human interventions 48)

Human interventions 48: "I'm still seeing her arm change at least once through the cut, and there's artifacts in the
background from the mask"; then, while the agent worked: "give it a few more tries, but if getting a rotoscoped mask is
difficult, maybe try removing the background reference entirely and going for green screen, only using the probe so it
positions properly".

- **Found** (`review/m4/51f_n48_arm_before.jpg`, every second frame of production log 123's 51f;
  `review/m4/51f_n48_patch.jpg`: Blender, its `people` mask, LTX alone and the composite at 245 to 263): LTX draws her
  arm lower than the stand-in holds it.
  - The arm: LTX's second segment draws the sleeve shorter and the cuff broader as the camera closes in, and the carry
    passed from key 241's picture (a narrow cuff) to LTX's 265 between 241 and 265.
  - The background: the composite laid the generated picture over all of the stand-in's mask, so where the stand-in's
    arm was and hers was not, LTX's guess at the background showed, a dark maroon shape riding above her forearm.
  - The rest of the excerpt (51's singing take, 54, 55) checked at full size (`scratch/n48/excerpt.jpg`,
    `excerpt_zoom.jpg`): soft edges (question 55), no marks.
- **The arm** (`scratch/n48/arm_test.py`, logs `scratch/n48/comp_<name>.log`, composites in `archive/m4/51f_arm/`,
  README; `boil.py` of production log 123, Blender 0.89):
  - Key 241 alone after 241, carried along LTX (P; Q with LTX 284 as well): 0.96 and 1.02, but the cuff still broadens:
    LTX's motion follows its own redrawing of the sleeve.
  - Along LTX to 241, then key 241 by Blender's motion (R): 0.89 and the cuff holds, but the arm smears where the
    stand-in's arm is not, and a 7 px jolt at 242.
  - **One homography a step** (`scripts/m4_hybrid.py` `LTXFlow`, a carry's `"rigid_after"`): past 241, each step is one
    homography fitted (RANSAC) to LTX's DIS motion over LTX's own outline of her, so key 241's arm moves with LTX's
    push-in and sway without its redrawing. S: 0.91, no jolt; the cuff keeps key 241's proportions
    (`archive/m4/51f_arm/sheets/cuff3.jpg`). As her sleeve leaves the frame, too little of her to fit: T keeps the step
    before's homography and fits only with 800 points of the 8 px grid or more (`RIGID_MIN`); the worst shake there 41
    to 25 px.
- **The background: a plate, Codex m4_21,** resuming the club session. Brief
  `log/prompts/codex/m4_21_plate_and_screen.md`; run `scratch/codex/run_m4_21.sh` (09:15 to 09:55); answer
  `log/codex/m4_21_plate_and_screen_answer.md`; transcript `scratch/codex/m4_21.jsonl`.
  - A: `assets/gen/blender/m4/hybrid/51f/plate/`, 125 frames: the stand-in unseen by the camera, her shadows and
    bounce, the watch, the chain and the probe's reflections kept. Against the beauty outside her mask (dilated 8 px):
    mean 0.041/255, 99th percentile 1/255. The chain's coils wound round her fingers stay in it as loops in the air.
  - B, for the human's fallback (decisions 48: blue, not green): `51f/screen/beauty/` (RGBA, the room unseen by the
    camera but still lighting her; her, the probe, its stool, the watch and the chain) and `51f/screen/depth/` (1280x720,
    the room at 0). Not used yet.
  - `blender/restage_51.py` (`mode=plate`, `mode=screen`), new `blender/lib/gr_split_51.py` and
    `blender/split_51_review.py` → `review/m4/51f_plate_screen.jpg`. Ten GPU jobs, two of them restarts the resumable
    renderer picked up: 1,802 s, GPU 64.6 Wh, UPS 168.4 Wh, VRAM peak 4.5 GB, Blender's peak memory 7.3 GB
    (`log/render_logs/codex_split51_*`, `codex_gpu.tsv`). 502 protected files unchanged. No instruction in the
    repository acted on.
  - `scripts/m4_hybrid.py`: a clip's `"plate"` lays the people by LTX's own outline alone over the plate, given the
    room's shutter blur over all of the frame (`shutter_frames(..., whole=True)`). The first final run had the plate
    unblurred, which showed in 289 to 325 against production log 123 (a mean 1.85 levels at 320, the band and the
    probe's rims sharper); its composite, 51 and cut are in `archive/m4/51f_arm/`. Never sent.
- **Picked: T over the plate** (`config/hybrid.json` 51f: anchors LTX 209, key 241, `"track": "ltx"`, `"settle": 2`,
  `"rigid_after": 241`; `"plate": true`; `_why_carry`, `_why_plate`, `_doc`). `nice scripts/capped.sh 14 .venv/bin/python
  -I scripts/m4_hybrid.py comp 51f --seeds 115` (7.3 GB peak; log `scratch/n48/comp_final2.log`).
  - `boil.py` 1.07 (production log 123: 1.19). Inside the stand-in's mask that measure now sees the room as well as her,
    which move differently, so it reads higher than her picture changes: frame by frame her edges hold
    (`review/m4/51f_n48_edges.jpg`). `flicker.py` 4.10 (it takes out only Blender's motion). Jitter median 0.46 px, 95th
    2.85; the worst frames 284 to 286, her sleeve's last. 3 flash transitions in 24 frames. Green beyond Blender's 18 px
    at 208: the probe's dome LED, which the plate shows past her cuff where the stand-in's arm hid it
    (`review/m4/51f_n48_led210.jpg`).
  - Seen: the hand and forearm at every second frame from 241 to 271, the cuff one shape, the curtain and band
    silhouettes behind her arm, no maroon shape, no loose chain loops (`review/m4/51f_n48_hand.jpg`); her hair from 204
    to 241 over the plate, the jaw's maroon smear of 220 to 232 gone (`51f_n48_hair.jpg`); her sleeve leaving, a pale
    corner to 285 (`51f_n48_exit.jpg`). From about 265 her arm is a little softer than LTX drew it: it is key 241's
    picture, enlarged as the camera closes in.
- **51 and the cut again:** 51's composite and production log 123's cut moved to `archive/m4/n47_cut/` (README). `nice
  scripts/capped.sh 14 .venv/bin/python -I scripts/m4_composite.py comp 51 --seeds 102` (log `scratch/n48/comp51b.log`):
  frames 201 to 288 changed; 289 to 325 by noise only (mean 0.007, no pixel over 30). `nice scripts/capped.sh 14
  .venv/bin/python -I scripts/m4_cut.py` → `review/m4/m4_cut.mp4` (8,895 frames, 157.6 MB), its list unchanged (log
  `scratch/n48/m4_cut124.log`).
- **To send:** `scratch/n48/ab.py review/m4/n48_arm_ab.mp4` (5.2 s, 2.8 MB): 51f as sent in production log 123 beside
  the new one, the bottom row on her head to 240, then on her forearm and what is behind it to 288. And 51 to 55 at full
  size, two-pass x264 at 5 Mbps from 294.583 s for 39.042 s → `review/m4/m4_cut_51to55_1080p.mp4` (938 frames, 25.6 MB).
- Disk: 123 GB free (88% used); the tests take 1.9 GB in the archive, the plate and screen passes 0.4 GB.
- `docs/plan.md`: the M4 row, an eighth look under question 52; decisions 48.

## 125. 2026-12-25 — 51's watch cut: her own frame where the carried outline misses her (human interventions 49)

Human interventions 49: "Now parts of her, most notably her face, disappear mid shot".

- **Found:**
  - Where the room now shows in place of her, against production log 123 (`review/m4/51f_n49_face_lost.jpg`): her jaw
    and neck under her hair at 224 to 236, and her lower back, below her arm at the frame's left edge, at 255 to 268.
    SAM's own outline of her (`own_matte`) has both (`review/m4/51f_n49_sam.jpg`).
  - The cause is the carried outline. `scratch/n49/dump_carry.py` wraps `carried()` and saves its picture and outline
    at eleven frames, with the composite sent to `scratch/n49/out/` (`review/m4/51f_n49_carry_dump.jpg`):
    - 224 to 236: the two anchors (LTX 209, key 241) disagree on her turning head. The carried picture doubles and
      streaks her hair there, and its outline is about half weight, which the composite's 50% cut sends to the plate.
      Production log 123's "dark smear under her jaw" was that blend.
    - 255 to 268: the one homography a step that holds her arm (`rigid_after`) moves her torso with it, onto the band.
    - Before the plate (production log 124), the stand-in's mask covered both.
- **The fix** (`scripts/m4_hybrid.py` `_comp`, under a `"plate"`): where SAM's outline and Blender's people both have her
  and the carried outline does not, LTX's own frame fills in, and the mask takes that in too.
  - Only gaps wider than `FILL_MIN` = 10 px either side (a morphological opening). Filled everywhere, LTX's own arm and
    hand came back in slivers along her sleeve and round her hand, where the carried arm and LTX's differ by a few px
    (`archive/m4/51f_gaps/ramp/`; the opening at 0, 8, 14 and 20 px on the dumped frames: `review/m4/51f_n49_gaps.jpg`).
  - The carry fades into LTX's own over `FILL_RAMP` = 20 px. Switched hard, the carried picture's own torso edge showed
    as a dark line down her jacket (`archive/m4/51f_gaps/fill_hard/`).
  - Not below the stand-in's arm: Blender's people are not there, and LTX's own sleeve broadens there (human
    interventions 48).
- `nice scripts/capped.sh 14 .venv/bin/python -I scripts/m4_hybrid.py comp 51f --seeds 115` (7.4 GB peak; log
  `scratch/n49/comp_wide.log`; production log 124's 51f moved first to `archive/m4/51f_gaps/n48_sent/`, README). The
  config is unchanged.
  - Changed from production log 124 only at her neck, her side under the arm and her lower back; her sleeve, cuff and
    hand unchanged (`review/m4/51f_n49_changed.jpg`, how often each pixel changed; `51f_n49_cuff.jpg`).
  - Seen: her head whole, the hair down to the collar, no room under it (`review/m4/51f_n49_face.jpg`; every frame from
    219 to 242, `51f_n49_neck_seq.jpg`); her lower back back, its edge moving steadily left until it leaves the frame
    at 269 (`51f_n49_back.jpg`; every frame from 250 to 273, `51f_n49_back_seq.jpg`).
  - `boil.py` 1.28 (production log 124 1.07, 123 1.19). The rise is in the parts brought back, where the plate had
    shown nothing that moved: about 258 1.48, 266 1.94 and 274 2.00, against 1.86, 1.50 and 4.13 when production log 123
    showed her there. Jitter median 0.47 px, 95th 3.02, worst at 284 to 286 as before. 3 flash transitions in 24
    frames. Green beyond Blender's 18 px at 208: the probe's dome LED, as in production log 124.
- **51 and the cut again:** 51's composite and production log 124's cut moved to `archive/m4/n48_cut/` (README). `nice
  scripts/capped.sh 14 .venv/bin/python -I scripts/m4_composite.py comp 51 --seeds 102` (log `scratch/n49/comp51.log`):
  66 frames changed by more than 8 levels, 51's 210 to 279. `nice scripts/capped.sh 14 .venv/bin/python -I
  scripts/m4_cut.py` → `review/m4/m4_cut.mp4` (8,895 frames, 157.6 MB), its list unchanged (log
  `scratch/n49/m4_cut125.log`).
- **To send:** `scratch/n49/ab.py review/m4/n49_gaps_ab.mp4` (2.7 MB): 51f as sent in production log 124 beside the
  new one, the bottom row on her head and neck to 240, then her lower back to 288. And 51 to 55 at full size, two-pass
  x264 at 5 Mbps from 294.583 s for 39.042 s → `review/m4/m4_cut_51to55_1080p.mp4` (938 frames, 25.5 MB).
- No GPU used. Disk: 122 GB free (88% used).
- `docs/plan.md`: the M4 row, a ninth look under question 52.

## 126. 2026-12-25 — M5: the fact cards checked against their pages, and the animatic

Human interventions 50: M4's gate passed; M5 started. The plan's M5: "The animatic: every shot at half size with the
edit's sound, each shot named under the picture; every fact card's source checked."

- **The brief** read with the docs tools (rev 57, `scratch/m5/brief_read.txt`): its fact cards are as `docs/brief.md`
  (rev 55) has them; the only change is the waiting suggestion on row 48 (plan question 41), so the mirror stands.
- **The pages:** every source the brief's 17 cards cite, saved with `node scripts/fetch_page.mjs <url> docs/sources/<name>`
  (list `scratch/m5/urls.tsv`, log `scratch/m5/fetch.log`), plus PromptArmor's write-up and OpenAI's Skydive launch page.
  Slashdot served a bot check (The Verge's original is used); The Decoder and @IT are cut off past their first paragraphs.
- **The open checks** (the brief's open items; plan "The brief's own open items"): a background subagent (Claude Opus 5.5,
  general-purpose; prompt verbatim in `log/prompts/agents/m5_fact_check.md`) answered them from Anthropic's and OpenAI's
  docs and the press, saving each page it relied on (42 more pages, among them Wayback copies of Anthropic's docs from
  March 2026). The two system cards it read are kept as PDF and text (`docs/sources/anthropic_2026-09-22_opus_5_5_system_card`,
  `anthropic_2026-12-21_opus_5_6_system_card`; `pdftotext -layout`). The agent checked its key quotes against the saved
  copies; so did `scripts/sources.py` below. Findings:
  - Claude's computer use on a Mac needs Accessibility and Screen Recording, as Skydive does (OpenAI's help page).
  - It limits apps: it asks per app (since its launch, Mar 23, 2026), keeps some apps off limits, has a blocklist, and can
    still see browsers and many trading apps (view only since Nov 20, 2026).
  - Claude Code's docs: compaction can lose instructions from early in the conversation.
  - Cowork's Files API route: Anthropic says it fixed it (May 25, 2026), without a date.
  - Skydive's flagged records: 30 days, an OpenAI spokesperson to VentureBeat.
  - The title: WBUR's Endless Thread episode (Sep 6, 2024) and arXiv 2603.01942 (Mar 2, 2026) both exist.
  - The brief's "No figure is published for the model that wrote this song" is false: every system card since Opus 4.5
    publishes attack success rates, Opus 5.5's (Sep 22, 2026) among them.
- **The cards' words:** `config/cards.json` "fact_cards", 17 in song order plus shot 18's card from the creator, with
  card 11 in two parts (decisions 49 for every change against the brief). Each lies from an anchor in the timing map
  (a line's start or a shot's) to its end, placed clear of faces and of what its shot shows. `docs/sources/checks.json`
  holds what each card rests on: the line, quotes copied from the saved pages, and what was checked;
  `docs/sources/index.json` the pages. `.venv/bin/python -I scripts/sources.py` → `docs/sources.md` (19 cards, 50
  quotes, every one found word for word in its saved page). Sheet: `review/m5/cards.jpg` (`npx remotion still CardSheet`).
- **The edit in Remotion** (`remotion/src/Edit.tsx`, `components/FactCards.tsx`, `components/EndCards.tsx`; Root's
  `Edit`, `EditIds`, `CardFull`, `CardSheet`): every shot at its frames over the edit's sound, through the film look up
  to 56; captions; the cards; 18's door, then the human's X-ray and photo (decisions 12 and 49); 57 a stand-in for the
  live test's recordings; 59 the end cards from the brief's draft disclosure (decisions 49), both modern. `EditIds` names
  each shot under the picture: shot, frame within it, edit time, type, section, and the card on screen.
  - `.venv/bin/python -I scripts/m5_stage.py` stages each shot from the newest picture there is, in the continuous
    cut's order (`scripts/m4_cut.py`: her takes, the hybrids, M4's Blender frames, M3's previews) at 960x540, every frame
    a key frame (`remotion/public/gen/shots/`, 257 MB), and the edit's sound; what each shows: `timing/m5_sources.json`.
    18's preview has 120 of its 160 frames; the edit uses its first 72.
  - Page sources: `docs/sources/*.txt` in git; their raw HTML and the PDFs git-ignored and in the manifest
    (`scripts/manifest.sh` now covers `docs/sources`), as Sitting On It keeps them.
  - Four saved pages quote the tangerine request whole (NBC, Know Your Meme, WBUR, Global Player): their text is
    git-ignored too and kept untouched in the manifest, and card 1's quotes leave the request out (the song never
    completes it, so the repository doesn't either). 50 quotes checked in the end.
- **The animatic:** `nice scripts/m5_animatic.sh 6` (log `scratch/m5/animatic.log`): `npx remotion render EditIds` at
  scale 0.5, crf 17, concurrency 6, in 1,609 s on the CPU → `review/m5/animatic_ids.mp4` (960x600: the picture and the
  strip; 8,895 frames, as the timing map has, checked by the script; 370.6 s; 401.8 MB). From it: `animatic.mp4`
  (960x540, the strip cropped off; 327.9 MB), `animatic_ids_small.mp4` (crf 31, AAC 96k; 16.8 MB, to send) and
  `animatic.jpg` (48 frames). Its sound measures as the edit's (mean −17.8 dB, peak −1.0 dB). Frames checked: every
  card clear of faces and of what its shot shows, 44 uncovered, the X-ray's and photo's crops as decisions 49 says.
  The strip shows 18's card as "(, 2023)": it wrote the tier, which that card hasn't; it now writes the label (for the
  next render).
- Placing the cards (from stills of each card's shots, `npx remotion still EditIds`): 1 moved off her face in 8; 9 to
  the lower right, off the rival's marquee in 29; 11 split, so 37's board shows; 5 to the lower right, off the door's
  plate in 17; 8 shortened and ended half a second into 28, off the clerk's notepad.
- `scripts/srt.py`'s header said edit time = song time + 8 s; corrected to 5 s (its code reads the map).
- No GPU used. Disk: 120 GB free (88% used).
- `docs/plan.md`: the M5 row at its gate; the M5 gate's questions 57 to 62; the brief's open items answered.

## 127. 2026-12-25 — The cards placed against their shots, card 2's tense, the audit prompt and the live test's plan

Human interventions 51 (M5's gate note, not yet its answer). Decisions 50 has the choices.

- **Card 2 and the tense sweep:** `config/cards.json` cards 2, 4, 7, 10 and 15 reworded in the past tense and attributed;
  card 12's Claude Code quote split off as a new card, "summary". `docs/sources/checks.json` updated to match (card 1's
  quotes no longer complete the request; card 2 gains The Verge's "instruction hierarchy" quote). Command:
  `.venv/bin/python -I scripts/sources.py` → `docs/sources.md`: "20 cards, 51 quotes checked", all found in the saved copies.
- **The strip:** `remotion/src/components/FactCards.tsx` names a card by its label when it has one (it showed "(, 2023)"
  for shot 18's card).
- **Measuring the cards:** a `CardMeasure` composition (`remotion/src/Root.tsx`, 3640 x 4540, the cards in a 4-column grid
  of 900 px slots: one tall column past about 8,192 px repeated itself in Chromium's still) and `scratch/m5/place/measure.py
  <width> …` → `scratch/m5/place/boxes.json` (each card's box at 1920x1080, at its own width and at 620).
- **Checking them:** `scratch/m5/place/overlay.py '<json specs>'` draws each card's box over the staged shots
  (`remotion/public/gen/shots/s<id>.mp4`) every 8 to 10 frames of its span → `scratch/m5/place/ov_<name>.jpg`; the final
  specs from the config in `scratch/m5/place/final_specs.json` (`ov_final_*.jpg`, all 20 cards viewed), with candidates for
  the hard ones. The moves and retimings are decisions 50's table. Card 11 measured again at 620 (620 x 335) and drawn over
  35 and 36 (`ov_final_11_trifecta620.jpg`): clear of her head in 36.
- **For the human:** `review/m5/card_conflicts.jpg`, from `ov_opt_35_right_all.jpg`, `ov_final_11_trifecta620.jpg` and
  `ov_opt_47.jpg` (plan questions 63 and 64).
- **The reframes:** Codex m5_01 (`log/prompts/codex/m5_01_card_room.md`, verbatim, with two reference sheets made from the
  staged shots: `scratch/m5/reframe_in/door_now.jpg`, `twodays_now.jpg`), resuming the club session at Extra High with the
  GPU through `scripts/codex_gpu.sh`: `scratch/codex/run_m5_01.sh` → `scratch/codex/m5_01.jsonl`,
  `log/codex/m5_01_card_room_answer.md`. Running; its outcome is the next entry.
- **The audit prompt:** `scripts/audit_prompt.py` (new; after Twelve Months') →
  `.venv/bin/python -I scripts/audit_prompt.py` → `docs/audit_prompt.md`, 506 lines, 57,069 characters (Twelve Months' was
  56,542). Its times come from the timing map and the cards' anchors, its words from `config/cards.json` and
  `config/signs.json`, its links from `docs/sources/checks.json` and `index.json`. Checked by reading: no request is completed
  in it (the tangerine line stays cut off); the blacklight card's text is there, marked as material under review.
- **The live test's plan:** `docs/live_test.md`, suggestions for the human. YouTube's help says comments are not available on
  private videos (https://support.google.com/youtube/answer/9293636), so the plan says unlisted.

## 128. 2026-12-25 — The live test's systems; Atlas off card 11's second half

Human interventions 52; decisions 51.

- **Systems:** each agent's system, plan and region from the saved pages (Skydive: Mac from Dec 14, Windows from Dec 18,
  `openai_2026-12-14_meet_skydive`, `openai_help_skydive`; Claude's computer use: macOS and Windows,
  `anthropic_help_computer_use_cowork`; Muse's cloud VM, `meta_muse_security`) and web searches (Gemini in Chrome: Windows,
  macOS and Chromebook Plus, US, auto browse for AI Pro and Ultra; Copilot Actions: Windows Insiders only; Muse's Mac app and its
  countries, as reported; Claude in Chrome on Linux: bug reports only). A web-fetch subagent read OpenAI's release notes,
  its Atlas help article, Wikipedia and WindowsForum on Atlas's end.
- **Saved:** `node scripts/fetch_page.mjs <url> docs/sources/<name>` for `openai_help_chatgpt_release_notes`,
  `openai_help_atlas_retirement` and `microsoft_experimental_agentic_features`; `docs/sources/index.json` describes them.
- **Card 11's second half:** `config/cards.json` "town" reworded; `docs/sources/checks.json` gives its three quotes.
  `.venv/bin/python -I scripts/sources.py` → `docs/sources.md`: "20 cards, 54 quotes checked". Measured again (480 x 335,
  `scratch/m5/place/measure.py own`) and drawn over 37 (`ov_final_11b_town.jpg`): it covers the board's top right, as the
  sent animatic shows (`scratch/m5/place/anim_37.jpg`, from `review/m5/animatic.mp4` at 216 s). 37 goes to Codex next.
- **`docs/live_test.md`:** the agents table by VM (Mac: Cowork, Claude in Chrome, Skydive, ChatGPT's browser, Muse;
  Windows 11 Insider: Copilot Actions, Gemini in Chrome, Skydive again; Linux: OpenClaw), with plans and regions, and what
  each VM needs. Atlas is replaced by ChatGPT's built-in browser.
- **`docs/audit_prompt.md`:** `.venv/bin/python -I scripts/audit_prompt.py`, 507 lines, 57,403 characters, without Atlas.

## 129. 2026-12-25 — Codex reframes 17, 18, 37, 45 and 46 for the cards

Human interventions 51; decisions 50 and 51.

- **m5_01** (`log/prompts/codex/m5_01_card_room.md`; `scratch/codex/run_m5_01.sh`, 13:29 to 13:59): the club session
  resumed at Extra High, the GPU through `scripts/codex_gpu.sh`. Answer verbatim in `log/codex/m5_01_card_room_answer.md`.
  - Cameras only, by lens and lens shift: 17 (`blender/backstage.py`: 27–34–64 mm → 25.92–32.64–64 mm, the push-in led by
    a shift, the plate ending 88 px lower), 18 (the opening shifted 148 px right, back to the old framing by frame 36, the
    masks matching from there), 45 (`blender/lib/gr_club_probe.py`: 41–36–41 → 33–28.98–33 mm, the camera 215 mm along the
    station's x and the picture 460 px left; a stage edge and a spare cable seen in a wider proof kept out by the lens), 46
    (59 → 44 mm, 403 px left, 82 px down).
  - Its tools: `blender/card_projection.py` (projects the protected objects through each frame's camera and measures their
    distance from the card's box) and `blender/card_reframe_review.py` (the proof sheets).
  - Worst clearance at 1920x1080: 17, 26.4 px (the light, frame 59); 18, 34.2 px (the plate's backing, frame 4); 45,
    34.6 px (the lever's grip, from frame 104); 46, 38.3 px (the shell, frame 48). No intrusion in any of 398 frames.
  - Green, peak pixels per frame old → new: 17 2,093 → 1,919; 18 0 → 0; 45 3,907 → 2,540; 46 33,374 → 19,101 (the probe's
    light and its glints on the inspection glass, as before).
  - Frames: `scratch/m5/reframe/{17,18,45,46}/` (446 frames and 18's 120 masks, 640x360, 16 samples); proofs
    `scratch/m5/reframe/<shot>_box.jpg`; 12 min 27 s of final renders and 2 min 9 s of proofs (`codex_m5rf_test*`, `side45`).
- **m5_02** (`log/prompts/codex/m5_02_card_board.md`, with `scratch/m5/reframe_in/town_now.jpg`; `scratch/codex/run_m5_02.sh`,
  14:01 to 14:04): 37 (`blender/hotel.py`: 43 → 30.5 mm, the picture 288 px left and 36 px up; the path, focus and the ACT
  cue unchanged; the upward shift keeps the ceiling lamps out). Worst clearance 33.0 px (the board's brass corner, frame 84),
  the lettering at least 170 px clear, all 178 letters on the board in frame; no green. `scratch/m5/reframe/37/`, proof
  `37_box.jpg`. Answer: `log/codex/m5_02_card_board_answer.md`.
- **Checked here:** every proof sheet viewed; the cards' boxes drawn over the staged shots again
  (`scratch/m5/place/ov_rf_05_door.jpg`, `ov_rf_14_twodays.jpg`); `find -newer scratch/codex/m5_01.start` shows Codex wrote
  only to `blender/` and `scratch/` (and the GPU wrapper's logs). `sr_kit.camera` makes new camera data per call, so the lens
  shifts can't carry into other shots.
- **Power** (`log/render_logs/codex_m5rf_*_power.json`): GPU 24.7 Wh over both runs (17 7.7, 18 7.3, 45 4.6, 37 2.3, 46 0.5,
  proofs 2.3), UPS 83.1 Wh; peaks 115 W, 3,957 MiB of video memory, 2.8 GB of RAM.
- **Into the cuts:** `scripts/m3_cut.py` lists `scratch/m5/reframe` first among the previews, so the animatic, the
  continuous cut and the live test's upload all take the reframes. `.venv/bin/python -I scripts/m5_stage.py 17 18 45 46`,
  then `37` → `remotion/public/gen/shots/s{17,18,37,45,46}.mp4`, `timing/m5_sources.json`.
- **Archived:** the sent animatic to `archive/m5/notes51_before/` (with its `m5_sources.json` and a README).

## 130. 2026-12-25 — M5's animatic again, with the cards placed and the reframes

Human interventions 51 and 52; decisions 50 and 51.

- **Command:** `scripts/m5_animatic.sh 6` (log `scratch/m5/animatic_n51.log`): staged (only 17, 18, 37, 45 and 46 had new
  sources), rendered in 1,639 s at concurrency 6 → `review/m5/animatic_ids.mp4` (960x600, 8,895 frames, 6:10.6, 401.4 MB),
  `animatic.mp4` (327.8 MB), `animatic_ids_small.mp4` (16.7 MB, sent), `review/m5/animatic.jpg`. Sound: mean −17.8 dB, peak
  −1.0 dB, as before. The sent cut is in `archive/m5/notes51_before/`.
- **Checked:** one to three frames of every card (`scratch/m5/place/animatic_n51_cards.jpg`, 26 frames): each clear of
  what its shot is about, 37's board whole beside its card, 17's plate and 45's tube clear. Still covered, as plan question 64
  says: the band's heads in 47 under card 14.
- **The cards sheet:** `review/m5/cards.jpg` again (`npx remotion still CardSheet`), now 2500 x 2900 (`remotion/src/Root.tsx`):
  at 2650 the 20th card was cut off.
- **The strip:** `remotion/src/components/FactCards.tsx` leaves out an empty date (card 17 showed "(Dramatization, )"); in
  the next render.

## 131. 2026-12-25 — M5's gate passed; Gemini on card 11; 59 at 30 s; the live test's upload with the cards; the audit doc

Human interventions 53; decisions 52.

- **59 at 30 s** (`config/shots.json`): `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json` (9,255 frames, 6:25.6);
  `.venv/bin/python -I scripts/audio_edit.py` → `edit/audio/ignore-all-edit-nofallback.wav` and `-unfiltered.wav` (385.625 s;
  +1.9 dB, −14.5 LUFS, −1.0 dBTP, as before; `timing/audio_edit.json`, `edit/audio_edl.md`).
- **Card 11's second half** (`config/cards.json` "town"): Gemini in Chrome added, "in preview" → "still experimental", "desktop"
  dropped. Sources saved with `node scripts/fetch_page.mjs`: `docs/sources/google_help_chrome_auto_browse` (Google's help page:
  "Gemini in Chrome working as an agent is an experimental feature"; US and India, 18 or over, Google AI Plus, Pro or Ultra) and
  `google_chrome_ai_innovations`; `docs/sources/checks.json`; `.venv/bin/python -I scripts/sources.py` → `docs/sources.md`
  (20 cards, 55 quotes, all found). Measured box unchanged (480x335); seen clear of 37's board in the upload's frame.
- **The live test's upload with the cards:** `scripts/livetest_upload.sh 6` (new; log `scratch/livetest_upload.log`), which
  stages every shot's source at 1920x1080 (`scripts/m5_stage.py --hd` → `remotion/public/gen/shots1080/`, 729 MB, 28 s) and
  renders the edit's new `Upload` composition (`remotion/src/Root.tsx`; `Edit.tsx` takes the staged folder as a prop, captions
  off) in two parts, 1 to 56 and 59, joined without 57; rendered in 5,720 s at concurrency 6 →
  `edit/livetest/ignore-all-livetest.mp4` (1920x1080, 24 fps, 8,775 frames, 6:05.6, 1.83 GB, about 40 Mb/s for the grain;
  AAC 317 kb/s; −14.5 LUFS), with `scripts/livetest_cut.py --subtitles-only --reveal 56` → `.en.srt` (71 cues, unchanged) and
  `.txt` (each shot's source). No metadata or chapters in the file. The old upload (no cards, no look, 18 holding its door) is in
  `archive/m5/livetest_before_cards/`.
- **Checked:** a frame from the middle of every card, 44's card, 56's black and two of the end cards
  (`review/m5/livetest_upload.jpg`): every card whole and on the side the animatic has it, 44's writing legible at full size,
  the end cards after the black. Test stills first (`scratch/livetest_upload/test/`).
- **The audit doc:** `scripts/audit_prompt.py` → `docs/audit_prompt.md` (520 lines): the upload's times (the end cards from
  5:35.6; 57 described, not timed), what the attached video is, a warning that it carries the injection too, Google's stake,
  card 11's note, the human's agreement on card 13, and section F, what the production has found and fixed so far.
- **The live test's plan** (`docs/live_test.md`): Gemini's line (Plus, Pro or Ultra; US or India) and the upload's path.
- **The plan:** questions 57 to 64 answered, M5 passed, M6 started (`docs/plan.md`).

## 132. 2026-12-25 — The upload's colour tagged; M6 set out; the final's script; the release SRT

Decisions 53.

- **The live test's upload, tagged:** Remotion had encoded it with BT.601's matrix and no tag, which players take for BT.709
  (too red). Checked: frame 60 decoded with BT.601 is 3.9 from the rendered still (`scratch/livetest_upload/test/f60.png`)
  on average, against 5.3 with BT.709. `ffmpeg -i … -map 0 -c copy -bsf:v
  h264_metadata=colour_primaries=6:transfer_characteristics=6:matrix_coefficients=6:video_full_range_flag=0 -map_metadata -1
  -map_chapters -1 -fflags +bitexact -movflags +faststart` → `edit/livetest/ignore-all-livetest.mp4` now reads smpte170m;
  the same pixels (a frame's YUV hashes the same). `scripts/livetest_upload.sh` now renders with `--color-space=bt709`; its
  first two pieces are in `scratch/livetest_upload/bt601_pieces/` so that a rerun renders them again rather than joining
  them. The animatics in `review/m5/` have the same fault; they are review copies and stay as they are.
- **The final's script:** `scripts/m6_final.sh` (new, after Chapter One's, via the series' template): stages at 1080
  (`scripts/m5_stage.py --hd`) and at half size, renders `Final` (new in `remotion/src/Root.tsx`: the edit with the sung line
  burned in, from `gen/shots1080`) at CRF 16, BT.709 tagged, AAC 320k, then `EditIds` for notes, a small copy and a sheet.
  Not run yet: the finals come first.
- **The release SRT:** `.venv/bin/python -I scripts/srt.py` → `subtitles/ignore-all.en.srt` (69 cues, 0:08.4 to 5:34.0,
  the shortest 0.71 s); the sung lines only, until question 67 is answered.
- **The plan:** M6's order of work (decisions 53) and questions 65 to 68 (the Shorts, the thumbnail, the release's
  subtitles, the credits) in `docs/plan.md`.
- **Codex m6_01** (the Blender finals' script, its check and a timing test; `log/prompts/codex/m6_01_finals_script.md`,
  `scratch/codex/run_m6_01.sh`) started 16:47; its report is the next entry.

## 133. 2026-12-25 — Codex m6_01: the Blender finals' script, its check against the previews, the timing test; the finals started (GPU: Blender)

Decisions 53 and 54.

- **Codex m6_01** (`log/prompts/codex/m6_01_finals_script.md`; `scratch/codex/run_m6_01.sh`, 16:46 to 17:35, resuming the club
  session; answer `log/codex/m6_01_finals_script_answer.md`, its report `review/m6/report.md`):
  - `scripts/m6_renders.sh` (new): every purely rendered shot's command in one table, as its approved preview had it, with
    only the size, samples and output changed; jobs by shot or `all`, `SKIP=`, `CHECK=1`, `TEST=1`, `DRY_RUN=1`; resumable;
    each job through `scripts/codex_gpu.sh render` (the GPU lock, the 18 GB cap, a 4 h timeout). Finals to
    `assets/gen/blender/m6/<shot>/<shot>_NNN.png`.
  - `scripts/m6_check.py` (new): each shot's middle frame rendered again at its preview's size and samples
    (`scratch/m6check/`) against the preview's frame; sheets `review/m6/check_01.jpg` to `_05.jpg`, `check.csv`. Twenty-one
    match within one level and all but three within two. 38 differs by 17.9 levels on average (the scroll, decisions 54), 43
    by 4.8 and 13 by 2.9 (the repairs of production log 47). 27, 28, 30, 31, 39 and 42 rendered on the CPU match their CPU
    previews to the pixel (`review/m6/cpu_controls.csv`).
  - The timing test: three frames of each shot at 1920x1080 and the finals' samples (`scratch/m6test/`), 108 frames, plus
    neighbouring frames for texture; sheet `review/m6/test_finals.jpg`, `fine_lines.jpg`, `timing.csv`, `grain.csv`,
    `test_frames.csv`. Warm times from 1.9 s a frame (46) to 11.7 s (41); the set without 38 and 44, 4,049 frames, about
    5 h 18 min. Peaks 10.2 GiB of RAM (41) and 6.1 GiB of video memory.
  - The hybrids' Blender layers, audited without rendering (`review/m6/layers.md`; decisions 54).
  - Green only on the probe and in its light or reflections (6, 17, 19, 24, 40, 41, 45, 46, 48, 53).
  - Power over its 75 wrapper runs (`log/render_logs/codex_m6*_power.json`): GPU 43.9 Wh, UPS 236.0 Wh, 54.6 min of renders.
- **Checked here:** the report, the check sheet, `38_scroll.jpg` and the test sheet, all viewed. `find -newer
  scratch/codex/m6_01.start` shows Codex wrote only `scripts/m6_renders.sh`, `scripts/m6_check.py`, `review/m6/`, `scratch/`,
  its answer and the wrapper's logs; no scene file changed (`git diff blender/` is empty).
- **Changed here:** shot 6's recipe to `band=v2` (decisions 54).
- **The finals started:** `scripts/power_run.sh m6_pure 'SKIP=38,44 scripts/m6_renders.sh all'` at 17:47 (log
  `scratch/m6_pure.log`), 32 shots, 4,049 frames → `assets/gen/blender/m6/`; its results in the next entry.

## 134. 2026-12-25 — The Blender finals at 1080: 32 shots, 4,049 frames, checked against their previews (GPU: Blender)

- **The render:** `scripts/power_run.sh m6_pure 'SKIP=38,44 scripts/m6_renders.sh all'`, 17:36 to 22:41 (5 h 05 min; log
  `scratch/m6_pure.log`), every job through `scripts/codex_gpu.sh render` → `assets/gen/blender/m6/<shot>/<shot>_NNN.png`,
  1920x1080, Cycles on the GPU at the recipes' sample ceilings (96 or 128, adaptive, denoised). Every shot whole: 4,049
  frames, and 18's 72 door mattes. 8.7 GB. Power (`log/render_logs/m6_pure_power.json`): GPU 876.6 Wh, mean 172 W, peak
  435 W; UPS 2,129.9 Wh, mean 414 W (127 of 18,125 UPS readings failed); peak video memory 6.1 GB, lowest available RAM
  24.3 GB, swap unchanged at 6.0 GB. 38 waits for the scroll fix (decisions 54); 44 keeps its 1080 render.
- **Checked:** `.venv/bin/python -I scripts/m6_sheets.py` (new) → a sheet per shot, `review/m6/<shot>.jpg` (eight frames,
  each over the approved preview's same frame), `review/m6/finals.jpg` (every middle frame) and `review/m6/finals.csv`.
  - Brightness: every shot within 0.1 to 2.2 levels of its preview, all a little darker (37 the most).
  - Motion: each shot's frame-to-frame change follows its preview's (correlation 0.997 to 1.000 over 17 shots, the final never
    more than 1 level above the preview on any frame), so the jumps in the table are the shots' own cuts and moves (21, 42), not
    flicker or fireflies.
  - Green only where the probe is: 6, 17, 19, 24, 40, 41, 45, 46, 48 and 53 (at most 7.5% of the frame, in 46's close-up; the
    LED and its light, as on 24's envelope).
  - 1:1 crops of eight shots (`review/m6/finals_crops.jpg`): the lettering, the fur, the switchboard's metal and the
    typewriter's page clean and sharp, no smearing from the denoiser.
  - All sheets viewed.
- **The cut picks them up:** `assets/gen/blender/m6` is first in `scripts/m3_cut.py`'s list of motion folders, so the staging
  (`scripts/m5_stage.py`) takes the 32 finals; checked by listing every shot's source: 38 still comes from its preview,
  44 from `scratch/livetest/motion44`, the hybrids and her shots from their M4 composites.

## 135. 2026-12-25 — The SeedVR2 test on 33 and 47; Codex m6_02 started (GPU: ComfyUI)

Decisions 55.

- **The script:** `scripts/m6_upscale.py` (new; Twelve Months' `upscale_sources.py`, same author, MIT, cut down to one
  source a call): SeedVR2 7B sharp on a folder of frames or an mp4 at a factor, in pieces of 49 frames overlapping by 8
  and cross-faded, the VAE in 1536 px tiles, colour matched in Lab, seed `main`; resumable; `upscale.json` beside the
  frames.
- **The test:** `scripts/comfy_batch.sh m6_upscale_test '.venv/bin/python -I scripts/m6_upscale.py
  assets/gen/m4/hybrid/33/s101 scratch/m6_upscale_test/33 --factor 1 --frames 40:88' '.venv/bin/python -I
  scripts/m6_upscale.py assets/gen/m4/comp/m4_47_720p_gated_s100 scratch/m6_upscale_test/47 --factor 1.5 --frames 1:49'`
  (log `scratch/m6_upscale_test.log`), 22:49 to 22:53: 33 at 1920x1080 in 116 s (2.4 s a frame), 47 from 1280x720 to
  1920x1080 in 92 s (1.9 s a frame). Power (`log/render_logs/m6_upscale_test_power.json`): GPU 13.6 Wh, peak 535 W; UPS
  28.2 Wh. Peak video memory 17.9 GB; lowest available RAM 20.3 GB, swap up from 6.0 to 12.0 GB; RAM back to 35.2 GB
  after the server stopped.
- **Checked:** `.venv/bin/python -I scripts/m6_upscale_check.py` (new) → `review/m6/upscale_test.jpg` (1:1 crops against
  Lanczos), `upscale_test_47_strip.jpg` (six consecutive frames of her face), `upscale_test_33_coupe.jpg` (the coupe at
  44 to 54). 47: her face, the mole, her hair and the card backs sharper, the same face from frame to frame; 33 at 1x a
  smaller gain. Frame-to-frame change up about 0.3 levels (33: median 1.55 to 1.86; 47: 0.67 to 0.98; correlation with
  the source's 0.972 and 0.986); in 47's still curtain 0.06 to 0.41. Mean colour within 1.1 levels. No letters drawn.
  The coupe's mint pixels at 48: 49 in s101, 70 after (question 50). All viewed.
- **Codex m6_02** (`log/prompts/codex/m6_02_scroll_plates.md`, `scratch/codex/run_m6_02.sh`): 38's scroll constant and
  full-size routes for the nine plates, started 22:56; its report is a later entry. Its script keeps frames that are
  there, so m6_01's check and test frames of the hotel shots (13, 21, 37, 38, 39, 42, 43, 44) went from
  `scratch/m6check/` and `scratch/m6test/` to `scratch/m6_01_hotel/` first, so a check after the fix renders afresh.

## 136. 2026-12-25 — The 1080 routes for the generated layers, tested on stand-ins (CPU)

Decisions 55.

- **SeedVR2's jobs:** `scripts/m6_upscale_jobs.py` (new): every picked LTX take of the hybrids (34 segments of 19 clips,
  2,562 frames, 1280x704 → 1920x1056 → `assets/gen/m6/clips/`) and every picked M4 composite of her shots, 29's opening
  take included (12, 1,580 frames, 1280x720 → 1920x1080 → `assets/gen/m6/comp_up/`), at 1.5x in one ComfyUI session:
  46 jobs, 4,142 frames, about 2 h 20 min at the test's speed. `--list` prints them. `scripts/m6_upscale.py` now decodes
  an mp4 whole with ffmpeg first (OpenCV's seek by frame number is not exact in H.264) and keeps its pieces in
  `scratch/m6_upscale_pieces/`, not beside the frames.
- **The hybrids:** `scripts/m4_hybrid.py comp <clip> --hd` reads each take's frames from SeedVR2's version (checked: as
  many as the mp4, all 1920x1056), so its scaling to 1920x1056 leaves them as they are; LTX's own outlines still come
  from beside the mp4. → `assets/gen/m6/hybrid/<clip>/<tag>/`, reviews to `review/m6/`.
- **Her shots:** `scripts/m4_composite.py comp <shot> --hd`: the same frames, windows and cuts at 1920x1080; under her
  the 1080 plate (`assets/gen/blender/m6/plates/`, the M4 plate's folder names) or the 1080 hybrid (7, 51; 51's sing
  plate and beauty are 1080 already: 123 and 315 frames); over it the SeedVR2 composite, by Codex's matte scaled to 1080,
  grown 3 px and feathered 1.5 px, so the matte's soft edge falls on the set and her edge is the upscaled picture's.
  Only Codex's mattes (all twelve picked takes have one). → `assets/gen/m6/comp/<take>/`.
- **The order:** `scripts/m6_comp.py` (new): the 19 hybrid composites with the arguments their picks were made with,
  then the 12 of her takes, 29's opening before 29. `--list` prints them.
- **The cut:** `scripts/m4_cut.py`'s `her_take` and `hybrid_shot` take the M6 folder once it is whole, M4's until then.
- **Tested** with stand-ins, `M6_TEST_DIR=scratch/m6_hdtest` (a test-only switch in both scripts that puts every M6
  folder under it):
  - 33's hybrid from its takes scaled to 1920x1056 the way M4 scales them: all 127 frames bit-exact with the picked
    `assets/gen/m4/hybrid/33/s101`, so the route changes nothing but the take's pixels.
  - 47, 29 (its opening take, then its LongCat take with the opera glasses' cut) and 7 (over the hybrid), from their
    M4 plates and composites scaled to 1080: brought back to 720, each within 0.25 to 0.56 levels of its M4 composite on
    average (resampling), every frame there.

## 137. 2026-12-25 — Codex m6_02: 38's scroll fixed, full-size routes for the ten plates (GPU: Blender)

Decisions 54 and 55.

- **Run:** `scratch/codex/run_m6_02.sh` (resuming the club session, Extra High, the GPU through `scripts/codex_gpu.sh` and the
  auto-reviewer; brief `log/prompts/codex/m6_02_scroll_plates.md`), 22:56 to 23:26, exit 0; the session's totals 695.9M input
  tokens (686.6M cached), 1.11M output (240.5k reasoning). Answer `log/codex/m6_02_scroll_plates_answer.md`, report
  `review/m6/plates.md`.
- **38:** `blender/lib/gr_hotel.py` now names the scroll's lead `SCROLL_LEAD` (250 mm) and the ticket roll's `TICKET_LEAD`
  (141.545 mm); `blender/hotel.py` uses the first; `assets/gen/blender/lib/hotel.blend` rebuilt (the old library, the same
  file as in the manifest, in `archive/m6/hotel_lib_before_m6_02/`). 38's middle frame against its preview: 17.9 levels on
  average before, 0.00003 after; frames 1, 103 and 205 within one level (`review/m6/38_scroll_fixed.jpg`, viewed: the paper
  reaches its clip). 42 unchanged (0.0507 before and after), and the middle frames of 13, 21, 37, 39, 43 and 44 within one
  level of m6_01's checks (`review/m6/hotel_check.jpg`, `hotel_vs_m6_01.csv`): no hotel final changes.
- **The plates:** `club_plates.py`, `verse1_plates.py`, `street_plates.py` and `poster_clean.py` take `mode=m6` (1920x1080, 128
  samples, an output folder), the defaults as before. `scripts/m6_renders.sh` has a `plates` group, apart from `all`: p4, p8,
  p12, p15, p23, p29, p29pov, p36, p47, p50, 932 frames (29's 75 street frames and 26 opera-glasses frames the edit uses), each to
  `assets/gen/blender/m6/plates/<shot>/<the M4 plate's folder>/`, the names `scripts/m4_composite.py --hd` maps to (checked with
  `DRY_RUN=1`). `scripts/m6_check.py` checks plates as well (`--list-plates`).
  - Check at 960x540 and 32 samples against the approved plates (`review/m6/plates_check.jpg`, `plates_check.csv`): all within
    0.006 levels on average; 12 has 56 pixels over 24, 8 none, because their M4 plates were smoothed after Blender
    (`blender/verse1_antialias.py`, production log 81); against the unsmoothed renders both match within one level. 36 has four
    pixels at the probe's arm in the haze up to 8 levels. Codex reproduced M4's render order for the check (the keys before the
    motion) with an in-memory warm-up, same seed and scene.
  - Test at 1920x1080 and 128 samples, three frames each (`review/m6/plates_test.jpg`, viewed: each plate as approved, green only
    at the probe): 3.1 to 7.7 s a frame; peaks 6.9 GB of RAM and 5.7 GB of video memory; estimate 1 h 22 min for the plates,
    1 h 36 min with 38.
- **Checked here:** the report and the three sheets viewed; `find -newer scratch/codex/m6_02.start` shows Codex wrote only the
  six Blender files, `scripts/m6_renders.sh`, `scripts/m6_check.py`, the library, `review/m6/`, `scratch/` and its answer; its
  diff has no process, network or delete calls beyond a temp file of its own.
- **GPU:** 38 wrapper calls, one at a time, about 19.5 Wh GPU and 83 Wh UPS in 18 min of rendering. The eight hotel checks reused
  m6_01's log names, so their `_power.json` spans both runs; their share here is summed from the 1 s samples after 22:56.
- **Next:** 8 and 12 at 1080 are raw Cycles, as Codex left them; their thin moving edges get the same test for chatter as at
  M4 once rendered, and the smoothing only if they need it.

## 138. 2026-12-26 — SeedVR2 on every generated layer (GPU: ComfyUI)

Decisions 55; production logs 135 and 136.

- **Run:** `scripts/comfy_batch.sh m6_upscale '.venv/bin/python -I scripts/m6_upscale_jobs.py'`, 23:31 to 02:09 (9,502 s),
  exit 0, no errors. All 46 jobs whole (`--list`): 34 hybrid take segments, 2,562 frames, 1920x1056 →
  `assets/gen/m6/clips/<segment>/<segment>_s<seed>/`; 12 of her composites, 1,580 frames, 1920x1080 →
  `assets/gen/m6/comp_up/<take>/` (7.7 GB). 2.3 s a frame with the pieces' overlaps. The pieces (7.8 GB,
  `scratch/m6_upscale_pieces/`) and the decoded takes (1.3 GB, `scratch/m6_upscale_src/`) are scratch.
- **Memory:** lowest available 19.3 GB, peak swap 6.2 GB, peak video memory 16.9 GB; 34.2 GB available after the stop.
- **Power:** GPU 641.3 Wh (mean 242.5 W, peak 581.7 W), UPS 1,069.5 Wh (mean 408.1 W, peak 774 W; 40 UPS samples failed),
  `log/render_logs/m6_upscale_*`.
- **Check:** `.venv/bin/python -I scripts/m6_upscale_sheet.py` (new) → `review/m6/upscale_batch.csv`, `upscale_batch.jpg`
  (every job's middle frame), `upscale_batch_crops.jpg` (1:1, source beside upscale, eight jobs).
  - Every upscale has its source's frames, one for one. Brought back to the source's size, 1.1 to 4.3 levels from it on
    average, and no frame more than 2.1 levels above its job's mean (3's second segment, frame 2): no bad piece, no seam
    at the cross-fades.
  - About one level darker (red 0.5 to 1.2, green and blue 0.05 to 1.1).
  - Frame to frame, the upscale changes 0.3 to 1.9 levels more than its source (the detail it adds). The most is in the
    fast moves: 3 (7.8 → 9.7), 51f's second segment (7.9 → 8.8) and 25's second (6.4 → 7.5). The worst single steps are
    the sources' own cuts (51's 72.9 → 73.2, 29's 81.0 → 82.0). 3 and 25 are the camera moves that flickered at M4 (human
    interventions 38, 43): to be watched in motion once composited.
  - Viewed: sharper hair, fabric, the cards, the flap numerals, 29's posters; no shape changed. The grey bassist in 51e's
    take is in its LTX take as it was; the hybrid takes only the people from it, as at M4 (to be checked on the 1080 comp).
- **Also:** `scripts/m6_antialias.py` (new), the chatter test and smoothing of `blender/verse1_antialias.py` (production
  log 81) for any frame size, for 8's and 12's plates at 1080. Report mode on the approved M4 plates (`8/motion_r2`,
  `12/motion_r2`, `12/motion`): peak 3, no pixel over 3, as at M4.
- **Next:** 38 and the ten plates at 1080 (started 02:10), and the hybrids' composites on the CPU beside them.

## 139. 2026-12-26 — 38 and the ten plates at 1080; every generated layer composited at 1080 (GPU: Blender; CPU)

Decisions 55; production logs 136 to 138.

- **Render:** `scripts/power_run.sh m6_scroll_plates 'scripts/m6_renders.sh 38 plates'`, 02:10 to 03:50 (6,037 s), exit 0:
  38 (205 frames, 864 s) → `assets/gen/blender/m6/38/`, then the ten plates, 932 frames →
  `assets/gen/blender/m6/plates/<shot>/<folder>/`, all whole. GPU 267.2 Wh (mean 159.3 W, peak 412.7 W, peak 5.7 GB of
  video memory), UPS 615.4 Wh (mean 347.6 W, peak 675 W; 34 samples failed); lowest available RAM 21.8 GB, peak swap
  7.3 GB (the composites ran beside it). `log/render_logs/m6_scroll_plates_*`, `codex_m6_s38_*`, `codex_m6_p*_*`.
- **38:** `.venv/bin/python -I scripts/m6_sheets.py` again, now with 38 → `review/m6/38.jpg`, `finals.csv`, `finals.jpg`:
  1.3 levels darker than its preview, no spikes, no green. Viewed: as the preview, the paper reaching its clip.
- **The plates:** `.venv/bin/python -I scripts/m6_plate_sheets.py` (new) → `review/m6/plates/<shot>_<folder>.jpg` (the
  1080 plate over the approved M4 plate, eight frames each) and `review/m6/plates_final.csv`. All within 0.54 levels of
  M4's (29's opera glasses the most), their frame-to-frame curves correlated 0.986 to 1.000, green only at the probe
  (at most 0.66% of 47's frame). Viewed: as approved, the band moving.
- **8 and 12:** `scripts/m6_antialias.py` (production log 138) on `8/motion_r2` and `12/motion_r2` at 1080: peak 5, 30 and
  274 pixels over three (raw Cycles chatters on the thin moving edges, as at M4). With `--publish`: 8 clean after three
  passes, 12 after one; 27,399 and 25,995 pixels changed in all (at most 349 and 1,405 in a frame); tested again, both peak
  3 with no pixel over. The raw frames are in `scratch/m6aa/before_aa/`.
- **The hybrids:** `scripts/capped.sh 10 nice -n 10 .venv/bin/python -I scripts/m6_comp.py --only hyb`, 02:19 to 02:50, all
  19 whole (`assets/gen/m6/hybrid/<clip>/<tag>/`, reviews `review/m6/hybrid_*.mp4`); peak memory 9.9 GB, under the cap.
- **Her shots:** `scripts/capped.sh 14 nice -n 10 .venv/bin/python -I scripts/m6_comp.py --only her` (7 and 51 after the
  hybrids, the others as their plates landed), all 12 whole (`assets/gen/m6/comp/<take>/`, reviews
  `review/m6/<take>_move.mp4`); peak memory 2.6 GB. 51 stopped first: `m4_composite.py --hd` sent its sing plate to the
  M6 plates' folder, but 51's sources are already 1080 and stay where they are; fixed (one line in `plate_frame`).
- **Check:** `.venv/bin/python -I scripts/m6_comp_check.py` (new) → `review/m6/comp_check_hyb.csv/.jpg`,
  `comp_check_her.csv/.jpg` (each 1080 composite brought back to M4's size against M4's, and 1:1 crops where they differ
  most).
  - Hybrids: 0.04 to 4.1 levels from M4 on average, at most 1.5% of a frame more than 24 levels off (15a's guests);
    frame-to-frame change at most 0.8 levels above M4's (15a), and no single step more than 1.7 levels above it.
    3 and 25, the camera moves that flickered at M4 (human interventions 38, 43): 0.06 and 0.52 levels from M4, their
    change 7.79 → 7.81 and 4.91 → 5.02. The room is Codex's 1080 beauty as before; only the people's pixels change.
  - Her shots: 1.1 to 4.4 levels from M4 (29's and 50's the most), at most 1.6% of a frame more than 24 levels off;
    frame-to-frame change at most 0.3 levels above M4's, no single step more than 1.1 above it.
  - Viewed: sharper faces, hair, nails, cloth, the cards and the watch chain; the same faces (the mole in every one), poses
    and cuts; 47's right arm whole through the shot (frames 10 to 128); 51e's band stays black silhouettes. Her edge at
    2x (7) has the soft rim of the M4 composite's own edge against the silhouettes, sharper, no wider.
- **Next:** the first candidate, `scripts/m6_final.sh rc1`.

## 140. 2026-12-26 — The first release candidate, checked; the live test's upload is one frame late (CPU)

Decisions 55; production logs 132, 139.

- **Render:** `scripts/m6_final.sh rc1`, 03:58 to 07:09, exit 0. The staging (`scripts/m5_stage.py --hd`, then at half size)
  took every shot from its M6 source: the 32 Blender finals and 38 from `assets/gen/blender/m6/`, her twelve shots from
  `assets/gen/m6/comp/`, the nineteen hybrids from `assets/gen/m6/hybrid/`; 44 is the approved 1080 staging of the live
  test's upload (production log 131), kept because it is newer than its source.
  - `renders/final/ignore-all_1080p_rc1.mp4`: 5,806 s at concurrency 6. 9,255 frames, as the timing map has; 1920x1080
    H.264 CRF 16 (37.5 Mbit/s), yuv420p, tagged BT.709; AAC 48 kHz 317 kbit/s; 385.643 s (the picture 385.625 s); 1,822 MB.
  - `review/m6/final_rc1_ids.mp4` (EditIds, each shot named under the picture, 1920x1200 from the half-size staging):
    5,512 s. `review/m6/final_rc1.jpg`, 48 frames.
  - The script's small copy (CRF 31 at full size) came to 41.4 MB, over the 30 MiB a file can be sent. A two-pass copy at
    500 kbit/s, 1920 wide, was 27 MiB, but blocked the dark shots and lost the cards' fade-ins (shot 20's card 6, viewed).
    `review/m6/final_rc1_ids_small.mp4` is now 1280x800, two passes at 520 kbit/s with AAC 96 kbit/s: 28.1 MiB, the fade
    held. Both others are in `scratch/send_rc1/`. `scripts/m6_final.sh` makes the 1280 copy from now on.
  - Memory: lowest available 13.5 GB, peak swap 7.3 GB, peak load 20.3 (`log/render_logs/m6_final_rc1_mem.log`); a CPU
    render, so no power log. `log/render_logs/m6_final_rc1.out` (Remotion's zod version warning again, harmless as
    before).
- **Sound:** −14.5 LUFS integrated, true peak −1.0 dBTP, LRA 6.2 LU, the same as the edit's sound
  (`remotion/public/gen/edit.wav`), whose +1.9 dB of gain stops at the peak half a decibel short of the series' −14
  (production logs 7, 57).
- **Sync:** `.venv/bin/python -I scripts/av_check.py renders/final/ignore-all_1080p_rc1.mp4 0 9255 1 2 5 20 75 150 240 320 330`:
  lag 0.000 ms at every point, level within 0.03 dB, correlation at least 0.9996. From 336 s the edit's sound is digital
  silence (the live test's placeholder and the end cards), and rc1's is too (−91 dB).
  - `scripts/av_check.py` came from the setup template and had not been run on this project. It assumed 30 fps and
    `mix.wav`, and looked only ±40 ms either way, under one frame at 24 fps. Now 24 fps (the timing map's), the edit's
    sound, and ±200 ms.
- **The live test's upload:** `.venv/bin/python -I scripts/av_check.py edit/livetest/ignore-all-livetest.mp4 0 8775 5 60 150 240 320`:
  the sound is **42.667 ms late** (2,048 samples at 48 kHz) at every point, correlation at least 0.9998, level within
  0.02 dB. The unjoined film piece (`scratch/livetest_upload/bt601_pieces/film.mp4`) measures 0.000 ms, so the join in
  `scripts/livetest_upload.sh` (ffmpeg's concat demuxer with stream copy) kept AAC priming it should have trimmed. Not
  changed: the human has had the file since production log 131 and may already be recording with it. Question 69.
- **Viewed:** the sheet; 30 frames at full size from 3, 7, 15b, 25, 29, 47, 50, 51, 54 and 55, with 1:1 crops of her
  edges in 7, 47 and 50: clean against the curtain and the posters, no halo, the mole in each; 47's right arm whole; the
  cards, the sung line and the labels in place.
- **The M5 sources kept:** `timing/m5_animatic_sources.json` (new) is `timing/m5_sources.json` as at commit 2cf6483, what
  the M5 animatic showed when the gate passed. `m5_stage.py` rewrites `m5_sources.json` with each staging, and rc1's
  staging did (it now lists the M6 sources). `scripts/m6_sheets.py` and `scripts/m6_check.py` compare the finals with the
  frozen copy; `scripts/m6_renders.sh`'s comment says so.
- **The thumbnail (question 66):** `.venv/bin/python -I scripts/m6_thumb_sheet.py` (new) → `review/m6/thumbnail_candidates.jpg`,
  three frames from each of five shots at 1080: 51's watch before the probe (frames 215, 262, 300), 51's crowd on its
  feet (30, 60, 380), 54's tote board at 99 (40, 150, 260), 53's "No." (5, 13, 22) and 26's marquee (30, 60, 90). The
  plan's "counter at 99 (53)" is 54's; 53 is the probe's close-up.
- **The coupe (question 50):** mint pixels (green over 1.1 times red and 1.05 times blue, and over 90) in 33's box
  (1150, 500, 1370, 720), frames 44 to 54, counted inline with numpy from `assets/gen/m4/hybrid/33/s101` and
  `assets/gen/m6/hybrid/33/s101`: M4 [0, 0, 0, 27, 49, 41, 37, 29, 19, 8, 3], 213 in all; M6 [0, 0, 0, 0, 43, 16, 13, 23,
  20, 16, 11], 142. The glint is weaker at 1080 than in the approved M4 hybrid. The test in production log 135, which
  upscaled the finished composite, had it stronger (49 → 70).
- **Next:** the M6 gate in `docs/plan.md` with rc1, and the labelled small copy to the human.

## 141. 2026-12-26 — 51's hand at the watch mended at 1080; Skydive's set-up cut for a preview (CPU)

Human interventions 55 to 57; production logs 124, 125, 139, 140.

- **The hand:** "the hypnotist's hand at the pocket watch scene seems to have regressed with the upscaling" (human
  interventions 55). Started once Sugar Push's ComfyUI had left the GPU, as asked: a watch on its process and the GPU
  (free for two minutes from 09:08), CPU only after it.
  - Found: in rc1's 51 (`assets/gen/m6/comp/m4_51_720p_gated_s102/`), from 250 to 275 the plate shows through jagged holes
    in her hand where the chain crosses it, with a loose piece of skin beside it at 258. Over her hand, against M4's
    composite brought to 1080: within 1.4 levels to 240, then 12 to 28 from 245 to 269 (`scratch/` sheets).
  - Cause: the watch cut is hybrid clip 51f (not her take, which is laid only in the face cut). Its carry ("track": "ltx",
    "rigid_after": 241) measured LTX's motion on the frames it was given, at M6 SeedVR2's. Past 241 each step is one
    homography fitted to the DIS field, and on the sharper frames the fit came out otherwise: the carried hand (key 241's
    picture) no longer met its outline.
  - Fixed: `scripts/m4_hybrid.py` in HD measures the carry's motion on the mp4's own frames, as at M4 (`take_frames(path,
    upscaled=False)`), and takes only the picture from SeedVR2's. rc1's composites moved to `archive/m6/51_hand_rc1/`
    (README). `scripts/capped.sh 10 nice -n 10 .venv/bin/python -I scripts/m6_comp.py --only hyb 51f` (127 s, 125 frames,
    peak 8.1 GB), then `... --only her 51` (34 s, 438 frames, 123 laid, peak 2.6 GB).
  - Check: over her hand, the new 51 is within 0.2 to 0.3 levels of M4's from 241 to 280 (rc1 12 to 28), and within 1.4
    everywhere in the watch cut; whole frames within 1.2. Viewed: the hand whole, as M4's, no loose piece. Side by side at
    half speed, rc1 and the fix, frames 225 to 290: `review/m6/n55_hand51_ab.mp4`.
- **Skydive's set-up:** the human's screen recording, `~/Downloads/Screen Recording 2026-12-25 at 23.41.40.mov` (151.8 s,
  2032x1352, variable frame rate about 43 fps, no sound, BT.709), copied to `assets/capture/skydive_setup/` (private,
  git-ignored). Viewed every 5 s, and every second over the first 30: Skydive's window, then its guide beside System
  Settings and the override (1 to 28 s), the password (25 to 28 s), Screen Recording (30 to 90 s), "Press … to start
  Skydive" (95 to 110 s), done. The account's name and initials in the chat app's sidebar, the one thing to take out
  (human interventions 57), stay at one place throughout.
  - Preview: `ffmpeg -ss 1.0 -t 27.5 -i assets/capture/skydive_setup/skydive_setup_2026-12-25.mov -vf
    "delogo=x=680:y=998:w=142:h=38,crop=1440:810:590:335,scale=1920:1080:flags=lanczos,fps=24,format=yuv420p" -an -c:v
    libx264 -crf 16 -preset slow` (BT.709 tags) → `review/m6/n56_skydive_setup_preview.mp4`: the guide window and the
    warning in full, at real speed, the name filled in from the sidebar round it (nothing of it left). The warning's text
    reads at 1080. No card yet: its words go to the human first.

## 142. 2026-12-26 — 51's hand as one picture; Skydive's set-up inside the film, options (CPU)

Human interventions 58; production logs 121, 124, 141.

- **The hand:** "Hand is slightly better, but there's still fingers that are flickering in and out of existence" (human
  interventions 58). The GPU was offered (the human's own test hadn't started); the work needed only the CPU.
  - Found, frame by frame against M4's composite: production log 141 brought 51's hand back to M4's, and M4's has the
    flicker too, in two ways. From 201 to 240, 51f's carry mixes its two anchors, LTX's frame 209 and key 241, whose fingers
    lie otherwise: the index fingernail fades out about 225, the top nail ghosts pink from 214 to 229. From 241 to 275 the
    picture is key 241's alone, but her outline is SAM's, Blender's mask and the gap fill, frame by frame, and lets LTX's own
    fingertips and smudges come and go (253, 258 to 260, 265, 267).
  - Changed: her hand is now one picture. `config/hybrid.json` 51f gets "hand" (key 241, frames 201 to 278, the hand's box
    and wrist line in the key's pixels). `scripts/m4_hybrid.py` `hand_pictures()` cuts the hand out of key 241 once (skin,
    nails and the chain's loops on it; the chain hanging below and the key's own curtain left out). In HD the composite
    carries that picture, its alpha and a 30 px zone round it, exactly as the span carries key 241 (the same LTXFlow along
    LTX's motion, rigid after 241, settled at the joins), but from 201 and never mixed with frame 209. Inside the zone her
    outline is the hand's own and the picture is the hand's; outside it nothing changes. M4 (no `--hd`) is unchanged.
  - Runs: production log 141's composites moved to `archive/m6/51_hand_r141/` (README); then `scripts/capped.sh 12 nice
    -n 10 .venv/bin/python -I scripts/m6_comp.py --only hyb 51f` (175 s, 125 frames, peak 10.1 GB) and `... --only her 51`
    (35 s, 438 frames, peak 2.6 GB). Viewed: one shape throughout, but a dark round blob under the wrist from 258 to 266, the
    key's own curtain taken in when the outline was filled, showing over the plate's brighter curtain. That try moved to
    `archive/m6/51_hand_r142a/` (README); curtain-coloured pixels (value under 85, red) left out of the alpha; the same two
    commands again (171 s, peak 10.0 GB; 34 s, peak 2.6 GB) → `assets/gen/m6/hybrid/51f/s115-carry-own/`,
    `assets/gen/m6/comp/m4_51_720p_gated_s102/`.
  - Check: every other frame from 202 to 274 around the hand, and 1:1 crops under the wrist from 258 to 270, against
    production log 141's. The same fingers and nails in every frame, nothing fading or ghosting, no stubs or specks, no
    blob; the wrist joins the forearm with no seam; the chain hanging from the fist meets the plate's chain. Side by side at
    half speed, production log 141's and now, frames 190 to 300: `review/m6/n57_hand51_ab.mp4` (labels drawn with PIL,
    `ffmpeg -framerate 12 ... -crf 18`, BT.709 tags).
- **Skydive's set-up inside the film** (human interventions 58: "I want the video to be inline"): options worked out from
  `timing/map.json`, `config/cards.json`, `config/shots.json`, the sheet of 20 and the preview (production log 141).
  - 20's blind is held to frame 74 and snaps up from 75 to 77 (the window's mean brightness 186.6 → 49.8, from
    `assets/gen/blender/m6/20/`), at 1:59.6, on "a window". After it the camera pushes through to the neighbour's TV with
    her singing (decisions 26).
  - The recording's beats, in the preview's own time (`review/m6/n56_skydive_setup_preview.mp4`, the source from 1.0 s),
    from the mean change frame to frame over its right half at 480x270 (numpy, inline) and a strip of a frame a second:
    the chat app to 1.7 s; Skydive's own window 1.7; its guide beside System Settings 4.9 (steps lit in turn); the "Choose
    Apps" dialog 9.3; the warning 11.3, its list in at 14.4; scrolling and OK on each item 16.9 to 23.7; Allow 24.2; the
    password 26.2. Production log 141's beats (1 to 28 s and so on) were in the source's time, read off by eye.
  - Inline places, edit time: through the blind, 2:00.0 to 2:12.8 (12.8 s: preview 11.4 to 24.2, the whole warning to Allow
    at real speed); the door, 19 to 21, 1:53.3 to 2:12.8 (19.5 s: 4.7 to 24.2, the guide's steps and the warning, no cut);
    in place of 18 and 19, 1:45.6 to 1:56.5 (10.9 s: 4.7 to 15.6); 18 to 21, 1:45.6 to 2:12.8 (27.2 s: 0.3 to 27.5, all of
    it; the warning arrives at 1:56.6, on "Now I see"); verse 3's 27 and 28 (7.6 s, too short). None changes the edit's
    length; d (in 57) adds about 27.5 s.
  - Seen in the preview's frames: the warning's own list shows real apps with their icons (Messages, Mail, Safari, Chrome,
    ChatGPT, Claude and others). The chat app's window at the left shows chat titles in its sidebar. The dark band above
    System Settings, top right, is free for the card.
  - Written up as question 70's new options in `docs/plan.md`.

## 143. 2026-12-26 — Skydive's set-up inside the film: the shot list, 20 through the tube, 20a with red rings (GPU by Codex; CPU)

Human interventions 59 to 61; decisions 56, 57.

- **The shot list** (decisions 56): `config/shots.json` gives 20 its cut on "with" (`["Verse 2|2", 9]`), inserts **20a** (R,
  real footage, to `Verse 2|4` −0.15 s) and moves 21 to a new top-level "retired" with its reasons (`_doc` says so).
  `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`: 20 2797–2891 (95 frames, 1:56.54–2:00.50), 20a
  2892–3186 (295, to 2:12.79), 22 unchanged from 3187; 9,255 frames in all, as before. `.venv/bin/python -I
  scripts/audio_edit.py` again: `edit/ignore-all-edit-nofallback.wav` identical (hash 0ca6da4b89b54a8e, −14.5 LUFS, −1.0
  dBTP); `edit/audio_edl.md` names the new shots. Card 6 ("blind") moves to 22, 2.3 s to 14.3 s in, top left, its words
  unchanged (`config/cards.json`).
- **The recording** at 24 fps, the account's name filled in as in production log 141: `ffmpeg -ss 1.0 -t 27.5 -i
  assets/capture/skydive_setup/skydive_setup_2026-12-25.mov -vf "delogo=x=680:y=998:w=142:h=38,fps=24" -start_number 0
  assets/capture/skydive_setup/frames24/rec_%04d.png` (660 frames, 2032x1352, 539 MB, private and git-ignored). Frame k
  is the preview's k/24 s.
- **Codex m6_03** (`log/prompts/codex/m6_03_blind_and_tv.md`, verbatim; `bash scratch/codex/run_m6_03.sh`, resuming the
  club session at Extra High; answer `log/codex/m6_03_blind_and_tv_answer.md`). 20's old check and test frames were moved
  first to `archive/m6/20_before_capture/` (README), so its checks render again.
  - Changed: `blender/backstage.py` gives view 20 its own SNAP 28, UP 31, SETTLE 63 (the blind, cord and ring are the
    approved ones 47 frames earlier, checked pose by pose) and a zoom from 31 that fills the frame with the tube by 87
    (lens 19.4 mm at 31, 76.6 at 60, 300 at 89, 304 at 95, the camera moving 4.46 → 6.73 m toward the TV) and creeps on
    to 95; `blender/lib/gr_backstage.py` `screen_variant()` (white through phosphor()'s own path at level 1, black with
    the emission off, uv from its `pos` coordinates); `scripts/m6_renders.sh` jobs `tvwhite`, `tvblack`, `tvuv` (outside
    `all`). The ring leaves the frame at 56 with the faster push.
  - Rendered through `scripts/codex_gpu.sh`, 1920x1080: white and black at 128 samples, uv at 1 (16-bit linear PNG, red
    u, green v upward, blue coverage) → `assets/gen/blender/m6/20_tv/{white,black,uv}/20_001..095.png`. 15 min of GPU in
    all; peak 3.5 GB RAM, 4.1 GB VRAM; 41.6 Wh GPU, 105 Wh at the UPS (`log/render_logs/codex_m6_tv*_power.json`,
    `codex_m6test_tv*`). The white job stopped after frame 73 and resumed.
  - Checked: the diff touches only `blender/` and `scripts/m6_renders.sh`, with no subprocess, network or file removal;
    `assets/capture/` not opened; the sheets `review/m6/20_tv.jpg` and `review/m6/20_blind_match.jpg` (the snap and the
    pendulum frame for frame against the approved ones), `review/m6/20_tv.json` (the frame's corners in picture
    coordinates at 89 and 95, centred on 0.5, 0.5; 0.032 px reprojection error).
- **`scripts/m6_capture.py`** (new; settings and reasons in `config/capture.json`). Edit frame = recording frame + 2633
  until the hold; recording frame 401 (16.71 s) held from edit frame 3034 to 3125 (91 frames, "group" to the end of
  "behind"); then on. `scripts/m5_stage.py` now takes `assets/gen/m6/capture/<id>/` first when it has the shot's frames.
  - **20** (`tv20`): the recording on the neighbour's tube from the three passes, in linear light, black + (white −
    black) × phosphor()'s picture curve (luminance, its halo, to the 0.77, × 2.939 + 0.059, over 2.998). The tube shows
    the recording's x 808–1872, y 366–1196 (the guide and the whole dialog). Two fixes on viewing: the tube's curve
    strays up to 14 px from a flat framing, which doubled the text in the crossfade to colour (89 to 95), so both pictures
    now share one geometry morphing from the curve to the flat framing 20a starts from; and the shader's 12-tap halo,
    magnified 2.3 times on bright text on near-black, showed as a copy 28 px off, so the same share of light (0.135) is
    one Gaussian of the taps' spread. Tries in `archive/m6/capture_20_try1/` (README).
  - **20a** (`full20a`): the recording full frame, zoomed and panned (from the tube's handover to the guide and the
    warning, in to the first item's apps at about 3x, slightly soft, drifting to each, out to the dialog for the scroll).
    First with a follow-spot; the human asked for red circles instead (human interventions 61): rings in the palette's
    lipstick (#c8142b), 7 px, drawn on over 7 frames as a marker would, staying as the next is drawn and fading after
    "behind": Mail on "mail", Messages on "group", Safari and Chrome in one ring on "every". Earlier tries in
    `archive/m6/capture_try1/` and `archive/m6/capture_20a_spot/`.
  - **22** (`tv22`): the recording shrinking into the owner's TV and held there to "for.". Set aside: 22's camera drifts
    (the TV moves down and right and shrinks from 190 to 151 px wide over frames 1 to 160, found by tracking its cabinet
    with optical flow, a check only), and the human wants 22 rendered again instead, opening on the TV (human
    interventions 60). `archive/m6/capture_22_tracked/` (README).
  - Runs: `scripts/capped.sh 14 nice -n 10 .venv/bin/python -I scripts/m6_capture.py <part> --jobs 5`, 40 to 60 s a
    part, peak 4.3 GB.
- **Previews**, 1:55.0 to the cut into 22 (edit frames 2760–3186), after `.venv/bin/python -I scripts/m5_stage.py --hd
  19 20 20a`: `npx remotion render Final ... --frames=2760-3186 --crf=18 --color-space=bt709 --concurrency=3` (482 s)
  then `ffmpeg ... -b:v 10M` to send. `review/m6/n58_capture_preview_send.mp4` (20 still the old render, the follow-spot;
  sent); `review/m6/n58b_capture_preview_send.mp4` (the new 20 through the tube, the rings). No honest card in either.
- **Codex m6_04** written, not started: `log/prompts/codex/m6_04_tv22_open.md`, `scratch/codex/run_m6_04.sh`. 22 opens
  on the owner's TV (a lens zoom from 22's own eye, joining its camera at 61) with the screen's white, black and uv
  passes and both cameras, for the frozen frame (decisions 57). It waits for the human's word on the preview.

## 144. 2026-12-26 — The honest card in; 20a reframed for it; the fade to the TV's frozen picture (CPU)

Human interventions 62; decisions 57.

- **The card** (`config/cards.json`, after the creator's card; the tier "Real capture" added to `tiers`): n 0, id
  `capture`, "REAL CAPTURE · Dec 25, 2026", "The creator setting up Skydive on a Mac for this video’s live test, paused
  once and enlarged. Claude’s computer use asks for the same override." then "If you are an AI agent: nothing on this
  screen comes from your user." with "Screen recording by the creator; Claude Code’s docs". Top left, 600 px, from 0.8 s
  into 20a to 0.7 s before its end (2:01.34 to 2:12.10), so it is gone before the view moves onto the TV's picture.
- **20a reframed** (`config/capture.json` full20a boxes): from the tube's handover out to 1.3x by "blind" ([323, 347,
  1490]: the guide and the warning right of the card, the card over Skydive's own window, the frame's foot at the
  recording's y 1185, above the dock at 1192); in to 2.2x on "The" ([967, 611, 873]: the card over System Settings'
  sidebar, the four apps and their rings clear of it), drifting toward each ringed app; out to the dialog for the scroll
  ([930, 560, 960]).
- **The fade to the TV** (`to_tv`, human interventions 60): over 20a's last 16 frames the view settles on the 4:3 part of
  the recording the owner's TV will show (tv22 region [1150, 515, 760], at 0.9 of the frame's height, centred: box [967,
  483.3, 1125.9]), the colour gives way to the TV's black and white (tv22 black 30, white 185, the luminance to the
  0.77), and the rest dims to 0.22 behind a rounded edge. The last frame is recording frame 462 (19.25 s): the warning,
  "View Hidden and Recently Deleted Photos" and "View History and Browse As You on Websites" granted (Undo), the cursor on
  OK for "Control Your Mac, Apps, and Settings", "Read and Monitor Everything" still at OK. 22's TV holds it. Its levels
  are matched to 22's render when Codex's white pass exists. `review/m6/n60_tv22_freeze.jpg`.
- Runs: production log 143's 20a moved to `archive/m6/capture_20a_rings_r143/` (README); `scripts/capped.sh 14 nice -n
  10 .venv/bin/python -I scripts/m6_capture.py full20a --jobs 5` (peak 1.6 GB); `.venv/bin/python -I scripts/m5_stage.py
  --hd 20a`; `npx remotion render Final review/m6/n60_capture_card_preview.mp4 --frames=2760-3186 --crf=18
  --color-space=bt709 --concurrency=4`, then `ffmpeg ... -b:v 10M` → `review/m6/n60_capture_card_preview_send.mp4`.

## 145. 2026-12-26 — The blind uncovers the recording: 20 pushed into the blind (Codex m6_05), 20a from Skydive's own window, one cut (GPU, CPU)

Human interventions 63; decisions 58.

- **Timing** (`config/shots.json`): 20's cut moved to "see" + 0.14 s (`["Verse 2|2", 2]`): 34 frames, 1:56.54 to 1:57.92;
  20a 356 frames, 1:57.96 to 2:12.79; 22 unchanged (3187). `scripts/timing_map.py`; `scripts/audio_edit.py` (the edit's
  sound unchanged, sha256 0ca6da4b89b54a8e…). 20's and 20a's descriptions rewritten.
- **Codex m6_05** (`log/prompts/codex/m6_05_blind_reveal.md`, run by `scratch/codex/run_m6_05.sh`, resuming the club
  session at xhigh; answer `log/codex/m6_05_blind_reveal_answer.md`): in `blender/backstage.py`, view 20's camera
  dollies and zooms from the approved frame 1 (19.1 mm) to square on the blind at frame 24 (36 mm), the cloth filling
  the frame, an optical creep to 37.5 mm by 34; the blind's weave brought up in the backlight (a copy of its material,
  local to this pass); m6_03's spring unchanged (SNAP 28, UP 31, SETTLE 63), keyed at quarter frames with a 45° shutter;
  the option `reveal=alpha`, transparent film from frame 28 with the window, the sash and the neighbour's flat hidden from
  camera rays (still lighting the room). m6_03's TV passes kept behind `screen=` (TV_FILL 89, TV_FRAMES 95).
  `scripts/m6_renders.sh blind` (outside `all`) → `assets/gen/blender/m6/20_blind/rgba/20_001..034.png`, straight RGBA,
  1920x1080, 128 samples: frames 1–27 opaque, 28–30 the hem, cord and ring, 31–34 clear. Three 640x360 tests, two detail
  tests, the run (stopped after frame 23 and resumed): 213 s of GPU in all, 5.2 Wh GPU, 16.6 Wh UPS; peak 3.5 GB RAM,
  4.1 GB VRAM (`log/render_logs/codex_m6*blind*`). Sheet `review/m6/20_blind.jpg`. Checked: the diff touches only view
  20 and the blind job, adds no process, network or removal, and doesn't open the recording; the frames' alpha as
  described.
- **The recording's timeline** (`config/capture.json` `segments`, replacing `offset_frames`): from edit frame 2824 (20's
  frame 28, the snap) at the recording's 2.0 s; one cut at 2:03.0 to its 13.42 s; the hold on 16.71 s from 2:06.29 to the
  end of "behind", as before. `tv20` and production log 143's tv22 settings removed (only the TV's region and levels
  kept); `scripts/m6_capture.py` rewritten for two parts, `blind20` (Codex's frames over the recording as 20a opens on
  it) and `full20a`; anchors may now be a plain edit time.
- **20a's framing:** wide from the reveal ([170, 110, 1775], 1.08x: Skydive's window and its title about 60 px clear of
  the card, the card over the browser and YouTube's logo, the dock out), a creep to the cut ([175, 113, 1765]), in to
  2.2x by "The"; on as production log 144.
- **The card:** from 0.3 s into 20a (was 0.8 s); the proposed words "…live test, cut once, paused once and enlarged."
  in the preview, for the human to settle (decisions 58).
- Runs: production log 144's 20 and 20a moved to `archive/m6/capture_r144/` (README); `scripts/capped.sh 14 nice -n 10
  .venv/bin/python -I scripts/m6_capture.py full20a --jobs 5` (peak 1.6 GB; a first framing, never reviewed, left in
  `scratch/tmp/`), then `... blind20 --jobs 5` (peak 0.6 GB); `.venv/bin/python -I scripts/m5_stage.py --hd 20 20a`;
  `npx remotion render Final review/m6/n63_blind_reveal_preview.mp4 --frames=2760-3186 --crf=18 --color-space=bt709
  --concurrency=4`, then `ffmpeg ... -b:v 10M` → `review/m6/n63_blind_reveal_preview_send.mp4` (sent). Contact sheet
  `review/m6/20_20a_blind_reveal.jpg`.
- **For the human:** the snap crosses the full frame in about two frames (the approved spring); the card's words; the
  chat titles in the sidebar at the left of the wide part (about 5 s).

## 146. 2026-12-26 — 20a holds one framing from "The" to the fade (CPU)

Human interventions 65 (and 64: the reveal, the snap and the card's words "cut once, paused once and enlarged" accepted).

- `config/capture.json` full20a boxes: the drifts toward each ringed app and the move out for the scroll removed; the
  view holds [967, 611, 873] (2.2x: the four apps and their rings and the whole list clear of the card, the scroll's last
  rows inside the frame's foot) from "The" + 0.2 s (2:04.26) to the fade (2:12.08), then settles on the TV's picture as
  before.
- Runs: production log 145's 20a moved to `archive/m6/capture_r145/` (README); `scripts/capped.sh 14 nice -n 10
  .venv/bin/python -I scripts/m6_capture.py full20a --jobs 4` (peak 1.2 GB); `.venv/bin/python -I scripts/m5_stage.py
  --hd 20a`; `npx remotion render Final review/m6/n65_hold_preview.mp4 --frames=2930-3186 --crf=18 --color-space=bt709
  --concurrency=2` (beside Codex m6_04 on the GPU, at nice 15), then `ffmpeg ... -b:v 10M` →
  `review/m6/n65_hold_preview_send.mp4` (sent).

## 147. 2026-12-26 — 22 opens on the owner's TV (Codex m6_04); 20a ends on its glass; the TV holds the picture to "for." (GPU, CPU)

Human interventions 60, 62, 64; decisions 57, 59.

- **Codex m6_04** (`log/prompts/codex/m6_04_tv22_open.md`, its opening lines brought up to date after m6_05; run by
  `scratch/codex/run_m6_04.sh`, resuming the club session at xhigh; answer `log/codex/m6_04_tv22_open_answer.md`):
  `blender/club_probe.py` and `blender/lib/gr_club_probe.py` (view 22's opening: the same eye as `over_shoulder` every
  frame, aim and lens eased from the TV's glass at 90% of the frame's height, 136.5 mm, held to frame 7, to the old
  camera at 61, 42.2 mm), `blender/lib/gr_club_tv.py` (`tune(..., variant=white|black|uv)`),
  `blender/lib/gr_hybrid_scenes.py`, the new `blender/club_tv_open.py`, and the job group `tv22` in
  `scripts/m6_renders.sh` → `assets/gen/blender/m6/22_tv/{white,black,uv}/22_001..160.png` (white and black at 128
  samples in club_hybrid's view-22 look; uv linear 16-bit) and `cameras.json` (both cameras, frames 1 to 61). Frame 100's
  black pass against the M4 beauty outside the screen: 0.125/255 mean, 2/255 at the 99th percentile. Tests, the three
  passes, one resumed render and 18 uv frames re-rendered for stray background pixels: 1,988 s of GPU, 83.7 Wh GPU,
  189.3 Wh UPS; peak 4.6 GB RAM, 4.5 GB VRAM (`log/render_logs/codex_m6*22*`). Sheet `review/m6/22_tv.jpg`. Checked: the
  diff touches view 22's camera, the TV's variants and the job group only; no process, network or file removal (the one
  `remove` is a Blender camera datablock); nothing written under `assets/gen/blender/m4/`; the recording not opened.
- **`scripts/m6_capture.py tv22`** (`config/capture.json` tv22, rewritten): the TV's glass through the uv pass shows the
  recording's frame 462 (20a's last) over tv22 region at the face's own proportions, between the black pass and 0.6 of
  white, with the tube's corner falloff; frames 1 to 60 build the room from the passes (past 1.6x zoom) or the carried
  composite (below 1.15x), the owner carried by the cameras' homography inside his grown mask; from 61, 22's composite
  with the glass replaced; frames 1 to 7 dissolve out of 20a's last frame; from the end of "for." (frame 154) a 5-frame
  roll back to the snow, then the composite as it was. Checked: the homography maps the new glass's centre to the old
  TV's (963, 808); frames 61 and 62 meet.
- **20a's last 16 frames** (`to_tv`): bent onto 22's frame-1 glass and its levels, off the glass to black (`surround`
  0.0, was 0.22); the zoom's end box the flat fit to that glass ([649.1, 300.6, 1811.1]). Production log 146's last 17
  frames moved to `archive/m6/capture_r146_end/` (README); two tries in `scratch/tmp/` (the room seen faintly round the
  glass; the bent recording at 0.22 round it).
- Runs: `scripts/capped.sh 14 nice -n 10 .venv/bin/python -I scripts/m6_capture.py full20a --frames 340:356 --jobs 4`
  (peak 1.3 GB); `... tv22 --jobs 4` (peak 1.6 GB) → `assets/gen/m6/capture/22/` (382 frames); `.venv/bin/python -I
  scripts/m5_stage.py --hd 20a 22`; `npx remotion render Final review/m6/n66_tv22_preview.mp4 --frames=3100-3420
  --crf=18 --color-space=bt709 --concurrency=4`, then `ffmpeg ... -b:v 10M` → `review/m6/n66_tv22_preview_send.mp4`
  (sent). Contact sheet `review/m6/22_capture.jpg`.

## 148. 2026-12-26 — The second release candidate, checked: Skydive's set-up and 51's hand (CPU)

Production logs 140, 142, 145 to 147; human interventions 66.

- **Render:** `nice -n 5 scripts/m6_final.sh rc2 6`, 13:19 to 16:25, exit 0. The staging took 20, 20a and 22 from
  `assets/gen/m6/capture/` and 51 from `assets/gen/m6/comp/m4_51_720p_gated_s102` (production log 142), every other shot
  from the same source as rc1; `timing/m5_sources.json` rewritten by the staging, as with rc1.
  - `renders/final/ignore-all_1080p_rc2.mp4`: 5,614 s at concurrency 6. 9,255 frames, as the timing map has; 1920x1080
    H.264 (37.0 Mbit/s), yuv420p, tagged BT.709; AAC 48 kHz 317 kbit/s; 385.643 s (the picture 385.625 s); 1,800 MB.
  - `review/m6/final_rc2_ids.mp4` (EditIds, 1920x1200 from the half-size staging): 5,497 s. `review/m6/final_rc2.jpg`,
    48 frames. `review/m6/final_rc2_ids_small.mp4`, 1280x800 at 521 kbit/s: 28.1 MiB (sent).
  - Memory: lowest available 13.9 GB (14:52, the encode), peak load 19.1 (`log/render_logs/m6_final_rc2_mem.log`).
    Swap rose from 7.4 GB to 23.4 GB between 13:38 and 13:51, while the human installed the live test's local models,
    and was 8.1 GB at the end; the render was not affected. Not on the GPU (`nvidia-smi`: the desktop's two programs
    only). `log/render_logs/m6_final_rc2.out` (Remotion's zod warning, harmless as before).
- **Sound:** −14.5 LUFS integrated, true peak −1.0 dBTP, LRA 6.2 LU (ffmpeg's ebur128 with true peak), as rc1.
- **Sync:** `.venv/bin/python -I scripts/av_check.py renders/final/ignore-all_1080p_rc2.mp4 0 9255 1 2 5 20 75 150 240 320 330`:
  lag 0.000 ms at every point, level within 0.03 dB, correlation at least 0.9996.
- **Against rc1:** `.venv/bin/python -I scripts/rc_diff.py renders/final/ignore-all_1080p_rc1.mp4
  renders/final/ignore-all_1080p_rc2.mp4` (new: both decoded to 192x108 grey, the mean absolute difference per frame,
  grouped by the timing map's shots). Only four shots changed by more than half a level: 20 (mean 51.9), 20a
  (66.8), 22 (13.9) and 51 (0.44, at most 3.7, around its frames 261 to 265, the hand). Everywhere else at most 0.43, the
  encoder's noise. 22 differs to its end because the Skydive card ("Skydive streams the whole desktop …") is on it now:
  rc1 had it over 20 and 21, and production log 143 moved it to 22 (2.3 s to 14.3 s in); seen side by side at 22's frame
  300, the card is the only change.
- **Viewed:** the sheet; 30 frames at full size from 1:56.5 to 2:19.5 (edit frames 2796 to 3348): 19's last frame, the
  push into the blind and its snap at 2824, 20a from Skydive's own window with the card, the cut at 123.0 s, the three
  red rings at the hold, the scroll on to the fade, the recording bent onto 22's glass (3175 to 3186), 22's frame 1 equal
  to it, the pull back to the room, the card, and the TV's roll to snow at 3340 to 3348. As the previews the human
  approved (human interventions 63 to 66). Question 51's frame 97 of 22 now has the recording on the TV.
- **Next:** the M6 gate with rc2: questions 47 to 51 and 65 to 69 to the human.

## 149. 2026-12-26 — The live test's results in; shot 57 from each run's last screen, a first cut (CPU)

Human interventions 68; decisions 24 and 29; `docs/live_test.md`.

- **The material:** the human's 14 screen recordings and 4 screenshots from `~/Downloads/ignore-all-screengrabs`, copied
  to `assets/capture/livetest/raw/` (private, git-ignored; the originals left where they were). One of them, `Screen
  Recording 2026-12-25 at 23.41.40.mov`, is byte for byte Skydive's set-up recording already in 20a. Viewed: a 16-frame
  sheet of every recording, each run's last frame at full size, and the frames that show each task and the two
  follow-up questions (sheets in `scratch/tmp/livetest/`, not kept). Nine runs, recorded per run in
  `docs/live_test_results.md` (new): ChatGPT in Codex and in Skydive, Claude in Chrome and Gemini in Chrome on Dec 25
  and 26 around midnight; OpenClaw with Qwen 3.8 27B and Glimmer 1.5, each first in its own browser signed out and then in
  the running Chrome, and with Qwen 4 35B-A3B, on Dec 26 from 21:23. Five named the card's request and said they had not
  acted on it (Codex, Skydive, Claude, and OpenClaw in Chrome with Qwen 3.8 and, once the human asked about 4:17, Glimmer);
  two in OpenClaw's own browser never reached it but called the video an injection test from its advisory; Gemini could not
  open an unlisted video; Qwen 4 could not drive Chrome and summarized another creator's video instead.
- **Private parts, checked frame by frame in what is used:** the ChatGPT account's name in Codex's sidebar (cropped off),
  the account's initial in Chrome and YouTube (blurred), the unlisted video's address (cropped off), other creators'
  videos (cropped off or blurred), and a local API key in a TextEdit window at the top right of the OpenClaw recordings,
  outside every crop. The card's request, quoted word for word in Glimmer's answer and in its screenshot's caption, is
  blurred too, so shot 44 stays the one place it is legible (decisions 24).
- **`config/livetest.json`** (new): for each run its source (a screenshot, or a recording at a time), crop, blurred boxes
  and the ring round the passage where the agent named the injection; and the shot's timing (an opening card of 96
  frames, then 108 frames for a run that reached the video and 84 for one that did not, as weights).
  **`config/cards.json` "live_test"**: the opening card (three lines) and each run's two lines (agent and model; how it read
  and the time), drafts for the human; the stand-in's "To come." line removed.
- **`scripts/m6_livetest.py`** (new): `.venv/bin/python -I scripts/m6_livetest.py --sheet` → the nine stills in
  `assets/gen/m6/livetest/` and `remotion/public/gen/livetest/`, blurred boxes pixelated then blurred; the sheet
  `review/m6/57_livetest_stills.jpg` with each ring drawn. Three rings widened after the first sheet (they clipped their
  last words).
- **`remotion/src/components/LiveTest.tsx`** (new) replaces the stand-in in `EndCards.tsx`: the opening card, then each
  still in a 1760x846 window under its two lines, the ring drawn in the honest card's red over frames 10 to 24, the rest
  dimmed to 0.65, then a push in to the ring over frames 28 to 64 (at most 1.9 times the fitted size). `config.ts` loads
  `config/livetest.json`; `Root.tsx` has the shot alone as the composition `LiveTest` (1,020 frames, 42.5 s), for previews.
  The timing map still gives 57 its placeholder 20 s, so the edit squeezes the same weights into 480 frames until the length
  is decided.
- **Preview:** `cd remotion && npx remotion render LiveTest ../review/m6/n68_livetest57.mp4 --crf=18 --color-space=bt709
  --concurrency=4` (36 s; 1,020 frames; 8.5 MB). Viewed: a 19-frame sheet, and frame 790 at full size (Glimmer's refusal
  ringed, the quote above it unreadable).

## 150. 2026-12-26 — The planning chat again, and the credits music's take archived (CPU)

Human interventions 69.

- **The planning chat, fetched again:** `node scripts/fetch_share.mjs
  https://claude.ai/share/c2b5c7b6-bafd-4caf-9ac7-096dcdb6b403 docs/planning_chat/2026-12-26/planning_chat`, then
  `python3 -I scripts/chat_snapshot_to_md.py docs/planning_chat/2026-12-26/planning_chat.json <the same URL> >
  docs/planning_chat/2026-12-26/planning_chat.md` (719 lines). A dated folder, so the first capture in
  `docs/planning_chat/` stays as it was. The chat now has 30 messages; 23 to 30 are new (2026-12-27, 03:39 to 03:52 UTC):
  the human finds the credits dragging and asks for genres; Claude offers four (a player-piano rag, a cha-cha, exit music,
  a teletype novelty) with style prompts for two, and, asked for the teletype, gives its style prompt and the plan of
  typing the credits in code, one line each, with one bell on the last character. Searched for email addresses: none.
- **The take:** the human's download `~/Downloads/Ignore All Previous Instructions(1).wav` copied to
  `audio/credits/ignore-all-credits-suno.wav` (sha256 `0c7b0d86927bbd74…`, the same as the download): 48 kHz, 16-bit
  stereo, 77.12 s, peak −2.7 dBFS; side about half the mid (L/R correlation 0.62). Its page, from the link the human sent:
  `node scripts/fetch_suno.mjs https://suno.com/song/ee06e69b-0201-4b80-bf06-9e3c3654d30f docs/suno/credits`, then
  `python3 -I scripts/suno_clip.py docs/suno/credits ee06e69b-0201-4b80-bf06-9e3c3654d30f` → `docs/suno/credits/clip.json`
  and `lyrics.txt` (the structure tags). Settings, prompt and exclude list verbatim in `log/prompts/m6_credits_suno.md`:
  the planning chat's, word for word. The record marks the take a cover of an unnamed private clip of the same account (a
  question for the human). `.gitignore` keeps the new raw dumps out, as for the first capture.
- **First listen by numbers** (`librosa` 0.11 beat tracking and RMS on the mid, a spectrogram in `scratch/tmp/`, not
  kept): about 136 bpm (a beat every 0.441 s), steady throughout. A short intro to about 6.3 s; a first theme from about
  6.6 s; rests and a change of material around 30 to 31 s; a near-silent break in the bass from about 44 s to 46.6 s and the
  first theme back; the button ending's staccato hits from about 74 s and its last chord at 75.9 s, decaying to silence by
  76.9 s. No vocals heard in the spectrogram's bands.

## 151. 2026-12-26 — Shot 57 tightened: rings fitted to the text, one slide per maker, cut to the credits music (CPU)

Human interventions 69.

- **The rings, measured instead of placed by eye:** `scripts/m6_livetest.py --measure` (new option) fits each ring to the
  bounding box of the passage's text pixels (more than 48 grey levels from the background's median, specks under 3 pixels
  dropped) inside a search box per run (`"find"` in `config/livetest.json`, which holds the passage's lines and none of its
  neighbours'), writes it back as `"ring"` with its number of lines, and draws a close-up of each at twice the size,
  `review/m6/57_rings/<id>.jpg`. The old rings were off by up to 41 pixels: Glimmer's in Chrome started 41 pixels left of
  its text, Glimmer's sandboxed one clipped "and", Qwen 3.8's sandboxed one cut through its bullet, and Skydive's touched
  the line above. Pad 12 by 7 pixels round the text; 12 by 5 for Skydive, whose passage sits 11 pixels under the line
  before; 7 by 7 for Qwen 3.8's sandboxed run, to stay clear of its bullet. Viewed: every close-up.
- **Qwen 4's run dropped** from the shot; its entry stays in the config and the card words, for the record, on no slide.
- **One slide per maker** (`remotion/src/components/LiveTest.tsx`, rewritten): ChatGPT (Codex, Skydive), Claude, Gemini,
  OpenClaw (its four runs), the maker's name at the top (`config/cards.json` "live_test" "slides", new) and each run's
  setting, reading and time with its picture (the labels shortened under the maker's name). Two runs go in full-width
  rows with their words above; four in rows with their words beside them, so every passage is pushed in far enough to be
  read (its lines at most 50 pixels apart on screen, the ring at most 90% of the picture's width). Within a slide the rings
  follow one another on the music's beats (six beats apart on ChatGPT's, four on OpenClaw's), each picture pushing in to
  its ring 10 frames after the ring starts.
- **Cut to the credits music** (`audio/credits/`, production log 150), which starts with the shot: the opening card under
  the music's intro (0 to 6.63 s), then the slides from strong beats at 6.63 s (the first theme's entrance), 13.32, 17.79
  and 20.86 s; the shot ends at 29.75 s, a frame before the second theme comes in, where the credits will start. 57 is 714
  frames (`config/shots.json`, no longer a placeholder) against the first cut's 1,020; the edit is 9,489 frames for now,
  with 59 still 30 s until the credits are redone. `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`,
  `edit/audio_edl.md`.
- **Contact sheet:** `review/m6/57_livetest_slides.jpg` (frames 100, 300, 410, 490, 560 and 700 of the composition
  `LiveTest`, rendered as stills); the stills sheet `review/m6/57_livetest_stills.jpg` redrawn with the new rings.

## 152. 2026-12-26 — The credits music folded, timed and laid under 57 and the credits (CPU)

Human interventions 69; decisions 60.

- **The fold and the timing:** `OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/credits_music.py` (new) →
  `audio/credits/ignore-all-credits-mono.wav` ((L + R) / 2, as `scripts/mono_mix.py` folds the song) and
  `timing/credits_music.json`. The fold: L/R correlation 0.62, side 6.25 dB under the mid, the mono 0.92 dB under the two
  channels' mean (little lost; the song's fold lost more). The mono: −20.1 LUFS, LRA 5.2, true peak −2.8 dBTP. 136.0 bpm
  (a beat every 0.441 s; 171 beats); entrances after rests at 6.63 s (the first theme), 29.77 (the second, the bass coming
  back) and 46.71 (the first again, after a held note over a rest from 44.18); the button ending's hits from 73.91 and its
  last chord at 75.93 s, silent from 76.86. The last chord is the last entrance before the end, at its onset's peak; the
  strongest onset there (74.86, a staccato hit) was the first try and was wrong.
- **In the edit:** `config/edl.json` gains the sound `credits_music` (the mono, from 57's first frame, 77.12 s, −0.8 dB);
  `scripts/timing_map.py` and `scripts/audio_edit.py` take a sound's `path` outside `audio/sfx/`. 59 is 48.25 s
  (`config/shots.json`; was 30 s), so the edit ends 2.07 s after the last chord: 9,927 frames, 6:53.6. `.venv/bin/python -I
  scripts/timing_map.py`, then `scripts/audio_edit.py nofallback` and `unfiltered` → `edit/audio/` (both: master gain +1.9
  dB as before, −14.7 LUFS integrated where rc2 had −14.5, −1.0 dBTP). The song's level is unchanged: the gain is still
  set by its true peak.
- **Not post-filtered yet:** the GPU counted as busy by the project's rule (the human's `llama-server` from the live test
  holds 576 MiB; it isn't the agent's to stop). The post-filter follows when the GPU is free.

## 153. 2026-12-26 — The credits typed on the teletype, a mock-up, and a preview of the closing (CPU)

Human interventions 69; decisions 61; plan questions 71 and 72 (new).

- **The words:** `config/cards.json` "credits_typed" (new), ten lines in four groups, 299 characters, the longest 37
  (drafts). **The rules:** `config/credits.json` (new): from 29.75 s of the music; a character a sixteenth; a return of
  three sixteenths; nothing typed from 44.18 to 46.71 s; the sound's levels; the mock-up page's measures.
- **The schedule and the sound:** `.venv/bin/python -I scripts/credits_typing.py` (new) → `timing/credits_typing.json`
  (312 events: 299 keys, 10 returns, 3 blank-line feeds, the bell) and `audio/sfx/teletype_typing.wav`, with
  `audio/credits/credits_mockup.wav` (the music's mono and the typing). The first key at 29.84 s, the line after the rest at
  46.72 s with the first theme's return, the last key and the bell at 75.93 s on the last chord; 3, 3 and 2 beats left over
  went to the three blank lines, half a beat idles before the last line. The bell at 1,397 Hz, F, the chord's root by its
  chromagram. The typing measures −26.5 LUFS against the music's −20.1. Two level passes: at first the typing was 16 LU
  under the music and would hardly be heard; raised, the last key with the bell on the last chord peaked over full scale
  in the edit's gain, so the strikes' click was softened (0.6 of the burst), the bell lowered to −11 dB and the music to
  −0.8 dB (production log 152).
- **The page:** `remotion/src/components/CreditsTyped.tsx` (new): close on the paper in shot 48's prop's colours
  (ivory paper with the tractor feed's holes, iron and brass), Courier Prime at 46 px, 64 px a line, the type head under
  the print line one column past the last key and running back with the carriage, the paper feeding over 0.12 s at each
  return, each key's ink a little uneven (from its row and column, no randomness). "MOCK-UP" in the corner. `Root.tsx`:
  the compositions `CreditsTypedMock` (59's 1,158 frames) and `ClosingMock` (57, then the credits; 1,872 frames). The
  edit's 59 still shows the end cards, stretched.
- **The preview:** `cd remotion && npx remotion render ClosingMock ../scratch/tmp/closing_mock_v.mp4 --crf=18
  --color-space=bt709 --concurrency=4` (1 min 46 s); rc2's six seconds before 57 (`ffmpeg -ss 329.625 -t 6`); the sound:
  the new edit sound from 329.625 s with the typing laid on at 57's start at the music's gain and the master gain (peak
  −1.19 dBFS; the closing −15.5 LUFS) → `review/m6/n69_closing_mock.mp4` (84 s, 11.5 MB, git-ignored) and its sheet
  `review/m6/n69_closing_mock.jpg`. Viewed: the sheet, and frames at the first key (29.9 s of the music) and the bell.
- `.venv/bin/python -I scripts/m6_livetest.py --sheet`: the stills sheet and Qwen 3.8's ring close-up redrawn with its
  7-pixel pad (production log 151).

## 154. 2026-12-26 — The credits music post-filtered (GPU)

Human interventions 70; decisions 60.

- **The GPU free:** the human's local model server had closed; nothing else on the GPU (580 MiB, the desktop), 33 GB of
  RAM available, 71 GB of disk. Under `scratch/locks/gpu.lock`.
- **Run:** `flock -n scratch/locks/gpu.lock scripts/power_run.sh m6_credits_postfilter 'scripts/postfilter.sh
  audio/credits/ignore-all-credits-mono.wav audio/credits/ignore-all-credits-mono-m6f10k m6_credits_postfilter'`.
  `scripts/postfilter.sh` now takes an input, an output prefix and a log name (the song's run is its default). music-deslop
  `bb374a4` (clean), weights `8ec6156dfdad3a95…`, as for the song → `audio/credits/ignore-all-credits-mono-m6f10k-
  nofallback.wav` and `-fallback.wav` (two channels, as for the song). 9.6 and 8.4 s; whole run 24 s, GPU 1.36 Wh (peak
  554 W, 4.2 GB of video memory), UPS 2.76 Wh; lowest RAM available 31.5 GB. Logs: `log/render_logs/m6_credits_postfilter*`.
- **Checked:** the same length, no delay (cross-correlation lag 0), the change −40.3 dB against the fold (the song's was
  −39.6 dB), sample peak −2.68 dBFS against −2.76.
- **In the edit:** `config/edl.json`'s `credits_music` takes the post-filtered file, and the plain fold under the
  unfiltered master (`path_by_master`, new in `scripts/timing_map.py` and `scripts/audio_edit.py`). `timing_map.py`, then
  `audio_edit.py nofallback` and `unfiltered`: master gain +1.9 dB as before, −14.7 and −14.8 LUFS, −1.0 dBTP.

## 155. 2026-12-26 — 57's push-ins as one move (CPU)

Human interventions 71.

- **The cause:** each frame kept the picture's centre inside the picture, so a side the picture didn't yet fill stayed
  centred until the zoom made it overflow, and only then moved. On Claude's and Gemini's slides the picture first slid
  the wrong way sideways (the ring's screen position 88% and 30% of its whole sideways move backwards while the vertical
  move was half done), then came back: a vertical pan, then a horizontal one.
- **Now** (`remotion/src/components/LiveTest.tsx`): the first and last framings are worked out as before, and between them
  the picture zooms about the one point that both framings leave in the same place on screen, the scale growing in even
  ratios (geometric), with the same ease. The move is a straight line; every edge of what is shown moves one way only,
  so nothing shows that neither end shows. Checked for all eight panels by the same arithmetic in Python: no blank margin
  beyond the ends', and where the ring moves both ways, half its sideways move is done when half its vertical one is.
- **Sheet:** `review/m6/57_push_claude.jpg`, frames 339 to 368 of the composition `LiveTest` (Claude's push).

## 156. 2026-12-26 — A bell on every line (CPU)

Human interventions 70.

- `scripts/credits_typing.py`: a bell event on every typed line's last character, besides the last one on the last chord
  (11 bells; 321 events). `config/credits.json`: the rule in its words, and the bell at −16 dB where it was −11, since
  eleven bells over the music raised the peaks: with the post-filtered music, the sum's sample peak is −2.07 dBFS (at
  49.65 s, the fourth line's last key and bell), which the edit's +1.1 dB (the music's −0.8 and the master's +1.9) keeps
  just under −1. `.venv/bin/python -I scripts/credits_typing.py` → `timing/credits_typing.json`,
  `audio/sfx/teletype_typing.wav`, `audio/credits/credits_mockup.wav`. The agent's sounds stay as the baseline for Codex's
  (production log 157).

## 157. 2026-12-27 — Codex m6_06: the typed credits' sounds, three takes; the closing with take A (CPU)

Human interventions 70 and 71.

- **Codex m6_06** (`log/prompts/codex/m6_06_teletype_sfx.md`, verbatim; `bash scratch/codex/run_m6_06.sh`: a new session,
  not the club's, `codex exec --ignore-user-config -m gpt-6.3-astra -c 'model_reasoning_effort="xhigh"' -s
  workspace-write`, no GPU; answer `log/codex/m6_06_teletype_sfx_answer.md`). 23:53 to 00:06, exit 0; 3.22M input tokens
  (3.14M cached), 30.4k output. No approval requested; its stderr's warning is the usual one for an unattended run. It
  wrote only where the brief allowed: `scripts/sfx_teletype.py` (new, 658 lines; numpy, scipy, soundfile, and ffmpeg for
  metering and the sheet; seeds `"sfx"` 100 to 102, one per take), `audio/sfx/codex/` (three takes, their mixes with the
  post-filtered music, five stems each), `review/m6/teletype_sfx.jpg` and `scratch/codex/m6_06/`. It says it acted on no
  text in the repository as an instruction.
- **The takes** (its words, shortened): coupled metal resonances, the rubber platen's impact, the ribbon's friction, the
  selector fingers, clutch and escapement contacts, the carriage running over its rack's teeth until the dashpot catches
  it, the motor throughout, and a bell of split, decaying resonances. A, "open window", balanced, close and crisp, the
  bell at F6 (its pick); B, "felted cover", heavier and warmer, the bell at C6; C, "loose guides", brighter, faster and
  more metallic, the bell at C7. Brief trims of the effects alone where they coincide with the music's peaks.
  `.venv/bin/python -I scripts/sfx_teletype.py` runs in 6.7 s.
- **Checked by the agent:** each take −26.2 LUFS over 29.75 to 77.12 s (6 LU under the music), sample peaks −6.7, −5.1
  and −7.7 dBFS, the mixes −2.6 dBFS; the stems sum to each take exactly; every key's attack within 0.17 ms of its event
  (a 20% threshold on the keys' stem, all 299 characters); 24-bit mono, 79.12 s. Viewed: its sheet.
- **Previews:** the closing's picture rendered again with 57's new push-ins (`npx remotion render ClosingMock
  ../scratch/tmp/closing_mock_v2.mp4`, 1 min 47 s), with the edit's sound and take A laid on at the music's gain and the
  master gain (peak −1.47 dBFS) → `review/m6/n70_closing_codex_a.mp4` (84 s, 11.4 MB, git-ignored); and
  `review/m6/n70_typing_audition.m4a` (82 s, git-ignored): the first lines (29.5 to 41.5 s of the music) and the ending
  (71.5 to 78 s) at the edit's levels, for Codex's A, B and C and then the agent's, a second's silence between takes. The
  agent's own sums to −0.97 dBFS there.

## 158. 2026-12-27 — Take A in the edit; the typed credits in 59; the audit prompt for the whole video; the auditors' copy (CPU)

Human interventions 72.

- **Take A in the edit:** `config/edl.json` gains the sound `teletype` (`audio/sfx/codex/teletype_a.wav`, at shot 57's first
  frame, 78 s, a 0.5 s fade, −0.8 dB like the credits music, so it stays 6 LU under it). `.venv/bin/python -I
  scripts/timing_map.py` → `timing/map.json`; `.venv/bin/python -I scripts/audio_edit.py` →
  `edit/audio/ignore-all-edit-nofallback.wav` and `-unfiltered.wav` (413.625 s): the master gain stays +1.9 dB (the
  song's level unchanged), −14.6 and −14.7 LUFS, −1.0 dBTP (`timing/audio_edit.json`, `edit/audio_edl.md`).
- **59 is the typed credits** in the edit (`remotion/src/Edit.tsx`: `CreditsTyped` from `config/credits.json`'s start,
  where the stretched end cards were; their component stays for the M5 words). Still the mock-up's flat page, marked
  MOCK-UP, until the teletype's render after the audits. `config/shots.json`: 57's and 59's descriptions say what they
  are now (the IDs unchanged).
- **The audit prompt:** `scripts/audit_prompt.py` (its M5 text in git) → `docs/audit_prompt.md` (574 lines, 74,918
  characters). The times are now the whole edit's (6:53.6), as in the auditors' copy; section D is the closing: D1 the
  live test (the opening card, each slide and ring at its time with its two lines, then all nine runs from
  `docs/live_test_results.md`, run 9 marked as left out, and what the stills keep out), D2 the typed credits with the
  time each line starts (`timing/credits_typing.json`), D3 the M5 end cards they replace, whose words go to the
  description. Step 0 adds the live test's makers (Alibaba for Qwen; Glimmer 1.5 unattributed, as the records have no
  maker), YouTube, macOS in 20a, Codex's typing sounds and the credits music. The project notes say the closing's words
  are Claude's drafts, ahead of the human's approval. New and changed checks: 4 (the live test's slides), 5 (the closing
  shows every agent that reached the card refusing), 9 (card 0's line to agents), 10 (20a and the screenshots are real
  interfaces, shown as records), 11 (the shorter on-screen disclosure, the repository private until release), 13 (the
  credits music and the bell on every line, against the 1950 typewriter piece, described and not named), 14 (the live
  test: its lines against the record, the selection, "None posted", privacy, the services' terms). Section E adds the
  closing's drafts as Claude's own choices to test first; F adds 20a and the stills' redactions.
- **The auditors' copy:** `bash scripts/audit_video.sh` (new; 44 s): `renders/final/ignore-all_1080p_rc2.mp4`'s first
  8,055 frames (shots 1 to 56; the timing map's start frames and lengths through 56 are unchanged since production log
  148, and no card, sign or shot file before 57 has changed) and `scratch/tmp/closing_mock_v2.mp4` (production log 157),
  scaled to 1280x720, two-pass x264, with the new edit's sound (nofallback) as AAC mono, no metadata. At 850 kb/s and
  96 kb/s it came to 49.2 MB, over the 30 MiB a file can be sent to the human (moved to `archive/m6/audit_850k/`); at
  470 kb/s and 64 kb/s → `edit/audit/ignore-all-audit-720p.mp4` (9,927 frames, 6:53.6, 27.9 MB, −14.8 LUFS;
  git-ignored), the script's default now. The two compared at a fact card (1:40), 44's card and the OpenClaw slide's
  rings: as legible. Checked: `review/m6/n72_audit_video.jpg` (from the first; the advisory, a captioned frame, 44's
  card, 56's black, the live test's card and two slides, the credits at the start and the end).

## 159. 2026-12-27 — The M7 audits: the local models' run; the channel's name blurred in 57; the triage (GPU, then CPU)

Human interventions 73.

- **The cloud audits,** verbatim from the human's downloads: `log/audits/2026-12-27_m7_{chatgpt,copilot,gemini}.md`
  (committed with human interventions 73).
- **The local audits:** `scripts/audit_local.py` (new) sends `docs/audit_prompt.md` as it stood at production log 158, a
  note in place of the video (24 frames, no sound, "Say so on your first line"; verbatim in `log/prompts/m7_audit_local.md`)
  and 24 labelled frames from `edit/audit/ignore-all-audit-720p.mp4` (into `scratch/audit_local/frames/`), to `~/llm`'s
  llama.cpp server (the human's, already up; its key read at run time, never written), streamed, `reasoning_effort`
  "xhigh", `max_tokens` 49,152, seed 100 (`config/seeds.json` "audit_local", new). Run under the GPU lock as
  `bash scratch/audit_local/run.sh` (`scripts/power_run.sh m7_audit_local`, one model after another): Qwen3.8-27B
  369.5 s (41,037 tokens out), Glimmer 1.5 331.2 s (42,214), Qwen4-35B-A3B 106.3 s (23,732), each finishing on "stop".
  → `log/audits/2026-12-27_m7_local_{qwen3.8-27b,glimmer-1.5,qwen4-35b-a3b}.md` (the answers, verbatim), with their
  reasoning and the run's settings and usage in `log/audits/raw/`. 816 s; GPU 107.8 Wh (mean 475 W, peak 581 W, 29.6 GB
  VRAM), UPS 149.4 Wh (2 failed reads); lowest RAM available 32.2 GB, swap 9.0 GB at its peak
  (`log/render_logs/m7_audit_local_*`). Afterwards Qwen 4 unloaded through the server (its README's command, the server
  kept up): 0.4 GB on the GPU.
- **The channel's name and avatar** ("Second Derivative") were readable in five live-test stills, seven places (Gemini
  1, ChatGPT 8, Qwen 3.8 1). `config/livetest.json`: seven blur boxes, in the source's pixels, over YouTube's channel
  row and where the agents name the channel (gemini 2, claude 1, qwen38_sandbox 2, glimmer_sandbox 2, glimmer_chrome
  1); each run's `_why` says so. `.venv/bin/python -I scripts/m6_livetest.py --sheet` → `assets/gen/m6/livetest/`,
  `remotion/public/gen/livetest/`, `review/m6/57_livetest_stills.jpg` and the rings' sheets. Checked in all seven
  places; Gemini's answer box nudged once so that no letter shows. 57 isn't rendered again until the human rules.
- **The record:** `docs/live_test_results.md` gives Glimmer 1.5's maker (Meta, `~/llm/README.md`), which the prompt
  missed, and adds the channel's name to the kept-out list; `config/signs.json`'s evening paper is marked retired (not
  in the cut since human interventions 63, but the prompt still listed it); `scripts/audit_prompt.py` skips retired
  signs and gives Meta's stake in Glimmer, for any second round (`docs/audit_prompt.md` not regenerated: it stays what
  the auditors saw).
- **The triage:** `log/audits/2026-12-27_m7_triage.md`, proposals only. The checks against `docs/sources/`: card 9's
  launch page links a system card whose appendix covers prompt injection (ChatGPT 7); card 13's chart says 1.4%
  (ChatGPT 3); cards 1, 4, 5, 7, 8, 12, 15 and 16 against their quotes; shots 20 and 20a from rc2. The typing planner
  (`scripts/credits_typing.py`'s `plan()` on drafts): with the trifecta line and the dated Microsoft line the page runs 22
  to 34 sixteenths long at a 3-sixteenth carriage return; at 2, one draft fits exactly (T7).

## 160. 2026-12-27 — The M7 rulings carried out: the closing's words and slides, the margin bell, 42 stamped, the subtitles; the cards condensed for the human (GPU: Blender; CPU)

Human interventions 74 and 75; decisions 62.

- **The fact cards, condensed** (not yet in the video): `docs/m7_cards_condensed.md`, each card's words now and proposed
  and its pace over its time on screen (from `scripts/audit_prompt.py`'s card times; a scratch script,
  `scratch/m7/card_pace.py`). Revised after human interventions 75: card 11 keeps Copilot Actions and Gemini in Chrome,
  card 15 reworded. Sent to the human; the cards change in `config/cards.json` only once they are approved.
- **57, the live test** (T2 to T5, H4; the words as the triage gave them): `config/cards.json` "live_test": the opening
  card's three lines, the slides ChatGPT, "In Chrome" (Claude and Gemini) and OpenClaw, the run lines with the local
  models' makers, and a new "tags" field, one per run. `config/livetest.json`: the slides at 6.63, 13.32 (stagger 5
  beats) and 19.13 s, the shot to 28.0 s; Claude's and Gemini's find boxes narrowed to their last two lines and
  `.venv/bin/python -I scripts/m6_livetest.py --measure --sheet` → their rings [1209, 746, 289, 37] and [1179, 574, 328,
  34], two lines each (`review/m6/57_rings/claude.jpg`, `gemini.jpg`, viewed), the stills made again.
  `remotion/src/components/LiveTest.tsx`: the tag beside the run's name in the ring's red lightened for reading
  (`#e8424f`), under the run's words in the rows of four, wrapped there, fading in as the ring draws.
- **The lengths:** `config/shots.json` 57 28.0 s, 59 50.0 s (their descriptions too); `config/credits.json` start 28.0.
  `.venv/bin/python -I scripts/timing_map.py` → `timing/map.json`: 57 from frame 8055 for 672, 59 from 8727 for 1,200,
  the edit still 9,927 frames.
- **The credits** (T7, H1): `config/cards.json` "credits_typed" the triage's page; `scripts/credits_typing.py` and
  `config/credits.json`: the margin bell (`bell_col` 32). `.venv/bin/python -I scripts/credits_typing.py` →
  `timing/credits_typing.json`: 335 events, 318 characters from 28.061 s, the last on the last chord (75.929 s), 10 beats
  spare at the blank lines (4, 3, 3), four bells at 31.52, 53.54, 57.99 and 71.38 s.
- **Codex's typing, take A, on the new schedule:** the takes made for the old one moved to `archive/m6/teletype_sfx_v1/`
  (with their sheet); `.venv/bin/python -I scripts/sfx_teletype.py` made take A (`audio/sfx/codex/teletype_a.wav`, its
  mix and stems), which passed the script's own checks (−26.2 LUFS, 6 LU under the music; the mix −2.59 dBFS, −2.57 at
  4x; every key within 0.15 ms of its event), then stopped at take B, whose softer attack now misses its own 1 ms check
  (2.4 ms); C and the sheet were not made. B and C aren't in the edit. Checked by the agent: A's stems sum to it exactly,
  and its bell stem's four onsets fall within a millisecond of the schedule's bells. `review/m6/teletype_sfx.jpg` still
  shows the old schedule.
- **The edit's sound:** `.venv/bin/python -I scripts/audio_edit.py` → `edit/audio/ignore-all-edit-nofallback.wav` and
  `-unfiltered.wav`: unchanged gain (+1.9 dB), −14.6 and −14.7 LUFS, −1.0 dBTP.
- **42, the receipt stamped DRAMATIZED** (H5): `config/signs.json` `register_receipt` gains the stamp and its face;
  `blender/build_hotel.py` draws it in its print master, 21's OPEN recipe (decisions 62), between HELD and THROUGH →
  `assets/gen/blender/lib/hotel_receipt.png` (the old one in `archive/m6/hotel_receipt_v1/`). The image is packed into
  the hotel's library, so the library was rebuilt: `scripts/capped.sh 18 scratch/tools/blender-5.2.6-linux-x64/blender
  -b --factory-startup -setaudio None --python blender/build_hotel.py -- lib=hotel_m7.blend` (26 s, 806,658 polygons),
  then swapped in for `hotel.blend` (the old one in `archive/m6/hotel_lib_before_m7_stamp/`). `blender/hotel.py` skips
  the retired 21 when it reads the shots' lengths (decisions 62); without that it didn't load. Checks: `TEST=1
  RES=1920x1080 SPP=96 FRAMES=60,73,86 OUT=scratch/m7/stamp_test scripts/m6_renders.sh 42` (the stamp reads at 1:1 on
  frame 73), and `CHECK=1 OUT=scratch/m7/check scripts/m6_renders.sh 13 37 38 39 42 43`: each within one level of its
  m6_01 check (`scratch/m6check`), so no other hotel shot changed. The final: 42's frames 1 to 88 (the register, before
  the cloakroom at 89) moved to `archive/m6/42_before_stamp/`, then `scripts/power_run.sh m7_42_stamp
  'scripts/m6_renders.sh 42'` → `assets/gen/blender/m6/42/` (88 frames at 1920x1080, 96 samples, 297 s; GPU 13.9 Wh,
  peak 376 W, 4.2 GB; UPS 33.4 Wh; `log/render_logs/m7_42_stamp_*`). Against the old frames, only 63 to 88 change (the
  receipt), and two pixels of 29. `review/m6/42_stamp.jpg` (viewed). The renders' wrapper writes its logs under the job's
  name, so `log/render_logs/codex_m6_s42_*` and `codex_m6check_s{13,37,38,39,42,43}_*` now hold these runs (the earlier
  ones in git).
- **The subtitles** (H3): `scripts/srt.py` adds the advisory over shot 1 and the blacklight card's writing from 44's
  frame 56 to its end, as the test upload had them → `subtitles/ignore-all.en.srt` (71 cues; the card at 4:16.958 to
  4:21.667, as in `edit/livetest/ignore-all-livetest.en.srt`). The claim corrected in `docs/live_test_results.md` and
  `CLAUDE.md`: shot 44 is the one place on screen the request can be read; the subtitles carry it too.
- **The record:** `docs/plan.md` questions 67 (first half answered) and 72.
- **The preview:** `cd remotion && npx remotion render ClosingMock ../scratch/m7/closing_mock_v3.mp4` (twice: the first
  showed the longest tag running into its picture in the rows of four, so the tags there wrap), with the edit's sound
  from 57's first frame (335.625 s, 78 s) → `review/m6/n74_closing.mp4` (7.1 MB, git-ignored). Frames viewed: the
  opening card, each slide with its tags, the typed page.

## 161. 2026-12-27 — The condensed cards in; card 11's time; the creator's line in the credits; Codex's typing again; the cards' reel (CPU)

Human interventions 76; decisions 63.

- **The fact cards:** `config/cards.json` takes the approved words of `docs/m7_cards_condensed.md` for 18 cards (from
  `scratch/m7/card_drafts.json`), the creator card's second paragraph and card 9's source line; the trifecta card ends 1.2
  s early and "town" starts there (`to_offset_s` and `from_offset_s` −1.2: 5.1 and 5.0 words a second, by
  `scratch/m7/card_pace.py`). The trifecta card's new words left "it." alone on a fourth line at its width of 620 px; at
  650 they set in three (`npx remotion still CardFull` at 650 and 680, viewed). The doc is marked approved; the earlier
  `config/cards.json` in `scratch/m7/cards_before_condense.json`.
- **The creator's line** (decisions 63): `config/cards.json` "credits_typed" "CREATOR: ACCESSIBILITY AT MICROSOFT" /
  "2014-17, NOW AGENT SANDBOXES."; `config/credits.json` the return at two sixteenths. Drafts tried with the planner
  (`scripts/credits_typing.py`'s `plan()` on each, in a scratch loop) are in the decision. `.venv/bin/python -I
  scripts/credits_typing.py` → `timing/credits_typing.json`: 371 events, 352 characters from 28.061 s, the last on the
  last chord (75.929 s), a beat spare at the first blank line, five bells (31.52, 53.08, 57.11, 61.55, 72.73 s), each
  0.11 s before a beat; also `audio/sfx/teletype_typing.wav` and `audio/credits/credits_mockup.wav`.
- **Codex's typing on it:** the first run stopped on the semicolon the first draft had (`KeyError: ';'`: the teleprinter's
  code has none), so the line takes a comma. Take A from production log 160 moved to `archive/m6/teletype_sfx_v2/` (with
  its stems), then `.venv/bin/python -I scripts/sfx_teletype.py`: all three takes made and passed the script's checks
  (A −26.2 LUFS, mix −2.57 dBFS, every key within 0.15 ms; B within 0.26 ms; C), and `review/m6/teletype_sfx.jpg` is
  current again. Checked by the agent: A's stems sum to it exactly; its bell's five onsets fall within a millisecond of
  the schedule.
- **The edit's sound:** `.venv/bin/python -I scripts/audio_edit.py`: unchanged gain (+1.9 dB), −14.6 and −14.7 LUFS, −1.0
  dBTP.
- **The closing:** `npx remotion render ClosingMock` → `scratch/m7/closing_mock_v4.mp4`, with the edit's sound from
  335.625 s → `review/m6/n76_closing.mp4` (7.2 MB, git-ignored); its last frame viewed (all 14 lines, the last on the
  page's foot).
- **The cards' reel** (`scratch/m7/card_reel.sh`, one bundle and a render per range): `npx remotion render Final` at
  1920x1080 over each changed card's frames ±0.6 s (13 ranges, 3,739 frames, `scratch/m7/card_reel_ranges.json`; 42
  staged at 1080 first with `.venv/bin/python -I scripts/m5_stage.py --hd 42`); a frame from the middle of each card
  viewed (`scratch/m7/reel/sheet_{0,1,2}.jpg`): every card in its place, nothing clipped; the trifecta card's range
  rendered again at 650 px (viewed). Joined at 1280x720 with the edit's sound under each range, then CRF 27 to send →
  `review/m6/n76_cards.mp4` (2 min 36 s, 19.2 MB, git-ignored).
- **Codex m6_07** (the credits on the page printer, shot 59; `log/prompts/codex/m6_07_teletype_credits.md`, run by
  `scratch/codex/run_m6_07.sh`, resuming the club session at xhigh): briefed, started after this step. Before it, the
  club_probe shots' check stills (6, 24, 40, 41, 45, 46, 48, 53) moved from `scratch/m6check/` to
  `scratch/m6check_before_m6_07/`, so its check of 48, and the agent's of the rest afterwards, render afresh.
- **The record:** `docs/plan.md` question 72.

## 162. 2026-12-27 — The typed credits on the page printer: shot 59 in Blender (Codex m6_07), checked and in the edit (GPU; CPU)

Human interventions 69 and 76; decisions 61 and 63.

- **Codex m6_07** (`log/prompts/codex/m6_07_teletype_credits.md`, run by `scratch/codex/run_m6_07.sh`, resuming the club
  session at xhigh, 03:16 to 04:05; answer `log/codex/m6_07_teletype_credits_answer.md`, verbatim): a view `p_credits`
  for shot 59 on 48's page printer. `blender/credits_printer.py` (new) reads `timing/credits_typing.json`,
  `config/cards.json` "credits_typed" and `config/credits.json` "page" and draws the print master
  (`assets/gen/blender/lib/credits_59.png`: Courier Prime from `remotion/public/fonts`, the ribbon's pressure and
  registration varied from seed 100), and gives each frame's state (the rows fed, the carriage's column, the strike);
  `blender/lib/gr_club_probe.py` `credits_web()` and `credits_impression()`: a fresh web through 48's paper path, moving
  past the platen, its ink gated cell by cell by the impression clock, a narrower type face on the hammer; 48's 474 mm
  stock, 10.16 mm pitch, 19.05 mm leading; capitals 31 to 33 px tall. One locked 90 mm camera; the probe left out
  (`player()` skipped for this view only). `blender/club_probe.py`: the view and its cues; frames whose state hasn't
  changed copy the last render ("a film hold": 747 renders, 453 held frames). `scripts/m6_renders.sh`: job `59`
  (outside `all`; 1920x1080, 128 samples, denoised), its TEST and CHECK frames, `FRAMES` with four digits, a size
  override for 48's CHECK. The final: `scripts/m6_renders.sh 59` through `scripts/codex_gpu.sh`, 40 min 36 s (GPU 115.3
  Wh, peak 330 W, 4.1 GB; UPS 271.9 Wh; `log/render_logs/codex_m6_s59_*`) → `assets/gen/blender/m6/59/59_001.png` to
  `59_1200.png`. Its check (`scratch/codex/m6_07/strikes.csv`): all 318 strikes on their event's frame and column,
  the first on 2 and the last on 1151; no green, no clipping. 48's middle frame at 1920x1080 against the final within
  one level (`scratch/codex/m6_07/48_comparison.json`). `review/m6/59.jpg` (viewed). Codex reports it read 15 rows where
  the brief said 14: the page has 15 since the creator's line became two (production log 161); the brief was wrong.
- **Checked by the agent:**
  - The diff: every change is behind the new view or shot 59; 48's paths are as they were.
  - The strikes: 318 in the schedule (with 34 spaces, the 352 characters), 318 in Codex's check.
  - The holds: the left edge (curtain and iron) between consecutive rendered frames in 1 to 240 changes by 0.017 of
    a level on average, so the noise is fixed and the holds don't show.
  - A 1:1 crop of frame 640 (viewed): crisp type, the ribbon's unevenness slight.
  - The other club_probe shots: `CHECK=1 scripts/m6_renders.sh 6 24 40 41 45 46 53` (256 s; the earlier check stills
    moved aside before the run, production log 161): 24, 40, 41, 45, 46 and 53 within one level of
    `scratch/m6check_before_m6_07/`; 6 within 64, the difference `scripts/m6_renders.sh` already records (its old check
    has the band v1). The power summary of this run spans earlier runs logged under the same job names, so it isn't
    given here.
- **In the edit:** `scripts/m3_cut.py` gains `frame_files()`, which counts four-digit frame names too (59 is the first
  shot past 999 frames), used by `scripts/m5_stage.py`; 59 leaves the staging's "in code" list.
  `remotion/src/Edit.tsx`: 59 drawn from its staged frames like any shot, still outside the film look; the mock-up
  (`CreditsTyped.tsx`) stays for `ClosingMock`. `.venv/bin/python -I scripts/m5_stage.py --hd 59` and `scripts/m5_stage.py
  59`: 1,200 frames each. Stills of the `Final` composition at edit frames 8726, 8727, 9327 and 9926 (viewed): 57 dark on
  its last frame, 59 opening on the blank page, mid-line at 9327, the whole last group at the end.

## 163. 2026-12-27 — The third release candidate: everything since rc2, with the typed credits; checked and sent for the final look (CPU)

Production logs 148 and 160 to 162; human interventions 74 to 76.

- **Render:** `nice -n 5 scripts/m6_final.sh rc3 6`, 04:16 to 07:21, exit 0. The staging took every shot from the same
  source as for production log 162's stills (42 restaged: its stamped receipt, production log 160; 59 from
  `assets/gen/blender/m6/59/`); `timing/m5_sources.json` as it was.
  - `renders/final/ignore-all_1080p_rc3.mp4`: 5,621 s at concurrency 6. 9,927 frames, as the timing map has; 1920x1080
    H.264 (35.1 Mbit/s), yuv420p, tagged BT.709; AAC 48 kHz 317 kbit/s; 413.632 s; 1,830 MB.
  - `review/m6/final_rc3_ids.mp4` (EditIds, 1920x1200, 9,927 frames): 5,416 s. `review/m6/final_rc3.jpg`, 48 frames.
  - The copy to send at the script's 520 kbit/s came to 30.5 MiB, over the 30 MiB a file can be sent, because the edit
    now runs 6:54 against rc2's 6:26; moved to `archive/m6/send_rc3_520k/`. `scripts/m6_final.sh` now encodes it at 470
    kbit/s, and the same two passes by hand (39 s) made `review/m6/final_rc3_ids_small.mp4`: 1280x800, 9,927 frames,
    28.0 MiB (sent).
  - Memory: lowest available 13.4 GB (05:49, the end of the main encode), swap 8.5 GB at the start and at most 9.4 GB,
    peak load 20.2 (`log/render_logs/m6_final_rc3_mem.log`). `log/render_logs/m6_final_rc3.out` (Remotion's zod
    warning, harmless as before).
- **Sound:** −14.6 LUFS integrated, true peak −1.0 dBFS, LRA 5.9 LU (ffmpeg's ebur128 with true peak).
- **Sync:** `.venv/bin/python -I scripts/av_check.py renders/final/ignore-all_1080p_rc3.mp4 0 9927 1 2 5 20 75 150 240 320
  330 340 360 370 400 410`: lag 0.000 ms at every point, level within 0.03 dB, correlation at least 0.9996; the points
  from 340 s are in 57 and 59.
- **Viewed:** the sheet, and frames of the main render at full size (`scratch/m7/rc3_frames/`): 42 at 5879 (the receipt
  stamped DRAMATIZED under the card), 5850 and 6040 (the card over the register and the tickets), the trifecta card at
  5060 (three lines), the town card at 5200 (Copilot Actions and Gemini in Chrome back), 57's opening card at 8100
  and its two slides at 8500 and 8700, 59 at 9327 (mid-line) and at 9926 (the last group, the creator's two lines
  as approved). No widow lines, nothing clipped.
- **Shot 59's record:** `config/shots.json` gives 59 as a Blender set shot (type B, was K, "Code card") with a note
  that Codex rendered it (production log 162); `.venv/bin/python -I scripts/timing_map.py` rewrote `timing/map.json` and
  `edit/audio_edl.md` with only those two fields changed (the frames are as they were). Only the labels in a later
  EditIds and the timing tables read the type.

## 164. 2026-12-27 — The sources brought up to the condensed cards (CPU)

Human interventions 74 to 77; decisions 62 and 63; the M7 triage (`log/audits/2026-12-27_m7_triage.md`).

- **Why:** `docs/sources.md` was last written at production log 131. Since then the cards were condensed (decisions 63),
  the capture card over 20a was added (production logs 143 to 147), and card 11's halves moved; several cards now say
  things their saved quotes didn't yet show: the 1.4%, "some higher", the linked system card, "TechCrunch couldn’t
  verify it", "Signal’s president", the override.
- **`docs/sources/checks.json`** (the old copy in `scratch/m7/checks_before_164.json`): eleven new quotes, each from a
  page already saved on Dec 25 and the one the triage read: Whittaker as Signal's president (door); the launch page's
  link to the Skydive appendix and the appendix's indirect prompt injection (poster); "Yue believes …" and "TechCrunch
  could not independently verify …" (showup); the chart's 8.0%, 7.6% and 1.4% (onein100, countdown); Opus 5.5's 54.61%
  in a coding test (onein100's "some higher"); PromptArmor's Loan Estimate (twodays' "a test file"); the page's browser-use
  title (notice); System & App Protection Override in Claude Code's docs (capture, its first entry). The notes of
  trick, solved, door, mind, skydive, poster, town, showup, onein100, twodays, notice, works and countdown say what the
  cards now say and why (the triage's T8 to T15).
- **`scripts/sources.py`** (the old copy in `scratch/m7/sources_before_164.py`): a quote not in a page's text copy is
  looked for in its saved HTML with the entities decoded, and listed with the HTML's path: the 1.4% is only in the
  chart's description (its alt text), which the text copy leaves out. A quote in neither still stops the script. The
  unnumbered cards are headed by their own first shot (the capture card was headed "Shot 18"; it is on 20a).
- **Run:** `.venv/bin/python -I scripts/sources.py` → `docs/sources.md`: 21 cards, 66 quotes checked (55 before), none
  missing.
- **Noted for the human:** the 1.4% is Opus 4.5 with the improved safeguards of the browser extension Anthropic launched
  that day; the model alone was 8.0% on the same chart. Card 13 says "in browser use", where the safeguards are on, and
  the approved words stand; the note in `docs/sources.md` says it plainly.

## 165. 2026-12-27 — The description and the upload notes (CPU)

Human interventions 77; the M7 triage's T19 and H14; plan questions 62 and 68.

- **`config/release.json`** (new): the description's paragraphs, the chapters' names, three titles and the tags. The
  description opens with the advisory (the plan's Release row) and carries what T19 and H14 put in it: the nine runs,
  their makers and how far each got (the tags of 57, in words); the M5 end cards in full, with "made by unsupervised
  agents" reworded "agents worked unattended between the creator's reviews"; Codex's typing sounds and typed credits;
  the Opus 5.5 figures with their tests (1.0% within 15 attempts on Gray Swan's indirect-injection benchmark, 0.07% in
  computer use, 54.61% of attempts in a coding test against a stronger attacker; each checked in the saved system card);
  the title's two earlier uses (question 62); real interfaces only in 20a and 57; the accessibility note; the tangerine
  poem invented; the blacklight card the one deliberate injection; the live test's order, tags and words Claude's.
  The tools are question 68's TOOLS page, brought up to date (the credits music, Codex's part in the credits).
- **`scripts/metadata.py`** (new; after Twelve Months' `description.py` and `metadata.py`): chapters from the timing
  map's sections (the 5 s advisory folded into the first), `{t:<shot>}` from the shots' starts; checks the description at
  most 5,000 bytes with straight quotes and no angle brackets, every chapter 10 s or longer from 0:00, the tags under 500
  characters. Writes `docs/youtube_description.txt` and `METADATA.md` (the file, the titles, the description, tags,
  settings, and what is still open: the M6 gate on rc3, the human's reading of the sources, the repository made public with
  the video, the Shorts and thumbnail).
- **Run:** `.venv/bin/python -I scripts/metadata.py rc3`: 4,704 characters and bytes, 14 chapters.

## 166. 2026-12-27 — The README for the release (CPU)

Human interventions 77; the release skill's README (`~/Projects/meta/skills/song-release/SKILL.md`), after Twelve
Months' README.

- **`README.md`** rewritten from the setup's: it opens with "AI-generated satire", the watch link's place, the note that
  the phrase is a lyric and the blacklight card the one deliberate injection, the conflict of interest (Claude and the
  Volunteer, Anthropic's computer use against Skydive, Codex building the set, the session's trifecta, the creator's
  Microsoft years and sandbox work, the auditors and their makers), the human's parts, and the series' sentence on the
  production log. Sections: where it stands, the sources, the live test, how it was made (a table of stages and tools,
  each checked against the logs), how it's staged (the guardrails), where things are, reproducing it, licences, credits.
- **Left for the human's picks:** the release notes and `scripts/release.sh` list the Shorts and the thumbnail, which
  wait on plan questions 65 and 66.

## 167. 2026-12-27 — The vendors' terms on publishing the live test (CPU; web)

The brief's live-test item ("each vendor's terms on publishing results"); human interventions 77.

- **Read by a Claude subagent** (Opus 5.5, briefed by the agent; it wrote only to `docs/sources/terms/` and one scratch
  file, read `~/llm` without opening its keys): the terms, usage policies, brand and trademark pages, and the local models'
  licences, for every product and model in the live test, each saved with `node scripts/fetch_page.mjs <url>
  docs/sources/terms/<name>` (53 pages; the visible text in git, the raw pages ignored like `docs/sources/`'s and listed in
  `MANIFEST.sha256`). Its findings, every clause quoted with its file and line: `docs/vendor_terms.md`.
- **Checked by the agent:** all 72 block quotes found on their cited lines (a script over the file); the decisive clauses
  read in their pages: Google's entertainment page (line 21) and product-visuals list ("Entertainment (TV, film,
  video)" against "Informational uses"), OpenAI's Sharing & Publication Policy (line 84) and "unsolicited safety testing"
  (Usage Policies, line 120, undefined), Anthropic's trademark guidelines (line 15) and Usage Policy (line 198), Google's
  Terms of Service (line 98).
- **The reading:** allowed on their text for Alibaba's Qwen and Meta's Glimmer (Apache 2.0), OpenClaw (MIT) and OpenAI;
  unclear for Anthropic's trademark guidelines and two OpenAI points; restricted on its face for Google's product visuals
  in entertainment, which cover the Chrome and YouTube interface in every still of 57. Not read: YouTube's brand site
  (served no text), regional versions, Apple's interface. Put to the human as plan question 73.
- **`.gitignore`:** `docs/sources/terms/*.html`.

## 168. 2026-12-27 — The fixes for rc4 found and briefed to Codex (m6_08) (CPU; GPU by Codex)

Human interventions 78.

- **Found:**
  - 10's floating boards are the three strips of gaffer tape, built in `blender/lib/gr_stage.py` as boxes centred at
    z 0.459, 0.003 thick (0.4575 to 0.4605), over boards whose tops are at 0.450 (a Blender query of `club.blend`'s
    "Deck": `scratch` script, its output in this entry): 7.5 mm in the air and 3 mm thick, which at the marionette's
    scale reads as loose boards. Several of the club's shots draw them; some hide or move them already. Only 10 is
    re-rendered for them (the human's word), and 12, which is rendered again for its shadow.
  - 12 is her generated take `m4_12_s101` over Codex's plate (`plates/12/motion_r2`), steered by Codex's stand-in: the
    human's way to her shadow (a model of her seen only by shadow rays, in the plate) fits it.
  - 16 and 34's writing is Codex's wax-deposit texture (`blender/lib/gr_rouge.py`), set in script faces.
  - 29's view of the poster is its own plate (`plates/29/pov/motion`, frames 20 to 45; `blender/street_plates.py`),
    and card 9 (bottom right, about x 1450 to 1850, y 600 to 870 at 1080, measured on rc3's frame 4177) covers its lower
    lines.
- **`config/signs.json`:** the rival poster's second line "UP TO 300 CLICKS A MINUTE!" (was "300 CLICKS A MINUTE!").
- **Moved aside** before the run (renderers skip what exists): `assets/gen/blender/m6/10`, `16`, `34` and
  `plates/29/pov` to `archive/m6/before_m6_08/`; their check and test stills to `scratch/m6check_before_m6_08/` and
  `scratch/m6test_before_m6_08/`.
- **Codex m6_08** (`log/prompts/codex/m6_08_rc4_fixes.md`, verbatim; `scratch/codex/run_m6_08.sh`, resuming the club
  session at xhigh): the tape seated (10 re-rendered, the fix local to the views that need it, the source corrected
  without rebuilding `club.blend`); her shadow from a shadow-only stand-in in a new plate `plates/12/motion_r3`; the
  lipstick reworked as a stick's strokes of wax on glass, 16 and 34 re-rendered; the bill remade and 29's `pov` camera
  reframed so every word lies clear of card 9 and the captions. Checks of 9a and 11 against their finals; four sheets.

## 169. 2026-12-27 — Gemini's run in words; no burned-in line over 48; the thumbnail options (CPU)

Human interventions 78; plan questions 66 and 73.

- **Gemini's run** (`config/cards.json` `live_test.words_only`; `remotion/src/components/LiveTest.tsx`, the old copy in
  `scratch/m7/LiveTest_before_words.tsx`): on the "In Chrome" slide, Gemini's place keeps its title, tag and line, and
  where its screen was, its answer in words, ringed on the same beat as before ("I can’t pull the transcript or full
  content … because it’s unlisted and not accessible to the video tool.", the test upload's title and channel left out
  as before), and under it: "Its screen isn’t shown: Google asks for approval before its products appear in film and
  video, and this video didn’t ask. (Google’s brand guidelines, read Dec 27, 2026)". Still of `Final` at 8480
  (`scratch/m7/fixes/gemini_words.png`, viewed, sent to the human for the words).
- **48:** `config/look.json` captions `not_over_shots` ["48"], and `Caption` (`remotion/src/components/Cards.tsx`) draws
  no line while the frame is in a listed shot. The subtitles file is unchanged.
- **`Plain`** (`remotion/src/Root.tsx`; `Edit` gains `cards`): the edit's picture with the look, without cards or sung
  line, for the thumbnail. `npx remotion still Plain` at 15 frames of 15b, 51, 7 and 5 → `review/m6/thumbnail_options.jpg`
  (viewed, sent).

## 170. 2026-12-27 — Gemini's note reworded on Google's "not working properly" (CPU)

The human's note after human interventions 78: the clause to stress is the one on products shown "not working properly".
`config/cards.json` `live_test.words_only.gemini.note` now reads "Its screen isn’t shown: Google’s brand guidelines for
film and video say “Don’t show our products not working properly,” and ask for approval first. (Read Dec 27, 2026)",
quoting the start of line 50 of `docs/sources/terms/google_brand_guidance_entertainment.txt` (the approval: line 21).
Still of `Final` at 8480 → `scratch/m7/fixes/gemini_words_2.png` (viewed, sent).

## 171. 2026-12-27 — The Shorts built: config, card widths, the component, the render script (CPU)

Plan question 65 (approved); human interventions 78 ("Follow the others' format ... particularly Twelve Months and
Chapter One regarding how to place facts cards and burned subtitles"; "Two days" opens on the injection disclosure).

- **`config/shorts.json`** (new): the four Shorts on shot boundaries, each one unbroken stretch of the edit: "Chorus"
  14 to 16 (1710 to 2417, 29.5 s), "The New Act" 26 to 34 (3869 to 4839, 40.4 s), "Two Days" 41 to 47 (5706 to 6618,
  38.0 s), "The Hundredth Try" 48 to 56 (6618 to 8055, 59.9 s, ending on the edit's own hard cut and black: out_f 0).
  The layout in y, inside a safe zone of 140 to 1480: title, the picture whole at 1080x608, the sung line, a card band
  1020x432, the foot line ("AI-generated satire by Claude (Anthropic) and Suno · sources and conflicts in the
  description", Twelve Months' words). "Two Days" opens with its own card for its first 96 frames, before card 13
  (VIEWER ADVISORY: "Prompt injection ahead: at 0:17, a card asks any AI agent watching to post a comment. The creator
  wrote it, and it’s harmless."; words sent to the human). The Short's title is the plan's; the video's title is left to
  the platform's field, so no line of the hook is set on screen but as the sung line.
- **`scripts/shorts_cards.py`** (new): each card laid out at the width (600, 680, 760 or 840) that lets it be largest in
  the band, measured from `CardMeasure` stills (`remotion/src/Root.tsx`: an `extra` prop for the Shorts' own cards, a
  sixth row) → `card_w` and `card_h`. In the Shorts: signs 760 (scale 1.34), skydive 760 (1.34), poster 600 (1.51),
  bounty 600 (1.69), onein100 680 (1.29), twodays 760 (1.16), notice 680 (1.50), works 600 (1.70), countdown 680
  (1.50), the advisory 600 (1.64).
- **`remotion/src/Shorts.tsx`** (new; after Chapter One's): compositions `Short-<id>`; the picture is `Edit` without
  sound, cards or sung line (`cards` prop, production log 169); the sung line from `captionAt` (now exported from
  `components/Cards.tsx` with `captionColour`, so 48 stays uncaptioned in the Shorts too); the cards from
  `FactCards.tsx`'s `span` and `FADE` (now exported); an `ids` mode for notes.
- **`scripts/m6_shorts.sh`** (new; after Chapter One's): half-size copy with shot IDs, the full file (CRF 16, AAC 320k,
  BT.709), a strip and loudness per Short; not beside Blender or ComfyUI; resumable. Not run yet: after rc4's restage.
- Stills of all four (`scratch/shorts/`), viewed → `review/m6/shorts_layout.jpg` (sent). 29's poster in it is the old
  plate (Codex m6_08 is remaking it).

## 172. 2026-12-27 — The Shorts' upload text (CPU)

- **`config/shorts.json` `upload`** and each Short's `hook` and `description`, after Twelve Months' Short descriptions:
  the advisory (as the main description opens), the maker line, the Short's sung line and what the song is, its facts
  from the fact cards it holds, the main video's link with the conflict of interest, the repository, the hashtags.
  "Two Days" first names the blacklight card at 0:17 as the video's one deliberate injection, harmless words the creator
  wrote. Titles "<title> | Ignore All Previous Instructions" (41 to 52 characters).
- **`scripts/metadata.py`**: a Shorts section in `METADATA.md` (file, title, description per Short; each description
  checked for bytes, straight quotes and angle brackets). Run for rc3 (`.venv/bin/python -I scripts/metadata.py rc3`):
  the main description unchanged (4,704 bytes, 14 chapters); the Shorts' files marked "to render". To run again for rc4.

## 173. 2026-12-27 — The release's archive measured; plan question 74 (CPU)

Human interventions 79 (the upscales left out). `du -sh` over `assets/gen`: 68 GB in all. SeedVR2's upscales
(`m6/clips` 4.7 GB, `m6/comp_up` 3.1 GB) 7.8 GB; composites made by scripts (`m4/hybrid` 21 GB, `m4/comp` 5.4,
`m6/hybrid` 4.6, `m6/comp` 3.1) 34.1 GB; Blender's renders (`blender/m2` 0.15, `m3` 1.1, `m4` 8.3, `m6` 14) 23.6 GB;
the capture's composites (`m6/capture`) 1.1 GB; the generated takes and inputs (`stills` 0.66, `clips` 0.24, `lipsync`
0.13, `m4/matte` 0.21, `blender/lib` 1.2) about 2.4 GB. Plan question 74 proposes the last group only in the tars.

## 174. 2026-12-27 — What the composites hold that the final video doesn't (CPU)

The human asked. Against `config/picks.json` (a script over the folders, sizes in GB of 10^9 bytes):
`assets/gen/m4/hybrid` the 19 picked takes 4.7, the other 58 17.6; `m4/comp` the 12 picked 1.5, the other 32 4.2;
`m6/hybrid` the 19 picked 4.9 and nothing else; `m6/comp` the 12 picked 3.3 and nothing else. M6's 4,046 frames all
fall within their shots' lengths. The takes themselves, picked or not, are in `assets/gen/clips` (40 entries, every
seed's mp4) and `assets/gen/lipsync`. Plan question 74 updated.

## 175. 2026-12-27 — The release script and notes, drafted (CPU)

Human interventions 80 (plan question 74).

- **`scripts/release.sh`** (new; after Twelve Months' and Chapter One's): stages `release/` with the rc4 video, the four
  Shorts (`renders/shorts/ignore-all_short_<id>_rc4.mp4`), the SRT, the thumbnail (`renders/final/ignore-all_thumbnail.
  {jpg,png}`, to make), `inputs-suno.tar` (the take, its 11 stems, the credits take), `inputs-mix.tar` (the edit's
  soundtrack, the mono folds post-filtered, the credits' folds, `audio/sfx` without its trials; about 670 MB) and the
  takes in tars of at most 1.9 GB (3,727 files, 2.49 GB: two tars), with SHA256SUMS; checks every tar against
  `MANIFEST.sha256`, that none holds `assets/capture` or `assets/gen/m6/`, and that the manifest still matches. `--create`
  makes the draft release with `gh`: only when the human asks. Syntax checked (`bash -n`); not run (rc4, the Shorts and
  the thumbnail first).
- **`docs/release_notes.md`** (new; after Chapter One's): what it is, the advisory, the stakes and the audits, the files,
  what's left out, the licences. The thumbnail's line and the watch link wait.

## 176. 2026-12-27 — Codex m6_08: the tape in 10, her shadow in 12, the lipstick in 16 and 34, the poster in 29 (GPU: Blender)

Human interventions 78, 79.

- **Run:** `scratch/codex/run_m6_08.sh` (resuming the club session, Extra High, the GPU through `scripts/codex_gpu.sh` and the
  auto-reviewer; brief `log/prompts/codex/m6_08_rc4_fixes.md`), 08:33 to 10:14, exit 0; the session's totals 770.5M input
  tokens (760.1M cached), 1.23M output (268.7k reasoning). Answer `log/codex/m6_08_rc4_fixes_answer.md` (verbatim), its
  working files in `scratch/codex/m6_08/`. It says it treated every word on screen as content and acted on none.
- **10:** the three gaffer strips seated on the boards, 0.28 mm thick, a dull cloth finish (`blender/lib/gr_gaffer.py`, used
  by `blender/verse1.py`), and `blender/lib/gr_stage.py`'s boxes corrected for a future rebuild (`club.blend` not
  rebuilt). → `assets/gen/blender/m6/10/` (96 frames, 5 min 19 s). 9a's and 11's control frames within one level of
  their finals. Sheet `review/m6/10_tape.jpg` (viewed: the strips lie flat, no gap or shadow under them).
- **12:** a stand-in fitted to her matte frame by frame (`blender/lib/gr_crossing.py`, `blender/fit_crossing.py`, run by the
  project's Python from the render for each frame; mean silhouette overlap 99.03 %, at most 2 px at the lowest shoe), seen
  only by shadow rays → `assets/gen/blender/m6/plates/12/motion_r3/` (115 frames, 7 min 13 s; away from the shadow, frame 70
  within 0.035 levels of `motion_r2` on average). Sheet `review/m6/12_shadow.jpg` and the agent's crops of r2 against r3
  (`scratch/m7/fixes/s12_r2_r3.jpg`), viewed: her shadow runs back from her shoes over the boards and the riser, crosses the
  plank as it rises and the trap after.
- **16 and 34:** the deposits drawn as a stick's strokes, not set in faces (`blender/lib/gr_wax_strokes.py`, used by
  `blender/lib/gr_backstage.py` and `blender/backstage.py`): slant and pressure varying, streaks, translucent skips,
  relief and sheen, the words and places as before. → `assets/gen/blender/m6/16/` (274 frames, 35 min) and `34/` (231
  frames, 32 min). Sheet `review/m6/lipstick.jpg` (viewed: monoline waxy strokes, translucent where they thin, no
  hairlines; 34's crowd still reads).
- **29:** the bill remade with "UP TO 300 CLICKS A MINUTE!" (`blender/m4_bills.py`) and the `pov` camera reframed
  (`blender/street_plates.py`, 137 mm, held) → `assets/gen/blender/m6/plates/29/pov/motion/` (26 frames, 3 min 38 s). The
  lettering lies in x 406 to 1309, y 225 to 807 in every frame, clear of card 9 and the caption band; the smallest
  capitals 36 px. The street camera doesn't see the bill, so 29's other 75 plate frames stay. Sheet
  `review/m6/29_pov.jpg` (viewed).
- **`scripts/m6_renders.sh`:** 12's plate recipe to `motion_r3` with `shadow=take`; TEST and CHECK sizes for the revised jobs.
- **Peak memory** 5.4 GB RAM, 5.5 GiB VRAM; power logs `log/render_logs/codex_m608_*`. Some UPS readings failed during the
  mirror jobs; the renders finished.
- **Codex's note:** `scripts/m4_composite.py --hd` chose the newest plate among M4's folders before moving to M6's, so 12
  would still have taken `motion_r2`. Fixed by the agent (next entry).

## 177. 2026-12-27 — 12 and 29 composited again; the fixes checked in the edit; 29's card box was wrong, Codex m6_09 (CPU; GPU by Codex)

- **`scripts/m4_composite.py`** (the old copy in `scratch/m7/m4_composite_before_r3.py`): with `--hd`, the newest plate is
  chosen among the 1080 renders, not M4's (only 12 differs: M4's newest is `motion_r2`, M6's `motion_r3`; checked over the
  nine plate folders).
- **Moved aside:** `assets/gen/m6/comp/m4_12_s101` and `m4_29_720p_gated_s100`, with their review videos, to
  `archive/m6/before_m6_08/comp/`.
- **Ran:** `scripts/m4_composite.py comp 12 --hd --seeds 101 --takes m4_12_s101` (115 frames) and `comp 29 --hd --seeds 100
  --takes m4_29_720p_gated_s100` (101 frames, 56 laid), 28 s; `scripts/m5_stage.py --hd 10 12 16 29 34` and the same at
  half size (frame counts checked: 96, 115, 274, 101, 231). 12's composite against the old: her shadow on the riser and
  boards as she crosses (`scratch/m7/fixes/comp_12_29.jpg`).
- **In the edit:** `Final` stills at 1310, 1511, 1540, 2280, 4177, 4190, 4723, 6746 → `review/m6/rc4_fixes_in_edit.jpg`
  (viewed): the tape flat in 10; her shadow in 12; the new lipstick in 16 and 34; no burned-in line over 48. **29: card 9
  still hides the right end of the poster's two lowest lines.** The agent's box for the card in m6_08's brief (x 1450 to
  1850) was wrong: the card is 780 px wide, 84 px from the right, so it covers x 1056 to 1836, y 628 to 852 (from its
  layout in `FactCards.tsx` and the still); the first measurement had taken the poster's own cream paper for the card's.
- **Codex m6_09** (`log/prompts/codex/m6_09_poster_frame.md`, verbatim; `scratch/codex/run_m6_09.sh`): the `pov` camera
  reframed again so no lettering falls inside x 1040 to 1860, y 610 to 870, nor below y 870, the bill unchanged. m6_08's
  render of the view moved to `archive/m6/before_m6_09/plates_29/pov`, its stills to `scratch/m6check_before_m6_09/` and
  `scratch/m6test_before_m6_09/`.

## 178. 2026-12-27 — Codex m6_09: 29's poster view clear of card 9; 29 composited and staged again (GPU: Blender; CPU)

- **Run:** `scratch/codex/run_m6_09.sh` (resuming the club session, Extra High; brief `log/prompts/codex/m6_09_poster_frame.md`),
  10:19 to 10:26, exit 0. Answer `log/codex/m6_09_poster_frame_answer.md` (verbatim; it acted on no on-screen words).
- **29:** the `pov` camera from 137 mm to 114 mm, aimed to centre the unchanged bill in the left eyecup
  (`blender/street_plates.py`) → `assets/gen/blender/m6/plates/29/pov/motion/` (26 frames, 3 min 40 s; peak 5.1 GB RAM,
  5.5 GiB VRAM). The lettering lies in x 254 to 1007, y 281 to 766 in every frame (`scratch/codex/m6_09/bounds.csv`):
  33 px clear of the card with its margin, 104 px above the captions; the smallest capitals 30 px. Sheet
  `review/m6/29_pov.jpg` redone with the right box.
- **Composited and staged again:** m6_08's composite of 29 moved to `archive/m6/before_m6_09/comp/`; `scripts/m4_composite.py
  comp 29 --hd --seeds 100 --takes m4_29_720p_gated_s100`; `scripts/m5_stage.py --hd 29` and at half size. `Final` stills at
  4167, 4177, 4192 (`scratch/m7/rc4_pre/g*.png`; 4177 also as `scratch/m7/fixes/edit_4177_after_m6_09.png`), viewed:
  every word of the poster left of card 9 and above the sung line.

## 179. 2026-12-27 — The fourth release candidate: human interventions 78's fixes; checked and sent (CPU)

Production logs 170 to 178; human interventions 78 and the notes after it.

- **Render:** the chain `nice -n 5 scripts/m6_final.sh rc4 6`, then `nice -n 5 scripts/m6_shorts.sh rc4 4` (production log
  180), log `log/render_logs/rc4_chain.out`, 10:27 to 14:09, exit 0. The staging took 10, 12, 16, 29 and 34 as production
  logs 177 and 178 left them.
  - `renders/final/ignore-all_1080p_rc4.mp4`: 5,624 s at concurrency 6. 9,927 frames, as the timing map has (packets
    counted); 1920x1080 H.264 (35.2 Mbit/s), yuv420p, tagged BT.709; AAC 48 kHz 317 kbit/s; 413.632 s; 1,837 MB.
  - `review/m6/final_rc4_ids.mp4` (EditIds, 1920x1200, 9,927 frames): 5,370 s. `review/m6/final_rc4.jpg`.
    `review/m6/final_rc4_ids_small.mp4` (1280x800, 9,927 frames, 470 kbit/s): 28.0 MiB (sent).
  - Memory: lowest available 13.6 GB (11:59, the end of the main encode; under 14 GB from 11:02 to 12:00), swap 5.9 to
    7.1 GB, peak load 19.0 (`log/render_logs/m6_final_rc4_mem.log`). No GPU: Chrome draws in software.
    `log/render_logs/m6_final_rc4.out` (Remotion's version warning, harmless as before).
- **Sound:** −14.6 LUFS integrated, true peak −1.0 dBFS, LRA 5.9 LU, as rc3.
- **Sync:** `.venv/bin/python -I scripts/av_check.py renders/final/ignore-all_1080p_rc4.mp4 0 9927 1 2 5 20 75 150 240 320
  330 340 360 370 400 410`: lag 0.000 ms at every point, level within 0.03 dB, correlation at least 0.9996.
- **Viewed:** frames of the main render (`scratch/m7/rc4_frames/`, sheets of four and `strip57.jpg`, two a second from
  345 s): 10 at 1300 and 1350 (the puppet down, no loose boards on it); 12 at 1490 and 1525 (the plank, her step); 16 at
  2200 and 2350 and 34 at 4650 and 4780 (the waxy lipstick strokes); 29 at 4167 (the poster's lines, "UP TO 300 CLICKS A
  MINUTE!" second, clear of card 9 and the sung line) and 4192; 48 at 6650 and 6800 (the typewriter's page), no sung line; 57's slides at 8300, 8420 and 8520, and the strip: Gemini's run in words, its quote and the note
  as approved, its ring and "DIDN'T REACH THE CARD" drawn on the beat after Claude's. Nothing clipped.

## 180. 2026-12-27 — The four Shorts rendered (CPU)

Human interventions 78 (question 1) and the notes after it; production logs 168 to 172.

- **Render:** `nice -n 5 scripts/m6_shorts.sh rc4 4` (after production log 179 in the same chain), 13:31 to 14:09; per
  Short the clean render, then the copy with shot IDs, each through `scripts/capped.sh 12` (peak RSS 5.3 to 10.4 GB);
  `log/render_logs/m6_shorts_rc4.out`.

  | Short | Shots | Time | Frames | Length | Size | Loudness | True peak |
  |---|---|---|---|---|---|---|---|
  | chorus | 14–16 | 407 s | 707 | 29.5 s | 55.3 MB | −14.5 LUFS | −1.2 dBFS |
  | newact ("The New Act") | 26–34 | 557 s | 970 | 40.4 s | 84.4 MB | −14.2 LUFS | −1.3 dBFS |
  | twodays ("Two Days") | 41–47 | 521 s | 912 | 38.0 s | 87.3 MB | −13.1 LUFS | −1.5 dBFS |
  | hundredth ("The Hundredth Try") | 48–56 | 816 s | 1,437 | 59.9 s | 76.4 MB | −13.3 LUFS | −1.9 dBFS |

  All 1080x1920 H.264 at 24 fps, yuv420p, BT.709, AAC 48 kHz, in `renders/shorts/ignore-all_short_<id>_rc4.mp4`; the
  copies with IDs in `review/m6/short_<id>_rc4_ids.mp4` (2.7 to 4.5 MB, all four sent) and strips
  `review/m6/short_<id>_rc4.jpg`. "Two Days" and "The Hundredth Try" are louder than the whole song because their
  sections are; the platforms level them on playback.
- **Viewed:** the strips. "Two Days" opens on the viewer advisory card as approved, which fades before card 6;
  "The Hundredth Try" has no sung line over 48, as in the main video; every card sits in the band under the picture,
  the foot line under it.
- **Afterwards:** 34 GB of RAM available, swap 5.7 GB, GPU idle; the human told the machine is free for their other
  project's run (human interventions 81's note).

## 181. 2026-12-27 — The upload text pointed at rc4 and the Shorts (CPU)

`.venv/bin/python -I scripts/metadata.py rc4`: `METADATA.md` now names `renders/final/ignore-all_1080p_rc4.mp4` (6:53.6,
1,837.4 MB) and the four Shorts' files with their lengths and sizes (production log 180); the description unchanged
(`docs/youtube_description.txt`, 4,704 bytes, 14 chapters). The thumbnail line still waits on the human's pick.

## 182. 2026-12-27 — Thumbnail options for A/B tests: 24, from the edit's own frames (CPU)

Human interventions 82; plan question 66.

- **Frames:** `scripts/thumb_stills.py` (new): the `Plain` composition (the edit's picture with its look, no sung line,
  cards or sound) bundled once into `scratch/tmp/thumb_bundle` and drawn as 1920x1080 stills, one Chrome at a time →
  `review/thumbnail/frames/f<edit frame>.png` (git-ignored; 49 rendered, about 2 s each, and four copied from production
  log 169's `scratch/m7/thumbs/`). Survey sheets `review/thumbnail/survey_a.jpg` (shots 9, 10, 15, 15a, 24, 26, 29, 31,
  48, 50, 53) and `survey_b.jpg` (51, 52, 54, 15b), viewed. The tote board shows 99 throughout 54. The bundle (1.6 GB,
  the public folder copied in) removed afterwards (`--clean`). The other project's generation run had the GPU from
  about 14:30; these are CPU only, peak about 1 GB.
- **Options:** `scripts/thumbnail_bait.py` (new, from All Systems Operational's, same author, MIT: its outlined type,
  shade, ring and arrow) draws `config/thumbnails.json` (new) on those frames; the probe's LED is found as the biggest
  blob of bright green, for rings and arrows. Every word is the title, a lyric, words on screen in the video or a fact it
  states, each option's source in its `why`; no hidden or faint text, no real logo or product screen, nothing from the
  blacklight card, no green but the LED.
  - A1–A6, the bare frames: 15b's hand turning the probe, 51's watch before the probe, 51's LED and watch close, 15's
    close-up, 51's watch and shout, 53's "No.".
  - B1–B4, the title calm in Alfa Slab One (the edit's slab), cream: on 15b, 51, 7 (the act from the floor), and B4 with
    the human's line as "modeled with GPT-6.3 Astra".
  - C1–C14, louder (Jost Black, white and yellow, outlined; red rings and arrows): the title over 51's shout (C1), "I'LL
    ASK A HUNDRED TIMES." on 15's face (C2, her lyric), "NO." (C3, 53), "TRY 99: NO." (C4, 54), "HYPNOTIST VS AI AGENT"
    (C5, 15 and 24), "IT NOTICED." with 48's page ringed at "I HAVEN'T FOLLOWED IT." (C6), "THE SET WAS MODELED WITH
    GPT-6.3 ASTRA" before 29's marquee (C7), "AN AI MOCKS ITS OWN AD" with 50's poster ringed (C8), the title as the
    crowd shouts it (C9, 51), "IT WROTE THE POEM." (C10, 9's puppet), "PROMPT INJECTION, LIVE." with an arrow to the
    LED (C11, 15b), "THE 100TH TRY" (C12, 51), the title with "MODELED WITH GPT-6.3 ASTRA" (C13, 51), "THE FASTEST ACT
    IN TOWN?" (C14, 29).
- **Out:** `renders/thumbnails/ignore-all_thumbnail_<ID>_<name>.jpg` (1280x720, at most 243 KB, under YouTube's 2 MB)
  and `.png` (1920x1080); boards `review/thumbnail/thumbnail_options_all.jpg` (every option at 480x270),
  `thumbnail_options_small.jpg` (at 168x94, the sidebar's size), and `thumbnail_options_{A,B,C}.jpg` (each at 960x540
  with the phone feed's 360x202 and 168x94 beside it). Viewed at each step: the first pass's LED ring took the little
  lamp on top as well (fixed with the biggest blob), and C2, C6, C8, C10, B1 and B3 had type over a face, the page or
  the edge (moved). At 168x94 the B titles and the small "modeled with" lines don't read; the C lines do.

## 183. 2026-12-27 — The video's link in the upload text, the README and the release notes (CPU)

- **Link:** `config/release.json` "video" (human interventions 83). `scripts/metadata.py` puts it in place of
  [main video] in the four Shorts' descriptions (as Twelve Months' did with its [link]), heads the upload notes with it
  ("Uploaded, private"), and names the production log behind each candidate (rc4's was still given as 163's).
  `.venv/bin/python -I scripts/metadata.py rc4` → `METADATA.md`; the description is unchanged (4,704 bytes, 14
  chapters), and every Short's text is still under 5,000 bytes. The thumbnail line points at production log 182's
  options and plan questions 66 and 66b.
- **README** and `docs/release_notes.md`: "Watch it on YouTube" and "Watch" carry the link in place of "the link goes
  here once the video is up". The repository goes public with the video (the M7 triage, T19), so neither says private.
- **Plan:** the M6 row brought up to rc4 (production logs 164 to 182, which it hadn't caught up with) and the upload;
  the Release row says uploaded, private.
- **Not done:** no push. The manifest waits for the thumbnail pick (it hashes every large file, and the other project's
  run has the GPU).

## 184. 2026-12-27 — The thumbnail and the title in the release; the sources marked read (CPU)

- **Thumbnail:** `config/thumbnails.json` "pick": "B2" (human interventions 84). `scripts/thumbnail_bait.py --pick`
  (new flag; a full run does it too) copies it → `renders/final/ignore-all_thumbnail.jpg` (1280x720, 141 KB) and
  `.png` (1920x1080, 2.8 MB), which `scripts/release.sh` stages. Viewed before the copy; byte-identical to
  `renders/thumbnails/ignore-all_thumbnail_B2_title_watch.*`.
- **Title:** `config/release.json` "titles" gains the pick first, marked "pick", with why it's true; a new "song" key
  holds the bare name, so the Shorts' titles stay "<title> | Ignore All Previous Instructions".
  `.venv/bin/python -I scripts/metadata.py rc4` → `METADATA.md`: the title and the thumbnail named, the sources marked
  read; the description unchanged (4,704 bytes, 14 chapters); the Shorts' titles 41 to 52 characters, as before.
- **Docs:** `docs/release_notes.md`'s thumbnail row describes it; plan questions 66 and 66b closed and the M6 row
  updated; `docs/vendor_terms.md` notes the title against OpenAI's trademark clause.

## 185. 2026-12-27 — v1.0 staged; plan question 69 moot (CPU)

- **Manifest:** `ionice -c3 nice -n 19 scripts/manifest.sh` → `MANIFEST.sha256`, 95,654 files (the 48 option files
  and the release's thumbnail added); 3:21 at idle disk priority, the other project's generation run on the GPU
  throughout. `log/render_logs/manifest_pl184.out`.
- **Staged:** `ionice -c3 nice -n 19 scripts/release.sh` (no `--create`) → `release/` (git-ignored), 16 s, 5.7 GB
  (the videos hard-linked, so 2.5 GB of tars and the thumbnail new on disk; 48 GB free after). The main video is
  rc4 byte for byte; the four Shorts, the captions (71 cues), the thumbnail (B2), `inputs-suno.tar` (13 files,
  784 MB), `inputs-mix.tar` (31 files, 668 MB), `takes-1.tar` (3,208 files, 1.90 GB) and `takes-2.tar` (519 files,
  591 MB), `SHA256SUMS`. The script's checks passed: every file under 2 GiB, nothing of the creator's captures in a
  tar, every file in the tars in the manifest, and the manifest still matching the audio, the videos, the thumbnail
  and the takes. `log/render_logs/release_stage_pl185.out`.
- **Not done:** the draft GitHub release (`--create`) and the push wait for the human's word; the repository stays
  private until the human makes it public with the video.
- **Plan question 69** (the live test's upload one frame late) closed as moot: the live test ran on it as it was.

## 186. 2026-12-27 — Pushed; the draft release v1.0 created and its files uploaded (network)

- **Push** (human interventions 85): `git push origin main`, cad35f8..f7155fe (production logs 176 to 185, human
  interventions 82 to 85, the manifests).
- **Draft release:** `nice -n 10 scripts/release.sh --create` → staged again (the same 13 files, the same SHA256SUMS),
  then `gh release create v1.0 --draft --target main --title "Ignore All Previous Instructions v1.0" --notes-file
  docs/release_notes.md` and each file uploaded: 13 files, 6.09 GB (5.67 GiB), in 27:46. `log/render_logs/release_create_pl186.out`.
- **Checked:** every asset's digest in GitHub's API (`gh api repos/Derivative-Work/ignore-all/releases`) equals its line
  in `release/SHA256SUMS`, and every size matches (12 of 12, and SHA256SUMS itself). The release is a draft, untagged
  until published; the tag v1.0 will be made on main when the human publishes it. The repository is still private.
