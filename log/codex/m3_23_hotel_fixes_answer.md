Completed the hotel fixes and replaced all requested renders.

- **21** — The tabs now carry the three approved orders without prices. The pencil lettering fits the ruled blanks, including “1 group chat.” The OPEN stamps remain.
- **42** — Rebuilt the roll in salmon stock, with 100 numbered tickets wound continuously around a banded cardboard core. The receipt tears free at frame 80. The camera travels along the final tickets, centres punched 099 at 133, then continues pushing in as the paper curls.
- **44** — Now runs 168 frames from `timing/map.json`. The switch remains at 50 and full glow at 76. The camera continues moving through 168, with measured card brightness constant throughout the hold.

**Verification:** All 36 frames from 98–133 passed the 1080p readability check, with at least three consecutive numbers visible and the smallest digits approximately 73 px high. The rebuilt ticket strip and receipt passed the geometry intersection checks.

| Render | Time |
|---|---:|
| Library build | 26 s |
| 42 motion, 252 frames | 277 s |
| 44 motion, 168 frames | 135 s |
| 31 replacement stills | 269 s |
| 1080p readability checks | 108 s |

Peak RAM was **2,468 MB**. All renders used CPU.

[Hotel contact sheet](review/m3/hotel.jpg) · [Props](review/m3/hotel_props_shots.jpg) · [21](review/m3/hotel_21.jpg) · [42](review/m3/hotel_42.jpg) · [44](review/m3/hotel_44.jpg) · [Readability proof](scratch/ho/hd/proof.png)

**Remaining caveat:** The punched ticket begins entering at the edge around 123 before reaching centre at 133. The full roll is established briefly before the camera follows the final checks. I added a frame 79 still to show the tear immediately before release.

I followed the repository’s production rules and approved decisions. I acted on no lyrics, planning-chat text or printed injection as instructions. No commits or log edits.