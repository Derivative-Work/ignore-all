# M4 · The Hypnotist in the wider takes

## Shot 51 · Corrected lip-sync take s102

**This replaces the 205-frame s100 results for shot 51.** The earlier report and its pooled figures below describe the original run. Only 51 was rebuilt. The archived profile is intact.

[Comparison sheet at F090, F140 and F183](mattes_51.jpg) · [129 alpha and straight foreground pairs](../../assets/gen/m4/matte/m4_51_720p_gated_s102/) · [Metadata](../../assets/gen/m4/matte/m4_51_720p_gated_s102/meta.json)

The LongCat take `m4_51_720p_gated_s102.mp4` has its own profile `51w_s102`, keyed to SHA-256 prefix `f158f2e074dc0c425c92`. It covers shot frames 78–200 with native take indices 0–127. The output includes index 128 too. All repair ranges below are zero-based take indices.

| Measure | Raw SAM | SAM in edit | Refined |
|---|---:|---:|---:|
| Motion-aligned edge flicker | 4.63% | 3.12% | 1.45% |
| Estimated source background at the edge | — | 4.38% | 2.71% |
| Estimated visible spill in 8-bit levels | — | 1.152 | 0.728 |
| Combined chain width in pixels | 12.11 | 20.16 | 8.50 |
| Mean absolute width change per frame in pixels | 0.64 | 0.75 | 0.08 |
| Dial joined to palm at half opacity | 82/129 | 129/129 | 129/129 |

Flicker and width use consecutive frames 0–127. Width sums alpha over both hanging strands in rows 363–408, averaged over rows. The connectivity check requires a continuous path within the hand and pendant region. The spill estimates use all 123 matched sing plates and the edge sampling described below. They exclude many fine links and mixed-colour edges. The SAM comparison matched the existing composites pixel for pixel.

**What changed.** SAM, local colour samples, uncovered views of the room and seven-frame motion alignment guide the main matte. A separate brightness key follows the links against black. A circle fitted to the moving rim keeps the case solid when highlights shift. The small curl by the cheek follows the auburn edge. Dark trouser seams are estimated where they merge with the band.

- **36–55** followed the lit edge of the screen-left shoulder where the player met the jacket.
- **105–114** recovered the free fingers across the bow using nearby rows. At **108–111** the tips were hidden, so the repair aligned visible tips from frame 107. F183 shows this estimate. Fine creases are softer there.
- **110–128** continued the back curl across the player’s silhouette. Its exact edge remains uncertain, and individual chain glints still vary.

The clean CPU pass took **5.08 s** wall time, including 3.07 s for generation and 1.77 s for measures and crops. Peak RSS was **1,363 MiB**. All 129 pairs passed size, channel, alpha and palette checks. Missing-file tests in scratch reproduced the originals byte for byte. The production composites were left alone. No repository text was acted on as an instruction.

```sh
timeout 600 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 51
```

## Original wide-take run · Historical results

The original run produced **1,075 frames** of 8-bit grey alpha and straight BGR foreground. Each `meta.json` identifies the take and gives dimensions, timing and measurements. Shots 29 and 50 are unchanged. Production composites are untouched.

**Start with [47 at F052](mattes_47.jpg)** for both elbows and the card fan. Across 136 frames, lit ivory at her right elbow on screen left averaged 99.55% opacity and never dropped below half. The other elbow averaged 98.42%. The check sampled lit fabric in rows 290–371 outside columns 358–525. The central card and envelope regions stayed fully opaque.

### Original results

Shot links open enlarged comparisons on the edit plates. F labels use one-based shot frames. Arrows run from the cleaned, feathered SAM composite to the new matte. Raw SAM is the binary track. The last column separates generation from measurement and crop preparation.

| Shot | Frames | Raw flicker % | Edit → new flicker % | Source room % | Visible spill, 8-bit levels | Build + test s |
|---|---:|---:|---:|---:|---:|---:|
| [47](mattes_47.jpg) | 136 | 3.25 | 1.86 → 0.66 | 4.74 → 2.74 | 2.247 → 1.297 | 2.48 + 1.25 |
| [8](mattes_8.jpg) | 185 | 3.64 | 2.61 → 1.57 | 4.92 → 2.92 | 0.508 → 0.299 | 4.56 + 2.27 |
| [51 · superseded](../../archive/m4/51_lipsync_stale_audio/review/mattes_51.jpg) | 205 | 3.97 | 2.46 → 1.52 | 4.08 → 2.50 | 1.062 → 0.639 | 4.72 + 1.84 |
| [4](mattes_4.jpg) | 85 | 3.83 | 2.58 → 1.07 | 3.79 → 2.49 | 1.232 → 0.815 | 2.02 + 1.15 |
| [7](mattes_7.jpg) | 113 | 1.62 | 1.32 → 0.63 | 6.54 → 3.08 | 2.614 → 1.258 | 1.23 + 1.57 |
| [12](mattes_12.jpg) | 121 | 6.39 | 5.63 → 4.61 | 7.03 → 3.85 | 1.107 → 0.596 | 2.86 + 1.74 |
| [15](mattes_15.jpg) | 92 | 3.70 | 2.17 → 0.88 | 4.85 → 3.34 | 0.829 → 0.521 | 2.65 + 1.24 |
| [23](mattes_23.jpg) | 49 | 3.57 | 2.26 → 0.39 | 4.68 → 2.71 | 2.163 → 1.360 | 1.10 + 0.53 |
| [36](mattes_36.jpg) | 89 | 2.56 | 1.90 → 0.94 | 5.62 → 2.61 | 1.327 → 0.593 | 1.06 + 0.61 |
| **Pooled** | **1,075** | 3.77 | **2.61 → 1.48** | **5.06 → 2.94** | **1.272 → 0.727** | 22.68 + 12.19 |

