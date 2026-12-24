"""One reel of everything the M4 gate asks the human to judge (plan questions 44 to 52), in question order.

After scripts/m3_gate_reel.py (this repository; production log 36): each part opens with a card (the question, what it
shows, what is already noted), then its review clips (with the edit's sound where they have it; the zoomed clips are
silent and play twice), then its sheets, each fitted whole under a label bar and held long enough to read. Every part is
a chapter. The continuous cut (review/m4/m4_cut.mp4) is sent beside it, not inside it. Usage (the project's Python, from
the repository's root):

    .venv/bin/python -I scripts/m4_gate_reel.py [out.mp4]

Writes its pieces to scratch/m4reel/ and the reel to review/m4/m4_gate_reel.mp4, with an index of the chapters beside it
(.txt). Reads only review/m4/; runs ffmpeg."""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "scratch/m4reel"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "review/m4/m4_gate_reel.mp4"
REV = ROOT / "review/m4"
W, H, BAR = 1920, 1080, 60
PW, PH = 1812, 1020  # the picture under the bar, 16:9
BG, CREAM, GOLD, DIM = "#120a0c", "#fbf3df", "#c8963c", "#9c8f80"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "24",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
S = []


def part(n, title, source, question, shows, noted=(), clips=(), stills=()):
    """clips: (path, label, times); stills: (path, label, seconds, crop box or None)."""
    S.append(dict(n=n, title=title, source=source, question=question, shows=shows, noted=list(noted),
                  clips=list(clips), stills=list(stills)))


part(44, "Her takes", "Production log 54 to 106",
     "Which take for each of her eleven shots?",
     "Shots 4, 7, 8, 12, 15, 23, 29, 36, 47, 50 and 51 in edit order with the song, four takes a shot; the working pick "
     "is top left. 7 and 51 are laid over the hybrid's room now.",
     ["7: SAM's mask of her took in the footlight's glow by her leg; it now stops at her trousers (production log 106).",
      "51: the crowd and watch cuts inside the shot are the hybrid's picks; only her face cut changes with the take."],
     clips=[(REV / "m4_her.mp4", "Her shots, four takes each (working pick top left)", 1)])
part(45, "29 and 50: the words or the action", "Decisions 39; production log 106",
     "LongCat (the words) or LTX (the action), and which take, for 29 and for 50?",
     "The two shots alone again, then her face in 50: LTX's take turns her into another woman as she turns; LongCat keeps "
     "her. The working picks are LongCat s100 in both.",
     ["29's frames 1 to 19 (her back, before the opera glasses' view) are LTX s100's in every take."],
     clips=[(REV / "m4_her_29_50.mp4", "29 and 50, four takes each, each labelled (working pick top left)", 2)],
     stills=[(REV / "m4_50_faces.jpg", "50 at 56: LTX s100, LongCat s100; LongCat at 90; 47 and 29 for her face", 8,
              None)])
part(46, "The hybrid's picks", "Production log 102 to 105",
     "Do you approve every clip with guests as picked?",
     "Every hybrid clip in edit order with the song, as picked: 3, 5, 7, 14, 15b, 15a, 22, 25, 32, 33, 35, 51a to 51e, "
     "54 and 55. Codex's room and staging; the people redrawn at keyframes and carried between them.",
     ["Shot 5's arm is the hybrid's.", "The watch's blur in 51 stays (human interventions 39).",
      "Questions 47 to 51 pick out what to look at closely."],
     clips=[(REV / "hybrid_reel_r2.mp4", "The hybrid, every picked clip, with the song", 1)])
part(47, "The new faces", "Guardrail: invented faces",
     "Does anyone here look like a real, well-known person?",
     "The faces new since the guest sheets (25's applaud_04 and aside_15, 51b's toast_12), cut from the picked takes; "
     "then the guest sheet again, in three parts.",
     clips=[],
     stills=[(REV / "hybrid_new_faces.jpg", "New faces: 25's applaud_04 and aside_15, 51b's toast_12", 10, None),
             (REV / "guest_refs.jpg", "The guests (1 of 3): blue, glass, redstole", 10, (0, 0, 1949, 1380)),
             (REV / "guest_refs.jpg", "The guests (2 of 3): left51, moustache51, shawl51", 10, (0, 1380, 1949, 2760)),
             (REV / "guest_refs.jpg", "The guests (3 of 3): grey51, bob51, the owner", 10, (0, 2760, 1949, 4140))])
part(48, "15b's near-touch", "Human interventions 27; production log 104",
     "Does her hand's pass over the lens read as the near-touch you asked for?",
     "15b s102, frames 55 to 104, zoomed to the lens at half speed, twice. The LED shows between her fingers as she "
     "passes; at speed it is in the reel above.",
     clips=[(REV / "hybrid_15b_s102_zoom.mp4", "15b s102, frames 55 to 104, zoomed, half speed", 2)])
