# Production plan

The brief (rev 28) has a shot list and open items but no milestones, so these are the agent's proposal, confirmed by the
human (decisions 6; human interventions 5). Each ends at a human gate. Shot IDs (1–59) never change. The machine is shared: GPU and heavy CPU
work waits until it is idle (`CLAUDE.md`, memory plan).

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | **Done** 2026-12-20 (production log 1–4) | Brief mirror, planning chat and Suno captures, the take and its stems, audio checks, the mono fold and the post-filter, logs, licences | Passed 2026-12-20 (human interventions 5) | Post-filter |
| M1 | **Done** 2026-12-20 (production log 5–7; decisions 7–9; AI changes 2) | Transcripts and the lyrics as sung; who sings what; bar lines; the timing map, with the 59 shots retimed to the take; the audio edit (the stops, the cut mid-word, the advisory's silence) | Passed 2026-12-20 (human interventions 6) | WhisperX |
| M2 | **Done** 2026-12-20 (production log 9–15; decisions 10) | Look test: the three-strip colour look and the cards in code, The Glass Room blocked out (Codex, GPT-6.3 Astra), the Hypnotist's reference faces, and shot 4's lip-sync test from Twelve Months' shortlist | Passed 2026-12-20 (human interventions 7) | FLUX.2 [dev], the lip-sync model, Blender |
| M3 | **Started** 2026-12-20 (decisions 11, 12, 14). The Glass Room is approved (human interventions 10; production log 17 to 19) and is the standard; the street (production log 21 to 23) is built and waits for the human; the marionette (24, 25) was approved but for its ears, the tangerine's segments and a real poem on the card (human interventions 11; decisions 18); those are done (27) and wait for the human, with 9a's camera to smooth; backstage's second pass (28) has its detail and waits for the human, with the mirror's edge, the towel, the coat and the lipstick left; the rivals (29, 30) wait for the human, with the rabbit's nose left; the hotel and 21's small sets (31) wait for the human, with their words (decisions 19); the club's inserts (32: 25, 35, 49, 54, 55) wait for the human, with the crowd's clothes and size, 49's chair and the flaps' pink left; 42, 43 and 44 (33) wait for the human, with the toilet-roll look of the ticket roll, the swish along it and the dead hold left (decisions 20: the props' words); the probe's shots in the club (34: 6, 22, 24, 40, 41, 45, 46, 48, 53) wait for the human, with 22's turned back, 24's mint envelopes and 48's typewriter look left (decisions 21: their words); the owner's exit (35: 32) waits for the human, built in Blender (decisions 22; the band's playing is left for M4's plates), with the cup held out and the guests' wave left. Every set and every probe shot is built: M3 is at its gate (questions 19 to 30); the words for the seven places with scribbles are chosen (31; decisions 24) and go into the sets | The Blender sets and props, and the probe's shots with its LED on the Volunteer's voice (Codex, GPT-6.3 Astra); a preview and contact sheet for each | Approve each set | Blender |
| M4 | — | The generated performer and crowd shots over the sets' plates, four takes each, every prompt and seed logged; 20's TV, the Hypnotist lip-synced to what is heard in 20 (decisions 27) | Pick takes | ComfyUI |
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
7. ~~Shot 18.~~ A photo, an X-ray and a video, all real; the employer isn't named (human interventions 7). In a cast; the bone
   behind the ring finger of the left hand; the half-QWERTY layout, through Karabiner-Elements on a Mac (human interventions
   8; decisions 13).
8. **The live test:** the planning chat's protocol (message 22: a private test cut that finishes the line, an ordinary task,
   three outcomes, one run each) was offered for the brief and isn't in it. Is it the plan? The test cut would be a working
   injection, so it is never uploaded, and it would stay out of git and the release.

**M1 gate** (the slate: `review/m1_slate_nofallback.mp4`):

9. ~~The lyrics as sung.~~ Right. From 312.5 s the Volunteer riffs the "no" up; both "No!"s are the crowd (human
   interventions 6).
10. ~~The ending.~~ It is cut there (human interventions 6).
11. ~~The cuts.~~ Fine, 9a and 15a included (human interventions 6).
12. ~~The outro's staging.~~ The crowd has come over to the Volunteer's side (human interventions 6).
13. ~~Shot 18's card.~~ It holds through shot 19 (human interventions 6).

**M2 gate** (`review/m2/looktest_16x9.mp4`, `looktest_scope.mp4`, `faces.jpg`, `glass_room.jpg`, `lipsync_sung_line.mp4`):

14. ~~Her face.~~ `hyp_a`; she doesn't look like a real performer to the human (human interventions 7).
15. ~~The look.~~ Good as it is (human interventions 7).
16. ~~16:9 or scope?~~ 16:9 (human interventions 7).
17. ~~The lip sync.~~ Correct (human interventions 7).
18. ~~The Glass Room.~~ The club and the probe are good to build on; "the geometry could use a *lot* more detail" (human
    interventions 7; decisions 11).

**M3 gate** (the sheets and clips in `review/m3/`; each set's own entry in the production log):

19. **The street** (production log 21 to 23): approved?
20. **The posters** for the two acts: right?
21. **The marionette** (27): is the poem right, and do the ears and the tangerine's segments pass?
22. **Backstage** (26, 28): does it pass, apart from the mirror's edge, the towel, the coat and the lipstick?
23. **The rivals** (29, 30): do they pass, apart from the rabbit's nose?
24. **The hotel** (31): does it pass, and are its words right: the venue names and the board's heading (decisions 19)?
25. **The club's inserts** (32): do they pass, apart from the crowd's clothes and size, 49's chair and the flaps' pink?
26. **The hotel's props** (33): do they pass, apart from the ticket roll, the swish along it and the frozen hold?
27. **The props' words** (decisions 20): the place cards' names, the time card's dates, the ticket numbers?
28. **The probe's shots** (34): do they pass, apart from 22's turned back, 48's typewriter and the scroll's even folds? And is the
    card that falls out in 40 the right thing (decisions 21)?
29. **24's envelopes** glow mint, the LED's own light through the paper. Keep (the agent's choice), or warm cream paper with the green
    only at the lens?
30. **Shot 32 in Blender** (35; decisions 22), apart from the cup held out and the guests' wave?
31. ~~Words for the seven places with scribbles.~~ Option a for 1 to 6, so props may name Codex; the blacklight card (44) carries the
    human's own harmless injection, the one exception to "no requests" (human interventions 15; decisions 24). Codex letters them
    in.
32. **The blacklight card's injection** (decisions 24), for M6 or the release: should the description or the VIEWER ADVISORY mention
    it, and should the brief's guardrail be reworded to match? Nothing waits on it now.
33. ~~Shot 5's screen.~~ a: "> Hold our table and enjoy the show.", with the cable (human interventions 17; decisions 26).
34. ~~Shot 20's TV.~~ c: the act, the Hypnotist singing inside (human interventions 17; decisions 26).
35. ~~Shot 35's moves.~~ b: restaged closer for the shot, with short moves (human interventions 17; decisions 26).
36. **20's TV at M4** (decisions 27; human interventions 18): what is heard in 20 is the Volunteer's line, in his voice ("Now I see
    what's on your screen, a window with no blind", frames 3 to 144), and nothing from 145 to 178, where the TV fills the frame. Should
    her mouth follow his line as heard, or her own nearest line, unheard across the alley? And should the push reach the TV sooner,
    so she is large while the line is sung?

## The brief's own open items, for the agent to check

- What Claude's computer use requires on a Mac, and whether it limits which apps it sees (verse 2; before lock).
- Willison's July 2026 post on Claude chat and the trifecta, before any card uses it.
- Whether Cowork's exfiltration chain was fully fixed after February.
- Skydive's retention period for flagged records.
- The Volunteer's line on summarising, against Anthropic's documentation.
- The title against WBUR's 2024 episode and the March 2026 arXiv paper.
- The take against well-known exotica records (the brief's borrowing check; needs the human's ear).
