"""The Shorts' card widths (config/shorts.json "card_w", with each card's height there in "card_h"; remotion/src/Shorts.tsx): each fact card a Short holds is laid
out again at the width that lets its words be largest in the Short's card band, as Twelve Months' Shorts did (its
scripts/shorts.py: "a fact card laid out at the width that lets its words be largest").

For each trial width, renders the CardMeasure composition (every fact card at that width, unrotated, on black) as a still,
finds each card's box by its paper and its red band (any channel over 60; the shadow stays under it), and keeps for each
card the width whose scale into the band (min(band width / width, band height / height)) is largest. The Short's own
opening cards ("open") are measured the same way through the CardMeasure composition's "extra" prop.

Usage: .venv/bin/python -I scripts/shorts_cards.py   (from the repo root; light: one Chrome still per width)
"""
import json
import os
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / "config/shorts.json"
SH = json.loads(CFG.read_text())
CARDS = json.loads((ROOT / "config/cards.json").read_text())["fact_cards"]
WIDTHS = [600, 680, 760, 840]
CELL = 900  # CardMeasure's grid: four columns, 900 px apart, from (40, 40)
BAND_W, BAND_H = SH["layout"]["band_w"], SH["layout"]["band_h"]  # the band, as Shorts.tsx draws it

extra = [{"id": f"open_{s['id']}", **s["open"]} for s in SH["shorts"] if "open" in s]
ids = [c["id"] for c in CARDS] + [e["id"] for e in extra]
best = {}
out = ROOT / "scratch/shorts_cards"
out.mkdir(parents=True, exist_ok=True)
for w in WIDTHS:
    png = out / f"measure_{w}.png"
    props = json.dumps({"widths": {i: w for i in ids}, "extra": extra})
    subprocess.run(["npx", "remotion", "still", "CardMeasure", str(png), f"--props={props}", "--log=error"],
                   cwd=ROOT / "remotion", check=True, env={**os.environ, "TMPDIR": str(ROOT / "scratch/tmp")},
                   stdout=subprocess.DEVNULL)
    a = np.asarray(Image.open(png).convert("RGB")).max(axis=2) > 60
    for i, cid in enumerate(ids):
        x0, y0 = 40 + (i % 4) * CELL, 40 + (i // 4) * CELL
        cell = a[y0:y0 + CELL - 40, x0:x0 + CELL - 20]
        ys, xs = np.nonzero(cell)
        if not len(ys):
            raise SystemExit(f"card {cid} not found at width {w}")
        h = int(ys.max()) + 1
        k = min(BAND_W / w, BAND_H / h)
        print(f"{cid:12} w {w}: {xs.max() + 1} x {h}, scale {k:.3f}")
        if cid not in best or k > best[cid][1]:
            best[cid] = (w, k, h)
SH["card_w"] = {cid: v[0] for cid, v in best.items()}
SH["card_h"] = {cid: v[2] for cid, v in best.items()}  # its height at that width, unscaled
CFG.write_text(json.dumps(SH, ensure_ascii=False, indent=1) + "\n")
print(json.dumps(SH["card_w"]))
