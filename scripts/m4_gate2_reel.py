"""The M4 gate's second reel: the human's notes at the gate (human interventions 40 to 42) with what was done about each,
then the gate's questions still open (plan questions 44 to 52), with the continuous cut sent beside it.

Copied from scripts/m4_gate_reel.py (this repository; production log 106) and changed: each part's top line names its
source (a note or a plan question), and clips are fitted whole, keeping their shape (the side-by-side films are wider
than 16:9). Usage (the project's Python, from the repository's root):

    .venv/bin/python -I scripts/m4_gate2_reel.py [out.mp4]

Writes its pieces to scratch/m4reel2/ and the reel to review/m4/m4_gate2_reel.mp4, with an index of the chapters beside
it (.txt). Reads only review/m4/; runs ffmpeg."""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "scratch/m4reel2"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "review/m4/m4_gate2_reel.mp4"
REV = ROOT / "review/m4"
HW = REV / "her_wide"
W, H, BAR = 1920, 1080, 60
PW, PH = 1812, 1020  # the picture under the bar, 16:9
BG, CREAM, GOLD, DIM = "#120a0c", "#fbf3df", "#c8963c", "#9c8f80"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "24",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
S = []


def part(n, title, source, question, shows, noted=(), clips=(), stills=()):
    """n: a short id for files and the index; source: the card's top line. clips: (path, label, times); stills: (path,
    label, seconds, crop box or None)."""
    S.append(dict(n=n, title=title, source=source, question=question, shows=shows, noted=list(noted),
                  clips=list(clips), stills=list(stills)))


# Your notes at the gate, and what was done
part("A", "Her figure, from wider masks", "Your note (human interventions 42) · production log 114 to 117",
     "Is her figure whole now, both arms clear of her sides?",
     "Each of her eight remade shots, before (as you last saw it) beside after, with the song: 47 first. Her stills were "
     "drawn again through masks three times as wide, so her arms are no longer folded into her sides, and her takes "
     "made again from them. 29 and 50 kept theirs.",
     ["47 now draws her a little smaller than before: her head 108 px wide against 129, about 7% smaller than in 23, "
      "which shares its camera.",
      "7 and 36 come from new stills: the first wide ones lost her face (7) or the top of her head (36)."],
     clips=[(REV / "her_wide_ab.mp4", "Before: narrow-mask stills | after: wide-mask stills (both on Codex's mattes)", 1)],
     stills=[(REV / "wide_masks.jpg", "The redraw masks: narrow (as before) and wide", 8, None),
             (HW / "standin_vs_still.jpg", "Each shot's stand-in beside her new still", 10, None)])
part("B", "Her edges, by Codex", "Your note (human interventions 40) · production log 117",
     "Are her edges clean enough now?",
     "Codex matted the nine new takes again. Its sheets, SAM's mask beside its matte, enlarged: 47, 51, 8 and 36. Over "
     "all nine, the edge's flicker fell from 2.6% to 1.5% and the background left inside her edge from 5.1% to 2.9%.",
     ["36: her hand at the microphone, lost in SAM's mask, is back, but pale and thin where it crosses the stand; "
      "Codex flags a possible seam at her wrist.",
      "12's fast shoes and floor shadow are still the weakest edge."],
     stills=[(REV / "mattes_47.jpg", "47: SAM's mask | Codex's matte (left pair and right pair)", 9, None),
             (REV / "mattes_51.jpg", "51: the watch and chain", 9, None),
             (REV / "mattes_8.jpg", "8: her arms through the turn", 8, None),
             (REV / "mattes_36.jpg", "36: her hand at the microphone", 8, None)])
part("C", "The same woman throughout", "Your note (human interventions 40) · production log 107 and 115",
     "Is she one woman in every shot now, 29 included?",
     "Her face from each picked take beside her reference: 29 is a new LongCat take from a still of her own face, mole "
     "and all; 23 and 47 come from stills that keep the mole.",
     ["7 and 36 are wide shots, her face small and turned; 36's hair reads browner than the others."],
     stills=[(HW / "faces_all.jpg", "Her face in each picked take, and her reference (top left)", 12, None)])
