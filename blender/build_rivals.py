"""Build all four inserts, or isolate e.g. preview=Camera shot=r_camera out=scratch/rv/test."""

import os, sys, time, traceback
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", ".")]


def print_bill():
    """Single-channel printing plate. Run in the repo venv for FreeType."""
    import json
    from PIL import Image, ImageDraw, ImageFont

    root = Path(__file__).resolve().parents[1]
    sign = json.loads((root / "config/signs.json").read_text())["wanted_poster"]
    sheet = Image.new("L", (3480, 3060))
    d = ImageDraw.Draw(sheet)
    for j, (text, font) in enumerate(zip(sign["lines"], sign["fonts"])):
        face = ImageFont.truetype(str(root / "remotion/public/fonts" / font), 670)
        a, b, c, e = face.getbbox(text)
        line = Image.new("L", (c - a, e - b))
        ImageDraw.Draw(line).text((-a, -b), text, 255, font=face)
        line = line.resize((3072, 203 if j else 456), Image.Resampling.LANCZOS)
        sheet.paste(line, (204, 2600 if j else 173))
    for x, b in [(29, 6), (40, 2)]:
        d.rectangle((x * 3, x * 3, 3480 - x * 3, 3060 - x * 3), outline=255, width=b * 3)
    for y in (228, 237, 824, 834):
        d.line((186, y * 3, 3294, y * 3), 255, width=7 if y in (237, 824) else 16)

    def cut(points, colour=255):
        # Cubic interpolation around the scissors' path. Repeat a point for a cusp.
        path = []
        for i, p in enumerate(points):
            a, b, c, e = points[i - 1], p, points[(i + 1) % len(points)], points[(i + 2) % len(points)]
            for j in range(10):
                t = j / 10
                path.append(
                    tuple(
                        1.5
                        * (
                            2 * y
                            + (-x + z) * t
                            + (2 * x - 5 * y + 4 * z - w) * t * t
                            + (-x + 3 * y - 3 * z + w) * t**3
                        )
                        for x, y, z, w in zip(a, b, c, e)
                    )
                )
        d.polygon(path, colour)

    cut(
        [
            (254, 797),
            (255, 795),
            (260, 772),
            (286, 748),
            (359, 730),
            (459, 691),
            (484, 658),
            (495, 651),
            (497, 611),
            (458, 622),
            (411, 619),
            (376, 609),
            (353, 586),
            (347, 558),
            (333, 540),
            (332, 530),
            (349, 537),
            (336, 506),
            (342, 474),
            (368, 433),
            (372, 411),
            (369, 387),
            (384, 351),
            (405, 324),
            (447, 300),
            (499, 282),
            (558, 278),
            (602, 284),
            (650, 283),
            (692, 300),
            (715, 326),
            (717, 352),
            (707, 370),
            (699, 374),
            (712, 414),
            (711, 437),
            (717, 445),
            (712, 448),
            (710, 459),
            (730, 485),
            (744, 499),
            (744, 504),
            (738, 509),
            (721, 514),
            (718, 527),
            (725, 533),
            (726, 537),
            (713, 542),
            (721, 549),
            (718, 556),
            (706, 562),
            (706, 578),
            (711, 588),
            (706, 601),
            (692, 607),
            (655, 606),
            (632, 612),
            (625, 639),
            (639, 671),
            (660, 681),
            (677, 703),
            (752, 730),
            (817, 757),
            (839, 794),
            (834, 801),
            (256, 801),
            (254, 797),
        ]
    )
    # Scissor slits separate the hair wave, turned collar and satin lapel.
    cut([(500, 657), (485, 699), (511, 751), (569, 798), (546, 772), (510, 727), (495, 694)], 0)
    cut([(636, 674), (667, 722), (671, 764), (663, 796), (664, 756), (654, 717)], 0)
    cut([(620, 616), (633, 606), (612, 613), (581, 629), (568, 645), (584, 633)], 0)
    dest = root / "assets/gen/blender/lib/rivals_print.png"
    dest.parent.mkdir(exist_ok=True, parents=True)
    sheet.save(dest)


if __name__ == "__main__" and "--plate" in sys.argv:
    print_bill()
    sys.exit(0)

import bpy
import gr_kit as g
import gr_rivals as rv


def main():
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    start = time.monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    rv.finishes()
    if "preview" not in opts or "Bill" in opts["preview"]:
        import subprocess

        subprocess.run([str(g.k.ROOT / ".venv/bin/python"), "-B", __file__, "--plate"], check=True)
    if "preview" not in opts or "Pad" in opts["preview"]:
        import subprocess

        subprocess.run([str(g.k.ROOT / ".venv/bin/python"), "-B", rv.clerk.__file__], check=True)
    assets = []
    for name in opts.get("preview", ",".join(rv.PARTS)).split(","):
        rv.R.seed(g.seed)
        g.rng.seed(g.seed)
        collection = g.group(name)
        assets.append(collection)
        base = rv.pivot(name + " mm", (0, 0, 0), getattr(rv, rv.PARTS[name]))
        base.scale = (0.001,) * 3
        print(
            name,
            len(collection.objects),
            sum(len(m.polygons) for m in {o.data for o in collection.objects if o.type == "MESH"}),
            round(time.monotonic() - start, 2),
            flush=True,
        )
    print("Hair curves", sum(len(h.curves) for h in bpy.data.hair_curves))
    g.current = None
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer), flush=True)
    if "preview" in opts:
        from rivals import render

        for view in opts["shot"].split(","):
            render({**opts, "shot": view})
    else:
        rv.LIB.parent.mkdir(exist_ok=True, parents=True)
        root = bpy.data.collections.new("Rivals")
        for c in assets:
            root.children.link(c)
        bpy.data.libraries.write(str(rv.LIB), {root}, fake_user=True, path_remap="RELATIVE_ALL")
        print(
            "Build seconds",
            time.monotonic() - start,
            "polygons",
            sum(len(m.polygons) for m in bpy.data.meshes),
        )


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
