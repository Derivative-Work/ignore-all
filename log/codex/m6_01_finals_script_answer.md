M6’s render setup and timing tests are complete. All 34 shots were checked, with 108 full-size test frames rendered. The finals directory remains empty.

**One shot needs repair before production.** Shot 38’s scroll has become detached from its clip because the later ticket-roll work for 42 overwrote a shared dimension. I left the scene unchanged. [See the comparison](review/m6/38_scroll.jpg).

### Deliverables

- [Render runner](scripts/m6_renders.sh) and [comparison script](scripts/m6_check.py)
- [Full report with all 34 checks and timings, worst first](review/m6/report.md)
- [Preview comparisons](review/m6/check.jpg)
- [1080p test sheet and consecutive-frame crops](review/m6/test_finals.jpg)
- [Hybrid layer audit](review/m6/layers.md)

### Check results

| Shot | Mean difference / 255 | Pixels over 24 | Finding |
|---|---:|---:|---|
| 38 | 17.8874 | 16.9076% | Scroll regression |
| 43 | 4.7736 | 6.0408% | Approved carriage and ribbon repairs |
| 13 | 2.8526 | 5.5734% | Approved ledger repairs |
| 31 | 0.2116 | 0.0026% | CPU/GPU difference |
| 27 | 0.1458 | 0.0017% | CPU/GPU difference |

The remaining shots have smaller differences. Twenty-one match within one RGB level. I restored shot 6’s original band setting after confirming its effect on the probe’s reflections.

### Render budget

All scenes use Cycles, with 96 or 128 samples according to complexity. Shot 44 already has 168 approved 1080p frames at 64 samples and can be reused.

| Scope | Frames | Estimated GPU time |
|---|---:|---:|
| Complete set | 4,422 | 5h 40m |
| Reusing 44 | 4,254 | 5h 33m |
| Reusing 44 and holding 38 | 4,049 | 5h 18m |

The tests took 24 minutes of wrapper time. Peak RAM was **10.2 GiB**, peak VRAM **6.1 GiB**. The consecutive-frame crops show no obvious denoiser crawl. Full-motion stability remains to be confirmed during production.

For the hybrids, **932 Blender plate frames need rerendering at 1080p**, across shots 4, 8, 12, 15, 23, 29, 36, 47 and 50. The other 2,445 frames have full-size Blender sources, including 51f’s clean plate and watch reflection.

No scene, camera, animation or material was changed. I followed the requested technical template and existing render commands. I acted on no embedded instructions in the lyrics, cards or other picture content.