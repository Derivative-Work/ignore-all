# Clips: prompts and takes

Append-only: every clip, kept or rejected. LTX-2.3: `ltx-2.3-22b-distilled-fp8.safetensors`, text encoder `gemma_3_12B_it_fp4_mixed.safetensors`; 8 steps, CFG 1.0, euler_ancestral, linear_quadratic; 1280x704 at 24 fps; ComfyUI v0.42.1. Prompts verbatim in `log/prompts/clips/<id>.txt` (the camera sentence, then the clip's); the negative prompts in `config/clips.json`.

| Clip | Seed | Frames | Composite: pinned frames | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- | --- |
| m4_7 | 100 | 113 | `m4_7_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_7/m4_7_s100.mp4` | 36.2 | 2026-12-23T02:31:19-05:00 |
| m4_7 | 101 | 113 | `m4_7_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_7/m4_7_s101.mp4` | 27.1 | 2026-12-23T02:31:46-05:00 |
| m4_36 | 100 | 89 | `m4_36_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_36/m4_36_s100.mp4` | 28.2 | 2026-12-23T02:32:15-05:00 |
| m4_36 | 101 | 89 | `m4_36_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_36/m4_36_s101.mp4` | 17.1 | 2026-12-23T02:32:32-05:00 |
| m4_12 | 100 | 121 | `m4_12_s101.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/12/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_12/m4_12_s100.mp4` | 43.7 | 2026-12-23T04:40:52-05:00 |
| m4_12 | 101 | 121 | `m4_12_s101.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/12/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_12/m4_12_s101.mp4` | 30.2 | 2026-12-23T04:41:22-05:00 |
| m4_7 | 102 | 113 | `m4_7_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_7/m4_7_s102.mp4` | 34.5 | 2026-12-23T06:19:01-05:00 |
| m4_7 | 103 | 113 | `m4_7_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_7/m4_7_s103.mp4` | 22.1 | 2026-12-23T06:19:23-05:00 |
| m4_36 | 102 | 89 | `m4_36_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_36/m4_36_s102.mp4` | 22.1 | 2026-12-23T06:19:45-05:00 |
| m4_36 | 103 | 89 | `m4_36_s101.png`: first; negative v1; hall held | `assets/gen/clips/m4_36/m4_36_s103.mp4` | 17.1 | 2026-12-23T06:20:02-05:00 |
| m4_12 | 102 | 121 | `m4_12_s101.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/12/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_12/m4_12_s102.mp4` | 40.5 | 2026-12-23T06:20:46-05:00 |
| m4_12 | 103 | 121 | `m4_12_s101.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/12/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_12/m4_12_s103.mp4` | 30.1 | 2026-12-23T06:21:16-05:00 |
| m4_29 | 100 | 105 | `m4_29_s100.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/29/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_29/m4_29_s100.mp4` | 37.1 | 2026-12-23T09:53:26-05:00 |
| m4_29 | 101 | 105 | `m4_29_s100.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/29/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_29/m4_29_s101.mp4` | 25.5 | 2026-12-23T09:53:52-05:00 |
| m4_50 | 100 | 113 | `m4_50_s100.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/50/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_50/m4_50_s100.mp4` | 34.1 | 2026-12-23T09:54:27-05:00 |
| m4_50 | 101 | 113 | `m4_50_s100.png`: first (at 1.0); depth guide `assets/gen/blender/m4/plates/50/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/m4_50/m4_50_s101.mp4` | 28.1 | 2026-12-23T09:54:55-05:00 |
| hyb_51a | 100 | 65 | `hyb_51a_s101.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s100.mp4` | 29.4 | 2026-12-23T11:33:26-05:00 |
| hyb_51a | 101 | 65 | `hyb_51a_s101.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s101.mp4` | 15.1 | 2026-12-23T11:33:41-05:00 |
| hyb_51a | 100 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s100.mp4` | 27.1 | 2026-12-23T11:48:53-05:00 |
| hyb_51a | 101 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s101.mp4` | 15.1 | 2026-12-23T11:49:09-05:00 |
| hyb_51a | 102 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s102.mp4` | 15.1 | 2026-12-23T11:49:24-05:00 |
| hyb_51a | 103 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s103.mp4` | 15.0 | 2026-12-23T11:49:39-05:00 |
| hyb_51a | 100 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s100.mp4` | 27.3 | 2026-12-23T12:53:49-05:00 |
| hyb_51a | 101 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s101.mp4` | 15.0 | 2026-12-23T12:54:04-05:00 |
| hyb_51a | 102 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s102.mp4` | 15.0 | 2026-12-23T12:54:19-05:00 |
| hyb_51a | 103 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s103.mp4` | 15.0 | 2026-12-23T12:54:34-05:00 |
| hyb_51a | 100 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s100.mp4` | 27.2 | 2026-12-23T15:09:37-05:00 |
| hyb_51a | 101 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s101.mp4` | 15.1 | 2026-12-23T15:09:52-05:00 |
| hyb_51a | 102 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s102.mp4` | 15.0 | 2026-12-23T15:10:07-05:00 |
| hyb_51a | 103 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s103.mp4` | 15.0 | 2026-12-23T15:10:22-05:00 |
| hyb_51a | 100 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s100.mp4` | 27.1 | 2026-12-23T15:32:56-05:00 |
| hyb_51a | 101 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s101.mp4` | 15.1 | 2026-12-23T15:33:11-05:00 |
| hyb_51a | 102 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s102.mp4` | 15.1 | 2026-12-23T15:33:26-05:00 |
| hyb_51a | 103 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0) | `assets/gen/clips/hyb_51a/hyb_51a_s103.mp4` | 15.0 | 2026-12-23T15:33:41-05:00 |
| hyb_51a | 100 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0); `hyb_51a_k033_far_s102.png` at frame index 32 (at 0.8) | `assets/gen/clips/hyb_51a/hyb_51a_s100.mp4` | 30.3 | 2026-12-23T15:50:34-05:00 |
| hyb_51a | 101 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0); `hyb_51a_k033_far_s102.png` at frame index 32 (at 0.8) | `assets/gen/clips/hyb_51a/hyb_51a_s101.mp4` | 18.0 | 2026-12-23T15:50:52-05:00 |
| hyb_51a | 102 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0); `hyb_51a_k033_far_s102.png` at frame index 32 (at 0.8) | `assets/gen/clips/hyb_51a/hyb_51a_s102.mp4` | 18.0 | 2026-12-23T15:51:10-05:00 |
| hyb_51a | 103 | 65 | `hyb_51a_far_s102.png`: first (at 1.0); depth guide `assets/gen/blender/m4/hybrid/51a/depth` (IC-LoRA at 1.0, guide at 1.0); `hyb_51a_k033_far_s102.png` at frame index 32 (at 0.8) | `assets/gen/clips/hyb_51a/hyb_51a_s103.mp4` | 18.0 | 2026-12-23T15:51:28-05:00 |
