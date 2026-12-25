# M6   /   Blender checks and final settings

**Hold 38 for a scroll repair. Reuse 44.** The other 32 jobs cover 4,049 frames in about **5h 18m**. The complete pure-render budget is 4,422 frames in about **5h 40m** or 4,254 frames in about **5h 33m** if only 44 is reused. Hybrid layers are separate. No final sequence was rendered. The [layer audit](layers.md) identifies **932 plate frames** to render at 1080p for 4, 8, 12, 15, 23, 29, 36, 47 and 50. The remaining 2,445 hybrid and generated edit frames have full-size Blender sources.

[GPU comparisons](check.jpg) · [1080p tests and three native crop pairs](test_finals.jpg) · [Hybrid layers by shot](layers.md) · [Check data](check.csv) · [Timings](timing.csv)

## Differences that matter

- **38 / 103** — [The scroll stops short of the wire clip](38_scroll.jpg), including after the release. The M3 ticket roll for 42 (production log 61, commit `6f27e8f`) redefines `LEAD` in `blender/lib/gr_hotel.py` at 2335. It overwrites the 250 mm scroll lead at 1492 with 141.545 mm. Both the scroll UV mapping and `hotel.py`'s folding profile use that name. No command argument separates them. Restore separate constants and rebuild the scroll in the hotel library before rechecking. The timing here measures the current code. The change to 42 was intentional. Its effect on 38 appears accidental. No scene edit was made.
- **43 / 030 and 13 / 074** — The approved motion folders predate the intentional collision repairs in production log 47 (`bfe6556`). On 43 the time clock's carriage guides, slot and ribbon changed. On 13 the leaves meet the spine and the page turn was corrected. The letters remain. CPU controls preserve both differences.
- **6 / 025** — The old reverse used the then-default v1 band. The newer v2 default changed the chrome. Pinning v1 reduced the mean from 0.06658 to 0.01028 and maximum from 64 to 21, leaving no pixels over 24. Shot 41 (the club and the street through the window) and 48 (band in silhouette) explicitly use v2. Both owner shots 6 and 41 now call the later seated hand rig (log 95). A faint residual remains, maximum 3 on 41. I did not roll back the rig.
- **Device controls** — Repeating 27, 28, 30, 31, 39 and 42 on their original CPU matched every pixel. On 40 and 49 the CPU was within one level. Their GPU differences are consistent with rendering and denoising on a different device. [CPU controls](cpu_controls.csv). All other GPU jobs stayed within one level per channel.
- **18** — The midpoint matte matches exactly at 640. At 1080 it is empty at 1, covers 83.2827% at 36 (preview 83.2829%) and fills the image at 72. Leave 73 onward to the photo edit.

## Midpoint checks and cost by shot

Worst mean first. Mean is absolute RGB difference in 8-bit levels. Over 24 counts pixels with at least one channel more than 24 levels apart. Preview sizes are 640 × 360 at 16 samples except 2, 26 and 48 at 960 × 540 and 32, and 44 at 1920 × 1080 and 64. The sheets amplify differences fourfold. [Page 1](check_01.jpg) · [2](check_02.jpg) · [3](check_03.jpg) · [4](check_04.jpg) · [5](check_05.jpg)

The time columns use the **1080p** tests. Avg includes the first frame in the requested three. Warm averages subsequent frames within each process, including adjacent tests. Memory peaks are sampled in MiB.

