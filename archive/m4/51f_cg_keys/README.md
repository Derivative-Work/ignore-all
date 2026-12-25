# 51's watch cut (51f): the keys that kept the render's look, and the tests that replaced them (production log 122)

The human: "she also looks CG outside of the reflection" (human interventions 46). 51f's keys were drawn at denoise
0.75 over Blender's frame; from behind, most of what FLUX redrew was the stand-in's plain jacket, and they kept its waxy
skin, smooth shading and fleck. The keys are now drawn at 0.85 with the singing take's photographed still as image 2.

- `stills/hyb_51f/` (s100 to s107; s104 was the pick) and `stills/hyb_51f_k241/` (s100 to s103; s103 the pick): the old
  keys, from `assets/gen/stills/`.
- `clips/`: the old LTX takes `hyb_51f` and `hyb_51f_p2` s104 to s107 and their own SAM mattes, from
  `assets/gen/clips/`.
- `hybrid/`: their composites (s104-own to s107-own; s105-own sent in production log 120) and `s105-carry-own`, the
  pick sent in production log 121 (over m4_19's beauty, with the stand-in in the glass), from `assets/gen/m4/hybrid/51f/`.
- `review/`: their review videos, from `review/m4/`.
- `tests/a1/`: the first new takes (key 201 s110, key 241 s109; seeds 108 to 111) carried from the old anchors. A ghost
  second hand at 229 to 235 where LTX's closed fist (221) and key 241's open fingers crossfade.
- `tests/k241_s109/`: the same takes, their composites with anchors every 5 to 6 frames (s109, s111): the ghost hand
  gone, but key 201's bob dissolves into key 241's upswept hair at 236 to 241. The takes and mattes are here too.
- `tests/nocarry/`: the final takes (key 241 s110; seeds 112 and 115) composited without the carry, for the baseline:
  people change 4.09 and 4.04 against Blender's 1.04.
- `tests/k241_s110/`: the final takes' other composites (s112 to s114), not picked.
