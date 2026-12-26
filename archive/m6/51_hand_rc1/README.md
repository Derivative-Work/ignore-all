# 51's watch cut as in rc1: holes in her hand from 241 to 275 (production log 141)

Human interventions 55: "the hypnotist's hand at the pocket watch scene seems to have regressed with the upscaling".
Moved here from where rc1 (production log 140) took them, so that the composites made again after the fix do not overwrite
them:

- `hybrid_51f/s115-carry-own/`: from `assets/gen/m6/hybrid/51f/s115-carry-own/`, `scripts/m4_hybrid.py comp 51f --hd
  --seeds 115` (production log 139). 51f's carry ("track": "ltx", "rigid_after": 241) measured LTX's motion on SeedVR2's
  1920x1056 frames. Up to 240 the result matches M4's to about one level. From 241, where each step is one homography
  fitted to the DIS field, the fit came out otherwise on the sharper frames. The carried hand no longer met its outline,
  and Codex's plate of the room showed through jagged holes in her hand where the chain crosses it (258, 265), with a
  loose piece of skin beside it at 258.
- `comp/m4_51_720p_gated_s102/`: from `assets/gen/m6/comp/`, `scripts/m4_composite.py comp 51 --hd` (production log 139):
  her take in the face cut, over the frames above in the watch cut.
- `review/`: their review videos, from `review/m6/`.
