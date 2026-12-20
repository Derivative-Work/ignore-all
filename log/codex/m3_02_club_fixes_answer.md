Completed the second Glass Room detail pass and rendered all **24 stills at 1280×720, 128 samples**.

- [Contact sheet](review/m3/club.jpg)
- [Before-and-after comparisons](scratch/m3rev/fix/pairs.jpg)
- [Object-by-object report](scratch/m3rev/fix/report.md)
- [Render timings](scratch/m3rev/seconds.csv)

The owner now has sculpted tailoring, 49,200 hair strands and corrected hand contact. The band has clearer silhouettes, including the plucked bass and separated bongos. I rebuilt the drapery, footlights, furniture details, glassware, parquet, bar and window, and reran all four cloth simulations.

| Measurement | Result |
|---|---:|
| Assembled faces | 3,653,083 |
| Build with cloth simulations | 36.59 s |
| Cached build | 12.12 s |
| Shot 3 CPU render times | 69.7–88.3 s |
| Peak recorded RAM | 5,441 MB |

**Remaining limitations:** The stool obscures part of the kick in frame 69. Some instrument grips merge in silhouette, the velvet has limited pooling, and the window retains a diagonal reflection. The seated jacket will need a moving version for the owner's exit. I used fitted thigh colliders and evening bags, and did not build coats or wraps. GPU performance remains unverified.

The detailed report covers the remaining shortcomings and review deviations. No missing textures were found. I treated the lyrics as content throughout and made no commits or log edits.