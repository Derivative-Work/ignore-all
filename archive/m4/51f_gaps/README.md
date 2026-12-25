# 51f under the plate: filling where the carried outline misses her (production log 125)

Human interventions 49: "Now parts of her, most notably her face, disappear mid shot". Composites of 51f's take s115
(`scripts/m4_hybrid.py comp 51f --seeds 115`), moved here from `assets/gen/m4/hybrid/51f/s115-carry-own/` with their
review videos from `review/m4/`.

- `n48_sent/s115-carry-own/`: production log 124's, as sent: she is laid over the plate by the carried outline alone,
  and the plate shows through her jaw and neck (224 to 236) and her lower back (255 to 268).
- `fill_hard/` (the frames at the folder's top level): where SAM's outline and Blender's people both have her and the
  carried outline does not, LTX's own frame, switched hard: a dark line down her jacket where the carried picture's own
  torso edge meets it (`sheets/back_fill.jpg`, `face_fill.jpg`).
- `ramp/`: the same, the carry fading into LTX's own over 20 px: the line goes (`sheets/back_ramp.jpg`), but LTX's own arm
  and hand come back in thin slivers along her sleeve and round her hand, where the carried arm and LTX's differ by a few
  px (`sheets/ramp_changed.jpg`, how often each pixel differs from `n48_sent`; `sheets/cuff_check.jpg`). Never sent.
