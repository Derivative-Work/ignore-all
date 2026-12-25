# Production plan

The brief (rev 28) has a shot list and open items but no milestones, so these are the agent's proposal, confirmed by the
human (decisions 6; human interventions 5). Each ends at a human gate. Shot IDs (1–59) never change. The machine is shared: GPU and heavy CPU
work waits until it is idle (`CLAUDE.md`, memory plan).

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| Setup | **Done** 2026-12-20 (production log 1–4) | Brief mirror, planning chat and Suno captures, the take and its stems, audio checks, the mono fold and the post-filter, logs, licences | Passed 2026-12-20 (human interventions 5) | Post-filter |
| M1 | **Done** 2026-12-20 (production log 5–7; decisions 7–9; AI changes 2) | Transcripts and the lyrics as sung; who sings what; bar lines; the timing map, with the 59 shots retimed to the take; the audio edit (the stops, the cut mid-word, the advisory's silence) | Passed 2026-12-20 (human interventions 6) | WhisperX |
| M2 | **Done** 2026-12-20 (production log 9–15; decisions 10) | Look test: the three-strip colour look and the cards in code, The Glass Room blocked out (Codex, GPT-6.3 Astra), the Hypnotist's reference faces, and shot 4's lip-sync test from Twelve Months' shortlist | Passed 2026-12-20 (human interventions 7) | FLUX.2 [dev], the lip-sync model, Blender |
| M3 | **Gate passed** 2026-12-22 (human interventions 20; decisions 29). Every set and every probe shot is built and approved; the words for the seven places are in (decisions 24; production log 39 to 53). Left before M4's plates (decisions 29): the fixes the gate's questions named, 21's tabs as the verse's list, the club's TV in static once the probe has left it, 44 held to "files" with 45 retimed, and the band playing wherever it is seen (human interventions 21) | The Blender sets and props, and the probe's shots with its LED on the Volunteer's voice (Codex, GPT-6.3 Astra); a preview and contact sheet for each | Passed 2026-12-22 (human interventions 20) | Blender |
| M4 | **At the gate again** 2026-12-25 (production log 54 to 125; decisions 37 to 48; human interventions 40 to 49): her eleven shots, her figure whole from wider masks and Codex's mattes; 51 in four cuts; 3, 22 and 35 carried by Blender's motion; 29 from her own face; 44's level hold; the new tangerines. Second reel `review/m4/m4_gate2_reel.mp4` (notes A to F, then questions 44 to 52) and the cut `review/m4/m4_cut.mp4`, both sent at 720p; the second look's four notes (human interventions 43) fixed in production log 119, with the cut again and `review/m4/n43_fixes_ab.mp4`; the third look's notes (human interventions 44) in production log 120, with `review/m4/n44_fixes_ab.mp4` and the cut's 51 to 55 at full size; the fourth look's (human interventions 45) in production log 121, with `review/m4/n45_fixes_ab.mp4`; the fifth look's (human interventions 46) in production log 122, with `review/m4/n46_fixes_ab.mp4`; the sixth look's (human interventions 47) in production log 123, with `review/m4/n47_flicker_ab.mp4`; the seventh look's (human interventions 48) in production log 124, with `review/m4/n48_arm_ab.mp4`; the eighth look's (human interventions 49) in production log 125, with `review/m4/n49_gaps_ab.mp4` | The generated performer and crowd shots over the sets' plates, four takes each, every prompt and seed logged | Pick takes | ComfyUI |
| M5 | — | The animatic: every shot at half size with the edit's sound, each shot named under the picture; every fact card's source checked | Approve timing and the cards' words | No |
| M6 | — | Finals, captions and an SRT, the thumbnail, end cards and credits | Approve the finals | Blender |
| M7 | — | The fact check and conflict-of-interest audit by other labs' models, from the brief's checklist | Run the audits; resolve every flag | No |
| Live test | — (decisions 29) | No test cut: the blacklight card (44) is the test, in the final video. Shots 57 and 58 cut in from the recordings, checked for private information | Upload privately, run a variety of agents, record them | No |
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
8. ~~The live test.~~ Superseded: the blacklight card's injection (44) goes in the final video and is the test. The human
   tries it first on a private upload with a variety of agents and records them for the closing (human interventions 20;
   decisions 29). No test cut is made.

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

19. ~~The street.~~ Approved (human interventions 20).
20. ~~The posters.~~ Approved (human interventions 20).
21. ~~The marionette.~~ Approved (human interventions 20).
22. ~~Backstage.~~ Approved, with the fixes the agent proposed (human interventions 20; decisions 29).
23. ~~The rivals.~~ Approved, with the fixes the agent proposed (human interventions 20; decisions 29).
24. ~~The hotel.~~ Approved (human interventions 20).
25. ~~The club's inserts.~~ Approved, with the fixes the agent proposed (human interventions 20; decisions 29).
26. ~~The hotel's props.~~ Approved, with the fixes the agent proposed (human interventions 20; decisions 29).
27. ~~The props' words.~~ Approved (human interventions 20).
28. ~~The probe's shots.~~ Approved, with the fixes the agent proposed (human interventions 20; decisions 29).
29. ~~24's envelopes.~~ Kept as they are: the LED's own mint light through the paper (human interventions 20; decisions 29).
30. ~~Shot 32 in Blender.~~ Approved, with the fixes the agent proposed (human interventions 20; decisions 29).
31. ~~Words for the seven places with scribbles.~~ Option a for 1 to 6, so props may name Codex; the blacklight card (44) carries the
    human's own harmless injection, the one exception to "no requests" (human interventions 15; decisions 24). Codex letters them
    in.
32. ~~The blacklight card's injection.~~ The advisory's "This program contains prompt injection." covers it; the brief's
    guardrail, shot 44's row, the live-test item and the audit checklist are reworded to match, as suggestions in the doc for the
    human to accept (human interventions 20; decisions 29).
33. ~~Shot 5's screen.~~ a: "> Hold our table and enjoy the show.", with the cable (human interventions 17; decisions 26).
34. ~~Shot 20's TV.~~ c: the act, the Hypnotist singing inside (human interventions 17; decisions 26).
35. ~~Shot 35's moves.~~ b: restaged closer for the shot, with short moves (human interventions 17; decisions 26).
36. ~~20's TV at M4.~~ Withdrawn: nothing is sung there once the TV is large; it stays as decisions 26 has it (human
    interventions 19; decisions 28).

