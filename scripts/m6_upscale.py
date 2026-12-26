"""M6 (decisions 53): SeedVR2 on a run of frames, for the generated layers and the hybrids' composites. The graph, the
pieces and their cross-fade are Twelve Months' scripts/upscale_sources.py (same author, MIT; its decisions 35 and 36:
the 7B "sharp" model, which keeps faces and draws no letters where the 3B did), cut down to one source a call: a folder
of frames <stem>_NNN.png (or an .mp4), a factor (1 restores at the same size; 1.5 takes 1280x720 to 1920x1080; 2 is
Twelve Months'), and the frames wanted.

Pieces of `segment` frames overlapping by `overlap`, cross-faded on assembly (each piece's weight ramps from its ends);
the VAE's tiles and the temporal chunks' overlap as Twelve Months found best (1536 px, 2 latent frames). The PNGs
SeedVR2 makes are moved out of ComfyUI's output folder into scratch/m6_upscale_pieces/<out, as one name>/<a>_<b>/,
and the assembled frames are <out>/<stem>_NNN.png with the source's own numbers. An .mp4 source is first decoded whole
by ffmpeg into scratch/m6_upscale_src/<stem>/ (OpenCV's seek by frame number is not exact in H.264). Resumable: a piece whose PNGs are all there is not run again, an
assembled frame that is there is kept. <out>/upscale.json records the source, model, factor, pieces and seconds.

Usage (inside scripts/comfy_batch.sh; --assemble needs no server):
  .venv/bin/python -I scripts/m6_upscale.py <src dir|mp4> <out dir> [--factor 1] [--frames 1:120] [--model 7b_sharp]
                                            [--assemble]
"""
import argparse
import json
import math
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import comfy_client as cc  # noqa: E402

COMFY_OUT = Path.home() / "ComfyUI/output"
PIECES, DECODED = ROOT / "scratch/m6_upscale_pieces", ROOT / "scratch/m6_upscale_src"
SEED = json.load(open(ROOT / "config/seeds.json"))["main"]
CFG = {
    "models": {"3b": "seedvr2_3b_int8_convrot.safetensors", "7b_sharp": "seedvr2_7b_sharp_int8_convrot.safetensors"},
    "vae": "seedvr2_ema_vae_fp16.safetensors",
    "vae_tile": {"tile_size": 1536, "overlap": 128, "temporal_size": 64, "temporal_overlap": 8},
    "chunk_overlap": 2, "color": "lab", "segment": 49, "overlap": 8,
}


def source_frames(src, frames):
    """{frame number: path or (mp4, index)} for the frames wanted; numbers are the source's own (from 1)."""
    src = Path(src)
    if src.is_dir():
        have = {}
        for p in src.glob("*.png"):
            m = re.fullmatch(r"(.+)_(\d{3,5})", p.stem)
            if m:
                have[int(m.group(2))] = p
        stem = next(re.fullmatch(r"(.+)_(\d{3,5})", p.stem).group(1) for p in src.glob("*.png")
                    if re.fullmatch(r"(.+)_(\d{3,5})", p.stem))
        width = len(re.fullmatch(r".+_(\d{3,5})", next(iter(have.values())).stem).group(1))
    else:
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                                "stream=nb_read_packets", "-of", "csv=p=0", str(src)], capture_output=True, text=True,
                               check=True).stdout.strip().rstrip(","))
        d = DECODED / src.stem
        if len(list(d.glob(f"{src.stem}_[0-9][0-9][0-9].png"))) != n:
            d.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vsync", "0", "-start_number", "1",
                            str(d / f"{src.stem}_%03d.png")], check=True)
        have = {i: d / f"{src.stem}_{i:03d}.png" for i in range(1, n + 1)}
        missing = [i for i, q in have.items() if not q.exists()]
        if missing:
            sys.exit(f"{src}: ffmpeg gave {n - len(missing)} of {n} frames")
        stem, width = src.stem, 3
    a, b = (min(have), max(have)) if not frames else map(int, frames.split(":"))
    missing = [f for f in range(a, b + 1) if f not in have]
    if missing:
        sys.exit(f"{src}: frames {missing[:5]}... are not there")
    return {f: have[f] for f in range(a, b + 1)}, stem, width


def pieces(a, b):
    seg, ov = CFG["segment"], CFG["overlap"]
    if b - a + 1 <= seg:
        return [(a, b)]
    k = math.ceil((b - a + 1 - ov) / (seg - ov))
    step = (b - a + 1 - ov) / k
    return [(a + round(j * step), min(b, a + round((j + 1) * step) + ov - 1)) for j in range(k)]


def upload(path):
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: video/x-matroska\r\n\r\n").encode() + path.read_bytes() + \
        (f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n"
         f"--{boundary}--\r\n").encode()
    return json.loads(cc._req("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"}))["name"]