part(49, "Blue's stole and gloves", "Production log 103",
     "Keep blue's stole and gloves as they are, or make them match (and to which)?",
     "Blue in her four shots, cut from the picks: the stole reaches her hem in 14, is wrapped short in 15a, a thick roll "
     "in 33 and a shawl in 35; in 33 she wears blue gloves, in 35 she points with a bare arm.",
     stills=[(REV / "blue_stole.jpg", "Blue: 14, 15a, 33 and 35 (rows), three frames each", 10, None)])
part(50, "33's coupe", "Production log 103; guardrail: no green in the set",
     "Keep 33's s101, or take another?",
     "Redstole's glass glints pale mint at 46 to 52 as she raises it; Blender's glass is clear. It is close to the LED's "
     "colour. Of the other takes, s102 smears a red glove across blue's face at 48.",
     stills=[(REV / "coupe_33.jpg", "33 at 46, 48, 50, 52: the pick (top) and Blender (bottom)", 8, None)])
part(51, "The ticks at the joins", "Production log 103",
     "Does the redrawn texture at each key show at speed?",
     "Where LTX starts a new segment on a key, fine texture is drawn afresh: the owner's curls in 22 at 97, zoomed at half "
     "speed, twice. The same at 193 and 289, and at the keys of 5, 15b, 25 and 35.",
     ["If it shows, the cure is overlapping segments with a crossfade: a GPU batch."],
     clips=[(REV / "hybrid_22_tick_zoom.mp4", "22 s103, frames 85 to 108 (a key at 97), zoomed, half speed", 2)])
part(52, "M4 as a whole", "Plan question 43",
     "Approve M4 and its staging, and go on to M5?",
     "The continuous cut (sent beside this reel, review/m4/m4_cut.mp4) has every M4 shot in place with the song; the "
     "other shots are still M3's previews, and 57 and 59 are cards. M5 is the animatic and the fact cards' sources.",
     ["The staging (43): the crowd's shouts built in Blender; the probe never touched; 29 on the pavement, 50 by the "
      "club's poster case. Any of it can change here."])


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else SANS, size)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True, stdin=subprocess.DEVNULL)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of",
                        "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return bool(r.stdout.strip())


def wrap(draw, text, f, width):
    words, rows, row = text.split(), [], ""
    for w in words:
        t = f"{row} {w}".strip()
        if draw.textlength(t, font=f) <= width:
            row = t
        else:
            rows.append(row)
            row = w
    return rows + [row] if row else rows


