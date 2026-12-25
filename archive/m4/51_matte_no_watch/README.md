# 51's SAM mattes without the watch (production log 115)

51's four LongCat takes (batch `m4_her_wide`, from `m4_51sw80_s100.png`) hold the pocket watch out on its chain, the
watch hanging a hand's length below her fingers. `scripts/m4_composite.py matte` kept a prop only if it touched her
(grown 12 px) in the first frames; the watch did not, so SAM's mattes kept her hand and dropped the chain and the
watch, and the composites showed her holding nothing. The matte step now looks for "gold chain" too, and in 51 keeps a
prop that starts within 150 px of her and is under 2% of the frame. The takes stay; their mattes, composites and
review videos moved here so the matte step, which skips what exists, makes new ones.

- `longcat/`: `m4_51_720p_gated_s10[0-3]_matte.npz`, from `assets/gen/lipsync/longcat/`.
- `comp/`: their composites, from `assets/gen/m4/comp/`.
- `review/`: their review videos, from `review/m4/`.
