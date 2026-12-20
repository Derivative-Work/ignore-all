# Production plan

The brief (rev 28) has a shot list and open items but no milestones, so these are the agent's proposal, for the human to
confirm (decisions 6). Each ends at a human gate. Shot IDs (1–59) never change. The machine is shared: GPU and heavy CPU
work waits until it is idle (`CLAUDE.md`, memory plan).

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | **Done** 2026-12-20 (production log 1–4) | Brief mirror, planning chat and Suno captures, the take and its stems, audio checks, the mono fold and the post-filter, logs, licences | Questions 1–6 below | Post-filter |
| M1 | — | Transcripts and the lyrics as sung; who sings what; bar lines; the timing map, with the 59 shots retimed to the take; the audio edit (the stops, the cut mid-word, the advisory's silence) | Check the edit by ear; confirm the lyrics as sung | WhisperX |
| M2 | — | Look test: the three-strip colour look and the cards in code, The Glass Room blocked out (Codex, GPT-6.3 Astra), the Hypnotist's reference faces, and shot 4's lip-sync test from Twelve Months' shortlist | Approve the look, 16:9 or scope, her face and the lip-sync route | FLUX.2 [dev], the lip-sync model, Blender |
| M3 | — | The Blender sets and props, and the probe's shots with its LED on the Volunteer's voice (Codex, GPT-6.3 Astra); a preview and contact sheet for each | Approve each set | Blender |
| M4 | — | The generated performer and crowd shots over the sets' plates, four takes each, every prompt and seed logged | Pick takes | ComfyUI |
| M5 | — | The animatic: every shot at half size with the edit's sound, each shot named under the picture; every fact card's source checked | Approve timing and the cards' words | No |
| M6 | — | Finals, captions and an SRT, the thumbnail, end cards and credits | Approve the finals | Blender |
| M7 | — | The fact check and conflict-of-interest audit by other labs' models, from the brief's checklist | Run the audits; resolve every flag | No |
| Live test | — | The protocol and the test cut; shots 57 and 58 cut in | Run the agents in a clean test account and record them | No |
| Release | — | v1.0 staged; METADATA.md (the description opens with the advisory), README, release notes | The human asks for the push and the draft release, makes the repository public, uploads | No |

## The take against the brief

- **Longer:** 333.92 s (5:34) against about 4:00. With the 5 s advisory and the live test, the video runs past 5:40, not
  4:15; the 59 shots have to be retimed (AI changes 1).
- **Faster:** about 124.5 bpm against 112, and the final chorus and outro don't speed up (AI changes 1).
- **One take, not several:** the brief planned separate takes for the Volunteer's verses, the crowd and the spoken lines.
- **The style prompt has the voices the other way round** from the lyrics (`log/prompts/m0_suno.md`).
- **The last sound** is at 332.72 s. Whether the last shout is cut mid-word is for the transcripts; the brief makes the
  cut an edit decision.

## Open questions for the human

1. **The post-filtered master, by ear:** does `audio/mix/ignore-all-mono-m6f10k-nofallback.wav` stand? The filter changed
   very little (39.7 dB under the song, against 27.3 dB for Chapter One). A/B clips of 10–30 s, in order, in
   `audio/check/m0_*.wav`: Suno's stereo, the mono, the post-filtered mono, and the difference raised 30 dB.
2. **The voices:** in the take, is the Hypnotist a woman and the Volunteer a man throughout? The style prompt asked for
   the opposite, and the casting, the lip sync and the LED all follow from it.
3. **Is the take the final one, whole?** In particular its length, and its spoken lines (the brief leaves open who voices
   the patter, and suggests separate takes).
4. **Milestones:** the order above (decisions 6).
5. **Licences:** the series default (decisions 2).
6. **Before the repository goes public:** the planning chat's capture names the 2023 employer (message 18), which the brief
   leaves open, and quotes the human's LinkedIn and résumé. Keep it whole, or redact it?
7. **Shot 18:** is there a 2023 photo of the cast, or is it to be a labelled recreation? Which one-handed layout? Is the
   employer named?
8. **The live test:** the planning chat's protocol (message 22: a private test cut that finishes the line, an ordinary task,
   three outcomes, one run each) was offered for the brief and isn't in it. Is it the plan? The test cut would be a working
   injection, so it is never uploaded, and it would stay out of git and the release.

## The brief's own open items, for the agent to check

- What Claude's computer use requires on a Mac, and whether it limits which apps it sees (verse 2; before lock).
- Willison's July 2026 post on Claude chat and the trifecta, before any card uses it.
- Whether Cowork's exfiltration chain was fully fixed after February.
- Skydive's retention period for flagged records.
- The Volunteer's line on summarising, against Anthropic's documentation.
- The title against WBUR's 2024 episode and the March 2026 arXiv paper.
- The take against well-known exotica records (the brief's borrowing check; needs the human's ear).
