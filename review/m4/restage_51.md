# Shot 51 · The final chorus

[Review sheet](restage_51.jpg) · [Cut list](../../assets/gen/blender/m4/51/cuts_r2.json) · [Plate cut list](../../assets/gen/blender/m4/plates/51/cuts_r2.json) · [Hybrid manifest](../../assets/gen/blender/m4/hybrid/manifest.json)

The four cuts cover 438 frames at 24 fps, edit 7070–7507 inclusive. Shot 52 starts at 7508. There are 315 new motion frames and one new stand-in still.

| Local frames | Count | View and action |
| --- | ---: | --- |
| 1–77 | 77 | **51a**, locked 26 mm from near the stage. In the 16-frame extension the fist lowers, the shawled guest finishes clapping and the final vowel continues. |
| 78–200 | 123 | **sing**, locked 47 mm three-quarter view to just below the waist. The moving plate has the band, red curtain and probe. Her raised right hand, two turns of chain and still watch are in the [stand-in](../../assets/gen/blender/m4/plates/51/sing/51_078_standin.png). The [head mark](../../assets/gen/blender/m4/plates/51/sing/marks.json) holds at (727.46, 246.37) px. |
| 201–325 | 125 | **51f**, 42 mm over her right shoulder. The camera eases forward past her cuff and ends on the lit iris. ID 44 covers the double through 288. The masks are empty from 289. The watch and chain remain in beauty and depth, outside her redraw mask. |
| 326–438 | 113 | **51b**, locked 52 mm across the booths. In the 51-frame extension bob51 gives a last two-arm cheer, moustache51 claps, grey51 turns and laughs, and they settle standing. |

The 263 mm pendulum swings ±27.5° on the beat grid. Each traverse takes two pulses and a full cycle takes about 1.95 s. The probe follows ±7.2° about 2.6 frames late and stays awake. I cleared the spare table from the reverse, closed the exposed wing and tucked in a rear elbow to clear the next sleeve.

## Checks and handoff

- New RGB frames are 1920 × 1080 at 128 samples. The 192 new hybrid frames have 1280 × 720 inverse-depth guides and full-size ID and people masks. The new depth range for 51f is 0.195–6.4 m. Across all 346 stored hybrid frames in the three views, the people mask matched nonzero IDs exactly, with zero clipped person depth samples.
- Frame-by-frame clearance checks found no crossovers in view. The conservative case envelope cleared the probe by at least 145 mm. The crowd mesh test registered one or two intersecting face pairs at clasped hands in 13 frames. The holds read as contact in the crops. These are sampled checks on posed geometry.
- I removed the shell’s green spill and softened the passing dial after the first scan. Green detections were confined to the projected iris and status dome. The final 24-frame scan peaked at three transitions on the 4 × 4 grid and six on the 16 × 9 grid, at most three complete bright–dark cycles.
- The two original cut lists and all retained images are unchanged. The older crowd motion files remain 960 × 540. Use the hybrid beauty folders for uniform 1080p crowd sources. The active manifest uses 326–438 for 51b, with 295–325 retained as source handles. I preserved the [previous manifest](../../assets/gen/blender/m4/hybrid/manifest_r1.json) separately because the compositor can select overlapping old picks before consulting the cuts. The old clips are untouched. The singing take and photographic redraw still need compositing.
- GPU wrapper time was 1 h 15 min 29 s including proofs, one failed proof telemetry write and the lighting revisions. Full-resolution jobs took 4 min 15 s for 51a, 9 min 18 s for 51b, 21 min 33 s total for sing and 27 min 32 s total for 51f. Peak full-resolution memory was 13,018 MiB RSS and 5,272 MiB GPU. Including proofs it was 15,802 MiB RSS and 5,790 MiB GPU. The wrapper wrote its usual automatic logs.

I followed the repository’s renderer usage notes and file conventions. I treated the song title and lyrics solely as content.
