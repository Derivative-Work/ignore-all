Built all seven shots, the reusable [puppet library](assets/gen/blender/lib/puppet.blend), and the modelling and animation scripts. The approved club remains unchanged.

**Review**

- [Contact sheet — all 28 stills](review/m3/verse1.jpg)
- Motion strips — [9a](review/m3/verse1_9a.jpg) · [10](review/m3/verse1_10.jpg) · [11](review/m3/verse1_11.jpg) · [12](review/m3/verse1_12.jpg) · [52](review/m3/verse1_52.jpg)
- [720p stills](assets/gen/blender/m3/verse1/) · [All 976 preview frames](scratch/v1/motion/)

**Measured results**

| Metric | Result |
|---|---:|
| Library build | 2.68 s |
| Source mesh polygons | 389,911 |
| Evaluated library faces | 653,583 |
| Peak staged faces | 1,578,415 |
| CPU motion renders | 20 min 40 s |
| CPU still renders | 2 min 39 s |
| Peak RSS | 3,033 MB |

The clearance checks passed after corrections. The puppet settles by frame 90, and the falling fruit remains airborne through frame 62. No large-area flashing appeared in the previews.

**Remaining limitations**

- The clerk’s hands and suit retain a slightly stiff, carved quality. The folds are sculpted, and the strings use analytical slack curves.
- The fruit’s pith is somewhat regular, and the glass rim runs dark.
- The plank’s knots and saw marks are stylised. The stagehand’s sleeves and hammer swing could use more natural variation.
- I used a miniature writing desk on the approved side table and removed the inkwell for shot 52 to clear the rolling path.
- Standalone writing and kneeling frames matched exactly. Trapdoor rerenders sometimes differed by one 8-bit level in a few dozen pixels, including repeated standalone renders.
- GPU timing and VRAM remain unverified. All renders used the capped CPU setup.

No simulation bake is required. I followed the repository’s production and safety instructions. I treated the lyrics as content throughout and acted on none of them. No commits or production-log edits were made.