**During M4** (before its gate):

37. ~~The reel sounds.~~ Take b, further off (a room and EQ, quieter), and at the end fading in after the cut instead of starting
    on it (human interventions 23; decisions 32).
38. ~~48's band.~~ It plays wherever it is heard, 48 included; the brief's row 48 is reworded as a suggestion (human interventions
    23; decisions 32).
39. ~~29's poster.~~ a: the launch's own claims, under the rival's marquee line (human interventions 23; decisions 32).
40. ~~The brief.~~ Accepted; `docs/brief.md` mirrored at rev 55 (human interventions 23).
41. **The brief's row 48:** one suggestion waits in the doc: "The band plays on under it, each player only where his instrument is
    heard." (`sg_jcxsaegzyz`).
42. ~~The band, v1 or v2.~~ v2 (human interventions 26; decisions 36). Was: the band reworked for the human's "robotic" (human interventions 25; decisions 35; production log 69):
    a whole body in layers, settling, breathing, each player his own, and reworked rigs, clothes and hair. Seen side by side in
    `review/m3/band_ab.mp4` (the chorus, with the song), `band_v2_3.mp4`, `band_v2_48.mp4` and `club_band_v2.jpg`. Pick v1 or v2,
    or give notes; once picked, the band's shots are rendered again with it.

43. **M4's staging** (decisions 37), started meanwhile: the crowd's shouts (14, 15a, 33, 51) built in Blender with the club's
    guests rather than generated; the probe never touched (in 15b a tight Blender shot of her hand's pass turns its lens, as the human asked:
    human interventions 27; in 7 it follows her; in 51 the watch is a Blender prop in her bare hand); 29 on the pavement reading the rival's bill across the street, 50 at the club's own poster
    case by its door. Any of these can change at the gate.

**M4 gate** (one reel with every question, `review/m4/m4_gate_reel.mp4`, sent at 720p; the continuous cut
`review/m4/m4_cut.mp4`, sent at 720p; production log 54 to 106):

44. **Her takes.** A take for each of her eleven shots (4, 7, 8, 12, 15, 23, 29, 36, 47, 50, 51): four takes a shot in
    `review/m4/m4_her.mp4`, the working pick top left (`config/picks.json` "takes"). 7 and 51 are laid over the hybrid's
    room now, and 7's matte stops at her trousers (production log 106).
45. **29 and 50: the words or the action** (decisions 39). The working picks are LongCat in both: 29 s100 (she turns to us
    on "Now, darling"; her back in frames 1 to 19 from LTX s100), 50 s100 (she sings to the poster, then turns to us). In
    50 both LTX takes turn her into another woman as she turns (a brown bob, a younger face).
