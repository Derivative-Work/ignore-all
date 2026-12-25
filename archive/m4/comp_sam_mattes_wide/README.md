# Her composites of the wide-mask takes on SAM's mattes (production log 117)

The nine takes picked from the wider masks (production logs 115 and 116; human interventions 42), composited through
SAM 3.1's hard masks while Codex's mattes were still to come. Codex matted them (`scripts/codex_matte.py`,
`log/codex/m4_17_mattes_wide_answer.md`), and `scripts/m4_composite.py comp` made them again.

- `comp/<take>/`: the frames, moved from `assets/gen/m4/comp/`, for m4_4_720p_gated_s102, m4_7_s101,
  m4_8_720p_gated_s103, m4_12_s101, m4_15_720p_gated_s100, m4_23_720p_gated_s100, m4_36_s102, m4_47_720p_gated_s100
  and m4_51_720p_gated_s100.
- `review/<take>_move.mp4`: their review videos, moved from `review/m4/`.

7's and 51's were laid over the hybrid composites from before the edge-row fix (`archive/m4/hybrid_edge_rows/`).
