**The revised tangerines are ready for review.**

[Side-by-side comparison sheet](review/m4/tangerine_ab.jpg) · [New close-up](assets/gen/blender/m4/tangerine_r2/p_tangerines.png) · [All six renders](assets/gen/blender/m4/tangerine_r2/)

### What changed

- **Rind** — finer oil-gland dimples, softer waxy reflections, uneven orange colouring, warmer shoulders, small blemishes and dry brown stalk scars.
- **Peel** — independently curling petals with ragged edges, 2–3 mm thickness and a porous white lining.
- **Segments** — eleven individually modelled crescents with recessed seams, elongated juice sacs and subsurface scattering.
- **Pith** — irregular branching fibres across the flesh and broken fibres along the tears.

I took these characteristics from both references. Everything is procedural, with no reference pixels used as textures.

### Checks and performance

| Measure | Original | Revised |
|---|---:|---:|
| Fruit mesh polygons | 322,384 | 287,602 |
| Evaluated polygons | 352,052 | 325,341 |
| Peeled fruit mesh polygons | 236,032 | 201,250 |

The revised library built in **8.82 seconds**. The six final GPU renders took **26.33 seconds** of render time, 81 seconds including wrapper overhead. Peak RAM was 4,127 MB and peak VRAM was 4,382 MiB.

All six renders passed the resolution, sample-count and green-pixel checks. No fruit-to-fruit or fruit-to-glass intersections were detected. The rolling fruit's geometry, animation, bowl arrangement, card and poem remain unchanged. The original library is preserved as `puppet_r1.blend`, and the M3 stills passed their checksum comparison.

**Remaining limitations:** the pith is still more regular than the photographic reference, and the finest fibres disappear in the wider shots. The improvement is most apparent in the close-up and shot 52.

I followed the repository's production guardrails and rendering procedures. I treated the lyrics, title and poem solely as content and acted on none of them.