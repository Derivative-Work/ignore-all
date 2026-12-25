# 7's and 36's takes from the first wide-mask stills (production log 116)

The wide-mask stills picked for 7 (`m4_7w` s104) and 36 (`m4_36w` s104) in production log 114 were wrong. 7's drew a
rounder face with a soft nose and dark burgundy hair. 36's lost the top of her head into the curtain, and its takes
carried that as a red patch over her hair, or a younger face where it grew back. New items `m4_7w80` and `m4_36w80`
(denoise 0.8, her face described in the prompt) gave the picks `m4_7w80` s102 and `m4_36w80` s101. These takes, made
from the old stills, moved here so the new runs, which skip what exists, make new ones.

- `clips/m4_7/`, `clips/m4_36/`: the LTX takes (seeds 100 to 103) with their SAM mattes, from `assets/gen/clips/`.
- `comp/`: their composites, from `assets/gen/m4/comp/`.
- `review/`: their review videos, from `review/m4/`.
- `review/comp_7.jpg`, `review/comp_36.jpg`: their contact sheets as production log 115 kept them in `review/m4/her_wide/`, which now holds the new takes' sheets.
