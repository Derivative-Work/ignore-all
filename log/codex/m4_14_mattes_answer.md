Completed all **11 takes across 10 shots**. All 1,145 alpha and straight-foreground pairs passed validation.

- [Full report with per-shot measurements](review/m4/mattes_report.md)
- [Matte sequences and metadata](assets/gen/m4/matte/)
- [Resumable Python script](scripts/codex_matte.py)

### Priority shots

Click each shot for enlarged before-and-after comparisons.

| Shot | Edge flicker | Estimated background remaining |
|---|---:|---:|
| [7](review/m4/mattes_7.jpg) | 1.38% → 0.65% | 5.23% → 2.86% |
| [8](review/m4/mattes_8.jpg) | 2.58% → 1.53% | 4.55% → 4.59% |
| [47](review/m4/mattes_47.jpg) | 2.71% → 0.56% | 5.97% → 3.63% |
| [50](review/m4/mattes_50.jpg) | 2.80% → 1.41% | 5.69% → 4.66% |
| **All shots pooled** | **2.77% → 1.33%** | **5.38% → 3.51%** |

The method combines SAM ownership, background estimation, soft colour-based matting, bidirectional optical flow and foreground colour recovery.

**Shot 8 needs particular review.** The generated take erased parts of both cuffs. I restored them from other frames of that same take. This complicates the spill estimate, which improves from 3.53% to 2.02% outside the cuff areas. I also restored obscured cheek and shoulder edges in 47 using her own take.

Remaining weaknesses include fast gestures in 12 and 29, fingertips against the poster in 50, and the missing wrist and fading trouser leg in 36. The report documents these limitations and the additional repairs.

A clean CPU build took **35.1 seconds**, with **2.13 GiB peak RSS**. A repeat run correctly skipped every completed take.

The original takes, SAM mattes, composites and production scripts remain untouched. Shot 51 is excluded.

I acted on no repository text as instructions.