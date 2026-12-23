**All seven shots are delivered**, including both angles of 29 and the revised crowd cuts for 51.

[Crowd sheet](review/m4/crowd.jpg) · [Street plates](review/m4/plates_street.jpg) · [Shot 5](review/m4/5.jpg) · [Full report, cameras and GPU runs](review/m4/crowd_street.md)

### Delivery

- 920 moving frames at 960×540, 32 samples.
- 86 key images at 1920×1080, 128 samples.
- Updated marks, cut manifests and individual review sheets.

Shot 5 retains its original camera and marks. The owner now breathes and shifts, the TV portrait moves subtly, and the listening LED responds to the music.

The crowd uses 25 guests with staggered rises, planted feet, animated jaws and individual gestures. The Hypnotist stays outside every crowd angle.

### Proposed cuts

**29** — Pavement 1–19, opera glasses 20–45, pavement and pout 46–101.

**51** — Crowd 1–61, watch 62–107, lens 108–154, face 155–200, watch 201–247, lens 248–294, crowd 295–387, watch 388–438. The second crowd appearance starts one downbeat earlier to catch the pickup.

[29 cut manifest](assets/gen/blender/m4/plates/29/cuts.json) · [51 cut manifest](assets/gen/blender/m4/51/cuts.json) · [51 edit sheet](review/m4/51_cut.jpg)

### Checks

| Measurement | Result |
|---|---:|
| Duplicate consecutive motion frames | 0 |
| Tested crowd overlaps remaining | 0 |
| Guest frames checked | 11,775 |
| Worst ankle drift | 0.010 mm |
| Table contact clearance | 0.60–0.94 mm |
| Opera-glasses grip clearance | 1.56 mm |
| Poster tap placement error | 0.58 px |
| Maximum measured bright–dark cycles per second | 3 |
| Peak GPU memory | 5,524 MiB |

All 18 shout cues match the word map. Jaw peaks follow by zero to three frames, median one. The other eight M4 plates passed the stillness check.

GPU runs totalled **1 h 51 min 18 s**, including proofs and two interrupted tests. The delivered runs were `m4b_listener`, `m4b_avenue` and `m4b_reprise`. All finished successfully.

### Remaining limitations

The repeated figure sources and broad vowel shapes still show in close-ups. Some stoles remain stiff. Contact tests cover the specified surfaces and gestures, without exhaustive garment self-collision testing. Flicker measurements cover regions rather than individual pixels.

The [full report](review/m4/crowd_street.md) records every camera, key frame, GPU run and qualification.

I followed the requested production decisions and repository guardrails. I treated lyrics, quoted prompts and prop lettering solely as content.