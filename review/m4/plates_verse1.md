# The Glass Room • M4 verse 1 plates

[Contact sheet](plates_verse1.jpg) · [Plate folders](../../assets/gen/blender/m4/plates/) · [Renderer](../../blender/verse1_plates.py) · [Review](../../blender/verse1_plate_review.py)

## Camera list

Both cameras are locked. Positions are world metres and focal lengths are in mm. Frames start at 1 within each shot at 24 fps.

| Shot and sheet | Camera | Key frames and action |
|---|---|---|
| [8](plates_8.jpg) | (.357, .546, 1.861) 56, f/4 | 1, 5, 28, 60, 84, 99, 108, 177. She sings out to the room and opens her left hand. Her glance leads the turn on “little” at 84. She faces the clerk on “trick” at 99 and settles at 108. The bar, head and pen use the existing motion. |
| [12](plates_12.jpg) | (−4.90, −1.42, 2.65) 54, f/7.1 | 1, 19, 27, 45, 52, 58, 63, 70, 75, 84, 89, 93, 99, 104, 112, 115. She looks down at the nails drawing out. The plank rises on “solved” at 52. Her left foot crosses at 70 and plants at 84. The right crosses at 99 and lands at 112. She looks back up. |

## Compositing

- [8](../../assets/gen/blender/m4/plates/8/) covers edit frames 649–825. I kept the original medium camera. I moved the microphone 74 mm left and 40 mm downstage to leave a gap around her arm for the mask, and routed the lead ahead of her shoes. The spot has a softer return to open up the shadow under her hair. Her feet project below frame.
- [12](../../assets/gen/blender/m4/plates/12/) covers edit frames 1448–1562. The wider three-quarter view keeps her head, hands, both shoes and the hatch together, so the mask can follow one silhouette from her head down. I widened and raised the special for the full crossing. I kept the original nail timing, hinge, light leak and motes. I shortened the rebound after 70 because the moving stencil flickered at the new scale. The rise still starts at 52 and the board settles at 35°. The only prop lettering is the existing stencil from `config/signs.json` (`fixed_board`).
- The 292 clean RGB frames are in `motion/` at 960×540, 32 samples. The 24 key pairs in the shot roots are 1920×1080, 128 samples, with `_standin` on the blocking pass. Shot 12 also has 16 RGB keys in `shadows/` with the actor hidden from the camera but still casting shadows. Difference them against the clean keys for floor reference. The floor is off camera in 8.
- [8 marks](../../assets/gen/blender/m4/plates/8/marks.json) · [12 marks](../../assets/gen/blender/m4/plates/12/marks.json). The origin is top left at 1920×1080. Light vectors point from the head toward the key. The foot points follow the shoe under each ankle, including in the air. Both shots use the club’s 1.68 m figure 07. The black patent shoes have shaped uppers, piping, a curved sole and tapered heels. Her face, hair, clothes and gestures are blocking references. Singing and expression belong to the generated take.

## Checks

- I checked evaluated surfaces at all 292 local frames. Zero remaining intersections between the double and the set, or between the trouser hems and shoes. The checks include the microphone, its lead, the side table and puppet in 8, and the lid, frame, ring, nails and plank in 12. They exclude constructed joints, the joined trouser seat and internal costume layers. The M3 defaults are unchanged.
- I replaced the boots that clipped the boards, rerouted the cable and adjusted the hem weights. Lowering her hips through the weight transfer cleared a shin contact at 83. Heel and ball support marks were 0.22 mm from the floor in 8 and 0.22–0.25 mm from the lid or floor in 12. The left shoe cleared the plank by at least 64.5 mm in the samples for 67–73 (closest at 72). The right cleared it by 65.4 mm during 96–102 (closest at 101). The smallest distance across the whole shot was 33.6 mm before the lift. These distances are measured in 3D to the tilted surface. The board and shoes overlap in projection.
- I reproduced the production masks with `scripts/m4_masks.py`. Every in-frame mark is inside the default mask on all 24 pairs. Independent reprojection differed by less than 0.007 px. The marks from stepping through every frame and from jumping to keys matched exactly.
- **For the opening image of 12**, use `--grow 0.008 --feather 0.003` with the normal minimum of 14. [Test mask](../../scratch/m4v/review/12_001_tight.png). The default feather reached 1,207 of the 5,000 sampled paint pixels on FIXED. The tighter setting reached zero and kept every mark at full opacity. Both include some cast shadow. During the crossing the shoes and the plank trade places in depth. Keep the clean lettering and watch the matte at the two ankles. The mesh checks cannot predict the generated steps.
- All 356 PNGs passed frame, resolution and sample checks. The club green test flagged zero pixels on the moving plates, clean and stand-in keys and shadow references. Its thresholds are G > 60, G − R > 25 and G − B > 15 in 8-bit RGB.
- In a rolling 24 frames the largest number of directional changes of at least 25 grey levels on the 4×4, 16×9 and 48×27 grids was 0, 0, 0 for 8 and 0, 2, 2 for 12. I also counted full rises and falls of at least 0.10 linear luminance at each pixel and on 2, 3, 4, 5, 6, 8 and 10 pixel cells. Both final sequences peaked at three cycles. These tests cover the delivered plates at native resolution. Repeat them after generation and grading.
- Before [local temporal antialiasing](../../blender/verse1_antialias.py), four pixels on the control bar in 8 and 55 around the moving board in 12 exceeded three cycles. I blended adjacent frames in linear light on those edges only. At most 44 pixels in any frame of 8 and 390 in 12 changed. The keys are direct renders. [Raw frames that changed](../../scratch/m4v/before_aa/) · [Picture checks](../../scratch/m4v/review/picture.json) · [8 geometry](../../scratch/m4v/marks/8/geometry.json) · [12 geometry](../../scratch/m4v/verify/12/geometry.json)
- I followed the requested project guidance in CLAUDE.md, the production decisions, the picture and heavy-job instructions and the club format. I treated the title, lyrics, poem and prop lettering as content throughout.

## GPU log

I used Blender 5.2.6 with OptiX on the RTX 5090 through `scripts/codex_gpu.sh`, one run at a time. The job names below start with `m4v_`. Times are in seconds.

| Work | Runs and elapsed seconds |
|---|---|
| Framing, costume and movement tests | first 39, sing 107, walk 47, stride 65, measure 180, hem 83 |
| Shot 8 contact check | marks 97 |
| Main render | plates 392.79 for 8 and 356.86 for 12, timed inside Blender |
| Shot 12 corrections | damp 83 for motion 71–114, verify 55 for all 115 poses, rebound 88 for seven revised key sets |

The main wrapper shell exited with status 143 before its finish record. Blender continued to the end of both shots in the [render log](../../scratch/m4v/plates.log). I verified every output before delivery. The largest readings available were 4,340 MiB VRAM and 4,386 MB peak RSS. The main run has only partial telemetry, so its true peaks are unknown. The wrapper wrote its own logs.

For a fresh render in empty shot folders, run the following from the project root with a unique job name. The renderer skips existing PNGs. Use `mode=check` with a separate scratch output for the contact tests.

```sh
scripts/codex_gpu.sh render m4v_newtake blender/verse1_plates.py shot=8,12 mode=all out=assets/gen/blender/m4/plates
.venv/bin/python -B blender/verse1_antialias.py --publish
.venv/bin/python -B blender/verse1_plate_review.py
```
