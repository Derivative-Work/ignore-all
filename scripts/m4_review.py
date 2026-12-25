"""M4: one review video of the Hypnotist's composited shots (scripts/m4_composite.py), for the gate: each shot's takes (up to
four, seeds 100-103) in a 2x2 grid, the working pick (config/picks.json "takes") top left, labelled, with the edit's sound
under the shot.
Shots in edit order; review/m4/m4_her.mp4 (1920x1080, 24 fps).
Usage: .venv/bin/python -I scripts/m4_review.py [shot ...] [-o out.mp4]
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import m4_composite as C  # noqa: E402

ROOT = C.ROOT
PICKS = json.load(open(ROOT / "config/picks.json")).get("takes", {})
OUT = ROOT / "review/m4/m4_her.mp4"
ORDER = ["4", "7", "8", "12", "15", "23", "29", "36", "47", "50", "51"]


# production log 86 rejected the first m4_4_720p_gated_s102 (green on her teeth at frame 16); that take went to
# archive/m4/her_narrow_masks/, and the take of the same name from the wide-mask still is clean (production log 117)
REJECTED = {}


def label(shot, take, pick):
    kind = "LTX-2.3" if C.is_ltx(take) else "LongCat"
    edge = "Codex matte" if (C.CODEX_MATTE / take.stem / "meta.json").exists() else "SAM mask"  # production log 110
    note = f"  REJECTED: {REJECTED[take.stem]}" if take.stem in REJECTED else ("  working pick" if pick else "")
    return f"{shot}  {take.stem}  ({kind}, {edge}){note}"


def segment(shot, tmp):
    takes = [t for t, _ in C.takes(shot, [100, 101, 102, 103]) if (C.COMP / t.stem).is_dir()]
    if not takes:
        return None
    pick = PICKS.get(f"m4_{shot}")
    takes.sort(key=lambda t: t.stem != pick)
    takes = takes[:4]  # 29 and 50 have two of each kind (decisions 39)
    s = C.MAP[shot]
    dest = Path(tmp) / f"{shot}.mp4"
    ins, f = [], []
    for i, t in enumerate(takes):
        ins += ["-framerate", "24", "-i", str(C.COMP / t.stem / f"{shot}_%03d.png")]
        text = label(shot, t, t.stem == pick).replace(":", r"\:")
        f.append(f"[{i}]scale=960:540,drawtext=text='{text}':x=12:y=12:fontsize=22:fontcolor=white:box=1:"
                 f"boxcolor=black@0.6:boxborderw=6[v{i}]")
    n = len(takes)
    for i in range(n, 4):  # empty cells
        f.append(f"color=black:s=960x540:r=24:d={s['frames'] / 24:.6f}[v{i}]")
    f.append("[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|960_0|0_540|960_540,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-ss", f"{s['start_frame'] / 24:.6f}",
                    "-t", f"{s['frames'] / 24:.6f}", "-i", str(C.SOUND), "-filter_complex", ";".join(f),
                    "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-crf", "18", "-r", "24", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(dest)], check=True)
    return dest


def main():
    args = sys.argv[1:]
    out = OUT
    if "-o" in args:
        i = args.index("-o")
        out = Path(args[i + 1])
        del args[i:i + 2]
    shots = args or ORDER
    with tempfile.TemporaryDirectory() as tmp:
        segs = [p for p in (segment(s, tmp) for s in shots) if p]
        lst = Path(tmp) / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in segs))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        "-movflags", "+faststart", str(out)], check=True)
    print(out, len(segs), "shots")


if __name__ == "__main__":
    main()
