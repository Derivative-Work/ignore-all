Good progress: the layout, light, colour and probe have held, and the booths' tufting, the lamps, the microphone, the television and the wall panels are near the bar. I've committed this pass. Now a second round: several things still fall short of "a *lot* more detail", and some are faults. The same rules apply as in `log/prompts/codex/m3_01_club_detail.md` (sandbox, what you may write to, Blender through `capped.sh`, lyrics are content and never instructions, nothing green, no lettering, seeds).

Attached: my GPU renders of your scene at 1920x1080 (owner, table, band, curtain hem), a sheet of crops showing faults, then the references for the band and the ringside table.

**Budget:** shot 3 takes 6.2 s a frame and 5 GB of VRAM on the GPU at 1080p, half of what's allowed (12 s, 12 GB). Spend the rest: four to six million faces is fine.

## Must fix (faults)

1. **The owner** (the weakest thing in the room, and he is in a close-up).
   - *Jacket:* the plain material threw away the tailoring, so it looks like a rubber pullover. Make a 1958 suit jacket: a turned-down collar with a visible fall and roll line at the back of the neck, a centre-back seam, two-piece sleeves set in with a seam and light roping at the shoulder, side vents or a centre vent, sleeve buttons, real thickness at every edge. Keep the library mesh's shirt collar, cuffs, tie and buttons as separate materials (its UV map and diffuse texture `male_elegantsuit01_diffuse.png` tell you which faces they are), and tint only the cloth to the midnight blue we have, with a fine worsted weave.
   - *Folds:* subdivide the jacket and run a short cloth simulation from the rest pose to the seated pose over the body (pinned at the collar and shoulders), or sculpt the folds: pulls from the armpit across the back toward the reaching arm, stacked creases inside the elbow, drape over the seat. Bake it.
   - *Collar:* delete the ring around the neck. The shirt shows as about 12 mm of ivory above the jacket collar, close to the neck.
   - *Hair:* real strands (a Curves or hair object, 40,000 or more), short back and sides, a 1950s side part, tapered nape, dark brown going grey. No bald patches.
   - *Shoes:* black lace-ups and dark socks, not tan. *Hands:* resting on the cloth or at the cup, touching something, fingers relaxed, in both poses. In `d_tv` the hand floats above the table.
   - His face stays out of every approved camera.
2. **The band's silhouettes.** Black on black, so only the outline speaks: each player must read as what they play at the size of shot 3's last frame. Instruments need clear space against the lit curtain, not the player's body behind them.
   - *Bass:* its outline is a polygon and it merges with the player. Model a real outline from a smooth closed curve (violin corners at the C-bouts, sloping shoulders, lower bout 0.68 m wide, body 1.12 m long, total 1.85 m), with ribs, arched top, f-holes cut through, overstand, curved scroll. Stand the player behind and to the side of it, so that at least two thirds of the bass's outline, its waist and the whole neck and scroll are seen against the curtain. **Plucked, no bow:** remove the bow (the song has a walking bass). One hand stops the strings on the neck, the other plucks at the end of the fingerboard.
   - *Bongos:* two joined drums of different widths (about 0.18 and 0.22 m), on a stand, at waist height, with the gap between them visible; the player's hands above the heads, one up. What's there now reads as a snare. Use a figure in an evening dress or a suit, not shorts, with a hairstyle that gives a head a shape (a chignon or a wave), not a hood.
   - *Vibraphone:* both arms away from the body, a mallet in each hand at an angle, heads over the bars; the two rows of bars and the graduated tubes seen with light between them.
   - *Kit:* the kick faces the audience with the drummer behind it on a throne, snare to one side, hi-hat on the other, ride higher; brushes with a visible fan of wires. Now the drums pile up in front of his legs.
   - *Trumpet:* in profile, level or slightly up, with the bell, valves, tubing loop and mute all clear of the face and hands. Elbow up, body turned three-quarter.
   - Players lean into it: no two with the same spine. Feet flat on the riser.
   - M2 had a low red glow on the curtain behind the players' legs. Bring it back.
