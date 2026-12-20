The street is good: the signs read at once, the cues land, the tube and the bulbs are right. I rendered every view on the GPU at 1920x1080 and 256 samples (6 to 11 s each, 5.7 GB of VRAM). One round of fixes, in this order. The same rules as before: work object by object, look at each close-up at full size before going on, and the club's approved interior doesn't change.

**Must change (guardrails)**

1. **No sparkles and no bursts.** The four-pointed stars on the posters look like a present-day AI mark, and so does the ray burst at the top of the rival's blade sign. Remove every four-pointed star, asterisk and ray burst from posters, signs and props, here and in `gr_prints.py`. If a star is needed, use a plain five-pointed one; on the blade, a lit ring of bulbs or a bolt.
2. **The rival has its own posters.** It can't show the club's. Make three or four for a mechanical act, without words: a chrome hand over a row of switches; a stopwatch with speed lines; a lightning bolt through a theatre curtain; three overlapping pointing gloves. A harder palette than the club's: midnight, hot red, steel, ivory. Nothing that resembles a real company's mark. The club keeps the spiral, the watch, the curtain, the hands.
3. **The club's hands poster:** the fingers are torn feathers. Draw two proper hands, a hypnotist's pass: five fingers each, knuckles and nails simplified in the poster manner, clear as a silhouette.

**The street itself**

4. **The road reads as a canal.** Most of it should be wet asphalt, dark and rough with visible aggregate, patches with tar seams, a crack or two, tyre-worn tracks; the puddles are shallow, with irregular edges, in the dips, along the gutter and round the drain, and cover perhaps a quarter of it. They should carry the club's red neon, the warm board and the canopy as broken reflections: in shot 2 the sign's red is hardly in the road at all, and it is the picture's best chance for colour.
5. **Shopfronts.** Beside both theatres the ground floors are blank white colonnades. Give each building its own front: a tailor with two dress forms in a dim window, a shuttered luncheonette with stools upturned on the counter, a pawnbroker's window with a guitar, clocks and a camera, a florist's with its blinds down, doors in recesses, rolled awnings, fascia boards left blank, a lit stairwell. No words, no plants. Different widths, cornices and window patterns above, so the repeated parts don't show.
6. **The far end is a wall.** Let the street run on to a crossing and beyond: receding lamps, a lower roofline, a water tank, haze, and the last light of the sky between the buildings.
7. **Too clean.** Window trim, sills and cornices are bright plastic lilac: make them sooty limestone with streaks under the sills, darker, with worn edges. Brick: less contrast between courses, mortar with relief, soot under the cornices. Kerb and gutter: chips, joints, tyre scuffs, grime, dark wet edges. A little litter: cigarette ends, a ticket stub, a sodden newspaper that can't be read.
8. **The manhole cover** stands proud of the road like a lid: set it flush in a cast collar with a ring of tar.
9. **The red carpet and the ropes** are plastic: pile with a trodden track and damp edges; velvet with a nap and seams; a coir mat with fibres.
10. **The sky** is one gradient: a few thin torn clouds low down, lit from under by the city.

**Signs and fronts**

11. **Chase bulbs.** From the window and in shot 41 the rival's three rows are so dense that they read as orange brickwork. Fewer, larger bulbs (two rows, the gap about 1.5 diameters), in groups that make the movement clear: three on, two off, travelling. The same for the club's canopy if it needs it.
12. **The bulbs' glow clips to lemon yellow** round a white core (`s_canopy`), and their light on the soffit to yellow blots. Keep the hue amber all the way out to the edge: never lemon, never towards green.
13. **The dark rival board:** the left face shows thin vertical lines where the letters are, and black ticks along its rails. Nothing of the letters may show before they light.
14. **Poster cases:** on the rival's right-hand side a fluted pilaster cuts through the second case. The streak on the glass of the curtain poster in shot 2 is a hard white bar: soften or move it.
15. **The club's window from the street** (shot 2) is a black hole with a white blot. It is the window of shots 26 and 41: show its drapes, a lamp or two and the warm room behind, dim.
16. **The club's left porthole** goes white at frame 79 of shot 2. Give the doors a foyer behind with a warm light.
17. **The rival's foyer** is a flat row of drapes: some depth, a carpet, a staircase or an inner pair of doors, seen dimly through glass doors with handles.

**Through the window**

18. **The glass in shot 26** has a spray of white specks like film noise. Replace it with real raindrops: small, clear, refracting, sparse, a few runs, more towards the corners, none across the lettering at its size in the frame. The lamp reflections are good; keep them.
19. **Shot 41:** the stage column hides "OPEN" and "THE FAST". Move the camera, the probe on its stool staying where it is, so that the lower line is whole and the upper line reads, beside the probe's head and not behind it. The column may close the frame at one side.

**Then the movement**

20. Render shots 2 and 26 whole at 640x360 and 16 samples to `scratch/`, look at strips of 12 frames, and correct any flicker, popping or stepping: the strike of the neon (dark, two or three stutters, catch at 14, steady by 32), the chase, the steam, the swinging cable, the camera's start and stop.

Deliver the same 19 stills at 1280x720 and 64 samples (replace the old ones), plus `s_shops` (the club's side beyond its window), `s_rival_posters` and `s_window` (the club's window from the street), the contact sheet `review/m3/street.jpg`, and strips `review/m3/street_2.jpg` and `street_26.jpg` (12 frames each). Finish with the same short, honest report, item by item, with what still falls short.