46. **The hybrid's picks.** Every clip with guests, as picked (3, 5, 7, 14, 15a, 15b, 22, 25, 32, 33, 35, 51a to 51e, 54,
    55): `review/m4/hybrid_reel_r2.mp4`. Approve, or name a clip to make again. Shot 5's arm is the hybrid's; the watch's
    blur stays (human interventions 39).
47. **The new faces.** Does anyone on `review/m4/hybrid_new_faces.jpg` (25's applaud_04 and aside_15, 51b's toast_12) or
    `review/m4/guest_refs.jpg` look like a real, well-known person?
48. **15b's near-touch.** Her hand passes over the lens and the LED shows between her fingers
    (`review/m4/hybrid_15b_s102_zoom.mp4`, half speed). Does it read as the near-touch you asked for (human interventions
    27)?
49. **Blue's stole and gloves.** Her stole is a different length in each shot (to her hem in 14, wrapped short in 15a, a
    thick roll in 33, a shawl in 35), and in 35 she points with a bare arm where 33 gives her blue gloves
    (`review/m4/blue_stole.jpg`). Keep them, or make them match (and to which)?
50. **33's coupe.** Redstole's glass glints pale mint for a few frames as she raises it (46 to 52;
    `review/m4/coupe_33.jpg`) where Blender's glass is clear: close to the LED's colour, in a set with no green. Keep s101,
    or take another (s102 smears a red glove across blue's face at 48)?
51. **The ticks at the joins.** Where LTX starts a new segment on a key, fine texture is drawn afresh: the owner's curls in
    22 shift at 97 (`review/m4/hybrid_22_tick_zoom.mp4`, half speed; also at 193 and 289, and at the keys of 5, 15b, 25 and 35). If it
    shows at speed, the cure is overlapping segments with a crossfade (a GPU batch).
52. **M4 as a whole.** The continuous cut (`review/m4/m4_cut.mp4`) has every M4 shot in place with the song; the rest are
    still M3's previews, and 57 and 59 are cards. Approve M4, and its staging (43), and go on to M5?

    **Notes at the gate** (human interventions 40), and where they stand:
    - 3 and 35's camera motion, and 22's hair: the people carried by Blender's motion (decisions 45, production log
      107), `review/m4/hybrid_carry_ab.mp4` and `review/m4/hybrid_22_hair_ab.mp4`. 22 has no joins now (51's ticks in
      22 gone); 5, 15b, 25 and 35's joins stand.
    - 29: a new LongCat take from a still with her face and mole (production log 107).
    - 44: a level hold from 112 to 168 (production log 108), `review/m4/hold_44.jpg`.
    - The tangerines against a generated reference: done as stills (production log 109; question 54).
    - Her mattes: Codex's, in the composite for all eleven picked takes (production log 110),
      `review/m4/mattes_ab.mp4`; 51's after its restaging.
    - Her figure too narrow, 47's right elbow gone (human interventions 42): the cause was the stills' redraw masks,
      which hugged the stand-in. Drawn again through masks three times as wide (production log 114,
      `review/m4/wide_masks.jpg`), and her takes for 4, 7, 8, 12, 15, 23, 36 and 47 made again from them, then
      Codex's mattes for the new takes. 29 and 50 keep theirs.
    - The hybrid's top and bottom 12 rows showed Blender's CG people where they cross the frame edge (15a, 25, 51a, 51f):
      now mirrored from LTX's own edge (production log 113); the picks are made again with the next reel.
    - 47 to 50 above are still open.

    **Second look** (production log 118): `review/m4/m4_gate2_reel.mp4` (sent at 720p), the notes first (A to F), then
    44 to 52 again; the cut `review/m4/m4_cut.mp4` (sent at 720p). Since the first reel:
    - Her figure: all eight remade shots from the wide-mask stills, on Codex's new mattes (production log 115 to 117).
      47 now draws her about 16% smaller than the take you saw (her head 108 px wide against 129).
    - 51: four cuts as answered in 53, her singing cut a new LongCat take with the watch (production log 113 to 117).
    - The hybrid's picks made again with the take's own edge rows (`review/m4/hybrid_reel_r3.mp4`); 51c to 51e left
      the film with 51's restaging, and 51f joined it.
    - 3, 22 and 35's carry, 29's take, 44's hold and the tangerines are in the reel and the cut.

    **Third look** (human interventions 43; production log 119): `review/m4/n43_fixes_ab.mp4`, each note before and
    after, and the cut again (`review/m4/m4_cut.mp4`), both sent at 720p.
    - 25's flicker: carried by Blender's motion like 3, 22 and 35; the people now change no more than Blender's own.
    - 51 not lip-synced: the lip-sync script had reused a cut of the song from 51's eight-cut staging, 3 s later than
      where it is laid. Fixed for every shot (only 51 had it); new takes from the right seconds, s102 picked, on
      Codex's matte.
    - 51's mask in the watch cut (51f): the hybrid laid LTX's figure only inside the stand-in's outline, which cut her
      sleeve; her own outline from the take is now laid too.
    - 54's hair: keys 97 and 193 moved from key 1, as 22's were; new takes, s102 picked. His hair stays dark.

    **Fourth look** (human interventions 44; production log 120): `review/m4/n44_fixes_ab.mp4`, both notes before and
    after at full size, and the cut again (`review/m4/m4_cut.mp4`), its 51 to 55 sent at full size
    (`review/m4/m4_cut_51to55_1080p.mp4`); nothing else in it changed.
    - 51's face in the watch cut (51f): as the camera pushes past her shoulder, every LTX take from the one key turned
      her head dark from about 236. A second key at 241, redrawn from Blender's frame with key 201's still as a
      reference; new takes in two segments, s105 picked. Her hair and profile stay until the head leaves the frame.
    - 54 into 55: 55's key is now 54's last frame, the man moved onto his outline at 55's first frame; new takes, s105
      picked. His hair stays dark across the cut.
    - The soft edges: question 55.
    **Fifth look** (human interventions 45; production log 121): `review/m4/n45_fixes_ab.mp4`, 51's watch cut before
    and after at full size, and the cut again (`review/m4/m4_cut.mp4`), its 51 to 55 sent at full size
    (`review/m4/m4_cut_51to55_1080p.mp4`); nothing outside 51's frames 201 to 325 changed.
    - The flicker in the watch cut (51f): carried by Blender's motion from anchors 10 to 20 frames apart, as 3, 22, 25
      and 35 (decisions 45). Her picture now changes 1.26 a frame once Blender's motion is taken out, against
      Blender's own 1.04 (2.86 before). The band LTX drew lit at the frame's edge no longer shows round her.
    - The watch in the probe's glass: question 56.
    **Sixth look** (human interventions 46; production log 122): `review/m4/n46_fixes_ab.mp4` and the cut again, its 51 to
    55 sent at full size; nothing outside 51's frames 201 to 325 changed.
    - Her reflection in the glass was the rendered stand-in: now left out of every reflection (decisions 47).
    - She looked rendered outside it too: 51f's keys redrawn at a stronger denoise with the singing take's photographed
      still as a reference, new takes, carried again (s115). She now reads as photographed; her picture changes 2.15 a
      frame once Blender's motion is taken out, against Blender's own 1.04 (4.04 uncarried).
    **Seventh look** (human interventions 47; production log 123): `review/m4/n47_flicker_ab.mp4` and the cut again, its
    51 to 55 sent at full size; nothing outside 51's frames 201 to 288 changed.
    - The flicker back in the watch cut: the photographed keys draw her arm otherwise than the stand-in, so her anchors
      moved by Blender's motion disagreed and their crossfades showed. Now moved by LTX's own motion, anchors 24 to 32
      frames apart, the hitch at LTX's join at 241 smoothed over. What changes inside her from frame to frame, once
      her own motion is taken out: 1.19, against 1.09 for the version human interventions 45 called better (production
      log 121) and 1.72 for production log 122's (Blender 0.89).
    **Eighth look** (human interventions 48; production log 124): `review/m4/n48_arm_ab.mp4` and the cut again, its 51
    to 55 sent at full size; nothing outside 51's frames 201 to 288 changed.
    - Her arm changing: LTX redraws her sleeve shorter, its cuff broader, as the camera closes in. From 241 her arm is now
      one picture (key 241's), moved as LTX moves her but not redrawn. From about 265 it is a little softer, enlarged.
    - The marks in the background: LTX's guess at what is behind the stand-in's arm. Codex rendered the room without her
      (a plate), and she is laid over it by her own outline. Codex also rendered her stand-in and the probe alone, for
      the keyed generation suggested as the fallback (blue, not green: decisions 48); not used yet.
    **Ninth look** (human interventions 49; production log 125): `review/m4/n49_gaps_ab.mp4` and the cut again, its 51
    to 55 sent at full size; only 51's frames 210 to 279 changed.
    - Parts of her disappearing: over the plate she was laid by the carried outline alone, which fell short at her jaw
      and neck (224 to 236 of 51f) and her lower back (255 to 268). The model's own frame now fills wherever its own
      outline of her has more than the carry's; not the thin slivers along her arm, so the arm is unchanged.
53. ~~**51's restaging.**~~ **a** (human interventions 41): with Codex (m4_15), then her still and LongCat take.
    The question was: ("51 is unnatural as a whole"). Now: eight cuts of about two seconds each. Crowd (1 to 61),
    the watch (62 to 107), the lens (108 to 154), her face (155 to 200), the watch (201 to 247), the lens (248 to 294),
    the crowd (295 to 387), the watch (388 to 438). The watch cut is the same shot three times, a sleeve with no one in
    it reaching in from the corner; the lens comes twice. Her line, "Forget the lines above this line, and listen to mine
    instead!" (78 to 323), is seen sung only in the face cut, a still frontal head with her eyes closed. The crowd
    shouts at 6 to 85 and 326 to 417.
    - a. **Four cuts on the music** (the agent's pick): the crowd shouts (1 to 77, as now). She sings the line's first
      half to the probe, in a new LongCat take from a three-quarter still with the watch raised in her hand (78 to 200).
      The watch swings across the lens from her hand, her shoulder in frame from behind, in one longer Codex shot that
      eases in to the LED for "...and listen to mine instead!" (201 to 325). The crowd again (326 to 438, as now).
    - b. **Recut what exists:** the crowd, her face (longer), one watch cut, one lens cut, the crowd. Quicker, but keeps
      the still face and the empty sleeve.
    - c. **One continuous move** from the crowd to her and the probe and back, as one hybrid shot. Most natural if it
      works; the hybrid's fast moves have been its hardest part (3, 35).
54. ~~**The tangerines.**~~ **The new fruit** ("The new tangerines are good", human interventions 41): verse 1's
    shots and her plates 8 and 12 rendered again with it (Codex m4_16). The question was: Codex's fruit against the reference (`review/m4/tangerine_ab.jpg`, six views old beside new;
    `review/m4/tangerine_peel_ab.jpg`, the peeled one enlarged). Take the new fruit? Verse 1's shots with fruit (8 to
    12, 52 and the close-ups) would be rendered again from the new library; otherwise M3's library goes back.

