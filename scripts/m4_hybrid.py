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
Every other clip (Codex m4_11, production log 101) is planned in config/hybrid.json: its near guests, references, prompts
and keyframes. `plan` makes each key's masks and writes the stills items (hyb_<clip> or hyb_<clip>_k<NNN>, stage hybrid or
hybrid_key; their _far items, stage hybrid_far or hybrid_key_far; a tier is left out where its mask is empty) and the guided
entries, one per segment from a key to the next (hyb_<clip>, hyb_<clip>_p2, ...), each starting from its key's pick and
ending on the next key's, so the pieces meet on the same picture. `comp` joins a clip's segments, the later one taking the
frame they share; --mix picks a seed per segment (written to m<seed>-<seed>-...).
Usage: .venv/bin/python -I scripts/m4_hybrid.py prep 51a [--frame 33]
       .venv/bin/python -I scripts/m4_hybrid.py plan [clip ...]
       .venv/bin/python -I scripts/m4_hybrid.py comp 51a --seeds 100,101 [--mix 100,102]
       .venv/bin/python -I scripts/m4_hybrid.py merge hyb_14 s103 owner:s100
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
                refs = list(c["refs"])
                subj = c["subject"].get(str(k), c["subject"].get("*"))
                if k != first:  # the first frame's pick as one more reference (production log 100)
                    refs.append(c.get("key_ref_item", {}).get(str(k), f"hyb_{clip}"))  # or a nearer key's pick
                    extra = HYB["key_ref"].format(n=len(refs))
                    subj = subj.replace("{real}", extra + "{real}") if "{real}" in subj else subj + extra
                items[base] = {"stage": "hybrid" if k == first else "hybrid_key", "style": "film", "size": [W, H],
                               "seeds": c["takes"] if k == first or len(c["takes"]) < 4 else c["takes"][:3],
                               "init": beauty, "mask": mask.format("near"), "denoise": 0.75,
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


def take_frames(path):
    cap = cv2.VideoCapture(str(path))
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def comp(clip, seeds, mix=None):
    beauty = frames(clip)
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
        take = takes[0]
        dest = OUT / clip / tag
        dest.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            for i, bp in enumerate(beauty):
                b = cv2.imread(str(bp))
                f = int(bp.stem.split("_")[-1])
                start, gen = [p for p in parts if p[0] <= f][-1]  # the later segment takes the frame they share
                g = cv2.resize(gen[min(f - start, len(gen) - 1)], (W, 1056), interpolation=cv2.INTER_CUBIC)
                full = b.copy()
                full[12:1068] = g
                m = cv2.imread(str(SRC / clip / "people" / bp.name), cv2.IMREAD_GRAYSCALE)
                if HYB["clips"].get(clip, {}).get("comp_mask") == "edge":
                    m = edge_parts(m)
                m = grown((m > 127).astype(np.uint8) * 255, GROW).astype(np.float32) / 255
                m = cv2.GaussianBlur(m, (0, 0), FEATHER)[..., None]
                c = (full * m + b * (1 - m)).round().astype(np.uint8)
                cv2.imwrite(str(dest / bp.name), c)
                row = np.hstack([cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA) for x in (b, full, c)])
                cv2.imwrite(f"{tmp}/{i:04d}.png", row)
            review = ROOT / "review/m4" / f"hybrid_{clip}_{tag}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{tmp}/%04d.png", "-c:v", "libx264",
                            "-crf", "16", "-pix_fmt", "yuv420p", str(review)], check=True)
        full = ROOT / "review/m4" / f"hybrid_{clip}_{tag}_full.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-start_number", beauty[0].stem.split("_")[-1],
                        "-i", str(dest / f"{clip}_%03d.png"), "-ss", f"{clip_start(clip) / 24:.6f}",
                        "-t", f"{len(beauty) / 24:.6f}", "-i", str(SOUND), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                        "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                        "-movflags", "+faststart", str(full)], check=True)
        print(take.relative_to(ROOT), "→", dest.relative_to(ROOT), review.relative_to(ROOT), "and", full.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prep", "plan", "comp", "merge"])
    ap.add_argument("clip", nargs="*")
    ap.add_argument("--mix", help="comp: one seed per segment, in order")
    ap.add_argument("--seeds", default="100,101")
    ap.add_argument("--frame", type=int, help="prep: the frame whose masks to make (a keyframe's); default the clip's first")
    a = ap.parse_args()
    if a.step == "prep":
        prep(a.clip[0], a.frame)
    elif a.step == "plan":
        plan(a.clip)
    elif a.step == "merge":  # merge <item> s103 owner:s100 ...
        merge(a.clip[0], a.clip[1:])
    else:
        for clip in a.clip:
            comp(clip, [int(s) for s in a.seeds.split(",")], [int(s) for s in a.mix.split(",")] if a.mix else None)


if __name__ == "__main__":
    main()
