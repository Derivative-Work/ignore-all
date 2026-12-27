"""M4 (decisions 37): the Hypnotist's takes laid over Codex's moving plates.

1. matte (inside scripts/comfy_batch.sh): SAM 3.1 (ComfyUI's SAM3_VideoTrack; the graph after Twelve Months'
   scripts/lipsync_faces.py, same author, MIT) tracks "woman" through each take, and the props she holds (23's envelopes,
   47's cards). Her object is the one under her head mark (the plate's marks.json at the shot's first frame of the take);
   a prop is hers if it touches her (grown 12 px) in the first frames, or, in 51, starts within 150 px of her and is
   under 2% of the frame (the watch on its chain). → <take>_matte.npz beside the take: bool [frame, h, w], bit-packed.
2. comp (CPU): for each frame of the shot the take covers, the plate's moving frame (960x540, scaled to 1280x720; the
   newest render, motion_r<N>, if Codex made one; the hybrid's picked composite wherever one covers the frame, 7 and 51's
   crowd and watch cuts: production log 106) under
   the take's frame at the same moment (LongCat is 25 fps, so frames are matched by time; LTX is 24 fps, 1280x704 at
   y 8, the 8 rows above and below mirrored from its edge, production log 113; 12's take is steered by the stand-in's depth, scripts/m4_guided.py), through her matte, closed with its small holes filled (in 7 cut to her trousers below the jacket: legs_only), eroded 1 px
   and feathered. 51 is laid only into its face window (Codex's cut list); its other
   frames are the plate as assembled for the cut (scripts/livetest_cut.py). 29 and 50 have both kinds of take
   (decisions 39). 29 cuts to the opera glasses' view for frames 20-45 (Codex's cuts.json; plates/29/pov/motion), where
   she isn't laid in; its LongCat take covers 46-101, and its frames 1-19 are the working LTX take's (config/picks.json
   "takes", m4_29_open). → assets/gen/m4/comp/<take>/<shot>_NNN.png, and review/m4/<take>_move.mp4 with the edit's
   sound over the shot.
   Where Codex has made a take's matte (scripts/codex_matte.py → assets/gen/m4/matte/<take>/: a_NNNN.png her alpha,
   fg_NNNN.png her colours with the take's own background taken out, by the take's frame from 0; production log 110),
   comp lays those instead, as they are: no closing, trouser cut, erosion or feather, which Codex's matte has done.
M6 (decisions 55), `comp --hd`: the same frames and choices at 1920x1080. Under her, the plate rendered at 1080
(assets/gen/blender/m6/plates/<shot>/<the plate's folder>/, Codex m6_02) or the hybrid composited again at 1080
(assets/gen/m6/hybrid/, scripts/m4_hybrid.py comp --hd); 51's beauty and sing sources are 1080 already. Over it, the
take's M4 composite through SeedVR2 at 1.5x (assets/gen/m6/comp_up/<take>/, scripts/m6_upscale_jobs.py), laid by
Codex's matte scaled to 1080, grown HD_GROW px and feathered HD_FEATHER px, so that the matte's soft edge falls on the
set, where both layers show the same frame, and her own edge is the upscaled picture's. 29's first frames come from the
working take's HD composite. → assets/gen/m6/comp/<take>/<shot>_NNN.png and review/m6/<take>_move.mp4.
Usage: .venv/bin/python -I scripts/m4_composite.py matte|comp [shot ...] [--seeds 100,101] [--takes stem,stem] [--hd]
"""
import argparse
import json
import os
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

ROOT = Path(__file__).resolve().parents[1]
MAP = {s["id"]: s for s in json.load(open(ROOT / "timing/map.json"))["shots"]}
PLATES, M4 = ROOT / "assets/gen/blender/m4/plates", ROOT / "assets/gen/blender/m4"
LONGCAT, CLIPS = ROOT / "assets/gen/lipsync/longcat", ROOT / "assets/gen/clips"
COMP = ROOT / "assets/gen/m4/comp"
CODEX_MATTE = ROOT / "assets/gen/m4/matte"
SOUND = ROOT / "edit/audio/ignore-all-edit-nofallback.wav"
COMFY_INPUT = Path.home() / "ComfyUI/input"
SAM3 = "sam3.1_multiplex_fp16.safetensors"
W, H = 1280, 720
HD = False  # comp --hd (M6, decisions 55)
HD_W, HD_H, HD_GROW, HD_FEATHER = 1920, 1080, 3, 1.5
HD_COMP, HD_UP, HD_HYB = ROOT / "assets/gen/m6/comp", ROOT / "assets/gen/m6/comp_up", ROOT / "assets/gen/m6/hybrid"
HD_PLATES = ROOT / "assets/gen/blender/m6/plates"
HD_REVIEW = ROOT / "review/m6"
if os.environ.get("M6_TEST_DIR"):  # a dry run of --hd on stand-in layers, all under one scratch folder
    HD_COMP, HD_UP, HD_HYB, HD_PLATES, HD_REVIEW = (Path(os.environ["M6_TEST_DIR"]) / d
                                                    for d in ("comp", "comp_up", "hybrid", "plates", "review"))
