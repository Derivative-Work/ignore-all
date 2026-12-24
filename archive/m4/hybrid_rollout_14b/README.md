# 14's second motion, from a stale input (production log 103)

`scripts/m4_guided.py` cached each first frame's crop under its pick's file name and skipped it when present. 14's far pass
was made again under the same name (`hyb_14_far_s102`), so batch E's takes started from the old crop and came out the
same as `hybrid_rollout_14a`'s. The script now writes the crop every time; batch F made 14 again.

- `clips/hyb_14/`, `comp/14/`, `review/`: batch E's takes, composites and review videos.
- `stale_input_hyb_14_far_s102.png`: the cached crop that went in.
