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
  comp <clip> --seeds    each take's frames over the beauty (with a 180-degree shutter's blur from its own motion,
                         shutter_frames(); "shutter": 0 in the clip's config for none): LTX's 1280x704 scaled to 1920x1056 and set 12 px down (the
                         8 px it lost top and bottom, at 1.5x; the 12 rows above and below it mirrored from its own edge, not
                         Blender's, which showed CG people there: production log 113), the take inside the people mask grown GROW px and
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
Every other clip (Codex m4_11, production log 101) is planned in config/hybrid.json: its near guests, references, prompts
and keyframes. `plan` makes each key's masks and writes the stills items (hyb_<clip> or hyb_<clip>_k<NNN>, stage hybrid or
hybrid_key; their _far items, stage hybrid_far or hybrid_key_far; a tier is left out where its mask is empty) and the guided
entries, one per segment from a key to the next (hyb_<clip>, hyb_<clip>_p2, ...), each starting from its key's pick and
ending on the next key's, so the pieces meet on the same picture. `comp` joins a clip's segments, the later one taking the
frame they share; --mix picks a seed per segment (written to m<seed>-<seed>-...).
Usage: .venv/bin/python -I scripts/m4_hybrid.py prep 51a [--frame 33]
       .venv/bin/python -I scripts/m4_hybrid.py plan [clip ...]
       .venv/bin/python -I scripts/m4_hybrid.py comp 51a --seeds 100,101 [--mix 100,102] [--hd]
       .venv/bin/python -I scripts/m4_hybrid.py merge hyb_14 s103 owner:s100
       .venv/bin/python -I scripts/m4_hybrid.py warp 22
       .venv/bin/python -I scripts/m4_hybrid.py own 51f --seeds 100     (in scripts/comfy_batch.sh: SAM on the GPU)
       .venv/bin/python -I scripts/m4_hybrid.py follow 55
M6 (decisions 55): `comp --hd` reads each take's frames from SeedVR2's 1920x1056 version
(assets/gen/m6/clips/<segment>/<segment>_s<seed>/, scripts/m6_upscale_jobs.py) instead of the mp4, so the scaling to
1920x1056 below leaves them as they are; everything else as picked (LTX's own outlines still from beside the mp4, and
a carry's "track": "ltx" measured on the mp4's frames, as at M4: production log 141). It
writes to assets/gen/m6/hybrid/<clip>/<tag>/ and its review videos to review/m6/.
Production log 104: "key_warp" in a clip's config makes its later keys from the first pick by Blender's motion (warp());
"key_refs" adds references for one key only; "shutter" sets the room's motion blur (default SHUTTER); "relight"
makes each guest's brightness follow Blender's light between the keys (relight_gains()). Production log 105: "chain"
bends Blender's chain to leave her hand where LTX's does (51c-e, chain_fixed()). Production log 107: "carry" takes the
people of the frames named from key stills or LTX's own calmer frames, moved by Blender's motion (carried()), and writes
to <tag>-carry. Production log 119: "own_matte" (51f) lays LTX's people by their own SAM outline as well as Blender's
(`own <clip> --seeds`, then comp, which writes to <tag>-own). Production log 120: "follow" (55) makes a clip's first
key from the picked composite of the clip whose camera it continues across the cut, each guest moved onto their own
outline (follow()). Production log 122: "near_denoise" sets a clip's near-tier denoise (default 0.75). Production log 121: "edge" [grow, feather] sets a clip's mask edge in comp (default GROW, FEATHER);
with "own_matte" and "carry" together, her outline is carried with her picture where the frame's own outline or
Blender's has her too; LTX's own outline is kept within OWN_NEAR px of Blender's people. Production log 123: a carry
with "track": "ltx" moves its anchors by LTX's own motion (LTXFlow) instead of Blender's, and "settle" σ averages its
positions over σ frames about the joins between LTX's segments. Production log 124: "rigid_after" n, with "track":
"ltx", moves the carry by one homography a step past frame n (LTXFlow), and "plate" (with "own_matte") lays her by
LTX's own outline alone over Codex's plate of the room without her (<clip>/plate/), not over Blender's frame.
Production log 125: under the plate, where SAM's outline and Blender's people both have her and the carried outline
does not, LTX's own frame fills in.
"""
import argparse
import json
import os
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
HD_CLIPS, HD_OUT, HD_REVIEW = ROOT / "assets/gen/m6/clips", ROOT / "assets/gen/m6/hybrid", ROOT / "review/m6"  # comp --hd
if os.environ.get("M6_TEST_DIR"):  # a dry run of --hd on stand-in takes, all under one scratch folder
    HD_CLIPS, HD_OUT, HD_REVIEW = (Path(os.environ["M6_TEST_DIR"]) / d for d in ("clips", "hybrid", "review"))
HD = False
MASKS = ROOT / "assets/gen/stills/m4_masks"
GROW, FEATHER = 8, 6
RIGID_MIN = 800  # LTXFlow: the fewest points of the people's outline (8 px grid) to fit a step's homography to
FILL_MIN = 10  # _comp(): under a "plate", the narrowest gap in the carried outline LTX's own frame fills, px either side
FILL_RAMP = 20  # _comp(): under a "plate", how far the carry fades into LTX's own frame where it misses her, px
OWN_NEAR = 32  # _comp(): how far LTX's own outline ("own_matte") may reach past Blender's people, px
SHUTTER = 0.5  # shutter_frames(): a film camera's 180-degree shutter
CHAIN_MIN, CHAIN_ROWS, CHAIN_TINT = 50, 30, 160  # chain_parts(): the least of a chain part (px); chain_shifts(): the
# rows measured; chain_fixed(): the rows the tint fades over
RELIGHT, RELIGHT_MIN = (0.4, 4.5), 3000  # relight_gains(): the gain's range; the least of a guest that is measured (px)
MAP = {s["id"]: s for s in json.load(open(ROOT / "timing/map.json"))["shots"]}
SOUND = ROOT / "edit/audio/ignore-all-edit-nofallback.wav"
W, H = 1920, 1080


def frames(clip):
    """The clip's beauty frames, within its manifest range: 51b's beauty keeps 295-325 as a handle that the restaged 51
    no longer uses (Codex m4_15, production log 112)."""
    fs = sorted((SRC / clip / "beauty").glob(f"{clip}_*.png"))
    man = SRC / "manifest.json"
    v = json.load(open(man)).get(clip) if man.exists() else None
    if isinstance(v, dict) and "first" in v:
        fs = [p for p in fs if v["first"] <= int(p.stem.split("_")[-1]) <= v["last"]]
    return fs


def grown(mask, px):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    return cv2.dilate(mask, k)


HYB = json.load(open(ROOT / "config/hybrid.json"))
MIN_MASK = 0.002  # a tier whose mask covers less of the frame than this is left out


def prep(clip, frame=None, near_names=None):
    frame = frame or int(frames(clip)[0].stem.split("_")[-1])  # the clip's first frame by default
    if near_names is None:
        if clip in HYB["clips"]:
            near_names = set(HYB["clips"][clip]["near"])
        else:  # 51a: the guests of the item's reference sheets
            item = json.load(open(ROOT / "config/stills.json"))["items"][f"hyb_{clip}"]
            near_names = {r[len("guest_"):-len("_sheet")] for r in item.get("refs", [])}
    names = json.load(open(SRC / clip / "ids.json"))
    ids = cv2.imread(str(SRC / clip / "ids" / f"{clip}_{frame:03d}.png"), cv2.IMREAD_UNCHANGED)
    near_vals = [int(v) for v, n in names.items() if n in near_names]
    assert len(near_vals) == len(near_names), f"{clip}: not every near guest is in ids.json"
    near = grown(np.isin(ids, near_vals).astype(np.uint8) * 255, GROW)
    everyone = grown((ids > 0).astype(np.uint8) * 255, GROW)
    far = np.where(near > 0, 0, everyone).astype(np.uint8)
    MASKS.mkdir(parents=True, exist_ok=True)
    cover = {}
    for name, m in (("near", near), ("far", far)):
        dest = MASKS / f"hyb_{clip}_{frame:03d}_{name}.png"
        cv2.imwrite(str(dest), cv2.merge([m, m, m]))
        cover[name] = float((m > 0).mean())
        print(dest.relative_to(ROOT), f"{cover[name]:.1%} of the frame")
    return cover


def plan(clips):
    """config/hybrid.json → the stills items and guided entries (see the docstring)."""
    sp, cp = ROOT / "config/stills.json", ROOT / "config/clips.json"
    stills, cl = json.load(open(sp)), json.load(open(cp))
    items, guided = stills["items"], cl["guided"]
    fill = {k: HYB[k] for k in ("room", "real", "hand", "owner")}
    for clip in clips or HYB["clips"]:
        c = HYB["clips"][clip]
        fs = frames(clip)
        first, last = int(fs[0].stem.split("_")[-1]), int(fs[-1].stem.split("_")[-1])
        assert c["keys"][0] == first, f"{clip}: the first key must be the clip's first frame, {first}"
        note = f"{clip}: the hybrid (config/hybrid.json; production log 101)"
        comps = []
        for k in c["keys"]:
            cover = prep(clip, k, set(c["near"]))
            base = f"hyb_{clip}" if k == first else f"hyb_{clip}_k{k:03d}"
            beauty = f"assets/gen/blender/m4/hybrid/{clip}/beauty/{clip}_{k:03d}.png"
            mask = f"assets/gen/stills/m4_masks/hyb_{clip}_{k:03d}_{{}}.png"
            comp_item = None
            if c["near"] and cover["near"] >= MIN_MASK:
                refs = list(c["refs"]) + c.get("key_refs", {}).get(str(k), [])  # a guest who only enters later (25)
                subj = c["subject"].get(str(k), c["subject"].get("*"))
                if k != first:  # the first frame's pick as one more reference (production log 100)
                    refs.append(c.get("key_ref_item", {}).get(str(k), f"hyb_{clip}"))  # or a nearer key's pick
                    extra = HYB["key_ref"].format(n=len(refs))
                    subj = subj.replace("{real}", extra + "{real}") if "{real}" in subj else subj + extra
                items[base] = {"stage": "hybrid" if k == first else "hybrid_key", "style": "film", "size": [W, H],
                               "seeds": c["takes"] if k == first or len(c["takes"]) < 4 else c["takes"][:3],
                               "init": beauty, "mask": mask.format("near"), "denoise": c.get("near_denoise", 0.75),
                               **({"refs": refs} if refs else {}), "subject": subj.format(**fill), "for": note}
                comp_item = base
            if cover["far"] >= MIN_MASK:
                items[f"{base}_far"] = {"stage": "hybrid_far" if k == first else "hybrid_key_far", "style": "film",
                                        "size": [W, H], "seeds": [102] if c["near"] else c["takes"],
                                        "init": comp_item or beauty, "mask": mask.format("far"),
                                        "denoise": 0.55, "subject": c.get("far", HYB["far"]), "for": note}
                comp_item = f"{base}_far"
            assert comp_item, f"{clip} {k}: nobody to redraw"
            comps.append(comp_item)
        bounds = c["keys"] + [last]
        for i, k in enumerate(c["keys"]):
            if k == last and i > 0:  # a key on the clip's last frame only ends the segment before it (35: production log 103)
                continue
            length = bounds[i + 1] - k + 1
            n = 8 * -(-(length - 1) // 8) + 1
            e = {"comp": comps[i], "shot": clip, "start": k, "frames": n, "shot_frames": length,
                 "depth": f"assets/gen/blender/m4/hybrid/{clip}/depth", "mask": f"assets/gen/blender/m4/hybrid/{clip}/people",
                 "first_strength": 1.0, "guide_strength": 1.0, "ic_strength": 1.0, "camera": HYB["camera"],
                 "prompt": c["prompt"],
                 "still_sentence": c.get("still", "Nothing passes in front of the camera."), "for": note}
            if i + 1 < len(c["keys"]):
                e["keys"] = [{"comp": comps[i + 1], "frame_idx": length - 1, "strength": 1.0}]
            guided[f"hyb_{clip}" if i == 0 else f"hyb_{clip}_p{i + 1}"] = e
        print(clip, "keys", c["keys"], "→", comps, "segments",
              [(k, bounds[i + 1]) for i, k in enumerate(c["keys"]) if not (k == last and i > 0)])
    sp.write_text(json.dumps(stills, indent=1, ensure_ascii=False) + "\n")
    cp.write_text(json.dumps(cl, indent=1, ensure_ascii=False) + "\n")


def merge(item, parts):
    """One take of a stills item with some people taken from other takes: parts ["s103", "owner:s100", ...], the first the
    base; each name's region (its id at the item's frame, grown GROW + 4 px and feathered FEATHER px) from that take →
    assets/gen/stills/<item>/<item>_s103+owner100.png, for config/picks.json."""
    spec = json.load(open(ROOT / "config/stills.json"))["items"][item]
    m = re.match(r"assets/gen/blender/m4/hybrid/([^/]+)/beauty/\1_(\d+)\.png", spec["init"] if "/" in spec["init"] else
                 json.load(open(ROOT / "config/stills.json"))["items"][spec["init"]]["init"])
    clip, frame = m.group(1), int(m.group(2))
    names = {n: int(v) for v, n in json.load(open(SRC / clip / "ids.json")).items()}
    ids = cv2.imread(str(SRC / clip / "ids" / f"{clip}_{frame:03d}.png"), cv2.IMREAD_UNCHANGED)
    folder = ROOT / "assets/gen/stills" / item
    out = cv2.imread(str(folder / f"{item}_{parts[0]}.png")).astype(np.float32)
    ids = cv2.resize(ids, (out.shape[1], out.shape[0]), interpolation=cv2.INTER_NEAREST)  # FLUX.2's 1920x1072
    tag = parts[0]
    for part in parts[1:]:
        name, take = part.split(":")
        src = cv2.imread(str(folder / f"{item}_{take}.png")).astype(np.float32)
        a = grown((ids == names[name]).astype(np.uint8) * 255, GROW + 4).astype(np.float32) / 255
        a = cv2.GaussianBlur(a, (0, 0), FEATHER)[..., None]
        out = src * a + out * (1 - a)
        tag += f"+{name}{take.lstrip('s')}"
    dest = folder / f"{item}_{tag}.png"
    cv2.imwrite(str(dest), out.round().astype(np.uint8))
    print(dest.relative_to(ROOT))


def edge_parts(m):
    """Only the parts of a people mask that reach the frame's edge, after an opening that cuts thin links: her arm, which
    reaches in from the edge, without the watch on its chain (51c-e: LTX repainted the watch's face green; Blender's is
    kept)."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
    o = cv2.morphologyEx((m > 127).astype(np.uint8), cv2.MORPH_OPEN, k)
    n, lab = cv2.connectedComponents(o)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return (np.isin(lab, list(edge)) & (m > 127)).astype(np.uint8) * 255