PROPS = {"23": ["envelopes"], "29": ["binoculars"], "47": ["playing cards"], "51": ["pocket watch", "gold chain"]}
# how far (px) from her matte a prop may start and still be hers: 51's watch hangs on its chain a hand's length below
# her fingers (production log 115); such a prop must be under PROP_MAX of the frame (not the probe's round lens)
REACH, PROP_MAX = {"51": 150}, 0.02
LTX = {"7", "12", "29", "36", "50"}
LIPSYNC = {"4", "8", "15", "23", "29", "47", "50", "51"}


def takes(shot, seeds):
    out = []
    if shot in LTX:
        out += [(CLIPS / f"m4_{shot}" / f"m4_{shot}_s{s}.mp4", s) for s in seeds]
    if shot in LIPSYNC:
        out += [(LONGCAT / f"m4_{shot}_720p_gated_s{s}.mp4", s) for s in seeds]
    return out


def is_ltx(take):
    return take.parent.parent == CLIPS


def first_frame(shot, take):
    if is_ltx(take):
        return 1
    return json.load(open(ROOT / f"config/lipsync_m4_{shot}.json"))["clip"].get("shot_frames", [1])[0]


def take_index(shot, take, f):
    """The take's frame at shot frame f, by time."""
    if is_ltx(take):
        return f - 1
    clip = json.load(open(ROOT / f"config/lipsync_m4_{shot}.json"))["clip"]
    t = (MAP[shot]["start_frame"] + f - 1) / 24 - 5.0
    return round((t - clip["start"]) * 25)


def head_mark(shot, f, ltx):
    sing = PLATES / "51/sing/marks.json"  # 51's singing cut is on Codex's sing plate (production log 112)
    marks = json.load(open(sing if shot == "51" and sing.exists() else PLATES / shot / "marks.json"))["frames"]
    near = min(marks.values(), key=lambda m: abs(m["frame"] - f))
    x, y = near["pixels"]["head"]
    x, y = x * W / 1920, y * H / 1080
    return (x, y - 8) if ltx else (x, y)


def track_graph(video, prefix, words, n_obj=4):
    g = {"ckpt": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": SAM3}},
         "load": {"class_type": "LoadVideo", "inputs": {"file": video}},
         "parts": {"class_type": "GetVideoComponents", "inputs": {"video": ["load", 0]}}}
    for j, word in enumerate(words):
        g[f"text{j}"] = {"class_type": "CLIPTextEncode", "inputs": {"text": word, "clip": ["ckpt", 1]}}
        g[f"track{j}"] = {"class_type": "SAM3_VideoTrack",
                          "inputs": {"images": ["parts", 0], "model": ["ckpt", 0], "conditioning": [f"text{j}", 0],
                                     "detection_threshold": 0.5, "max_objects": n_obj, "detect_interval": 1}}
        for k in range(n_obj):
            g[f"m{j}_{k}"] = {"class_type": "SAM3_TrackToMask",
                              "inputs": {"track_data": [f"track{j}", 0], "object_indices": str(k)}}
            g[f"i{j}_{k}"] = {"class_type": "MaskToImage", "inputs": {"mask": [f"m{j}_{k}", 0]}}
            g[f"s{j}_{k}"] = {"class_type": "SaveImage", "inputs": {"images": [f"i{j}_{k}", 0],
                                                                    "filename_prefix": f"{prefix}_w{j}_o{k}"}}
    return g


