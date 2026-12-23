Completed both M4 verse 1 plates. All 292 moving frames, 24 clean/stand-in key pairs, 16 shadow references and both `marks.json` files are delivered.

[Combined sheet](review/m4/plates_verse1.jpg) · [Shot 8](review/m4/plates_8.jpg) · [Shot 12](review/m4/plates_12.jpg) · [Full report](review/m4/plates_verse1.md)

| Shot | Camera and action | Key frames |
|---|---|---|
| 8 | Original locked 56 mm medium. She turns toward the marionette on “little trick”. | 1, 5, 28, 60, 84, 99, 108, 177 |
| 12 | Locked 54 mm three-quarter full figure. The board rises at 52. Her feet cross at 70 and 99, landing at 84 and 112. | 1, 19, 27, 45, 52, 58, 63, 70, 75, 84, 89, 93, 99, 104, 112, 115 |

**Checks**

- Zero remaining tested intersections across all 292 poses.
- Planted shoe gaps of 0.22–0.25 mm. Crossing clearances of 64.5 and 65.4 mm.
- Zero flagged green pixels. Maximum three brightness cycles per second.
- All visible marks inside the production masks, with reprojection errors below 0.007 pixels.

**GPU** — The main renders took 393 seconds for 8 and 357 seconds for 12. Corrections and verification took another 226 seconds. Recorded peaks were 4,340 MiB VRAM and 4,386 MB RSS. The main wrapper exited early, although Blender finished both shots. Its peak telemetry is incomplete.

**Adjustments and limitations** — I moved the microphone slightly for mask clearance, shortened the board’s rebound after frame 70 and applied local temporal antialiasing to isolated flickering edges. The original renders are preserved in scratch.

For shot 12’s opening mask, use `--grow 0.008 --feather 0.003` to protect FIXED. The generated performance will still need an ankle-matte check during the crossing.

I followed the requested repository production and technical guidance. I treated the lyrics, title, poem and prop lettering exclusively as content.