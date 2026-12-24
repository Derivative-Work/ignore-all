"""M4: LTX-2.3 takes of the Hypnotist steered by Codex's scene (production log 83): her picked inpainted still as the first
frame, and the stand-in's depth video from the plate's camera and animation (plates/<shot>/depth/, Codex m4_04) as the
guide for the union-control IC-LoRA, so she moves on the plate's timing (12: the board rises at 52, her feet cross at 70
and 99). Optionally the stand-in's mask pass as the guide's attention mask ("attention_off": the guide's weight off her,
as a share of "guide_strength").

Graph after Sugar Push's route (b) (meta/reference/projects/sugar-push/comfy/api/m4/ltx_ic_guide_mask.api.json, same
author, MIT): ltx-2.3-22b-distilled-fp8, the IC-LoRA (ltx-2.3-22b-ic-lora-union-control-ref0.5) through
LoraLoaderModelOnly and GetICLoRAParameters into LTXVAddGuide, the first frame through LTXVImgToVideoInplace, an empty
audio latent (the model is audio-video; the audio is discarded), KSampler 8 steps euler_ancestral linear_quadratic cfg 1,
LTXVCropGuides, tiled VAE decode. 24 fps, 1280x704 (the still and the guides cropped 8 px top and bottom, as
scripts/clips.py); the guide is padded with its last frame to the take's 8k+1 frames.
Config: config/clips.json "guided"; seeds config/seeds.json m4_clips; takes assets/gen/clips/<id>/<id>_s<seed>.mp4 (the
names scripts/m4_composite.py reads for LTX shots); every take in log/prompts/clips.md, the prompt in log/prompts/clips/.
An entry may override the shared "camera" and "still_sentence" (the crowd of the hybrid, decisions 41: scripts/m4_hybrid.py).
"keys" ([{"comp": a stills item, "frame_idx": 0-based frame of the take, "strength"}]): that item's pick as a keyframe,
LTXVAddGuide chained after the depth guide (as scripts/clips.py's mid frames), so a face the first frame hides keeps its
looks once it shows (production log 100).
Usage: .venv/bin/python -I scripts/m4_guided.py m4_12 [--seeds 100,101]
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).parent))
import comfy_client as cc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "config/clips.json"))
PICKS = json.load(open(ROOT / "config/picks.json"))["stills"]
SEEDS = json.load(open(ROOT / "config/seeds.json"))["m4_clips"]
OUT, PROMPTS, LOG = ROOT / "assets/gen/clips", ROOT / "log/prompts/clips", ROOT / "log/prompts/clips.md"
COMFY_INPUT = Path.home() / "ComfyUI/input"
IC = "ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors"
W, H, FPS = 1280, 704, 24


def crop(im):
    """1280x720 (or any 16:9) to the model's 1280x704: scale to 1280 wide, 8 px off the top and the bottom."""
    im = cv2.resize(im, (W, 720), interpolation=cv2.INTER_AREA)
    return im[8:712]


def guide_video(folder, shot, frames, n, dest, start=1):
    """The pass's frames start..start+frames-1, cropped, padded with the last to n frames, as a lossless-ish H.264 at 24 fps
    (a clip that starts later in its shot, as 51b, numbers its passes by the shot's local frame: its entry's "start")."""
    if dest.exists():
        return dest
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(n):
            f = start + min(i, frames - 1)
            cv2.imwrite(f"{tmp}/{i:04d}.png", crop(cv2.imread(str(ROOT / folder / f"{shot}_{f:03d}.png"))))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png", "-c:v", "libx264",
                        "-crf", "4", "-pix_fmt", "yuv420p", str(dest)], check=True)
    return dest


