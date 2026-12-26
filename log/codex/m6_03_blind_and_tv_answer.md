Shot 20 is complete. All **285 final frames** are in [20_tv/](assets/gen/blender/m6/20_tv/). The original 178-frame final remains untouched.

[TV comparison sheet](review/m6/20_tv.jpg) · [Blind and pendulum comparison](review/m6/20_blind_match.jpg) · [Camera and UV measurements](review/m6/20_tv.json)

### Changes

- `blender/backstage.py` gives 20 its own SNAP 28, UP 31 and SETTLE 63. All 95 blind, cord and ring poses matched the original animation shifted by 47 frames.
- The zoom eases onto the tube’s centre, fills the frame by 87 and continues creeping through 95. The faster push takes the ring out of view at 56.
- `blender/lib/gr_backstage.py` adds white through the existing picture shader, black with emission disabled, and UV from the original broadcast coordinates.
- `scripts/m6_renders.sh` adds resumable `tvwhite`, `tvblack` and `tvuv` jobs, grouped under `tv` outside `all`.

### Camera

World coordinates in metres.

| Frame | Lens | Camera position |
|---|---:|---|
| 31 | 19.38 mm | 4.458, 2.401, 1.495 |
| 60 | 76.58 mm | 5.625, 2.396, 1.381 |
| 89 | 300.00 mm | 6.728, 2.318, 1.266 |
| 95 | 304.35 mm | 6.733, 2.318, 1.266 |

### UV handoff

Linear 16-bit RGB PNG. Read the raw channels divided by 65535. Red is U, green is V increasing upwards, blue is visible picture coverage.

| Frame | Top left | Top right | Bottom left | Bottom right |
|---|---|---|---|---|
| 89 | .1721, .8278 | .8279, .8278 | .1721, .1722 | .8279, .1722 |
| 95 | .1776, .8223 | .8224, .8223 | .1776, .1777 | .8224, .1777 |

Both frames centre exactly on (0.5, 0.5). All pixels have valid coverage from 87 onward. Across 268,000 tested coordinates, maximum reprojection error was **0.032 pixel**.

### Rendering

| Pass | Frames | Samples | Wall time | Peak RAM | Peak VRAM |
|---|---:|---:|---:|---:|---:|
| White | 95 | 128 | 6m 39s | 3,531 MiB | 4,139 MiB |
| Black | 95 | 128 | 6m 32s | 3,523 MiB | 4,137 MiB |
| UV | 95 | 1 | 1m 52s | 1,807 MiB | 3,919 MiB |

Total GPU job time was **15m 03s**. No green was flagged in either picture sequence.

The white job was interrupted after frame 73 and resumed successfully. I split black into two calls to avoid another interruption. UV uses Raw file encoding to preserve linear coordinates while retaining Standard for scene display.

I did not access `assets/capture/` or act on any repository text as an instruction.