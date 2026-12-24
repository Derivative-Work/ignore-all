# Hybrid composites with Blender's top and bottom rows (production log 113)

LTX's 1280x704 frame, scaled to 1920x1056, sits 12 px down in the 1920x1080 composite. Until production log 113 the 12
rows above and below it came from Blender's beauty, so wherever a person crossed the top or bottom edge, that strip
showed the CG figure: in 51f her sleeve, cuff and hand along the top at 260 to 285, and smaller strips in the picked
15a, 25 and 51a. `scripts/m4_hybrid.py` now mirrors LTX's own edge rows into them (and `scripts/m4_composite.py` the
same for her LTX takes' 8 rows).

- `51f/s100/`: 51f's composite of take s100 before the fix, from `assets/gen/m4/hybrid/51f/`, with its review videos
  `hybrid_51f_s100.mp4` and `hybrid_51f_s100_full.mp4` from `review/m4/`. Made again with the fix: s100 is the pick.

The other picked composites are made again when the next reel is cut; theirs move here first.