def graph(prompt, seed, n, first, depth, mask, c, prefix, keys=()):
    g = {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CFG["model"]["ckpt"]}},
        "te": {"class_type": "LTXAVTextEncoderLoader", "inputs": {"text_encoder": CFG["model"]["text_encoder"],
                                                                  "ckpt_name": CFG["model"]["ckpt"], "device": "default"}},
        "ic": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["ck", 0], "lora_name": IC,
                                                               "strength_model": c.get("ic_strength", 1.0)}},
        "icp": {"class_type": "GetICLoRAParameters", "inputs": {"iclora_model": ["ic", 0]}},
        "pos": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["te", 0]}},
        "neg": {"class_type": "CLIPTextEncode", "inputs": {"text": CFG["negatives"][CFG["negative_default"]], "clip": ["te", 0]}},
        "cond": {"class_type": "LTXVConditioning", "inputs": {"positive": ["pos", 0], "negative": ["neg", 0], "frame_rate": float(FPS)}},
        "lat": {"class_type": "EmptyLTXVLatentVideo", "inputs": {"width": W, "height": H, "length": n, "batch_size": 1}},
        "img": {"class_type": "LoadImage", "inputs": {"image": first}},
        "i2v": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["ck", 2], "image": ["img", 0], "latent": ["lat", 0],
                                                                  "strength": c.get("first_strength", 1.0), "bypass": False}},
        "dv": {"class_type": "LoadVideo", "inputs": {"file": depth}},
        "dc": {"class_type": "GetVideoComponents", "inputs": {"video": ["dv", 0]}},
        "guide": {"class_type": "LTXVAddGuide", "inputs": {"positive": ["cond", 0], "negative": ["cond", 1], "vae": ["ck", 2],
                                                           "latent": ["i2v", 0], "image": ["dc", 0], "frame_idx": 0,
                                                           "strength": c.get("guide_strength", 1.0),
                                                           "iclora_parameters": ["icp", 0]}},
        "avae": {"class_type": "LTXVAudioVAELoader", "inputs": {"ckpt_name": CFG["model"]["ckpt"]}},
        "alat": {"class_type": "LTXVEmptyLatentAudio", "inputs": {"frames_number": n, "frame_rate": FPS, "batch_size": 1,
                                                                  "audio_vae": ["avae", 0]}},
        "av": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["guide", 2], "audio_latent": ["alat", 0]}},
        "ks": {"class_type": "KSampler", "inputs": {"model": ["ic", 0], "seed": seed, "steps": CFG["model"]["steps"],
                                                    "cfg": CFG["model"]["cfg"], "sampler_name": CFG["model"]["sampler"],
                                                    "scheduler": CFG["model"]["scheduler"], "positive": ["guide", 0],
                                                    "negative": ["guide", 1], "latent_image": ["av", 0], "denoise": 1.0}},
        "sep": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["ks", 0]}},
        "crop": {"class_type": "LTXVCropGuides", "inputs": {"positive": ["guide", 0], "negative": ["guide", 1],
                                                            "latent": ["sep", 0]}},
        "dec": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["crop", 2], "vae": ["ck", 2], "tile_size": 768,
                                                           "overlap": 64, "temporal_size": 4096, "temporal_overlap": 64}},
        "mk": {"class_type": "CreateVideo", "inputs": {"images": ["dec", 0], "fps": float(FPS)}},
        "save": {"class_type": "SaveVideo", "inputs": {"video": ["mk", 0], "filename_prefix": prefix, "format": "auto",
                                                       "codec": "auto"}},
    }
    pos, neg, lat = ["guide", 0], ["guide", 1], ["guide", 2]
    for i, (img, idx, st) in enumerate(keys):
        g[f"kimg{i}"] = {"class_type": "LoadImage", "inputs": {"image": img}}
        g[f"key{i}"] = {"class_type": "LTXVAddGuide", "inputs": {"positive": pos, "negative": neg, "vae": ["ck", 2],
                                                                "latent": lat, "image": [f"kimg{i}", 0], "frame_idx": idx,
                                                                "strength": st}}
        pos, neg, lat = [f"key{i}", 0], [f"key{i}", 1], [f"key{i}", 2]
    if keys:
        g["av"]["inputs"]["video_latent"] = lat
        g["ks"]["inputs"]["positive"], g["ks"]["inputs"]["negative"] = pos, neg
        g["crop"]["inputs"]["positive"], g["crop"]["inputs"]["negative"] = pos, neg
    if mask:
        g["mv"] = {"class_type": "LoadVideo", "inputs": {"file": mask}}
        g["mc"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["mv", 0]}}
        g["mm"] = {"class_type": "ImageToMask", "inputs": {"image": ["mc", 0], "channel": "red"}}
        g["guide"]["inputs"]["attention_mask"] = ["mm", 0]
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--seeds")
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",")] if a.seeds else SEEDS
    PROMPTS.mkdir(parents=True, exist_ok=True)
    for cid in a.ids:
        c = CFG["guided"][cid]
        shot, n, frames = c["shot"], c["frames"], c["shot_frames"]
        assert (n - 1) % 8 == 0 and n >= frames, f"{cid}: frames must be 8k+1 and cover the shot"
        prompt = c.get("camera", CFG["camera"]) + c["prompt"] + " " + c.get("still_sentence", CFG["still_sentence"])
        (PROMPTS / f"{cid}.txt").write_text(prompt + "\n")
        ins = OUT / "_inputs"
        ins.mkdir(parents=True, exist_ok=True)
        still = ins / f"{PICKS[c['comp']]}.png"
        if True:  # always: a pick regenerated under the same name left a stale crop here (production log 103)
            cv2.imwrite(str(still), crop(cv2.imread(str(ROOT / "assets/gen/stills" / c["comp"] / f"{PICKS[c['comp']]}.png"))))
        first = cc.upload_image(still)
        keys, kl = [], ""
        for k in c.get("keys", []):
            ks = ins / f"{PICKS[k['comp']]}.png"
            if True:  # always, as above
                cv2.imwrite(str(ks), crop(cv2.imread(str(ROOT / "assets/gen/stills" / k["comp"] / f"{PICKS[k['comp']]}.png"))))
            keys.append((cc.upload_image(ks), k["frame_idx"], k.get("strength", 1.0)))
            kl += f"; `{ks.name}` at frame index {k['frame_idx']} (at {k.get('strength', 1.0)})"
        depth = guide_video(c["depth"], shot, frames, n, ins / f"{cid}_depth_{n}.mp4", c.get("start", 1))
        shutil.copyfile(depth, COMFY_INPUT / f"ignore-all_{depth.name}")
        mask = None
        if c.get("attention_off") is not None:
            mv = guide_video(c["mask"], shot, frames, n, ins / f"{cid}_mask_{n}.mp4", c.get("start", 1))
            # white on her, attention_off elsewhere
            off = ins / f"{cid}_mask_{n}_off{c['attention_off']}.mp4"
            if not off.exists():
                v = c["attention_off"]
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mv), "-vf",
                                f"lutrgb=r='{round(255 * v)}+val*(255-{round(255 * v)})/255':g='{round(255 * v)}+val*(255-{round(255 * v)})/255':b='{round(255 * v)}+val*(255-{round(255 * v)})/255'",
                                "-c:v", "libx264", "-crf", "4", "-pix_fmt", "yuv420p", str(off)], check=True)
            shutil.copyfile(off, COMFY_INPUT / f"ignore-all_{off.name}")
            mask = f"ignore-all_{off.name}"
        for seed in seeds:
            dest = OUT / cid / f"{cid}_s{seed}.mp4"
            if dest.exists():
                print(f"{cid} seed {seed}: exists", flush=True)
                continue
            g = graph(prompt, seed, n, first, f"ignore-all_{depth.name}", mask, c, f"ignore-all/{cid}_s{seed}", keys)
            outputs, secs = cc.run(g)
            vid = next(v for k, vs in outputs["save"].items() if k in ("images", "videos", "gifs") for v in vs
                       if v.get("type", "output") == "output")
            cc.download(vid, dest)
            when = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
            fl = (f"`{still.name}`: first (at {c.get('first_strength', 1.0)}); depth guide `{c['depth']}` (IC-LoRA at "
                  f"{c.get('ic_strength', 1.0)}, guide at {c.get('guide_strength', 1.0)}"
                  + (f", {c['attention_off']} off her" if mask else "") + ")" + kl)
            with open(LOG, "a") as f:
                f.write(f"| {cid} | {seed} | {n} | {fl} | `{dest.relative_to(ROOT)}` | {secs:.1f} | {when} |\n")
            print(f"{cid} seed {seed}: {dest.relative_to(ROOT)} ({secs:.1f} s)", flush=True)


if __name__ == "__main__":
    main()