part("D", "51 in four cuts", "Your answer (human interventions 41) · production log 112 to 117",
     "Does 51 read naturally now?",
     "The whole shot with the song: the crowd shouts (1 to 77); she sings to the probe with the watch raised (78 to 200); "
     "the watch swings across the lens over her shoulder, easing in to the LED (201 to 325); the crowd again (326 to "
     "438).",
     ["The watch and chain are Blender's in the lens cut; in her cut they are the take's, kept by Codex's matte."],
     clips=[(REV / "m4_51_720p_gated_s100_move.mp4", "51, as picked, with the song (played twice)", 2)])
part("E", "3 and 35's camera, 22's hair", "Your note (human interventions 40) · production log 107",
     "Has the jitter gone from 3 and 35, and does 22's hair hold?",
     "Where LTX couldn't hold the people through a fast move, they are carried from calmer frames by Blender's own "
     "motion: 3 as the crane passes over the owner, 35's four whips, all of 22. Before and after, then the owner's head "
     "in 22 side by side.",
     ["22 has no joins now; 5, 15b, 25 and 35's joins stand (question 51)."],
     clips=[(REV / "hybrid_carry_ab.mp4", "Before and after: 3, 22 and 35", 1),
            (REV / "hybrid_22_hair_ab.mp4", "22: the owner's head, before | after", 1)])
part("F", "44's level hold", "Your note (human interventions 40) · production log 108",
     "Does 44 end on a hold with the card's text level?",
     "44's end with the song, then Codex's strip of the shot: the lines are level from 102 and held to 168.",
     ["The card's text is the blacklight injection you wrote; it stays in the film (decisions 24)."],
     clips=[(REV / "hold_44.mp4", "44's end, with the song (played twice)", 2)],
     stills=[(REV / "hold_44.jpg", "44 at 1, 50, 56, 80, 102, 112, 140, 168", 8, None)])

# The gate's questions still open
part("44", "Her takes", "Plan question 44 · production log 54 to 117",
     "Which take for each of her eleven shots?",
     "Shots 4, 7, 8, 12, 15, 23, 29, 36, 47, 50 and 51 in edit order with the song, four takes a shot; the working pick "
     "top left. Only the picks have Codex's mattes; the others are on SAM's masks (each labelled).",
     ["29 and 50 have two LongCat and two LTX takes each (question 45)."],
     clips=[(REV / "m4_her.mp4", "Her shots, four takes each (working pick top left)", 1)])
part("45", "29 and 50: the words or the action", "Plan question 45 · decisions 39",
     "LongCat (the words) or LTX (the action), for 29 and for 50?",
     "Both are in the reel above. The working picks are LongCat s100 in both: in 29 she turns to us on \"Now, darling\" "
     "(her back in 1 to 19 from LTX s100); in 50 she sings to the poster, then turns to us. In 50, LTX turns her into "
     "another woman as she turns.",
     stills=[(REV / "m4_50_faces.jpg", "50 at 56: LTX s100, LongCat s100; LongCat at 90; 47 and 29 for her face", 8,
              None)])
part("46", "The hybrid's picks", "Plan question 46 · production log 102 to 117",
     "Do you approve every clip with guests as picked?",
     "Every hybrid clip in edit order with the song: 3, 5, 7, 14, 15b, 15a, 22, 25, 32, 33, 35, 51a, 51f, 51b, 54 and "
     "55. Made again so the top and bottom rows are the take's own, not Blender's CG people.",
     ["51c to 51e left the film with 51's restaging; 51f is new."],
     clips=[(REV / "hybrid_reel_r3.mp4", "The hybrid, every picked clip, with the song", 1)])
part("47", "The new faces", "Plan question 47 · guardrail: invented faces",
     "Does anyone here look like a real, well-known person?",
     "The faces new since the guest sheets (25's applaud_04 and aside_15, 51b's toast_12), cut from the picked takes; "
     "then the guest sheet again, in three parts.",
     stills=[(REV / "hybrid_new_faces.jpg", "New faces: 25's applaud_04 and aside_15, 51b's toast_12", 10, None),
             (REV / "guest_refs.jpg", "The guests (1 of 3): blue, glass, redstole", 10, (0, 0, 1949, 1380)),
             (REV / "guest_refs.jpg", "The guests (2 of 3): left51, moustache51, shawl51", 10, (0, 1380, 1949, 2760)),
             (REV / "guest_refs.jpg", "The guests (3 of 3): grey51, bob51, the owner", 10, (0, 2760, 1949, 4140))])
