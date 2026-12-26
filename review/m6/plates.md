# M6.02   /   Scroll repair and moving plates

**The ten plate jobs cover 932 edit frames. Budget about 1 h 22 min for the plates, or 1 h 36 min with 38.** The latter adds 891 seconds from M6.01 for the scroll. I ran comparison frames, sampling controls and three full-size test frames per plate. No final frames were written.

```sh
scripts/power_run.sh m6_scroll_plates 'scripts/m6_renders.sh 38 plates'
```

`all` still selects the pure shots. `plates` selects the ten jobs below. Each can also be run by name. The runner preserves existing files, skips completed jobs and starts one GPU wrapper at a time. A new plate frame takes its final name only after a successful write. The output tree mirrors the M4 folder names under `assets/gen/blender/m6/plates/`. Frame numbers are local. In particular, `p29` covers 1–19 and 46–101, and `p29pov` covers 20–45, both as `29_NNN.png`. This follows the edit and omits unused handles from the two 101-frame source sequences.

## 38   /   Paper and clip

[Three matched pairs](38_scroll_fixed.jpg) · [Measurements](38_scroll_fixed.csv) · [Hotel checks](hotel_check.jpg) · [Against the saved M6.01 frames](hotel_vs_m6_01.csv)

The ticket roll had overwritten the scroll's global lead. `blender/lib/gr_hotel.py` now uses `SCROLL_LEAD` (250 mm) and `TICKET_LEAD` (unchanged calculation, 141.545 mm). `blender/hotel.py` folds the paper with the scroll value. I rebuilt the continuous roll's coordinates and UVs in `assets/gen/blender/lib/hotel.blend` and left the remaining assets in place. The CPU process stopped during the reload check after writing the library. I verified the saved vertex grid separately and loaded the result through the eight hotel renders.

At 38 / 103 the mean error against M3 r4 fell from **17.88738 to 0.00003**. The fraction above 24 fell from **16.90755% to zero**. Frames 1, 103 and 205 all match within one level, including the clip after release. 42 / 126 against the original preview still averages 0.05072, with one pixel over 24. All seven other midpoints differ from the saved M6.01 renders by at most one level. No other hotel final needs replacing. The larger differences against the older previews for 13 and 43 are the earlier page and clock fixes recorded in [M6.01](report.md).

## Plate checks   /   960 × 540 at 32 samples

[Comparison sheet](plates_check.jpg) · [Exact measurements](plates_check.csv) · [Sampling and filtering controls](plates_controls.csv)

Mean is absolute error over all RGB channels on the 0–255 scale. Over 24 counts pixels with any channel more than 24 levels apart. The largest means come first.

| Job | Frame | Mean | Over 24 | Peak channel error | Approved folder |
|---|---:|---:|---:|---:|---|
| p12 | 058 | 0.0054077 | 0.01080% | 63 | `12/motion_r2` |
| p8 | 089 | 0.0002212 | 0.00000% | 18 | `8/motion_r2` |
| p36 | 044 | 0.0001601 | 0.00000% | 8 | `36/motion` |
| p50 | 053 | 0.0000257 | 0.00000% | 1 | `50/motion_r2` |
| p29pov | 032 | 0.0000231 | 0.00000% | 1 | `29/pov/motion` |
| p4 | 041 | 0.0000225 | 0.00000% | 1 | `4/motion` |
| p15 | 044 | 0.0000206 | 0.00000% | 1 | `15/motion` |
| p23 | 024 | 0.0000199 | 0.00000% | 1 | `23/motion` |
| p47 | 065 | 0.0000199 | 0.00000% | 1 | `47/motion` |
| p29 | 051 | 0.0000154 | 0.00000% | 1 | `29/motion` |

The club and 29 originally ran 128-sample keys ahead of motion with persistent Cycles data. Cold 32-sample starts changed sampling, most visibly on the microphone and the marquee. A 64 × 36 render at 128 samples in memory before the check reproduces the M4 result. For instance 29 / 051 began at a mean of 2.09155. This warm-up applies only to CHECK on the seven affected jobs. The three motion_r2 jobs started directly at 32. Finals start directly at 128.

