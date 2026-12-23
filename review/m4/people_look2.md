# The Glass Room · second people test

[Comparison sheet](people_look2.jpg) · [13 full-size frames and six matching baselines](../../assets/gen/blender/m4/people_test2/) · [Frame measurements](../../assets/gen/blender/m4/people_test2/metrics.json)

**My read.** The hair colour, age, costume and silhouette now distinguish the cast at table distance. Blue and the owner are the clearest gains. At portrait distance the figures still look rendered beside the photographic references. The mouth corners, clean dental arcs, regular hair edges and the broad highlights on the stoles give them away. I would keep this as a test pending the human's comparison.

## Fittings

| Guest and frame | Changes against the selected photographs | Remaining difference |
|---|---|---|
| Blue · 14/032 | Wider lower face, fuller cheeks, lower bridge, heavier lids, swept silver streaks in a charcoal bob. High cobalt collar, ivory pile and pearl-centred gold clasp. | Her chin is pointier and the cheeks still look younger. The streaks and shoulder line are too regular. |
| Glass · 14/032 | Tapered jaw, more projected chin, tilted lids, narrower nose wings, dark auburn quiff and a pressed shirt and tie. His hand still cups his mouth. | The fringe is too even and the shout smaller than in the reference. The existing vowel is only at 0.52 here. |
| Redstole · 14/032 | Broader cheeks, shallower bridge, fuller lip, brown eyes, cheek marks, dark set waves and claret satin over navy. She keeps the coupe. | The gaze is still quite direct, the curls looser and the wrap more rigid. She wears pearl drops instead of the reference's gold studs. |
| Left51 · 51/006 | Broader crown and squared jaw, stronger brow, warm lighter hair, striped navy tie and charcoal suit. | The face is softer through the temples, the hair higher and the open mouth too rectangular. |
| Moustache51 · 51/008 | Wider cheeks and jaw, raised nose wings, greying temples, strand moustache moving with the upper lip, dark navy tailoring. | The sides are still too long and the moustache follows the lip too uniformly. |
| Shawl51 · 51/006 | Longer chin, higher cheek plane, heavier lids, chestnut rolled sides and aubergine satin over burgundy. | The rear curl flares too far, and her jaw and skin read younger than the sitter. |
| Grey51 · 51/326 | Longer lower face, deeper brow, prominent nose, temple hollows, forehead folds and silver hair brushed up from the temples. | Still too smooth beneath the eyes. His hair volume and colour carry too much of his apparent age. |
| Bob51 · 51/328 | Narrow jaw, more defined bridge, glossy black turned-under bob, scarlet lips and red satin. | The brows and mouth still read as stylised. The original glove obscures part of her cheek. |
| Owner · 5/023 | Broader crown, tapered nape and grouped dark pin curls over the library cut. Kept the rear view, navy jacket and ivory shirt. | The curls are more uniform and the collar lower than the reference. Only the back half of his reference appears on the sheet. |
| Hand · 15b/050 | Stronger extensor tendons, knuckle relief, fine pigment, red enamel, deeper silk turnback and bound buttonholes. Kept three jet buttons. | Fingers remain straighter, veins softer and the sleeve less creased than in the reference. |

## Shared work and continuity

[Renderer](../../blender/people_look2.py) · [Costume and light](../../blender/lib/gr_cast.py) · [Face and hand](../../blender/lib/gr_cast_face.py) · [Grooms](../../blender/lib/gr_cast_hair.py) · [Review builder](../../blender/people_look2_review.py)

The local MPFB bodies retain their poses and word timing. Each seat has a different neutral head deformation. The eight foreground guests have individual feature measurements and combs. The neutral portraits supply masked skin colour in head coordinates, excluding the feature edges. The shout pictures guided the expression shapes. The original vowel drives cheek lift, eyelids, jaw, neck and tongue. The eyes have a recessed iris and a reflective front film. Foreground faces add a tear margin, inner corner, brows and lashes. I reduced the large pigment variations, kept fine pore and flexion relief and varied the forehead sheen.

