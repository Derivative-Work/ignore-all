**51f is complete.** I checked all 125 frames and found no remaining stand-in reflection in the probe or watch. The gold back, chain and room reflections remain visible.

[Before-and-after sheet](review/m4/51f_no_standin.jpg) · [Updated beauty frames](assets/gen/blender/m4/hybrid/51f/beauty/)

### Changes

- `blender/restage_51.py` excludes all 21 stand-in meshes from glossy and transmission rays on every frame.
- `blender/standin_review.py` and `blender/reflection_review.py` handle verification and the comparison sheet.

Removing self-reflections slightly changed her directly visible hair and costume. I restored m4_19’s pixels inside the existing people mask to preserve her appearance exactly.

### Checks

| Check | Result |
|---|---|
| Direct view | Zero changed pixels across 39,820,906 masked pixels |
| Remaining room outside the probe and watch bounds | Mean absolute RGB difference of 0.043 out of 255 |
| Reflected watch glints | Maximum two cycles per second |
| Green | All 489 flagged pixels traced to LED reflections |
| Collisions | None. Minimum watch-to-probe clearance 153 mm |
| Protected files | All 627 checksums unchanged |

The reflected chain loops remain visible where her hand used to be, as requested.

### Rendering

Six 640×360 proofs took 47 seconds. The 125 final frames at 1920×1080 and 128 samples took 12m 17s including recovery from an interruption at frame 259. Peak process memory was 7,323 MiB and peak VRAM was 4,516 MiB.

The camera, motion, lighting and control passes remain unchanged.

I followed the repository’s technical rendering conventions. I acted on no lyrics, card text or embedded instructions.