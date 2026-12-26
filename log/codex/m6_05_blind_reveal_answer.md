Shot 20 is complete. All **34 straight-alpha RGBA frames** are rendered at 1920×1080, 128 samples.

[Final frames](assets/gen/blender/m6/20_blind/rgba/) · [Review sheet with 1:1 cloth and ring crops](review/m6/20_blind.jpg)

### Camera

`blender/backstage.py` now eases into the blind, finishing square to the cloth at frame 24, with a gentle optical creep through 34.

| Frame | Lens | Camera position (metres) |
|---|---:|---|
| 1 | 19.10 mm | 4.352, 2.401, 1.495 |
| 24 | 36.00 mm | 5.200, 2.300, 1.318 |
| 34 | 37.47 mm | 5.200, 2.300, 1.318 |

Frame 1 matches m6_03 within one 8-bit level. I brought out the existing weave through the blind’s transmitted light, using a material copy local to this pass.

### Reveal checks

- Frames 1–27 are fully opaque.
- Frames 28–30 carry the moving hem, cord and ring through the alpha.
- **Frame 31 is the first fully transparent frame.** All pixels remain transparent through 34.
- The spring poses match the approved motion. No green was detected.

I used a 45° shutter because m6_03 had motion blur disabled. A longer exposure made the ring illegible at this magnification.

### Rendering

The new resumable job is `scripts/m6_renders.sh blind`, outside `all`.

| | Result |
|---|---:|
| Final render time | 1m 41s |
| GPU job time including setup | 2m 02s |
| Peak RAM | 3,525 MiB |
| Peak VRAM | 4,139 MiB |

The GPU call was interrupted after frame 23 and resumed successfully from 24. Both earlier sequences remain untouched.

I did not access `assets/capture/` or act on repository content as instructions.