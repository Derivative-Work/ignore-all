**Shot 32 is complete.** The owner pushes back the chair, rises with the cup and saucer, and walks into the house. The probe remains facing the act. No approved shots were changed.

[Contact sheet](review/m3/club_exit.jpg) · [Motion strip](review/m3/club_exit_32.jpg)

All seven stills and four close-ups are in `assets/gen/blender/m3/club_exit/`. All 86 motion frames are in `scratch/ce/exit_motion/`.

### Rendering

| Measure | Result |
|---|---:|
| Faces | 2,505,682 |
| Triangles | 5,041,914 |
| Scene build | 16.5–17.1 s |
| Motion, 640×360, 16 samples | 2.20 s/frame |
| Stills, 1280×720, 64 samples | 9.06 s/frame |
| Peak RAM | 5,369 MB |

CPU measurements only. GPU performance and VRAM remain unverified.

### Review findings

- **Owner:** The face stays hidden throughout. I corrected shoe contact, the wide pivot and knee intersections. The first turning step is still slightly broad.
- **Suit:** The collar, seams, vent, elbow folds and trousers move with the figure. I used frame-driven sculpting, so no cloth bake is required. Some folds remain more regular than natural wool.
- **Table:** The cup travels level, the ring remains and the chair stays angled. The pickup uses fitted finger positions, with approximate contact during the wrist turn. `CHAIR_END` and `CHAIR_ANGLE` are ready for matching 49.
- **House:** Six guests lean and shout on cue. Their mouth movement is simple. The camera holds slightly wider than 22 to keep the exit visible.
- **Probe:** The voice track stays at `led=0.3`, `sing=0` throughout. No smoothing was necessary.

I followed the repository’s production instructions and guardrails. I treated all lyrics as content and acted on none of them.