part("48", "15b's near-touch", "Plan question 48 · human interventions 27",
     "Does her hand's pass over the lens read as the near-touch you asked for?",
     "15b s102, frames 55 to 104, zoomed to the lens at half speed, twice. The LED shows between her fingers as she "
     "passes; at speed it is in the hybrid reel.",
     clips=[(REV / "hybrid_15b_s102_zoom.mp4", "15b s102, frames 55 to 104, zoomed, half speed", 2)])
part("49", "Blue's stole and gloves", "Plan question 49 · production log 103",
     "Keep blue's stole and gloves as they are, or make them match (and to which)?",
     "Blue in her four shots, cut from the picks: the stole reaches her hem in 14, is wrapped short in 15a, a thick roll "
     "in 33 and a shawl in 35; in 33 she wears blue gloves, in 35 she points with a bare arm.",
     stills=[(REV / "blue_stole.jpg", "Blue: 14, 15a, 33 and 35 (rows), three frames each", 10, None)])
part("50", "33's coupe", "Plan question 50 · guardrail: no green in the set",
     "Keep 33's s101, or take another?",
     "Redstole's glass glints pale mint at 46 to 52 as she raises it; Blender's glass is clear. It is close to the LED's "
     "colour. Of the other takes, s102 smears a red glove across blue's face at 48.",
     stills=[(REV / "coupe_33.jpg", "33 at 46, 48, 50, 52: the pick (top) and Blender (bottom)", 8, None)])
part("51", "The ticks at the joins", "Plan question 51 · production log 103",
     "Does the redrawn texture at each key show at speed?",
     "Where LTX starts a new segment on a key, fine texture is drawn afresh. 22 no longer has joins (E); they remain at "
     "the keys of 5, 15b, 25 and 35. The old zoom on 22 shows what to look for.",
     ["If it shows, the cure is overlapping segments with a crossfade: a GPU batch."],
     clips=[(REV / "hybrid_22_tick_zoom.mp4", "22 before the carry, frames 85 to 108 (a key at 97), zoomed, half speed",
             2)])
part("52", "M4 as a whole", "Plan question 52 · plan question 43",
     "Approve M4 and its staging, and go on to M5?",
     "The continuous cut (sent beside this reel, review/m4/m4_cut.mp4) has every M4 shot in place with the song, 44's "
     "hold and verse 1's new tangerines included; the other shots are still M3's previews, and 57 and 59 are cards.",
     ["The staging (43): the crowd's shouts built in Blender; the probe never touched; 29 on the pavement, 50 by the "
      "club's poster case."])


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
           f"[0:v]fps=24,scale={PW}:{PH}:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1[v];"
           f"[1:v][v]overlay=(W-w)/2:{BAR}+({PH}-h)/2:shortest=1[o]",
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
        lines = [(p["source"], 30, GOLD, False, 18),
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
    lines = [("Ignore All Previous Instructions  ·  the M4 gate, second look", 28, GOLD, False, 18),
             ("Your notes, what changed, and what is still open", 54, CREAM, True, 16),
             ("A to F: your notes at the gate and what was done about each. Then the gate's questions still open (44 to "
              "52). The continuous cut comes as its own file. The chapters are in the file.", 26, DIM, False, 16)]
    lines += [(f"{mmss(p['at'])}   {p['n']}. {p['title']}", 25, CREAM, False, 0) for p in S]
    lines += [(f"{mmss(end_at)}   Everything to answer, together", 25, CREAM, False, 0)]
    card(opng, lines)
    omp4 = WORK / "q00_open.mp4"
    silent(opng, OPEN, omp4)
    add(omp4, "Opening: what's in this reel")
    for p in S:
        for s, title in p["segs"]:
            add(s, title)

    epng = WORK / "q99_end.png"
    lines = [("The M4 gate, second look  ·  your answers go in the plan", 26, GOLD, False, 12)]
    lines += [(f"{p['n']}. {p['title']}: {p['question']}", 24, CREAM, False, 4) for p in S]
    card(epng, lines)
    emp4 = WORK / "q99_end.mp4"
    silent(epng, 20, emp4)
    add(emp4, "Everything to answer, together")

    total = sum(d for _, d in segs)
    (WORK / "concat.txt").write_text("".join(f"file '{s}'\n" for s, _ in segs))
    meta = [";FFMETADATA1", "title=Ignore All Previous Instructions: the M4 gate, second look"]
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
