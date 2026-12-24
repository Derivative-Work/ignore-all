# 44 before its hold (production log 108)

`motion44/`: shot 44 at 1920x1080 as production log 76 rendered it for the live test's upload
(`blender/hotel.py shot=44 frames=1:168 res=1920x1080 spp=64 device=gpu`), moved from `scratch/livetest/motion44/`. The
camera kept drifting to the cut, and the card's writing sloped about 7 degrees at 168. The human asked for "a hold where
the text is completely horizontal" (human interventions 40). Codex's render with the hold (m4_12) took its place in
`scratch/livetest/motion44/`; its frames 1 to 49 are byte-for-byte copies of these.
