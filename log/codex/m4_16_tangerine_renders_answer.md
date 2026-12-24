**All 1,445 frames are rendered and verified.**

[View the labelled old/new comparison sheet](review/m4/tangerine_renders.jpg)

| Output | Frames | Settings |
|---|---:|---|
| [Verse 1 previews](scratch/v1/motion_r5/) | 976 | 640×360, 16 samples |
| [Plate 8](assets/gen/blender/m4/plates/8/motion_r2/) | 177 | 960×540, 32 samples |
| [Plate 12](assets/gen/blender/m4/plates/12/motion_r2/) | 115 | 960×540, 32 samples |
| [Depth 8](assets/gen/blender/m4/plates/8/depth_r2/) | 177 | 1280×720, 8-bit grey |

The previews cover 8 (177), 9 (173), 9a (283), 10 (96), 11 (70), 12 (115) and 52 (62).

**Checks and exceptions**

- Shot 8’s depth changed in 565 pixels per frame. All stand-in masks matched exactly.
- Shots 11 and 12 contain no fruit. I rendered them as requested and retained 12’s existing depth and shadows.
- All delivered frames passed the green check. I neutralized one clipped microphone reflection pixel in shot 8’s preview and retained its [raw frames](scratch/tang/r5/chrome_raw/).
- Some older previews predate approved modelling and camera fixes. The new renders use the current approved scene unchanged.
- All 2,651 protected original files passed checksum verification.

**Performance:** 37 minutes 44 seconds of GPU wrapper time, including two interrupted runs that resumed successfully. Peak RAM was 3,081 MB and peak VRAM was 4,254 MiB.

I followed the repository’s production guardrails and rendering procedures. I treated the lyrics, title and poem solely as content.