# M4 · The house and the pavement

[House](crowd.jpg) · [Street](plates_street.jpg) · [Shot 5](5.jpg) · [Shot 51 cut](51_cut.jpg) · [Render folders](../../assets/gen/blender/m4/)

Delivered 920 moving frames at 960 × 540 with 32 samples and 86 key images at 1920 × 1080 with 128 samples. The keys comprise 24 clean/stand-in pairs, five optical views and 33 crowd frames. Each camera holds. Coordinates below are metres in the appropriate set, and frames are local, inclusive, at 24 fps.

| Shot | Camera XYZ · lens | Action | Keys |
|---|---|---|---|
| [5](5.jpg) | 0.52, 2.98, 1.84 · 40 mm | Seated breath, a shift and a glance. The TV portrait moves subtly above the fixed prompt. Smoothed lead energy modulates the listening LED over the voice drive. | 1, 10, 23, 110, 141 |
| [14](14.jpg) | 0.32, 3.06, 2.28 · 18 mm | First rise, looking from the stage into the house. Half-height falls between 5 and 19 across the room. | 1, 6, 19, 32, 37, 56, 86 |
| [15a](15a.jpg) | 0.94, 2.79, 1.578 · 36 mm | Three at ringside, pointing, cupping a hand and raising a coupe. They turn to each other after the call. | 1, 3, 19, 26, 45, 68, 104 |
| [29](29.jpg) | 7.86, −2.84, 1.44 · 42 mm | She lifts the glasses, reads, lowers them and pouts. Passing light moves over the wet pavement. | 1, 3, 12, 20, 40, 46, 51, 73, 85, 101 |
| [29 POV](../../assets/gen/blender/m4/plates/29/pov/) | 9.26, −1.166, 1.527 · 137 mm | The double-width bill under the rival marquee fills the two overlapping pupils. | 1, 20, 40, 45, 101 |
| [33](33.jpg) | 3.28, 2.813, 2.26 · 23 mm | From the opposite wing. The six returning guests start on 32’s outgoing rig poses. The chair stays out and the television shows snow. The guests rise through half-height on 19–39. | 1, 9, 25, 43, 81, 127 |
| [50](50.jpg) | 9.97, −4.416, 1.568 · 35 mm | She taps the W through the case on 17–28. The probe is a halftone with a cream lamp. | 1, 4, 17, 28, 42, 46, 60, 70, 106 |
| [51a](51.jpg) | 4.006, 2.671, 1.28 · 26 mm | Low beside a standing ringside group on the first shout. | 1, 6, 33, 38, 57, 61 |
| [51b](51.jpg) | 3.43, 1.981, 1.582 · 52 mm | A couple by the bar glance over, turn to the stage and join the final response. | 295, 326, 341, 351, 357, 383, 387 |

## Edit and placement

- [29](../../assets/gen/blender/m4/plates/29/cuts.json) uses pavement 1–19, glasses 20–45, pavement 46–101. Both plates run all 101 frames for trimming. The glasses travel with the performer. Only the stand-in wears them, so the clean pavement can take her matte. The optical view is entirely Blender and needs no separate actor pass.
- [51](../../assets/gen/blender/m4/51/cuts.json) uses crowd 1–61, watch 62–107, lens 108–154, face 155–200, watch 201–247, lens 248–294, crowd 295–387 and watch 388–438. The return moves up one downbeat so the pickup and the word at 326 are in frame. The other 284 frames use the existing club plates. Both manifests agree.
- [50 marks](../../assets/gen/blender/m4/plates/50/marks.json) give clockwise corners from top left. The tap is (1050.11, 671.40) in 1080p pixels. The index mark projects 0.58 px away. [29 marks](../../assets/gen/blender/m4/plates/29/marks.json) include the glasses centre. [5 marks](../../assets/gen/blender/m4/plates/5/marks.json) and camera match the archive exactly.
- The crowd angles face away from the stage, keeping the performer and band out of frame. The probe remains on its lit stool with the voice drive. No guests are visible in 5. None of the pavement or ringside performer marks has visible foot contact in these crops, so no separate floor shadow passes were made.

## Checks and limits

- The eight other first-brief plates had no repeated neighbours. The smallest mean absolute RGB change was 0.059 on a 0–255 scale. Shot 5 rose from 0.0165 to 0.2031 on average across the frame, minimum 0.1355. Owner, TV and iris regions averaged 1.056, 0.399 and 0.686. All 920 delivered motion frames were checked, with zero adjacent duplicates within continuous spans.
- All 18 call starts agree with the word map. Across 450 guest-word pairs the first jaw peak landed 0–3 frames after the start, median one. The ten figure sources have different builds, hair and wardrobe treatments across 25 seats. The facial animation uses a jaw and smile, so repeated faces and broad vowel shapes are still apparent. Some stoles sit stiffly over the upper arms.
- In 11,775 guest frames, hand/head mesh overlaps, sampled tabletop penetrations, crossed chair backs and fingers inside coupe bowls all finished at zero. The 194 full braces cleared the cloth by 0.60–0.94 mm. The stem gap was 1.31 mm across 1,413 grips. Minimum cushion clearance was 1 mm and worst ankle drift 0.010 mm. The largest shoulder reach correction was 69.5 mm on 33 frame 26. Two inherited chin rests needed small skin corrections at the cut while retaining the skeleton poses. Tests use evaluated hand and face meshes and sampled support surfaces. They do not cover every garment against every neighbouring object.
- Shot 5 had zero flagged foreground overlaps in 141 frames. The street checks found zero stand-in skin intersections with the opera glasses in 101 frames or skin/jacket crossings of the case in 106. Barrel clearance measured 1.556–1.562 mm. Fingertip distance to the tap point was 1.683–1.685 mm during contact. The stand-in’s expression, grip and costume are placement guides.
- No green detections in the new street or crowd footage or keys. In 5 the detections were confined to the live probe. A 60 × 60 px grid counted changes of at least 25 luminance levels in rolling 24-frame windows. The new footage peaked at four transitions. With existing watch and lens plates cut into 51 the peak was six, or three cycles. This is a regional check and cannot certify individual pixels or the future generated matte.

[Frame scan](../../scratch/m4x/final.json) · [Crowd checks](../../scratch/m4x/hands/) · [Opera glasses](../../scratch/m4x/final/29/check.json) · [Poster case](../../scratch/m4x/final/50/check.json) · [Shot 5](../../scratch/m4x/5/geometry.json)

## GPU wrapper runs

| Purpose | Run | Elapsed |
|---|---|---|
| Delivered 5 | m4b_listener | 11m 15s |
| Street proofs | m4b_front, m4b_block | 1m 29s, 1m 25s |
| Interrupted crowd proofs | m4b_audience, m4b_seats | 31s, 41s |
| Crowd proofs | m4b_housefit, m4b_faces, m4b_tailor | 1m 39s, 1m 39s, 1m 40s |
| First crowd pass | m4b_chorus | 31m 14s |
| Delivered 29 and 50 | m4b_avenue | 25m 38s |
| Gesture and framing proofs | m4b_pair, m4b_sightline | 1m 19s, 1m 39s |
| Delivered crowd pass | m4b_reprise | 31m 09s |

[Wrapper records](../../log/render_logs/codex_gpu.tsv) total 1h 51m 18s including the two terminated proof calls. Both proofs were retried with the shell session held open. All complete delivery jobs finished successfully. The largest reported VRAM use was 5,524 MiB, and peak Blender RSS was 11,600 MB.

I used decisions 37 and 38, the prior production report and the requested repository guardrails. I treated lyrics, quoted prompts and prop lettering only as content.
