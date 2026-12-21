"""Build the connected hotel and its inserts. preview=Ledger shot=h_ledger out=scratch/ht"""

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


def plates(parts):
    """Actual type only for the cloak checks and the recorder."""
    import random

    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    directory = ROOT / "assets/gen/blender/lib"
    directory.mkdir(parents=True, exist_ok=True)
    main = json.loads((ROOT / "config/seeds.json").read_text())["main"]

    signs = json.loads((ROOT / "config/signs.json").read_text())

    def face(spec, size):
        return ImageFont.truetype(str(ROOT / "remotion/public/fonts" / spec["font"]), size)

    if "Till" in parts:
        rng = random.Random(main)
        receipt = Image.new("RGB", (720, 2200), "#fff1d9")
        pen = ImageDraw.Draw(receipt)
        for i in range(27):
            y = 139 + i * 72
            if i in (3, 21, 24):
                pen.line((48, y, 670, y), "#908483", 4)
                continue
            for x, n in ((68, rng.randrange(4, 12)), (511, 5)):
                if i in (22, 23) and x < 100:
                    x += 145
                    n = 5
                for k in range(n):
                    u = x + 30 * k
                    for j in range(8):
                        v = y + rng.randrange(-15, 16)
                        pen.line(
                            (
                                u + rng.randrange(10),
                                v,
                                u + rng.randrange(11, 24),
                                v + rng.randrange(-5, 6),
                            ),
                            rng.choice(["#746e74", "#928987", "#a79794"]),
                            rng.randint(3, 7),
                        )
        receipt.filter(ImageFilter.GaussianBlur(1.8)).save(directory / "hotel_receipt.png")

    if "Tickets" in parts:
        checks = signs["ticket_roll"]
        atlas = Image.new("RGB", (3800, 6800), "#f4d7ac")
        font = face(checks, 129)
        for i, line in enumerate(checks["numbers"]):
            tile = Image.new("RGB", (380, 680), "#f8dbac")
            pen = ImageDraw.Draw(tile)
            for d, w in ((30, 5), (42, 2)):
                pen.rounded_rectangle((d, d, 380 - d, 680 - d), 33, outline="#975744", width=w)
            for y in (331, 540):
                pen.line((78, y, 302, y), "#965d49", 4)
                for x in (78, 302):
                    pen.ellipse((x - 6, y - 6, x + 6, y + 6), "#975744")
            a, b, c, d = font.getbbox(line)
            pen.text((190 - (a + c) / 2, 433 - (b + d) / 2), line, font=font, fill="#321831")
            atlas.paste(tile, (380 * (i % 10), 680 * (i // 10)))
        atlas.save(directory / "hotel_tickets.png")

    if "Recorder" in parts:
        import numpy as np

        rng = random.Random(main)
        spec = signs["time_card"]
        sheet = Image.new("RGB", (1488, 2100), "#ffedc7")
        pen = ImageDraw.Draw(sheet)
        for x in (59, 75, 1368, 1429):
            pen.line((x, 197, x, 2069), "#a56058", 6 if x != 75 else 3)
        for y in range(198, 2070, 312):
            pen.line((59, y, 1429, y), "#8b8496", 5)
            for dy in (104, 208):
                pen.line((1368, y + dy, 1429, y + dy), "#a56058", 3)
        pen.line((59, 2069, 1429, 2069), "#868099", 4)
        sheet.save(directory / "hotel_grid.png")
        stamp = face(spec, 164)
        for index, line in enumerate(spec["stamps"]):
            a, b, c, d = stamp.getbbox(line)
            plate = Image.new("L", (1280, 212))
            ImageDraw.Draw(plate).text((640 - (a + c) / 2, 107 - (b + d) / 2), line, font=stamp, fill=255)
            plate = plate.rotate((0.64, -0.48)[index], Image.Resampling.BICUBIC)

            def grain(w, h, size=plate.size):
                vals = bytes(rng.getrandbits(8) for i in range(w * h))
                return (
                    np.asarray(
                        Image.frombytes("L", (w, h), vals).resize(size, Image.Resampling.BILINEAR), float
                    )
                    / 255
                )

            # The ribbon weave, dry patches and pressure from the type wheels
            # vary independently. Preserve the same first impression in both states.
            fiber = grain(371, 88)
            under = grain(46, 7)
            roller = grain(8, 3)
            density = np.clip(0.057 + 0.46 * roller + 0.46 * under + 0.82 * fiber, 0, 1)
            density[fiber < 0.14] *= 0.19
            mask = Image.fromarray(np.uint8(density * np.asarray(plate)))
            sheet.paste(("#472364", "#531966")[index], (84 + index * 29, 248 + index * 312), mask)
            sheet.save(directory / f"hotel_punch{index}.png")

    if "Ultraviolet" in parts:
        # A mask of disconnected flecks in short groups. No typeface, words
        # or source text even at full texture resolution.
        from PIL import ImageChops

        rng = random.Random(main)
        mask = Image.new("L", (3200, 1920))
        d = ImageDraw.Draw(mask)
        for i in range(19):
            y = 212 + 82 * i
            x = 435 if i in (0, 7, 13) else 283
            end = rng.randint(1350, 2260) if i in (5, 11, 18) else rng.randint(2690, 2960)
            if i in (6, 12):
                continue
            while x < end:
                span = rng.randrange(49, 214)
                edge = min(x + span, end)
                while x < edge:
                    w = rng.randint(7, 18)
                    baseline = y + rng.randint(-6, 5)
                    for _ in range(rng.randrange(3, 7)):
                        x0 = x + rng.randrange(w)
                        v = baseline + rng.randint(-9, 8)
                        x1 = x0 + rng.randint(1, 11)
                        d.line(
                            (x0, v, x1, v + rng.randint(-10, 10)),
                            rng.randint(120, 255),
                            rng.randint(3, 8),
                        )
                    x += w + rng.randint(2, 10)
                x += rng.randint(27, 55)
        soft = mask.filter(ImageFilter.GaussianBlur(12))
        ImageChops.add(mask.filter(ImageFilter.GaussianBlur(1.75)), soft, scale=1.13).save(
            directory / "hotel_fluorescence.png"
        )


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
    if set(parts) & {"Till", "Tickets", "Recorder", "Ultraviolet"}:
        subprocess.run([str(ROOT / ".venv/bin/python"), "-B", __file__, "--plates", *parts], check=True)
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
        if "--plates" in sys.argv:
            plates(set(sys.argv[2:]))
        elif "--ink" in sys.argv:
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
