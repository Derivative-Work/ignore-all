# 15b's motion takes on the four-digit key (production log 104)

`hyb_15b/` (s100-s105) and `hyb_15b_p2/` (s100, s101): every take of 15b's two segments made on the key at frame 81 as it
was picked, `hyb_15b_k081_s100`, which FLUX drew with a thumb and three fingers where Blender's hand has four (the ring
finger missing). Segment 1 ends on that key and segment 2 starts from it, so every take lost the ring finger as it came
to 81 (75-80; human interventions 37), and segment 2 carried the hand on without it. The key is now
`hyb_15b_k081_s101` (thumb and four fingers), and both segments are made again under the same names; these were moved
here because scripts/m4_guided.py skips a take whose file exists. The composites of s102-s105 on the old key stay in
assets/gen/m4/hybrid/15b/ (m102-100 ... m105-100).

`comp_s100/`: the composite that was picked (s100 on both segments, the old key), moved here so the remade s100 does not
overwrite it; its review videos are `review/m4/hybrid_15b_s100old.mp4` and `_full.mp4`.
