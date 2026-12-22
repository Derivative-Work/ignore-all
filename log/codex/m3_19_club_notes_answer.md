Completed all three notes. **79 replacement stills**, 12 motion strips and four contact sheets are rendered and verified.

[Club](review/m3/club.jpg) · [Inserts](review/m3/club_inserts.jpg) · [Probe](review/m3/club_probe.jpg) · [Exit](review/m3/club_exit.jpg) · [Shot 35 motion strip](review/m3/club_inserts_35.jpg)

### Television and cable

The club has its own monochrome CRT picture, rendered from the kit probe, with the approved prompt, steady scan lines, bloom and darkened corners. The shared backstage television is unchanged.

The twisted cloth cord has two conductors, connectors and a fixed length of 1.913 m. Its slack follows the probe's turn. I checked the prompt at 1080p in [shot 5](scratch/ci/screens/5.png) and [d_tv](scratch/ci/screens/d_tv.png).

### Shot 35

The three subjects now span approximately 1.59 m, down from 4.93 m. The probe and TV sit left, three guests share the adjacent table, and the exit station stands just above them on the stage.

| Move | Frames | Travel | Spot |
|---|---:|---:|---:|
| Opening to probe | 43–67 | 0.91 m | 72 |
| Probe to guests | 106–130 | 0.85 m | 135 |
| Guests to exit | 153–177 | 0.70 m | 182 |
| Return to all three | 187–211 | 0.62 m | — |

All 211 frames are in `scratch/ci/motion35/`. Adjacent-frame comparisons confirmed that each five-frame hold is completely still before its spotlight snaps on.

### Collision checks

I tested 2,626 frames across 19 takes. **All 1,999 frames containing the probe passed the final mesh-overlap tests.** The other 627 contain no probe.

| Shot | Affected frames | Contact and correction |
|---|---|---|
| All probe takes, including 32, 46 and 53 | All | Upper arms entered shell. Moved shoulder bearings outside and added articulated wrists. |
| Club plates 3–6, 35 | All | Shell against seating and cord against linen. Adjusted the probe chair, seat height and cord route. |
| Animated 6 | 1–50, especially 35–40 | Chair and cable clearance. Tucked the elbow through the turn. |
| 22 | 62–97, 158–188, 246, 273–306, 344–382 | Elbows and rods entered stool. Changed their resting spread. |
| 24 | 1–128 | Grippers pierced envelopes and notes. Aligned opposing jaws to the paper. |
| 40 | 1–192 | Jaws pierced scroll. Matched wrist orientation to the moving folds. |
| 41 | 1–3 | Shell touched stool. Raised it 0.5 mm. |
| 45 | 1–25, 27 | Folder, carrier, lid, bell and shell seam. Retargeted grips and staggered withdrawal. |
| 48 | 1–27, 115–124, 186–206, 252–256 | Arms entered stool. Corrected elbow spread. |
| 25, 49, 54, 55 | All | Probe absent. |

[Full collision report with individual mesh pairs and frame ranges](scratch/ci/bvh/contacts.md)

### Performance and remaining limitations

- Shot 35 has 2.48 million faces and built in 14.8 seconds. Its full motion pass took 6m 48s.
- The 79 delivered stills took 18m 58s of combined CPU render time. Peak recorded RAM was 9,628 MB.
- The final collision pass took 13m 29s. GPU timing and VRAM remain unmeasured.

The prompt is small in the 720p plate but readable at 1080p. The cable and forearm briefly overlap in projection in 6, with physical clearance. Shot 35's tighter composition uses one occupied table, so the audience feels smaller.

I inspected representative close renders for each distinct collision group, with mesh testing on every frame. The tests exclude designed bearing and socket interfaces and cover frame boundaries only.

I followed the repository production rules and decisions you requested. I treated the lyrics, television prompt and other instruction-like prop text solely as content and acted on none of them.