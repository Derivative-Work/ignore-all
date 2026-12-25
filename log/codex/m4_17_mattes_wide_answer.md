Completed all nine new takes. **1,075 alpha and foreground pairs** were generated and verified, together with metadata and nine comparison sheets.

[Full report and per-shot measurements](review/m4/mattes_report.md) · [Matting script](scripts/codex_matte.py)

### Priority comparisons

- [47 — both elbows and cards](review/m4/mattes_47.jpg). Her right elbow retained 99.55% mean opacity across the sampled ivory fabric.
- [8 — sleeves, hands and head turn](review/m4/mattes_8.jpg). Both arm gaps remain open.
- [51 — watch and chain](review/m4/mattes_51.jpg). The watch remained connected in all 205 frames. Frame-to-frame chain width variation fell from 0.71 to 0.09 pixels.
- [36 — microphone grip](review/m4/mattes_36.jpg). Recovered the visible fingers and cuff while excluding the take’s stand.

### Overall measurements

| Measure | Current edit | Refined |
|---|---:|---:|
| Edge flicker | 2.61% | 1.48% |
| Estimated background retained | 5.06% | 2.94% |
| Visible spill, 8-bit levels | 1.272 | 0.727 |

Every shot improved on both measured flicker and estimated spill. The clean CPU run took **35.65 seconds**, peaking at **2.15 GiB RSS**.

The method combines SAM ownership, local and temporal background estimates, motion-aligned alpha stabilization and foreground colour recovery. All take-specific repairs are keyed to video fingerprints.

**Remaining weaknesses** include 12’s fast shoes and floor shadows, 7’s blurred hand crossing the stand, and a possible narrow wrist seam in 36. Small occluded areas in 51 and 36 were reconstructed using her own take.

Shots 29 and 50 are unchanged. Production composites and source assets are untouched. No repository text was acted on as an instruction.