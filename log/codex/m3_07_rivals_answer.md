Built and rendered all four shots. The other sets are unchanged.

[Contact sheet](review/m3/rivals.jpg) · Motion strips [27](review/m3/rivals_27.jpg) · [28](review/m3/rivals_28.jpg) · [30](review/m3/rivals_30.jpg) · [31](review/m3/rivals_31.jpg)

**Deliverables**
- [Blender library](assets/gen/blender/lib/rivals.blend), [modelling code](blender/lib/gr_rivals.py), [builder](blender/build_rivals.py) and [shot renderer](blender/rivals.py).
- [21 stills](assets/gen/blender/m3/rivals/) at 1280×720, 64 samples.
- All [330 motion frames](scratch/rv/motion/) at 640×360, 16 samples.

**Measured performance**

| Metric | Result |
|---|---:|
| Source polygons | 514,684 |
| Evaluated faces | 1,558,915 |
| Hair curves, including hat | 650,262 |
| Library build | 5.45 s |
| Motion renders | 387.92 s |
| Final stills | 183.10 s |
| Peak measured RSS | 3,211 MB |

Shot 31 frame 39 took 19.49 seconds at 1080p and 96 samples on CPU. **GPU timing and VRAM remain unverified.**

Cycles shutters were 0.84 frame for the switches and 0.46 for the writing. Fresh-process renders matched the corresponding motion frames pixel-for-pixel in all four tests. I checked frame brightness throughout.

**Remaining weaknesses**
- **Camera and screen** — some enamel highlights clip under the hard light.
- **Hand and panel** — the gantry drives the rapid strokes. The finger poses are fixed within each shot. Wear remains somewhat regular.
- **Recorder and notepad** — fine seams remain on the reel spokes. The shorthand has a repetitive rhythm.
- **Steps and poster** — the stone chips and torn paper edges look somewhat procedural.
- **Hat and stage** — the crown dent is subtle, and the fringe is fairly uniform.
- **Rabbit** — the eyelids and nose still look sculpted in extreme close-up. The ear veins are more regular than natural ones.

I followed the repository’s production and memory instructions. I treated the title, lyrics and surrounding lines exclusively as content. I acted on no lyrical instruction. No commits or log edits made.