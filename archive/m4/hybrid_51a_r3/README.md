# The hybrid on 51a, round 3 (the hands, m4_08)

Production log 96: the hybrid on Codex m4_08's 51a passes (the hands fixed, the arms not). The agent passed it; the human
did not: "check the hands and arm positions in that shot you just sent me -- they're not reading right at all" (human
interventions 35; decisions 43). Moved here before round 4, on Codex m4_10's passes with the arms posed again, because the
generators skip takes already on disk.

- `stills/hyb_51a/`: tier 1, s100–s103 (picked s100). `stills/hyb_51a_far/`: tier 2, s100–s102 (picked s102).
- `clips/hyb_51a/`: the depth-guided motion, s100–s103.
- `comp/51a/`: the composites, s100–s103. `review/`: the review and full-size videos (`hybrid_51a_s100_full.mp4` is the
  one the human saw).
- `masks/`: the near and far masks. `inputs/`: the first frame and depth the motion step cached.

The passes these were made from are in `../hybrid_passes_m4_07_08/51a/`.
