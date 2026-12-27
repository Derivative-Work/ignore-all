"""The release's words off screen (production log 165), after Twelve Months' scripts/description.py and metadata.py
and Chapter One's scripts-adapt/metadata.py (same author, MIT), rewritten for this video's configs:

- docs/youtube_description.txt: the YouTube description from config/release.json, its chapters from the timing map's
  sections and every {t:<shot>} from the shot's start in the edit. Checked: at most 5,000 bytes (the Data API counts
  bytes), straight quotes only, no angle brackets (YouTube refuses them), the first chapter at 0:00 and every chapter
  10 s or longer.
- METADATA.md: the upload notes for the main video (the file, the titles, the description, the tags, the settings),
  with what is still open before the upload, and for the Shorts (config/shorts.json; production log 172): each one's
  file, title and description, checked as the main one is (bytes, straight quotes, no angle brackets).

Usage: .venv/bin/python -I scripts/metadata.py [tag, default rc3]   (tag: the release candidate the files are named with)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "rc3"
REL = json.loads((ROOT / "config/release.json").read_text())
MAP = json.loads((ROOT / "timing/map.json").read_text())
SHOT = {s["id"]: s for s in MAP["shots"]}
REPO = REL["repo"]
VIDEO = REL.get("video")  # the main video, once uploaded (human interventions 83): it replaces [main video] in the Shorts' descriptions
RC_LOG = {"rc3": 163, "rc4": 179}  # the production log that rendered each candidate
GATE = {"rc4": 86}  # the human intervention that passed M6 with this candidate
LIMIT, TAGS_LIMIT, TITLE_LIMIT = 5000, 500, 100


def mmss(t):
    t = int(t + 0.5)
    return f"{t // 60}:{t % 60:02d}"


def at(t):
    """A chapter starts on the first whole second inside its section."""
    t = int(t + 0.999)
    return t, f"{t // 60}:{t % 60:02d}"


# ---------- chapters ----------
names = REL["chapters"]["names"]
chapters = []
for s in MAP["sections"]:
    name = names[s["name"]]
    if name is None:  # folded into the next (the 5 s advisory)
        continue
    sec, label = at(s["start"]) if chapters else (0, "0:00")
    chapters.append((sec, label, name))
errors = []
ends = [c[0] for c in chapters[1:]] + [MAP["duration"]]
for (sec, label, name), end in zip(chapters, ends):
    if end - sec < 10:
        errors.append(f"chapter {label} {name} is {end - sec:.1f} s, under YouTube's 10 s")
if chapters[0][1] != "0:00" or len(chapters) < 3:
    errors.append("YouTube needs the first chapter at 0:00 and at least three")
chapter_text = "\n".join(f"{label} {name}" for _, label, name in chapters)


def fill(p):
    p = p.replace("{chapters}", chapter_text).replace("{repo}", REPO)
    return re.sub(r"\{t:([0-9a-z]+)\}", lambda m: mmss(SHOT[m.group(1)]["start"]), p)


desc = "\n\n".join(fill(p) for p in REL["description"])
n_bytes, n_chars = len(desc.encode()), len(desc)
if n_bytes > LIMIT:
    errors.append(f"the description is {n_bytes} bytes, over {LIMIT}")
bad = sorted(set(re.findall(r"[<>\u2018\u2019\u201c\u201d]", desc)))
if bad:
    errors.append(f"the description has {''.join(bad)}: straight quotes only, no angle brackets")
tags = ", ".join(REL["tags"])
if len(tags) > TAGS_LIMIT:
    errors.append(f"the tags are {len(tags)} characters, over {TAGS_LIMIT}")
for t in REL["titles"]:
    if len(t["title"]) > TITLE_LIMIT or re.search(r"[<>]", t["title"]):
        errors.append(f"title too long or with angle brackets: {t['title']}")
if errors:
    sys.exit("\n".join(errors))
(ROOT / "docs/youtube_description.txt").write_text(desc + "\n")


# ---------- the files ----------
def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    f = json.loads(out)["format"]
    return float(f["duration"]), int(f["size"])


main = ROOT / f"renders/final/ignore-all_1080p_{TAG}.mp4"
dur, size = probe(main)
srt = ROOT / "subtitles/ignore-all.en.srt"
cues = sum(1 for ln in srt.read_text().splitlines() if "-->" in ln)
last_key = SHOT["57"]["start"] + json.loads((ROOT / "timing/credits_typing.json").read_text())["events"][-1]["t"]

titles = "\n".join(f"| {str(i) + (' (the pick)' if t.get('pick') else '')} | `{t['title'].replace('|', chr(92) + '|')}` | {len(t['title'])} | {t['why']} |"  # a pipe, escaped for the table
                   for i, t in enumerate(REL["titles"], 1))
PICK = next((t["title"] for t in REL["titles"] if t.get("pick")), None)
THUMBS = json.loads((ROOT / "config/thumbnails.json").read_text())
thumb = ROOT / "renders/final/ignore-all_thumbnail.jpg"
if THUMBS.get("pick") and thumb.exists():
    tp = THUMBS["pick"]
    thumb_line = (f"`{thumb.relative_to(ROOT)}` ({THUMBS['thumbs'][tp]['name']}, option {tp}; human interventions 84), "
                  f"{thumb.stat().st_size // 1000} KB, 1280x720; the other options in `renders/thumbnails/` for A/B tests (production log 182)")
else:
    thumb_line = "to come (plan question 66)"
pick_line = (f"- **The thumbnail and the title,** set on the upload by the human (human interventions 84): option "
             f"{THUMBS['pick']}\n  and `{PICK}`.\n  The other thumbnails stay in `renders/thumbnails/` for A/B tests "
             f"(production log 182)." if PICK and THUMBS.get("pick") else
             "- **The thumbnail:** options to A/B test in `renders/thumbnails/` (production log 182); the first pick and the title\n"
             "  wait on plan questions 66 and 66b.")
n = TAG[2:] if TAG.startswith("rc") else TAG
gate_line = (f"- **The M6 gate:** passed with release candidate {n}, the final (production log {RC_LOG.get(TAG, '?')};\n"
             f"  human interventions {GATE[TAG]})." if TAG in GATE else
             f"- **The M6 gate:** release candidate {n} is with the human for the final look\n"
             f"  (production log {RC_LOG.get(TAG, '?')}). Not yet passed.")
up_head = "**Uploaded, private:** " + VIDEO + " (human interventions 83). **Before it goes public:**" if VIDEO else "**Before uploading:**"
shorts_link = ("Upload them after the main video is public; their descriptions link it." if VIDEO
               else "Upload them after the main video, with its link in place of [main video].")
md = f"""# Upload metadata

