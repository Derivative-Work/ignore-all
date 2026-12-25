# Her takes from the stills drawn through the narrow masks (production log 114)

Her stills for 4, 7, 8, 12, 15, 23, 36 and 47 were drawn through redraw masks from `scripts/m4_masks.py` at its default
grow (0.03 of the height), which hugged the stand-in. FLUX fitted her inside them, her elbows folded into her sides; in
47 her right elbow is gone (human interventions 42). The stills are drawn again through masks grown 0.09
(`<shot>_001_wide.png`, items `m4_<shot>w`), and these takes, made from the old stills, moved here so the new runs, which
skip what exists, make new ones.

- `longcat/`: the LongCat takes of 4, 8, 15, 23 and 47 (seeds 100 to 103), with their SAM mattes and song previews, from
  `assets/gen/lipsync/longcat/`; and 51's two (s100, s101, production log 113), from `m4_51s`, never composited.
- `clips/m4_7/`, `clips/m4_12/`, `clips/m4_36/`: the LTX takes of 7, 12 and 36 with their SAM mattes, from
  `assets/gen/clips/`.
- `comp/`: those takes' composites, from `assets/gen/m4/comp/`.
- `matte/`: Codex's mattes of the picked takes (production log 110), from `assets/gen/m4/matte/`.
- `review/`: their review videos, from `review/m4/`.
- `configs/`: `config/lipsync_m4_<shot>.json` for 4, 8, 15, 23, 47 and 51 before `scripts/m4_lipsync_configs.py` pointed
  them at the new stills.

29 and 50 keep their takes: 29's lip-sync still (`m4_29c`) was drawn through a generous mask from its composite, and 50's
still through the wider mask is nearly the same picture as the old one.

Added in production log 117: Codex's sheets of its mattes of the old takes (`review/mattes_<shot>.jpg` for 4, 7, 8, 12,
15, 23, 36 and 47) and its report (`review/mattes_report.md`, which also covers 29 and 50), from `review/m4/`, so its
run on the new takes writes new ones. `review/m4/mattes_29.jpg`, `mattes_50.jpg`, `mattes_before.jpg` and
`mattes_ab.mp4` stay where they were.
