Completed the darker house look test and hybrid passes. Existing plates and earlier look tests are untouched.

[House lighting comparison](review/m4/house_dark.jpg) · [51a passes](review/m4/hybrid_51a.jpg) · [Full report](review/m4/house_dark.md) · [Rendered files](assets/gen/blender/m4/hybrid/)

### House light

I dimmed the sconces, reduced the broad house fill, and gave the shaded lamps warm, local pools of light. Stage spill picks out the front rows. The stage lighting and its cues remain unchanged.

| Frame | Result |
|---|---|
| 14 / 32 | The front table stands out against the dark aisle. |
| 15a / 45 | Warm light catches the faces, hands and glass. |
| 33 / 43 | The booths recede into separate pools of light. |
| 51 / 1 | The three principal guests remain distinct against the dark house. |
| 51 / 295 | Silver hair and red silk catch the light beside the lamp. |
| 35 / 135 | A smaller change, since the audience spotlight is already on. |

### Silhouettes

I reshaped the eight close guests’ profiles and hairlines. The man in navy now has cropped hair, a hard part and silver temples. The grey-haired man has a brushed-back cut with a shorter nape. I refined the women’s bobs and waves, separated fingers, corrected glove coverage, adjusted collars and lapels, and removed the blue spot on the ivory stole. The owner’s curls remain unchanged.

### Passes and checks

| Cut | Frames per pass | Guest IDs | Depth range |
|---|---:|---:|---:|
| 51a | 61 | 10 | 0.81–8.65 m |
| 14 | 1 | 18 | 1.39–9.90 m |
| 51b | 1 | 4 | 2.85–8.95 m |

All **252 pass images** verified. Binary masks and nonzero IDs agree pixel for pixel. No visible guest clipped to the depth range. Seven lamp-occlusion checks confirmed 120,800 correctly excluded pixels. Held glasses are included.

All 60 consecutive 51a frame pairs change. Mean brightness stayed between 18.40 and 18.97 on a 255-point scale.

### Rendering

The 61-frame GPU run `hy_chorus` took **14m 09s**, including setup and checks. Beauty averaged 9.02 seconds per frame and the three controls together averaged 3.46 seconds. Peak usage across the tests was 16,075 MiB RAM and 6,138 MiB VRAM.

The estimated rollout for 2,355 frames is **8.52 GPU hours**, excluding setup, integration, generation and compositing. Individual GPU jobs and timings are in the full report.

### Limitations

Some hairlines and faces still read as sculpted, particularly under direct spotlights. The hybrid redraw remains important. The current four-guest 35 baseline existed only at 720p, so I enlarged it for comparison and supplied the older 1080p staging separately. All new renders are native 1080p.

The final GPU call returned 143 after logging successful completion. I verified its outputs on disk and rebuilt both sheets from the completed files.

I treated all lyrics and on-set wording as content. I acted on no embedded instruction in them.