"""A continuous cut of the whole edit to the music, with what exists at the M4 gate: scripts/m3_cut.py's cut (human
interventions 13), each shot from the newest there is.

Every shot of timing/map.json at its own frames over the edit's sound, so the cut is in sync by construction. For each
shot, the first of:
1. the Hypnotist's working take composited over Codex's moving plate (config/picks.json "takes";
   assets/gen/m4/comp/<take>/, scripts/m4_composite.py), or over the hybrid's composite where one covers the frame (7,
   and 51's crowd and watch cuts);
1a. the hybrid's picked composite where one clip covers the whole shot (config/picks.json "takes", hyb_<clip>;
   assets/gen/m4/hybrid/<clip>/<tag>/, scripts/m4_hybrid.py; production log 106);
2. M4's Blender frames, as the live test's cut finds them (scripts/livetest_cut.py: the 1080 render of 44, Codex's plates,
   the crowd's shots, 29 and 51 assembled from their pieces);
3. M3's motion previews (scripts/m3_cut.py's list);
4. M2's look test for shot 1 (the advisory card), black for 56, else a card.
A bar over the picture names the shot and what is shown; each section is a chapter. A rough cut, without the look layer.
Usage (the project's Python, from the repository's root):

    .venv/bin/python -I scripts/m4_cut.py [out.mp4]

Writes its pieces to scratch/m4cut/ and the cut to review/m4/m4_cut.mp4, with its list of sources beside it (.txt)."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import m3_cut as cut  # noqa: E402
import livetest_cut as lt  # noqa: E402
import m4_composite as C  # noqa: E402

ROOT = cut.ROOT
WORK = ROOT / "scratch/m4cut"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "review/m4/m4_cut.mp4"
PICKS = json.load(open(ROOT / "config/picks.json")).get("takes", {})
SPECIAL = {k: v for k, v in cut.SPECIAL.items() if k in ("1", "56")}
M4_LABEL = {"14": "M4 (Codex): the crowd, in Blender", "15a": "M4 (Codex): the crowd, in Blender",
            "33": "M4 (Codex): the crowd, in Blender", "15b": "M4 (Codex): her hand's pass, in Blender",
            "5": "M4 (Codex): her arm, in Blender", "44": "M3's 44 at 1920x1080 (the live test's render)"}


def her_take(i):
    """The working take's composite of shot i, if it is whole: M6's at 1080 (decisions 55) before M4's."""
    pick = PICKS.get(f"m4_{i}")
    n = cut.MAP["shots"][IDS.index(i)]["frames"]
    hd = pick and C.HD_COMP / pick
    if hd and len(list(hd.glob(f"{i}_[0-9][0-9][0-9].png"))) >= n:
        return hd, f"M6: the Hypnotist, take {pick} through SeedVR2, over the set at 1080"
    d = pick and C.COMP / pick
    if d and len(list(d.glob(f"{i}_[0-9][0-9][0-9].png"))) >= n:
        kind = "LTX-2.3" if (C.CLIPS / f"m4_{i}" / f"{pick}.mp4").exists() else "LongCat"
        under = "the hybrid" if any(C.hybrid_frame(i, f) for f in range(1, n + 1)) else "Codex's moving plate"
        return d, f"M4: the Hypnotist, take {pick} ({kind}), over {under}"
    return None


def hybrid_shot(i):
    """The hybrid's picked composite of shot i, if one clip covers the whole shot."""
    n = cut.MAP["shots"][IDS.index(i)]["frames"]
    for clip, v in json.load(open(C.HYBRID_MANIFEST)).items():
        tag = PICKS.get(f"hyb_{clip}")
        if isinstance(v, dict) and v.get("shot") == i and v["first"] == 1 and v["last"] == n and tag and clip == i:
            hd = ROOT / "assets/gen/m6/hybrid" / clip / tag  # M6 at 1080 (decisions 55)
            if len(list(hd.glob(f"{i}_[0-9][0-9][0-9].png"))) >= n:
                return hd, f"M6 hybrid, take {tag}: Codex's room at 1080, the people through SeedVR2"
            d = ROOT / "assets/gen/m4/hybrid" / clip / tag
            if len(list(d.glob(f"{i}_[0-9][0-9][0-9].png"))) >= n:
                return d, f"M4 hybrid, take {tag}: Codex's room and staging, the people redrawn (FLUX.2, LTX-2.3)"
    return None


