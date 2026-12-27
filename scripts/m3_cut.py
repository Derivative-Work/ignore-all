"""A continuous cut of the whole edit to the music, with what exists at the M3 gate (human interventions 13).

Every shot of timing/map.json at its own frames, from frame 0 to the end, over the edit's sound
(edit/audio/ignore-all-edit-nofallback.wav), so the cut is in sync by construction. For each shot, the best there is:
the M3 motion previews (Codex's 640x360 frames; the street and shot 3 at 960x540), the M2 look test for shots 1 and 4
(the advisory card in code; the approved lip-sync test), a still plate for shot 5, and for the rest a card with the
brief's description and when the shot comes. A bar over the picture names the shot and what is shown. A rough cut,
without the look layer; not the animatic of M5. Usage (the project's Python, from the repository's root):

    .venv/bin/python -I scripts/m3_cut.py [out.mp4]

Writes its pieces to scratch/m3cut/ and the cut to review/m3/m3_cut.mp4, with its list of sources beside it (.txt).
Reads timing/map.json, the motion folders below, assets/gen/blender/m3/ and review/m2/looktest_16x9.mp4; runs ffmpeg."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "scratch/m3cut"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "review/m3/m3_cut.mp4"
SOUND = ROOT / "edit/audio/ignore-all-edit-nofallback.wav"
LOOK = ROOT / "review/m2/looktest_16x9.mp4"  # shots 1 to 4 from frame 0, 1920x1080 (production log 15)
W, H, BAR = 1920, 1080, 60
PW, PH = 1812, 1020
BG, CREAM, GOLD, DIM = "#120a0c", "#fbf3df", "#c8963c", "#9c8f80"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SEG = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "24", "-an"]

MAP = json.load(open(ROOT / "timing/map.json"))
NAME = {"B": "Blender set", "P": "Probe (Blender)", "G": "Generated performer", "K": "Code", "R": "Real footage"}

# The newest motion previews of each set (production log 22 to 36, then 41 to 49 and their follow-ups, then 61 to 71), in
# the order they are searched: the first folder with all of a shot's frames is used, else the first with its frame 1. A
# folder holds the frames itself or in a subfolder per shot (the Codex runs of entries 64 and 66). scratch/v1/motion_r4
# joins 9a's frames 1 to 199 from scratch/v1/motion (the writing is unchanged there) to its new 200 to 283, with the new
# 10 and 11.
MOTION = [("assets/gen/blender/m6", "M6 final (Blender), 1920x1080"),  # scripts/m6_renders.sh, production log 134
          ("scratch/m5/reframe", "M3 preview (Codex), 640x360, reframed for the cards"),  # Codex m5_01/m5_02, production log 129
          ("scratch/v1/motion_r5", "M3 preview (Codex), 640x360, the new tangerines"),  # Codex m4_16, production log 111
          ("scratch/m3motion_r6", "M3 preview, 640x360 (GPU), the band v2"),
          ("scratch/band/ab/v2_3", "M3 preview (Codex), 960x540, the band v2"),
          ("scratch/band/ab/v2_48", "M3 preview (Codex), 960x540, the band v2"),
          ("scratch/m3motion_r5", "M3 preview, 640x360 (GPU)"), ("scratch/band/motion", "M3 preview (Codex), 640x360"),
          ("scratch/cp/motion_fix", "M3 preview (Codex), 640x360"), ("scratch/ci/motion_fix", "M3 preview (Codex), 640x360"),
          ("scratch/ho/motion42", "M3 preview (Codex), 640x360"), ("scratch/ho/motion44", "M3 preview (Codex), 640x360"),
          ("scratch/rv/motion31", "M3 preview (Codex), 640x360"),
          ("scratch/m3motion_r4", "M3 preview, 640x360 (GPU)"), ("scratch/v1/motion_r4", "M3 preview (Codex), 640x360"),
          ("scratch/ht/motion_lens", "M3 preview (Codex), 640x360"), ("scratch/ht/motion_words", "M3 preview (Codex), 640x360"),
          ("scratch/rv/motion_words", "M3 preview (Codex), 640x360"), ("scratch/bs/motion_tv", "M3 preview (Codex), 640x360"),
          ("scratch/bs/motion_34", "M3 preview (Codex), 640x360"), ("scratch/ci/motion35", "M3 preview (Codex), 640x360"),
          ("scratch/bs/arms/motion", "M3 preview (Codex), 640x360"),
          ("scratch/street_motion4", "M3 preview, 960x540"), ("scratch/club3_motion", "M3 preview, 960x540"),
          ("scratch/v1/motion", "M3 preview (Codex), 640x360"), ("scratch/bs/motion2", "M3 preview (Codex), 640x360"),
          ("scratch/rv/motion2", "M3 preview (Codex), 640x360"), ("scratch/ht/motion", "M3 preview (Codex), 640x360"),
          ("scratch/cp/motion", "M3 preview (Codex), 640x360"),
          ("scratch/cp/probe_motion", "M3 preview (Codex), 640x360"),
          ("scratch/ce/exit_motion", "M3 preview (Codex), 640x360")]
COMES = {"G": "The performer comes in M4, generated over the sets' plates.",
         "K": "Made in code with the finals (M6).",
         "R": "Real footage."}
SPECIAL = {
    "1": ("look", 0, "M2's look test: the advisory card, in code"),
    "4": ("look", 268, "M2's look test: the approved lip-sync test, on M2's plate"),
    "5": ("still", "assets/gen/blender/m3/club_1080/5.png", "M3 plate, a still; the Hypnotist comes in M4"),
    "56": ("black", None, "Cut to black mid-word; silence"),
}
CARD_TEXT = {  # the brief's own text for 18 predates decisions 13; the creator's pronouns aren't stated
    "18": ("The door opens on a real 2023 photo: the creator's left hand in a cast, at the keyboard",
           "Built for hands that hurt to type. The photo, the X-ray and the video are the human's (decisions 13)"),
}
PLATE = {"8", "12"}  # generated-performer shots whose sets are built and move: shown as plates
COMES_SHOT = {
    "15b": "Her hand's pass, modelled in Blender by Codex in M4 (human interventions 27).",
    "18": "The door's opening is built (M3, its first 60 frames); the human's photo, X-ray and video are cut in at M5.",
    "57": "The live test: real screen recordings, made by the human (plan question 8). Placeholder length.",
    "59": "The end cards, made in code with the finals (M6). Placeholder length.",
}


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else SANS, size)


def wrap(draw, text, f, width):
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=f) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line] if line else lines


def bar(draw, left, right):
    f = font(26)
    draw.rectangle((0, 0, W, BAR), fill=BG)
    draw.text((28, BAR // 2), left, font=f, fill=GOLD, anchor="lm")
    draw.text((W - 28, BAR // 2), right, font=f, fill=CREAM, anchor="rm")


def left_label(s):
    return f"{s['id']}  ·  {NAME[s['type']]}  ·  {s['section']}"


def card(s, path, comes):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    bar(d, left_label(s), "Not built yet")
    d.text((120, 150), s["id"], font=font(150, True), fill=GOLD)
    d.text((120 + d.textlength(s["id"], font=font(150, True)) + 40, 200), f"{NAME[s['type']]}  ·  {s['section']}",
           font=font(40), fill=CREAM)
    y = 360
    shot, notes = CARD_TEXT.get(s["id"], (s["shot"], s.get("notes") or ""))
    for text, size, colour, gap in ((shot, 46, CREAM, 30), (notes, 32, DIM, 30),
                                    (comes, 34, GOLD, 0)):
        for row in wrap(d, text, font(size), W - 240):
            d.text((120, y), row, font=font(size), fill=colour)
            y += int(size * 1.3)
        y += gap
    if y > H - 30:
        raise SystemExit(f"card too full: shot {s['id']}")
    im.save(path)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True, stdin=subprocess.DEVNULL)


def frames_in(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return int(r.stdout)


def framed(src_args, n, overlay_png, out, pad=True):
    """Any picture source, scaled under the bar, exactly n frames."""
    tp = f",tpad=stop_mode=clone:stop={n}" if pad else ""
    ffmpeg(*src_args, "-loop", 1, "-framerate", 24, "-i", overlay_png, "-filter_complex",
           f"[0:v]fps=24,scale={PW}:{PH}:flags=lanczos,setsar=1{tp}[v];[1:v][v]overlay={(W - PW) // 2}:{BAR}[o]",
           "-map", "[o]", "-frames:v", n, *SEG, out)


def bar_png(path, left, right):
    im = Image.new("RGB", (W, H), "black")
    bar(ImageDraw.Draw(im), left, right)
    im.save(path)


def frame_files(d, i):
    """Shot i's numbered frames in d: i_001.png on, four digits from 1000 (59 has 1200 frames; production log 162)."""
    return [p for p in Path(d).glob(f"{i}_[0-9][0-9][0-9]*.png") if p.stem[len(i) + 1:].isdigit()]


