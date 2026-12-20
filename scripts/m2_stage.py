"""Stage M2's look test for Remotion -> remotion/public/gen/m2/ (git-ignored; regenerate with this script).

edit.wav   the edit's sound (scripts/audio_edit.py)
shot3.mp4  the crane shot's frames (blender/glass_room.py shot=3), at 24 fps
shot4.mp4  the lip-sync take of shot 4's line, cut from where the shot starts in the take's clip, at 24 fps (the model
           makes 25: every 25th frame goes, the sound stays in step)
Usage: .venv/bin/python -I scripts/m2_stage.py <shot 3 frames folder> <shot 4 take.mp4>
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "remotion/public/gen/m2"
MAP = json.load(open(ROOT / "timing/map.json"))
SHOT = {s["id"]: s for s in MAP["shots"]}
CLIP = json.load(open(ROOT / "config/lipsync_shot4.json"))["clip"]
X264 = ["-an", "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def run(*a):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True)


frames, take = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
shutil.copyfile(ROOT / "edit/audio/ignore-all-edit-nofallback.wav", OUT / "edit.wav")
pngs = sorted(frames.glob("*.png"))
assert len(pngs) >= SHOT["3"]["frames"], f"{len(pngs)} frames for a {SHOT['3']['frames']}-frame shot"
TO709 = "scale=out_color_matrix=bt709:out_range=tv"
run("-framerate", MAP["fps"], "-pattern_type", "glob", "-i", frames / "*.png", "-frames:v", SHOT["3"]["frames"], "-vf", TO709,
    *X264, OUT / "shot3.mp4")
at = SHOT["4"]["song_start"] - CLIP["start"]
run("-ss", f"{at:.3f}", "-i", take, "-frames:v", SHOT["4"]["frames"], "-vf", f"fps={MAP['fps']},scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv",
    *X264, OUT / "shot4.mp4")
for f in ("shot3.mp4", "shot4.mp4"):
    n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                        "-of", "csv=p=0", str(OUT / f)], capture_output=True, text=True).stdout.strip()
    print(f, n, "frames")
