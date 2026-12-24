# Lip-sync test: prompts and takes

Append-only: every take, kept or rejected. LongCat-Video-Avatar 1.6 through the ComfyUI node pack ComfyUI-LongCat-Avatar (Twelve Months decisions 3): transformer `longcat-video-avatar/longcat_video_avatar_1.6_int8_convrot.safetensors`, LoRAs `longcat-video-avatar/longcat_video_avatar_1.6_dmd_lora_bf16.safetensors` and `longcat-video-avatar/longcat_video_avatar_1.6_opsd_lora_bf16.safetensors`, text encoder `umt5_xxl_fp16.safetensors`, VAE `wan_2.1_vae.safetensors`, audio encoder `whisper_large_v3_encoder_fp16.safetensors`; the distilled node: 8 steps, euler, cfg 1, mix_steps 4, mix_alpha 1.0, ref_img_index 10; 25 fps, 93-frame segments continuing from 13. Prompts verbatim in `log/prompts/lipsync/<clip>.txt`; seeds from `config/seeds.json`.

| Take | Clip (song s) | Seed | Size | Still | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| shot4_720p_gated_s100 | 3.10–9.60 (gated) | 100 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s100.png` | `assets/gen/lipsync/longcat/shot4_720p_gated_s100.mp4` | 517.5 | 2026-12-20T02:40:56-05:00 |
| shot8_720p_gated_s100 | 21.80–28.30 (gated) | 100 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s100.png` | `assets/gen/lipsync/longcat/shot8_720p_gated_s100.mp4` | 515.6 | 2026-12-20T02:49:34-05:00 |
| shot4_720p_gated_s101 | 3.10–9.60 (gated) | 101 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s100.png` | `assets/gen/lipsync/longcat/shot4_720p_gated_s101.mp4` | 515.8 | 2026-12-20T02:58:14-05:00 |
| m4_4_720p_gated_s100 | 6.17–9.54 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s100.png` | `assets/gen/lipsync/longcat/m4_4_720p_gated_s100.mp4` | 268.3 | 2026-12-23T01:25:27-05:00 |
| m4_4_720p_gated_s101 | 6.17–9.54 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s100.png` | `assets/gen/lipsync/longcat/m4_4_720p_gated_s101.mp4` | 263.3 | 2026-12-23T01:29:50-05:00 |
| m4_15_720p_gated_s100 | 69.83–73.50 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s102.png` | `assets/gen/lipsync/longcat/m4_15_720p_gated_s100.mp4` | 266.5 | 2026-12-23T01:34:20-05:00 |
| m4_15_720p_gated_s101 | 69.83–73.50 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s102.png` | `assets/gen/lipsync/longcat/m4_15_720p_gated_s101.mp4` | 263.3 | 2026-12-23T01:38:44-05:00 |
| m4_23_720p_gated_s100 | 143.71–145.67 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s100.png` | `assets/gen/lipsync/longcat/m4_23_720p_gated_s100.mp4` | 266.6 | 2026-12-23T01:43:13-05:00 |
| m4_23_720p_gated_s101 | 143.71–145.67 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s100.png` | `assets/gen/lipsync/longcat/m4_23_720p_gated_s101.mp4` | 263.4 | 2026-12-23T01:47:37-05:00 |
| m4_47_720p_gated_s100 | 265.33–270.75 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s101.png` | `assets/gen/lipsync/longcat/m4_47_720p_gated_s100.mp4` | 515.3 | 2026-12-23T01:56:15-05:00 |
| m4_47_720p_gated_s101 | 265.33–270.75 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s101.png` | `assets/gen/lipsync/longcat/m4_47_720p_gated_s101.mp4` | 512.6 | 2026-12-23T02:04:48-05:00 |
| m4_51_720p_gated_s100 | 295.79–303.96 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s102.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s100.mp4` | 770.3 | 2026-12-23T02:17:42-05:00 |
| m4_51_720p_gated_s101 | 295.79–303.96 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s102.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s101.mp4` | 761.9 | 2026-12-23T02:30:24-05:00 |
| m4_51_720p_gated_s100 | 295.79–303.96 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s102.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s100.mp4` | 754.9 | 2026-12-23T02:49:52-05:00 |
| m4_51_720p_gated_s101 | 295.79–303.96 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s102.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s101.mp4` | 747.8 | 2026-12-23T03:02:20-05:00 |
| m4_8_720p_gated_s100 | 22.04–29.42 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s103.png` | `assets/gen/lipsync/longcat/m4_8_720p_gated_s100.mp4` | 748.1 | 2026-12-23T04:13:23-05:00 |
| m4_8_720p_gated_s101 | 22.04–29.42 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s103.png` | `assets/gen/lipsync/longcat/m4_8_720p_gated_s101.mp4` | 743.0 | 2026-12-23T04:25:46-05:00 |
| m4_4_720p_gated_s102 | 6.17–9.54 (gated) | 102 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s100.png` | `assets/gen/lipsync/longcat/m4_4_720p_gated_s102.mp4` | 266.5 | 2026-12-23T04:50:01-05:00 |
| m4_4_720p_gated_s103 | 6.17–9.54 (gated) | 103 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s100.png` | `assets/gen/lipsync/longcat/m4_4_720p_gated_s103.mp4` | 260.3 | 2026-12-23T04:54:21-05:00 |
| m4_8_720p_gated_s102 | 22.04–29.42 (gated) | 102 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s103.png` | `assets/gen/lipsync/longcat/m4_8_720p_gated_s102.mp4` | 744.5 | 2026-12-23T05:06:49-05:00 |
| m4_8_720p_gated_s103 | 22.04–29.42 (gated) | 103 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s103.png` | `assets/gen/lipsync/longcat/m4_8_720p_gated_s103.mp4` | 741.8 | 2026-12-23T05:19:11-05:00 |
| m4_15_720p_gated_s102 | 69.83–73.50 (gated) | 102 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s102.png` | `assets/gen/lipsync/longcat/m4_15_720p_gated_s102.mp4` | 263.4 | 2026-12-23T05:23:38-05:00 |
| m4_15_720p_gated_s103 | 69.83–73.50 (gated) | 103 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s102.png` | `assets/gen/lipsync/longcat/m4_15_720p_gated_s103.mp4` | 259.3 | 2026-12-23T05:27:57-05:00 |
| m4_23_720p_gated_s102 | 143.71–145.67 (gated) | 102 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s100.png` | `assets/gen/lipsync/longcat/m4_23_720p_gated_s102.mp4` | 263.5 | 2026-12-23T05:32:24-05:00 |
| m4_23_720p_gated_s103 | 143.71–145.67 (gated) | 103 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s100.png` | `assets/gen/lipsync/longcat/m4_23_720p_gated_s103.mp4` | 259.1 | 2026-12-23T05:36:43-05:00 |
| m4_47_720p_gated_s102 | 265.33–270.75 (gated) | 102 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s101.png` | `assets/gen/lipsync/longcat/m4_47_720p_gated_s102.mp4` | 503.7 | 2026-12-23T05:45:10-05:00 |
| m4_47_720p_gated_s103 | 265.33–270.75 (gated) | 103 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s101.png` | `assets/gen/lipsync/longcat/m4_47_720p_gated_s103.mp4` | 501.7 | 2026-12-23T05:53:32-05:00 |
| m4_51_720p_gated_s102 | 295.79–303.96 (gated) | 102 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s102.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s102.mp4` | 746.0 | 2026-12-23T06:06:01-05:00 |
| m4_51_720p_gated_s103 | 295.79–303.96 (gated) | 103 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s102.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s103.mp4` | 742.1 | 2026-12-23T06:18:23-05:00 |
| m4_29_720p_gated_s100 | 169.67–172.00 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_29b/m4_29b_s100.png` | `assets/gen/lipsync/longcat/m4_29_720p_gated_s100.mp4` | 266.3 | 2026-12-23T09:59:25-05:00 |
| m4_29_720p_gated_s101 | 169.67–172.00 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_29b/m4_29b_s100.png` | `assets/gen/lipsync/longcat/m4_29_720p_gated_s101.mp4` | 262.5 | 2026-12-23T10:03:47-05:00 |
| m4_50_720p_gated_s100 | 285.17–289.58 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_50/m4_50_s100.png` | `assets/gen/lipsync/longcat/m4_50_720p_gated_s100.mp4` | 515.2 | 2026-12-23T10:12:26-05:00 |
| m4_50_720p_gated_s101 | 285.17–289.58 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_50/m4_50_s100.png` | `assets/gen/lipsync/longcat/m4_50_720p_gated_s101.mp4` | 512.6 | 2026-12-23T10:20:59-05:00 |
| m4_29_720p_gated_s100 | 169.67–172.00 (gated) | 100 | 1280×720 | `assets/gen/m4/comp/m4_29_s100/29_070.png` | `assets/gen/lipsync/longcat/m4_29_720p_gated_s100.mp4` | 266.4 | 2026-12-23T11:27:21-05:00 |
| m4_29_720p_gated_s101 | 169.67–172.00 (gated) | 101 | 1280×720 | `assets/gen/m4/comp/m4_29_s100/29_070.png` | `assets/gen/lipsync/longcat/m4_29_720p_gated_s101.mp4` | 263.3 | 2026-12-23T11:31:45-05:00 |
| m4_29_720p_gated_s100 | 169.67–172.00 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_29c/m4_29c_s101.png` | `assets/gen/lipsync/longcat/m4_29_720p_gated_s100.mp4` | 269.5 | 2026-12-24T09:03:05-05:00 |
| m4_29_720p_gated_s101 | 169.67–172.00 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_29c/m4_29c_s101.png` | `assets/gen/lipsync/longcat/m4_29_720p_gated_s101.mp4` | 266.3 | 2026-12-24T09:07:31-05:00 |
| m4_51_720p_gated_s100 | 292.79–297.92 (gated) | 100 | 1280×720 | `assets/gen/stills/m4_51s/m4_51s_s100.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s100.mp4` | 772.2 | 2026-12-24T14:02:31-05:00 |
| m4_51_720p_gated_s101 | 292.79–297.92 (gated) | 101 | 1280×720 | `assets/gen/stills/m4_51s/m4_51s_s100.png` | `assets/gen/lipsync/longcat/m4_51_720p_gated_s101.mp4` | 768.2 | 2026-12-24T14:15:20-05:00 |
