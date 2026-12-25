# M6   /   Blender layers in the M5 edit

**Nine shots need new moving plates, covering 932 frames.** The other 2,445 frames in this part of the edit have 1080p Blender sources. This was a read-only audit. The M6 pure-render queue excludes all of these shots.

I followed the picks in `timing/m5_sources.json` and `config/picks.json` through `scripts/m4_composite.py` and `scripts/m4_hybrid.py`, then checked the source and composite image headers across all 3,377 edit frames. I inspected opening, middle and closing pairs for each stretch. Samples come from the plate scripts and the hybrid per-frame render measurements under `scratch/hybrid/*/measure`. All frame numbers below are local and inclusive. Paths start at `assets/gen/blender/m4/`.

## Render these plates at 1920 × 1080

All nine use **960 × 540 at 32 Cycles samples**. The M5 composites for them are 1280 × 720. Keep the camera, lighting, band version and local frame numbers. Reapply the selected foreground alpha and colours to the new moving picture. The current motion branches in `club_plates.py`, `verse1_plates.py`, `street_plates.py` and `poster_clean.py` set 960 and 32 in code. They need a separate full-size output route before the plate run. Passing size and sample arguments alone will not do it.

| Shot | Frames | Blender input | What stays in the finished picture |
|---|---:|---|---|
| 4 | 1–81 | `plates/4/motion` | Microphone, animated band and curtain behind the singer. |
| 8 | 1–177 | `plates/8/motion_r2` | Microphone, marionette, strings, table, revised tangerines and stage behind her. Keep the revised fruit library. |
| 12 | 1–115 | `plates/12/motion_r2` | The moving board she steps over, floor, footlights and curtain. |
| 15 | 1–88 | `plates/15/motion` | Curtain and silhouettes around the singing close-up. |
| 23 | 1–47 | `plates/23/motion` | Probe, band and stage. The generated foreground includes her envelopes. |
| 29 | 1–19 and 46–101 | `plates/29/motion` | Pavement, wet reflections, theatre frontage and bill. Keep the opening LTX composite's foreground for 1–19 and the singing take from 46, including her glasses. |
| 29 | 20–45 | `plates/29/pov/motion` | The entire opera-glasses view of the bill. This cut needs 26 frames even though the continuous motion guide also covers these frames. |
| 36 | 1–87 | `plates/36/motion` | Probe, moving light, stage, curtain and band behind the full figure. |
| 47 | 1–130 | `plates/47/motion` | Probe and band behind her and the generated playing cards. |
| 50 | 1–106 | `plates/50/motion_r2` | Poster, glass, clock and frontage. Preserve the clean reflection settings in `poster_clean.py`, with the stand-in and the rake hidden in the glass. |

## Reuse the Blender sources

Each listed source below is **1920 × 1080 at 128 Cycles samples**. The hybrid keeps the room outside the person mattes and uses the CG performances as motion and lighting guides. The generated people may extend outside the original projected masks. Preserve the selected carry, relighting, shutter and edge treatment when reassembling them.

| Shot | Frames | Blender input | What stays in the finished picture |
|---|---:|---|---|
| 3 | 1–69 | `hybrid/3/beauty` | Club, tables, stage, mic and animated band. The owner's back is replaced. |
| 5 | 1–141 | `hybrid/5/beauty` | Table, television picture, chair, probe and room around the owner and her hand. |
| 7 | 1–109 | `hybrid/7/beauty` | The probe's flight, stool, mic, stage, band, room and TV. First remake the picked owner hybrid, then lay her over it. The earlier 540p plate is superseded. |
| 14 | 1–86 | `hybrid/14/beauty` | Reverse view of the house, lamps, bar and booths around the shouting guests. |
| 15a | 1–104 | `hybrid/15a/beauty` | Foreground table and lamp, booths, bar and room between people. |
| 15b | 1–155 | `hybrid/15b/beauty` | Probe, lens, LED, reflections and stage around the passing sleeve and hand. |
| 22 | 1–382 | `hybrid/22/beauty` | Screen and table, footlights, curtain and probe beyond the owner's shoulder. |
| 25 | 1–125 | `hybrid/25/beauty` | Names on table cards, tablecloths, seating and room between guests. Retain the carried passes. |
| 32 | 1–86 | `hybrid/32/beauty` | Probe, lamps, table, television and seating behind the departing owner and other guests. |
| 33 | 1–127 | `hybrid/33/beauty` | House, aisle, bar, lamps and tables around the crowd. |
| 35 | 1–211 | `hybrid/35/beauty` | Screen and static, chairs, probe and club as the camera moves through the guests. |
| 51a | 1–77 | `hybrid/51a/beauty` | Lamp, booths and club around the first crowd, including the extension. |
| 51 sing | 78–200 | `plates/51/sing/motion` | Probe, band and curtain. Her singing take supplies her figure and the watch in this cut. |
| 51f | 201–325 | `hybrid/51f/plate` | The clean room, probe, physical watch, chain and gold reflection. Use the clean plate under her own matte. Retain `beauty` for motion guidance. Keep her out of all reflections. From 289 the direct figure is out of frame. |
| 51b | 326–438 | `hybrid/51b/beauty` | Lamps and booths around the second crowd. Omit the 295–325 handles. |
| 54 | 1–300 | `hybrid/54/beauty` | Mechanical display, numerals, frame and curtain behind the heads. |
| 55 | 1–112 | `hybrid/55/beauty` | Display changing from 99 to 100, frame and curtain. Preserve continuity with 54. |

## Recomposition notes

- The M5 picks for **7 and 51** are 720p composites even though the active Blender layers are 1080p. Rebuild at native size from the picked hybrids and the singing plate. Use `cuts_r2.json` for 51. The older watch, lens, face, 51c–e and the blue-screen fallback are absent from the edit.
- The remaining picked hybrid composites are already 1920 × 1080 containers. Their generated people used 1280 × 704 material expanded into a 1920 × 1056 strip with mirrored edge rows. Replacing those people at higher quality still calls for the original Blender backgrounds, mattes and mapping.
- The sparse clean and costumed stand-in keys and the separate shadow studies (7, 12, 36) are 1920 × 1080 at 128 samples. They inform generation or placement. The compositor reads the moving plates and foreground mattes. The keys do not cover the intervening frames. For 8 and 12 preserve the revised motion sources even where older keys exist.
- The single-sample control passes are 1280 × 720 depth and stand-in masks for guided takes and 1280 × 720 depth with 1920 × 1080 people and IDs for the hybrids. They control motion, occlusion and selection. They add no RGB detail to upscale. Keep the existing passes unless regenerating motion. Shot 6 has an unused hybrid with empty people masks and belongs to the pure-render queue.