def matte(shot, take, seed, n_obj=4):
    dest = take.with_name(take.stem + "_matte.npz")
    if dest.exists():
        return dest
    words = ["woman"] + PROPS.get(shot, [])
    name = f"ignore-all_m4matte_{take.name}"
    shutil.copyfile(take, COMFY_INPUT / name)
    outputs, secs = cc.run(track_graph(name, f"ignore-all/m4matte/{take.stem}", words, n_obj), timeout=3600)
    objs = []
    with tempfile.TemporaryDirectory() as tmp:
        for j in range(len(words)):
            for k in range(n_obj):
                ims = outputs.get(f"s{j}_{k}", {}).get("images", [])
                if not ims:
                    continue
                m = np.stack([np.asarray(Image.open(cc.download(im, Path(tmp) / f"{j}_{k}_{i}.png")).convert("L")) > 127
                              for i, im in enumerate(ims)])
                if m.any():
                    objs.append((j, m))
    hx, hy = head_mark(shot, first_frame(shot, take), is_ltx(take))
    women = [m for j, m in objs if j == 0]
    if not women:
        raise SystemExit(f"{take.name}: SAM found no woman")

    def dist(m):  # distance from her head mark to the object's nearest pixel in its first frames
        ys, xs = np.nonzero(m[:5].any(0))
        return np.min((xs - hx) ** 2 + (ys - hy) ** 2) if len(xs) else 1e18
    her = min(women, key=dist).copy()
    grown = ndimage.binary_dilation(her[:10].any(0), iterations=12)
    far = ndimage.distance_transform_edt(~her[:10].any(0))  # px from her, for a prop beyond the 12 (REACH)
    held = []
    for j, m in objs:
        m0 = m[:10].any(0)
        if j == 0 or not m0.any():
            continue
        gap, area = float(far[m0].min()), float(m0.mean())
        if (m0 & grown).any() or (gap <= REACH.get(shot, 0) and area < PROP_MAX):
            held.append(m)
        print(f"  {words[j]!r}: {gap:.0f} px from her, {area:.2%} of the frame, "
              f"{'hers' if held and held[-1] is m else 'not hers'}", flush=True)
    for m in held:
        n = min(len(her), len(m))
        her[:n] |= m[:n]
    np.savez_compressed(dest, masks=np.packbits(her, axis=-1), shape=np.array(her.shape))
    print(f"matte {take.name}: {her.shape}, {len(women)} woman object(s), {len(held)} prop(s) of hers ({secs:.1f} s)",
          flush=True)
    return dest


def load_matte(path):
    z = np.load(path)
    return np.unpackbits(z["masks"], axis=-1)[..., : z["shape"][-1]].astype(bool)


def clean(a, close=11, hole=1500):
    """One frame's matte closed (an 11 px disc) and its holes under 1,500 px filled: SAM's prop masks and hers left
    ragged gaps between them, through which the plate's black band showed round 23's envelopes and 47's cards
    (production log 80). Bigger holes (an arm on a hip) stay open to the plate."""
    c = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_CLOSE,
                         cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close))).astype(bool)
    holes = ndimage.binary_fill_holes(c) & ~c
    lab, n = ndimage.label(holes)
    if n:
        sizes = ndimage.sum(holes, lab, range(1, n + 1))
        c |= np.isin(lab, 1 + np.flatnonzero(sizes < hole))
    return c


LEGS_ONLY = {"7"}  # shots whose matte reaches past her trousers into the stage light beside them


def legs_only(a, im, hem_n=20, pad=3):
    """Below her jacket, her matte cut to the black of her trousers (production log 106). In 7 the footlight by her leg
    glows into SAM's mask of her; laid over the hybrid's darker floor, the glow showed as a pale smear beside her leg.
    The jacket's hem is the lowest row with 20 or more cream pixels (grey 150 or more) in her matte; from 4 rows below
    it, each row keeps only the span of its dark pixels (grey under 60), 3 px either side."""
    grey = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    rows = np.flatnonzero((a & (grey >= 150)).sum(1) >= hem_n)
    if not len(rows):
        return a
    out = a.copy()
    for y in range(rows.max() + 4, a.shape[0]):
        xs = np.flatnonzero(a[y])
        dark = xs[grey[y, xs] < 60]
        if len(dark):
            out[y, xs[(xs < dark.min() - pad) | (xs > dark.max() + pad)]] = False
    return out


def read_frames(video):
    cap, out = cv2.VideoCapture(str(video)), []
    while True:
        ok, im = cap.read()
        if not ok:
            return out
        out.append(im)


def cut_plate(shot, f):
    """The plate a shot frame is cut to, from Codex's cuts.json; the shot's own if it has none."""
    path = PLATES / shot / "cuts.json"
    if not path.exists():
        return shot
    return next(c["plate"] for c in json.load(open(path))["cuts"] if c["first"] <= f <= c["last"])


HYBRID_MANIFEST = M4 / "hybrid/manifest.json"


def cuts51():
    """51's cut list: Codex's four restaged cuts (cuts_r2.json, production log 112), else the eight before them."""
    for name in ("cuts_r2.json", "cuts.json"):
        if (M4 / "51" / name).exists():
            return json.load(open(M4 / "51" / name))


