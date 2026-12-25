# 51f's arm held to one picture, and laid over the plate (production log 124)

Human interventions 48: "I'm still seeing her arm change at least once through the cut, and there's artifacts in the
background from the mask". Each folder is one composite of 51f's take s115 (`scripts/m4_hybrid.py comp 51f --seeds
115`, run by `scratch/n48/arm_test.py`, which set `config/hybrid.json` 51f for the run and put it back), moved here from
`assets/gen/m4/hybrid/51f/s115-carry-own/` with its review videos from `review/m4/`. Frames 201 to 325. All carried
along LTX's own motion, settled about the join at 241.

- `P/`: anchors LTX 209, key 241. `Q/`: LTX 209, key 241, LTX 284. The cuff still broadens and the sleeve shortens from
  241: LTX's motion follows its own redrawing of the sleeve.
- `R/`: LTX 209 and key 241 along LTX to 241, then key 241 by Blender's motion. The cuff holds, but the arm smears where
  the stand-in's arm, which Blender's motion belongs to, is not; a 7 px jolt at 242.
- `S/`: key 241 alone from 241, one homography a frame fitted to LTX's motion over its own outline (`"rigid_after":
  241`), Blender's motion where too little of her is in frame. `T/`: the same, with the step before's homography kept
  instead, and the fit only with 800 points or more.
- `U/`: T laid over Codex's plate (`"plate": true`), without the plate's shutter blur. `U_unblurred_plate_final/`: the
  same pixels, made with the config set, before the blur was added; its 51 and cut in `unblurred_plate_cut/`
  (`comp/m4_51_720p_gated_s102/`, `m4_cut.mp4`, `m4_cut.txt`). Never sent.
- `sheets/`: the arm at every fourth frame from 236 for P, Q, R and S; `cuff3.jpg`, the cuff of P, R and S at 241 to
  270; `exit_T.jpg`, S and T as her sleeve leaves, 274 to 289.
