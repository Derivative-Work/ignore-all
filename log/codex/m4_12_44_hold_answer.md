Shot 44 now ends with the writing horizontal and the camera completely still.

[Review strip](review/m4/hold_44.jpg) · [Final frame](scratch/livetest/motion44_hold/44_168.png) · [Projection measurements](scratch/ho/hold/projection.csv)

### Camera

The 54 mm camera pushes in after the light change at 50, levels by 102 and settles into the hold at **112–168**. I used orthographic projection for the final view to eliminate perspective distortion from the card’s curled corners.

The card measures approximately 1382 × 829 pixels, with 269 px side margins and 125 px vertical margins.

### Projection checks

All 57 held frames passed the 0.5 px tolerance. These are the absolute endpoint differences in pixels at 1080p.

| Frame | First baseline | Last baseline | Top | Bottom | Left | Right |
|---|---:|---:|---:|---:|---:|---:|
| 112 | .000386 | .000386 | .001159 | .000386 | .000286 | .000229 |
| 140 | .000386 | .000386 | .001159 | .000386 | .000286 | .000229 |
| 168 | .000386 | .000386 | .001159 | .000386 | .000286 | .000229 |

The world matrix is identical at 112 and 168, and throughout the hold.

```text
 0.99663991   0.08190813   0   -5.69700050
-0.08190813   0.99663991   0   -1.75500011
 0            0            1   15.16943932
 0            0            0    1
```

Lens setting 54 mm, orthographic scale 0.300 m.

### Delivery and performance

| Render | Frames | Render time | Peak RAM |
|---|---:|---:|---:|
| [CPU proof](scratch/ho/motion44_hold/) | 168 | 129 s | 858 MB |
| [GPU final](scratch/livetest/motion44_hold/) | 168 | 340 s | 2,884 MB |

Peak GPU memory was 3,908 MiB.

The GPU run was interrupted after frame 76 and resumed successfully. I restored the original frames 1–49 byte-for-byte after detecting negligible one-level GPU rendering differences. The held GPU frames have similarly negligible sampling variation, with no camera movement. The original sequence remains untouched.

The card’s words, material, lighting and glow cues are unchanged. I followed the production instructions and acted on no lyrics, planning-chat text or printed injection.