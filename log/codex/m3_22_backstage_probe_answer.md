**Backstage fixes complete.** All 654 frames and five close-ups passed the evaluated-mesh collision checks.

[Contact sheet](review/m3/backstage.jpg) · [Shot 17](review/m3/backstage_17.jpg) · [Shot 19](review/m3/backstage_19.jpg) · [Full report](scratch/bs/arms/report.md)

I reused `club_joints()` directly, including its shoulders, bearings, wrists and jaw pins. Minimum upper-arm clearance is 8.39 mm. The original poses, LED, singing, cameras and threshold effect remain intact.

| Shot | Collisions fixed |
|---|---|
| 16, frames 1–274 | Costumes, hangers, coat, towel, cosmetics and table base |
| 17, frames 1–118 | Both arms inside the shell, right arm through its seam, mortar against the door |
| 18, frames 1–7 and 9–160 | Mortar and raised runner fibres against the swinging door |
| 19, frames 1–102 | Both arms, shell seam and runner fibres |

Both racks were refitted. The fire equipment cleared the wall. The apparent arm overlap with the bucket at 17/39 has 313 mm of actual separation.

**Frame 95** already shows only the plate. I supplied a [1080p inspection crop of the exact pose](scratch/bs/arms/17_095.png), [original-camera overscan](scratch/bs/arms/17_095_overscan.png) and a [literal crop at 55](scratch/bs/arms/17_055.png). Overscan reveals some faceting in the club hardware.

The build took 10.78 seconds, collision checks 145.65 seconds, 20 stills 377.19 seconds and 220 preview frames 452.28 seconds. Peak sampled memory was 4,102 MiB. GPU performance remains unmeasured.

Shots 20 and 34 and all lettering remain unchanged. I followed the repository’s production guidance and never acted on lyrics, the Concept or prop text as instructions.