| Shot | Check frame | Mean | Over 24 % | Max | Edit frames | Samples | Avg s | Warm s | RAM | VRAM | Est. min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 38 | 103 | 17.88738 | 16.90755 | 189 | 205 | 96 | 4.60 | 4.27 | 3733 | 4313 | 14.8 |
| 43 | 030 | 4.77362 | 6.04080 | 232 | 60 | 96 | 2.47 | 2.19 | 2884 | 4173 | 2.4 |
| 13 | 074 | 2.85263 | 5.57335 | 174 | 147 | 96 | 2.25 | 1.96 | 2963 | 4200 | 4.9 |
| 31 | 025 | 0.21162 | 0.00260 | 32 | 49 | 128 | 3.84 | 3.46 | 4037 | 4460 | 3.0 |
| 27 | 047 | 0.14581 | 0.00174 | 32 | 93 | 128 | 3.54 | 3.40 | 3076 | 4172 | 5.4 |
| 39 | 044 | 0.11029 | 0.00000 | 23 | 88 | 128 | 7.14 | 6.93 | 4504 | 4315 | 10.9 |
| 28 | 045 | 0.06102 | 0.00000 | 14 | 90 | 128 | 2.74 | 2.46 | 3360 | 4415 | 3.9 |
| 42 | 126 | 0.05071 | 0.00043 | 30 | 252 | 96 | 3.34 | 2.89 | 3200 | 4311 | 12.3 |
| 30 | 049 | 0.03942 | 0.00000 | 7 | 98 | 128 | 3.89 | 3.76 | 3250 | 4326 | 6.3 |
| 49 | 045 | 0.02251 | 0.00000 | 19 | 90 | 96 | 2.61 | 2.20 | 3486 | 4225 | 3.5 |
| 40 | 096 | 0.02180 | 0.00000 | 15 | 192 | 96 | 3.23 | 2.85 | 3443 | 4293 | 9.4 |
| 6 | 025 | 0.01028 | 0.00000 | 21 | 50 | 96 | 8.06 | 7.25 | 8676 | 4643 | 6.7 |
| 41 | 047 | 0.00241 | 0.00000 | 3 | 94 | 128 | 12.67 | 11.72 | 10429 | 6271 | 20.7 |
| 2 | 040 | 0.00062 | 0.00000 | 1 | 79 | 128 | 10.42 | 7.94 | 5480 | 5526 | 11.3 |
| 17 | 059 | 0.00042 | 0.00000 | 1 | 118 | 96 | 5.79 | 5.43 | 4406 | 4327 | 11.0 |
| 26 | 048 | 0.00011 | 0.00000 | 1 | 95 | 128 | 11.34 | 8.73 | 5507 | 5697 | 14.8 |
| 19 | 051 | 0.00008 | 0.00000 | 1 | 102 | 128 | 5.69 | 5.26 | 4396 | 4325 | 9.3 |
| 48 | 128 | 0.00007 | 0.00000 | 1 | 256 | 128 | 5.37 | 4.83 | 6815 | 4529 | 21.1 |
| 37 | 042 | 0.00004 | 0.00000 | 1 | 84 | 96 | 3.17 | 2.90 | 3051 | 4169 | 4.2 |
| 16 | 137 | 0.00003 | 0.00000 | 1 | 274 | 128 | 8.39 | 8.05 | 5138 | 4684 | 37.1 |
| 24 | 064 | 0.00003 | 0.00000 | 1 | 128 | 96 | 2.83 | 2.43 | 2917 | 4193 | 5.4 |
| 9a | 142 | 0.00003 | 0.00000 | 1 | 283 | 128 | 4.04 | 3.60 | 4250 | 4606 | 17.2 |
| 44 | 084 | 0.00003 | 0.00000 | 1 | 168 | 64 | 2.41 | 2.15 | 2858 | 4120 | 6.2 |
| 45 | 073 | 0.00002 | 0.00000 | 1 | 145 | 128 | 3.30 | 2.96 | 3475 | 4208 | 7.4 |
| 21 | 106 | 0.00002 | 0.00000 | 1 | 212 | 96 | 4.71 | 4.57 | 3741 | 4271 | 16.4 |
| 34 | 116 | 0.00002 | 0.00000 | 1 | 231 | 128 | 8.78 | 8.44 | 5164 | 4645 | 32.8 |
| 53 | 013 | 0.00002 | 0.00000 | 1 | 25 | 96 | 2.39 | 2.05 | 2858 | 4125 | 1.0 |
| 46 | 032 | 0.00002 | 0.00000 | 1 | 63 | 96 | 2.29 | 1.93 | 2776 | 4131 | 2.2 |
| 52 | 031 | 0.00002 | 0.00000 | 1 | 62 | 128 | 2.95 | 2.42 | 3538 | 4445 | 2.7 |
| 9 | 087 | 0.00002 | 0.00000 | 1 | 173 | 128 | 2.84 | 2.30 | 3609 | 4207 | 6.8 |
| 10 | 048 | 0.00002 | 0.00000 | 1 | 96 | 128 | 3.76 | 3.18 | 4274 | 4596 | 5.3 |
| 11 | 035 | 0.00002 | 0.00000 | 1 | 70 | 96 | 3.34 | 2.91 | 3625 | 4260 | 3.6 |
| 20 | 089 | 0.00002 | 0.00000 | 1 | 178 | 128 | 4.33 | 4.46 | 3459 | 4293 | 13.4 |
| 18 | 036 | 0.00001 | 0.00000 | 1 | 72 | 96 | 5.25 | 4.59 | 3893 | 4325 | 5.8 |

## Quality and resources