IDS = [s["id"] for s in cut.MAP["shots"]]


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    segs, sources, chapters, section = [], [], [], None
    for s in cut.MAP["shots"]:
        i, n, t = s["id"], s["frames"], s["type"]
        out = WORK / f"{s['start_frame']:05d}_{i}.mp4"
        over = WORK / f"{s['start_frame']:05d}_{i}_bar.png"
        kind = SPECIAL.get(i)
        found = her_take(i)
        if not found and not kind:
            found = hybrid_shot(i)
        if not found and not kind:
            d = lt.m4_frames(i)
            if d:
                label = M4_LABEL.get(i) or ("M4 plate (Codex): the set moving; the Hypnotist to come" if t == "G"
                                            else "M4 (Codex)")
                found = d, label
        if not found and not kind:
            found = cut.find_motion(i, n)
        if kind and kind[0] == "look":
            cut.bar_png(over, cut.left_label(s), kind[2])
            cut.framed(["-ss", f"{kind[1] / 24:.6f}", "-i", cut.LOOK], n, over, out)
            what = kind[2]
        elif kind and kind[0] == "black":
            black = WORK / f"{i}_black.png"
            im = Image.new("RGB", (cut.W, cut.H), "black")
            cut.bar(ImageDraw.Draw(im), cut.left_label(s), kind[2])
            im.save(black)
            cut.ffmpeg("-loop", 1, "-framerate", 24, "-i", black, "-frames:v", n, *cut.SEG, out)
            what = kind[2]
        elif found and i == "18":  # the door, then the card for the human's material
            d, label = found
            built = len(list(d.glob(f"{i}_[0-9][0-9][0-9].png")))
            a, b = WORK / f"{s['start_frame']:05d}_{i}a.mp4", WORK / f"{s['start_frame']:05d}_{i}b.mp4"
            cut.bar_png(over, cut.left_label(s), label)
            cut.framed(["-framerate", 24, "-start_number", 1, "-i", d / f"{i}_%03d.png"], built, over, a)
            cpng = WORK / f"{i}_card.png"
            cut.card(s, cpng, cut.COMES_SHOT[i])
            cut.ffmpeg("-loop", 1, "-framerate", 24, "-i", cpng, "-frames:v", n - built, *cut.SEG, b)
            cut.ffmpeg("-i", a, "-i", b, "-filter_complex", "[0:v][1:v]concat=n=2:v=1[o]", "-map", "[o]", *cut.SEG, out)
            what = f"{label}, frames 1 to {built}; then a card"
        elif found:
            d, label = found
            have = len(list(d.glob(f"{i}_[0-9][0-9][0-9].png")))
            cut.bar_png(over, cut.left_label(s), label)
            cut.framed(["-framerate", 24, "-start_number", 1, "-i", d / f"{i}_%03d.png"], n, over, out)
            what = f"{label}: {d.relative_to(ROOT)}" + ("" if have >= n else f" ({have} of {n} frames, the last held)")
        else:
            cpng = WORK / f"{i}_card.png"
            cut.card(s, cpng, cut.COMES_SHOT.get(i) or cut.COMES[t])
            cut.ffmpeg("-loop", 1, "-framerate", 24, "-i", cpng, "-frames:v", n, *cut.SEG, out)
            what = "a card: not built yet"
        got = cut.frames_in(out)
        if got != n:
            raise SystemExit(f"shot {i}: {got} frames, not {n}")
        segs.append(out)
        start = s["start_frame"] / 24
        if s["section"] != section:
            section = s["section"]
            chapters.append((start, section))
        sources.append(f"{int(start // 60)}:{start % 60:05.2f}  {i:>3} {t}  {n:4d} f  {what}")
        print(sources[-1], flush=True)

    total = sum(s["frames"] for s in cut.MAP["shots"])
    (WORK / "concat.txt").write_text("".join(f"file '{p}'\n" for p in segs))
    meta = [";FFMETADATA1", "title=Ignore All Previous Instructions: a continuous cut at the M4 gate"]
    ends = [c[0] for c in chapters[1:]] + [total / 24]
    for (start, title), stop in zip(chapters, ends):
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(start * 1000)}", f"END={round(stop * 1000)}",
                 f"title={title}"]
    (WORK / "chapters.txt").write_text("\n".join(meta) + "\n")
    cut.ffmpeg("-f", "concat", "-safe", 0, "-i", WORK / "concat.txt", "-i", cut.SOUND, "-i", WORK / "chapters.txt",
               "-map", "0:v", "-map", "1:a", "-map_metadata", 2, "-map_chapters", 2,
               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "24",
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total / 24:.6f}", OUT)
    OUT.with_suffix(".txt").write_text("\n".join(sources) + "\n")
    got = cut.frames_in(OUT)
    print(OUT, got, "frames of", total, f"{OUT.stat().st_size / 1e6:.1f} MB")
    if got != total:
        raise SystemExit("the cut's length is wrong")


if __name__ == "__main__":
    main()
