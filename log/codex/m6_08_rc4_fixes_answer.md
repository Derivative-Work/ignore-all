All four fixes are rendered and checked. **742 final frames at 1920×1080**, with no green detected.

**Important for the composite:** `scripts/m4_composite.py` selects the newest revision under M4 before substituting the M6 root. It would therefore still select shot 12’s `motion_r2`. The new shadow plate is ready in `motion_r3`. I left the compositor and M4 untouched as requested.

## Changes and checks

- **[10 — Tape](review/m6/10_tape.jpg)** — Seated all three strips on the boards, reduced their thickness to 0.28 mm and added a dull cloth finish. Corrected the future deck builder without rebuilding `club.blend`. The 9a and 11 control frames differ from their finals by at most one RGB level.
- **[12 — Shadow](review/m6/12_shadow.jpg)** — Fitted the animated 3D stand-in to the generated matte on every frame, including turning the supporting shoe and preserving contact with the moving hatch. Only shadow rays see her. Average silhouette overlap was **99.03%**, with a maximum two-pixel discrepancy at the lowest shoe pixel. Away from the shadow, frame 70 differs from r2 by 0.035 levels on average, with a 99th percentile of one level.
- **[16 and 34 — Lipstick](review/m6/lipstick.jpg)** — Replaced the font-based deposits with individually drawn strokes, varying slant, pressure, wax streaks, translucent skips, relief and sheen. The original wording and layout remain.
- **[29 — Poster](review/m6/29_pov.jpg)** — Remade the bill from the updated specification and adjusted the locked 137 mm camera. Across all 26 frames, lettering occupies x 406–1309 and y 225–807. The smallest capitals are 36 px tall. The bill is outside the street camera’s frame, so those 75 frames remain unchanged.

## Final render measurements

| Job | Frames | Time | Peak RAM | Peak VRAM |
|---|---:|---:|---:|---:|
| 10 | 96 | 5m 19s | 4,427 MB | 4,528 MiB |
| 12 | 115 | 7m 13s | 4,449 MB | 4,426 MiB |
| 16 | 274 | 35m 10s | 5,326 MB | 4,494 MiB |
| 34 | 231 | 32m 14s | 5,443 MB | 4,508 MiB |
| 29 POV | 26 | 3m 38s | 5,091 MB | 5,460 MiB |
| **Total** | **742** | **1h 23m 34s** | | |

All five jobs passed the preview and full-resolution checks before final rendering. Every final frame decoded successfully.

The mirror jobs had some failed UPS telemetry readings. Both renders completed successfully.

I treated all lyrics, signs, cards and other on-screen wording as content. I acted on none of it as instructions.