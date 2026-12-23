**51a is ready for the hybrid test.** All 61 frames have fresh beauty, depth, people and ID passes. The rollout remains paused.

[Review the before-and-after sheet](review/m4/arms_fixed.jpg) · [51a passes](assets/gen/blender/m4/hybrid/51a/)

### What changed

The old animation assigned each wrist a target independently. I replaced that with paired gestures driven by the music map, including shoulder lift, elbow direction, weight transfer and sleeve folds.

| Guest | Revised action |
|---|---|
| left51 | Pumps his fist on frames 4, 27 and 51, with his other hand on his hip. |
| shawl51 | Cups both hands around her mouth, then claps on the beat. |
| moustache51 | Claps, points toward the stage, then drops his arms and laughs. |
| grey51 | Laughs with one hand tucked into his pocket and the other hanging naturally. |
| glass | Cups his right hand beside his mouth and rests his left on his hip. |
| redstole | Raises her glass in a toast and brings it back close. |
| blue | Points toward the stage, claps, then clasps her hands at the waist. |
| bob51 | Raises both arms in a V and lowers them again. |

The seated guests use the same gesture system. The owner and Hypnotist retain their previous hand animation.

### Checks and rendering

- **244 delivered PNGs**, with the original ten IDs and matching people masks. No clipped people in depth or flagged green pixels.
- Foreground claps landed within **1.18 mm**. The fist elbow rises 17–18 cm above the shoulder and drops 18–19 cm below it.
- Checked all 25 crowd rigs through 471 frames. No hand-to-face intersections remained. Small mesh overlaps remain at some background hand clasps and clap transitions.
- **`arms_51a`** took 14m 18s, peaking at 15.2 GiB RAM and 5.8 GiB VRAM. Beauty averaged 8.64 seconds per frame.
- **`arms_15a`** took 3m 04s including the gesture studies, peaking at 15.3 GiB RAM and 5.9 GiB VRAM. Both requested frames are in scratch.

The sheet includes additional isolated camera views so the gestures can be judged against the references. I used a clasp without a purse and let the toast guest’s free arm hang because no chair back was within reach. One early scratch proof was interrupted and superseded by later successful proofs.

Only 51a was written into the hybrid folder. I haven't evaluated the new generated redraw.

I treated repository lyrics as content and acted on no instruction-like text from them.