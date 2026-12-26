"""M6 (decisions 55): every SeedVR2 job of the generated layers, run in one ComfyUI session (scripts/m6_upscale.py's
pieces and assembly, the models freed once at the end).

- The hybrids: each picked LTX take (config/picks.json "takes", hyb_<clip>: one seed, or m<seed>-<seed>-... a seed per
  segment, as scripts/m4_hybrid.py reads them) at 1.5x, 1280x704 → 1920x1056 →
  assets/gen/m6/clips/<segment>/<segment>_s<seed>/<segment>_s<seed>_NNN.png, which `m4_hybrid.py comp --hd` reads.
- Her shots: each picked M4 composite (takes m4_<shot>, and m4_29_open, 29's first 19 frames) at 1.5x, 1280x720 →
  1920x1080 → assets/gen/m6/comp_up/<take>/<shot>_NNN.png, which `m4_composite.py comp --hd` lays her from.

Resumable as m6_upscale.py is. --list prints the jobs and their frames without a server.
Usage (inside scripts/comfy_batch.sh): .venv/bin/python -I scripts/m6_upscale_jobs.py [--list] [--only hyb|comp] [name ...]
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import m6_upscale as up  # noqa: E402

PICKS = json.load(open(ROOT / "config/picks.json"))["takes"]
GUIDED = json.load(open(ROOT / "config/clips.json"))["guided"]
CLIPS, COMP = ROOT / "assets/gen/clips", ROOT / "assets/gen/m4/comp"
HD_CLIPS, HD_UP = ROOT / "assets/gen/m6/clips", ROOT / "assets/gen/m6/comp_up"


def segments(clip):  # as scripts/m4_hybrid.py segments()
    return sorted(((k, v.get("start", 1)) for k, v in GUIDED.items() if v["shot"] == clip and k.startswith("hyb_")),
                  key=lambda s: s[1])


def seeds_of(tag, n):
    m = re.match(r"(?:s(\d+)|m(\d+(?:-\d+)*))(?:-.*)?$", tag)
    seeds = [m.group(1)] * n if m.group(1) else m.group(2).split("-")
    assert len(seeds) == n, (tag, n)
    return seeds


def jobs():
    out = []
    for key, tag in PICKS.items():
        if key.startswith("hyb_"):
            segs = segments(key[4:])
            for (cid, _), s in zip(segs, seeds_of(tag, len(segs))):
                src = CLIPS / cid / f"{cid}_s{s}.mp4"
                out.append(dict(kind="hyb", name=f"{cid}_s{s}", src=src, out=HD_CLIPS / cid / f"{cid}_s{s}"))
        elif re.fullmatch(r"m4_\d+[a-z]?(_open)?", key):
            out.append(dict(kind="comp", name=tag, src=COMP / tag, out=HD_UP / tag))
    seen, uniq = set(), []
    for j in out:
        if j["name"] not in seen:
            seen.add(j["name"])
            uniq.append(j)
    return uniq


def count(src):
    if src.is_dir():
        return len([p for p in src.glob("*.png") if re.fullmatch(r".+_\d{3}", p.stem)])
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_packets", "-of", "csv=p=0", str(src)], capture_output=True, text=True,
                              check=True).stdout.strip().rstrip(","))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", choices=["hyb", "comp"])
    a = ap.parse_args()
    js = [j for j in jobs() if (not a.only or j["kind"] == a.only) and (not a.names or j["name"] in a.names)]
    if a.list:
        total = 0
        for j in js:
            n = count(j["src"])
            done = len(list(j["out"].glob("*_[0-9][0-9][0-9].png"))) if j["out"].exists() else 0
            total += n
            print(f"{j['kind']:4s} {j['name']:28s} {n:4d} frames  done {done:4d}  {j['src'].relative_to(ROOT)}")
        print(f"{len(js)} jobs, {total} frames")
        return
    for j in js:
        t0 = time.time()
        src, stem, width = up.source_frames(j["src"], None)
        a0, b0 = min(src), max(src)
        out = j["out"]
        out.mkdir(parents=True, exist_ok=True)
        ps = up.pieces(a0, b0)
        log = []
        for pa, pb in ps:
            up.run_piece(src, out, pa, pb, "7b_sharp", 1.5, log)
        up.assemble(out, stem, width, a0, b0, ps)
        side = out / "upscale.json"
        old = json.loads(side.read_text()) if side.exists() else {"runs": []}
        old.update({"source": str(j["src"].relative_to(ROOT)), "model": up.CFG["models"]["7b_sharp"], "factor": 1.5,
                    "frames": [a0, b0], "pieces": ps, "seed": up.SEED,
                    "graph": {k: up.CFG[k] for k in ("vae_tile", "chunk_overlap", "color")}})
        if log:
            old["runs"].append({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "seconds": round(time.time() - t0, 1),
                                "pieces": log})
        side.write_text(json.dumps(old, indent=1) + "\n")
        print(f"{j['name']}: {b0 - a0 + 1} frames → {out.relative_to(ROOT)} ({time.time() - t0:.0f} s)", flush=True)
    up.cc.free()


if __name__ == "__main__":
    main()
