# Lip-sync test: prompts and takes

Append-only: every take, kept or rejected. LongCat-Video-Avatar 1.6 through the ComfyUI node pack ComfyUI-LongCat-Avatar (Twelve Months decisions 3): transformer `longcat-video-avatar/longcat_video_avatar_1.6_int8_convrot.safetensors`, LoRAs `longcat-video-avatar/longcat_video_avatar_1.6_dmd_lora_bf16.safetensors` and `longcat-video-avatar/longcat_video_avatar_1.6_opsd_lora_bf16.safetensors`, text encoder `umt5_xxl_fp16.safetensors`, VAE `wan_2.1_vae.safetensors`, audio encoder `whisper_large_v3_encoder_fp16.safetensors`; the distilled node: 8 steps, euler, cfg 1, mix_steps 4, mix_alpha 1.0, ref_img_index 10; 25 fps, 93-frame segments continuing from 13. Prompts verbatim in `log/prompts/lipsync/<clip>.txt`; seeds from `config/seeds.json`.

| Take | Clip (song s) | Seed | Size | Still | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| shot4_720p_gated_s100 | 3.10–9.60 (gated) | 100 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s100.png` | `assets/gen/lipsync/longcat/shot4_720p_gated_s100.mp4` | 517.5 | 2026-12-20T02:40:56-05:00 |
| shot8_720p_gated_s100 | 21.80–28.30 (gated) | 100 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s100.png` | `assets/gen/lipsync/longcat/shot8_720p_gated_s100.mp4` | 515.6 | 2026-12-20T02:49:34-05:00 |
| shot4_720p_gated_s101 | 3.10–9.60 (gated) | 101 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s100.png` | `assets/gen/lipsync/longcat/shot4_720p_gated_s101.mp4` | 515.8 | 2026-12-20T02:58:14-05:00 |
