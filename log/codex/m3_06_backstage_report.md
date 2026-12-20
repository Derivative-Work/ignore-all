# The Glass Room backstage

[Contact sheet](../../review/m3/backstage.jpg) · [Blender library](../../assets/gen/blender/lib/backstage.blend) · [Stills and masks](../../assets/gen/blender/m3/backstage/) · [Motion frames](motion/)

The `Backstage` collection contains the stage backs, corridor, door, dressing room, sash and apartment. Translate the collection by (0, 8.6, 0.45) metres to register with the club deck. The shot script loads the collections each angle needs. It adds a return beyond the corridor entrance and leaves the freestanding dressing screen out of the window angle. The mirror reflects the actual dressing room.

## Final CPU renders

| Shot and strip | Still frames | Motion frames | Mean seconds per motion frame | Mean seconds per still |
|---|---|---:|---:|---:|
| [16](../../review/m3/backstage_16.jpg) | 1, 197, 274 | 274 | 2.53 | 24.22 |
| [17](../../review/m3/backstage_17.jpg) | 1, 95, 118 | 118 | 1.66 | 16.30 |
| [18](../../review/m3/backstage_18.jpg) | 1, 20, 48 | 60 | 0.94 | 8.82 |
| [19](../../review/m3/backstage_19.jpg) | 1, 56, 102 | 102 | 1.37 | 12.10 |
| [20](../../review/m3/backstage_20.jpg) | 1, 78, 178 | 178 | 1.29 | 10.56 |
| [34](../../review/m3/backstage_34.jpg) | 1, 201, 231 | 231 | 2.57 | 25.90 |
| Eight object views | | | | 17.63 |

The library has 741,079 source mesh polygons, 1,947,009 evaluated faces and 3,943,527 triangles. Building and writing it took 4.32 s with the two lipstick maps cached. Build peak RSS was 1,391 MiB. The largest sampled render RSS was 2,862 MiB.

The 26 stills at 1280×720 with a 64-sample cap took 434.76 s. The 963 motion frames at 640×360 with a 16-sample cap took 1,907.60 s. Both use Cycles adaptive sampling and denoising. Times include the 63 shot 18 masks, exclude scene startup, interrupted work and studies, and come from [rebuilt.log](rebuilt.log), [finals.log](finals.log) and [crowded.log](crowded.log). I resumed interrupted batches at missing frames. I used the requested CPU wrapper and recorded memory in scratch. GPU and UPS readings were unavailable here. The 1080p, 96-sample GPU speed and VRAM targets remain unverified.

## Checks

- Verified every file and dimension. The shot 18 masks use inverse Cycles holdout alpha. The opening covers 45.54% at frame 20 of the motion pass and fills the image from 42. All fully open pixels have RGB (252, 237, 213).
- Shot 16 holds pixel-identically from 197 through 274. Fresh sessions matched the sequence pixels at 16/197, 18/20 including its mask, 20/77 and 34/201. At 17/55, 360 of 691,200 colour channels differed, one by more than 5 levels and the largest by 7 of 255. At 19/56, 26 channels differed by 1. Pose and timing looked identical.
- The green-dominance check found green only in the two Volunteer shots. In overlapping 60×60 regions the maximum count of reversals above 0.1 in any 24 frames was four for linear brightness and five for linear red. Moving edges cross individual pixels more often. This preview check does not cover the final edited film.

## Art review

| Area | Remaining limitations and choices |
|---|---|
| Mirror and writing | The whole-mirror study uses the nine inscriptions in the final framing of 34. The crowded version is 34/231. Its 80 overlapping impressions retain some recognizable font rhythms. Older sleeve wipes read as narrow streaks. Wax height uses bump shading over a separate reflecting surface. Cards obscure the left of one line. The final unsigned corner is clear, with a word fragment at the opposite edge of the close-up. |
| Vanity | The combed wig and the coat folds still look sculpted. The rim stain is small at table scale. The dedicated study uses extra soft bounce light. |
| Corridor and door | Garment bags, runner borders and brick courses are more orderly than the reference wear suggests. The kick plate reads dark and the edge tarnish on the nameplate is fairly uniform. |
| Volunteer and opening | The rear angle hides most of the arms and the status light loses contrast against the opening. A depth-dependent fade carries the probe into the warm backing in 19. |
| Blind and apartment | The roller turns too quickly to count rotations. The ring leaves the shot before settling at 110. The backlight uses a soft shaded gradient. The sill crops the armchair and the wallpaper repeat is prominent. |

I reviewed related props together during construction and added isolated close-ups for the smaller parts. Some of those studies came after the first assembly pass. I followed the repository production and memory guidance requested by the user. I used the lyrics and sign strings solely as content. I left the existing sets, logs, manifest and commits to production.

## Reproduction

Use the repository root and run one job at a time. The build makes missing wax maps with the project Python. Append `renew=1` to regenerate them. The cord uses fixed-length segments evaluated from the frame number and needs no simulation bake.

```bash
timeout 1500 scripts/capped.sh 18 scratch/tools/blender-5.2.6-linux-x64/blender -b --factory-startup -setaudio None --python blender/build_backstage.py --
timeout 1500 scripts/capped.sh 18 scratch/tools/blender-5.2.6-linux-x64/blender -b --factory-startup -setaudio None --python blender/backstage.py -- shot=18 picks=cues res=1280x720 spp=64 device=cpu out=assets/gen/blender/m3/backstage/
timeout 1500 scripts/capped.sh 18 scratch/tools/blender-5.2.6-linux-x64/blender -b --factory-startup -setaudio None --python blender/backstage.py -- shot=18 res=640x360 spp=16 device=cpu out=scratch/bs/motion/
.venv/bin/python -B blender/backstage_sheet.py
```

Substitute each numbered shot for 18. For a study, supply its stem such as `shot=b_plate` and omit `picks`. Multi-frame runs resume existing files. Use a fresh output directory for a revised take or a single explicit frame to replace one image.