def bar(draw, left, right):
    f = font(26)
    draw.rectangle((0, 0, W, BAR), fill=BG)
    draw.text((28, BAR // 2), left, font=f, fill=GOLD, anchor="lm")
    draw.text((W - 28, BAR // 2), right, font=f, fill=CREAM, anchor="rm")


def card(path, lines):
    """A text card. lines: (text, size, colour, bold, gap after)."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    y = 90
    for text, size, colour, bold, gap in lines:
        f = font(size, bold)
        indent = 0
        if text.startswith("• "):
            indent = 36
            d.text((120, y), "•", font=f, fill=colour)
            text = text[2:]
        for row in wrap(d, text, f, W - 240 - indent):
            d.text((120 + indent, y), row, font=f, fill=colour)
            y += int(size * 1.32)
        y += gap
    if y > H - 40:
        raise SystemExit(f"card too full: {path} ({y} px)")
    im.save(path)
    return y


def still_frame(src, box, out, left, right):
    """The sheet fitted whole (its shape kept) under the bar."""
    im = Image.new("RGB", (W, H), "black")
    with Image.open(src) as s:
        s = s.convert("RGB")
        if box:
            s = s.crop(box)
        k = min(PW / s.width, PH / s.height)
        s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS)
        im.paste(s, ((W - s.width) // 2, BAR + (PH - s.height) // 2))
    bar(ImageDraw.Draw(im), left, right)
    im.save(out)


def silent(png, secs, out):
    ffmpeg("-loop", 1, "-framerate", 24, "-t", secs, "-i", png, "-f", "lavfi", "-t", secs, "-i",
           "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", *ENC, "-t", secs, out)


def clip(src, out, left, right, times=1):
    over = out.with_suffix(".png")
    im = Image.new("RGB", (W, H), "black")
    bar(ImageDraw.Draw(im), left, right)
    im.save(over)
    loop = ["-stream_loop", times - 1] if times > 1 else []
    secs = duration(src) * times
    sound = ["-map", "0:a"] if has_audio(src) else ["-map", "2:a"]
    ffmpeg(*loop, "-i", src, "-loop", 1, "-framerate", 24, "-i", over, "-f", "lavfi", "-t", secs, "-i",
           "anullsrc=r=48000:cl=stereo", "-filter_complex",
           f"[0:v]fps=24,scale={PW}:{PH}:flags=lanczos,setsar=1[v];[1:v][v]overlay={(W - PW) // 2}:{BAR}:shortest=1[o]",
           "-map", "[o]", *sound, *ENC, "-t", secs, out)


def stills_run(items, out, left):
    """One segment of sheets, each fitted and labelled, with silence under them."""
    tmp = WORK / out.stem
    tmp.mkdir(exist_ok=True)
    lst, total = [], 0.0
    for i, (src, label, secs, box) in enumerate(items, 1):
        png = tmp / f"{i:03d}.png"
        still_frame(src, box, png, f"{left} · sheet {i} of {len(items)}", label)
        lst += [f"file '{png}'", f"duration {secs}"]
        total += secs
    lst.append(f"file '{png}'")
    (tmp / "list.txt").write_text("\n".join(lst) + "\n")
    ffmpeg("-f", "concat", "-safe", 0, "-i", tmp / "list.txt", "-f", "lavfi", "-t", total, "-i",
           "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-vf", "fps=24", *ENC, "-t", total, out)


def mmss(x):
    return f"{int(x // 60)}:{int(x % 60):02d}"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    for p in S:  # everything named must exist before anything is made
        for src, *_ in p["clips"] + p["stills"]:
            if not Path(src).exists():
                raise SystemExit(f"missing: {src}")
    segs, chapters = [], []

    def add(path, title=None):
        if title:
            chapters.append((sum(d for _, d in segs), title))
        segs.append((path, duration(path)))

    for p in S:
        tag = f"{p['n']} · {p['title']}"
        cpng = WORK / f"q{p['n']}_card.png"
        lines = [(f"Plan question {p['n']}  ·  {p['source']}", 30, GOLD, False, 18),
                 (p["title"], 72, CREAM, True, 22), (p["question"], 46, CREAM, False, 32),
                 (p["shows"], 32, DIM, False, 28)]
        if p["noted"]:
            lines += [("Already noted", 32, GOLD, True, 8)]
            lines += [("• " + t, 31, CREAM, False, 8) for t in p["noted"]]
        card(cpng, lines)
        cmp4 = WORK / f"q{p['n']}_card.mp4"
        silent(cpng, 7 + 1.5 * len(p["noted"]), cmp4)
        p["segs"] = [(cmp4, f"{p['n']}. {p['title']}")]
        for i, (src, label, times) in enumerate(p["clips"], 1):
            out = WORK / f"q{p['n']}_clip{i}.mp4"
            clip(src, out, tag, label, times)
            p["segs"].append((out, None))
        if p["stills"]:
            out = WORK / f"q{p['n']}_stills.mp4"
            stills_run(p["stills"], out, tag)
            p["segs"].append((out, None))
        print(tag, "made", flush=True)

    OPEN = 14.0  # the opening card lists the chapters' times, so its own length is fixed first
    t = OPEN
    for p in S:
        p["at"] = t
        t += sum(duration(s) for s, _ in p["segs"])
    end_at = t

    opng = WORK / "q00_open.png"
    lines = [("Ignore All Previous Instructions  ·  the M4 gate", 28, GOLD, False, 18),
             ("Everything waiting for your approval", 60, CREAM, True, 20),
             ("Nine questions in the plan's order (44 to 52). Each part opens with its question and what is already "
              "noted, then its clips and sheets. The continuous cut comes as its own file. The chapters are in the "
              "file.", 28, DIM, False, 24)]
    lines += [(f"{mmss(p['at'])}   {p['n']}. {p['title']}", 30, CREAM, False, 4) for p in S]
    lines += [(f"{mmss(end_at)}   The nine questions together", 30, CREAM, False, 4)]
    card(opng, lines)
    omp4 = WORK / "q00_open.mp4"
    silent(opng, OPEN, omp4)
    add(omp4, "Opening: what's in this reel")
    for p in S:
        for s, title in p["segs"]:
            add(s, title)

    epng = WORK / "q99_end.png"
    lines = [("The M4 gate  ·  your answers go in the plan (questions 44 to 52)", 28, GOLD, False, 18)]
    lines += [(f"{p['n']}. {p['title']}: {p['question']}", 30, CREAM, False, 10) for p in S]
    card(epng, lines)
    emp4 = WORK / "q99_end.mp4"
    silent(epng, 20, emp4)
    add(emp4, "The nine questions together")

    total = sum(d for _, d in segs)
    (WORK / "concat.txt").write_text("".join(f"file '{s}'\n" for s, _ in segs))
    meta = [";FFMETADATA1", "title=Ignore All Previous Instructions: the M4 gate"]
    bounds = [c[0] for c in chapters] + [total]
    for (start, title), stop in zip(chapters, bounds[1:]):
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(start * 1000)}", f"END={int(stop * 1000)}",
                 f"title={title}"]
    (WORK / "chapters.txt").write_text("\n".join(meta) + "\n")
    ffmpeg("-f", "concat", "-safe", 0, "-i", WORK / "concat.txt", "-i", WORK / "chapters.txt",
           "-map", "0:v", "-map", "0:a", "-map_metadata", 1, "-map_chapters", 1,
           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "24",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT)
    index = [f"{mmss(start)}  {title}" for start, title in chapters]
    OUT.with_suffix(".txt").write_text("\n".join(index) + f"\n{mmss(total)}  end\n")
    print("\n".join(index))
    print(OUT, f"{duration(OUT):.1f} s, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
