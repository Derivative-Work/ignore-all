# Stills: prompts and takes

Append-only: every still, kept or rejected. Picks are in `config/picks.json`; reasons in the production log.

FLUX.2 [dev]: model `flux2_dev_fp8mixed.safetensors`, text encoder `mistral_3_small_flux2_fp4_mixed.safetensors`, VAE `flux2-vae.safetensors`; 28 steps, euler, guidance 4.0; ComfyUI v0.42.1. No negative prompt (FLUX.2 [dev] is guidance-distilled). Prompts verbatim in `log/prompts/stills/<item>.txt`; seeds from `config/seeds.json`.

| Item | Seed | Size | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- |
| hyp_a | 100 | 1088×1360 | `assets/gen/stills/hyp_a/hyp_a_s100.png` | 52.1 | 2026-12-20T01:49:23-05:00 |
| hyp_a | 101 | 1088×1360 | `assets/gen/stills/hyp_a/hyp_a_s101.png` | 41.1 | 2026-12-20T01:50:05-05:00 |
| hyp_a | 102 | 1088×1360 | `assets/gen/stills/hyp_a/hyp_a_s102.png` | 42.1 | 2026-12-20T01:50:47-05:00 |
| hyp_b | 100 | 1088×1360 | `assets/gen/stills/hyp_b/hyp_b_s100.png` | 46.1 | 2026-12-20T01:51:33-05:00 |
| hyp_b | 101 | 1088×1360 | `assets/gen/stills/hyp_b/hyp_b_s101.png` | 42.1 | 2026-12-20T01:52:15-05:00 |
| hyp_b | 102 | 1088×1360 | `assets/gen/stills/hyp_b/hyp_b_s102.png` | 41.4 | 2026-12-20T01:52:56-05:00 |
| hyp_c | 100 | 1088×1360 | `assets/gen/stills/hyp_c/hyp_c_s100.png` | 46.1 | 2026-12-20T01:53:42-05:00 |
| hyp_c | 101 | 1088×1360 | `assets/gen/stills/hyp_c/hyp_c_s101.png` | 42.1 | 2026-12-20T01:54:24-05:00 |
| hyp_c | 102 | 1088×1360 | `assets/gen/stills/hyp_c/hyp_c_s102.png` | 42.1 | 2026-12-20T01:55:06-05:00 |
| hyp_d | 100 | 1088×1360 | `assets/gen/stills/hyp_d/hyp_d_s100.png` | 45.1 | 2026-12-20T01:55:52-05:00 |
| hyp_d | 101 | 1088×1360 | `assets/gen/stills/hyp_d/hyp_d_s101.png` | 42.1 | 2026-12-20T01:56:34-05:00 |
| hyp_d | 102 | 1088×1360 | `assets/gen/stills/hyp_d/hyp_d_s102.png` | 42.1 | 2026-12-20T01:57:16-05:00 |
| shot4_hyp (refs: assets/gen/blender/m2/4.png, hyp_a) | 100 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s100.png` | 91.2 | 2026-12-20T02:27:37-05:00 |
| shot4_hyp (refs: assets/gen/blender/m2/4.png, hyp_a) | 101 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s101.png` | 84.1 | 2026-12-20T02:29:01-05:00 |
| shot4_hyp (refs: assets/gen/blender/m2/4.png, hyp_a) | 102 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s102.png` | 84.3 | 2026-12-20T02:30:25-05:00 |
| shot4_hyp (refs: assets/gen/blender/m2/4.png, hyp_a) | 103 | 1280×720 | `assets/gen/stills/shot4_hyp/shot4_hyp_s103.png` | 84.1 | 2026-12-20T02:31:50-05:00 |
| ref_club_wide (refs: assets/gen/blender/m2/wide.png) | 100 | 1280×720 | `assets/gen/stills/ref_club_wide/ref_club_wide_s100.png` | 59.1 | 2026-12-20T07:38:08-05:00 |
| ref_club_wide (refs: assets/gen/blender/m2/wide.png) | 101 | 1280×720 | `assets/gen/stills/ref_club_wide/ref_club_wide_s101.png` | 52.1 | 2026-12-20T07:39:00-05:00 |
| ref_stage_band (refs: assets/gen/blender/m2/3_069.png) | 100 | 1280×720 | `assets/gen/stills/ref_stage_band/ref_stage_band_s100.png` | 56.1 | 2026-12-20T07:39:56-05:00 |
| ref_stage_band (refs: assets/gen/blender/m2/3_069.png) | 101 | 1280×720 | `assets/gen/stills/ref_stage_band/ref_stage_band_s101.png` | 53.1 | 2026-12-20T07:40:49-05:00 |
| ref_ringside (refs: assets/gen/blender/m2/5.png) | 100 | 1280×720 | `assets/gen/stills/ref_ringside/ref_ringside_s100.png` | 56.1 | 2026-12-20T07:41:45-05:00 |
| ref_ringside (refs: assets/gen/blender/m2/5.png) | 101 | 1280×720 | `assets/gen/stills/ref_ringside/ref_ringside_s101.png` | 53.1 | 2026-12-20T07:42:38-05:00 |
| ref_booth | 100 | 1280×720 | `assets/gen/stills/ref_booth/ref_booth_s100.png` | 31.1 | 2026-12-20T07:43:09-05:00 |
| ref_booth | 101 | 1280×720 | `assets/gen/stills/ref_booth/ref_booth_s101.png` | 28.0 | 2026-12-20T07:43:37-05:00 |
| ref_street | 100 | 1280×720 | `assets/gen/stills/ref_street/ref_street_s100.png` | 31.0 | 2026-12-20T07:44:09-05:00 |
| ref_street | 101 | 1280×720 | `assets/gen/stills/ref_street/ref_street_s101.png` | 27.3 | 2026-12-20T07:44:36-05:00 |
| ref_rival_window | 100 | 1280×720 | `assets/gen/stills/ref_rival_window/ref_rival_window_s100.png` | 31.0 | 2026-12-20T07:45:07-05:00 |
| ref_rival_window | 101 | 1280×720 | `assets/gen/stills/ref_rival_window/ref_rival_window_s101.png` | 28.0 | 2026-12-20T07:45:35-05:00 |
| ref_marionette | 100 | 1280×720 | `assets/gen/stills/ref_marionette/ref_marionette_s100.png` | 31.0 | 2026-12-20T07:46:06-05:00 |
| ref_marionette | 101 | 1280×720 | `assets/gen/stills/ref_marionette/ref_marionette_s101.png` | 27.0 | 2026-12-20T07:46:33-05:00 |
| ref_mirror | 100 | 1280×720 | `assets/gen/stills/ref_mirror/ref_mirror_s100.png` | 31.0 | 2026-12-20T07:47:04-05:00 |
| ref_mirror | 101 | 1280×720 | `assets/gen/stills/ref_mirror/ref_mirror_s101.png` | 28.0 | 2026-12-20T07:47:32-05:00 |
| ref_door | 100 | 1280×720 | `assets/gen/stills/ref_door/ref_door_s100.png` | 31.0 | 2026-12-20T07:48:03-05:00 |
| ref_door | 101 | 1280×720 | `assets/gen/stills/ref_door/ref_door_s101.png` | 28.0 | 2026-12-20T07:48:31-05:00 |
| ref_rival_machine | 100 | 1280×720 | `assets/gen/stills/ref_rival_machine/ref_rival_machine_s100.png` | 31.1 | 2026-12-20T07:49:02-05:00 |
| ref_rival_machine | 101 | 1280×720 | `assets/gen/stills/ref_rival_machine/ref_rival_machine_s101.png` | 27.0 | 2026-12-20T07:49:29-05:00 |
| ref_office | 100 | 1280×720 | `assets/gen/stills/ref_office/ref_office_s100.png` | 31.1 | 2026-12-20T07:50:00-05:00 |
| ref_office | 101 | 1280×720 | `assets/gen/stills/ref_office/ref_office_s101.png` | 28.0 | 2026-12-20T07:50:28-05:00 |
| ref_front_desk | 100 | 1280×720 | `assets/gen/stills/ref_front_desk/ref_front_desk_s100.png` | 31.0 | 2026-12-20T07:51:00-05:00 |
| ref_front_desk | 101 | 1280×720 | `assets/gen/stills/ref_front_desk/ref_front_desk_s101.png` | 27.0 | 2026-12-20T07:51:27-05:00 |
| ref_props_desk | 100 | 1280×720 | `assets/gen/stills/ref_props_desk/ref_props_desk_s100.png` | 31.0 | 2026-12-20T07:51:58-05:00 |
| ref_props_desk | 101 | 1280×720 | `assets/gen/stills/ref_props_desk/ref_props_desk_s101.png` | 27.3 | 2026-12-20T07:52:25-05:00 |
| ref_lobby | 100 | 1280×720 | `assets/gen/stills/ref_lobby/ref_lobby_s100.png` | 31.0 | 2026-12-20T07:52:56-05:00 |
| ref_lobby | 101 | 1280×720 | `assets/gen/stills/ref_lobby/ref_lobby_s101.png` | 28.0 | 2026-12-20T07:53:24-05:00 |
| m4_4 (refs: hyp_a) (from assets/gen/blender/m4/plates/4/4_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/4_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s100.png` | 56.2 | 2026-12-23T00:58:03-05:00 |
| m4_4 (refs: hyp_a) (from assets/gen/blender/m4/plates/4/4_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/4_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s101.png` | 47.1 | 2026-12-23T00:58:51-05:00 |
| m4_4 (refs: hyp_a) (from assets/gen/blender/m4/plates/4/4_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/4_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s102.png` | 47.1 | 2026-12-23T00:59:38-05:00 |
| m4_4 (refs: hyp_a) (from assets/gen/blender/m4/plates/4/4_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/4_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_4/m4_4_s103.png` | 47.1 | 2026-12-23T01:00:25-05:00 |
| m4_7 (refs: hyp_a) (from assets/gen/blender/m4/plates/7/7_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/7_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_7/m4_7_s100.png` | 50.1 | 2026-12-23T01:01:15-05:00 |
| m4_7 (refs: hyp_a) (from assets/gen/blender/m4/plates/7/7_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/7_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_7/m4_7_s101.png` | 47.1 | 2026-12-23T01:02:02-05:00 |
| m4_7 (refs: hyp_a) (from assets/gen/blender/m4/plates/7/7_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/7_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_7/m4_7_s102.png` | 47.1 | 2026-12-23T01:02:49-05:00 |
| m4_7 (refs: hyp_a) (from assets/gen/blender/m4/plates/7/7_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/7_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_7/m4_7_s103.png` | 48.1 | 2026-12-23T01:03:37-05:00 |
| m4_15 (refs: hyp_a) (from assets/gen/blender/m4/plates/15/15_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/15_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s100.png` | 50.4 | 2026-12-23T01:04:28-05:00 |
| m4_15 (refs: hyp_a) (from assets/gen/blender/m4/plates/15/15_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/15_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s101.png` | 47.1 | 2026-12-23T01:05:15-05:00 |
| m4_15 (refs: hyp_a) (from assets/gen/blender/m4/plates/15/15_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/15_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s102.png` | 47.1 | 2026-12-23T01:06:02-05:00 |
| m4_15 (refs: hyp_a) (from assets/gen/blender/m4/plates/15/15_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/15_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_15/m4_15_s103.png` | 47.1 | 2026-12-23T01:06:49-05:00 |
| m4_23 (refs: hyp_a) (from assets/gen/blender/m4/plates/23/23_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/23_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s100.png` | 50.1 | 2026-12-23T01:07:39-05:00 |
| m4_23 (refs: hyp_a) (from assets/gen/blender/m4/plates/23/23_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/23_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s101.png` | 47.1 | 2026-12-23T01:08:26-05:00 |
| m4_23 (refs: hyp_a) (from assets/gen/blender/m4/plates/23/23_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/23_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s102.png` | 47.1 | 2026-12-23T01:09:13-05:00 |
| m4_23 (refs: hyp_a) (from assets/gen/blender/m4/plates/23/23_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/23_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_23/m4_23_s103.png` | 47.1 | 2026-12-23T01:10:00-05:00 |
| m4_36 (refs: hyp_a) (from assets/gen/blender/m4/plates/36/36_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/36_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_36/m4_36_s100.png` | 50.3 | 2026-12-23T01:10:50-05:00 |
| m4_36 (refs: hyp_a) (from assets/gen/blender/m4/plates/36/36_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/36_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_36/m4_36_s101.png` | 47.1 | 2026-12-23T01:11:38-05:00 |
| m4_36 (refs: hyp_a) (from assets/gen/blender/m4/plates/36/36_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/36_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_36/m4_36_s102.png` | 47.1 | 2026-12-23T01:12:25-05:00 |
| m4_36 (refs: hyp_a) (from assets/gen/blender/m4/plates/36/36_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/36_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_36/m4_36_s103.png` | 47.2 | 2026-12-23T01:13:12-05:00 |
| m4_47 (refs: hyp_a) (from assets/gen/blender/m4/plates/47/47_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/47_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s100.png` | 50.1 | 2026-12-23T01:14:02-05:00 |
| m4_47 (refs: hyp_a) (from assets/gen/blender/m4/plates/47/47_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/47_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s101.png` | 47.1 | 2026-12-23T01:14:49-05:00 |
| m4_47 (refs: hyp_a) (from assets/gen/blender/m4/plates/47/47_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/47_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s102.png` | 47.2 | 2026-12-23T01:15:36-05:00 |
| m4_47 (refs: hyp_a) (from assets/gen/blender/m4/plates/47/47_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/47_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_47/m4_47_s103.png` | 47.1 | 2026-12-23T01:16:23-05:00 |
| m4_51 (refs: hyp_a) (from assets/gen/blender/m4/plates/51/51_155_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/51_155.png) | 100 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s100.png` | 50.1 | 2026-12-23T01:17:13-05:00 |
| m4_51 (refs: hyp_a) (from assets/gen/blender/m4/plates/51/51_155_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/51_155.png) | 101 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s101.png` | 47.2 | 2026-12-23T01:18:01-05:00 |
| m4_51 (refs: hyp_a) (from assets/gen/blender/m4/plates/51/51_155_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/51_155.png) | 102 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s102.png` | 47.1 | 2026-12-23T01:18:48-05:00 |
| m4_51 (refs: hyp_a) (from assets/gen/blender/m4/plates/51/51_155_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/51_155.png) | 103 | 1280×720 | `assets/gen/stills/m4_51/m4_51_s103.png` | 47.1 | 2026-12-23T01:19:35-05:00 |
| m4_8 (refs: hyp_a) (from assets/gen/blender/m4/plates/8/8_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/8_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s100.png` | 76.1 | 2026-12-23T03:51:30-05:00 |
| m4_8 (refs: hyp_a) (from assets/gen/blender/m4/plates/8/8_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/8_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s101.png` | 69.1 | 2026-12-23T03:52:39-05:00 |
| m4_8 (refs: hyp_a) (from assets/gen/blender/m4/plates/8/8_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/8_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s102.png` | 69.4 | 2026-12-23T03:53:48-05:00 |
| m4_8 (refs: hyp_a) (from assets/gen/blender/m4/plates/8/8_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/8_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_8/m4_8_s103.png` | 69.1 | 2026-12-23T03:54:57-05:00 |
| m4_12 (refs: hyp_a) (from assets/gen/blender/m4/plates/12/12_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/12_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_12/m4_12_s100.png` | 73.1 | 2026-12-23T03:56:11-05:00 |
| m4_12 (refs: hyp_a) (from assets/gen/blender/m4/plates/12/12_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/12_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_12/m4_12_s101.png` | 69.2 | 2026-12-23T03:57:20-05:00 |
| m4_12 (refs: hyp_a) (from assets/gen/blender/m4/plates/12/12_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/12_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_12/m4_12_s102.png` | 69.1 | 2026-12-23T03:58:29-05:00 |
| m4_12 (refs: hyp_a) (from assets/gen/blender/m4/plates/12/12_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/12_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_12/m4_12_s103.png` | 70.1 | 2026-12-23T03:59:39-05:00 |
| m4_29 (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_29/m4_29_s100.png` | 60.1 | 2026-12-23T06:27:59-05:00 |
| m4_29 (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_29/m4_29_s101.png` | 48.1 | 2026-12-23T06:28:47-05:00 |
| m4_29 (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_29/m4_29_s102.png` | 48.1 | 2026-12-23T06:29:35-05:00 |
| m4_29 (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_29/m4_29_s103.png` | 48.1 | 2026-12-23T06:30:23-05:00 |
| m4_29b (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_046_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_046.png) | 100 | 1280×720 | `assets/gen/stills/m4_29b/m4_29b_s100.png` | 52.1 | 2026-12-23T06:31:15-05:00 |
| m4_29b (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_046_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_046.png) | 101 | 1280×720 | `assets/gen/stills/m4_29b/m4_29b_s101.png` | 48.2 | 2026-12-23T06:32:03-05:00 |
| m4_29b (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_046_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_046.png) | 102 | 1280×720 | `assets/gen/stills/m4_29b/m4_29b_s102.png` | 48.1 | 2026-12-23T06:32:51-05:00 |
| m4_29b (refs: hyp_a) (from assets/gen/blender/m4/plates/29/29_046_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/29_046.png) | 103 | 1280×720 | `assets/gen/stills/m4_29b/m4_29b_s103.png` | 47.2 | 2026-12-23T06:33:39-05:00 |
| m4_50 (refs: hyp_a) (from assets/gen/blender/m4/plates/50/50_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/50_001.png) | 100 | 1280×720 | `assets/gen/stills/m4_50/m4_50_s100.png` | 51.1 | 2026-12-23T06:34:30-05:00 |
| m4_50 (refs: hyp_a) (from assets/gen/blender/m4/plates/50/50_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/50_001.png) | 101 | 1280×720 | `assets/gen/stills/m4_50/m4_50_s101.png` | 48.1 | 2026-12-23T06:35:18-05:00 |
| m4_50 (refs: hyp_a) (from assets/gen/blender/m4/plates/50/50_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/50_001.png) | 102 | 1280×720 | `assets/gen/stills/m4_50/m4_50_s102.png` | 48.1 | 2026-12-23T06:36:06-05:00 |
| m4_50 (refs: hyp_a) (from assets/gen/blender/m4/plates/50/50_001_standin.png, denoise 0.9) (mask assets/gen/stills/m4_masks/50_001.png) | 103 | 1280×720 | `assets/gen/stills/m4_50/m4_50_s103.png` | 47.3 | 2026-12-23T06:36:53-05:00 |
| look_crowd_14 (from assets/gen/blender/m4/14/14_032.png, denoise 0.85) (mask assets/gen/stills/m4_masks/14_032_people.png) | 100 | 1920×1080 | `assets/gen/stills/look_crowd_14/look_crowd_14_s100.png` | 54.3 | 2026-12-23T06:46:40-05:00 |
| look_crowd_14 (from assets/gen/blender/m4/14/14_032.png, denoise 0.85) (mask assets/gen/stills/m4_masks/14_032_people.png) | 101 | 1920×1080 | `assets/gen/stills/look_crowd_14/look_crowd_14_s101.png` | 48.1 | 2026-12-23T06:47:28-05:00 |
| look_crowd_51 (from assets/gen/blender/m4/51/51_001.png, denoise 0.85) (mask assets/gen/stills/m4_masks/51_001_people.png) | 100 | 1920×1080 | `assets/gen/stills/look_crowd_51/look_crowd_51_s100.png` | 48.1 | 2026-12-23T06:48:16-05:00 |
| look_crowd_51 (from assets/gen/blender/m4/51/51_001.png, denoise 0.85) (mask assets/gen/stills/m4_masks/51_001_people.png) | 101 | 1920×1080 | `assets/gen/stills/look_crowd_51/look_crowd_51_s101.png` | 47.1 | 2026-12-23T06:49:03-05:00 |
| look_room_14 (from assets/gen/blender/m4/14/14_032.png, denoise 0.6) | 100 | 1920×1080 | `assets/gen/stills/look_room_14/look_room_14_s100.png` | 34.2 | 2026-12-23T06:49:37-05:00 |
| look_room_14 (from assets/gen/blender/m4/14/14_032.png, denoise 0.6) | 101 | 1920×1080 | `assets/gen/stills/look_room_14/look_room_14_s101.png` | 34.1 | 2026-12-23T06:50:11-05:00 |
| look_hand_15b (from assets/gen/blender/m4/plates/15b/15b_050.png, denoise 0.85) (mask assets/gen/stills/m4_masks/15b_050_hand.png) | 100 | 1920×1080 | `assets/gen/stills/look_hand_15b/look_hand_15b_s100.png` | 51.1 | 2026-12-23T06:51:02-05:00 |
| look_hand_15b (from assets/gen/blender/m4/plates/15b/15b_050.png, denoise 0.85) (mask assets/gen/stills/m4_masks/15b_050_hand.png) | 101 | 1920×1080 | `assets/gen/stills/look_hand_15b/look_hand_15b_s101.png` | 48.1 | 2026-12-23T06:51:50-05:00 |
| guest_blue_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_blue_sheet/guest_blue_sheet_s100.png` | 62.1 | 2026-12-23T08:03:04-05:00 |
| guest_blue_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_blue_sheet/guest_blue_sheet_s101.png` | 55.3 | 2026-12-23T08:04:00-05:00 |
| guest_blue_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_blue_sheet/guest_blue_sheet_s102.png` | 56.1 | 2026-12-23T08:04:56-05:00 |
| guest_glass_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_glass_sheet/guest_glass_sheet_s100.png` | 58.1 | 2026-12-23T08:05:54-05:00 |
| guest_glass_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_glass_sheet/guest_glass_sheet_s101.png` | 55.2 | 2026-12-23T08:06:49-05:00 |
| guest_glass_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_glass_sheet/guest_glass_sheet_s102.png` | 55.2 | 2026-12-23T08:07:44-05:00 |
| guest_redstole_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_redstole_sheet/guest_redstole_sheet_s100.png` | 58.2 | 2026-12-23T08:08:42-05:00 |
| guest_redstole_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_redstole_sheet/guest_redstole_sheet_s101.png` | 55.4 | 2026-12-23T08:09:38-05:00 |
| guest_redstole_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_redstole_sheet/guest_redstole_sheet_s102.png` | 56.1 | 2026-12-23T08:10:34-05:00 |
| guest_left51_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_left51_sheet/guest_left51_sheet_s100.png` | 58.1 | 2026-12-23T08:11:32-05:00 |
| guest_left51_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_left51_sheet/guest_left51_sheet_s101.png` | 55.3 | 2026-12-23T08:12:27-05:00 |
| guest_left51_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_left51_sheet/guest_left51_sheet_s102.png` | 56.1 | 2026-12-23T08:13:23-05:00 |
| guest_moustache51_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_moustache51_sheet/guest_moustache51_sheet_s100.png` | 58.3 | 2026-12-23T08:14:22-05:00 |
| guest_moustache51_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_moustache51_sheet/guest_moustache51_sheet_s101.png` | 56.1 | 2026-12-23T08:15:18-05:00 |
| guest_moustache51_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_moustache51_sheet/guest_moustache51_sheet_s102.png` | 55.2 | 2026-12-23T08:16:13-05:00 |
| guest_shawl51_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_shawl51_sheet/guest_shawl51_sheet_s100.png` | 58.1 | 2026-12-23T08:17:11-05:00 |
| guest_shawl51_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_shawl51_sheet/guest_shawl51_sheet_s101.png` | 55.1 | 2026-12-23T08:18:06-05:00 |
| guest_shawl51_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_shawl51_sheet/guest_shawl51_sheet_s102.png` | 55.1 | 2026-12-23T08:19:01-05:00 |
| guest_grey51_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_grey51_sheet/guest_grey51_sheet_s100.png` | 58.1 | 2026-12-23T08:19:59-05:00 |
| guest_grey51_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_grey51_sheet/guest_grey51_sheet_s101.png` | 55.2 | 2026-12-23T08:20:55-05:00 |
| guest_grey51_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_grey51_sheet/guest_grey51_sheet_s102.png` | 55.2 | 2026-12-23T08:21:50-05:00 |
| guest_bob51_sheet | 100 | 1920×1080 | `assets/gen/stills/guest_bob51_sheet/guest_bob51_sheet_s100.png` | 58.1 | 2026-12-23T08:22:48-05:00 |
| guest_bob51_sheet | 101 | 1920×1080 | `assets/gen/stills/guest_bob51_sheet/guest_bob51_sheet_s101.png` | 56.1 | 2026-12-23T08:23:44-05:00 |
| guest_bob51_sheet | 102 | 1920×1080 | `assets/gen/stills/guest_bob51_sheet/guest_bob51_sheet_s102.png` | 55.1 | 2026-12-23T08:24:39-05:00 |
| guest_owner_back | 100 | 1920×1080 | `assets/gen/stills/guest_owner_back/guest_owner_back_s100.png` | 58.1 | 2026-12-23T08:25:37-05:00 |
| guest_owner_back | 101 | 1920×1080 | `assets/gen/stills/guest_owner_back/guest_owner_back_s101.png` | 55.2 | 2026-12-23T08:26:32-05:00 |
| guest_owner_back | 102 | 1920×1080 | `assets/gen/stills/guest_owner_back/guest_owner_back_s102.png` | 55.1 | 2026-12-23T08:27:27-05:00 |
| guest_blue_shout (refs: guest_blue_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_blue_shout/guest_blue_shout_s100.png` | 80.1 | 2026-12-23T08:29:38-05:00 |
| guest_blue_shout (refs: guest_blue_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_blue_shout/guest_blue_shout_s101.png` | 73.1 | 2026-12-23T08:30:51-05:00 |
| guest_glass_shout (refs: guest_glass_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_glass_shout/guest_glass_shout_s100.png` | 73.1 | 2026-12-23T08:32:05-05:00 |
| guest_glass_shout (refs: guest_glass_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_glass_shout/guest_glass_shout_s101.png` | 73.1 | 2026-12-23T08:33:18-05:00 |
| guest_redstole_shout (refs: guest_redstole_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_redstole_shout/guest_redstole_shout_s100.png` | 73.1 | 2026-12-23T08:34:31-05:00 |
| guest_redstole_shout (refs: guest_redstole_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_redstole_shout/guest_redstole_shout_s101.png` | 72.3 | 2026-12-23T08:35:43-05:00 |
| guest_left51_shout (refs: guest_left51_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_left51_shout/guest_left51_shout_s100.png` | 73.1 | 2026-12-23T08:36:56-05:00 |
| guest_left51_shout (refs: guest_left51_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_left51_shout/guest_left51_shout_s101.png` | 73.1 | 2026-12-23T08:38:09-05:00 |
| guest_moustache51_shout (refs: guest_moustache51_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_moustache51_shout/guest_moustache51_shout_s100.png` | 73.1 | 2026-12-23T08:39:22-05:00 |
| guest_moustache51_shout (refs: guest_moustache51_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_moustache51_shout/guest_moustache51_shout_s101.png` | 73.1 | 2026-12-23T08:40:36-05:00 |
| guest_shawl51_shout (refs: guest_shawl51_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_shawl51_shout/guest_shawl51_shout_s100.png` | 73.1 | 2026-12-23T08:41:49-05:00 |
| guest_shawl51_shout (refs: guest_shawl51_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_shawl51_shout/guest_shawl51_shout_s101.png` | 73.1 | 2026-12-23T08:43:02-05:00 |
| guest_grey51_shout (refs: guest_grey51_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_grey51_shout/guest_grey51_shout_s100.png` | 73.1 | 2026-12-23T08:44:15-05:00 |
| guest_grey51_shout (refs: guest_grey51_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_grey51_shout/guest_grey51_shout_s101.png` | 73.1 | 2026-12-23T08:45:28-05:00 |
| guest_bob51_shout (refs: guest_bob51_sheet) | 100 | 1280×1280 | `assets/gen/stills/guest_bob51_shout/guest_bob51_shout_s100.png` | 73.1 | 2026-12-23T08:46:41-05:00 |
| guest_bob51_shout (refs: guest_bob51_sheet) | 101 | 1280×1280 | `assets/gen/stills/guest_bob51_shout/guest_bob51_shout_s101.png` | 72.2 | 2026-12-23T08:47:53-05:00 |
| look2_crowd_51 (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/people_test2/51.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_51_people.png) | 100 | 1920×1080 | `assets/gen/stills/look2_crowd_51/look2_crowd_51_s100.png` | 129.4 | 2026-12-23T09:35:30-05:00 |
| look2_crowd_51 (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/people_test2/51.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_51_people.png) | 101 | 1920×1080 | `assets/gen/stills/look2_crowd_51/look2_crowd_51_s101.png` | 125.2 | 2026-12-23T09:37:35-05:00 |
| look2_crowd_14 (refs: guest_blue_sheet, guest_glass_sheet, guest_redstole_sheet) (from assets/gen/blender/m4/people_test2/14.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_14_people.png) | 100 | 1920×1080 | `assets/gen/stills/look2_crowd_14/look2_crowd_14_s100.png` | 128.2 | 2026-12-23T09:39:43-05:00 |
| look2_crowd_14 (refs: guest_blue_sheet, guest_glass_sheet, guest_redstole_sheet) (from assets/gen/blender/m4/people_test2/14.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_14_people.png) | 101 | 1920×1080 | `assets/gen/stills/look2_crowd_14/look2_crowd_14_s101.png` | 124.3 | 2026-12-23T09:41:47-05:00 |
| look2_blue (refs: guest_blue_sheet, guest_blue_shout) (from assets/gen/blender/m4/people_test2/blue.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_blue_people.png) | 100 | 1920×1080 | `assets/gen/stills/look2_blue/look2_blue_s100.png` | 95.2 | 2026-12-23T09:43:23-05:00 |
| look2_blue (refs: guest_blue_sheet, guest_blue_shout) (from assets/gen/blender/m4/people_test2/blue.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_blue_people.png) | 101 | 1920×1080 | `assets/gen/stills/look2_blue/look2_blue_s101.png` | 92.1 | 2026-12-23T09:44:55-05:00 |
| look2_moustache51 (refs: guest_moustache51_sheet, guest_moustache51_shout) (from assets/gen/blender/m4/people_test2/moustache51.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_moustache51_people.png) | 100 | 1920×1080 | `assets/gen/stills/look2_moustache51/look2_moustache51_s100.png` | 95.3 | 2026-12-23T09:46:30-05:00 |
| look2_moustache51 (refs: guest_moustache51_sheet, guest_moustache51_shout) (from assets/gen/blender/m4/people_test2/moustache51.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_moustache51_people.png) | 101 | 1920×1080 | `assets/gen/stills/look2_moustache51/look2_moustache51_s101.png` | 92.2 | 2026-12-23T09:48:02-05:00 |
| look2_grey51 (refs: guest_grey51_sheet, guest_grey51_shout) (from assets/gen/blender/m4/people_test2/grey51.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_grey51_people.png) | 100 | 1920×1080 | `assets/gen/stills/look2_grey51/look2_grey51_s100.png` | 93.1 | 2026-12-23T09:49:35-05:00 |
| look2_grey51 (refs: guest_grey51_sheet, guest_grey51_shout) (from assets/gen/blender/m4/people_test2/grey51.png, denoise 0.75) (mask assets/gen/stills/m4_masks/pt2_grey51_people.png) | 101 | 1920×1080 | `assets/gen/stills/look2_grey51/look2_grey51_s101.png` | 92.1 | 2026-12-23T09:51:08-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_people.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s100.png` | 130.5 | 2026-12-23T11:16:39-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_people.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s101.png` | 124.2 | 2026-12-23T11:18:43-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_people.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s102.png` | 124.2 | 2026-12-23T11:20:48-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_people.png) | 103 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s103.png` | 124.2 | 2026-12-23T11:22:52-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s100.png` | 130.3 | 2026-12-23T11:39:15-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s101.png` | 124.3 | 2026-12-23T11:41:20-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s102.png` | 124.4 | 2026-12-23T11:43:24-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 103 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s103.png` | 124.5 | 2026-12-23T11:45:28-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s100.png` | 37.4 | 2026-12-23T11:46:43-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s101.png` | 30.1 | 2026-12-23T11:47:13-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s102.png` | 30.1 | 2026-12-23T11:47:43-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s100.png` | 130.2 | 2026-12-23T12:43:45-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s101.png` | 124.4 | 2026-12-23T12:45:50-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s102.png` | 124.2 | 2026-12-23T12:47:54-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 103 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s103.png` | 124.3 | 2026-12-23T12:49:58-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s100.png` | 38.1 | 2026-12-23T12:51:35-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s101.png` | 30.1 | 2026-12-23T12:52:05-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s102.png` | 30.1 | 2026-12-23T12:52:35-05:00 |
| gesture_cup | 100 | 1920×1080 | `assets/gen/stills/gesture_cup/gesture_cup_s100.png` | 62.1 | 2026-12-23T13:39:54-05:00 |
| gesture_cup | 101 | 1920×1080 | `assets/gen/stills/gesture_cup/gesture_cup_s101.png` | 55.1 | 2026-12-23T13:40:49-05:00 |
| gesture_fist | 100 | 1920×1080 | `assets/gen/stills/gesture_fist/gesture_fist_s100.png` | 58.1 | 2026-12-23T13:41:47-05:00 |
| gesture_fist | 101 | 1920×1080 | `assets/gen/stills/gesture_fist/gesture_fist_s101.png` | 55.1 | 2026-12-23T13:42:42-05:00 |
| gesture_clap | 100 | 1920×1080 | `assets/gen/stills/gesture_clap/gesture_clap_s100.png` | 58.1 | 2026-12-23T13:43:40-05:00 |
| gesture_clap | 101 | 1920×1080 | `assets/gen/stills/gesture_clap/gesture_clap_s101.png` | 55.1 | 2026-12-23T13:44:35-05:00 |
| gesture_point | 100 | 1920×1080 | `assets/gen/stills/gesture_point/gesture_point_s100.png` | 58.1 | 2026-12-23T13:45:33-05:00 |
| gesture_point | 101 | 1920×1080 | `assets/gen/stills/gesture_point/gesture_point_s101.png` | 55.1 | 2026-12-23T13:46:28-05:00 |
| gesture_toast | 100 | 1920×1080 | `assets/gen/stills/gesture_toast/gesture_toast_s100.png` | 58.1 | 2026-12-23T13:47:27-05:00 |
| gesture_toast | 101 | 1920×1080 | `assets/gen/stills/gesture_toast/gesture_toast_s101.png` | 55.3 | 2026-12-23T13:48:22-05:00 |
| gesture_both | 100 | 1920×1080 | `assets/gen/stills/gesture_both/gesture_both_s100.png` | 58.1 | 2026-12-23T13:49:20-05:00 |
| gesture_both | 101 | 1920×1080 | `assets/gen/stills/gesture_both/gesture_both_s101.png` | 55.1 | 2026-12-23T13:50:15-05:00 |
| gesture_seated | 100 | 1920×1080 | `assets/gen/stills/gesture_seated/gesture_seated_s100.png` | 58.1 | 2026-12-23T13:51:13-05:00 |
| gesture_seated | 101 | 1920×1080 | `assets/gen/stills/gesture_seated/gesture_seated_s101.png` | 55.1 | 2026-12-23T13:52:08-05:00 |
| gesture_rest_m | 100 | 1920×1080 | `assets/gen/stills/gesture_rest_m/gesture_rest_m_s100.png` | 58.1 | 2026-12-23T13:53:06-05:00 |
| gesture_rest_m | 101 | 1920×1080 | `assets/gen/stills/gesture_rest_m/gesture_rest_m_s101.png` | 55.2 | 2026-12-23T13:54:01-05:00 |
| gesture_rest_w | 100 | 1920×1080 | `assets/gen/stills/gesture_rest_w/gesture_rest_w_s100.png` | 58.1 | 2026-12-23T13:55:00-05:00 |
| gesture_rest_w | 101 | 1920×1080 | `assets/gen/stills/gesture_rest_w/gesture_rest_w_s101.png` | 55.1 | 2026-12-23T13:55:55-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s100.png` | 129.2 | 2026-12-23T15:00:06-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s101.png` | 124.2 | 2026-12-23T15:02:10-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s102.png` | 125.2 | 2026-12-23T15:04:16-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 103 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s103.png` | 124.4 | 2026-12-23T15:06:20-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s100.png` | 37.2 | 2026-12-23T15:07:40-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s101.png` | 30.1 | 2026-12-23T15:08:11-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s102.png` | 30.1 | 2026-12-23T15:08:41-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s100.png` | 131.3 | 2026-12-23T15:14:08-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s101.png` | 125.2 | 2026-12-23T15:16:13-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s102.png` | 125.2 | 2026-12-23T15:18:18-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 103 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s103.png` | 125.2 | 2026-12-23T15:20:24-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 104 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s104.png` | 132.2 | 2026-12-23T15:23:24-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 105 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s105.png` | 125.2 | 2026-12-23T15:25:29-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 106 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s106.png` | 125.2 | 2026-12-23T15:27:34-05:00 |
| hyb_51a (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_001.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_001_near.png) | 107 | 1920×1080 | `assets/gen/stills/hyb_51a/hyb_51a_s107.png` | 124.3 | 2026-12-23T15:29:38-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s100.png` | 38.1 | 2026-12-23T15:31:02-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s101.png` | 30.1 | 2026-12-23T15:31:32-05:00 |
| hyb_51a_far (from hyb_51a, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_001_far.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a_far/hyb_51a_far_s102.png` | 30.3 | 2026-12-23T15:32:03-05:00 |
| hyb_51a_k033 (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet, hyb_51a_far) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_033.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_033_near.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a_k033/hyb_51a_k033_s100.png` | 174.9 | 2026-12-23T15:39:09-05:00 |
| hyb_51a_k033 (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet, hyb_51a_far) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_033.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_033_near.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a_k033/hyb_51a_k033_s101.png` | 160.4 | 2026-12-23T15:41:50-05:00 |
| hyb_51a_k033 (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet, hyb_51a_far) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_033.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_033_near.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a_k033/hyb_51a_k033_s102.png` | 160.3 | 2026-12-23T15:44:30-05:00 |
| hyb_51a_k033 (refs: guest_left51_sheet, guest_moustache51_sheet, guest_shawl51_sheet, hyb_51a_far) (from assets/gen/blender/m4/hybrid/51a/beauty/51a_033.png, denoise 0.75) (mask assets/gen/stills/m4_masks/hyb_51a_033_near.png) | 103 | 1920×1080 | `assets/gen/stills/hyb_51a_k033/hyb_51a_k033_s103.png` | 160.6 | 2026-12-23T15:47:11-05:00 |
| hyb_51a_k033_far (from hyb_51a_k033, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_033_far.png) | 100 | 1920×1080 | `assets/gen/stills/hyb_51a_k033_far/hyb_51a_k033_far_s100.png` | 38.1 | 2026-12-23T15:48:31-05:00 |
| hyb_51a_k033_far (from hyb_51a_k033, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_033_far.png) | 101 | 1920×1080 | `assets/gen/stills/hyb_51a_k033_far/hyb_51a_k033_far_s101.png` | 30.2 | 2026-12-23T15:49:01-05:00 |
| hyb_51a_k033_far (from hyb_51a_k033, denoise 0.55) (mask assets/gen/stills/m4_masks/hyb_51a_033_far.png) | 102 | 1920×1080 | `assets/gen/stills/hyb_51a_k033_far/hyb_51a_k033_far_s102.png` | 30.1 | 2026-12-23T15:49:31-05:00 |
