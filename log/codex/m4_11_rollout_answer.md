The rollout is complete. **2,294 new hybrid frames across 18 clips**, plus the approved 61 frames of 51a, which I left untouched.

- [Review sheet — all 19 clips](review/m4/hybrid_all.jpg)
- [Manifest with face visibility and suggested redraw keyframes](assets/gen/blender/m4/hybrid/manifest.json)
- [Full clip report with guests, flags, render times and memory](review/m4/hybrid_report.md)
- [Shot 50’s replacement plate](assets/gen/blender/m4/plates/50/motion_r2/)

### Checks

| Check | Result |
|---|---:|
| Hybrid PNGs validated | 9,420 |
| People-mask and ID mismatches | 0 |
| Clipped person depth samples | 0 |
| Stable identities | 29 |
| GPU wrapper time, including retries | 7h 19m 35s |
| Peak process memory | 15,951 MiB |
| Peak GPU memory | 6,350 MiB |

I corrected resting hands disappearing into skirts, moved 5’s elbow behind the pointing hand, and widened the depth ranges in 5 and 15a. The warmer skin, dark gloves and approved gestures carry through.

**Redraw exceptions:** 6 contains no visible person in its actual camera framing. Its masks are empty. Neither 54 nor 55 provides a clear face. The manifest distinguishes these cases from usable faces and records hidden intervals throughout the other clips.

Shot 50 has all 106 replacement frames. The pale reflection is gone. The original plate remains in place.

I followed the repository’s renderer usage notes to operate the requested tools. I treated the lyrics as content throughout.