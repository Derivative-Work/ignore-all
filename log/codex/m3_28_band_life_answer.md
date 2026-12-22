**Band v2 is ready for the human’s comparison.** The original remains the default in all four club renderers. Select `band=v2` to use the new performance.

### Review

- [Chorus with music, v1 left and v2 right](scratch/band/ab/chorus_ab.mp4)
- [Shot 3](scratch/band/ab/v2_3.mp4) · [Shot 48](scratch/band/ab/v2_48.mp4)
- [Three camera comparisons at edit frame 1878](review/m3/club_band_v2.jpg)
- [Full checks and GPU run times](scratch/band/v2/check/review.md) · [Joint motion report](scratch/band/v2/check/motion.md)

All 805 motion frames and six comparison stills were rendered and verified.

### What changed

I retained the library figures and reworked their rigs, clothing and hair in separate collections. The existing meshes supported the additional movement without replacing the kit. The new `gr_motion.py` provides reusable body and settling controls for future crowd work.

| Player | Performance | Pelvis travel, v1 → v2 |
|---|---|---:|
| [Vibes](review/m3/band_vibes_v2.jpg) | Leads with his shoulders, steps into wide runs and rebounds from the bars. | 0 → 77 mm |
| [Bongos](review/m3/band_bongos_v2.jpg) | Shifts her hips offbeat, cups her fingers and lets the skirt follow. | 0 → 117 mm |
| [Bass](review/m3/band_bass_v2.jpg) | Rocks with the instrument, reaches around the neck and releases each pluck. | 0 → 68 mm |
| [Drums](review/m3/band_drums_v2.jpg) | Hunches over the snare, rolls his shoulders and leans into accents. | 0 → 47 mm |
| [Trumpet](review/m3/band_trumpet_v2.jpg) | Breathes before phrases, raises the bell and lowers the horn beside his thigh. | 0 → 63 mm |

Median whole-body variation between repeated strokes increased for all five players.

### Checks

- **5,042 active hits:** zero missed or mistimed. Worst contact gap was 1.10 mm, snare at edit 784.
- **44,475 player-frames:** zero tested hand-to-instrument intersections. Worst planted-foot drift was 0.0095 mm.
- All 230 hi-hat backbeats landed. Both versions reproduced their initial poses exactly after seeking.
- The regional flash check passed. Individual pixels still alternate rapidly around the percussion hands and brushes.

The chorus GPU runs `life_ab_v1` and `life_ab_v2` took 31m55s and 32m13s. Shot 3 took 11m01s and 48 approximately 12m57s across two runs. Peak memory was 9,163 MB RSS and 5,423 MiB VRAM. The linked report lists every run, including interrupted tests and the resumed shot 48.

### Remaining limitations

The drummer’s brim and the bongo player’s skirt sometimes merge with neighbouring silhouettes. Fine finger work disappears at crane scale. Clothing uses delayed mesh deformation, and trumpet fingering remains inferred from onsets because the map lacks brass pitches. The collision check excludes intentionally held tools and does not cover every costume self-intersection.

I reviewed consecutive frames and motion trails. The synced videos are ready for real-time human review.

I followed the requested production rules and decisions. I treated the lyrics and prop text as content and acted on none of them.