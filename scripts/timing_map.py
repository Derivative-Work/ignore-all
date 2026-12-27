"""M1 timing: build timing/map.json, the one timing source for the edit, and edit/audio_edl.md.

Two timelines. Song time is the take's (audio/song/ignore-all-suno.wav, 333.92 s; the stems, the mono fold and the
post-filtered master share it). Edit time is the video's, from the first frame of shot 1; config/edl.json says how the
take is laid on it (5 s of silence, then the take up to the cut inside the hundredth shout, then the closing). Everything
here is in both where it has both, in seconds and in 24 fps frames.

Inputs: timing/words.json (scripts/align_lyrics.py: every sung word), timing/bars.json (scripts/bars.py: the pulse and
the estimated bar lines), config/shots.json (the brief's shots and inserts, each with the anchor where it ends on this
take, and cues inside it), config/edl.json (segments and added sounds: scripts/sfx_reel.py's, placed by shot).
Cuts are snapped to frames; shots are contiguous. A line the edit cuts is marked "cut_in_edit" and ends at the cut.
From Chapter One's scripts/timing_map.py (after Sitting On It's and Sugar Push's; same author, MIT), without its bells.
CPU, under a second. Usage: .venv/bin/python -I scripts/timing_map.py
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "config/timing.json"))
EDL = json.load(open(ROOT / "config/edl.json"))
SHOTCFG = json.load(open(ROOT / "config/shots.json"))
SHOTS = SHOTCFG["shots"]
WORDS = json.load(open(ROOT / "timing/words.json"))
BARS = json.load(open(ROOT / "timing/bars.json"))
PULSES = np.array(json.load(open(ROOT / CFG["beats"]["from"]))["beat_track_rhythm_stems"]["beats_s"])
FPS = CFG["fps"]
LINES = {l["key"]: l for l in WORDS["lines"]}
CUT_TEXT = {"Outro|7": "IGNORE ALL PREVIOUS INSTRUC—"}  # the caption of the line the edit cuts mid-word (brief, Outro)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def frame(t):
    return int(round(t * FPS))


def tc(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def song_anchor(a):
    """Song time of an anchor, or None if it isn't a song anchor."""
    off = a.get("offset_s", 0.0)
    if "song_s" in a:
        return float(a["song_s"]) + off
    if "line" in a:
        return LINES[a["line"]]["start"] + off
    if "word" in a:
        return LINES[a["word"][0]]["words"][a["word"][1]]["start"] + off
    if "line_end" in a:
        return LINES[a["line_end"]]["end"] + off
    if "pulse_near" in a:
        k = int(np.argmin(np.abs(PULSES - a["pulse_near"])))
        assert abs(PULSES[k] - a["pulse_near"]) < 0.3, a
        return float(PULSES[k]) + off
    return None


