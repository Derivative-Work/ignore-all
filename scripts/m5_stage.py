"""M5: each shot's picture staged for the animatic (remotion/src/Edit.tsx), from the newest there is: the same sources,
in the same order, as the continuous cut at the M4 gate (scripts/m4_cut.py: her working take's composite, the
hybrid's picked composite, M4's Blender frames, M3's previews), after M6's composites of the creator's screen
recording (assets/gen/m6/capture/<id>/, scripts/m6_capture.py), which come first. After Chapter One's scripts/m5_stage.py (same author,
MIT), with this project's sources.

Each shot goes to remotion/public/gen/shots/s<id>.mp4 at 960x540, every frame a key frame so Remotion can take any
frame, without sound, exactly the shot's frames (a source that is short holds its last frame, as the cut did, and the
index says so). Shot 18 stages only its door (the photo and the X-ray are laid in Remotion, from
remotion/public/gen/real/: copies of assets/capture/shot18/). The shots made in code (1, 56, 57, 59) are not staged.
Usage: .venv/bin/python -I scripts/m5_stage.py [--hd] [shot id ...]   (no ids: every shot; a staged file newer than its
source with the right length is kept)  ->  remotion/public/gen/shots/, remotion/public/gen/real/, remotion/public/gen/edit.wav
(the edit's sound), timing/m5_sources.json
--hd stages the same sources at 1920x1080 in remotion/public/gen/shots1080/ instead, for the live test's upload
(scripts/livetest_upload.sh; human interventions 53), and leaves timing/m5_sources.json as it is.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import m3_cut as cut  # noqa: E402
import livetest_cut as lt  # noqa: E402
import m4_cut  # noqa: E402

ROOT = cut.ROOT
OUT = ROOT / "remotion/public/gen/shots"
REAL = ROOT / "remotion/public/gen/real"
HD = "--hd" in sys.argv
if HD:
    sys.argv.remove("--hd")
    OUT = ROOT / "remotion/public/gen/shots1080"
W, H = (1920, 1080) if HD else (960, 540)
CODE = {"1": "the advisory card, in code", "56": "black: the cut mid-word", "57": "a placeholder for the live test's recordings"}
# 59, the typed credits, is Codex's render on the page printer since production log 162 (it was the end cards, then the mock-up, in code)


def source(s):
    """(frames folder, label) for shot s, in the continuous cut's order."""
    i, n = s["id"], s["frames"]
    cap = ROOT / "assets/gen/m6/capture" / i  # the recording inside the film (scripts/m6_capture.py; decisions 56)
    if count(cap, i) >= n:
        return cap, "M6: the creator's screen recording, composited (scripts/m6_capture.py)"
    found = m4_cut.her_take(i) or m4_cut.hybrid_shot(i)
    if not found:
        d = lt.m4_frames(i)
        if d:
            found = d, m4_cut.M4_LABEL.get(i) or "M4 (Codex)"
    return found or cut.find_motion(i, n)


def count(d, i):
    return len(cut.frame_files(d, i))


def stage(d, i, n, out):
    cut.ffmpeg("-framerate", 24, "-start_number", 1, "-i", Path(d) / f"{i}_%03d.png", "-vf",
               f"fps=24,scale={W}:{H}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop={n}", "-frames:v", n,
               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", "1", "-pix_fmt", "yuv420p", "-an", out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REAL.mkdir(parents=True, exist_ok=True)
    for f in ("photo_splint_keyboard.png", "xray_2023-11-07.png"):
        if not (REAL / f).exists():
            shutil.copy2(ROOT / "assets/capture/shot18" / f, REAL / f)
    sound = ROOT / "remotion/public/gen/edit.wav"  # the edit's sound (scripts/audio_edit.py), staged after every change
    if not sound.exists() or sound.stat().st_mtime < cut.SOUND.stat().st_mtime:
        shutil.copy2(cut.SOUND, sound)
    want = set(sys.argv[1:])
    index = {}
    for s in cut.MAP["shots"]:
        i, n = s["id"], s["frames"]
        if i in CODE:
            index[i] = {"source": None, "what": CODE[i], "frames": n}
            continue
        d, label = source(s)
        have = count(d, i)
        out = OUT / f"s{i}.mp4"
        index[i] = {"source": str(Path(d).relative_to(ROOT)), "what": label, "frames": n, "source_frames": have}
        if i == "18":
            index[i]["what"] += "; the door only, then the human's X-ray and photo (Edit.tsx)"
        if have < n and i != "18":
            index[i]["held"] = f"frames {have + 1} to {n} hold frame {have}"
        if want and i not in want:
            continue
        newest = max(p.stat().st_mtime for p in cut.frame_files(d, i))
        if not want and out.exists() and out.stat().st_mtime > newest and cut.frames_in(out) == n:
            continue
        stage(d, i, n, out)
        got = cut.frames_in(out)
        if got != n:
            raise SystemExit(f"shot {i}: staged {got} frames, not {n}")
        print(f"{i:>3}  {n:4d} f  {label}  ({have} in {Path(d).relative_to(ROOT)})", flush=True)
    if HD:
        return
    (ROOT / "timing/m5_sources.json").write_text(json.dumps(
        {"_doc": "What each shot of the animatic shows (scripts/m5_stage.py): its source folder, what it is, the shot's "
                 "frames and how many the source has.", "shots": index}, indent=1) + "\n")


if __name__ == "__main__":
    main()