def frame51(f):
    """Blender's frame of 51 at f, by its cut list: the hybrid's beauty where the cut is a hybrid clip (all 1920x1080;
    51/motion mixes 960x540 and 1920x1080), else the cut's own source (the sing plate)."""
    d = cuts51()
    c = next(c for c in d["cuts"] if c["first"] <= f <= c["last"])
    beauty = M4 / "hybrid" / c["plate"] / "beauty" / f"{c['plate']}_{f:03d}.png"
    if beauty.exists():
        return beauty
    if "sources" in d:
        return M4 / d["sources"][c["plate"]] / d["patterns"][c["plate"]].format(frame=f)
    return ROOT / "scratch/livetest/seq51" / f"51_{f:03d}.png"


def hybrid_frame(shot, f):
    """The hybrid's picked composite of the clip that covers shot frame f, if there is one (production log 106): the
    room in its show light, the guests photographic (scripts/m4_hybrid.py; config/picks.json "takes", hyb_<clip>). Her
    takes go over it rather than over Codex's first plate, which has the guests as the people kit drew them."""
    picks = json.load(open(ROOT / "config/picks.json")).get("takes", {})
    for clip, v in json.load(open(HYBRID_MANIFEST)).items():
        if isinstance(v, dict) and v.get("shot") == shot and v["first"] <= f <= v["last"] and f"hyb_{clip}" in picks:
            p = (HD_HYB if HD else ROOT / "assets/gen/m4/hybrid") / clip / picks[f"hyb_{clip}"] / f"{clip}_{f:03d}.png"
            if HD:
                assert p.exists(), f"no HD hybrid frame {p.relative_to(ROOT)}"
            if p.exists():
                return p
    return None


def plate_frame(shot, f):
    hyb = hybrid_frame(shot, f)
    if hyb:
        p = hyb
    elif shot == "51":
        p = frame51(f)
    elif cut_plate(shot, f) == "pov":
        p = PLATES / shot / "pov/motion" / f"{shot}_{f:03d}.png"
    else:  # the newest of Codex's renders of the plate: 50's motion_r2 hides the stand-in from the poster's glass;
        # with --hd the newest at 1080, which may be newer than M4's (12's motion_r3, her shadow: Codex m6_08)
        root = HD_PLATES if HD else PLATES
        newest = sorted(root.joinpath(shot).glob("motion_r[0-9]*"), key=lambda d: int(d.name.split("_r")[1]))
        p = (newest[-1] if newest else root / shot / "motion") / f"{shot}_{f:03d}.png"
    if HD:  # the same plate rendered at 1080 (Codex m6_02), under the same folder names; 51's and the hybrids' are 1080
        if p.is_relative_to(PLATES) and shot != "51":  # 51's sources stay where they are (frame51)
            p = HD_PLATES / p.relative_to(PLATES)
        im = cv2.imread(str(p))
        assert im is not None and im.shape[:2] == (HD_H, HD_W), f"{p}: no 1920x1080 frame"
        return im
    return cv2.resize(cv2.imread(str(p)), (W, H), interpolation=cv2.INTER_CUBIC)


def window(shot, take):
    """The shot frames her take is laid into: not where the shot cuts away to another plate."""
    n = MAP[shot]["frames"]
    if shot == "51":
        return [f for c in cuts51()["cuts"] if c["subject"] == "face" for f in range(c["first"], c["last"] + 1)]
    if is_ltx(take):
        frames = range(1, n + 1)
    else:
        f0, f1 = json.load(open(ROOT / f"config/lipsync_m4_{shot}.json"))["clip"]["shot_frames"]
        frames = range(f0, f1 + 1)
    return [f for f in frames if cut_plate(shot, f) == shot]


def opening(shot, take):
    """29's LongCat takes start at 46: its frames 1-19 are the working LTX take's composite."""
    if shot != "29" or is_ltx(take):
        return None
    pick = json.load(open(ROOT / "config/picks.json")).get("takes", {}).get("m4_29_open", "m4_29_s100")
    return (HD_COMP if HD else COMP) / pick


def codex_matte(take, k):
    """Codex's alpha (0-1, float32) and her colours for the take's frame k, or None if Codex has made no matte."""
    d = CODEX_MATTE / take.stem
    if not (d / "meta.json").exists():
        return None
    a, fg = cv2.imread(str(d / f"a_{k:04d}.png"), cv2.IMREAD_GRAYSCALE), cv2.imread(str(d / f"fg_{k:04d}.png"))
    if a is None or fg is None:
        raise SystemExit(f"{take.stem}: Codex's matte has no frame {k}")
    return a.astype(np.float32) / 255, fg


