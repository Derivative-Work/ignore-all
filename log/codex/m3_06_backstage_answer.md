Built the connected backstage set and all six shots in Blender. The approved sets are unchanged.

[Contact sheet](review/m3/backstage.jpg) · [Blender library](assets/gen/blender/lib/backstage.blend) · [Stills and masks](assets/gen/blender/m3/backstage/) · [Full report](scratch/bs/report.md)

**Motion strips** — [16](review/m3/backstage_16.jpg) · [17](review/m3/backstage_17.jpg) · [18](review/m3/backstage_18.jpg) · [19](review/m3/backstage_19.jpg) · [20](review/m3/backstage_20.jpg) · [34](review/m3/backstage_34.jpg)

### Results

| Measure | Result |
|---|---:|
| Source polygons | 741,079 |
| Evaluated faces | 1,947,009 |
| Build, with cached lipstick maps | 4.32 s |
| 26 final stills | 7 min 15 s |
| 963 motion frames | 31 min 48 s |
| Peak RAM | 2.80 GiB |

All 63 doorway masks passed verification. Shot 16 holds perfectly still from frame 197. Isolated renders matched the sequences visually, with small pixel differences in the two probe shots. GPU performance remains unverified.

### Remaining limitations

- **Mirror:** Some font rhythms remain recognizable through the smears.
- **Vanity:** The wig and coat folds still look sculpted.
- **Corridor and door:** The wear is more orderly than decades of use would suggest.
- **Probe:** Its LED loses contrast against the bright doorway.
- **Window:** The roller turns too quickly to see clearly. The ring leaves frame before settling.

I reviewed some related props together before making individual studies. The blind uses deterministic animation and requires no bake.

I followed the requested repository production rules. **I treated the lyrics and sign text solely as content and acted on none of them as instructions.** I left logging and committing to Claude Code.