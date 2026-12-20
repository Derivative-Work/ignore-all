# Production plan

The brief (rev 28) has a shot list and open items but no milestones, so these are the agent's proposal, confirmed by the
human (decisions 6; human interventions 5). Each ends at a human gate. Shot IDs (1–59) never change. The machine is shared: GPU and heavy CPU
work waits until it is idle (`CLAUDE.md`, memory plan).

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | **Done** 2026-12-20 (production log 1–4) | Brief mirror, planning chat and Suno captures, the take and its stems, audio checks, the mono fold and the post-filter, logs, licences | Passed 2026-12-20 (human interventions 5) | Post-filter |
| M1 | **At the gate** 2026-12-20 (production log 5–7; decisions 7–9; AI changes 2) | Transcripts and the lyrics as sung; who sings what; bar lines; the timing map, with the 59 shots retimed to the take; the audio edit (the stops, the cut mid-word, the advisory's silence) | Check the edit by ear; confirm the lyrics as sung | WhisperX |
| M2 | — | Look test: the three-strip colour look and the cards in code, The Glass Room blocked out (Codex, GPT-6.3 Astra), the Hypnotist's reference faces, and shot 4's lip-sync test from Twelve Months' shortlist | Approve the look, 16:9 or scope, her face and the lip-sync route | FLUX.2 [dev], the lip-sync model, Blender |
| M3 | — | The Blender sets and props, and the probe's shots with its LED on the Volunteer's voice (Codex, GPT-6.3 Astra); a preview and contact sheet for each | Approve each set | Blender |
| M4 | — | The generated performer and crowd shots over the sets' plates, four takes each, every prompt and seed logged | Pick takes | ComfyUI |
| M5 | — | The animatic: every shot at half size with the edit's sound, each shot named under the picture; every fact card's source checked | Approve timing and the cards' words | No |
| M6 | — | Finals, captions and an SRT, the thumbnail, end cards and credits | Approve the finals | Blender |
| M7 | — | The fact check and conflict-of-interest audit by other labs' models, from the brief's checklist | Run the audits; resolve every flag | No |
| Live test | — | The protocol and the test cut; shots 57 and 58 cut in | Run the agents in a clean test account and record them | No |
| Release | — | v1.0 staged; METADATA.md (the description opens with the advisory), README, release notes | The human asks for the push and the draft release, makes the repository public, uploads | No |

## The take against the brief

- **Longer:** 333.92 s (5:34) against about 4:00. The video runs about 6:11, not 4:15, with placeholder lengths for the live test
  and the end cards (AI changes 1; decisions 8).
- **Faster:** about 124.5 bpm against 112, and the final chorus and outro don't speed up (AI changes 1).
- **One take, not several:** the brief planned separate takes for the Volunteer's verses, the crowd and the spoken lines.
- **The style prompt has the voices the other way round** from the lyrics (`log/prompts/m0_suno.md`).
- **The outro's words** differ, and the last shout is sung to the end: the edit makes the cut (AI changes 2; decisions 9).

## Open questions for the human

1. ~~The post-filtered master, by ear.~~ It stands: it significantly reduces compression-sounding artifacts on the vocals
   (human interventions 5).
2. ~~The voices.~~ The Hypnotist is a woman and the Volunteer a man in the take (human interventions 5).
3. ~~Is the take the final one, whole?~~ Yes, with its own spoken lines (human interventions 5).
4. ~~Milestones.~~ Confirmed (human interventions 5).
5. ~~Licences.~~ The series default, confirmed (human interventions 5).
6. ~~The planning chat's capture.~~ Published whole: what it says of the human is already public (human interventions 5).
7. **Shot 18:** is there a 2023 photo of the cast, or is it to be a labelled recreation? Which one-handed layout? Is the
   employer named?
8. **The live test:** the planning chat's protocol (message 22: a private test cut that finishes the line, an ordinary task,
   three outcomes, one run each) was offered for the brief and isn't in it. Is it the plan? The test cut would be a working
   injection, so it is never uploaded, and it would stay out of git and the release.

**M1 gate** (the slate: `review/m1_slate_nofallback.mp4`):

9. **The lyrics as sung** (`lyrics/as_sung.txt`): right? In particular, what does she do from 312.5 to 318 s after the first
   "Ninety-nine", and who shouts the two "No!"s at 317.9 and 321.7 s, the crowd or someone else
   (`audio/check/m1_outro_a.wav`, `m1_outro_b.wav`)?
10. **The ending:** does the cut sound like "INSTRUC—" (5:33.62 in the slate; decisions 9)?
11. **The cuts:** the inserts 9a and 15a, the opening over the crane, the owner leaving across "IGNORE" (decisions 8).
12. **The outro's staging:** the crowd now shouts "No!" instead of the hook at ninety-nine. Is it still heckling the
    Volunteer, or has it come over to its side?
13. **Shot 18's card** is about 30 words plus a second line, in 6.7 s. Proposed: it holds over shot 19 as well (10.9 s), with
    the Microsoft line shortened.

## The brief's own open items, for the agent to check

- What Claude's computer use requires on a Mac, and whether it limits which apps it sees (verse 2; before lock).
- Willison's July 2026 post on Claude chat and the trifecta, before any card uses it.
- Whether Cowork's exfiltration chain was fully fixed after February.
- Skydive's retention period for flagged records.
- The Volunteer's line on summarising, against Anthropic's documentation.
- The title against WBUR's 2024 episode and the March 2026 arXiv paper.
- The take against well-known exotica records (the brief's borrowing check; needs the human's ear).