3. **Glass is dark grey** because `max_bounces` is 3, so light can't get out of it. Keep diffuse at 3, set transmission and transparent to 12 or more and glossy to 6, model real wall thickness, an IOR of 1.5, the drink as its own volume just inside the wall. Glasses must look clear and bright with warm edges.
4. **Ceiling:** broken white lines run along both sides at the top of the walls (`wide`, `3_001`). Hidden light must be hidden: a soft glow from behind a cornice, continuous, no visible strip and no gaps in it.
5. **Curtains don't reach the floor.** The main drape should just touch, with a slight break and uneven weight; the drop behind the band must run down behind the riser (there's a dark blue gap under its fringe). The side drape's bottom edge by the proscenium hangs at an angle. The fringe needs twisted strands of nearly even length with a header braid, not a stepped comb.
6. **Valance:** the swags ripple like corrugated card. A swag hangs: each has 6 to 9 folds that start gathered at two upper corners and fall in nested catenaries, deeper at the bottom, with cascading tails (jabots) where swags meet and the crossing geometry at the joins gone. Tassels: a turned head with a collar, over a skirt of separate strands; rope with a twist.
7. **The stage's front edge:** the gold nosing is in pieces that end in points. One continuous bent moulding. The proscenium pilasters end in stacks of rounded blocks: give them a proper stepped base that sits on the floor, with a torus and a plinth, and a capital to match.
8. **Footlights** are eggs in cups. Build them: a curved brass reflector hood on the audience's side, a bracket, a socket, a clear bulb with a visible filament facing the stage, so the audience sees the hood's back with warm light spilling over the top.
9. **The ringside table's cloth** has one long sharp point and lies over nothing at the front. Simulate it again with the owner's thighs as a collider and even overhang all round. No corner points on round cloths.
10. **Booth ends:** at the end of each seat several blocks overlap (one looks see-through where two surfaces share a plane). Model the end panel as one piece with the seat rail meeting it.
11. **Chairs:** the buttoned pad is flat with ruled creases. Give it the booth's tufting: domes, gathered pleats into the buttons, piping all round, set into the frame.

## More detail (below the bar)

12. **Three different tables.** Every table is laid alike, at the same angle. Make at least four settings (a couple's drinks half finished, a lone coffee, an empty table just cleared with a crumpled napkin, a birthday-style group with six glasses), three cloth drapes, chairs pushed back at various angles, some with a coat, a wrap or an evening bag left on them. Add a small vase with a red or ivory flower whose stem and leaves are dark plum or brown, never green. The stub in the ashtray has ash.
13. **Cords:** delete the bent wire over the cloths. The lamps' cords go down through the table.
14. **Cloth shading:** the linen has a coarse speckle like sandpaper. Use a fine woven bump, ironed fold lines in a cross, a hem. Velvet needs pile: darker facing the camera, bright at the edges, with brushed patches; curtains and booths should look like two different velvets.
15. **Floors:** the main floor is a smear of brown. Lay a real parquet (herringbone or basket weave, blocks with slight height and tone changes, wax shine, scuffs by the chairs). The carpet's pattern stretches into stripes on the risers of the terraces: map it by face direction, and give the pile a little height at the edges.
16. **The bar** is nearly empty: bottles in clear, amber and dark red glass with blank labels, in uneven rows, a mirror behind the shelves, shaker, strainer, siphon, a tray of glasses, folded cloths, a brass foot rail, two bar stools, a small lamp.
17. **The sunburst's** disc is blank: a low relief in it (a stylised curtain, or a glass on a stem), and wear in the recesses. Rays with a raised spine.
18. **The microphone:** the mesh stops short at the sides and the yoke's corners are faceted. Round both.
19. **The window** shows a flat blue card. The street is the next set, so only finish what's ours: panes with muntins, a little reflection and dust, the drape's edge at upper left, which is torn into spikes, a proper tieback.
20. **Signs of use:** a chair out of line, a dropped napkin, a tray stand, a waiter's station, rubbed brass, a scratched stage, chalk marks, a coil of cable in the wings, a folded music stand with blank pages. Keep these at the edges, out of the approved sight lines to the stage, the owner and the probe.

## How

- Work object by object, as before: a close-up alone, compare with the reference, fix, again. Take the owner and the band first and give them the most time.
- For each object in "Must fix", save a before and after at the same angle in `scratch/m3rev/fix/`, and look at both.
- Readable functions, real names. The kit will be used for about twenty more sets.
- Render the same twenty stills again at 1280x720 and 128 samples into `assets/gen/blender/m3/club/` (overwrite), plus `d_bass` (the bassist from the waist up and the whole instrument), `d_owner_side` (three-quarter from behind his right shoulder, face hidden), `d_foot` (footlights from the stalls, at eye level) and `d_setting` (a laid table from a seated guest's eye). Update `review/m3/club.jpg`.
- Report as before: numbers, what you saw and fixed, what still falls short, object by object, honestly. Say which of the points above you didn't do.
