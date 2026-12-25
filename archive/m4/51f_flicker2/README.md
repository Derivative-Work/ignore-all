# 51f's carry tried again on s115 (production log 123)

Human interventions 47: "Better, but now she has the same flickering that's been fixed several times before". Each
folder is one composite of 51f's take s115 (`scripts/m4_hybrid.py comp 51f --seeds 115`, run by
`scratch/n46/anchor_test.py`, which set `config/hybrid.json` 51f's `"carry"` for the run and put it back), moved here
from `assets/gen/m4/hybrid/51f/s115-carry-own/` with its review videos from `review/m4/`. Frames 201 to 325.

- `dense/`: the composite sent in production log 122 (anchors LTX 209, 215, 221, 226, 231, 236, key 241, LTX 251, 262,
  273, 284, carried by Blender's motion).
- Carried by Blender's motion, linear crossfades: `A/` (LTX 209, 221, key 241, LTX 262, 273, 284), `B/` (key 201, key
  241, LTX 262, 284), `C/` (LTX 209, key 241, LTX 265, 284).
- `Am/`, `Cm/`, `Dm/` (D: LTX 209, key 241, LTX 284): each pair of anchors' pictures moved partway onto each other by
  DIS flow before the crossfade (`"morph"`, a test option taken out of the code again). `Am2/`: A again with that flow
  at quarter size and smoothed 32 px. `Am2/` was moved into `Am/`'s folder and its videos replaced `Am/`'s (lost, as
  `CL/`'s); the frames were separated again.
- `Af4/`, `Ef4/` (E: A with LTX 231 and 251), `Af8/`: each anchor held and the crossfade made over 4 or 8 frames
  mid-gap (`"fade"`, taken out again).
- `AL/`, `CL/`: carried by LTX's own motion (`"track": "ltx"`). `CL/`'s review videos were lost: the next run (`CLj/`)
  was moved into its folder and its videos replaced them; the frames were separated again.
- `CLj/`: as `CL/`, the step across LTX's join at 241 taken from Blender's motion (taken out again).
- `CLs2/`: as `CL/`, the positions settled about the join over 2 frames (`"settle": 2`): the one picked, the same as
  `assets/gen/m4/hybrid/51f/s115-carry-own/` pixel for pixel.
- `sheets/`: frame-by-frame sheets of 226 to 241, her head above her hand (`seq_<name>.jpg`; `seq_Am_fine.jpg`, of
  `Am/`, and `seq_Am2.jpg` every second frame, with 268 to 282).
