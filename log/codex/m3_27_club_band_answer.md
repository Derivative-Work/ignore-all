The band now plays from the music map wherever it is visible, including shot 48. All five players use the existing club figures and retain their black silhouettes.

[Band contact sheet](review/m3/club_band.jpg) · [Motion renders](scratch/band/motion/) · [Frame-by-frame checks](scratch/band/check/)

### Performance

The new [gr_band.py](blender/lib/gr_band.py) drives the figures, instruments and pedals from edit frames, with planted feet, articulated hands, beat-weighted movement and rests. All four club renderers call it. The M4 shot IDs resolve to their edit frames.

Individual performance strips are available for [vibes](review/m3/band_vibes.jpg), [bongos](review/m3/band_bongos.jpg), [bass](review/m3/band_bass.jpg), [drums](review/m3/band_drums.jpg) and [trumpet](review/m3/band_trumpet.jpg).

### Visibility and renders

Projection and occlusion tests covered 57 camera and shot cases.

| Shot | Visible frames | Players visible | CPU preview/frame |
|---|---|---|---:|
| 3 | 1–69 | All five | 6.12 s |
| 4 | 1–81 | All except trumpet | 5.08 s |
| 41 | 30–34, 43 | Edge of trumpeter | 6.94 s |
| 48 | 1–256 | All five initially, progressively cropped | 3.07 s |
| `d_band` chorus | Edit 1710–1949 | All five | 6.01 s |

The other tested shots showed no band. I preserved the partial sets that omit the players.

The visible detail views `wide`, `plan`, `d_band`, `d_bass`, `d_mic`, `d_curtain`, `d_setting` and `p_band` use edit frame **1878**.

Delivered 740 motion frames, 480 individual rehearsal frames, 21 replacement stills, the five player strips and refreshed club sheets.

### Checks

| Measurement | Result |
|---|---:|
| Active musical hits | 5,042 |
| Missed contacts | 0 |
| Worst timing error | 0 frames |
| Largest measured contact gap | 1.10 mm, snare brush |
| Hi-hat pedal beats missed | 0 of 230 |
| Hand–instrument overlap frames | 0 of 44,475 player-frames |
| Worst planted-foot displacement | 0.00039 mm |
| Full-band stops with drift | 0 of 29 |

The contact tolerance was 2 mm. The overlap test excluded intentional grips on mallet and brush handles. Random frame seeks reproduced identical poses.

### Performance and limitations

- Full motion rendering took approximately 76 minutes including scene builds. Stills averaged 31.7 seconds each. Peak RSS was 9.98 GiB. GPU time and VRAM remain unverified.
- The trumpet uses plausible valve combinations because its map supplies onsets without pitches. The drummer shares closely spaced ride and snare accents between hands. The hi-hat pedal moves, while its cymbal plates remain fixed. I left the optional vibes damper motion out.
- Fast strokes produce repeated brightness changes at individual silhouette edges. No 16×16 region in the chorus exceeded the repeated-change threshold. I cannot guarantee every individual pixel meets the flash limit.
- Shot 41's appearance is extremely slight. I rendered the complete shot and supplied an additional frame 32 still to document it.

I adapted the permitted MIT-licensed performance solver, with attribution in the module. I followed the project rules and decision 30 you directed me to read. I treated lyrics, screen prompts and prop text solely as content and acted on none of them.