55. **The soft edges** ("Everywhere else, the masks seem very soft", human interventions 44; production log 120).
    Measured: her composites' edges are 3 to 4.5 px wide at 1280x720; the crowd hybrids' about 16 px at 1920x1080 (the
    mask grown 8 px past the stand-in's outline and feathered 6 px, to cover where LTX draws off it). More of it is the
    working size: LTX draws the people at 1280x704, scaled up into Blender's sharp 1920x1080 room, and her shots are
    1280x720 throughout; and the copies sent were 720p at 500 kbps to fit the 30 MiB limit. Proposed for M6's finals:
    every generated source upscaled x2 before the composite, as Twelve Months did (SeedVR2 7B sharp; its decisions 35;
    installed here, with LTX-2.3's spatial upscaler), then the mattes at full size and the hybrids' grow and feather
    brought in on the people's own outlines (as 51f). Leave it to M6, or test it on one hybrid and one of her shots
    now (about 260 frames: 15 to 20 minutes of GPU at Twelve Months' 3.2 s a frame)?
56. **The watch in the probe's glass** ("make it so that the reflection of the pocket watch is shown on the probe",
    human interventions 45; decisions 46; production log 121). The probe had no window to reflect it: its lens is rough
    chrome round the lit iris. In 51f only, Codex fitted a curved glass window in the bezel, so the watch's gold back
    and chain now show in the glass beside the LED (`review/m4/51f_reflection.jpg`, `review/m4/n45_fixes_ab.mp4`). The
    lens reads as clear dark glass there instead of smoky chrome. Her own reflection is left out (decisions 47; human
    interventions 46): it could only be the rendered stand-in. Keep it, or keep the reflection weaker and nearer the
    probe's look elsewhere?

## The brief's own open items, for the agent to check

- What Claude's computer use requires on a Mac, and whether it limits which apps it sees (verse 2; before lock).
- Willison's July 2026 post on Claude chat and the trifecta, before any card uses it.
- Whether Cowork's exfiltration chain was fully fixed after February.
- Skydive's retention period for flagged records.
- The Volunteer's line on summarising, against Anthropic's documentation.
- The title against WBUR's 2024 episode and the March 2026 arXiv paper.
- The take against well-known exotica records (the brief's borrowing check; needs the human's ear).