def comp(shot, take, seed):
    m = load_matte(take.with_name(take.stem + "_matte.npz"))
    frames = read_frames(take)
    codex = (CODEX_MATTE / take.stem / "meta.json").exists()
    out = (HD_COMP if HD else COMP) / take.stem
    if HD:
        assert codex, f"{take.stem}: --hd lays only Codex's mattes"
        up = HD_UP / take.stem
    out.mkdir(parents=True, exist_ok=True)
    inside, head = set(window(shot, take)), opening(shot, take)
    for f in range(1, MAP[shot]["frames"] + 1):
        base = plate_frame(shot, f)
        if head and f < min(inside) and cut_plate(shot, f) == shot:
            base = cv2.imread(str(head / f"{shot}_{f:03d}.png"))
            if base is None:
                raise SystemExit(f"{take.stem}: {head.name} is not composited yet")
        k = take_index(shot, take, f)
        if f in inside and codex and 0 <= k < min(len(frames), len(m)):
            a, im = codex_matte(take, k)
            if is_ltx(take):  # 1280x704 at y 8 of the 1280x720 frame
                full_im = np.zeros((H, W, 3), np.uint8) if HD else base.copy()  # in HD only the matte is used
                full_a = np.zeros((H, W), np.float32)
                full_im[8:712], full_a[8:712] = im, a
                full_im[:8], full_im[712:], full_a[:8], full_a[712:] = im[:8][::-1], im[-8:][::-1], a[:8][::-1], a[-8:][::-1]
                im, a = full_im, full_a
            if HD:  # her from the SeedVR2 frame of the M4 composite, by the matte at 1080 (decisions 55)
                im = cv2.imread(str(up / f"{shot}_{f:03d}.png"))
                assert im is not None and im.shape[:2] == (HD_H, HD_W), f"{up.name}: no 1920x1080 frame {f}"
                a = np.clip(cv2.resize(a, (HD_W, HD_H), interpolation=cv2.INTER_CUBIC), 0, 1)
                disk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * HD_GROW + 1,) * 2)
                a = cv2.GaussianBlur(cv2.dilate(a, disk), (0, 0), HD_FEATHER)
            a = a[..., None]
            base = (base * (1 - a) + im.astype(np.float32) * a).round().clip(0, 255).astype(np.uint8)
        elif f in inside and 0 <= k < min(len(frames), len(m)):
            im, a = frames[k], clean(m[k])
            if shot in LEGS_ONLY:
                a = legs_only(a, im)
            a = a.astype(np.uint8) * 255
            if is_ltx(take):  # 1280x704 at y 8 of the 1280x720 frame
                full_im, full_a = base.copy(), np.zeros((H, W), np.uint8)
                full_im[8:712], full_a[8:712] = cv2.resize(im, (W, 704)), cv2.resize(a, (W, 704))
                for rows, src in ((slice(0, 8), slice(8, 16)), (slice(712, 720), slice(704, 712))):  # mirrored from the take's edge
                    full_im[rows], full_a[rows] = full_im[src][::-1], full_a[src][::-1]
                im, a = full_im, full_a
            a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 1.5).astype(np.float32)[..., None] / 255
            base = (base * (1 - a) + im.astype(np.float32) * a).astype(np.uint8)
        cv2.imwrite(str(out / f"{shot}_{f:03d}.png"), base)
    s = MAP[shot]
    review = (HD_REVIEW if HD else ROOT / "review/m4") / f"{take.stem}_move.mp4"
    review.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", str(out / f"{shot}_%03d.png"),
                    "-ss", f"{s['start_frame'] / 24:.6f}", "-t", f"{s['frames'] / 24:.6f}", "-i", str(SOUND),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(review)], check=True)
    print(f"comp {take.stem}: {out} ({len(inside)} frames laid{', Codex matte' if codex else ''}), {review}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["matte", "comp"])
    ap.add_argument("shots", nargs="*", default=sorted(LIPSYNC | LTX, key=lambda x: int(x)))
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--takes", default="", help="only these takes (stems, comma-separated)")
    ap.add_argument("--hd", action="store_true", help="comp at 1920x1080 for M6 (decisions 55)")
    a = ap.parse_args()
    global HD
    HD = a.hd and a.step == "comp"
    seeds = [int(s) for s in a.seeds.split(",")]
    only = set(filter(None, a.takes.split(",")))
    for shot in a.shots:
        for take, seed in takes(shot, seeds):
            if only and take.stem not in only:
                continue
            if not take.exists():
                print(f"no take {take.name}", flush=True)
                continue
            (matte if a.step == "matte" else comp)(shot, take, seed)


if __name__ == "__main__":
    main()
