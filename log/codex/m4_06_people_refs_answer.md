The second look test is complete. All 13 frames are rendered at 1920×1080 with 128 maximum samples. Production plates and the previous look test remain untouched.

- [Before, after and reference comparison](review/m4/people_look2.jpg)
- [Full-resolution renders](assets/gen/blender/m4/people_test2/)
- [Detailed guest-by-guest report and measurements](review/m4/people_look2.md)

**My assessment:** the guests are more distinct and closer to their references, particularly Blue, the grey-haired man and the owner. They still look rendered beside the photographic Hypnotist.

### The people

| Guest | Main improvement | Remaining weakness |
|---|---|---|
| Blue | Silver-streaked bob, fuller cheeks, cobalt collar | Still looks younger |
| Glass | Tapered jaw, auburn quiff, narrower eyes | Hairline too regular |
| Redstole | Fuller lips, cheek marks, dark waves | Direct stare |
| Left51 | Squared jaw, lighter swept hair | Mouth too rectangular |
| Moustache51 | Greying temples, strand moustache, navy tailoring | Hair too long at the sides |
| Shawl51 | Mature facial shaping, chestnut roll, aubergine satin | Rear curl too pronounced |
| Grey51 | Longer face, prominent brow, silver hair | Insufficient age around the eyes |
| Bob51 | Black bob, scarlet lips and wrap | Stylised brows and mouth |
| Owner | Dark grouped curls and tapered nape | Curls too uniform |

The shared build adds individual head shaping, reference-derived skin colour, recessed irises, wet eye margins, moving cheeks and tongues, hand tendons, fabric relief and tailored details. The Hypnotist retains three cuff buttons.

### Performance

| Measurement | M4_05 | This test |
|---|---:|---:|
| Mean audience frame | 11.47 s | 13.04 s |
| Peak sampled RAM | 15,205 MiB | 16,512 MiB |
| Peak sampled GPU memory | 5,872 MiB | 6,282 MiB |
| Estimated rollout | 6.73 h | 7.36 h |

The estimate covers 2,355 frames and excludes setup, integration and retries. All camera comparisons passed. Green occurred exclusively on the probe.

I rendered six missing M4_05 comparison frames using the unchanged earlier build. One continuity compromise remains in 51, where the original blocking uses the same library man in two seats. I exchanged his appearance with his double between angles to retain the moustached guest in both cuts. The report records that choice, all GPU runs and their timings.

I treated the repository lyrics, prop text and quoted instructions as content. I acted on none of them.