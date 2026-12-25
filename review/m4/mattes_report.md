# M4 · The Hypnotist in the wider takes

All **1,075 frames** have 8-bit grey alpha and straight BGR foreground in [assets/gen/m4/matte](../../assets/gen/m4/matte/). Each `meta.json` identifies the take and gives dimensions, timing and measurements. Shots 29 and 50 are unchanged. Production composites are untouched.

**Start with [47 at F052](mattes_47.jpg)** for both elbows and the card fan. Across 136 frames, lit ivory at her right elbow on screen left averaged 99.55% opacity and never dropped below half. The other elbow averaged 98.42%. The check sampled lit fabric in rows 290–371 outside columns 358–525. The central card and envelope regions stayed fully opaque.

## Results

Shot links open enlarged comparisons on the edit plates. F labels use one-based shot frames. Arrows run from the cleaned, feathered SAM composite to the new matte. Raw SAM is the binary track. The last column separates generation from measurement and crop preparation.

| Shot | Frames | Raw flicker % | Edit → new flicker % | Source room % | Visible spill, 8-bit levels | Build + test s |
|---|---:|---:|---:|---:|---:|---:|
| [47](mattes_47.jpg) | 136 | 3.25 | 1.86 → 0.66 | 4.74 → 2.74 | 2.247 → 1.297 | 2.48 + 1.25 |
| [8](mattes_8.jpg) | 185 | 3.64 | 2.61 → 1.57 | 4.92 → 2.92 | 0.508 → 0.299 | 4.56 + 2.27 |
| [51](mattes_51.jpg) | 205 | 3.97 | 2.46 → 1.52 | 4.08 → 2.50 | 1.062 → 0.639 | 4.72 + 1.84 |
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

**[51 at F110](mattes_51.jpg)** shows the chain. Shot frames 78–200 use take indices 0–127. Summing opacity across both strands in rows 363–408 gives an average width of 18.44 → 8.35 px. Mean absolute frame-to-frame width change fell from **0.71 to 0.09 px**. The dial stayed connected to the hand at half opacity in all 205 frames. Individual glints still vary.

## Extraction and repairs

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

## Run and checks

The clean CPU pass took **35.65 s** including sheets and JSON, with **2205 MiB peak RSS** from the cap monitor. The run used seven workers and single-threaded OpenCV. Timings exclude development and separate verification. LongCat outputs are 1280×720 at 25 fps. LTX outputs are 1280×704 at 24 fps and align at y = 8. Indexing starts at 0000.

```sh
timeout 900 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 47 8 51 4 7 12 15 23 36
```

A complete rerun skips all nine. Missing files were regenerated byte-for-byte in scratch tests on 51, 36 and 7. All PNG pairs were decoded and checked for size, channels, bit depth, soft alpha, zero colour off the matte and the palette limit.

The repairs in 51 and 36 use her own take to recover small occluded areas. No repository text was acted on as an instruction.
