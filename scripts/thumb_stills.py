"""Clean frames of the edit for the thumbnail options (plan question 66; human interventions 82): the `Plain`
composition (remotion/src/Root.tsx: the edit's picture with its look, no sung line, cards or sound) as 1920x1080
stills, one per edit frame. Bundles once into scratch/tmp/thumb_bundle (regenerable; the public folder is copied in,
about 1.6 GB, so it is removed at the end with --clean), then one Chrome still per frame. A still that is there is kept,
so the same command resumes. Light: one Chrome at a time, no GPU (swangle).
Usage: .venv/bin/python -I scripts/thumb_stills.py 1863 7245 ...   -> review/thumbnail/frames/f<N>.png (git-ignored)
       .venv/bin/python -I scripts/thumb_stills.py --sheet NAME 1863 7245 ...   also a labelled sheet review/thumbnail/NAME.jpg
       .venv/bin/python -I scripts/thumb_stills.py --clean   removes the bundle
"""
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "review/thumbnail/frames"
BUNDLE = ROOT / "scratch/tmp/thumb_bundle"
MAP = {str(v["id"]): v for v in json.load(open(ROOT / "timing/map.json"))["shots"]}


def shot_of(f):
    for k, v in MAP.items():
        if v["start_frame"] <= f < v["end_frame"]:
            return k, f - v["start_frame"] + 1
    return "?", 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames", nargs="*", type=int)
    ap.add_argument("--sheet")
    ap.add_argument("--clean", action="store_true")
    a = ap.parse_args()
    env = dict(os.environ, TMPDIR=str(ROOT / "scratch/tmp"))
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [f for f in a.frames if not (OUT / f"f{f}.png").exists()]
    if todo and not BUNDLE.exists():
        subprocess.run(["nice", "-n", "10", "npx", "remotion", "bundle", "--out-dir", str(BUNDLE), "--log=error"],
                       cwd=ROOT, env=env, check=True)
    for f in todo:
        subprocess.run(["nice", "-n", "10", "npx", "remotion", "still", str(BUNDLE), "Plain", str(OUT / f"f{f}.png"),
                        f"--frame={f}", "--log=error"], cwd=ROOT, env=env, check=True, capture_output=True)
        print(f"f{f}.png  shot {'%s frame %d' % shot_of(f)}", flush=True)
    if a.sheet:
        tw, th, cols = 640, 360, 4
        rows = (len(a.frames) + cols - 1) // cols
        page = Image.new("RGB", (cols * tw + (cols + 1) * 10, rows * (th + 34) + 10), "#151215")
        d = ImageDraw.Draw(page)
        F = ImageFont.truetype(str(ROOT / "remotion/public/fonts/Jost-VF.ttf"), 22)
        for i, f in enumerate(a.frames):
            x, y = 10 + (i % cols) * (tw + 10), 10 + (i // cols) * (th + 34)
            s, k = shot_of(f)
            d.text((x, y), f"edit frame {f} · shot {s} frame {k}", font=F, fill="#e8d9b0")
            page.paste(Image.open(OUT / f"f{f}.png").convert("RGB").resize((tw, th), Image.LANCZOS), (x, y + 30))
        page.save(ROOT / f"review/thumbnail/{a.sheet}.jpg", quality=88)
        print(f"review/thumbnail/{a.sheet}.jpg")
    if a.clean and BUNDLE.exists():
        shutil.rmtree(BUNDLE)
        print("bundle removed")


if __name__ == "__main__":
    main()
