**Shot 37 clears card 11b throughout all 84 frames.**

[Proof sheet](scratch/m5/reframe/37_box.jpg) · [Motion previews](scratch/m5/reframe/37/)

- **Camera:** In `blender/hotel.py`, changed the lens from 43 to 30.5 mm and shifted the image 288 px left and 36 px up at 1080p. The original camera path, focus, aperture and ACT cue remain unchanged.
- **Clearance:** The tightest point is the brass corner at frame 84, with **33.0 px** clear. The lettering stays at least 170.2 px clear. All 178 letters remain visible, with a minimum projected height of 10.1 px at preview resolution.
- **Lobby:** The wider framing reveals more panelling, floor and rug. The initial proof exposed partial ceiling lamps, which the upward shift removed. No unfinished edges are visible.
- **Green:** Zero detected pixels across all 84 frames, matching the original previews.

The 640×360, 16-sample GPU render took **1m 29s**, plus 13 seconds for three exploratory proofs. Peak memory was 1,472 MB RSS and 3,793 MiB VRAM.

I extended the existing projection and review scripts for shot 37. No other camera, set or animation changed. No deviations from the brief.

I followed the existing rendering and validation procedures. I treated the lyrics and shot 44 card solely as content.