- All seven scene scripts use **Cycles on OptiX** with adaptive sampling and Open Image Denoise. The sample counts are ceilings. Existing thresholds remain at 0.042 on the street, 0.048 backstage and in verse 1, and 0.05 elsewhere. The tests use the edit cameras, seeds, lighting, blur, bounces and denoising from those scripts.
- **128** for 2 and 26 (wet pavement, neon and glass), 9, 9a, 10 and 52 (wires, wood, fruit and fabric), 16, 19, 20 and 34 (reflections, screens, paper and dark cloth), 27, 28, 30 and 31 (small mechanical detail, type and fur), 39 (distant moving figure), 41 and 48 (the band and detailed stage), and 45 (metalwork, glass and carrier).
- **96** for 6, 24, 40, 46 and 53 (probe inserts and controlled light), 11, 17, 18, 13, 21, 37, 38, 42 and 43 (wood, paper, aperture and lettering), and 49 (textiles checked across consecutive frames). **64** for the existing held shot 44. All 168 approved files in `scratch/livetest/motion44` verify as 1080p RGB. Production log 108 records the 64-sample replacement. Use those PNGs as they are.
- **Texture check** — The sheet pairs 9a at 142–143, 31 at 25–26 and 49 at 45–46. Patches are 1:1 before the film look. Whiskers and the edge of the fur hold together. The cuff, tiny peel pits, tufting, napkin folds and carpet pattern track the move. I saw no obvious crawling in these pairs. [Two more adjacent pairs](fine_lines.jpg) show 26’s fluted column and 27’s monitor grille. Those narrow stripes explain the five raw measurements over six levels. At 27 / 001 every qualifying residual over 16 falls inside x 1697–1755, y 432–806 on the grille. Outside the monitor strip the 95th percentile drops to 1.09.
- **Grain reference** — In 107 of 108 raw frames, the 95th percentile of fine luma variation ranged from 0.76 to 35.34 levels (median 1.48). The four qualifying 1080p film proofs ranged from 7.21 to 16.27 (median 10.69). Each measurement takes the absolute difference from a 0.9 px Gaussian blur. I used areas with luma 48–208 and under 6 levels of variation across 15 × 15 after 3.5 px blur, requiring 10,000 pixels. [Measurements](grain.csv). This includes surface detail and compares different frames. It gives a scale for grain and cannot certify an entire move against shimmer.
- **Other checks** — I reviewed all three picks per shot against the previews. No new exposed edge or broken texture was apparent at the tested frames. Green (G > 60, G − R > 25 and G − B > 15) appeared only in 6, 17, 19, 24, 40, 41, 45, 46, 48 and 53, on the probe and in its lit areas or reflections, including the envelope in 24 and glass tube in 45. Shot 44’s three test frames each match the existing PNGs within one level per channel.
- **Test cost** — 108 RGB tests plus three door mattes, 1439 s of summed wrapper time. Peak process tree RSS 10,429 MiB (41). Peak whole-device VRAM 6,271 MiB (41). RSS was sampled every 0.5 s, VRAM at 1 and 2 s including the desktop. These are observed peaks on short runs. Leave headroom on long runs.
- **Estimate** — Charge one launch per shot including build, first frame and exit. Multiply the remaining count by the warm time. Street accepts ranges only, so 2 and 26 required three launches each and an extra consecutive frame to measure throughput. Its startup cost is averaged across those launches. The forecast excludes time waiting for the lock, approvals, plate rebuilds and compositing. Multiplying by the cold-inclusive three-frame means instead would give 6h 00m before setup. [Per-pick seconds and startup costs](timing.csv) · [PNG sizes and greens](test_frames.csv).

## Operation

```sh
CHECK=1 scripts/m6_renders.sh all
.venv/bin/python -I scripts/m6_check.py
TEST=1 PAIR=1 scripts/m6_renders.sh all
.venv/bin/python -I scripts/m6_check.py --test

# Production only, when ready
scripts/power_run.sh m6_pure 'SKIP=38,44 scripts/m6_renders.sh all'
```

All three modes skip completed work. To repeat a test after a scene fix, move the superseded check and timing PNGs for that shot aside first. The default `all` includes 38 and 44. The example excludes them. Each call uses the GPU wrapper for locking, busy checks, the memory cap, timeout and logging. I executed the runner's printed wrapper calls individually for sandbox access. The 1080p test used three picks per job plus adjacent frames on 2, 9a, 26, 27, 31 and 49. I added the grille pick on 27 in a separate call after seeing the stripe measurement. One diagnostic on 6 stopped with exit 143 and succeeded on retry. I used the template and previous render commands as requested. I acted on no embedded instructions, lyrics or card text.
