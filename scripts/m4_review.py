"""M4: one review video of the Hypnotist's composited shots (scripts/m4_composite.py), for the gate: each shot's two takes
side by side, the working pick (config/picks.json "takes") on the left, labelled, with the edit's sound under the shot.
Shots in edit order; review/m4/m4_her.mp4 (1920x1080, 24 fps).
Usage: .venv/bin/python -I scripts/m4_review.py [shot ...]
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
ORDER = ["4", "7", "8", "12", "15", "23", "36", "47", "51"]


def label(shot, take, pick):
    kind = "LTX-2.3" if shot in C.LTX else "LongCat"
    return f"{shot}  {take.stem}  ({kind}){'  working pick' if pick else ''}"


def segment(shot, tmp):
    takes = [t for t, _ in C.takes(shot, [100, 101]) if (C.COMP / t.stem).is_dir()]
    if not takes:
        return None
    pick = PICKS.get(f"m4_{shot}")
    takes.sort(key=lambda t: t.stem != pick)
    s = C.MAP[shot]
    dest = Path(tmp) / f"{shot}.mp4"
    ins, f = [], []
    for i, t in enumerate(takes):
        ins += ["-framerate", "24", "-i", str(C.COMP / t.stem / f"{shot}_%03d.png")]
        text = label(shot, t, t.stem == pick).replace(":", r"\:")
        f.append(f"[{i}]scale=960:540,drawtext=text='{text}':x=12:y=12:fontsize=22:fontcolor=white:box=1:"
                 f"boxcolor=black@0.6:boxborderw=6[v{i}]")
    if len(takes) == 1:
        f.append("[v0]pad=1920:540:0:0[row]")
    else:
        f.append("[v0][v1]hstack[row]")
    f.append("[row]pad=1920:1080:0:270:black,format=yuv420p[v]")
    n = len(takes)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-ss", f"{s['start_frame'] / 24:.6f}",
                    "-t", f"{s['frames'] / 24:.6f}", "-i", str(C.SOUND), "-filter_complex", ";".join(f),
                    "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-crf", "18", "-r", "24", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(dest)], check=True)
    return dest


def main():
    shots = sys.argv[1:] or ORDER
    with tempfile.TemporaryDirectory() as tmp:
        segs = [p for p in (segment(s, tmp) for s in shots) if p]
        lst = Path(tmp) / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in segs))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        "-movflags", "+faststart", str(OUT)], check=True)
    print(OUT, len(segs), "shots")


if __name__ == "__main__":
    main()
