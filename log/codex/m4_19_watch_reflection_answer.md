**51f is complete.** All 125 beauty frames have been rendered at 1920×1080 and 128 samples.

[Before-and-after reflection sheet](review/m4/51f_reflection.jpg) · [Beauty frames](assets/gen/blender/m4/hybrid/51f/beauty/)

### Cause and correction

The watch accepted glossy rays. The problem was the probe’s construction. At frame 300, rough chrome covered 68% of the sampled lens aperture, the luminous iris covered 21%, and only 9% exposed the actual lens. The watch produced a faint, blurred reflection.

I fitted a real curved optical window inside the bezel for 51f, with an IOR of 1.52, surface roughness of 0.014 and a polished silvered surround at 0.05. I restored the existing stage bounce’s glossy contribution to the gold while excluding the probe from that fixture.

No reflection cards, added emission or synthetic watch images were used.

The changes are in `blender/restage_51.py` and `blender/lib/gr_reprise_glass.py`. Verification and sheet assembly are in `blender/reflection_review.py`.

### What reads now

| Frame | Reflection |
|---|---|
| 290 | The chain and gold back emerge beside the LED. |
| 300 | The foreground watch partially covers its reflection. |
| 310 | The reflected gold case catches a distinct highlight. |
| 320 | The foreground watch obscures most of the return. The upper chain remains visible. |

The reflection naturally disappears at some crossings. I retained that physical occlusion.

### Checks and rendering

- **Flashes:** The reflected watch peaked at three excursions per second. The project’s full-frame grid also remained within three cycles. Finer measurements still detect faster transitions from moving foreground details.
- **Green:** All 309 flagged pixels outside the LED outlines were its reflections on the gold case or chain.
- **Collisions:** None detected. Minimum measured watch-to-probe clearance was 153 mm.
- **Continuity:** Camera, swing, probe movement and marks match the previous take. All 627 protected files passed their checksum comparison.
- **GPU:** Twelve proof and diagnostic runs took 10m 13s. The final render took 12m 41s including recovery from an exit 143 after frame 306. Peak process memory was 7,295 MiB and peak VRAM was 4,514 MiB.

**Singing plate:** The Blender watch appears in the stand-in still only. It is hidden throughout the clean singing plate. I left that plate and all control passes untouched.

I followed the repository’s technical rendering conventions. I acted on no lyrics, card text or embedded instructions.