# Lip-sync test: prompts and takes

Append-only: every take, kept or rejected. LongCat-Video-Avatar 1.6 through the ComfyUI node pack ComfyUI-LongCat-Avatar (Twelve Months decisions 3): transformer `longcat-video-avatar/longcat_video_avatar_1.6_int8_convrot.safetensors`, LoRAs `longcat-video-avatar/longcat_video_avatar_1.6_dmd_lora_bf16.safetensors` and `longcat-video-avatar/longcat_video_avatar_1.6_opsd_lora_bf16.safetensors`, text encoder `umt5_xxl_fp16.safetensors`, VAE `wan_2.1_vae.safetensors`, audio encoder `whisper_large_v3_encoder_fp16.safetensors`; the distilled node: 8 steps, euler, cfg 1, mix_steps 4, mix_alpha 1.0, ref_img_index 10; 25 fps, 93-frame segments continuing from 13. Prompts verbatim in `log/prompts/lipsync/<clip>.txt`; seeds from `config/seeds.json`.

| Take | Clip (song s) | Seed | Size | Still | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- | --- | --- |
