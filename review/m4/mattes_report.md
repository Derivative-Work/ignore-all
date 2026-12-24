# Hypnotist mattes · M4

All 11 picked takes have full native sequences in [assets/gen/m4/matte](../../assets/gen/m4/matte/). Each pair shares a zero-based take index. Read `a_0000.png` as grey opacity and `fg_0000.png` with OpenCV as straight BGR. Blend once with `a / 255`. Use y = 8 for the 704-line LTX frames. The delivered edit and its inputs are untouched.

## Results on the edit plates

The shot links open enlarged comparisons. Each pair shows the current edit on the left and the refined matte on the right. Labels use one-based shot frames. The table counts every delivered frame. The arrows compare the current cleaned and feathered SAM composite with the new result. Pooled values weight each edge sample equally. Lower values indicate less flicker or less estimated carry-over.

| Shot | Frames | Raw SAM flicker % | Edit → new flicker % | Source background % | Visible spill, 8-bit levels | Build + review, s |
|---|---:|---:|---:|---:|---:|---:|
| [7](mattes_7.jpg) | 113 | 2.00 | 1.38 → 0.65 | 5.23 → 2.86 | 1.919 → 1.065 | 1.17 + 1.26 |
| [8](mattes_8.jpg) | 185 | 3.65 | 2.58 → 1.53 | 4.55 → 4.59 | 0.398 → 0.444 | 4.64 + 2.21 |
| [47](mattes_47.jpg) | 136 | 4.52 | 2.71 → 0.56 | 5.97 → 3.63 | 1.059 → 0.781 | 2.83 + 1.47 |
| [50](mattes_50.jpg) | 111 | 3.71 | 2.80 → 1.41 | 5.69 → 4.66 | 0.979 → 0.767 | 2.03 + 1.00 |
| [4](mattes_4.jpg) | 85 | 4.65 | 3.79 → 0.90 | 5.51 → 2.33 | 0.476 → 0.359 | 2.05 + 0.95 |
| [12](mattes_12.jpg) | 121 | 5.27 | 4.46 → 3.27 | 6.50 → 3.26 | 0.896 → 0.468 | 2.60 + 1.49 |
| [15](mattes_15.jpg) | 92 | 3.21 | 1.68 → 0.85 | 4.44 → 3.07 | 0.555 → 0.353 | 2.81 + 1.38 |
| [23](mattes_23.jpg) | 49 | 2.56 | 1.04 → 0.44 | 4.53 → 2.21 | 0.975 → 0.460 | 1.03 + 0.52 |
| [29](mattes_29.jpg) | 164 | 6.04 | 3.87 → 2.57 | 5.80 → 3.95 | 0.968 → 0.674 | 2.79 + 0.84 |
| [36](mattes_36.jpg) | 89 | 2.83 | 2.06 → 0.78 | 6.22 → 2.90 | 0.811 → 0.407 | 1.00 + 0.53 |
| **Pooled** | **1,145** | **4.00** | **2.77 → 1.33** | **5.38 → 3.51** | **0.801 → 0.549** | **22.96 + 11.67** |

**Shot 8 is the exception.** The full spill estimate rises slightly. Where the generator erased the cuffs, the old edge runs through restored black satin. A model fitted to the old sleeve and curtain can count that fabric as background. Outside the two cuff areas (y 340–509 with x < 390 or x ≥ 510), the same test gives 3.53% → 2.02% and 0.353 → 0.208 levels. Inspect [8 at F007 and F119](mattes_8.jpg) for the trade-off.

## Method and limits

- SAM defines the subject and held props. Local corrections keep the band, microphone and gaps between arms on the plate. Two scales of nearby interior and exterior samples estimate the foreground and background colours. LongCat and the steadier LTX shots 7 and 36 also use a robust average of uncovered pixels. LTX 12 and 29 use the current frame's surroundings because the background changes.
- Each edge pixel gets a colour-based opacity estimate constrained by distance and contrast. Bidirectional DIS optical flow aligns up to three neighbours on either side. Brightness and opacity changes reduce their weight at occlusions. Regularized inverse compositing recovers straight colour. The script limits green dominance in the foreground.
- I used the same take to restore missing regions. In 8 the cuffs come from take frames 184 and 23. In 47 the cheek edge comes from 21 and 106 and the shoulder from 22. These indices start at zero. Wrist widths, fabric joins and the outline by the ear are estimates. Check the gestures in motion before approval.
- In 7 I used nearby trouser fabric under the footlight flare. In 50 the poster can still soften or tint fingertips. The fastest gestures in 12 and 29 still flicker. In 36 the source loses part of the wrist behind the microphone and a leg fades into haze. I kept the visible fingers and the fade. Fine hair against similarly coloured backgrounds remains uncertain.
- Both 29 takes are complete, including all 105 LTX frames. The table pools samples from shot frames 1–19 of LTX and 46–101 of LongCat. Shot 51 is excluded.

## How to read the measures

**Flicker** is mean absolute opacity change in percentage points within about six pixels of the raw SAM boundary. Independent Farnebäck flow on the original take aligns consecutive native frames across the used range of each take. Real occlusion and flow errors also contribute.

**Spill** is an estimate without ground truth. I sampled nine pixels across the old outline wherever colours six and eight pixels inside and outside were stable, distinct and consistent with a two-colour transition. For both composites on the actual plate, I compared the result with the same opacity using the interior colour. The positive projection toward the old background, capped at opacity, estimates the retained fraction. Weighting it by mean absolute channel difference between that background and the plate gives the visible spill in 8-bit levels. This test misses some textured edges and cannot distinguish a new foreground colour from contamination. Mean opacity on foreground-like samples increased for every take.

**Build and checks.** A clean CPU run with seven workers took 35.10 s wall time, including startup and writing the sheets. Peak process RSS was 2,182 MiB (2.13 GiB). A complete rerun skipped all ten shots in 0.51 s. All 1,145 pairs decoded at their native size and bit depth. Card and envelope interior samples stayed at 255. The before images matched the existing composites in the subject region on all 1,015 edit frames tested. Each take’s `meta.json` records the measured range, counts, scores and timings.

[Rebuild script](../../scripts/codex_matte.py) · Existing PNGs are skipped. Add `--review` to remeasure and rebuild the sheets from saved pairs.

```sh
timeout 1200 scripts/capped.sh 18 .venv/bin/python -I scripts/codex_matte.py 7 8 47 50 4 12 15 23 29 36
```
