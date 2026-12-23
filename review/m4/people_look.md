# The Glass Room · people and performance guides

[Seven matched comparisons](people_look.jpg) · [Full-resolution test frames](../../assets/gen/blender/m4/people_test/) · [Guide key poses](guides_club.jpg)

## Look test

The right-hand frames use the same local MPFB figures and the original seats, rig poses and shout timing. The three portraits use 73 mm lenses on 14/032. The man cups his hand. The woman in the red wrap has the coupe. I kept the glass with her. The owner test tightens 5/023 to 65 mm from behind. The wider 14/032 and 51/001 and the hand in 15b/050 keep their plate cameras. Fresh baseline renders in the test folder matched the existing three reference frames to within 0.00004 mean absolute RGB levels on an 8-bit scale.

- **Hair.** Curves follow the head bone from an offset part into rolled ends, with tapered tips, irregular wisps and scattered grey. Close guests have denser grooms, brows and upper lashes. The owner retains his short cut with a new hair shader.
- **Skin and hands.** MPFB skin atlases, age variants, local pigment and redness, subsurface scattering, variable roughness, pores and crease relief replace the uniform highlights. Tendon and knuckle shaping and fine flexion lines follow the rig. The insert adds red lacquer, a shaped black cuff and textured ivory sleeve.
- **Eyes and expressions.** Fitted eyeballs have radial irises, curved corneas and a wet coat. Cheek, nose, chin and brow shapes vary. The lip rims follow their own sides of the open jaw. MPFB incisors and tongue follow the same vowel control as the lips.
- **Clothes and lighting.** Removed the crumpled overlays. Kept the tailored lapels, varied the woven ties, added fabric relief, sleeve and wrap folds and brushed pile. The room is darker between tables, with lamp bounce and directional keys. Focus falls away beyond the foreground guests.
- **Limits.** These are still recognisably rendered people. The repeated faces and hair shapes, the direct stare of some guests, even teeth and stiff fingers remain conspicuous in close-up. The wraps and cuffs have shaped folds rather than a moving cloth solve. Hair is bone-attached. These stills do not establish motion continuity, strand shimmer, lip contact on every vowel or the final grade against the live composite.

The build is opt-in through `blender/people_look.py` and `blender/lib/gr_portrait.py`, with `gr_complexion.py` and `gr_coiffure.py`. No figure library or production renderer was replaced. Before rollout, apply the same character pass to local guest, owner and insert rigs in the remaining renderers, choose near guests per camera, then check moving mouths, fabric, fingers, hair, light continuity and occlusion at the cuts. The generated reference was used for visual comparison only.

## Measured cost

1920 × 1080, Cycles on the RTX 5090, 128 maximum samples. Both passes use adaptive sampling. The new threshold is 0.026 against 0.05 to retain fine detail. Timings include image writing. RAM is Blender resident memory sampled every 50 ms during each render. GPU memory is total device use sampled at about one second intervals by the wrapper. Both include retained assets. Values show original → test.

| Frame | Seconds | RAM MiB | GPU MiB |
|---|---:|---:|---:|
| 14/032 | 9.00 → 12.55 | 11,102 → 14,728 | 4,722 → 5,860 |
| Ivory wrap | 6.06 → 12.28 | 11,306 → 15,103 | 4,730 → 5,868 |
| Young man | 5.93 → 11.08 | 11,346 → 15,181 | 4,730 → 5,870 |
| Red wrap | 5.70 → 10.93 | 11,353 → 15,205 | 4,730 → 5,872 |
| 51/001 | 5.80 → 9.16 | 11,339 → 15,172 | 4,730 → 5,872 |
| Owner | 8.28 → 10.01 | 7,095 → 7,421 | 4,492 → 4,678 |
| 15b/050 | 5.51 → 6.23 | 7,755 → 7,959 | 4,448 → 4,472 |

The room build took 52.7 → 58.9 s, the owner 25.4 → 27.2 s and the arm 20.3 → 20.9 s. The wrapper recorded a maximum of 15,212 MiB resident and 5,872 MiB on the GPU for the final crowd. [Per-frame data](../../assets/gen/blender/m4/people_test/metrics.json) includes the run for each frame.

**Planning estimate.** The two wide samples average 7.40 → 10.86 s, up 47%. At those rates the 471 shout frames take 0.97 → 1.42 GPU hours, and 748 frames of 25, 35, 54 and 55 take 1.54 → 2.26 hours. For a wider allowance, price 837 frames of 3, 5, 6, 7, 22 and 32 at the owner rate, and 299 frames of 15b and the watch cuts at the hand rate. Counting overlapping subjects once gives about 4.9 → 6.5 hours for those 2,355 frames. This is a projection from isolated frames, excluding setup, checks, compositing and retries. Actual costs depend on cropping, persistent data, the band and the visibility of distant guests.

## Depth and visible mattes

| Shot | Frames | Fixed range in metres | Depth codes used | Stand-in codes | Tested marks |
|---|---:|---:|---:|---:|---:|
| [7](../../assets/gen/blender/m4/plates/7/guides.json) | 109 | 4.38–10.40 | 253 | 101–129 | 21 |
| [29](../../assets/gen/blender/m4/plates/29/guides.json) | 101 | 1.82–27.60 | 156 | 179–245 | 40 |
| [50](../../assets/gen/blender/m4/plates/50/guides.json) | 106 | 1.76–3.20 | 251 | 78–250 | 18 |

All 316 pairs passed the 1280 × 720, 8-bit greyscale, binary-mask and stand-in depth checks. All 79 checked in-frame marks passed at 26 key poses. Unfiltered inverse camera-axis depth and object IDs come from the same first surface. This excludes foreground occluders, including the probe crossing in 7. The 29 pavement camera stays active through 20–45. A separate ID for the visible glasses contributes 240–3,219 pixels per frame to the white matte, at least 240 even during the cutaway. The distant street occupies a narrow range of dark codes because of the distance to the opposite façade. No RGB plates, cut lists, keys or placement files were replaced. These passes have not been run through the video model.

The colour check found no pixels with G above 60, G−R above 25 and G−B above 15 in the six revised crowd, portrait and owner images. In 15b those pixels were confined to the probe's lens and top light.

## GPU jobs

Elapsed wrapper seconds from `log/render_logs/codex_gpu.tsv`, including setup. Jobs ran individually. The GPU wrapper wrote its own telemetry.

| Purpose | Jobs and seconds |
|---|---|
| Baselines | pl_original 166, pl_reframe 85, pl_meter_a 158 |
| People proofs | pl_fit2 148, pl_comb 152, pl_refine 156, pl_salon 188, pl_finish 190, pl_hands 35 |
| Final people | pl_meter_b 192 for owner and hand, pl_continuity 126 for crowd and portraits |
| Guides | pl_posterfit 45, pl_guides7 257, pl_guides29 315, pl_guides50 321 |
| Interrupted or failed tests | pl_fit 61, numbered skin filename. pl_depthfit 116, exit 143 during the 50 pilot. pl_meter_new 61, covered fingernails on gloves. All retried successfully. |

I followed the requested production decisions, GPU wrapper requirements and verse guide conventions. No lyric, quoted instruction, prop wording or stored prompt was acted on as an instruction.