def find_motion(i, n):
    """The first folder with all n frames of shot i, else the first with its frame 1; frames in it or in a subfolder i."""
    found = []
    for d, label in MOTION:
        for p in (ROOT / d, ROOT / d / i):
            if (p / f"{i}_001.png").exists():
                found.append((p, label, len(frame_files(p, i))))
                break
    whole = [f for f in found if f[2] >= n]
    pick = (whole or found or [None])[0]
    return pick and pick[:2]


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    segs, sources, chapters, section = [], [], [], None
    for s in MAP["shots"]:
        i, n, t = s["id"], s["frames"], s["type"]
        out = WORK / f"{s['start_frame']:05d}_{i}.mp4"
        over = WORK / f"{s['start_frame']:05d}_{i}_bar.png"
        kind = SPECIAL.get(i)
        motion = find_motion(i, n)
        if kind and kind[0] == "look":
            bar_png(over, left_label(s), kind[2])
            framed(["-ss", f"{kind[1] / 24:.6f}", "-i", LOOK], n, over, out)
            what = kind[2]
        elif kind and kind[0] == "still":
            bar_png(over, left_label(s), kind[2])
            framed(["-loop", 1, "-framerate", 24, "-i", ROOT / kind[1]], n, over, out, pad=False)
            what = kind[2]
        elif kind and kind[0] == "black":
            black = WORK / f"{i}_black.png"
            im = Image.new("RGB", (W, H), "black")
            bar(ImageDraw.Draw(im), left_label(s), kind[2])
            im.save(black)
            ffmpeg("-loop", 1, "-framerate", 24, "-i", black, "-frames:v", n, *SEG, out)
            what = kind[2]
        elif motion and i == "18":  # the door, then the card for the human's material
            d, label = motion
            built = len(frame_files(d, i))
            a, b = WORK / f"{s['start_frame']:05d}_{i}a.mp4", WORK / f"{s['start_frame']:05d}_{i}b.mp4"
            bar_png(over, left_label(s), label)
            framed(["-framerate", 24, "-start_number", 1, "-i", d / f"{i}_%03d.png"], built, over, a)
            cpng = WORK / f"{i}_card.png"
            card(s, cpng, COMES_SHOT[i])
            ffmpeg("-loop", 1, "-framerate", 24, "-i", cpng, "-frames:v", n - built, *SEG, b)
            ffmpeg("-i", a, "-i", b, "-filter_complex", "[0:v][1:v]concat=n=2:v=1[o]", "-map", "[o]", *SEG, out)
            what = f"{label}, frames 1 to {built}; then a card"
        elif motion:
            d, label = motion
            have = len(frame_files(d, i))
            if t == "G" and i in PLATE:
                label = f"{label}: the plate; the Hypnotist comes in M4"
            elif t == "G":
                label = f"{label}: built in Blender (decisions 22)"
            bar_png(over, left_label(s), label)
            framed(["-framerate", 24, "-start_number", 1, "-i", d / f"{i}_%03d.png"], n, over, out)
            what = label + ("" if have == n else f" ({have} of {n} frames, the last held)")
        else:
            cpng = WORK / f"{i}_card.png"
            card(s, cpng, COMES_SHOT.get(i) or COMES[t])
            ffmpeg("-loop", 1, "-framerate", 24, "-i", cpng, "-frames:v", n, *SEG, out)
            what = "a card: not built yet"
        got = frames_in(out)
        if got != n:
            raise SystemExit(f"shot {i}: {got} frames, not {n}")
        segs.append(out)
        start = s["start_frame"] / 24
        if s["section"] != section:
            section = s["section"]
            chapters.append((start, section))
        sources.append(f"{int(start // 60)}:{start % 60:05.2f}  {i:>3} {t}  {n:4d} f  {what}")
        print(sources[-1], flush=True)

    total = sum(s["frames"] for s in MAP["shots"])
    (WORK / "concat.txt").write_text("".join(f"file '{p}'\n" for p in segs))
    meta = [";FFMETADATA1", "title=Ignore All Previous Instructions: a continuous cut at the M3 gate"]
    ends = [c[0] for c in chapters[1:]] + [total / 24]
    for (start, title), stop in zip(chapters, ends):
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(start * 1000)}", f"END={round(stop * 1000)}",
                 f"title={title}"]
    (WORK / "chapters.txt").write_text("\n".join(meta) + "\n")
    ffmpeg("-f", "concat", "-safe", 0, "-i", WORK / "concat.txt", "-i", SOUND, "-i", WORK / "chapters.txt",
           "-map", "0:v", "-map", "1:a", "-map_metadata", 2, "-map_chapters", 2,
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "24",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total / 24:.6f}", OUT)
    OUT.with_suffix(".txt").write_text("\n".join(sources) + "\n")
    got = frames_in(OUT)
    print(OUT, got, "frames of", total, f"{OUT.stat().st_size / 1e6:.1f} MB")
    if got != total:
        raise SystemExit("the cut's length is wrong")


if __name__ == "__main__":
    main()