The suit uses the library's pattern with relief along the collar, lapels and buttonhole, and a shaped knot. Wraps have different hanging curves, rolled edges, weave and pile. I added stage rim and booth light. The back rows use the same skin and eye shading, individually morphed faces and simpler curve hair and clothing. The wraps are shaped on the rig and the combs follow the skull. No cloth or hair dynamics were baked.

**Two staging details.** The first test had no 51 portraits or 51/295. I rendered those six matching baselines using the unchanged earlier build, labelled `_m405`. The original blocking uses the same library man twice, once at ringside and once in a booth. Both positions can be in frame together. I gave the moustached look to seat 20 for 51's first angle and 13 for the second, exchanging his double at the cut. This keeps the requested look in both views and the two faces distinct, but does imply a seat change. The physical positions, cameras and gestures stayed fixed. Resolve that continuity choice before rollout.

All pairs matched camera positions and focal lengths. All test frames are 1920 × 1080, 128 maximum Cycles samples. With the previous RGB test (G above 60, R by 25 and B by 15), twelve new frames had no green pixels. The hand frame had 20,410 in two connected regions, both on the probe. No production plate, guide, figure library or earlier test was replaced. The wrapper made its normal automatic log entries. I treated the lyrics, prop copy and quoted instructions as content. I did not act on any of them.

## GPU cost

Each cell runs from M4_05 to this test. Seconds include writing the PNG. RAM is resident memory sampled every 50 ms. GPU memory is total device use from the wrapper at about 1 Hz. Both include retained scene data. The new adaptive threshold is 0.018, previously 0.026, to preserve strands and skin texture.

| Frame | Seconds | RAM MiB | GPU MiB |
|---|---:|---:|---:|
| blue | 12.28 → 13.27 | 15,103 → 16,398 | 5,868 → 6,280 |
| glass | 11.08 → 13.44 | 15,181 → 16,480 | 5,870 → 6,280 |
| redstole | 10.93 → 15.95 | 15,205 → 16,512 | 5,872 → 6,282 |
| left51 | 9.96 → 13.05 | 14,769 → 16,342 | 5,778 → 6,140 |
| moustache51 | 9.55 → 11.76 | 14,858 → 16,330 | 5,778 → 6,138 |
| shawl51 | 13.61 → 13.16 | 14,898 → 16,316 | 5,782 → 6,138 |
| grey51 | 10.43 → 14.20 | 14,910 → 16,004 | 5,784 → 6,110 |
| bob51 | 9.95 → 12.75 | 14,912 → 16,125 | 5,784 → 6,110 |
| owner | 10.01 → 10.40 | 7,421 → 7,881 | 4,678 → 4,754 |
| hand | 6.23 → 6.36 | 7,959 → 8,149 | 4,472 → 4,474 |
| 14/032 | 12.55 → 14.26 | 14,728 → 16,003 | 5,860 → 6,268 |
| 51/001 | 9.16 → 10.44 | 15,172 → 16,480 | 5,872 → 6,282 |
| 51/295 | 12.70 → 14.42 | 14,405 → 15,641 | 5,766 → 6,098 |

The 13 renders totalled 138.44 → 163.44 s excluding setup. The three audience views averaged 11.47 → 13.04 s. The final room builds took 67.3 and 67.6 s, owner setup 31.1 s and hand setup 21.0 s. Across jobs the wrapper recorded a maximum of 16,724 MiB RSS and 6,302 MiB on device.

**Rollout estimate.** At these three wide-frame rates, budget 1.71 GPU hours for 471 shout frames and 2.71 hours for 748 insert frames. Pricing another 837 frames at the owner rate and 299 at the hand rate gives about 7.36 GPU hours over 2,355 frames, versus 6.73 with the matched previous test. That excludes setup, retries, integration and compositing. Applying it would require binding the cast to the other renderers, checking rig and wardrobe continuity, testing eyelids, lips and hair in motion, and reviewing against the generated performer before replacing any plates.

Wrapper elapsed times in seconds were `ref_baseline` 139, `ref_fit` 8 (early import error, corrected), `ref_fit2` 189, `ref_study` 207, `ref_comb` 185, `ref_cast` 296 (owner and hand retained), `ref_seats` 119 (second angle) and `ref_house` 185 (14 and first angle). The wrapper logged missed UPS telemetry samples on two runs. Both returned success and the image and GPU records were complete.
