Built all five inserts in [club_inserts.py](blender/club_inserts.py) without changing the approved club renderer.

**[Contact sheet](review/m3/club_inserts.jpg)** · Motion strips for [25](review/m3/club_inserts_25.jpg), [35](review/m3/club_inserts_35.jpg), [49](review/m3/club_inserts_49.jpg), [54](review/m3/club_inserts_54.jpg) and [55](review/m3/club_inserts_55.jpg).

Delivered all 25 stills at 1280×720, 64 samples, and all 838 motion frames at 640×360, 16 samples.

| Shot | Faces | Build | CPU still/frame |
|---|---:|---:|---:|
| 25 | 828k | 0.7 s | 5.6 s |
| 35 | 3.15m | 25.3 s | 6.9 s |
| 49 | 825k | 0.7 s | 6.3 s |
| 54 | 964k | 4.3 s | 5.4 s |
| 55 | 954k | 4.6 s | 5.9 s |

Peak RSS was **5,884 MB**. GPU timing and VRAM remain unverified.

**Visual findings and remaining limitations**

- **Cards:** All six names are legible. The spots snap together at 73.
- **Crowd:** Eight posed library figures populate the tables and booths. I corrected hand intersections and lamp obstructions. The guests remain static, and their expressions and hair are the weakest close-up details.
- **Way out:** Built the tube, carrier, lever, telephone and stand around the approved microphone. The telephone dial is unlettered, and handling wear is subtle.
- **Coffee:** The stain is integrated into the linen shader. The dropped napkin reuses the club’s folded-cloth model.
- **Tote:** The flaps turn and rebound on cue. The intermediate digits pass during the full decimal turn. The concealed mechanism is simplified. The foreground heads leave the frame as the camera closes in.

The brightness checks found no repeated large-area flashing. Three tote frames rendered out of sequence matched their original motion frames pixel for pixel.

I followed the repository’s production and safety rules. No lyrics were acted on as instructions. No commits or production logs were changed.