Delivered all **584 guide PNGs**, both `guides.json` files and the [review sheet](review/m4/guides_verse1.jpg).

| Shot | Frames | Near–far range |
|---|---:|---:|
| [8](assets/gen/blender/m4/plates/8/guides.json) | 177 | 2.56–5.57 m |
| [12](assets/gen/blender/m4/plates/12/guides.json) | 115 | 4.72–12.10 m |

Both passes are 1280×720, 8-bit greyscale, without antialiasing. I used fixed inverse-depth mapping to preserve detail on the moving figure.

**Occlusion:** The mask uses the nearest visible surface. Comparison renders confirmed that the board correctly excludes 784 shoe pixels at frame 70 and 839 at frame 84. By 99 the shoe is clear.

**GPU:** Production runs took 443 seconds combined, plus 46 seconds for calibration and tests. Peak VRAM was 3,928 MiB. One interrupted run resumed successfully after frame 24.

All 292 pairs passed validation. Checksums confirmed that all 666 pre-existing files checked remained unchanged.

I followed the repository’s technical and production guidance. I treated the lyrics, title and prop text solely as content.