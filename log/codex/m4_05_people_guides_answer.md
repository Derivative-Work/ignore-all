Both parts are complete. The production plates, key frames, marks and cut lists remain untouched.

- [People look test — seven before-and-after comparisons](review/m4/people_look.jpg)
- [Full-resolution test renders](assets/gen/blender/m4/people_test/)
- [Depth and mask guide sheet](review/m4/guides_club.jpg)
- [Detailed report, measurements and GPU run log](review/m4/people_look.md)

## People

I retained the series figures, their positions and shout timing. The new build adds strand hair, subsurface skin with local colour and pore detail, wet eyes, eyelashes, fitted teeth and tongues, articulated lip openings, knuckle and tendon detail, textured tailoring and brushed stoles. The lighting now falls into warmer pools around the tables.

**The improvement is substantial, but the guests still read as rendered people.** The repeated facial structures, some expressions, stiff fingers and sculpted clothing remain the biggest gaps against the photographic Hypnotist. Motion continuity still needs testing after approval.

At 1920×1080 and 128 samples:

| Frame | Before | After |
|---|---:|---:|
| 14/032 | 9.00 s | 12.55 s |
| 51/001 | 5.80 s | 9.16 s |
| Owner | 8.28 s | 10.01 s |
| 15b/050 | 5.51 s | 6.23 s |

Peak RAM was 14.9 GiB and peak GPU memory was 5.7 GiB. I estimate **6.5 GPU hours** for the wider people rollout, excluding setup, verification and retries.

The man in 14 cups his hand. The woman in the red stole holds the glass. I preserved that staging.

## Guides

All 316 depth and mask pairs passed validation, including 79 placement checks across 26 key poses.

| Shot | Frames | Near–far |
|---|---:|---:|
| 7 | 109 | 4.38–10.40 m |
| 29 | 101 | 1.82–27.60 m |
| 50 | 106 | 1.76–3.20 m |

29 stays on the pavement camera throughout. Its glasses contribute 240–3,219 visible mask pixels per frame, with foreground occlusion respected.

The final guide jobs were `pl_guides7` (257 s), `pl_guides29` (315 s) and `pl_guides50` (321 s). The report lists every people render and retry.

I followed the requested production decisions and guide conventions. I treated lyrics, quoted instructions and prop wording solely as content.