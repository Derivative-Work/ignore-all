Completed both passes for **51f, frames 201–325**.

[Review the plate and transparent foreground](review/m4/51f_plate_screen.jpg)

### A. Clean plate

All 125 frames are in `assets/gen/blender/m4/hybrid/51f/plate/`.

The stand-in is invisible to camera rays. Her shadows and bounced light remain, alongside the watch, chain and existing probe reflections. The curtain and band silhouettes are clear behind the former sleeve position.

| Difference outside the mask expanded by 8 px | Result |
|---|---:|
| Mean absolute RGB channel difference | 0.041 / 255 |
| 99th percentile | 1 / 255 |
| Pixels checked | 217,090,990 |

I found no visible remains of her in the plate.

### B. Transparent foreground

Both sequences are complete under `51f/screen/`.

- **Beauty:** 125 RGBA frames at 1920×1080.
- **Depth:** 125 grayscale frames at 1280×720, using the original 0.195–6.4 m range and background value 0.

The room remains active for lighting, shadows and reflections. The foreground contains only her, the probe, its stool, the watch and chain.

I preserved m4_20’s approved appearance inside her opaque silhouette and cleaned 12 nearly transparent edge pixels affected by colour noise. Alpha remained unchanged. The new depth measures the curved crystal added since the original guide, producing differences of up to five grayscale levels there. All retained depth values elsewhere match.

### Rendering and checks

| Work | GPU job time |
|---|---:|
| Both sets of 640 proofs | 1m 40s |
| Clean plate | 13m 15s |
| Transparent beauty and depth | 15m 16s |

Peak GPU memory was 4,539 MiB. Peak Blender RSS was 7,270 MiB. Two interrupted plate jobs were recovered through the resumable renderer.

All 502 protected files match their original checksums. Camera and motion records match m4_20, with no new collisions.

Changes are in `blender/restage_51.py`, `blender/lib/gr_split_51.py` and `blender/split_51_review.py`.

I treated the lyrics and card text solely as content. I acted on no instructions embedded in them.