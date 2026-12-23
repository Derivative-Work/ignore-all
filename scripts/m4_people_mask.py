"""M4's look tests (production log 86): a mask of every person in a still, for FLUX.2 to redraw the people of a Blender
frame and keep its room (scripts/stills.py, an item with "init" and "mask").

SAM 3.1 (scripts/m4_composite.py's track graph, "person", up to 16 objects) over a three-frame clip of the still; the
union of its objects in the first frame, grown 6 px. Run inside scripts/comfy_batch.sh.
→ assets/gen/stills/m4_masks/<name>_people.png (white = redraw), and a check image beside it (_people_check.jpg).
Usage: .venv/bin/python -I scripts/m4_people_mask.py <still.png> ...
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
import comfy_client as cc  # noqa: E402
import m4_composite as C  # noqa: E402

OUT = C.ROOT / "assets/gen/stills/m4_masks"
N = 16


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for src in map(Path, sys.argv[1:]):
        dest = OUT / f"{src.stem}_people.png"
        if dest.exists():
            print("have", dest, flush=True)
            continue
        with tempfile.TemporaryDirectory() as tmp:
            clip = Path(tmp) / f"{src.stem}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "24", "-i", str(src), "-frames:v", "3",
                            "-c:v", "libx264", "-crf", "4", "-pix_fmt", "yuv420p", str(clip)], check=True)
            name = f"ignore-all_people_{src.stem}.mp4"
            shutil.copyfile(clip, C.COMFY_INPUT / name)
            outputs, secs = cc.run(C.track_graph(name, f"ignore-all/people/{src.stem}", ["person"], N), timeout=1800)
            union, n = None, 0
            for k in range(N):
                ims = outputs.get(f"s0_{k}", {}).get("images", [])
                if not ims:
                    continue
                m = np.asarray(Image.open(cc.download(ims[0], Path(tmp) / f"{k}.png")).convert("L")) > 127
                if m.any():
                    union = m if union is None else union | m
                    n += 1
        if union is None:
            raise SystemExit(f"{src.name}: SAM found no person")
        grown = ndimage.binary_dilation(union, iterations=6)
        cv2.imwrite(str(dest), grown.astype(np.uint8) * 255)
        im = cv2.imread(str(src))
        im[grown] = (0.5 * im[grown] + 0.5 * np.array([0, 0, 255])).astype(np.uint8)
        cv2.imwrite(str(dest.with_name(f"{src.stem}_people_check.jpg")), im, [cv2.IMWRITE_JPEG_QUALITY, 85])
        print(f"{dest}: {n} people, {grown.mean() * 100:.1f}% of the frame ({secs:.1f} s)", flush=True)


if __name__ == "__main__":
    main()