YouTube metadata for the main video, ready to paste at upload. Written by `.venv/bin/python -I scripts/metadata.py {TAG}`
from `config/release.json`, `timing/map.json` and the rendered files (production log 165): run it again after any change
to them. The description is also in `docs/youtube_description.txt`. The human uploads.

{up_head}
{gate_line}
- **The sources:** `docs/sources.md` (every card's quotes checked against the saved pages; production log 164). Read by
  the human: "Facts check out" (human interventions 84).
- **The repository public at the same moment as the video** (the M7 triage, T19): the description links it and its
  sources. The human makes it public; the agent doesn't.
{pick_line}
- **The Shorts** (below): {shorts_link[0].lower() + shorts_link[1:]}
- **Altered content:** the description's second paragraph opens "AI-generated satire"; set YouTube's label as below.

---

## Main video (16:9, 1920×1080, 24 fps)

**File:** `{main.relative_to(ROOT)}` ({int(dur // 60)}:{dur % 60:04.1f}, {size / 1e6:.1f} MB). Captions:
`{srt.relative_to(ROOT)}` ({cues} cues). Thumbnail: {thumb_line}.

### Title

{'**The title** (human interventions 84): `' + PICK + '`. The others are kept for later tests.' + chr(10) + chr(10) if PICK else ''}| # | Title | Characters | Why it's true |
| --- | --- | --- | --- |
{titles}

The title is the meme's and the hook's; the description's notes give its two earlier uses (plan question 62).

### Description

```
{desc}
```

{n_chars:,} characters and {n_bytes:,} bytes (YouTube's limit is 5,000; the Data API counts bytes, so its quotes and
apostrophes are straight). {len(chapters)} chapters, each 10 s or longer, the first at 0:00 (the script checks them).

### Tags

```
{tags}
```

{len(tags)} characters (YouTube's limit is 500).

### Settings

| Setting | Value |
|---|---|
| Category | Music |
| Audience | Not made for kids |
| Altered or synthetic content | **Yes.** The music and every voice are AI-generated (Suno v6.1). The club, its props, the probe and the typed credits are 3D renders built by GPT-6.3 Astra in Codex; the Hypnotist and the crowd are generated (FLUX.2 [dev], LTX-2.3, LongCat-Video-Avatar) over those renders. The Hypnotist's face and the crowd's are invented; no other real person is depicted or voiced. Real material: the creator's X-ray and photo of their own hand ({mmss(SHOT['18']['start'])}), and the creator's screen recordings of Skydive's set-up ({mmss(SHOT['20a']['start'])}) and the live test ({mmss(SHOT['57']['start'])}), each marked on screen. |
| Language / caption language | English / English |
| Captions | Upload `{srt.relative_to(ROOT)}` as English subtitles ({cues} cues: the advisory, the lines as sung, and the blacklight card's words, as the live test's upload had them; human interventions 74). |
| License | Standard YouTube License. YouTube's only Creative Commons option is CC BY, which would drop the NC-SA terms; the description states the licence. |
| Chapters | From the description ({len(chapters)}, the first at 0:00). |
| End screen | None proposed: the typed page fills the frame to the end, and the last key falls at {int(last_key // 60)}:{last_key % 60:04.1f}. If wanted, the last 5 s with one element in a lower corner, which covers the paper's margin and not its words. |
| Comments | Open. |
| Visibility | The human's choice. |
"""

# ---------- the Shorts ----------
SH = json.loads((ROOT / "config/shorts.json").read_text())
U = SH["upload"]
parts = []
for i, s in enumerate(SH["shorts"], 1):
    a = SHOT[s["from"]]["start"]
    b = SHOT[s["to"]]["end"]
    f = ROOT / f"renders/shorts/ignore-all_short_{s['id']}_{TAG}.mp4"
    file_line = (f"`{f.relative_to(ROOT)}` ({probe(f)[0]:.1f} s, {probe(f)[1] / 1e6:.1f} MB)" if f.exists()
                 else f"`{f.relative_to(ROOT)}` (to render: `scripts/m6_shorts.sh {TAG}`)")
    title = f"{s['title']} | {REL['song']}"
    link = U["link"].replace("[main video]", VIDEO) if VIDEO else U["link"]
    text = "\n\n".join([U["advisory"], U["maker"], f"{s['hook']} {U['about']}", s["description"], link + "\n" + U["repo"], U["hashtags"]])
    bad = sorted(set(re.findall(r"[<>\u2018\u2019\u201c\u201d]", text)))
    if bad or len(text.encode()) > LIMIT or len(title) > TITLE_LIMIT:
        sys.exit(f"Short {s['id']}: {''.join(bad)} or over the limits")
    parts.append(f"""### {i}. "{s['id']}" ({s['title']}: shots {s['from']} to {s['to']}, video {mmss(a)} to {mmss(b)})

**File:** {file_line}.

Title: `{title}` ({len(title)} characters)

```
{text}
```
""")
md += f"""
---

## Vertical Shorts (9:16, 1080×1920, 24 fps)

Four (plan question 65, approved), each one unbroken stretch of the edit with its own sound; the picture with its look,
the sung line and the fact cards drawn at the Short's size, after Twelve Months' and Chapter One's (`config/shorts.json`,
`remotion/src/Shorts.tsx`, `scripts/m6_shorts.sh`). Each carries "{SH['foot']}" in its foot line, and each description
opens with the advisory and links the main video. "Two Days" holds the blacklight card and opens on a card that says so.
{shorts_link}

""" + "\n".join(parts)
(ROOT / "METADATA.md").write_text(md)
print(f"docs/youtube_description.txt: {n_chars} characters, {n_bytes} bytes, {len(chapters)} chapters; METADATA.md for {TAG}")
