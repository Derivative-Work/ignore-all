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


def lettering(parts, main, signs, directory):
    """Make the hotel paper props from the approved strings, in the project Python."""
    import random

    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

    def font(file, size):
        return ImageFont.truetype(str(ROOT / "remotion/public/fonts" / file), size)

    def wrap(line, face, measure, hang=False):
        rows = []
        indent = "    " if hang and line.startswith("- ") else ""
        row = ""
        for word in line.split(" "):
            joined = row + " " + word if row else word
            if face.getlength(joined) > measure:
                rows.append(row)
                row = indent + word
            else:
                row = joined
        rows.append(row)
        if " ".join(r.lstrip() for r in rows) != line or any(face.getlength(r) > measure for r in rows):
            raise ValueError("Copy does not fit the measure intact")
        return rows

    def ink(text, face):
        l, t, r, b = face.getbbox(text)
        m = Image.new("L", (r - l + 12, b - t + 12))
        ImageDraw.Draw(m).text((6 - l, 6 - t), text, font=face, fill=255)
        return m.crop(m.getbbox())

    def ribbon(mask, rng, minimum, scale=5):
        # Irregular pressure in a line of type plus fine, short fibres.
        w, h = mask.size

        def grain(x, y):
            shape = max(1, w // x), max(1, h // y)
            return Image.frombytes("L", shape, rng.randbytes(shape[0] * shape[1])).resize(
                (w, h), Image.Resampling.BILINEAR
            )

        texture = Image.blend(grain(2, 2), grain(scale * 2, scale), 0.42)
        return ImageChops.multiply(mask, texture.point(lambda v: min(255, minimum + v * 0.75)))

    if "Spike" in parts:
        s = signs["bar_tabs"]
        stamp = font(s["fonts"][1], 194)
        rng = random.Random(main)
        for i, order in enumerate(s["tabs"]):
            # Printed blanks underneath the graphite. No pre-printed item numbers.
            stock = Image.new("RGB", (1000, 1240), "#ffffff")
            d = ImageDraw.Draw(stock)
            d.rounded_rectangle((38, 46, 962, 1193), radius=21, outline="#c9977e", width=6)
            d.line((60, 79, 940, 79), fill="#d8ada3", width=3)
            rules = (386, 753)
            for y in rules:
                d.line((52, y, 946, y), fill="#b0a4ad", width=4)
            for line, baseline in zip(order, rules, strict=True):
                # Choose the point size at the natural aspect ratio. Keep
                # the descenders of the long order below its pencil rule.
                face = font(s["fonts"][0], 304)
                width = face.getlength(line)
                hand = font(s["fonts"][0], round(304 * min(1, 814 / width)))
                descent = hand.getbbox(line, anchor="ls")[3]
                m = ink(line, hand).filter(ImageFilter.MaxFilter(5))
                m = ribbon(m, rng, 148).rotate(
                    rng.uniform(-2.4, 2.4), Image.Resampling.BICUBIC, expand=True
                )
                x = min(rng.randint(107, 158), 923 - m.width)
                stock.paste("#302635", (x, baseline - 14 + descent - m.height), m)
            m = ink(s["stamp"], stamp)
            ImageDraw.Draw(stock).line((85, 915, 915, 915), "#cd9896", 3)
            mark = Image.new("L", (m.width + 76, m.height + 59))
            mark.paste(m, (38, 29))
            ImageDraw.Draw(mark).rounded_rectangle(
                (6, 5, mark.width - 6, mark.height - 6), 11, outline=255, width=10
            )
            mark = ribbon(mark, rng, 99, 9).rotate(
                (5.4, -4.3, 3.1)[i], Image.Resampling.BICUBIC, expand=True
            )
            stock.paste("#b01024", (110 + i * 58, 1048 - mark.height // 2), mark)
            stock.save(directory / f"hotel_tab{i}.png")

    if "Scroll" in parts:
        s = signs["hotel_scroll"]
        rng = random.Random(main)
        # Six texels to a millimetre across the full 258 x 2428 mm strip.
        stock = Image.new("RGB", (1548, 14568), "#f1e3ca")
        face = font(s["font"], 58)
        y, pitch = 84, 66
        count = 0
        for paragraph in s["paragraphs"]:
            # The head has a wider margin for the card and its wire. The
            # first three paragraphs end just before the first crease.
            width = (800, 888, 942)[count] if count < 3 else 1386
            left = 252 if count < 3 else 81
            rows = wrap(paragraph, face, width, True)
            if y + pitch * len(rows) > stock.height - 72:
                break
            for row in rows:
                x = 12 + (round(face.getlength("- ")) if row.startswith(" ") else 0)
                m = Image.new("L", (1418, pitch + 26))
                ImageDraw.Draw(m).text((x, 17), row.lstrip(), font=face, fill=255)
                stock.paste("#201927", (left - 12 + rng.randint(-1, 1), y - 13), ribbon(m, rng, 146))
                y += pitch
            y += pitch
            count += 1
        print("Scroll", count, "paragraphs. Last:", s["paragraphs"][count - 1], flush=True)
        stock.save(directory / "hotel_type.png")

    if "Till" in parts:
        s = signs["register_receipt"]
        rng = random.Random(main)
        # Measured from the nip, with the type on the descending part of the curl.
        bill = Image.new("RGB", (1280, 3872), "#fff3df")
        face = font(s["font"], 135)
        for j, (label, amount) in enumerate(s["lines"]):
            y = 2755 + 213 * j
            for text, edge in ((label, False), (amount, True)):
                m = ribbon(ink(text, face), rng, 124)
                bill.paste("#50324e", (1150 - m.width if edge else 130, y + rng.randint(-2, 2)), m)
        bill.paste("#654961", (118, 3342), ribbon(Image.new("L", (1044, 9), 255), rng, 113))
        m = ribbon(ink(s["foot"], face), rng, 129)
        bill.paste("#50324e", ((1280 - m.width) // 2, 3460), m)
        if s.get("stamp"):
            # Human interventions 74 (the agent, after the M7 audits): stamped across the figures like 21's OPEN, in
            # the same red and recipe, multiplied so the print shows through the ink.
            m = ink(s["stamp"], font(s["stamp_font"], 104))
            mark = Image.new("L", (m.width + 56, m.height + 40))
            mark.paste(m, (28, 20))
            ImageDraw.Draw(mark).rounded_rectangle(
                (5, 5, mark.width - 6, mark.height - 6), 10, outline=255, width=9
            )
            mark = ribbon(mark, rng, 99, 9).rotate(-3.0, Image.Resampling.BICUBIC, expand=True)
            if mark.width > 1200:
                raise ValueError("Stamp wider than the receipt")
            layer = Image.new("RGB", bill.size, "#ffffff")
            layer.paste("#b01024", ((1280 - mark.width) // 2, 3122 - mark.height // 2), mark)  # in the gap between HELD and THROUGH
            bill = ImageChops.multiply(bill, layer)
        bill.save(directory / "hotel_receipt.png")

    if "Ultraviolet" in parts:
        s = signs["blacklight_card"]
        # One fluorescent plate. The first two lines keep their exact measure.
        # Set condensed Courier to compensate for the steep view down the table.
        lines = s["lines"]
        face = font(s["font"], 73)
        rows = lines[:2] + wrap(lines[2], face, 1590)
        if rows[:2] + [" ".join(rows[2:])] != lines:
            raise ValueError("Card text changed")
        mask = Image.new("L", (2160, 1296))
        for j, line in enumerate(rows):
            m = Image.new("L", (1986, 86))
            ImageDraw.Draw(m).text((6, 60), line, font=face, anchor="ls", fill=255)
            if m.getbbox()[2] >= m.width:
                raise ValueError("Card text clipped")
            m = m.resize((m.width, 146), Image.Resampling.LANCZOS)
            mask.paste(m, (87, 116 + j * 195 + (0 if j == 0 else 52 if j == 1 else 104)))
        # Keep counters clear. A faint penumbra surrounds each hard-edged strike.
        halo = mask.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 0.105)
        ImageChops.lighter(mask.point(lambda v: v * 0.72), halo).save(
            directory / "hotel_fluorescence.png"
        )


def plates(parts):
    """Print only the stock requested for this build."""
    import random

    from PIL import Image, ImageDraw, ImageFont

    directory = ROOT / "assets/gen/blender/lib"
    directory.mkdir(parents=True, exist_ok=True)
    main = json.loads((ROOT / "config/seeds.json").read_text())["main"]

    signs = json.loads((ROOT / "config/signs.json").read_text())

    def face(spec, size):
        return ImageFont.truetype(str(ROOT / "remotion/public/fonts" / spec["font"]), size)

    lettering(parts, main, signs, directory)

    if "Tickets" in parts:
        checks = signs["ticket_roll"]
        salmon, border = "#ff9073", "#823046"
        atlas = Image.new("RGB", (3800, 6800), salmon)
        font = face(checks, 146)
        for i, line in enumerate(checks["numbers"]):
            tile = Image.new("RGB", (380, 680), salmon)
            pen = ImageDraw.Draw(tile)
            for inset, weight in ((24, 6), (38, 2)):
                pen.rounded_rectangle(
                    (inset, inset, 380 - inset, 680 - inset), 34, outline=border, width=weight
                )
            # Two-colour letterpress, with a clear field for the coat-check punch.
            for y in (331, 540):
                pen.line((68, y, 312, y), border, 4)
                for x in (68, 312):
                    pen.ellipse((x - 6, y - 6, x + 6, y + 6), border)
            for y in (76, 601):
                for j in range(12):
                    x = 70 + j * 20
                    pen.ellipse((x, y - 15, x + 20, y + 15), outline=border, width=2)
                for sign in (-1, 1):
                    pen.line((60, y + sign * 19, 320, y + sign * 19), border, 3)
            a, b, c, d = font.getbbox(line)
            pen.text((190 - (a + c) / 2, 433 - (b + d) / 2), line, font=font, fill="#24152b")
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
    if set(parts) & {"Spike", "Scroll", "Till", "Tickets", "Recorder", "Ultraviolet"}:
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
