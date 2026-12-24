"""M4: the people by the hybrid (decisions 41): Codex's Blender frames keep the room, the staging and the camera, FLUX.2
redraws the people of the first frame against the guests' references (scripts/stills.py, an item with "init", "mask" and
"refs"), LTX-2.3 with the union-control IC-LoRA carries them through the clip on Codex's depth (scripts/m4_guided.py), and
this puts Blender's room back outside the people.

Codex's passes for a clip are in assets/gen/blender/m4/hybrid/<clip>/ (beauty/ 1920x1080, depth/ 1280x720, people/ and ids/
1920x1080, frames <clip>_NNN.png numbered by the shot's local frame; Codex m4_07).

  prep <clip>            the first frame's masks for the redraw's two tiers, from Codex's ids (production log 93: one pass
                         over everyone lit the rows behind and made a shapeless form): "near", the guests with reference
                         sheets (the refs of config/stills.json item hyb_<clip>), grown GROW px (FLUX.2 works on 8 px
                         latents; hair and cloth the redraw widens stay inside); "far", everyone else, grown GROW px, less
                         the near mask → assets/gen/stills/m4_masks/hyb_<clip>_001_{near,far}.png
  comp <clip> --seeds    each take's frames over the beauty: LTX's 1280x704 scaled to 1920x1056 and set 12 px down (the
                         8 px it lost top and bottom, at 1.5x), the take inside the people mask grown GROW px and
                         feathered FEATHER px, the beauty outside → assets/gen/m4/hybrid/<clip>/s<seed>/<clip>_NNN.png, a
                         review video, Blender | the take | the composite, → review/m4/hybrid_<clip>_s<seed>.mp4, and the
                         composite at full size with the edit's sound for its frames (the shot from timing/map.json, the
                         clip's first frame from the plate's cuts.json) → review/m4/hybrid_<clip>_s<seed>_full.mp4
The first frame is two items: hyb_<clip> (init the beauty frame, mask "near", denoise 0.75, the sheets as refs) and
hyb_<clip>_far (init hyb_<clip>'s pick, mask "far", a light denoise, no refs, the rows behind kept dark); the guided entry
hyb_<clip> starts from hyb_<clip>_far's pick. A keyframe later in the clip (production log 100: a face hidden in the first
frame drifts once it shows) is the same two items for that frame, hyb_<clip>_k<NNN> and hyb_<clip>_k<NNN>_far, with the
first frame's pick as one more reference so the clothes and faces match; `prep <clip> --frame NNN` makes its masks, and the
guided entry's "keys" put its pick in at that frame (scripts/m4_guided.py).
Usage: .venv/bin/python -I scripts/m4_hybrid.py prep 51a [--frame 33]
       .venv/bin/python -I scripts/m4_hybrid.py comp 51a --seeds 100,101
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets/gen/blender/m4/hybrid"
CLIPS = ROOT / "assets/gen/clips"
OUT = ROOT / "assets/gen/m4/hybrid"
MASKS = ROOT / "assets/gen/stills/m4_masks"
GROW, FEATHER = 8, 6
MAP = {s["id"]: s for s in json.load(open(ROOT / "timing/map.json"))["shots"]}
SOUND = ROOT / "edit/audio/ignore-all-edit-nofallback.wav"
W, H = 1920, 1080


def frames(clip):
    return sorted((SRC / clip / "beauty").glob(f"{clip}_*.png"))


def grown(mask, px):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    return cv2.dilate(mask, k)


def prep(clip, frame=None):
    frame = frame or int(frames(clip)[0].stem.split("_")[-1])  # the clip's first frame by default
    item = json.load(open(ROOT / "config/stills.json"))["items"][f"hyb_{clip}"]
    near_names = {r[len("guest_"):-len("_sheet")] for r in item.get("refs", [])}
    names = json.load(open(SRC / clip / "ids.json"))
    ids = cv2.imread(str(SRC / clip / "ids" / f"{clip}_{frame:03d}.png"), cv2.IMREAD_UNCHANGED)
    near_vals = [int(v) for v, n in names.items() if n in near_names]
    assert len(near_vals) == len(near_names), f"{clip}: not every referenced guest is in ids.json"
    near = grown(np.isin(ids, near_vals).astype(np.uint8) * 255, GROW)
    everyone = grown((ids > 0).astype(np.uint8) * 255, GROW)
    far = np.where(near > 0, 0, everyone).astype(np.uint8)
    MASKS.mkdir(parents=True, exist_ok=True)
    for name, m in (("near", near), ("far", far)):
        dest = MASKS / f"hyb_{clip}_{frame:03d}_{name}.png"
        cv2.imwrite(str(dest), cv2.merge([m, m, m]))
        print(dest.relative_to(ROOT), f"{(m > 0).mean():.1%} of the frame")


def clip_start(clip):
    """The clip's first frame in edit frames: the shot's start plus the clip's first local frame."""
    shot = re.match(r"\d+", clip).group()
    first = 1
    cuts = ROOT / "assets/gen/blender/m4/plates" / shot / "cuts.json"
    if cuts.exists():
        first = next((c["first"] for c in json.load(open(cuts))["cuts"] if c.get("plate") == clip), 1)
    return MAP[shot]["start_frame"] + first - 1


def take_frames(path):
    cap = cv2.VideoCapture(str(path))
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def comp(clip, seeds):
    beauty = frames(clip)
    for seed in seeds:
        take = CLIPS / f"hyb_{clip}" / f"hyb_{clip}_s{seed}.mp4"
        if not take.exists():
            print("missing", take.relative_to(ROOT))
            continue
        gen = take_frames(take)
        dest = OUT / clip / f"s{seed}"
        dest.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            for i, bp in enumerate(beauty):
                b = cv2.imread(str(bp))
                g = cv2.resize(gen[min(i, len(gen) - 1)], (W, 1056), interpolation=cv2.INTER_CUBIC)
                full = b.copy()
                full[12:1068] = g
                m = cv2.imread(str(SRC / clip / "people" / bp.name), cv2.IMREAD_GRAYSCALE)
                m = grown((m > 127).astype(np.uint8) * 255, GROW).astype(np.float32) / 255
                m = cv2.GaussianBlur(m, (0, 0), FEATHER)[..., None]
                c = (full * m + b * (1 - m)).round().astype(np.uint8)
                cv2.imwrite(str(dest / bp.name), c)
                row = np.hstack([cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA) for x in (b, full, c)])
                cv2.imwrite(f"{tmp}/{i:04d}.png", row)
            review = ROOT / "review/m4" / f"hybrid_{clip}_s{seed}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{tmp}/%04d.png", "-c:v", "libx264",
                            "-crf", "16", "-pix_fmt", "yuv420p", str(review)], check=True)
        full = ROOT / "review/m4" / f"hybrid_{clip}_s{seed}_full.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-start_number", beauty[0].stem.split("_")[-1],
                        "-i", str(dest / f"{clip}_%03d.png"), "-ss", f"{clip_start(clip) / 24:.6f}",
                        "-t", f"{len(beauty) / 24:.6f}", "-i", str(SOUND), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                        "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                        "-movflags", "+faststart", str(full)], check=True)
        print(take.relative_to(ROOT), "→", dest.relative_to(ROOT), review.relative_to(ROOT), "and", full.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prep", "comp"])
    ap.add_argument("clip")
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--frame", type=int, help="prep: the frame whose masks to make (a keyframe's); default the clip's first")
    a = ap.parse_args()
    if a.step == "prep":
        prep(a.clip, a.frame)
    else:
        comp(a.clip, [int(s) for s in a.seeds.split(",")])


if __name__ == "__main__":
    main()
