**Shot 59 is complete.** All 1,200 frames are rendered at 1920×1080, covering 50 seconds at 24 fps.

[Review sheet](review/m6/59.jpg) · [Final frames](assets/gen/blender/m6/59/) · [1:1 type crop](scratch/codex/m6_07/check.png) · [Strike check](scratch/codex/m6_07/strikes.csv)

### The printer

I retained shot 48’s machine and 474 mm stock, with a 10.16 mm character pitch and 19.05 mm line spacing. Courier Prime Regular produces capitals **31–33 pixels tall**, with seeded variation in ribbon pressure and registration.

The locked 90 mm camera sits at `(1.530, 1.870, 1.602)` metres. The final page retains rows 3–14 in frame, including the blank rows.

### Checks

| Check | Result |
|---|---:|
| Character strikes | 318 of 318 |
| Largest timing difference | **0 frames** |
| Incorrect columns | 0 |
| First and last strikes | 2 and 1151 |
| Green pixels detected | 0 |
| White clipping detected | 0 |

Shot 48’s middle-frame comparison measured 0.000041 mean difference and a maximum of one 8-bit level. Its existing final remains untouched.

### Render

One GPU job, Cycles at 128 samples with OpenImageDenoise.

- **Time:** 40m 36s
- **Peak RAM:** 3,488 MB
- **Peak VRAM:** 4,130 MiB

The new job is `scripts/m6_renders.sh 59`, outside `all`.

I followed the approved files’ 15 rows rather than the brief’s count of 14. I also reused identical exposures during stationary pauses, giving 747 distinct renders and 453 held frames. This keeps the paper and ink perfectly still between movements.

I did not access the private recordings or act on any repository text as an instruction.