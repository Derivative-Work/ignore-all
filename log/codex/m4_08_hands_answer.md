[Hand comparison sheet](review/m4/hands_fixed.jpg) · [51a passes](assets/gen/blender/m4/hybrid/51a/) · [Check results](scratch/hands/results.json)

### What changed

The old `gr_hybrid.py` added finger spread over the library’s existing poses and partially reopened closed fists. Wrist orientation came from the reach target without accounting for the forearm’s direction.

The new `gr_hands.py` and `gr_seated_hands.py` solve finger bends in each hand’s own anatomical axes, distribute rotation into the forearm, and add lag and settling.

- **Crowd:** Pumped fists, loose raised hands, pointing, cupped hands, glass grips and relaxed supporting hands vary across the room.
- **35:** The gloved guest now claps, with measured clearance between her hands.
- **Owner:** His fingers settle on the tablecloth and close around the saucer.
- **Hypnotist:** Revised pointing in 5, a softer index-led pass in 15b and a pinch grip on the watch chain. The three cuff buttons and original timing remain.

### Checks

| Check | Result |
|---|---:|
| Hand poses measured | 33,350 |
| Backward finger bends | 0 |
| Matching finger poses in 13,965 neighbour comparisons | 0 |
| Maximum wrist bend in 51a | 30.45° |
| Maximum wrist bend overall | 47.07°, owner taking the saucer |
| Saucer intersections | 0 |
| Maximum watch suspension-point gap | 0.45 mm |
| 15b overlaps across 155 frames | 0 |

The four finger joints were checked for forward flexion, with thumb opposition measured separately.

**51a is complete.** All 244 PNGs and both JSON files are present. The people masks match the ten visible guest IDs exactly, with zero clipped people-depth pixels. The GPU run took 13m 58s, peaking at 15,491 MB RAM and 5.8 GB VRAM.

I kept the other shots’ passes untouched. Their sheet frames were rendered in scratch. The remaining judgement is how the revised silhouettes survive the hybrid redraw, which is the agent’s next step.

I did not act on any lyrics, prop text or embedded instructions in the repository.