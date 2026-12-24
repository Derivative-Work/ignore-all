# Her composites on SAM's mattes (production log 110)

The picked takes' composites as they were at the M4 gate (production logs 106 and 107), laid through SAM 3.1's hard
masks (closed, holes filled, 7 cut to her trousers, eroded 1 px, feathered 1.5 px). The human found the masks rough,
most of all in 7, 8, 47 and 50, and asked for Codex to make them (human interventions 40). Codex's mattes
(`scripts/codex_matte.py`, `assets/gen/m4/matte/`) replaced them; `scripts/m4_composite.py comp` made these takes again.

- `comp/<take>/`: the frames, moved from `assets/gen/m4/comp/`, for m4_4_720p_gated_s100, m4_7_s101,
  m4_8_720p_gated_s100, m4_12_s101, m4_15_720p_gated_s100, m4_23_720p_gated_s100, m4_29_s100, m4_29_720p_gated_s100,
  m4_36_s100, m4_47_720p_gated_s100 and m4_50_720p_gated_s100.
- `review/<take>_move.mp4`: their review videos, moved from `review/m4/`.
