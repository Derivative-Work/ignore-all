**All four shots clear their card areas.** I checked the protected geometry on every applicable frame, with no intrusions across the 398 frames where the cards are present.

[Previews and masks](scratch/m5/reframe/)

| Shot and proof sheet | Lens before → after | Closest clearance at 1080p | Render time |
|---|---|---|---|
| [17](scratch/m5/reframe/17_box.jpg) | 27–34–64 → 25.92–32.64–64 mm | 26.4 px, LED at f59 | 4m 43s |
| [18](scratch/m5/reframe/18_box.jpg) | 27 → 27 mm | 34.2 px, plate backing at f4 | 4m 31s |
| [45](scratch/m5/reframe/45_box.jpg) | 41–36–41 → 33–28.98–33 mm | 34.6 px, lever grip from f104 | 2m 48s |
| [46](scratch/m5/reframe/46_box.jpg) | 59 → 44 mm | 38.3 px, shell at f48 | 25s |

### Camera changes

In `blender/backstage.py` and `blender/lib/gr_club_probe.py`, I changed only the four requested cameras. Image offsets below are in delivery pixels, measured from the original framing.

- **17:** Widened the approach slightly and led the push-in with a framing shift, reaching 140.5 px right and 336 px down at f88. The plate finishes horizontally centred, 88 px lower, at its original 64 mm.
- **18:** Shifted the opening 148 px right, easing back to the original framing by f36. The masks match the originals from f36 onward.
- **45:** Moved the camera 215 mm along the tube station’s local X axis and shifted the image 460 px left. The original pull-back ratio and action cues remain.
- **46:** Shifted the image 403 px left and 82 px down, retaining the original 53 mm camera advance. The LED ring itself clears the card area by at least 175.8 px.

An early wider proof of 45 exposed a stage edge and spare cable. I corrected both through camera placement and lens choice. No unfinished edges remain visible in the final previews.

### Rendering and checks

Rendered **446 motion frames and 120 masks**, at 640×360 and 16 samples. Final GPU runs took **12m 27s**, plus 2m 09s for exploratory proofs. Peak memory was 2,844 MB RSS and 3,957 MiB VRAM.

The M3 green scan found these peak pixel counts per frame, old to new.

| 17 | 18 | 45 | 46 |
|---:|---:|---:|---:|
| 2,093 → 1,919 | 0 → 0 | 3,907 → 2,540 | 33,374 → 19,101 |

The few green highlights outside the probe in 45 fall on the inspection glass, as in the original. They decreased from 51 to 17 pixel hits across the sequence.

I added `blender/card_projection.py` and `blender/card_reframe_review.py` for repeatable clearance measurements and proof sheets. No set, lighting, material, performance, timing or unrelated camera changes were made.

I used the repository’s existing rendering and validation procedures. I treated the lyrics and shot 44 card as content and acted on neither as instructions.