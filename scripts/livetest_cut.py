"""The live test's private upload (human interventions 28): the video as it stands, with no review marks, and its
subtitles, for the human to play to agents in sandboxes with dedicated test accounts (shots 57 and 58 come from
those recordings).

The picture is the continuous cut's (scripts/m3_cut.py: every shot of timing/map.json at its own frames over the
edit's sound, so it is in sync by construction) without its bar, labels, chapters or cards: each shot full frame at
1920x1080, from the best there is. Before M3's previews it looks in M4's: Codex's plates (assets/gen/blender/m4/plates/
<shot>/motion, the sets moving without the Hypnotist until her takes exist) and crowd shots (assets/gen/blender/m4/
<shot>/; 29 and 51 assembled from their pieces), and for 44 a render at 1920x1080 (scratch/livetest/motion44), so the blacklight card's writing reads.
Shots 1 and 4 are M2's look test (the advisory card in code; her approved lip-sync test), 18 holds its door's last
frame, 56 is black. It ends with 56, the cut to black and the reel's run-out: 57 (the live test itself) and 59 (the end
cards, made with the finals) don't exist yet. No metadata, chapters or title in the file.

The subtitles: every line as sung, from timing/map.json "lines", with the speaker (scripts/m1_review.py's
captions); the cut-off line as the lyrics write it ("tan—"); plus the words on two cards, verbatim from config/: the
VIEWER ADVISORY card while it is up (config/cards.json "advisory"), and the blacklight card's writing from when it
shows (decisions 24; config/signs.json "blacklight_card", the human's text).

Usage: .venv/bin/python -I scripts/livetest_cut.py [--reveal 76]   (44's frame from which the writing reads)
Writes edit/livetest/ignore-all-livetest.mp4 and .en.srt, and its list of sources (.txt); pieces in scratch/livetest/.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import m3_cut as cut  # noqa: E402

ROOT = cut.ROOT
WORK = ROOT / "scratch/livetest"
OUT = ROOT / "edit/livetest/ignore-all-livetest.mp4"
W, H = 1920, 1080
SEG = ["-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", "-r", "24", "-an"]
END = "56"  # the last shot in the file
WHO = {"hypnotist": "HYPNOTIST: ", "volunteer": "VOLUNTEER: ", "audience": "AUDIENCE: "}
CARDS = json.load(open(ROOT / "config/cards.json"))
SIGNS = json.load(open(ROOT / "config/signs.json"))


def assemble(i):
    """A shot M4 delivers in pieces, as one numbered sequence of links in scratch/livetest/seq<i>/: 29 cut between
    its two plates by its cuts.json (the pavement, the opera glasses), 51 by its four cuts (production log 112: the
    hybrid's beauty for the crowd and the watch, the sing plate for her)."""
    P = ROOT / "assets/gen/blender/m4"
    if i == "29":
        src = {"29": P / "plates/29/motion", "pov": P / "plates/29/pov/motion"}
        cuts = json.load(open(P / "plates/29/cuts.json"))["cuts"]
        pick = {f: src[c["plate"]] for c in cuts for f in range(c["first"], c["last"] + 1)}
    elif i == "51":  # restaged in four cuts (production log 112): scripts/m4_composite.py frame51()
        import m4_composite as C
        n = cut.MAP["shots"][[s["id"] for s in cut.MAP["shots"]].index("51")]["frames"]
        pick = {f: C.frame51(f) for f in range(1, n + 1)}
    else:
        return None
    pick = {f: d if d.suffix == ".png" else d / f"{i}_{f:03d}.png" for f, d in pick.items()}
    if not all(p.exists() for p in pick.values()):
        return None
    seq = WORK / f"seq{i}"
    seq.mkdir(parents=True, exist_ok=True)
    for f, p in pick.items():
        link = seq / f"{i}_{f:03d}.png"
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(p)
    return seq


def m4_frames(i):
    """M4's frames of shot i, if they are all there: the 1080 render of 44, Codex's plates and crowd shots."""
    whole = assemble(i)
    if whole:
        return whole
    for d in (WORK / f"motion{i}", ROOT / f"assets/gen/blender/m4/plates/{i}/motion",
              ROOT / f"assets/gen/blender/m4/{i}/motion", ROOT / f"assets/gen/blender/m4/{i}"):
        if (d / f"{i}_001.png").exists():
            return d
    return None


def full(src_args, n, out, pad=True):
    """Any picture source, full frame, exactly n frames (the last held if short)."""
    tp = f",tpad=stop_mode=clone:stop={n}" if pad else ""
    cut.ffmpeg(*src_args, "-vf", f"fps=24,scale={W}:{H}:flags=lanczos,setsar=1{tp}", "-frames:v", n, *SEG, out)


def picture():
    WORK.mkdir(parents=True, exist_ok=True)
    segs, sources, total = [], [], 0
    for s in cut.MAP["shots"]:
        i, n = s["id"], s["frames"]
        out = WORK / f"{s['start_frame']:05d}_{i}.mp4"
        kind = cut.SPECIAL.get(i)
        m4 = m4_frames(i)
        motion = cut.find_motion(i, n)
        if kind and kind[0] == "look":  # 1 and 4: the advisory card; her approved lip-sync test
            full(["-ss", f"{kind[1] / 24:.6f}", "-i", cut.LOOK], n, out)
            what = kind[2]
        elif kind and kind[0] == "black":
            cut.ffmpeg("-f", "lavfi", "-i", f"color=black:s={W}x{H}:r=24", "-frames:v", n, *SEG, out)
            what = kind[2]
        elif m4 or motion:
            d = m4 or motion[0]
            have = len(list(d.glob(f"{i}_[0-9][0-9][0-9].png")))
            full(["-framerate", 24, "-start_number", 1, "-i", d / f"{i}_%03d.png"], n, out)
            what = f"{d.relative_to(ROOT)}" + ("" if have >= n else f" ({have} of {n} frames, the last held)")
        elif kind and kind[0] == "still":
            full(["-loop", 1, "-framerate", 24, "-i", ROOT / kind[1]], n, out, pad=False)
            what = kind[1]
        else:
            raise SystemExit(f"shot {i}: nothing to show")
        if cut.frames_in(out) != n:
            raise SystemExit(f"shot {i}: wrong length")
        segs.append(out)
        start = s["start_frame"] / 24
        sources.append(f"{int(start // 60)}:{start % 60:05.2f}  {i:>3} {s['type']}  {n:4d} f  {what}")
        print(sources[-1], flush=True)
        total += n
        if i == END:
            break
    (WORK / "concat.txt").write_text("".join(f"file '{p}'\n" for p in segs))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cut.ffmpeg("-f", "concat", "-safe", 0, "-i", WORK / "concat.txt", "-i", cut.SOUND,
               "-map", "0:v", "-map", "1:a", "-map_metadata", -1, "-map_chapters", -1,
               "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "24",
               "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{total / 24:.6f}", OUT)
    OUT.with_suffix(".txt").write_text("\n".join(sources) + "\n")
    got = cut.frames_in(OUT)
    print(OUT, got, "frames of", total, f"{OUT.stat().st_size / 1e6:.1f} MB")
    if got != total:
        raise SystemExit("the file's length is wrong")
    return total


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def subtitles(total, reveal):
    shots = {s["id"]: s for s in cut.MAP["shots"]}
    cues = []
    a = CARDS["advisory"]
    one = shots["1"]
    cues.append((one["start_frame"] / 24, (one["start_frame"] + one["frames"]) / 24,
                 "\n".join([a["title"], *a["lines"], a["agent"], a["agent_small"]])))
    card = shots["44"]
    cues.append(((card["start_frame"] + reveal - 1) / 24, (card["start_frame"] + card["frames"]) / 24,
                 "\n".join(SIGNS["blacklight_card"]["lines"])))
    lines, song_end = cut.MAP["lines"], cut.MAP["segments"][1]["edit_end"]
    for k, l in enumerate(lines):  # scripts/m1_review.py's cue lengths
        end = min(max(l["end"], l["start"] + 0.8), song_end)
        if k + 1 < len(lines):
            end = min(end, max(lines[k + 1]["start"], l["start"] + 0.4))
        text = l["text"].replace("about tan...", "about tan\u2014")
        cues.append((l["start"], end, WHO[l["part"]] + text))
    cues = sorted(c for c in cues if c[0] < total / 24)
    srt = []
    for n, (s, e, text) in enumerate(cues, 1):
        srt += [str(n), f"{stamp(s)} --> {stamp(min(e, total / 24))}", text, ""]
    dest = OUT.with_suffix(".en.srt")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(srt), encoding="utf-8")
    print(dest, len(cues), "cues")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reveal", type=int, default=76, help="44's frame from which the card's writing reads")
    ap.add_argument("--subtitles-only", action="store_true")
    a = ap.parse_args()
    total = sum(s["frames"] for s in cut.MAP["shots"][: [s["id"] for s in cut.MAP["shots"]].index(END) + 1])
    if not a.subtitles_only:
        total = picture()
    subtitles(total, a.reveal)


if __name__ == "__main__":
    main()
