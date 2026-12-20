"""M1 review: a slate video of the edit -> review/m1_slate_<master>.mp4 (960x540, 24 fps), and edit/captions_draft.srt.

Black frames with, for every shot, its number, type, section, edit and song time and the brief's description; the cue
inside the shot where it has any; and the line being sung, with who has it. For checking the cuts and the lyrics as sung
against the sound before any picture exists (docs/plan.md, M1 gate).
From Chapter One's (same author, MIT), with this song's types, voices and cues inside shots.
Usage: .venv/bin/python -I scripts/m1_review.py [nofallback|unfiltered]      (CPU, about a minute)
"""
import json
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = json.load(open(ROOT / "timing/map.json"))
COL = {"B": "&H0050B4FF&", "P": "&H0078E678&", "G": "&H008080FF&", "K": "&H00FFFFFF&", "R": "&H00FF78C8&"}  # ASS is BGR
NAME = {"B": "BLENDER SET", "P": "PROBE (Blender)", "G": "GENERATED PERFORMER", "K": "CODE (Remotion)", "R": "REAL FOOTAGE"}
WHO = {"hypnotist": "HYPNOTIST: ", "volunteer": "VOLUNTEER: ", "audience": "AUDIENCE: "}


def ts(t, sep="."):
    t = max(0.0, t)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    if sep == ".":
        return f"{h}:{m:02d}:{s:05.2f}"
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else json.load(open(ROOT / "config/edl.json"))["default_master"]
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 960", "PlayResY: 540", "WrapStyle: 2", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
           "MarginR, MarginV, Encoding",
           "Style: Head,DejaVu Sans,30,&H00FFFFFF,&H0,&H0,&H0,1,0,0,0,100,100,0,0,1,0,0,7,40,40,30,1",
           "Style: Meta,DejaVu Sans Mono,16,&H00999999,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,0,0,7,40,40,74,1",
           "Style: Body,DejaVu Sans,21,&H00DDDDDD,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,0,0,7,40,40,115,1",
           "Style: Cue,DejaVu Sans,22,&H006CC8FF,&H0,&H0,&H0,1,0,0,0,100,100,0,0,1,0,0,1,40,40,150,1",
           "Style: Lyric,DejaVu Sans,25,&H0080FFFF,&H0,&H0,&H0,0,1,0,0,100,100,0,0,1,0,0,2,40,40,40,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for s in MAP["shots"]:
        a, b = ts(s["start"]), ts(s["end"])
        song = "" if s["song_start"] is None or s["song_end"] is None else f"   song {s['song_start']:.2f}-{s['song_end']:.2f}"
        tag = "  INSERT (proposed)" if s["insert"] else "  PLACEHOLDER LENGTH" if s["placeholder"] else ""
        ass.append(f"Dialogue: 0,{a},{b},Head,,0,0,0,,{{\\c{COL[s['type']]}}}{s['id']}  {{\\fs18}}{NAME[s['type']]} · "
                   f"{s['section']}{tag}")
        ass.append(f"Dialogue: 0,{a},{b},Meta,,0,0,0,,edit {s['start']:.2f}-{s['end']:.2f} ({s['dur']:.2f} s){song}")
        body = "\\N".join(textwrap.wrap(s["shot"], 70))
        if s["notes"]:
            body += "\\N\\N{\\fs16\\c&H00888888&}" + "\\N".join(textwrap.wrap(s["notes"], 95))
        ass.append(f"Dialogue: 0,{a},{b},Body,,0,0,0,,{body}")
        parts = s.get("parts", [])
        for p, nxt in zip(parts, parts[1:] + [{"start": s["end"]}]):
            ass.append(f"Dialogue: 1,{ts(p['start'])},{ts(nxt['start'])},Cue,,0,0,0,,> {p['what']}")
    srt, lines = [], MAP["lines"]
    for i, l in enumerate(lines, 1):
        end = max(l["end"], l["start"] + 0.8)
        end = min(end, MAP["segments"][1]["edit_end"])
        if i < len(lines):
            end = min(end, max(lines[i]["start"], l["start"] + 0.4))
        text = WHO[l["part"]] + l["text"]
        ass.append(f"Dialogue: 1,{ts(l['start'])},{ts(end)},Lyric,,0,0,0,,{'\\N'.join(textwrap.wrap(text, 62))}")
        srt += [str(i), f"{ts(l['start'], ',')} --> {ts(end, ',')}", text, ""]
    (ROOT / "review").mkdir(exist_ok=True)
    (ROOT / "review/m1_slate.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")
    (ROOT / "edit/captions_draft.srt").write_text("\n".join(srt), encoding="utf-8")
    out = ROOT / f"review/m1_slate_{name}.mp4"
    subprocess.run(["nice", "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"color=c=0x101014:s=960x540:r=24:d={MAP['duration']}", "-i",
                    str(ROOT / f"edit/audio/ignore-all-edit-{name}.wav"), "-vf", "ass=review/m1_slate.ass",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-threads", "4",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", str(out)], check=True, cwd=ROOT)
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