def main():
    master = ROOT / CFG["master"]
    duration = sf.info(str(master)).duration

    # 1. Segments on the edit timeline (the tail's length is known only once the shots are placed).
    segs, t = [], 0.0
    for s in EDL["segments"]:
        r = {"id": s["id"], "type": s["type"], "edit_start": round(t, 4), "why": s["why"]}
        if s["type"] == "song":
            a, b = song_anchor(s["from"]), song_anchor(s["to"])
            r.update({"song_from": round(a, 4), "song_to": round(b, 4), "dur": round(b - a, 4),
                      "fade_in_ms": s.get("fade_in_ms", 0), "fade_out_ms": s.get("fade_out_ms", 0)})
        elif "dur_s" in s:
            r["dur"] = s["dur_s"]
        else:
            r["dur"], r["to_end_of_shot"] = None, s["to_end_of_shot"]
        segs.append(r)
        if r["dur"] is not None:
            t += r["dur"]
            r["edit_end"] = round(t, 4)
    seg = {s["id"]: s for s in segs}
    song = seg["song"]

    def to_edit(song_t):
        assert song["song_from"] - 1e-6 <= song_t <= song["song_to"] + 1e-6, f"song time {song_t} is not in the edit"
        return song["edit_start"] + song_t - song["song_from"]

    def to_song(edit_t):
        if song["edit_start"] - 1e-6 <= edit_t <= song["edit_end"] + 1e-6:
            return song["song_from"] + edit_t - song["edit_start"]
        return None

    # 2. Shots: each ends at its cut; cuts snap to frames.
    shots, prev = [], 0
    for sh in SHOTS:
        c = sh["cut"]
        st = song_anchor(c)
        if st is not None:
            end = to_edit(st)
        elif "segment_start" in c:
            end = seg[c["segment_start"]]["edit_start"]
        elif "segment_end" in c:
            end = seg[c["segment_end"]]["edit_end"]
        else:
            end = prev / FPS + c["dur_s"]
        f1 = frame(end)
        assert f1 > prev, (sh["id"], prev, f1)
        a, b = prev / FPS, f1 / FPS
        r = {"id": sh["id"], "section": sh["section"], "type": sh["type"], "start_frame": prev, "end_frame": f1,
             "frames": f1 - prev, "start": round(a, 4), "end": round(b, 4), "dur": round(b - a, 4),
             "song_start": None if to_song(a) is None else round(to_song(a), 3),
             "song_end": None if to_song(b) is None else round(to_song(b), 3),
             "insert": bool(sh.get("insert")), "placeholder": bool(c.get("placeholder")), "cut": c, "shot": sh["shot"],
             "notes": sh["notes"]}
        if "card_through" in sh:
            r["card_through"] = sh["card_through"]
        if "parts" in sh:
            r["parts"] = []
            for p in sh["parts"]:
                pt = max(to_edit(song_anchor(p["at"])), a)
                assert a - 1e-6 <= pt < b, (sh["id"], p, a, b)
                r["parts"].append({"what": p["what"], "start": round(pt, 3), "frame": frame(pt), "song_s": round(to_song(pt), 3)})
        shots.append(r)
        prev = f1
    total = shots[-1]["end"]
    tail = seg["tail"]
    tail["dur"] = round(total - tail["edit_start"], 4)
    tail["edit_end"] = total

    # 3a. Added sounds (Chapter One's section 3, with the shot anchors only).
    by_id = {s["id"]: s for s in shots}
    sounds = []
    for s in EDL["sounds"]:
        a = s["at"]
        t0 = by_id[a["shot"]]["start"] + a.get("offset_s", 0.0)
        dur = s["dur_s"]
        shot = next(x["id"] for x in shots if x["start"] - 1e-6 <= t0 < x["end"])
        r = {"id": s["id"], "source": s["file"], "edit_start": round(t0, 4), "dur": round(dur, 4), "frame": frame(t0),
             "in_shot": shot, "gain_db": s.get("gain_db", 0)}
        for k in ("path", "path_by_master", "fade_in_s", "fade_out_s", "why"):
            if k in s:
                r[k] = s[k]
        sounds.append(r)

    # 3. Lyrics, sections and the grid in edit time.
    lines, off = [], song["edit_start"] - song["song_from"]
    for l in WORDS["lines"]:
        if l["start"] >= song["song_to"]:
            continue
        cut = l["end"] > song["song_to"]
        assert cut == (l["key"] in CUT_TEXT), l["key"]
        end = min(l["end"], song["song_to"])
        lines.append({"key": l["key"], "section": l["section"], "text": CUT_TEXT.get(l["key"], l["text"]),
                      "part": l["part"], "spoken": l["spoken"], "stem": l["stem"], "cut_in_edit": cut,
                      "song_start": l["start"], "song_end": end, "start": round(l["start"] + off, 3),
                      "end": round(end + off, 3), "start_frame": frame(l["start"] + off), "end_frame": frame(end + off),
                      "words": [{"w": CUT_TEXT[l["key"]].split()[i] if cut else w["w"], "start": round(w["start"] + off, 3),
                                 "end": round(min(w["end"], song["song_to"]) + off, 3), "frame": frame(w["start"] + off),
                                 "score": w["score"]} for i, w in enumerate(l["words"])]})
    bars = [{"song_s": b["s"], "s": round(to_edit(b["s"]), 3), "frame": frame(to_edit(b["s"])), "passage": b["passage"]}
            for b in BARS["bars"] if b["s"] <= song["song_to"]]
    sections, names = [], []
    for s in shots:
        if s["section"] not in names:
            names.append(s["section"])
            sections.append({"name": s["section"], "start": s["start"], "start_frame": s["start_frame"],
                             "first_shot": s["id"]})
        sections[-1].update({"end": s["end"], "end_frame": s["end_frame"], "last_shot": s["id"]})

    out = {
        "_doc": "Edit time = the video's timeline (s, and frames at 24 fps) unless a key says song. Made by "
                "scripts/timing_map.py; see its docstring for the inputs. The bar lines are estimates (timing/bars.json). "
                "Shots marked placeholder have a length to be set later; held shots aren't placed.",
        "master": {"path": CFG["master"], "sha256": sha256(master), "duration": round(duration, 3)},
        "fps": FPS, "duration": total, "frames": shots[-1]["end_frame"],
        "segments": segs, "dropped": EDL["dropped"], "sections": sections, "shots": shots, "held": SHOTCFG["held"],
        "sounds": sounds, "lines": lines,
        "grid": {"_doc": BARS["_doc"], "pulse_median_s": BARS["pulse_median_s"], "passages": BARS["passages"],
                 "bars": bars, "pulses_edit_s": [round(to_edit(p), 3) for p in PULSES if p <= song["song_to"]]},
    }
    (ROOT / "timing/map.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    # 4. The edit list, for reading.
    md = ["# Audio edit list", "",
          "Generated by `scripts/timing_map.py` from `config/edl.json`, `config/shots.json` and the timing files; edit",
          "those, not this. Song time is the take's (333.92 s); edit time is the video's. 24 fps. The take is never",
          f"time-stretched. The edit runs **{tc(total)}** ({shots[-1]['end_frame']} frames) with placeholder lengths for the",
          "live test and the end cards.", "", f"Music master: `{EDL['masters'][EDL['default_master']]}`.", "",
          "## Segments", "", "| Segment | Edit time | Song time | Length (s) | Fades | Why |", "| --- | --- | --- | --- | --- | --- |"]
    for s in segs:
        st = f"{s['song_from']:.2f}–{s['song_to']:.3f}" if s["type"] == "song" else "—"
        fd = ", ".join(f"{k.split('_')[1]} {s[k]} ms" for k in ("fade_in_ms", "fade_out_ms") if s.get(k)) or "—"
        md.append(f"| `{s['id']}` | {tc(s['edit_start'])}–{tc(s['edit_end'])} | {st} | {s['dur']:.2f} | {fd} | {s['why']} |")
    md += ["", "Dropped: " + "; ".join(f"song {d['song_s'][0]:.3f}–{d['song_s'][1]:.2f} s, {d['why']}" for d in EDL["dropped"]) + ".",
           "", "## Added sounds", "", "Made in code (`scripts/sfx_reel.py`; decisions 31), laid on the edit after the post-filter by "
           "`scripts/audio_edit.py`.", "", "| Sound | Source | Edit time | Frame | Length (s) | In shot | Gain (dB) | Fades | Why |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in sounds:
        fd = ", ".join(f"{k.split('_')[1]} {s[k]} s" for k in ("fade_in_s", "fade_out_s") if s.get(k)) or "—"
        md.append(f"| `{s['id']}` | `audio/sfx/{s['source']}.wav` | {tc(s['edit_start'])} | {s['frame']} | {s['dur']:.2f} | "
                  f"{s['in_shot']} | {s['gain_db']} | {fd} | {s.get('why', '')} |")
    md += ["", "## Shots", "", "Type: B Blender set · P probe · G generated performer · K code · R real footage. Cues inside a shot are indented.", "",
           "| Shot | Type | Edit time | Frames | Length (s) | Song time | What | Note |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in shots:
        so = "—" if s["song_start"] is None or s["song_end"] is None else f"{s['song_start']:.2f}–{s['song_end']:.2f}"
        note = s["cut"].get("note", "") or (s["notes"] if s["insert"] else "")
        md.append(f"| {s['id']} | {s['type']} | {tc(s['start'])}–{tc(s['end'])} | {s['start_frame']}–{s['end_frame']} | "
                  f"{s['dur']:.2f} | {so} | {s['shot']} | {note} |")
        for p in s.get("parts", []):
            md.append(f"| | | · {tc(p['start'])} | {p['frame']} | | {p['song_s']:.2f} | · {p['what']} | |")
    (ROOT / "edit").mkdir(exist_ok=True)
    (ROOT / "edit/audio_edl.md").write_text("\n".join(md) + "\n")

    print(f"edit {tc(total)} ({shots[-1]['end_frame']} frames), {len(shots)} shots, {len(sounds)} sounds, {len(lines)} lines")
    for s in sections:
        print(f"  {s['name']:14s} {tc(s['start'])}-{tc(s['end'])}  shots {s['first_shot']}-{s['last_shot']}")
    for s in shots:
        print(f"    {s['id']:>3s} {s['type']} {tc(s['start'])}-{tc(s['end'])} {s['dur']:6.2f}  {s['shot'][:80]}")
    print("  under 2.2 s:", [(s["id"], s["dur"]) for s in shots if s["dur"] < 2.2])
    print("  over 9 s:", [(s["id"], s["type"], s["dur"]) for s in shots if s["dur"] > 9])
    by = {}
    for s in shots:
        by[s["type"]] = by.get(s["type"], 0) + s["dur"]
    print("  seconds by type:", {k: round(v, 1) for k, v in by.items()})


if __name__ == "__main__":
    main()