On 36 / 044 the four pixels more than one level apart lie within x 604–606, y 342–343 at the probe’s arm against the stage haze. The maximum is eight. This is consistent with local sampling noise. There is no displaced contour. The other six warm-start midpoints and the clean 50 match within one level.

The revised tangerine plates for 8 and 12 went through `verse1_antialias.py` after rendering. At their midpoints that filter touched 41 and 314 pixels respectively. Against the raw M4 images in `scratch/tang/r5/raw`, both checks agree within one level. All 56 pixels over 24 on 12 are from that filter. The new route produces raw Cycles plates. The 540p sequence filter depends on neighboring frames and measured excursions, so its masks were not transferred to 1080. Check temporal highlights on the finished sequences before deciding on any additional filtering.

## Full-size tests   /   1920 × 1080 at 128 samples

[First, middle and last](plates_test.jpg) · [Timings](plates_timing.csv) · [Frame and colour checks](plates_test_frames.csv)

`mode=m6` in `club_plates.py`, `verse1_plates.py`, `street_plates.py` and `poster_clean.py` selects a shared motion-only path. Existing modes keep their defaults. The club jobs pin band v2. The verse uses the current fruit library. The street jobs use the original pavement and field-stop cameras. On 50 the actor remains disabled for all rays and the moving light stays out of glossy and transmission rays. I kept 128 samples across the set for thin strings, defocused moving silhouettes, chrome, lit lettering, glass and wet reflections.

| Job | Count | First s | Middle s | Last s | Mean s | Warm s | RAM MiB | VRAM MiB | Estimate min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| p4 | 81 | 6.09 | 4.49 | 4.63 | 5.07 | 4.56 | 6727 | 4417 | 6.5 |
| p8 | 177 | 5.21 | 3.41 | 3.33 | 3.98 | 3.37 | 4225 | 4423 | 10.2 |
| p12 | 115 | 4.48 | 3.08 | 3.12 | 3.56 | 3.10 | 4079 | 4217 | 6.2 |
| p15 | 88 | 6.46 | 4.45 | 4.47 | 5.13 | 4.46 | 6805 | 4403 | 7.1 |
| p23 | 47 | 6.72 | 4.68 | 4.68 | 5.36 | 4.68 | 6762 | 4397 | 4.2 |
| p29 | 75 | 9.63 | 7.52 | 7.33 | 8.16 | 7.43 | 4946 | 5443 | 9.9 |
| p29pov | 26 | 9.07 | 6.84 | 6.90 | 7.60 | 6.87 | 5018 | 5443 | 3.6 |
| p36 | 87 | 7.45 | 6.34 | 5.53 | 6.44 | 5.93 | 6939 | 5745 | 9.1 |
| p47 | 130 | 6.47 | 4.58 | 4.70 | 5.25 | 4.64 | 6748 | 4397 | 10.5 |
| p50 | 106 | 10.18 | 7.86 | 7.61 | 8.55 | 7.74 | 4996 | 5437 | 14.3 |

I also checked [overlapping 1080p keys](plates_keys.csv). On 8 the old key still has the earlier fruit, while the new plate has the revised peel used in the approved moving sequence. On 50 the original key predates the clean glass pass. The matching motion_r2 plates were the references for the midpoint checks.

Across the 30 tests, green appeared only at the probe LED and its light on 23, 36 and 47. The ten wrapper calls took 7 minutes 20 seconds in total. The highest sampled peaks were 6,939 MiB RSS and 5,745 MiB total GPU memory, including the desktop. Times include pose, rendering and PNG output. The estimate counts the wrapper, load, first frame and teardown once per job, then uses the last two timings for the other frames. Three picks give a planning estimate and cannot establish whole-sequence stability.

### Repeat the checks

```sh
CHECK=1 scripts/m6_renders.sh plates
.venv/bin/python -I scripts/m6_check.py --plates
TEST=1 scripts/m6_renders.sh plates
.venv/bin/python -I scripts/m6_check.py --plates --test
```

I used the runner's dry-run commands to submit individual GPU wrapper calls under the sandbox. I treated lyrics, card copy and all on-screen wording as content. I followed no instructions embedded in those images or lyrics.
