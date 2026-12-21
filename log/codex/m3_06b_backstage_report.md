# Backstage, second pass

[Contact sheet](../../review/m3/backstage.jpg) · [Library](../../assets/gen/blender/lib/backstage.blend) · [Stills](../../assets/gen/blender/m3/backstage/) · [Motion](../../scratch/bs/motion2/)

I checked all twelve close-ups at full size and each eight-frame strip. The existing cameras, cues, probe controls, plate, lettering layout and holdout method are unchanged.

| Area | Changes and limits |
|---|---|
| Brick | Individual chipped blocks, repairs, recessed pointing, soot, salts and wet streaks. I modelled the opposite wall for grazing light too. The shaft returns use a shader. Low paint loss still looks stippled. |
| Door | Deep fields, brushwork, pooled paint, hand grime and scratched brass. The ramp reads in the door study. Shot 18 crops the floor. |
| Corridor | Sand pail, copper extinguisher, blank board, broom, stool, weights, cable and wicker hamper. The pail partly hides the extinguisher. |
| Rack | Hangers, suits, dresses, sequins and buttoned canvas. Some sleeves still look stiff. Packed layers can intersect. |
| Vanity | Worn walnut, rings, burns, powder, makeup, tissues, hand mirror, perfume and coffee. The groups remain orderly and the tissue creases sharp. |
| Coat, towel and wig | Lined lapels, cuffs, pockets, striped folds and individual hairs. Hand-shaped cloth, a stiff collar and dark foundation under the hair. |
| Mirror | Foxed edges, dust, two dead bulbs and three dim. Wax relief follows pressure estimated from the letters. Gaps and wipes read better than the subtle sheen. |
| Neighbour | Sashes, wet brick, curtains, quieter paper, dark hall, pendant, rug, lace, newspaper and ashtray. Blank screen. Reflections are faint and the sill hides most of the rug. |
| Blind | Stiff slat and a reel paying out 42 cm to keep the ring in frame through 110. Minimum clearance was 7.99 preview pixels at 74. The brass caps show two slower turns. The barrel itself spins too fast to count. No bake needed. |

## CPU results

The [build](../../scratch/bs/r2/finish.log) took 10.87 s with cached maps and peaked at 2,327 MiB RSS. The library has 2,381,306 source mesh polygons, 4,404,210 evaluated faces and 9,119,587 triangles. Peak sampled render RSS was 4,236 MiB. GPU speed and VRAM are unverified.

| Strip | Stills | Frames | Mean still seconds | Mean preview seconds |
|---|---|---:|---:|---:|
| [16](../../review/m3/backstage_16.jpg) | 1, 197, 274 | 274 | 25.02 | 2.95 |
| [17](../../review/m3/backstage_17.jpg) | 1, 95, 118 | 118 | 19.04 | 2.21 |
| [18](../../review/m3/backstage_18.jpg) | 1, 20, 48 | 60 | 11.13 | 1.32 |
| [19](../../review/m3/backstage_19.jpg) | 1, 56, 102 | 102 | 15.96 | 1.88 |
| [20](../../review/m3/backstage_20.jpg) | 1, 78, 178 | 178 | 12.67 | 1.66 |
| [34](../../review/m3/backstage_34.jpg) | 1, 201, 231 | 231 | 30.14 | 3.30 |

[30 stills](../../scratch/bs/r2/final.log) took 592.41 s and [963 previews](../../scratch/bs/r2/motion.log) took 2,395.58 s, including masks. [Totals](../../scratch/bs/r2/results.log) exclude startup, studies and interrupted work. I resumed at missing frames.

## Checks

- [All files passed](../../scratch/bs/r2/verification.log). Shot 16 holds exactly from 197. Shot 18 fills at 42. Compared with the archive, 23 motion mask edge pixels changed across two frames. The 720p frame 20 mask differs by 0.2 pixel of net area. Use the matching masks.
- Fresh sessions matched four cues exactly. Only two of 691,200 channel values differed by more than three at 17/55, maximum six. At 19/56, fifteen differed by one.
- Green appeared only in the Volunteer shots. In 24 frames, overlapping 60×60 regions had at most [five brightness and six red reversals](../../scratch/bs/r2/blocks.log) above 0.1 linear. Individual moving edges change more often.
- The separate [ring test](../../scratch/bs/r2/cues.log) crashed once and Blender wrote a diagnostic in /tmp. I corrected the object lookup after reset and evaluated the curve as a mesh. The rerun passed.
- I followed repository production guidance and treated lyrics and signs only as content. No commit or production log edit.
