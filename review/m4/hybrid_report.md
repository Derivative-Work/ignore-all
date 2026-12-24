# Glass Room hybrid rollout

[First, middle and last frames](hybrid_all.jpg) · [Clip manifest](../../assets/gen/blender/m4/hybrid/manifest.json) · [Clean poster sequence](../../assets/gen/blender/m4/plates/50/motion_r2/)

The 18 new stretches contain 2,294 frames. The approved 61 frames of 51a bring the total to 2,355. The table gives local frames and identifies guests with photographic references. The manifest lists all 29 stable IDs across the clips, including the owner and the hand. A dash in the guest column can still mean other guests are visible.

| Clip | Local | Count | Reference guests | Other subjects and flags | Face px | Beauty s | Guides s | Peak RSS GiB |
|---|---|---:|---|---|---:|---:|---:|---:|
| [3](../../assets/gen/blender/m4/hybrid/3/) | 1–69 | 69 | — | owner, under 40, empty from 63 | 0 | 828 | 383 | 10.76 |
| [5](../../assets/gen/blender/m4/hybrid/5/) | 1–141 | 141 | — | owner, hand, under 40 | 0 | 1062 | 384 | 7.96 |
| [6](../../assets/gen/blender/m4/hybrid/6/) | 1–50 | 50 | — | under 40, empty mask | 0 | 405 | 160 | 9.07 |
| [7](../../assets/gen/blender/m4/hybrid/7/) | 1–109 | 109 | — | owner, under 40 | 0 | 601 | 213 | 7.86 |
| [14](../../assets/gen/blender/m4/hybrid/14/) | 1–86 | 86 | blue, glass, redstole, moustache51, shawl51, grey51, bob51 | owner | 88 | 733 | 287 | 15.56 |
| [15b](../../assets/gen/blender/m4/hybrid/15b/) | 1–155 | 155 | — | hand, under 40 | 0 | 700 | 260 | 7.00 |
| [15a](../../assets/gen/blender/m4/hybrid/15a/) | 1–104 | 104 | blue, glass, redstole, grey51, bob51 | — | 289 | 1160 | 359 | 15.56 |
| [22](../../assets/gen/blender/m4/hybrid/22/) | 1–382 | 382 | — | owner, under 40 | 0 | 1674 | 460 | 4.60 |
| [25](../../assets/gen/blender/m4/hybrid/25/) | 1–125 | 125 | bob51 | — | 204 | 540 | 223 | 12.67 |
| [32](../../assets/gen/blender/m4/hybrid/32/) | 1–86 | 86 | — | owner, 5 booth guests | 52 | 394 | 152 | 7.27 |
| [33](../../assets/gen/blender/m4/hybrid/33/) | 1–127 | 127 | blue, glass, redstole, grey51, bob51 | — | 117 | 1076 | 406 | 15.56 |
| [35](../../assets/gen/blender/m4/hybrid/35/) | 1–211 | 211 | blue, glass, redstole, shawl51, bob51 | — | 191 | 1518 | 727 | 15.41 |
| [51a](../../assets/gen/blender/m4/hybrid/51a/) | 1–61 | 61 | left51, moustache51, shawl51, grey51 | approved, unchanged | 217 | 527 | 195 | 15.18 |
| [51c](../../assets/gen/blender/m4/hybrid/51c/) | 62–107 | 46 | — | hand, under 40, watch | 0 | 255 | 83 | 7.23 |
| [51d](../../assets/gen/blender/m4/hybrid/51d/) | 201–247 | 47 | — | hand, under 40, watch | 0 | 260 | 84 | 7.23 |
| [51b](../../assets/gen/blender/m4/hybrid/51b/) | 295–387 | 93 | moustache51, grey51, bob51 | — | 145 | 811 | 297 | 15.19 |
| [51e](../../assets/gen/blender/m4/hybrid/51e/) | 388–438 | 51 | — | hand, under 40, watch | 0 | 282 | 92 | 7.23 |
| [54](../../assets/gen/blender/m4/hybrid/54/) | 1–300 | 300 | left51, moustache51, shawl51 | no clear face | 165 | 1452 | 548 | 11.36 |
| [55](../../assets/gen/blender/m4/hybrid/55/) | 1–112 | 112 | left51, moustache51 | no clear face | 40 | 527 | 202 | 11.25 |

Face height measures the tallest visible facial area in the beauty frame, including partial faces. It excludes the owner’s rear view. The two board shots have no usable identity views. In 55 only a 40 px fragment remains at best.

## Redraw notes

The manifest’s `face_visibility` uses inclusive local ranges. Each clear interval has a suggested keyframe in order. Readable profiles count as clear. Hands masking features, rear views, tight crops and absent faces count as hidden. I reviewed the reference guests against beauty crops. Estimates for background guests use visible facial regions, or visible height for the older 51a.

* In 15a, try glass at 9, 33, 53 and 85 around the passing drink and hand. In 33, try 12, 54 and 84 around blue and his hand.
* In 25, bob51 enters at the right edge. Use 125. In 35, try blue at 140 and glass at 141. Redstole has a partial profile at 144. Bob51 faces away as she claps.
* The owner is out of frame throughout 6. I kept its requested 50 frames with empty IDs and people masks. The watch cuts use 51c, 51d and 51e in edit order, preserving the two crowd names and the shot’s numbering.

## Rendering and checks

All 9,420 PNGs passed the sequence and format checks. The people masks equal the nonzero IDs pixel for pixel. No person depth samples were clipped. Shade tests confirmed 180,673 occluded person pixels across the new sample frames. Green appeared with the probe LED, including at hand and chain edges.

The table measures retained-frame render time excluding setup and extra occlusion tests. GPU wrapper calls for this rollout took 7 h 19 min 35 s in total, including retries, replacements and the poster. Peak process memory was 15,951 MiB, peak GPU memory 6,350 MiB.

I refitted resting hands to the skirts in 25, refreshed 33’s opening transition from 32, moved 5’s elbow behind its pointing finger and widened the near depth range in 5 and 15a. The 106 replacement frames of 50 are 960 × 540 at 32 samples. The supplied cleaner also excludes the reflected light rectangle. The original plate remains in place.

I followed the repository’s renderer usage notes to run the requested tools. I treated lyrics as content throughout.
