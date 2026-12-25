# 51's singing takes, driven by the wrong seconds of the song (production log 119)

The human: "51 is not lip synced when face is visible" (human interventions 43). `scripts/lipsync_test.py` cached its
cut of the song under the clip's id alone (`audio/test/lipsync_m4_51_lead_gated.wav`) and skipped the cut when the file
existed. The cache was made on 2026-12-23 for the eight-cut 51, song 295.792 to 303.958 s (8.166 s); when 51 was
restaged (production log 112 and 113) its config moved to 292.792 to 297.917 s for the singing cut (78 to 200), but the
old clip was used. So every take here sings the song from 3.0 s later than where the composite lays it, and is 205
frames (8.2 s) long. The cache is now named for its span and checked against it.

- `longcat/`: the four takes `m4_51_720p_gated_s100` to `s103` (from `m4_51sw80_s100`), with their SAM mattes and song
  previews, from `assets/gen/lipsync/longcat/`.
- `comp/`: their composites, from `assets/gen/m4/comp/`.
- `matte/`: Codex's matte of the pick, s100 (production log 117), from `assets/gen/m4/matte/`.
- `review/`: the review videos, from `review/m4/`, and Codex's sheet `mattes_51.jpg`.
- `audio_test/`: the stale cut, from `audio/test/` (lead, gated lead, song).

The takes from 51's earlier narrow-mask still, driven by the same stale cut, are in `archive/m4/her_narrow_masks/longcat/`.
