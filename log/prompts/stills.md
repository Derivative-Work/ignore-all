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