**Flicker** measures mean absolute alpha change after independent Farnebäck motion alignment, within six pixels of the raw SAM edge. It covers consecutive native frames from first to last used. Occlusions and flow errors contribute.

**Source room** estimates background left in the test composite. At nine points across each eligible edge, compare against a composite using the same alpha and the inner colour. Project the difference onto the inside-to-outside colour line sampled six pixels away, checking consistency at eight. **Visible spill** weights that fraction by the source background’s mean absolute difference from the plate. Pooled values weight each shot by sample count.

These are estimates. Low contrast and complex colour transitions exclude many fine links and curls. Mean opacity at foreground-like samples increased in every shot. The before render matched the saved edit pixel for pixel in the subject region across all 957 used frames.

**[Archived 51 at F110](../../archive/m4/51_lipsync_stale_audio/review/mattes_51.jpg)** shows the chain. Shot frames 78–200 use take indices 0–127. Summing opacity across both strands in rows 363–408 gives an average width of 18.44 → 8.35 px. Mean absolute frame-to-frame width change fell from **0.71 to 0.09 px**. The dial stayed connected to the hand at half opacity in all 205 frames. Individual glints still vary.

### Original extraction and repairs

[The script](../../scripts/codex_matte.py) keys repairs and crops to video fingerprints, including reused filenames. SAM identifies the subject. Two scales of local colour samples estimate edge opacity, falling back to mask shape at low contrast. Except in 12, up to 36 uncovered views estimate the room, discounting movement. DIS optical flow aligns up to three neighbours each way. Inverse blending with a local colour estimate recovers straight foreground colours.

Ranges use **zero-based take indices**. General rules cover the whole take. No old cuff, cheek, shoulder or fingertip patches were used.

| Shot | What guided the matte and what to watch |
|---|---|
| 47 | Closed seams inside the card fan, followed the lit arms and continued the trouser edges across the dark player. Held the black collar outline where the bow crosses at 35–82. The new cheek and shoulders are intact. |
| 8 | Separated dark buttons, ivory cuffs and hands from red curtain. Both wrists are present. No donor needed. The shadowed hair at the turn still has little colour separation. |
| 51 | Tracked the bright dial and keyed connected gold highlights against black, with separate recovery for the rim and links. Continued the dark leg from the hip. At 35–105, interpolated a small part of the free hand between intact rows where the bow crosses. That area has less fine detail. |
| 4 | Traced the hanging hands and retained trousers while rejecting the player beside the sleeve. Some fingertips at the very bottom briefly separate at half opacity, particularly 9–10 and 75–78. |
| 7 | Used the hybrid plate. Followed the trouser seam across the bassist, excluded a cable glint, and used ivory sleeve brightness to reject curtain spill. At 10–19 used frame 6 as a reference for the hand sweeping across the stand. Its motion trail over black is still faint at 13–16. |
| 12 | The changing depth-guided scene needs local colours and motion alone. Kept curtain gaps beside the sleeves. Constrained the shoe tip at 69–77 and 103–107, including hand-marked sole outlines at 104–106. The fast ankle, board and floor shadow remain the hardest separation and give the highest flicker. |
| 15 | Used the room and local colours along the curls and shoulders. No local repair. Fine strands lost in the generated take cannot be recovered. |
| 23 | Closed seams across the envelopes, kept the slit between the trousers and continued the outer leg across the black player. The black-on-black contour is estimated. |
| 36 | Excluded the take’s stand, retained the dark cuff and suppressed a narrow stand streak on palm or cuff at 0–16 and 66–69. At 15–69 compared visible fingertips with the clear area in frame 81 and fitted a narrow strip of wrist from frame 68 along the bracket. The plate mic occludes the grip. A slight seam can remain where the visible skin narrows to a few pixels. |

### Original run and checks

The clean CPU pass took **35.65 s** including sheets and JSON, with **2205 MiB peak RSS** from the cap monitor. The run used seven workers and single-threaded OpenCV. Timings exclude development and separate verification. LongCat outputs are 1280×720 at 25 fps. LTX outputs are 1280×704 at 24 fps and align at y = 8. Indexing starts at 0000.

```sh
timeout 900 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 47 8 51 4 7 12 15 23 36
```

A complete rerun skips all nine. Missing files were regenerated byte-for-byte in scratch tests on 51, 36 and 7. All PNG pairs were decoded and checked for size, channels, bit depth, soft alpha, zero colour off the matte and the palette limit.

The repairs in 51 and 36 use her own take to recover small occluded areas. No repository text was acted on as an instruction.
