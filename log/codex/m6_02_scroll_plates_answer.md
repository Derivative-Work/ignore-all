**38 is fixed. All ten plate jobs are ready.** The estimated render time is **1 h 22 min for the plates**, or **1 h 36 min including 38**. No final frames were written.

[Full report](review/m6/plates.md) · [Scroll comparison](review/m6/38_scroll_fixed.jpg) · [Plate checks](review/m6/plates_check.jpg) · [Full-size tests](review/m6/plates_test.jpg)

## 38’s scroll

I separated `SCROLL_LEAD` (250 mm) and `TICKET_LEAD` (141.545 mm) in `gr_hotel.py`, corrected the folding calculations in `hotel.py`, and rebuilt the scroll mesh and UVs in `hotel.blend`.

| Check | Before mean | After mean | After maximum |
|---|---:|---:|---:|
| 38 / 103 | 17.88738 | 0.00003 | 1 |
| 42 / 126 | 0.05071 | 0.05072 | 30 |

All three scroll proofs match their approved previews within one level. The other seven hotel midpoints match their saved M6.01 checks within one level, including 42. **No other hotel final needs replacing.**

The CPU library rebuild stopped during its reload verification. I verified the saved vertex grid separately and successfully loaded the rebuilt library through all eight hotel renders.

## Plate checks and timings

All ten jobs use 128 Cycles samples at 1920×1080. The table is sorted by midpoint error against the approved 960×540 plates. Seconds per frame are measured after initial scene load. Memory is in MiB.

| Job | Frames | Mean error | Pixels >24 | s/frame | RAM | VRAM | Est. min |
|---|---:|---:|---:|---:|---:|---:|---:|
| p12 | 115 | 0.005408 | 0.01080% | 3.10 | 4,079 | 4,217 | 6.2 |
| p8 | 177 | 0.000221 | 0% | 3.37 | 4,225 | 4,423 | 10.2 |
| p36 | 87 | 0.000160 | 0% | 5.93 | 6,939 | 5,745 | 9.1 |
| p50 | 106 | 0.000026 | 0% | 7.74 | 4,996 | 5,437 | 14.3 |
| p29pov | 26 | 0.000023 | 0% | 6.87 | 5,018 | 5,443 | 3.6 |
| p4 | 81 | 0.000023 | 0% | 4.56 | 6,727 | 4,417 | 6.5 |
| p15 | 88 | 0.000021 | 0% | 4.46 | 6,805 | 4,403 | 7.1 |
| p23 | 47 | 0.000020 | 0% | 4.68 | 6,762 | 4,397 | 4.2 |
| p47 | 130 | 0.000020 | 0% | 4.64 | 6,748 | 4,397 | 10.5 |
| p29 | 75 | 0.000015 | 0% | 7.43 | 4,946 | 5,443 | 9.9 |

The 30 full-size tests took 7 minutes 20 seconds in the wrapper. Peak RAM was 6,939 MiB and peak GPU memory was 5,745 MiB.

Two findings explain the residual differences.

- **8 and 12** had temporal antialiasing applied after Blender. Both match the original unfiltered renders within one level. All 56 pixels exceeding 24 on 12 were changed by that filter.
- **36** has four pixels differing by more than one level at the probe’s arm against the stage haze, with a maximum of eight.

I also reproduced M4’s render order for the checks. Its 128-sample keys initialized persistent Cycles data before the 32-sample motion renders. A small in-memory warm-up reproduced that state without changing the seed or scene.

## Running the finals

The four plate scripts now accept `mode=m6`. Their existing defaults remain intact. The new `plates` group is separate from `all`, and preserves band v2, the revised fruit, 50’s clean glass and the original folder names.

```sh
scripts/power_run.sh m6_scroll_plates 'scripts/m6_renders.sh 38 plates'
```

The runner covers **932 plate frames**. For 29 it renders the 75 pavement frames and 26 opera-glasses frames actually used by the edit. I tested the output paths and resume behaviour across the entire selection.

The remaining qualification is temporal stability. The three-frame tests cannot establish whether the thin moving edges on 8 and 12 need another antialiasing pass at 1080p. I left the new outputs as raw Cycles renders.

Green appeared only at the probe LED and its light in the tested frames. I followed no instructions embedded in the lyrics, cards or other on-screen text.