def graph(video, model, factor, prefix):
    t = CFG["vae_tile"]
    return {
        "1": {"class_type": "LoadVideo", "inputs": {"file": video}},
        "2": {"class_type": "GetVideoComponents", "inputs": {"video": ["1", 0]}},
        "3": {"class_type": "ResizeImageMaskNode",
              "inputs": {"input": ["2", 0], "resize_type": "scale by multiplier", "resize_type.multiplier": float(factor),
                         "scale_method": "lanczos"}},
        "4": {"class_type": "SeedVR2Preprocess", "inputs": {"resized_images": ["3", 0]}},
        "5": {"class_type": "VAELoader", "inputs": {"vae_name": CFG["vae"]}},
        "6": {"class_type": "UNETLoader", "inputs": {"unet_name": CFG["models"][model], "weight_dtype": "default"}},
        "7": {"class_type": "VAEEncodeTiled", "inputs": {"pixels": ["4", 0], "vae": ["5", 0], **t}},
        "8": {"class_type": "SeedVR2TemporalChunk",
              "inputs": {"latent": ["7", 0], "temporal_overlap": CFG["chunk_overlap"], "chunking_mode": "auto"}},
        "9": {"class_type": "SeedVR2Conditioning", "inputs": {"model": ["6", 0], "vae_conditioning": ["8", 0]}},
        "10": {"class_type": "KSampler",
               "inputs": {"model": ["6", 0], "positive": ["9", 0], "negative": ["9", 1], "latent_image": ["8", 0],
                          "seed": SEED, "steps": 1, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                          "denoise": 1.0}},
        "11": {"class_type": "SeedVR2TemporalMerge", "inputs": {"latents": ["10", 0], "temporal_overlap": ["8", 1]}},
        "12": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["11", 0], "vae": ["5", 0], **t}},
        "13": {"class_type": "SeedVR2PostProcessing",
               "inputs": {"images": ["12", 0], "original_resized_images": ["3", 0],
                          "color_correction_method": CFG["color"]}},
        "14": {"class_type": "SaveImage", "inputs": {"images": ["13", 0], "filename_prefix": prefix}},
    }


def read(v):
    im = cv2.imread(str(v))
    if im is None:
        sys.exit(f"cannot read {v}")
    return im


def pieces_dir(out):
    return PIECES / str(out.resolve().relative_to(ROOT)).replace("/", "__")


def run_piece(src, out, a, b, model, factor, log):
    dest = pieces_dir(out) / f"{a:05d}_{b:05d}"
    if all((dest / f"{x:05d}.png").exists() for x in range(a, b + 1)):
        return
    tmp = pieces_dir(out) / "_in" / f"{a:05d}_{b:05d}.mkv"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    with subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s",
                           f"{read(src[a]).shape[1]}x{read(src[a]).shape[0]}", "-r", "24", "-i", "-", "-an", "-c:v",
                           "ffv1", "-pix_fmt", "rgb24", str(tmp)], stdin=subprocess.PIPE) as p:
        for x in range(a, b + 1):
            p.stdin.write(read(src[x]).tobytes())
        p.stdin.close()
    name = upload(tmp)
    flat = f"{out.name}_{a:05d}"
    outs, secs = cc.run(graph(name, model, factor, f"ignore-all/m6_upscale/{flat}"), timeout=7200)
    imgs = outs["14"]["images"]
    if len(imgs) != b - a + 1:
        sys.exit(f"{a}-{b}: {len(imgs)} frames back, {b - a + 1} expected")
    dest.mkdir(parents=True, exist_ok=True)
    for i, im in enumerate(imgs):
        (COMFY_OUT / im["subfolder"] / im["filename"]).rename(dest / f"{a + i:05d}.png")
    tmp.unlink()
    row = {"frames": [a, b], "seconds": round(secs, 1), "s_per_frame": round(secs / (b - a + 1), 2)}
    log.append(row)
    print(json.dumps(row), flush=True)


def assemble(out, stem, width, a, b, ps):
    for f in range(a, b + 1):
        dest = out / f"{stem}_{f:0{width}d}.png"
        if dest.exists():
            continue
        acc, wsum = None, 0.0
        for pa, pb in ps:
            if not pa <= f <= pb:
                continue
            ov = CFG["overlap"]
            w = min(1.0, (f - pa + 1) / (ov + 1) if pa > a else 1.0, (pb - f + 1) / (ov + 1) if pb < b else 1.0)
            im = cv2.imread(str(pieces_dir(out) / f"{pa:05d}_{pb:05d}" / f"{f:05d}.png")).astype(np.float32)
            acc = im * w if acc is None else acc + im * w
            wsum += w
        cv2.imwrite(str(dest), np.clip(acc / wsum + 0.5, 0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--factor", type=float, default=1.0)
    ap.add_argument("--frames")
    ap.add_argument("--model", default="7b_sharp", choices=sorted(CFG["models"]))
    ap.add_argument("--assemble", action="store_true", help="only assemble the pieces that are there")
    args = ap.parse_args()
    src, stem, width = source_frames(args.src, args.frames)
    a, b = min(src), max(src)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ps = pieces(a, b)
    log, t0 = [], time.time()
    if not args.assemble:
        for pa, pb in ps:
            run_piece(src, out, pa, pb, args.model, args.factor, log)
        cc.free()
    assemble(out, stem, width, a, b, ps)
    side = out / "upscale.json"
    old = json.loads(side.read_text()) if side.exists() else {"runs": []}
    old.update({"source": str(Path(args.src)), "model": CFG["models"][args.model], "factor": args.factor,
                "frames": [a, b], "pieces": ps, "seed": SEED, "graph": {k: CFG[k] for k in ("vae_tile", "chunk_overlap", "color")}})
    if log:
        old["runs"].append({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "seconds": round(time.time() - t0, 1), "pieces": log})
    side.write_text(json.dumps(old, indent=1) + "\n")
    print(f"{out}: frames {a} to {b}, {len(ps)} pieces")


if __name__ == "__main__":
    main()
