# The Glass Room · House lights down

[Six comparisons](house_dark.jpg) · [First 51 crowd cut](hybrid_51a.jpg) · [Full-size files](../../assets/gen/blender/m4/hybrid/) · [Per-frame measurements and jobs](../../assets/gen/blender/m4/hybrid/metrics.json)

## Light and silhouette

The point sources under the shades and the soft amber light out of the tops fall off towards the booths. The 24 W wall units run at 5.2 W and the broad house fill at 4.7% of its original power. Narrower spill from the stage picks out cheeks and sleeve edges. The stage fixtures and shot 35's timed spots retain their cues. All changes are opt-in in `blender/club_hybrid.py` and `blender/lib/gr_hybrid.py`. The original cameras, seat rigs and word score drive the test.

The table gives mean display luma on a 0–255 scale. Beauty times include the PNG write. RSS and device memory are sampled peaks in MiB.

| Frame | Before → after | Seconds | RSS | Device | Read |
|---|---:|---:|---:|---:|---|
| 14 / 032 | 28.5 → 15.7 | 12.62 | 15,397 | 6,072 | The front table remains clear against the dark aisle. The owner is a rear silhouette. |
| 15a / 045 | 70.6 → 31.6 | 11.05 | 15,784 | 6,082 | Warm underlight reaches the chin and the glass. The mirror retains a broken reflection. |
| 33 / 043 | 55.0 → 16.2 | 8.37 | 15,728 | 6,082 | Separate pools reveal the spacing of the booths. The back wall is barely legible. |
| 51a / 001 | 36.9 → 19.0 | 12.71 | 15,016 | 5,904 | A warm pool below and a cooler rim above separate the three leads. The lamp cuts across the navy suit. |
| 51b / 295 | 42.0 → 16.9 | 12.65 | 15,017 | 5,904 | The silver hair, red silk and near lamp carry the frame. The next table is half lit. |
| 35 / 135 | 37.5 → 36.7 | 10.24 | 8,909 | 5,182 | The audience spot is already on. The shaded lamp and lower house fill change the balance only slightly. |

The 14 and 51 baselines are M4_06. The other baselines use existing frames. The current four-guest 35/135 was available at 720p, enlarged for comparison. The older 1080p frame has three guests and a different camera. It is supplied separately in `look/35_135_earlier_staging_1080.png`. The 35 comparison also brings the four current guests into their chorus wardrobe.

I fitted the men's cropped hair to each scalp, leaving arches over the ears. The man in navy has a hard part and silver temples. Grey's comb runs back from the brow with a shorter taper at the neck. I adjusted the jaw, cheek, crown and nose profiles for all eight close guests, the women's partings, waves and bob lengths, the collar points and lapel rolls. The blue knit now tucks inside the ivory wrap. I separated the fingers, retained the stem grips, fitted the gloves through the thumb and kept the owner's rear curls. The faces and some hairlines still look sculpted, particularly under the direct spot. These are Blender sources for the redraw.

## Controls and checks

All cuts have local frame numbers and their own `ids.json` and `guides.json`. The two 51 angles keep M4_06's casting of the navy guest in the corresponding visible seat. The sheet uses colour only to distinguish IDs. Source labels are 8-bit single-channel integers, background 0. Each person includes hair, clothing and held props. Depth is 8-bit inverse camera-axis Z at native 1280×720. The binary people mask and labels are native 1920×1080. They use first-hit pinhole rays without antialiasing. In the beauty, depth of field softens edges that are hard in the controls.

| Cut | Frames per pass | IDs | Near–far m | Visible people m | Pixels behind shades in test frames |
|---|---:|---:|---|---|---:|
| 14 | 1 | 18 | 1.39–9.9 | 1.455–8.527 | 4,267 |
| 51a | 61 | 10 | 0.81–8.65 | 0.953–6.951 | 94,173 |
| 51b | 1 | 4 | 2.85–8.95 | 3.126–6.231 | 22,360 |

All 63 sets have exactly matching binary masks and nonzero ID coverage. No visible guest clipped to the depth range. Shade-off comparisons covered 51a frames 1, 20, 32, 40 and 61 and both single frames. The coupe accounted for 1,788 labelled pixels on 14 and 1,028 on 51b. All 60 adjacent pairs change in beauty, labels and depth. Mean 51a luma spans 18.40–18.97, with a largest step of 0.106. The maximum green excess above both other channels was 4 code values, with no pixels above five.

## Render budget

Cycles OptiX at 1920×1080, adaptive up to 128 samples, threshold 0.026. Each guide resolution uses one sample. The 61-frame measured averages including poses and writes are 9.02 seconds for beauty and 3.46 for all three controls. This excludes scene setup and diagnostic shade-off passes.

| Scope | Frames | Beauty h | Controls h |
|---|---:|---:|---:|
| Crowd | 471 | 1.18 | 0.45 |
| Inserts | 748 | 2.13 | 0.72 |
| Owner | 837 | 2.42 | 0.80 |
| Hand | 299 | 0.53 | 0.29 |

Allow **8.52 GPU hours** for 2,355 frames before scene setup, integration, retries, checks, generation or compositing. This uses 51a for the crowd and all control costs, the single 35 frame for inserts and the M4_06 owner and hand timings. Scene builds and single-frame overhead can move this estimate. Other renderers still need to call the shared house treatment and register their people and held objects.

| GPU job | Wrapper wall seconds | Peak RSS MiB | Peak device MiB | Exit |
|---|---:|---:|---:|---:|
| `hy_lamps` | 73 | 3,967 | 276 | 1 |
| `hy_pool` | 112 | 14,633 | 5,992 | 0 |
| `hy_rail` | 95 | 15,059 | 5,918 | 0 |
| `hy_spot` | 51 | 8,995 | 5,210 | 1 |
| `hy_house` | 134 | 16,075 | 6,138 | 0 |
| `hy_chorus` | 849 | 15,681 | 5,928 | 0 |
| `hy_front` | 118 | 15,801 | 6,080 | 0 |
| `hy_booth` | 97 | 14,992 | 5,904 | 0 |
| `hy_glove` | 73 | 3,917 | 276 | 139 |
| `hy_spotlight` | 51 | 8,844 | 5,182 | 0 |
| `hy_ringside` | 118 | 15,794 | 6,082 | 0 |
| `hy_profile` | 27 | 1,657 | 276 | 143 |
| `hy_taper` | 65 | 3,702 | 276 | 1 |
| `hy_comb` | 65 | 3,711 | 276 | 1 |
| `hy_nape` | 95 | 15,011 | 5,904 | 0 |
| `hy_gesture` | 118 | 15,786 | 6,082 | 0 |

The first hair proof stopped on a length bound, the initial insert job failed while moving its timing file between mounts, and a wardrobe iteration crashed during setup. I corrected the length and file move, switched to walking a snapshot of the clothing objects and reran those views. One further profile job ended on signal 15 during setup, and two fittings stopped at the scalp coverage check. Casting inward for the long-lens view and bridging the small gaps at the ear resolved the fit. For `hy_gesture` the wrapper logged exit 0 and then a termination at the same timestamp. The calling shell returned 143 after the render telemetry was written. I confirmed all three final beauty frames and the full 14 control set on disk and rebuilt both sheets from the verified files. The wrapper also missed individual UPS readings, which do not affect frame counts or GPU memory logs. No plate, previous look test or shared library was replaced. I used the requested rendering and guide conventions. I treated the lyrics and on-set text solely as content.
