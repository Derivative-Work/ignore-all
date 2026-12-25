# 51's watch cut (51f) from one key: her head lost in the push-in (production log 120)

The human: "One of the 51 cuts still has the mask issue I'm talking about. It looks like the hypnotist's face got cut
off entirely." (human interventions 44). In the watch cut (51f, shot frames 201 to 325) the camera pushes forward past
her right shoulder toward the lens. Blender's stand-in keeps her head in the frame's top-left corner until about 257,
but all four LTX takes made from the one key at 201 turned it into dark hair or a band member from about 236, so the
composite showed a dark shape where her head is. 51f is now made in two segments, from keys 201 and 241.

- `clips/`: the four LTX takes `hyb_51f_s100` to `s103` (125 frames from key 201) and their own SAM mattes
  (production log 119), from `assets/gen/clips/hyb_51f/`.
- `hybrid/`: their composites `s100` to `s103` and the pick `s100-own`, from `assets/gen/m4/hybrid/51f/`.
- `comp/m4_51_720p_gated_s102/`: the whole of 51 as cut (its frames 201 to 325 are `s100-own`), from
  `assets/gen/m4/comp/`; remade with the new watch cut.
- `review/`: the review videos, from `review/m4/`.
- `hyb_51f_k241_warp_direct.png`, `hyb_51f_k241_warp_chain.png`: key 241 as key 201's pick moved by Blender's motion
  (`m4_hybrid.py warp`, DIS in one step; and frame by frame, `scratch/n44/chainwarp.py`). Both pulled the band's dark
  silhouette behind her into her head, so key 241 is redrawn instead.
