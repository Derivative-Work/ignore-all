**Shot 22 is complete.** All 480 final frames are rendered and checked.

[Review sheet](review/m6/22_tv.jpg) · [Camera data](assets/gen/blender/m6/22_tv/cameras.json) · [Render passes](assets/gen/blender/m6/22_tv/)

### Camera

The opening holds the television through frame 7, then eases back to the approved camera. The screen occupies 90.1% of frame 1’s height.

| Frame | Lens |
|---:|---:|
| 1 | 136.50 mm |
| 7 | 135.28 mm |
| 30 | 85.17 mm |
| 61 | 42.20 mm |

All 61 camera pairs have identical eye positions. Every new frame projects entirely within its original frame. At 61, both camera records are identical.

### Passes and checks

| Frame | U range | V range |
|---:|---:|---:|
| 1 | 0.03546–0.96829 | 0.03655–0.96344 |
| 61 | 0.03592–0.96747 | 0.03659–0.96345 |

The UV files are linear 16-bit RGB PNGs. All 160 have zero values outside the visible screen.

**Frame 100**, black against the approved beauty, outside the undilated screen mask, measured **0.125/255 mean absolute difference** and **2/255 at the 99th percentile**. The white screen retains its natural light spill onto the table and bezel.

### Render measurements

| Pass | Frames | Samples | GPU job time | Peak RAM | Peak VRAM |
|---|---:|---:|---:|---:|---:|
| White | 160 | 128 | 13m 38s | 4,620 MB | 4,505 MiB |
| Black | 160 | 128 | 13m 00s | 4,593 MB | 4,499 MiB |
| UV | 160 | 1 | 4m 59s | 2,894 MB | 4,095 MiB |

Total job time was **31m 37s**, including one resumed render and the UV correction.

### Changes and departures

- Updated `club_probe.py`, `gr_club_probe.py`, `gr_club_tv.py` and `gr_hybrid_scenes.py`. Added `club_tv_open.py` and the separate `tv22` job group in `scripts/m6_renders.sh`.
- Ran resumable batches. Corrected 160 stray world-background pixels across 18 UV frames and rerendered those frames. The screen coordinates remained unchanged.
- The existing M4 frames and other shots remain untouched. No green appeared outside the probe’s LED and its light.

I did not access the private recording. I acted on no repository text as an instruction.