"""Build the connected hotel and three inserts. preview=Ledger shot=h_ledger out=scratch/ht"""

import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "blender" / p) for p in ("lib", "ep", ".")]


def printing():
    """Ink plates in the project Python. No letterforms outside signs.json."""
    import random

    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    signs = json.loads((ROOT / "config/signs.json").read_text())
    rng = random.Random(json.loads((ROOT / "config/seeds.json").read_text())["main"])
    directory = ROOT / "assets/gen/blender/lib"
    directory.mkdir(parents=True, exist_ok=True)

    def typeface(spec, size):
        return ImageFont.truetype(str(ROOT / "remotion/public/fonts" / spec["font"]), size)

    def ink(line, face, hand=False):
        a, b, c, d = face.getbbox(line)
        tile = Image.new("L", (c - a + 32, d - b + 32))
        ImageDraw.Draw(tile).text((16 - a, 16 - b), line, 255, font=face)
        if hand:
            # Vary pressure across the nib path and retain the thin joins.
            pressure = Image.frombytes("L", (9, 3), bytes(rng.randrange(245) for i in range(27)))
            swell = tile.filter(ImageFilter.MaxFilter(7))
            tile = Image.composite(swell, tile, pressure.resize(tile.size, Image.Resampling.BICUBIC))
            tile = tile.rotate(rng.uniform(-1.7, 1.7), Image.Resampling.BICUBIC, expand=True)
        return tile.crop(tile.getbbox())

    spec = signs["booking_ledger"]
    for page in range(4):
        dates = spec["dates"][:16] if page % 2 == 0 else spec["dates"][16:]
        page_ink = Image.new("RGB", (2200, 2880), "#f8ecd2")
        draw = ImageDraw.Draw(page_ink)
        offset = 30 if page % 2 else -30
        for x in (535, 567, 1930):
            draw.line([(x + offset, 60), (x + offset, 2810)], "#b4655c", 5)
        pitch = 2560 / len(dates)
        for i in range(len(dates) + 1):
            draw.line([(80, 170 + i * pitch), (2110, 170 + i * pitch)], "#7e8ba5", 5)
        face = typeface(spec, 152)
        for i, day in enumerate(dates):
            baseline = round(170 + (i + 0.84) * pitch)
            for x, line in [(215, day), (765, spec["lines"][0])]:
                m = ink(line, face, True)
                page_ink.paste(
                    rng.choice(["#142349", "#1e2b47", "#232035"]),
                    (x + offset + rng.randint(-25, 25), baseline - m.height + rng.randint(-5, 4)),
                    m,
                )
        page_ink.save(directory / f"hotel_leaf{page}.png")
    spec = signs["confirm_card"]
    m = ink(spec["text"], typeface(spec, 178))
    card = Image.new("RGB", (2600, 936), "#fff1d2")
    card.paste("#231829", ((card.width - m.width) // 2, (card.height - m.height) // 2), m)
    card.save(directory / "hotel_card.png")
    paper = Image.new("RGB", (1408, 7296), "#eadcc8")
    d = ImageDraw.Draw(paper)
    for y in range(42, 7272, 38):
        if rng.random() < 0.064:
            continue
        x = 132 if rng.random() < 0.18 else 70
        end = rng.randint(621, 1302) if rng.random() < 0.16 else 1320
        while x < end:
            w = rng.randint(27, 146)
            d.line(
                (x, y, min(x + w, end), y),
                rng.choice(["#8c8687", "#9a918b", "#a49a96"]),
                rng.randint(5, 9),
            )
            x += w + rng.randint(9, 22)
    paper.filter(ImageFilter.GaussianBlur(1.6)).save(directory / "hotel_type.png")


def build():
    import bpy
    import gr_hotel as ht
    import gr_kit as g

    start = time.monotonic()
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode, scene.render.threads = "FIXED", 16
    parts = opts.get("preview", opts.get("parts", ",".join(ht.PARTS))).split(",")
    if set(parts) & {"Ledger", "Scroll"}:
        subprocess.run([str(ROOT / ".venv/bin/python"), "-B", __file__, "--ink"], check=True)
    ht.finishes()
    root = bpy.data.collections.new("Hotel")
    for name in parts:
        ht.R.seed(g.seed)
        g.rng.seed(g.seed)
        group = g.group(name)
        root.children.link(group)
        fn, pos = ht.PARTS[name]
        if name == "Runner":
            fn()
        else:
            base = ht.pivot(name + " mm", ht.V(pos) * 0.001, fn)
            base.scale = (0.001,) * 3
        print(
            name,
            len(group.all_objects),
            "objects",
            sum(len(m.polygons) for m in {o.data for o in group.all_objects if o.type == "MESH"}),
            "base polygons",
            round(time.monotonic() - start, 2),
            flush=True,
        )
    g.current = None
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer), flush=True)
    if "preview" in opts:
        from hotel import render

        render(opts)
    else:
        dest = ht.LIB.with_name(opts.get("lib", ht.LIB.name))
        dest.parent.mkdir(parents=True, exist_ok=True)
        bpy.data.libraries.write(str(dest), {root}, fake_user=True, path_remap="RELATIVE_ALL")
        print(
            "Build seconds",
            time.monotonic() - start,
            "polygons",
            sum(len(m.polygons) for m in bpy.data.meshes),
        )


if __name__ == "__main__":
    try:
        if "--ink" in sys.argv:
            printing()
        else:
            build()
    except BaseException:  # noqa: BLE001 - exit Blender on every failure
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
