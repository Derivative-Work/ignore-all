# 51 in eight cuts: the generated pieces (production log 113)

What production logs 100, 101, 105 and 106 generated for 51 as it was at the M4 gate, in eight cuts of about two
seconds: the crowd, the watch, the lens, her face, the watch, the lens, the crowd, the watch. The human found it
"unnatural as a whole" (human interventions 40) and chose the restaging in four cuts (human interventions 41; Codex m4_15,
production log 112). These moved here so the new runs, which skip what exists, make the new pieces.

- `stills/hyb_51b/`: 51b's first-frame redraws at frame 295, from `assets/gen/stills/`. 51b now starts at 326, from a
  new key.
- `clips/hyb_51a/`, `clips/hyb_51b/`: their LTX takes (51a 1 to 61, 51b 295 to 387), from `assets/gen/clips/`.
- `hybrid/51a/`, `hybrid/51b/`: their composites, from `assets/gen/m4/hybrid/`.
- `longcat/`: her four LongCat takes for the face cut (shot frames 150 to 345), with their SAM mattes and song previews,
  from `assets/gen/lipsync/longcat/`.
- `comp/`: those takes' composites, from `assets/gen/m4/comp/`.
- `review/`: their review videos, from `review/m4/`.
- `lipsync_m4_51.json`: the LongCat config they were made from, a copy of `config/lipsync_m4_51.json` before
  `scripts/m4_lipsync_configs.py` wrote the new one.

The watch clips 51c, 51d and 51e, the lens and face plates and the old cut lists stay where they were; the new cut
lists (`cuts_r2.json`) leave them out.
