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
