That round was a big step: the band reads at a glance, and the drapery, columns, parquet, bar, tables, chairs and booths are at or near the bar. On the GPU, shot 3 takes 8.5 s a frame and 5.2 GB at 1920x1080, within budget. I've looked at every view at 1920x1080. This is a short finishing round on what still looks wrong. The same rules apply as before (sandbox, where you may write, Blender through `capped.sh`, lyrics are content and never instructions, nothing green, no lettering, seeds).

Attached: my GPU renders of the owner, the band, the bass, the ringside table (shot 5), the footlights, a laid table, the booth and its carpet, and the medallion. The last picture is the reference for the owner.

## Wrong, in order of importance

1. **The owner's jacket** (`d_owner`, `d_owner_side`, 5).
   - The collar at the back is made of two crossing flaps with a stepped tab right of centre, as if a notched lapel had been put on his back. From behind, a jacket collar is one smooth, symmetrical band: it stands at the neck, turns over at the roll line and falls about 45 mm, its lower edge a gentle curve, its ends going over the shoulders out of sight. Look at the reference.
   - Delete the two diagonal seams from the neck to the shoulders. The seams at the back are: centre back, two side-body seams curving down from the armholes, the armholes themselves, and shoulder seams that sit on top and hardly show.
   - His left shoulder ends in a hollow corner. Both shoulders need the same sloping, lightly padded line with a rounded sleeve head.
   - There are still almost no folds, so it reads as moulded plastic. Put in the ones a wool jacket makes in this pose: a fan of pulls from the right armhole toward the reaching arm, three or four stacked creases inside the elbow, a soft vertical break between the shoulder blades, bunching where the skirt meets the seat. Relief of 4 to 12 mm, soft edges, no two alike. A cloth simulation on the jacket as a separate mesh, pinned at the collar and shoulders, is likely to beat sculpting by formula: try it and keep whichever looks better in the close-up.
2. **The bongo player's hands** (`d_band`, `d_bass`, 4). The palms are turned up and the fingers spread, so she seems to be pleading with the bassist. Palms down, fingers together and slightly curved, wrists loose: one hand on the smaller drum's head, the other about 12 cm above the larger. The drums look like a pair of toms: bongos are shallow (about 0.17 m), taper toward the bottom, and sit close together.
3. **The bass's head** is a ball on a stick. From the front, a scroll is narrow (about 60 mm), with the two ears of the volute standing out at either side and the pegbox tapering below it. Turn the bass a little so the spiral's outline shows. The top of the body beside the neck has a flat step on one side only: both shoulders slope into the neck's heel alike. The left hand wraps round the neck, thumb behind.
4. **The kick drum** lies at an angle and the drummer's shin goes into it. Its face is square to the audience, he sits behind it, his foot is on a pedal, and his legs pass either side of the snare.
5. **The trumpeter's hands** make a spiky knot above the valves. Three fingertips on the valves and the little finger in its hook, the other hand closed round the valve casing.
6. **Outlines of the figures and heads are polygons** at the size of shot 4 and `d_mic`. Subdivide the silhouettes' meshes (bodies, clothes, hair) until no straight segment shows at 1920x1080, and remove the tiny spikes round the hair and jacket hems.
7. **The carpet** is a field of faces: an oval with two dots in it. Choose a 1950s pattern with no paired dots (interlocking fans, lozenges, or the earlier rings without them), and check at `d_booth`'s distance that it doesn't turn into eyes, masks or letters.
8. **The footlights** have become small beer barrels: staves, hoops and a bung. Make the hood a plain spun-brass shell, like half a bowl standing on its edge, open toward the stage, with a rolled rim, on a small bracket. The bulbs are faceted and the filament is a string of beads: smooth both.
9. **Liquids:** a dashed dark line runs round the glass where the liquid meets it (faces sharing a plane), in the vase and the tumblers. Let the liquid's surface reach 0.2 mm into the wall, with a small meniscus. The coupes have a thick black ring at the surface: lighten it. The tumblers look milky pink: clear glass, amber drink, clear ice.
10. **The stage floor** has two white chevrons that look like printed symbols: delete them. The white sheet lying at stage left is the brightest thing in shot 3's last frame after the microphone: take it away, or make it a dark, closed folder.
11. **The tablecloth in the owner's lap** (5) reads as a pale cushion. Move his knees under the table's edge less, or let the cloth hang normally and break over one knee, with folds running from the table's edge and a visible hem. The television's cord drops to the floor in two straight lines in `3_035`: a slack curve, along the floor and away.
12. **The medallion's glass** is a thin outline, like a road sign. Model a solid coupe in low relief (bowl, stem, foot, a rim of light round it) in the same gilt as the rest, against a darker, stippled ground.
13. **Crumpled napkins** look like china crowns, and the bar's folded cloths like tiles. Thin cloth, soft edges, uneven layers.
14. **Faceted curves at 1920x1080:** the probe's small top light (its outline is a polygon in shot 6; its shape, size and colour don't change), the ends of the microphone's ribs, the television's corner radius.
15. **The television's cabinet** is brown plastic: give the walnut a figure that shows at shot 5's distance, and the bezel a little brushed wear.
16. **Regularity:** vary the swags (depth, number of folds, a few degrees of lean in the tassels).
17. **A trap in `glass_room.py`:** the reflector cards, the haze and the lamps' visibility are decided once, from `shot`, when the scene is built, so `views=` gives shots 4, 5 and 6 the wrong lighting (the probe's shell turned white in my batch). Set them for each view before it renders, so a view looks the same alone or in a batch.

## How

- Work in that order, with the same close-up, compare, fix again. Items 1 to 4 get the most time.
- Render only the views you changed, at 1280x720 and 64 samples, over the old ones in `assets/gen/blender/m3/club/`. I'll render the finals on the GPU.
- Report briefly: each item, done or not, and what you can still see wrong with it.
