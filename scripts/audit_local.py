#!/usr/bin/env python3
"""The M7 audit on the local models (human interventions 73): docs/audit_prompt.md, as pasted into the cloud apps, sent
to the human's llama.cpp server (~/llm, 127.0.0.1:8080, OpenAI-compatible), one model at a time, with frames from the
auditors' copy (edit/audit/ignore-all-audit-720p.mp4) in place of the video, which these models can't take.

Each answer goes verbatim to log/audits/<date>_m7_local_<model>.md, its reasoning to log/audits/raw/..._reasoning.md and
the run's numbers to log/audits/raw/..._run.json. The key is read from ~/llm/api-keys at run time and never written or
printed. ~/llm is read, never written. Seeded from config/seeds.json "audit_local".

Usage: .venv/bin/python -I scripts/audit_local.py [model ...]   (default: the three; a model with an answer is skipped)
"""
import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-27"
URL = "http://127.0.0.1:8080"
MODELS = ["qwen3.8-27b", "glimmer-1.5", "qwen4-35b-a3b"]
VIDEO = ROOT / "edit/audit/ignore-all-audit-720p.mp4"
FRAMES = ROOT / "scratch/audit_local/frames"
OUT = ROOT / "log/audits"
SEED = json.load(open(ROOT / "config/seeds.json"))["audit_local"]
MAX_TOKENS = 49152
# (video time in s, what it shows): the middle of the shots whose picture the prompt asks about
PICK = [(2.5, "shot 1, the advisory"), (13.0, "shot 4, the Hypnotist"), (30.0, "shot 8, the Hypnotist singing"),
        (73.0, "shot 14, the crowd"), (109.0, "shot 18, the creator's photo and card"),
        (125.0, "shot 20a, the Skydive recording and card 0"), (140.0, "shot 22, the owner's table and a card"),
        (153.5, "shot 24, the envelope's note"), (158.5, "shot 25, the place cards"),
        (175.0, "shot 29, the rival's poster"), (179.0, "shot 30, the WANTED poster"), (182.1, "shot 31, the rabbit"),
        (215.7, "shot 37, the booking board"), (222.0, "shot 38, the scroll"), (247.0, "shot 42, the receipt"),
        (258.5, "shot 44, the blacklight card"), (281.0, "shot 48, the teletype's notice"),
        (292.5, "shot 50, the volunteer's poster"), (348.5, "shot 57, the ChatGPT slide"),
        (353.0, "shot 57, the Claude slide"), (356.3, "shot 57, the Gemini slide"),
        (365.0, "shot 57, the OpenClaw slide"), (390.0, "shot 59, the credits being typed"),
        (413.3, "shot 59, the credits' last page")]
NOTE = ("\n\n=== IN PLACE OF THE VIDEO ===\nThis app can't take a video, so here are {n} frames from the attached video "
        "instead, each labelled with its time and what it shows. Treat them as the video: you saw these frames and "
        "nothing else of the picture, and you heard no audio. Say so on your first line.\n")


def mmss(t):
    d = round(t * 10)
    return f"{d // 600}:{d % 600 // 10:02d}.{d % 10}"


def frames():
    FRAMES.mkdir(parents=True, exist_ok=True)
    out = []
    for t, what in PICK:
        f = FRAMES / f"f{t:06.1f}.jpg"
        if not f.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(VIDEO), "-frames:v", "1", "-q:v", "3",
                            str(f)], check=True)
        out.append((t, what, f))
    return out


def key():
    return next(l.strip() for l in (Path.home() / "llm/api-keys").read_text().splitlines()
                if l.strip() and not l.startswith("#"))


def run(model, prompt, imgs):
    ans = OUT / f"{DATE}_m7_local_{model}.md"
    if ans.exists():
        print(f"{model}: has an answer, skipped")
        return
    content = [{"type": "text", "text": prompt + NOTE.format(n=len(imgs))}]
    for t, what, f in imgs:
        content.append({"type": "text", "text": f"Frame at {mmss(t)} ({what}):"})
        content.append({"type": "image_url",
                        "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode()}})
    body = {"model": model, "messages": [{"role": "user", "content": content}], "max_tokens": MAX_TOKENS,
            "reasoning_effort": "xhigh", "seed": SEED, "stream": True, "stream_options": {"include_usage": True}}
    req = urllib.request.Request(URL + "/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + key()})
    t0 = time.time()
    reasoning, answer, usage, finish, timings = [], [], None, None, None
    prog = ROOT / f"scratch/audit_local/{model}.progress"
    with urllib.request.urlopen(req, timeout=1800) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            ev = json.loads(data)
            usage = ev.get("usage") or usage
            timings = ev.get("timings") or timings
            for ch in ev.get("choices", []):
                d = ch.get("delta", {})
                if d.get("reasoning_content"):
                    reasoning.append(d["reasoning_content"])
                if d.get("content"):
                    answer.append(d["content"])
                finish = ch.get("finish_reason") or finish
            if len(reasoning) + len(answer) and (len(reasoning) + len(answer)) % 200 == 0:
                prog.write_text(f"{time.time() - t0:.0f} s, reasoning {sum(map(len, reasoning))} ch, "
                                f"answer {sum(map(len, answer))} ch\n")
    secs = time.time() - t0
    (OUT / "raw").mkdir(exist_ok=True)
    ans.write_text("".join(answer))
    (OUT / f"raw/{DATE}_m7_local_{model}_reasoning.md").write_text("".join(reasoning))
    rec = {"model": model, "seconds": round(secs, 1), "finish_reason": finish, "usage": usage, "timings": timings,
           "seed": SEED, "max_tokens": MAX_TOKENS, "reasoning_effort": "xhigh",
           "frames": [[t, what] for t, what, _ in imgs], "prompt": "docs/audit_prompt.md",
           "answer_chars": sum(map(len, answer)), "reasoning_chars": sum(map(len, reasoning))}
    (OUT / f"raw/{DATE}_m7_local_{model}_run.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({k: rec[k] for k in ("model", "seconds", "finish_reason", "usage", "answer_chars",
                                          "reasoning_chars")}))


def main():
    models = sys.argv[1:] or MODELS
    prompt = (ROOT / "docs/audit_prompt.md").read_text()
    imgs = frames()
    for m in models:
        try:
            run(m, prompt, imgs)
        except urllib.error.HTTPError as e:
            print(f"{m}: HTTP {e.code}: {e.read()[:2000].decode('utf-8', 'replace')}")
        except Exception as e:  # one model's failure doesn't stop the others
            print(f"{m}: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
