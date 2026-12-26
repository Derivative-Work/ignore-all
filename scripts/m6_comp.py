"""M6 (decisions 55): every picked composite of the generated layers made again at 1920x1080, in order: the hybrids
(scripts/m4_hybrid.py comp --hd, from SeedVR2's takes), then her shots (scripts/m4_composite.py comp --hd), 29's
opening take before 29, since 7 and 51 lay her over the hybrids and 29 opens on its working take. Each command is the
one the M4 pick was made with (config/picks.json "takes": s<seed>, or m<seed>-... for a seed per segment; the -carry
and -own suffixes come from config/hybrid.json, as in M4). CPU only. --list prints the commands.
Usage: .venv/bin/python -I scripts/m6_comp.py [--list] [--only hyb|her] [name ...]   (names: hybrid clips or shots)
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PICKS = json.load(open(ROOT / "config/picks.json"))["takes"]
PY = str(ROOT / ".venv/bin/python")


def commands():
    out = []
    for key, tag in PICKS.items():
        if key.startswith("hyb_"):
            clip = key[4:]
            m = re.match(r"(?:s(\d+)|m(\d+(?:-\d+)*))(?:-.*)?$", tag)
            arg = ["--seeds", m.group(1)] if m.group(1) else ["--mix", m.group(2).replace("-", ",")]
            out.append(("hyb", clip, tag, [PY, "-I", "scripts/m4_hybrid.py", "comp", clip, "--hd", *arg],
                        ROOT / "assets/gen/m6/hybrid" / clip / tag))
    her = []
    for key, stem in PICKS.items():
        m = re.fullmatch(r"m4_(\d+)(_open)?", key)
        if m:
            shot, seed = m.group(1), re.search(r"_s(\d+)$", stem).group(1)
            her.append((0 if m.group(2) else 1, int(shot), ("her", shot, stem,
                        [PY, "-I", "scripts/m4_composite.py", "comp", shot, "--hd", "--seeds", seed, "--takes", stem],
                        ROOT / "assets/gen/m6/comp" / stem)))
    return out + [h[2] for h in sorted(her, key=lambda h: (h[1], h[0]))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", choices=["hyb", "her"])
    a = ap.parse_args()
    cs = [c for c in commands() if (not a.only or c[0] == a.only) and (not a.names or c[1] in a.names)]
    for kind, name, tag, cmd, dest in cs:
        print(f"{kind} {name} {tag}: {' '.join(cmd[2:])} → {dest.relative_to(ROOT)}", flush=True)
        if a.list:
            continue
        t0 = time.time()
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode:
            sys.exit(f"{kind} {name}: exit {r.returncode}")
        print(f"  done in {time.time() - t0:.0f} s, {len(list(dest.glob('*.png')))} frames", flush=True)


if __name__ == "__main__":
    main()