def chain_parts(m):
    """51c-e: from Blender's people mask, the arm's part grown GROW px (the composite's own), the chain (the mask's thin
    parts, in components over CHAIN_MIN px and at least 40 px tall, from her fist to the watch's bow) and the watch's
    top row (the largest opened part away from the arm)."""
    mm = (m > 127).astype(np.uint8)
    op = cv2.morphologyEx(mm, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
    arm = grown(edge_parts(m), GROW) > 127
    n, lab, st, _ = cv2.connectedComponentsWithStats((op & ~arm).astype(np.uint8))
    big = [i for i in range(1, n) if st[i, 4] > 2000]
    wy = int(min(st[i, 1] for i in big)) if big else H
    n, lab, st, _ = cv2.connectedComponentsWithStats(((mm > 0) & ~op).astype(np.uint8))
    chain = np.isin(lab, [i for i in range(1, n) if st[i, 4] > CHAIN_MIN and st[i, 3] >= 40])
    chain[wy:] = False
    return arm, chain, wy


def _gold(img):
    """Gold against the curtain's red and the band's black: green over its surroundings' (a 31 px median), in a gold
    hue. 0..1."""
    g = img[..., 1].astype(np.float32) - cv2.medianBlur(img, 31)[..., 1].astype(np.float32)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hue = ((hsv[..., 0] >= 8) & (hsv[..., 0] <= 38) & (hsv[..., 1] > 50)).astype(np.float32)
    return np.clip((g - 12) / 50, 0, 1) * cv2.GaussianBlur(hue, (0, 0), 1.5)  # measuring only: never drawn


def chain_shifts(clip, names, fulls):
    """For each frame, how far LTX's chain leaves her hand from where Blender's does: in Blender's chain's first
    CHAIN_ROWS rows below the arm's part, LTX's gold within 45 px of it, x less Blender's, the median over the rows; a
    5-frame median then a 3-frame mean, gaps filled."""
    d = []
    for name, full in zip(names, fulls):
        arm, chain, wy = chain_parts(cv2.imread(str(SRC / clip / "people" / name), cv2.IMREAD_GRAYSCALE))
        gold = _gold(full) > 0.3
        rows = np.nonzero((chain & ~arm).any(1))[0]  # where the composite hands over from LTX's chain
        v = []
        for y in rows[:CHAIN_ROWS]:
            bx = np.nonzero(chain[y])[0].mean()
            x0 = max(0, int(bx) - 45)
            lx = np.nonzero(gold[y, x0:int(bx) + 46])[0]
            if len(lx):
                v.append(lx.mean() + x0 - bx)
        d.append(float(np.median(v)) if len(v) >= 8 else np.nan)
    d = np.array(d)
    ok = np.isfinite(d)
    d = np.interp(np.arange(len(d)), np.nonzero(ok)[0], d[ok]) if ok.any() else np.zeros(len(d))
    d = np.array([np.median(d[max(0, i - 2):i + 3]) for i in range(len(d))])
    return np.convolve(np.pad(d, 1, mode="edge"), np.ones(3) / 3, "valid")


def chain_tint(clip, names, fulls):
    """The colour LTX's chain has as it leaves her hand less Blender's chain's (BGR, the median over the clip's frames,
    none below 0): LTX's gold over 0.6 within 40 rows and 50 px of the top of Blender's chain; Blender's chain eroded 1 px."""
    d = []
    for name, full in zip(names, fulls):
        m = cv2.imread(str(SRC / clip / "people" / name), cv2.IMREAD_GRAYSCALE)
        arm, chain, wy = chain_parts(m)
        if not chain.any():
            continue
        top = int(np.nonzero(chain.any(1))[0].min())
        bx = int(np.nonzero(chain[top])[0].mean())
        win = np.zeros(chain.shape, bool)
        win[max(0, top - 40):top + 40, max(0, bx - 50):bx + 50] = True
        lg = (_gold(full) > 0.6) & win
        core = cv2.erode(chain.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
        b = cv2.imread(str(SRC / clip / "beauty" / name))
        if lg.sum() >= 30 and core.any():
            d.append(full[lg].mean(0) - b[core].mean(0))
    return np.clip(np.median(d, axis=0), 0, None) if d else np.zeros(3)


def chain_fixed(b, m, shift, tint=None):
    """51c-e: Blender's frame with its chain bent to leave her hand where LTX's does (production log 105), for the
    composite to blend under LTX's arm. LTX threads its own chain through her fingers, and it leaves the hand up to
    18 px from where Blender's chain does, a kink at the join on every swing to the left. Blender's chain (its people
    mask's thin parts, from the fist to the watch's bow) is sheared row by row, `shift` px at the fist to nothing at the
    watch, over the frame with the original painted out (Telea). Being done before the blend, the arm's feathered edge
    cross-fades the two chains where they now meet. LTX's chain is the brighter gold, so `tint` (chain_tint()) is added
    to Blender's at the fist, fading to nothing CHAIN_TINT rows down, where it meets the watch in its own colour."""
    arm, chain, wy = chain_parts(m)
    if not chain.any():
        return b
    top = int(np.nonzero(chain.any(1))[0].min())
    yy = np.arange(H, dtype=np.float32)
    s = 1 - np.clip((yy - top) / max(1, wy - top), 0, 1)
    mx = (np.tile(np.arange(W, dtype=np.float32), (H, 1)) - (np.float32(shift) * s)[:, None]).astype(np.float32)
    my = np.tile(yy[:, None], (1, W))
    al = np.where(chain, m.astype(np.float32) / 255, 0)
    al = cv2.remap(cv2.GaussianBlur(al, (0, 0), 0.6), mx, my, cv2.INTER_LINEAR)[..., None]
    bw = cv2.remap(b, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if tint is not None:
        bw += np.clip(1 - (yy - top) / CHAIN_TINT, 0, 1)[:, None, None] * np.asarray(tint, np.float32)[None, None, :]
    clean = cv2.inpaint(b, cv2.dilate(chain.astype(np.uint8), np.ones((5, 5), np.uint8)) * 255, 5, cv2.INPAINT_TELEA)
    out = np.clip(clean * (1 - al) + bw * al, 0, 255)
    out[wy:] = b[wy:]  # the watch is Blender's as it is
    return out.round().astype(np.uint8)


def segments(clip):
    """The clip's guided entries in order of their first frame: [(id, start)]."""
    g = json.load(open(ROOT / "config/clips.json"))["guided"]
    return sorted(((k, v.get("start", 1)) for k, v in g.items() if v["shot"] == clip and k.startswith("hyb_")),
                  key=lambda s: s[1])


def clip_start(clip):
    """The clip's first frame in edit frames: the shot's start plus the clip's first local frame."""
    man = SRC / "manifest.json"
    if man.exists() and clip in json.load(open(man)):
        return json.load(open(man))[clip]["edit_first"]
    shot = re.match(r"\d+", clip).group()
    first = 1
    cuts = ROOT / "assets/gen/blender/m4/plates" / shot / "cuts.json"
    if cuts.exists():
        first = next((c["first"] for c in json.load(open(cuts))["cuts"] if c.get("plate") == clip), 1)
    return MAP[shot]["start_frame"] + first - 1


def take_frames(path, upscaled=None):
    """The take's frames: in HD SeedVR2's (upscaled None follows HD), else the mp4's own."""
    if HD if upscaled is None else upscaled:  # SeedVR2's frames of the take (M6, decisions 55), as many as the mp4 has
        d = HD_CLIPS / path.parent.name / path.stem
        fs = sorted(d.glob(f"{path.stem}_[0-9][0-9][0-9].png"))
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                                "stream=nb_read_packets", "-of", "csv=p=0", str(path)], capture_output=True, text=True,
                               check=True).stdout.strip().rstrip(","))
        assert len(fs) == n, f"{d}: {len(fs)} upscaled frames, the take has {n}"
        out = [cv2.imread(str(q)) for q in fs]
        assert all(im is not None and im.shape[:2] == (1056, W) for im in out), f"{d}: not all 1920x1056"
        return out
    cap = cv2.VideoCapture(str(path))
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def shutter_frames(clip, beauty, shutter=SHUTTER, whole=False):
    """Codex's hybrid passes are rendered a posed frame at a time, without motion blur, so a fast pan or whip strobes at
    24 fps, and LTX's people, blurred as a camera blurs them, sit in a room that is not (25, 35: production log 104).
    Each beauty frame with the blur of a film camera's shutter open for `shutter` of the frame (180 degrees): the motion
    of each pixel from the optical flow (DIS, at half size, on the frames lifted out of the dark) to the frames either
    side; the frame sampled along that path from -shutter/2 to +shutter/2 of a frame, in steps of 1.5 px or less, only
    the room averaged (the people mask, grown GROW px, is left out and filled by the take). whole: all of the frame
    averaged, for a plate with nobody in it ("plate", production log 124). Yields (path, frame)."""
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

    def lifted(img):
        g = cv2.cvtColor(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g)

    def full(flow):
        return cv2.resize(flow, (W, H), interpolation=cv2.INTER_LINEAR) * 2
    cache = {}

    def load(j):
        if j not in cache:
            img = cv2.imread(str(beauty[j]))
            cache[j] = (img, lifted(img))
        for old in [x for x in cache if x < j - 1]:
            del cache[old]
        return cache[j]
    for i, bp in enumerate(beauty):
        img, g = load(i)
        fwd = full(dis.calc(g, load(i + 1)[1], None)) if i + 1 < len(beauty) else None
        bwd = full(dis.calc(g, load(i - 1)[1], None)) if i else None
        if fwd is None and bwd is None:
            yield bp, img
            continue
        if fwd is None:
            fwd = -bwd
        if bwd is None:
            bwd = -fwd
        if whole:
            room = np.ones(img.shape[:2], np.float32)
        else:
            ppl = cv2.imread(str(SRC / clip / "people" / bp.name), cv2.IMREAD_GRAYSCALE)
            if HYB["clips"].get(clip, {}).get("comp_mask") == "edge":  # 51c-e: the watch and chain are Blender's, and
                ppl = edge_parts(ppl)                                    # blur with the room (production log 105)
            room = (grown((ppl > 127).astype(np.uint8) * 255, GROW) == 0).astype(np.float32)
        speed = np.percentile(np.hypot(fwd[..., 0], fwd[..., 1])[room > 0], 95) if room.any() else 0.0
        n = int(min(64, np.ceil(shutter * speed / 1.5)))
        if n < 2:
            yield bp, img
            continue
        acc = np.zeros(img.shape, np.float32)
        wsum = np.zeros(img.shape[:2], np.float32)
        imf = img.astype(np.float32) * room[..., None]
        for t in np.linspace(-shutter / 2, shutter / 2, n, dtype=np.float32):
            # a moment t later, pixel x shows what is now at x - t*fwd; a moment |t| earlier, what is now at x - |t|*bwd
            v = fwd if t > 0 else bwd
            mx, my = xs - abs(t) * v[..., 0], ys - abs(t) * v[..., 1]
            acc += cv2.remap(imf, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            wsum += cv2.remap(room, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out = np.where(wsum[..., None] > 1e-3, acc / np.maximum(wsum, 1e-3)[..., None], img)
        yield bp, out.round().clip(0, 255).astype(np.uint8)


def _lin(img):
    return (img.astype(np.float32) / 255) ** 2.2


def _srgb(lin):
    return (np.clip(lin, 0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8)


def _luma(lin):
    return lin[..., 0] * 0.0722 + lin[..., 1] * 0.7152 + lin[..., 2] * 0.2126  # BGR


def relight_gains(clip, names, parts, lo=RELIGHT[0], hi=RELIGHT[1]):
    """LTX sees only Codex's depth, never the light, so between two keys it keeps its own light: it cannot snap the
    crowd's spotlight on at 35's frame 135 ("three spotlights snap on one by one", the brief) or follow a lamp, and it
    drifts (production log 104). Per guest (Codex's ids, eroded 4 px, at least RELIGHT_MIN px), per frame, in linear
    light: the brightness LTX gives them, B_ltx, and Blender's, B_blender. Within a segment from key A to key B, the
    brightness wanted is the key's carried by Blender's change since it, B_ltx(A) * B_blender(t) / B_blender(A), and
    likewise from B, mixed by the frame's place between them (from A alone when the segment does not end on a key);
    the gain is that over B_ltx (smoothed over 2 frames, so LTX's flicker is not followed), within lo..hi.
    Returns {frame: {id: gain}}."""
    g_all = json.load(open(ROOT / "config/clips.json"))["guided"]
    wins = []
    for cid, st in segments(clip):
        e = g_all[cid]
        wins.append((st, st + e["shot_frames"] - 1, bool(e.get("keys"))))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    fs = [int(Path(n).stem.split("_")[-1]) for n in names]
    lb, lg = {}, {}
    for name, f in zip(names, fs):
        ids = cv2.imread(str(SRC / clip / "ids" / name), cv2.IMREAD_UNCHANGED)
        bl = _luma(_lin(cv2.imread(str(SRC / clip / "beauty" / name))))
        start, gen = [p for p in parts if p[0] <= f][-1]
        gl = np.zeros((H, W), np.float32)
        gl[12:1068] = _luma(_lin(cv2.resize(gen[min(f - start, len(gen) - 1)], (W, 1056), interpolation=cv2.INTER_AREA)))
        for v in np.unique(ids):
            if v == 0:
                continue
            m = cv2.erode((ids == v).astype(np.uint8), k) > 0
            m[:12] = m[1068:] = False
            if m.sum() >= RELIGHT_MIN:
                lb[(int(v), f)], lg[(int(v), f)] = float(bl[m].mean()), float(gl[m].mean())
    out = {f: {} for f in fs}
    vals = {v for v, _ in lb}
    for a, b, keyed in wins:
        seg = [f for f in fs if a <= f <= b and (f < b or not keyed)]  # the end key's frame is the next segment's
        for v in vals:
            have = [f for f in seg if (v, f) in lg]
            if not have:
                continue
            raw = np.array([lg[(v, f)] for f in have])
            sm = np.array([np.average(raw[max(0, i - 2):i + 3], weights=np.exp(-0.5 * (np.arange(max(0, i - 2), min(len(raw), i + 3)) - i) ** 2 / 4)) for i in range(len(raw))])
            for f, g_s in zip(have, sm):
                est, wts = [], []
                for key, w in ((a, 1 - (f - a) / max(1, b - a) if keyed else 1.0), (b, (f - a) / max(1, b - a) if keyed else 0.0)):
                    if w > 0 and (v, key) in lg and lb[(v, key)] > 1e-5:
                        est.append(lg[(v, key)] * lb[(v, f)] / lb[(v, key)])
                        wts.append(w)
                if est and g_s > 1e-5:
                    out[f][v] = float(np.clip(np.average(est, weights=wts) / g_s, lo, hi))
    return out


def relit(g, ids, gains):
    """LTX's frame (1920x1056, set 12 px down) with each guest's gain over their own region (grown 2 px, feathered 3 px:
    any wider and the room LTX draws round them, which the composite keeps for GROW px, lights up in a halo), blended
    where they meet; 1 elsewhere."""
    if not gains:
        return g
    num = np.zeros((H, W), np.float32)
    den = np.zeros((H, W), np.float32)
    for v, gain in gains.items():
        a = cv2.GaussianBlur(grown((ids == v).astype(np.uint8) * 255, 2).astype(np.float32) / 255, (0, 0), 3)
        num += gain * a
        den += a
    gm = np.where(den > 1e-3, num / np.maximum(den, 1e-3), 1.0)[12:1068]
    gm = gm * np.minimum(den[12:1068], 1.0) + 1.0 * (1 - np.minimum(den[12:1068], 1.0))
    return _srgb(_lin(g) * gm[..., None])


class BlenderFlow:
    """DIS optical flow between Codex's beauty frames of a clip (lifted out of the dark, at half size, as in
    shutter_frames()), at full size and cached: flow(a, b)[y, x] is where the pixel at (x, y) of frame a is in frame b."""

    def __init__(self, clip):
        self.clip = clip
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.g, self.f = {}, {}

    def lifted(self, f):
        if f not in self.g:
            img = cv2.imread(str(SRC / self.clip / "beauty" / f"{self.clip}_{f:03d}.png"))
            g = cv2.cvtColor(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            self.g[f] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g)
        return self.g[f]

    def flow(self, a, b, keep=True):
        if (a, b) in self.f:
            return self.f[(a, b)]
        fl = cv2.resize(self.dis.calc(self.lifted(a), self.lifted(b), None), (W, H), interpolation=cv2.INTER_LINEAR) * 2
        if keep:
            self.f[(a, b)] = fl
        return fl

    def forget(self):
        self.f.clear()


class LTXFlow(BlenderFlow):
    """As BlenderFlow, but between LTX's own frames of the clip (picture(f) → 1920x1080), for a carry that follows where
    LTX puts the people rather than where Blender's stand-ins are ("track": "ltx"; 51f, production log 123). starts:
    where each of LTX's segments after the first begins, the joins carried() can settle ("settle"). With rigid_after
    (a carry's "rigid_after"), each step between neighbouring frames past that frame is one homography, fitted (RANSAC,
    3 px) to the DIS field over LTX's own outline of the people at the step's first frame (outline(f), eroded 4 px off
    its edge): their motion as a whole, the push-in and the sway, without LTX redrawing them as they go (51f's sleeve
    drawn shorter and its cuff broader from 241 to 265, production log 124). Where too little of them is in frame to
    fit (fewer than RIGID_MIN points of the 8 px grid: her sleeve leaving the frame), the step before's homography
    again, so they go on as they were moving; Blender's own motion only if there is none."""

    def __init__(self, clip, picture, starts=(), outline=None, rigid_after=None):
        super().__init__(clip)
        self.picture = picture
        self.starts = tuple(starts)
        self.outline, self.rigid_after = outline, rigid_after
        self.blender = BlenderFlow(clip) if rigid_after is not None else None
        self.fits, self.homs = {}, {}

    def flow(self, a, b, keep=True):
        if self.rigid_after is None or abs(a - b) != 1 or max(a, b) <= self.rigid_after:
            return super().flow(a, b, keep)
        if (a, b) not in self.fits:
            m = cv2.erode(self.outline(a).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
            ys_, xs_ = np.nonzero(m[4::8, 4::8])
            h = None
            if len(xs_) >= RIGID_MIN:
                d = super().flow(a, b, keep=False)
                pts = np.stack([xs_ * 8 + 4, ys_ * 8 + 4], 1).astype(np.float32)
                h, _ = cv2.findHomography(pts, pts + d[pts[:, 1].astype(int), pts[:, 0].astype(int)], cv2.RANSAC, 3.0)
            if h is None:  # the step before (one frame nearer the anchor side the chain comes from), if fitted
                s_ = 1 if a > b else -1
                h = self.homs.get((a - s_, b - s_))
            if h is None:
                self.fits[(a, b)] = self.blender.flow(a, b, keep=False)
            else:
                self.homs[(a, b)] = h
                xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
                q = np.stack([xs, ys, np.ones_like(xs)], -1) @ h.T.astype(np.float32)
                self.fits[(a, b)] = np.stack([q[..., 0] / q[..., 2] - xs, q[..., 1] / q[..., 2] - ys], -1)
        return self.fits[(a, b)]

    def lifted(self, f):
        if f not in self.g:
            g = cv2.cvtColor(cv2.resize(self.picture(f), (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            self.g[f] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g)
        return self.g[f]


def key_image(clip, k):
    """The picture LTX was given at key k (plan(): the _far item's pick where there is one, else the near item's), at
    1920x1080 like Codex's frames."""
    stills = json.load(open(ROOT / "config/stills.json"))["items"]
    picks = json.load(open(ROOT / "config/picks.json"))["stills"]
    base = f"hyb_{clip}" if k == int(frames(clip)[0].stem.split("_")[-1]) else f"hyb_{clip}_k{k:03d}"
    item = f"{base}_far" if f"{base}_far" in stills and f"{base}_far" in picks else base
    img = cv2.imread(str(ROOT / "assets/gen/stills" / item / f"{picks[item]}.png"))
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)


def hand_pictures(clip, spec):
    """config/hybrid.json "hand" (51f, M6 only; human interventions 58): her hand on its key still, as three 1920x1080
    pictures for carried(): the key itself, the hand's alpha (skin, nails and the chain's loops on it, inside "box" and on
    the fingers' side of the "wrist" line [x, y, dx, dy] (a point and the forearm's direction), the chain below
    "chain_below" and the key's own curtain left out; its own edge soft over 1 px, the wrist cut faded over 10 px), and the zone round it ("zone"
    px), where her outline is the hand's alone."""
    from scipy import ndimage
    k = key_image(clip, spec["anchor"])
    hsv = cv2.cvtColor(k, cv2.COLOR_BGR2HSV)
    skin = (hsv[..., 0] < 25) & (hsv[..., 1] > 30) & (hsv[..., 1] < 175) & (hsv[..., 2] > 120)
    nails = ((hsv[..., 0] < 10) | (hsv[..., 0] > 168)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 70)
    gold = (hsv[..., 0] >= 12) & (hsv[..., 0] <= 32) & (hsv[..., 1] > 90) & (hsv[..., 2] > 60)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    x0, y0, x1, y1 = spec["box"]
    wx, wy, dx, dy = spec["wrist"]
    d = ((xx - wx) * dx + (yy - wy) * dy) / float(np.hypot(dx, dy))  # px past the wrist line, toward the fingers
    hand = (skin | nails | (gold & (yy < spec["chain_below"]))) & (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1) & (d > -6)
    hand = cv2.morphologyEx(hand.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(hand)
    hand = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    hand = cv2.morphologyEx(hand, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    hand = ndimage.binary_fill_holes(hand).astype(np.uint8)
    hand = cv2.morphologyEx(hand, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    # the key's own curtain (dark red, value about 61) left out, where filling the outline took it in: between the
    # fingers, in the chain's gaps and under the palm, where it showed over the plate's brighter curtain as a dark blob
    curtain = (hsv[..., 2] < 85) & ((hsv[..., 0] < 10) | (hsv[..., 0] > 168))
    alpha = cv2.GaussianBlur((hand & ~curtain).astype(np.float32), (0, 0), 1.0) * np.clip(d / 10, 0, 1)
    z = spec.get("zone", 30)
    zone = cv2.GaussianBlur(cv2.dilate(hand, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * z + 1,) * 2)).astype(np.float32),
                            (0, 0), 4) * np.clip(d / 12, 0, 1)
    pic = lambda a: np.repeat((a * 255).round().astype(np.uint8)[..., None], 3, 2)
    return k, pic(alpha), pic(zone)


def people_luma(clip, f):
    """Blender's people at frame f, their mean brightness in linear light (the people mask eroded 4 px)."""
    m = cv2.erode((cv2.imread(str(SRC / clip / "people" / f"{clip}_{f:03d}.png"), cv2.IMREAD_GRAYSCALE) > 127)
                  .astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    if m.sum() < RELIGHT_MIN:
        return None
    return float(_luma(_lin(cv2.imread(str(SRC / clip / "beauty" / f"{clip}_{f:03d}.png"))))[m].mean())


def blur_along(img, fwd, bwd, shutter=SHUTTER):
    """img averaged along each pixel's own motion over `shutter` of a frame (as shutter_frames() does the room)."""
    speed = np.percentile(np.hypot(fwd[..., 0], fwd[..., 1]), 95)
    n = int(min(64, np.ceil(shutter * speed / 1.5)))
    if n < 2:
        return img
    xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    acc = np.zeros(img.shape, np.float32)
    imf = img.astype(np.float32)
    for t in np.linspace(-shutter / 2, shutter / 2, n, dtype=np.float32):
        v = fwd if t > 0 else bwd
        acc += cv2.remap(imf, xs - abs(t) * v[..., 0], ys - abs(t) * v[..., 1], cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_REPLICATE)
    return (acc / n).round().clip(0, 255).astype(np.uint8)


def rigid_track(clip, anchor, a0, a1, smooth=2.0):
    """The clip's people as one rigid surface: for each frame in a0..a1, the homography from its coordinates to the
    anchor's, found by ECC on Blender's beauty over the people's mask at the anchor (dilated 4 px, so their outline
    against the room counts), at half size, each frame started from the one before, outward from the anchor; then
    smoothed over time (a Gaussian of `smooth` frames). Production log 107: 22's owner, where one DIS step from a frame
    to the anchor smeared the curls at the head's edge and composed steps drifted 4 grey levels."""
    def gray(f):
        g = cv2.cvtColor(cv2.imread(str(SRC / clip / "beauty" / f"{clip}_{f:03d}.png")), cv2.COLOR_BGR2GRAY)
        return cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    m = cv2.imread(str(SRC / clip / "people" / f"{clip}_{anchor:03d}.png"), cv2.IMREAD_GRAYSCALE) > 127
    m = cv2.dilate(m.astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    m = cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
    ref = gray(anchor)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
    half, full = np.diag([0.5, 0.5, 1.0]), np.diag([2.0, 2.0, 1.0])
    out = {anchor: np.eye(3)}
    for step in (1, -1):
        w = np.eye(3, dtype=np.float32)
        for f in range(anchor + step, (a1 if step > 0 else a0) + step, step):
            _, w = cv2.findTransformECC(gray(f), ref, w.copy(), cv2.MOTION_HOMOGRAPHY, crit, m, 5)
            h = full @ w.astype(np.float64) @ half
            out[f] = h / h[2, 2]
    fs = sorted(out)
    p = np.array([out[f].ravel() for f in fs])
    r = int(3 * smooth)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / smooth) ** 2)
    k /= k.sum()
    if len(fs) > 2 * r + 1:
        p = np.stack([np.convolve(np.pad(p[:, j], r, mode="reflect"), k, mode="valid") for j in range(9)], 1)
    return {f: (p[i].reshape(3, 3) / p[i][8]) for i, f in enumerate(fs)}


def carried(clip, spec, anchors, fl):
    """config/hybrid.json "carry" (production log 107): where LTX cannot hold the people (3 and 35's fast camera, 22's
    curls redrawn segment by segment), their pictures are taken instead from anchors, each moved to the frame by
    Blender's own motion, so they move exactly as Codex's people and the room do. spec: {"frames": [first, last],
    "anchors": [["key", k] | ["ltx", f], ...], "flow": "direct" | "chain", "blur": bool}. An anchor is a key's still
    (key_image()) or LTX's own frame; each frame mixes the nearest anchor on either side by its place between them,
    each only where its frame shows the pixel, and LTX's own frame where neither does.
    "direct": DIS from the frame to the anchor in one step (slow shots: 22); "chain": frame by frame, the steps composed
    (fast ones). Each anchor's picture is brought to Blender's light at the frame (people_luma(), within 0.5-2), and
    with "blur" the result gets the shutter's blur from the people's own motion. Returns get(frame) → 1920x1080 image,
    made when asked (22's 382 frames would not fit in memory at once). With "rigid": true (one anchor), the anchor's
    people are moved instead as one rigid surface (rigid_track()) and laid only inside their outline, over the frame's
    own room (22's owner: his curls held still, where DIS across the plain curtain broke the room up). With "inside":
    true, what each anchor's frame shows ramps from 0 at its edge to 1 40 px in, never softened outward, and LTX's own
    frame fills only what neither anchor shows (without it, where one anchor runs out of picture, LTX's own frame took
    that anchor's share of the mix: 51f's push-in, production log 121). fl is BlenderFlow, or LTXFlow for a span with
    "track": "ltx" (_comp()). With LTXFlow and "settle": σ, the carried positions within 3σ frames of a
    join between LTX's segments are averaged over time (Gaussian, σ frames), each anchor's chain run on 3σ frames past
    its own span so the average is never one-sided: LTX changes speed at a join from one frame to the next (51f: 14 px a
    frame against Blender's motion to 241, none after), and the carry otherwise follows that hitch."""
    xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    a0, a1 = spec["frames"]
    at = sorted(f for _, f in spec["anchors"])
    lum = {f: people_luma(clip, f) for f in at}
    if spec.get("rigid"):
        # One anchor, its people moved as one rigid surface (rigid_track()) and laid only inside their outline at the
        # frame, where the anchor's people, so moved, cover it too; the frame's own picture (the room) everywhere else.
        (a,) = at
        hs = rigid_track(clip, a, a0, a1)
        def ppl(f):
            return cv2.imread(str(SRC / clip / "people" / f"{clip}_{f:03d}.png"), cv2.IMREAD_GRAYSCALE) > 127
        pa = cv2.erode(ppl(a).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(np.float32)
        first, last = (int(frames(clip)[i].stem.split("_")[-1]) for i in (0, -1))

        def get_rigid(f, own):
            p = np.stack([xs, ys, np.ones_like(xs)], -1) @ hs[f].T.astype(np.float32)
            mx, my = (p[..., 0] / p[..., 2]).astype(np.float32), (p[..., 1] / p[..., 2]).astype(np.float32)
            img = cv2.remap(anchors[a], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            lf = people_luma(clip, f)
            gain = float(np.clip(lf / lum[a], 0.5, 2.0)) if lf and lum[a] else 1.0
            if abs(gain - 1) > 0.01:
                img = _srgb(_lin(img) * gain)
            alpha = cv2.remap(pa, mx, my, cv2.INTER_LINEAR) * ppl(f)
            alpha = cv2.GaussianBlur(alpha, (0, 0), 1.0)[..., None]
            out = (img.astype(np.float32) * alpha + own.astype(np.float32) * (1 - alpha)).round().clip(0, 255)
            out = out.astype(np.uint8)
            if spec.get("blur"):
                fwd = fl.flow(f, f + 1, keep=False) if f < last else -fl.flow(f, f - 1, keep=False)
                bwd = fl.flow(f, f - 1, keep=False) if f > first else -fwd
                out = blur_along(out, fwd, bwd, HYB["clips"][clip].get("shutter", SHUTTER))
            return out
        return get_rigid
    maps = {}  # (frame, anchor) -> (mx, my): where each pixel of the frame is in the anchor's frame
    settle = spec.get("settle") if getattr(fl, "starts", ()) else None
    reach = 3 * settle if settle else 0
    for a in at:
        near = [f for f in range(a0, a1 + 1) if (f >= a and not any(a < b <= f for b in at))
                or (f <= a and not any(f <= b < a for b in at))]
        if reach:  # past the span, only for settling below
            lo_, hi_ = min(near), max(near)
            c0, c1 = (int(frames(clip)[i].stem.split("_")[-1]) for i in (0, -1))
            near = sorted({*near, *(f for f in range(lo_ - reach, hi_ + reach + 1) if c0 <= f <= c1)})
        if spec.get("flow") == "direct":
            for f in near:
                maps[(f, a)] = None  # made in get()
            continue
        for direction in (1, -1):  # outward from the anchor, each step composed with the one before
            mx, my, prev = xs, ys, a
            for f in sorted((f for f in near if (f - a) * direction > 0), key=lambda f: abs(f - a)):
                d = fl.flow(f, prev)
                mx, my = (cv2.remap(mx, xs + d[..., 0], ys + d[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE),
                          cv2.remap(my, xs + d[..., 0], ys + d[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
                maps[(f, a)], prev = (mx, my), f
            if a0 <= a <= a1:
                maps[(a, a)] = (xs, ys)
    if reach:
        span = {a: [f for f in range(a0, a1 + 1) if (f >= a and not any(a < b <= f for b in at))
                    or (f <= a and not any(f <= b < a for b in at))] for a in at}
        ks = np.arange(-reach, reach + 1)
        g = np.exp(-0.5 * (ks / settle) ** 2)
        settled = {}
        for (f, a), m in maps.items():
            if m is None or f not in span[a] or not any(abs(f - j) <= reach for j in fl.starts):
                continue
            have = [(k, w) for k, w in zip(ks, g) if maps.get((f + k, a)) is not None]
            tot = sum(w for _, w in have)
            settled[(f, a)] = tuple((sum(w * maps[(f + k, a)][i] for k, w in have) / tot).astype(np.float32) for i in (0, 1))
        maps = {fa: m for fa, m in maps.items() if fa[0] in span[fa[1]]}  # the runs past each span dropped
        maps.update(settled)
        print(f"{clip}: {len(settled)} carried positions settled about the joins at {list(fl.starts)}", flush=True)
    first, last = (int(frames(clip)[i].stem.split("_")[-1]) for i in (0, -1))

    def get(f, own, pics=None, plain=False):
        """own: LTX's frame, for whatever no anchor sees (a guest coming in at the frame's edge). pics: other pictures of
        the anchors moved the same way (51f: her SAM outline at each anchor, production log 121), with plain: no
        relighting and no blur."""
        src = anchors if pics is None else pics
        lo = [a for a in at if a <= f and (f, a) in maps]
        hi = [a for a in at if a >= f and (f, a) in maps]
        use = sorted({*(lo[-1:]), *(hi[:1])})
        wts = [1.0] if len(use) == 1 else [(use[1] - f) / (use[1] - use[0]), (f - use[0]) / (use[1] - use[0])]
        lf = people_luma(clip, f)
        acc = np.zeros((H, W, 3), np.float32)
        wsum = np.zeros((H, W), np.float32)
        any_seen = np.zeros((H, W), np.float32)
        for a, w in zip(use, wts):
            if maps[(f, a)] is None:
                d = fl.flow(f, a, keep=False) if f != a else np.zeros((H, W, 2), np.float32)
                mx, my = xs + d[..., 0], ys + d[..., 1]
            else:
                mx, my = maps[(f, a)]
            img = cv2.remap(src[a], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            gain = float(np.clip(lf / lum[a], 0.5, 2.0)) if lf and lum[a] and not plain else 1.0
            if spec.get("inside"):  # a ramp inward from the anchor's frame edge (51f: production log 121)
                edge = np.minimum(np.minimum(mx, W - 1 - mx), np.minimum(my, H - 1 - my))
                seen = np.clip((edge - 2) / 40, 0, 1).astype(np.float32)
                any_seen = np.maximum(any_seen, seen)
                seen = seen * w
            else:
                seen = ((mx >= 2) & (mx <= W - 3) & (my >= 2) & (my <= H - 3)).astype(np.float32)
                seen = cv2.GaussianBlur(seen, (0, 0), 4) * w  # what the anchor's frame shows, softly
            acc += seen[..., None] * (_srgb(_lin(img) * gain).astype(np.float32) if abs(gain - 1) > 0.01
                                      else img.astype(np.float32))
            wsum += seen
        cover = (any_seen if spec.get("inside") else np.minimum(wsum, 1.0))[..., None]
        eps = 1e-6 if spec.get("inside") else 1e-3
        img = (acc / np.maximum(wsum, eps)[..., None] * cover + own.astype(np.float32) * (1 - cover))
        img = img.round().clip(0, 255).astype(np.uint8)
        if spec.get("blur") and not plain:
            fwd = fl.flow(f, f + 1, keep=False) if f < last else -fl.flow(f, f - 1, keep=False)
            bwd = fl.flow(f, f - 1, keep=False) if f > first else -fwd
            img = blur_along(img, fwd, bwd, HYB["clips"][clip].get("shutter", SHUTTER))
        return img
    fl.forget()  # the chain's steps are composed into the maps now
    return get


def warp(clip):
    """config/hybrid.json "key_warp" (22: production log 104): instead of a redraw at each later key, the first frame's
    pick carried to that frame by Blender's own motion, so the hair and face stay the same picture all through a long,
    nearly still shot. The optical flow (DIS) from the key's beauty frame back to the first's, both lifted out of the
    dark, moves the first pick's pixels; inside the key frame's people mask (grown GROW px, feathered FEATHER px) the
    moved pick, outside it the key frame's beauty → assets/gen/stills/<key item>/<key item>_warp.png, to name in
    config/picks.json."""
    c = HYB["clips"][clip]
    stills = json.load(open(ROOT / "config/stills.json"))["items"]
    picks = json.load(open(ROOT / "config/picks.json"))["stills"]
    first = int(frames(clip)[0].stem.split("_")[-1])
    base = f"hyb_{clip}_far" if f"hyb_{clip}_far" in stills else f"hyb_{clip}"
    src = cv2.resize(cv2.imread(str(ROOT / "assets/gen/stills" / base / f"{picks[base]}.png")), (W, H),
                     interpolation=cv2.INTER_CUBIC)

    def lifted(f):
        g = cv2.cvtColor(cv2.imread(str(SRC / clip / "beauty" / f"{clip}_{f:03d}.png")), cv2.COLOR_BGR2GRAY)
        return cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(g)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    g0 = lifted(first)
    xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    for k in c["keys"]:
        if k == first:
            continue
        item = f"hyb_{clip}_k{k:03d}_far" if f"hyb_{clip}_k{k:03d}_far" in stills else f"hyb_{clip}_k{k:03d}"
        flow = dis.calc(lifted(k), g0, None)
        moved = cv2.remap(src, xs + flow[..., 0], ys + flow[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        b = cv2.imread(str(SRC / clip / "beauty" / f"{clip}_{k:03d}.png"))
        m = cv2.imread(str(SRC / clip / "people" / f"{clip}_{k:03d}.png"), cv2.IMREAD_GRAYSCALE)
        a = cv2.GaussianBlur(grown((m > 127).astype(np.uint8) * 255, GROW).astype(np.float32) / 255, (0, 0), FEATHER)[..., None]
        out = (moved * a + b * (1 - a)).round().astype(np.uint8)
        dest = ROOT / "assets/gen/stills" / item / f"{item}_warp.png"
        dest.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(dest), cv2.resize(out, (W, 1072), interpolation=cv2.INTER_AREA))  # FLUX.2's size, as a pick
        print(f"{clip} key {k}: {base}'s pick moved by the flow, mean {np.hypot(flow[..., 0], flow[..., 1])[m > 127].mean():.1f} px"
              f" on the people → {dest.relative_to(ROOT)}")


def follow(clip):
    """config/hybrid.json "follow" (55; human interventions 44): a clip that continues another's camera across a cut
    ({"clip": "54", "frame": 300}) takes its first key from that clip's picked composite at that frame instead of a
    redraw, so a guest seen on both sides of the cut is the same picture. Each figure in this clip's ids at its first
    frame that the other clip's ids name too is moved from there onto its outline here: an affine transform found by
    ECC between the two id masks (blurred 4 px), started from their centroids and areas. Inside the figure's mask here
    (grown GROW px, feathered FEATHER px) the moved composite, outside it this clip's beauty frame →
    assets/gen/stills/<first key item>/<item>_follow<clip>.png, to name in config/picks.json."""
    spec = HYB["clips"][clip]["follow"]
    other, of = spec["clip"], spec["frame"]
    stills = json.load(open(ROOT / "config/stills.json"))["items"]
    picks = json.load(open(ROOT / "config/picks.json"))
    first = int(frames(clip)[0].stem.split("_")[-1])
    item = f"hyb_{clip}_far" if f"hyb_{clip}_far" in stills else f"hyb_{clip}"
    src = cv2.imread(str(OUT / other / picks["takes"][f"hyb_{other}"] / f"{other}_{of:03d}.png"))
    out = cv2.imread(str(SRC / clip / "beauty" / f"{clip}_{first:03d}.png")).astype(np.float32)
    ids_here = cv2.imread(str(SRC / clip / "ids" / f"{clip}_{first:03d}.png"), cv2.IMREAD_UNCHANGED)
    ids_there = cv2.imread(str(SRC / other / "ids" / f"{other}_{of:03d}.png"), cv2.IMREAD_UNCHANGED)
    names_here = json.load(open(SRC / clip / "ids.json"))
    names_there = {n: int(v) for v, n in json.load(open(SRC / other / "ids.json")).items()}
    moved_any = False
    for v, name in names_here.items():
        here = (ids_here == int(v)).astype(np.uint8)
        there = (ids_there == names_there.get(name, -1)).astype(np.uint8)
        if here.sum() < 500 or there.sum() < 500:
            continue
        # warp maps this clip's pixel (x, y) to the other clip's: start from the masks' centroids and areas
        mh, mt = cv2.moments(here, True), cv2.moments(there, True)
        k = (mt["m00"] / mh["m00"]) ** 0.5
        ch, ct = (mh["m10"] / mh["m00"], mh["m01"] / mh["m00"]), (mt["m10"] / mt["m00"], mt["m01"] / mt["m00"])
        warp = np.array([[k, 0, ct[0] - k * ch[0]], [0, k, ct[1] - k * ch[1]]], np.float32)
        tmpl = cv2.GaussianBlur(here.astype(np.float32), (0, 0), 4)  # ECC: tmpl(x) ~ img(warp(x))
        img = cv2.GaussianBlur(there.astype(np.float32), (0, 0), 4)
        _, warp = cv2.findTransformECC(tmpl, img, warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
        moved = cv2.warpAffine(src, warp, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                               borderMode=cv2.BORDER_REPLICATE)
        fit = cv2.warpAffine(there, warp, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
        iou = (fit & here).sum() / max((fit | here).sum(), 1)
        al = cv2.GaussianBlur(grown(here * 255, GROW).astype(np.float32) / 255, (0, 0), FEATHER)[..., None]
        out = moved * al + out * (1 - al)
        moved_any = True
        print(f"{clip} {name}: from {other} at {of}, scale {k:.3f}, shift ({warp[0, 2]:+.1f}, {warp[1, 2]:+.1f}) px, "
              f"outlines overlap {iou:.3f} after the move")
    assert moved_any, f"{clip}: nobody in both {clip} at {first} and {other} at {of}"
    dest = ROOT / "assets/gen/stills" / item / f"{item}_follow{other}.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(dest), cv2.resize(out.round().astype(np.uint8), (W, 1072), interpolation=cv2.INTER_AREA))
    print(f"{clip} key {first}: {dest.relative_to(ROOT)}")


def own(clip, seeds):
    """config/hybrid.json "own_matte" (51f; human interventions 43): where LTX draws the person a little off Blender's
    outline (51f: her arm lower, her body further left), a mask of Blender's people alone slices LTX's person, a straight
    cut along the sleeve and half a hand. SAM 3.1 tracks the woman in each of the clip's LTX takes (of the women it finds,
    the one that overlaps Blender's people most in the take's first frame) → <take>_matte.npz beside the take (1280x704,
    packed as scripts/m4_composite.py packs hers), for _comp() to lay LTX's people by their own outline as well as
    Blender's. Needs the GPU (run inside scripts/comfy_batch.sh); existing mattes are skipped."""
    import shutil
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import m4_composite as C
    from PIL import Image
    for cid, start in segments(clip):
        for s in seeds:
            take = CLIPS / cid / f"{cid}_s{s}.mp4"
            dest = take.with_name(take.stem + "_matte.npz")
            if not take.exists() or dest.exists():
                continue
            name = f"ignore-all_hybmatte_{take.name}"
            shutil.copyfile(take, C.COMFY_INPUT / name)
            outputs, secs = C.cc.run(C.track_graph(name, f"ignore-all/hybmatte/{take.stem}", ["woman"], 4), timeout=3600)
            women = []
            with tempfile.TemporaryDirectory() as tmp:
                for k in range(4):
                    ims = outputs.get(f"s0_{k}", {}).get("images", [])
                    if ims:
                        m = np.stack([np.asarray(Image.open(C.cc.download(im, Path(tmp) / f"{k}_{i}.png")).convert("L")) > 127
                                      for i, im in enumerate(ims)])
                        if m.any():
                            women.append(m)
            if not women:
                raise SystemExit(f"{take.name}: SAM found no woman")
            bm = cv2.imread(str(SRC / clip / "people" / f"{clip}_{start:03d}.png"), cv2.IMREAD_GRAYSCALE)[12:1068]
            bm = cv2.resize(bm, (women[0].shape[2], women[0].shape[1]), interpolation=cv2.INTER_NEAREST) > 127
            her = max(women, key=lambda m: int((m[0] & bm).sum()))
            np.savez_compressed(dest, masks=np.packbits(her, axis=-1), shape=np.array(her.shape))
            print(f"own {take.name}: {her.shape}, {len(women)} woman object(s), the chosen one {int((her[0] & bm).sum())} px "
                  f"on Blender's people at {start} ({secs:.1f} s)", flush=True)


def comp(clip, seeds, mix=None):
    with tempfile.TemporaryDirectory(dir=ROOT / "scratch") as btmp:  # on disk: /tmp is RAM here
        shutter = HYB["clips"].get(clip, {}).get("shutter", SHUTTER)
        beauty = frames(clip)
        plates = None
        if HYB["clips"].get(clip, {}).get("plate"):  # the room without her (Codex m4_21; production log 124)
            plates = [SRC / clip / "plate" / bp.name for bp in beauty]
            missing = [str(x.relative_to(ROOT)) for x in plates if not x.exists()]
            assert not missing, f"no plate: {missing[:3]}"
        if shutter:  # Blender's room with a camera's blur, made once for the clip's takes
            for bp, img in shutter_frames(clip, beauty, shutter):
                cv2.imwrite(str(Path(btmp) / bp.name), img)
            beauty = [Path(btmp) / bp.name for bp in beauty]
            if plates is not None:  # the plate with the same blur, all of it room
                (Path(btmp) / "plate").mkdir()
                for pp, img in shutter_frames(clip, plates, shutter, whole=True):
                    cv2.imwrite(str(Path(btmp) / "plate" / pp.name), img)
                plates = [Path(btmp) / "plate" / pp.name for pp in plates]
        _comp(clip, seeds, mix, beauty, plates)


def _comp(clip, seeds, mix, beauty, plates=None):
    segs = segments(clip)
    runs = [[s] * len(segs) for s in seeds] if not mix else [mix]
    for run in runs:
        assert len(run) == len(segs), f"{clip}: {len(segs)} segments, {len(run)} seeds"
        takes = [CLIPS / cid / f"{cid}_s{s}.mp4" for (cid, _), s in zip(segs, run)]
        missing = [t for t in takes if not t.exists()]
        if missing:
            print("missing", ", ".join(str(t.relative_to(ROOT)) for t in missing))
            continue
        parts = [(start, take_frames(t)) for (_, start), t in zip(segs, takes)]
        tag = f"s{run[0]}" if not mix else "m" + "-".join(map(str, run))
        gains = None
        if HYB["clips"].get(clip, {}).get("relight"):
            gains = relight_gains(clip, [bp.name for bp in beauty], parts)
            allg = [x for d in gains.values() for x in d.values()]
            print(f"{clip} {tag}: relit, gains {min(allg):.2f}..{max(allg):.2f}" if allg else f"{clip} {tag}: nobody to relight")
        shifts = None
        if HYB["clips"].get(clip, {}).get("chain"):  # 51c-e: Blender's chain bent to meet LTX's (chain_fixed())
            fulls = []
            for bp in beauty:
                f = int(bp.stem.split("_")[-1])
                start, gen = [p for p in parts if p[0] <= f][-1]
                fl = np.zeros((H, W, 3), np.uint8)
                fl[12:1068] = cv2.resize(gen[min(f - start, len(gen) - 1)], (W, 1056), interpolation=cv2.INTER_CUBIC)
                fulls.append(fl)
            shifts = chain_shifts(clip, [bp.name for bp in beauty], fulls)
            tint = chain_tint(clip, [bp.name for bp in beauty], fulls)
            del fulls
            print(f"{clip} {tag}: chain bent {shifts.min():+.1f}..{shifts.max():+.1f} px, tinted BGR {tint.round(0)} at the fist")
        carry = []  # (first, last, get, spec) for each of the clip's "carry" spans (carried(); production log 107)
        hand = None  # (first, last, get, alpha pics, zone pics): 51f's hand in M6 (hand_pictures())
        if HYB["clips"].get(clip, {}).get("carry"):
            fl = BlenderFlow(clip)

            # In HD, LTX's motion is measured on the mp4's own frames, as at M4, and SeedVR2's frames give only the
            # picture: on SeedVR2's sharper detail, DIS and the rigid steps' homographies past 241 came out otherwise,
            # and 51f's carried hand no longer met its outline; the plate showed through holes in her hand from 241 to
            # 275 (human interventions 55; production log 141)
            motion = [(start, take_frames(t, upscaled=False)) for (_, start), t in zip(segs, takes)] if HD else parts

            def ltx_full(f, src=parts):
                start, gen = [p for p in src if p[0] <= f][-1]
                g = cv2.resize(gen[min(f - start, len(gen) - 1)], (W, 1056), interpolation=cv2.INTER_CUBIC)
                if gains is not None:
                    g = relit(g, cv2.imread(str(SRC / clip / "ids" / f"{clip}_{f:03d}.png"), cv2.IMREAD_UNCHANGED), gains[f])
                full = cv2.imread(str(SRC / clip / "beauty" / f"{clip}_{f:03d}.png"))
                full[12:1068] = g
                full[:12], full[1068:] = g[:12][::-1], g[-12:][::-1]  # the rows LTX lacks, mirrored from its edge
                return full
            for spec in HYB["clips"][clip]["carry"]:
                anchors = {f: key_image(clip, f) if kind == "key" else ltx_full(f) for kind, f in spec["anchors"]}
                outline = None
                if spec.get("rigid_after") is not None:  # LTX's own outline of the people, to fit to (production log 124)
                    import sys
                    sys.path.insert(0, str(ROOT / "scripts"))
                    from m4_composite import load_matte
                    mats = [(start, load_matte(t.with_name(t.stem + "_matte.npz"))) for (_, start), t in zip(segs, takes)]

                    def outline(f, mats=mats):
                        start, om = [p for p in mats if p[0] <= f][-1]
                        o = np.zeros((H, W), bool)
                        o[12:1068] = cv2.resize(om[min(f - start, len(om) - 1)].astype(np.uint8), (W, 1056),
                                                interpolation=cv2.INTER_NEAREST) > 0
                        return o
                track = (LTXFlow(clip, lambda f: ltx_full(f, motion), [start for start, _ in parts[1:]], outline,
                                 spec.get("rigid_after"))
                         if spec.get("track") == "ltx" else fl)  # production logs 123 and 124
                carry.append((*spec["frames"], carried(clip, spec, anchors, track), spec))
                hspec = HYB["clips"][clip].get("hand") if HD else None
                if hspec and spec.get("track") == "ltx" and any(f == hspec["anchor"] for _, f in spec["anchors"]):
                    # 51f's hand (M6; human interventions 58): key 241's alone, carried exactly as the span carries that
                    # anchor (the same LTXFlow, steps and settling), but from 201 too and never mixed with 209's frame,
                    # whose fingers lie otherwise: the mix faded a fingernail out at 225 and ghosted another
                    hand_track = (LTXFlow(clip, lambda f: ltx_full(f, motion), [start for start, _ in parts[1:]], outline,
                                          spec.get("rigid_after")))
                    hk, ha, hz = hand_pictures(clip, hspec)
                    hand = (*hspec["frames"], carried(clip, {**spec, "frames": hspec["frames"],
                                                               "anchors": [["key", hspec["anchor"]]]},
                                                      {hspec["anchor"]: hk}, hand_track), {hspec["anchor"]: ha},
                            {hspec["anchor"]: hz})
                    print(f"{clip} {tag}: her hand {hspec['frames'][0]}-{hspec['frames'][1]} from key {hspec['anchor']} alone",
                          flush=True)
                print(f"{clip} {tag}: frames {spec['frames'][0]}-{spec['frames'][1]} carried from {spec['anchors']}"
                      f" ({'rigid' if spec.get('rigid') else spec.get('flow', 'chain')}"
                      f"{', along LTX' if spec.get('track') == 'ltx' else ''}"
                      f"{', rigid after ' + str(spec['rigid_after']) if spec.get('rigid_after') is not None else ''})",
                      flush=True)
            tag += "-carry"
        own_parts = None
        if HYB["clips"].get(clip, {}).get("own_matte"):  # 51f: LTX's people by their own outline too (own())
            import sys
            sys.path.insert(0, str(ROOT / "scripts"))
            from m4_composite import load_matte
            own_parts = [(start, load_matte(t.with_name(t.stem + "_matte.npz"))) for (_, start), t in zip(segs, takes)]

            def own_at(f):  # LTX's own outline at frame f, 1920x1056 (the later segment takes the frame they share)
                start, om = [p for p in own_parts if p[0] <= f][-1]
                return cv2.resize(om[min(f - start, len(om) - 1)].astype(np.uint8) * 255, (W, 1056),
                                  interpolation=cv2.INTER_NEAREST)

            def own_full(o):  # as a 1920x1080 picture, for carried()
                pic = np.zeros((H, W, 3), np.uint8)
                pic[12:1068] = o[..., None]
                return pic
            tag += "-own"
        take = takes[0]
        dest = (HD_OUT if HD else OUT) / clip / tag
        dest.mkdir(parents=True, exist_ok=True)
        if HD:
            HD_REVIEW.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "scratch") as tmp:
            for i, bp in enumerate(beauty):
                b = cv2.imread(str(bp))
                f = int(bp.stem.split("_")[-1])
                start, gen = [p for p in parts if p[0] <= f][-1]  # the later segment takes the frame they share
                g = cv2.resize(gen[min(f - start, len(gen) - 1)], (W, 1056), interpolation=cv2.INTER_CUBIC)
                if gains is not None:
                    g = relit(g, cv2.imread(str(SRC / clip / "ids" / bp.name), cv2.IMREAD_UNCHANGED), gains[f])
                full = b.copy()
                full[12:1068] = g
                full[:12], full[1068:] = g[:12][::-1], g[-12:][::-1]  # the rows LTX lacks, mirrored from its edge
                raw = full  # LTX's own frame (the carry returns a new picture)
                for c0, c1, get, _ in carry:
                    if c0 <= f <= c1:
                        full = get(f, full)
                m = cv2.imread(str(SRC / clip / "people" / bp.name), cv2.IMREAD_GRAYSCALE)
                under = chain_fixed(b, m, shifts[i], tint) if shifts is not None else b  # what LTX's people go over
                plate = plates is not None
                if plate:  # the room without her (Codex m4_21; production log 124): no stand-in left to hide
                    under = cv2.imread(str(plates[i]))
                if own_parts is not None:  # Blender's people and LTX's own, together
                    o = sam = own_at(f)
                    for c0, c1, get, spec in carry:  # her outline carried with her picture (production log 121), but
                        if c0 <= f <= c1:            # only where the frame's own outline or Blender's has her too
                            moved = get(f, own_full(o), pics={a: own_full(own_at(a)) for _, a in spec["anchors"]},
                                        plain=True)[12:1068, :, 0]
                            o = np.minimum(moved, np.maximum(o, m[12:1068]))
                    # only within OWN_NEAR px of Blender's people: SAM's outline strays onto LTX's lit band (51f's
                    # cymbal at 262, 171 px off; production log 121)
                    o = np.minimum(o, grown((m > 127).astype(np.uint8) * 255, OWN_NEAR)[12:1068])
                    m = m.copy()
                    if plate:  # her by LTX's own outline alone
                        # and where the carried outline misses what SAM and Blender's people both have of her, LTX's own
                        # frame: the carry's two anchors disagree on her turning head (224-236) and one homography moves
                        # her torso with her arm (255-268); the plate showed through (human interventions 49). Not
                        # below the stand-in's arm, where LTX's own sleeve broadens (human interventions 48)
                        # Only gaps wider than FILL_MIN px either side: the slivers along her sleeve and round her hand,
                        # where LTX's own arm and the carried one differ by a few px, stay the carry's (filled, the arm
                        # changed again). The carry fades into LTX's own over FILL_RAMP px, so the carried picture's own
                        # edge there, a dark line down her jacket, goes
                        fill = np.minimum(sam, m[12:1068])
                        gap = cv2.morphologyEx((fill > np.maximum(o, 127)).astype(np.uint8), cv2.MORPH_OPEN,
                                               cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * FILL_MIN + 1,) * 2))
                        if gap.any():
                            near = cv2.distanceTransform(1 - gap, cv2.DIST_L2, 5)
                            a = np.where(fill > 127, np.clip(near / FILL_RAMP, 0, 1), 1.0)[..., None]
                            full = full.copy()
                            full[12:1068] = (full[12:1068] * a + raw[12:1068] * (1 - a)).round().astype(np.uint8)
                        m[:] = 0
                        m[12:1068] = np.maximum(o, fill * gap)
                        if hand is not None and hand[0] <= f <= hand[1]:
                            # her hand as one picture (M6; human interventions 58): inside the zone round it, her outline
                            # is the hand's own, carried, not SAM's or the fill's frame by frame, which let fingertips and
                            # smudges of LTX's own come and go (253, 258 to 260, 265, 267)
                            zero = np.zeros((H, W, 3), np.uint8)
                            hz = hand[2](f, zero, pics=hand[4], plain=True)[..., 0].astype(np.float32) / 255
                            ha = hand[2](f, zero, pics=hand[3], plain=True)[..., 0].astype(np.float32)
                            m = m.astype(np.float32)
                            m[12:1068] = m[12:1068] * (1 - hz[12:1068]) + ha[12:1068] * hz[12:1068]
                            full = (full.astype(np.float32) * (1 - hz[..., None])
                                    + hand[2](f, raw).astype(np.float32) * hz[..., None]).round().astype(np.uint8)
                    else:
                        m[12:1068] = np.maximum(m[12:1068], o)
                if HYB["clips"].get(clip, {}).get("comp_mask") == "edge":
                    m = edge_parts(m)
                grow, feather = HYB["clips"].get(clip, {}).get("edge", (GROW, FEATHER))
                m = grown((m > 127).astype(np.uint8) * 255, grow).astype(np.float32) / 255
                m = cv2.GaussianBlur(m, (0, 0), feather)[..., None]
                c = (full * m + under * (1 - m)).round().astype(np.uint8)
                cv2.imwrite(str(dest / bp.name), c)
                row = np.hstack([cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA) for x in (b, full, c)])
                cv2.imwrite(f"{tmp}/{i:04d}.png", row)
            review = (HD_REVIEW if HD else ROOT / "review/m4") / f"hybrid_{clip}_{tag}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{tmp}/%04d.png", "-c:v", "libx264",
                            "-crf", "16", "-pix_fmt", "yuv420p", str(review)], check=True)
        full = (HD_REVIEW if HD else ROOT / "review/m4") / f"hybrid_{clip}_{tag}_full.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-start_number", beauty[0].stem.split("_")[-1],
                        "-i", str(dest / f"{clip}_%03d.png"), "-ss", f"{clip_start(clip) / 24:.6f}",
                        "-t", f"{len(beauty) / 24:.6f}", "-i", str(SOUND), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                        "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                        "-movflags", "+faststart", str(full)], check=True)
        print(take.relative_to(ROOT), "→", dest.relative_to(ROOT), review.relative_to(ROOT), "and", full.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prep", "plan", "comp", "merge", "warp", "own", "follow"])
    ap.add_argument("clip", nargs="*")
    ap.add_argument("--mix", help="comp: one seed per segment, in order")
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--frame", type=int, help="prep: the frame whose masks to make (a keyframe's); default the clip's first")
    ap.add_argument("--hd", action="store_true", help="comp: from SeedVR2's 1920x1056 takes, to assets/gen/m6/hybrid (M6)")
    a = ap.parse_args()
    global HD
    HD = a.hd and a.step == "comp"
    if a.step == "prep":
        prep(a.clip[0], a.frame)
    elif a.step == "plan":
        plan(a.clip)
    elif a.step == "warp":
        warp(a.clip[0])
    elif a.step == "follow":
        follow(a.clip[0])
    elif a.step == "own":
        for clip in a.clip:
            own(clip, [int(x) for x in a.seeds.split(",")])
    elif a.step == "merge":  # merge <item> s103 owner:s100 ...
        merge(a.clip[0], a.clip[1:])
    else:
        for clip in a.clip:
            comp(clip, [int(s) for s in a.seeds.split(",")], [int(s) for s in a.mix.split(",")] if a.mix else None)


if __name__ == "__main__":
    main()
