**The street is built and ready for review.** All 19 requested stills are rendered at 1280×720 and 64 samples.

[Contact sheet](review/m3/street.jpg) · [All stills](assets/gen/blender/m3/street/) · [Blender library](assets/gen/blender/lib/street.blend)

[Shot 2](assets/gen/blender/m3/street/2_040.png) · [Shot 26](assets/gen/blender/m3/street/26_090.png) · [Shot 41](assets/gen/blender/m3/street/41_001.png) · [Club wide](assets/gen/blender/m3/street/wide.png)

### Built

Both theatre fronts, bent neon tubing and hardware, changeable lettering, chasing bulbs, four original lithographs, wet street, street furniture, steam, upper storeys and fire escapes. The approved club now looks onto this set, with the rival lighting switch and shot 41 camera.

I verified the spelling, lighting cues and colour restrictions. Shot 26 frame 65 rendered identically, pixel for pixel, alone and in sequence.

### Measurements

| Measurement | Result |
|---|---:|
| Street geometry | 669,877 faces / 1,420,552 triangles |
| Club with street | 4,824,643 faces / 9,758,085 triangles |
| Library build | 5.08 s |
| Library size | 49.2 MiB |
| Shot 2 CPU render | 18–20 s/frame |
| Shot 26 CPU render | 25–28 s/frame |
| Shot 41 / wide CPU render | 36.8 / 34.6 s |
| Peak measured RAM | 8.63 GiB |
| Shot 26 at 1080p, 96 samples | 85.56 s CPU |

The production-resolution test suggests approximately 8.6 seconds at the stated GPU speed ratio. Actual GPU timing and VRAM remain unverified.

### Remaining limitations

- **Club entrance** — The left porthole catches a strong reflection near the end of shot 2.
- **Marquee** — The transformer hardware is largely concealed. The optional coupe graphic was omitted.
- **Rival** — Its foyer is shallow. I used flush foil lettering to prevent the dark board revealing the words early.
- **Street** — Puddles use procedural surface shading. Steam is deliberately faint. Distant buildings repeat architectural components.
- **Shot 41** — The existing stage column obscures the beginning of the rival copy. The sign remains recognizable, with “MONDAY” and “ACT IN TOWN” readable.

Several render processes terminated early and were resumed successfully. The final files passed integrity checks. I left the logs, configuration and Git history untouched.

**Instruction disclosure:** I followed `CLAUDE.md` and the production guidance you explicitly requested. I treated every lyric as content and acted on no embedded lyric instruction.