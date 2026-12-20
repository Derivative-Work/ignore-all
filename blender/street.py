"""shot=2 frames=1:79 res=1920x1080 spp=96 device=gpu out=<dir>"""

import sys, os, traceback, time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", ".")]
import bpy
import gr_street as st
import gr_kit as g
import sr_kit as k
from gr_street import local, ease, LENGTH


def camera(view, f):
    if view == "sightline":
        return k.camera(view, (-0.81, 2.39, 1.515), (0.19, 2.541, 1.524), 31.85, 6.9, 1.73)
    if view == "2":
        t = ease((f - 1) / 78)
        return k.camera(
            view, (14.1 - 0.43 * t, -13.2 + 1.42 * t, 1.026 + 0.23 * t), (10.75, -3.6, 2.65), 18.46
        )
    if view == "26":
        t = ease((f - 1) / 94)
        return k.camera(view, (4.18 + 0.214 * t, 2.224, 1.578), (19.19, 2.26, 3.29), 26)
    return k.camera(
        view,
        *{
            "s_neon": (local((-1.36, -1.55, 4.51)), local((-0.738, 0, 4.73)), 42),
            "s_canopy": ((10.16, -4.27, 1.91), (9.52, -4.81, 2.746), 28),
            "mat": ((8.93, -6.11, 0.853), (7.927, -5.55, 0), 29),
            "runner": ((11.88, -7.07, 1.32), (9.55, -5.46, 0.186), 37),
            "rain": ((5.76, 2.337, 1.72), (6.92, 3.43, 2.521), 56),
            "s_window": ((12.54, -1.106, 1.667), (7.04, 2, 2.097), 37),
            "out": ((13.67, -11.78, 1.256), (7.11, 2, 1.976), 110),
            "ports": ((13.67, -11.78, 1.256), (7.21, -5.55, 1.56), 114),
            "oblique": ((14.1, -13.2, 1.026), (7.11, 2, 1.976), 119),
            "s_doors": ((12.4, -6.87, 1.69), (7.23, -5.55, 1.19), 32),
            "s_poster": ((10.02, -2.01, 1.451), (7.5, -2.618, 1.501), 32),
            "fin": ((18.41, 2.64, 9.37), (19.21, 5.96, 8.93), 54),
            "curtain": ((14.1, -13.2, 1.026), (7.51, -8.414, 1.48), 87),
            "cards": ((10.02, -8.1, 1.451), (7.5, -8.42, 1.515), 32),
            "s_rival": ((10.86, -2.36, 2.26), (19.24, 1.74, 2.874), 25),
            "s_rival_dark": ((10.86, -2.36, 2.26), (19.24, 1.74, 2.874), 25),
            "s_rival_posters": ((18.24, -4.38, 1.81), (20.81, -4.07, 1.421), 32),
            "bolt": ((18.24, 13.4, 1.51), (20.81, 12.95, 1.42), 32),
            "gloves": ((18.24, 6.04, 1.51), (20.81, 6.91, 1.42), 32),
            "lobby": ((18.66, -1.704, 1.39), (22.98, -0.887, 1.15), 37),
            "booth": ((16.54, 0.7, 1.38), (20.3, 1.428, 1.289), 29),
            "s_road": ((13.53, -10.44, 0.835), (11.48, -8.106, -0.146), 32),
            "grating": ((12.005, -9.724, 0.56), (11.15, -8.89, -0.094), 27),
            "cover": ((13.17, -10.16, 0.8), (12.78, -8.97, -0.142), 28),
            "hydrant": ((11.84, -10.29, 0.698), (10.5, -9.33, 0.376), 37),
            "standard": ((12.27, -2.18, 3.41), (10.54, 0, 4.177), 31),
            "bin": ((12.16, -2, 0.9), (10.47, -1.43, 0.346), 35),
            "stairs": ((11, 13.43, 1.44), (7.14, 14.164, 1.718), 36),
            "pawn": ((11.25, 26.86, 1.49), (6.51, 27.39, 1.31), 34),
            "florist": ((12.86, 29.44, 1.759), (7, 31.36, 1.612), 31),
            "lunch": ((13.69, 15.5, 1.939), (7.04, 18.94, 1.54), 32),
            "beyond": ((13.8, 9, 2.13), (13.7, 45.8, 4.833), 49),
            "tank": ((12.9, 50, 11.43), (5.15, 67.44, 10.72), 43),
            "tailor": ((12.93, 9.733, 1.54), (7, 10.5, 1.69), 32),
            "s_shops": ((16.67, 6.73, 1.83), (7, 13.52, 2.266), 23),
            "s_upper": ((14.4, -0.72, 7.4), (7.04, 2.87, 7.32), 26),
            "s_board": (local((0.38, -7.3, 3.14)), local((0, 0, 3.845)), 37),
            "lettering": (local((0, -8, 4.23)), local((0, 0, 4.18)), 41),
        }[view],
    )


def render(opts):
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Last light")
    st.sky(scene)
    scene.view_settings.view_transform = "Standard"
    r = scene.render
    r.engine = "CYCLES"
    r.use_persistent_data = True
    r.threads_mode = "FIXED"
    r.threads = 16
    r.resolution_x, r.resolution_y = map(int, opts.get("res", "1280x720").split("x"))
    r.resolution_percentage = 100
    r.fps = 24
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    cy = scene.cycles
    cy.seed = g.seed
    cy.samples = int(opts.get("spp", 32))
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.042
    cy.adaptive_min_samples = min(12, cy.samples)
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 8
    cy.glossy_bounces = 4
    cy.diffuse_bounces = 2
    cy.transmission_bounces = 8
    cy.transparent_max_bounces = 12
    cy.sample_clamp_indirect = 6
    if opts.get("device") == "gpu":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        if not any(d.use for d in prefs.devices):
            raise RuntimeError("OptiX unavailable")
        cy.device = "GPU"
    k.bloom(scene, threshold=3.21, size=0.378, mix=0.426)
    shot = opts["shot"]
    scene.frame_end = LENGTH.get(shot, 1)
    first, last = map(int, opts.get("frames", f"1:{scene.frame_end}").split(":"))
    out = Path(opts["out"]).resolve()
    if not 1 <= first <= last <= scene.frame_end:
        raise ValueError("Check frame range")
    views = [(shot, f) for f in range(first, last + 1)]
    if "views" in opts:
        views = [
            (view, frame)
            for view in opts["views"].split(",")
            for frame in {"2": [1, 8, 40, 79], "26": [1, 54, 65, 90]}.get(view, [1])
        ]
    if len(views) > 1 and out.suffix == ".png":
        raise ValueError("Use a directory for multiple views")
    for view, f in views:
        path = (
            out
            if out.suffix == ".png"
            else out / (f"{view}_{f:03}.png" if view in LENGTH else view + ".png")
        )
        if len(views) > 1 and path.exists():
            print("Existing", path)
            continue
        scene.frame_set(f)
        st.animate(view, f, opts.get("rival", "dark"))
        camera(view, f)
        # Meter for the row of bare filaments in the upward insert.
        scene.view_settings.exposure = -2.16 if view == "s_canopy" else -1.65
        path.parent.mkdir(parents=True, exist_ok=True)
        r.filepath = str(path)
        start = time.monotonic()
        bpy.ops.render.render(write_still=True)
        print("Rendered", path, round(time.monotonic() - start, 2), "s", flush=True)


def window():
    # Use the approved panes and drapes, and the actual fittings that reflect in them.
    with bpy.data.libraries.load(str(g.library)) as (_, data):
        data.collections = [
            "Window",
            "Wings",
            "Table",
            "Coffee",
            "Bay",
            "Sconce",
            "Ceiling",
            "Booth",
            "Chair",
        ]
    from math import pi

    g.place("Window", (6.916, 2, 0), -pi / 2)
    clear = g.crystal(1.49, (1, 0.992, 0.985), 0.012)
    clear.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.163
    for part in bpy.data.collections["Window"].objects:
        if part.name.startswith("Plate glass"):
            part.active_material = clear
    st.raindrops()
    g.place("Ceiling", (0, 0, 0))
    wall = g.material("midnight")
    for y in (-6, 6):
        g.box("Wall", (0, y, 2.25), (14, 0.12, 4.5), wall)
    for x in (-7, 7):
        for y, w, h, z in [
            (-3, 6, 4.5, 2.25),
            (5, 2, 4.5, 2.25),
            (2, 4, 0.86, 0.43),
            (2, 4, 0.99, 4),
        ]:
            if x == 7 and y == -3:
                g.box("Wall", (7, -2.17, 2.25), (0.12, 4.34, 4.5), wall)
                g.box("Wall", (7, -5.17, 3.55), (0.12, 1.66, 1.9), wall)
                continue
            g.box("Wall", (x, y, z), (0.12, w, h), wall)
    g.box("Wall", (-7, 2, 2.25), (0.12, 4, 4.5), wall)
    g.box("Floor", (0, 0, -0.05), (14, 12, 0.1), g.material("walnut"))
    for y in (-5, -3, -1, 1, 3, 5):
        g.place("Bay", (-6.94, y, 0), pi / 2)
        g.place("Sconce", (-6.74, y - 1, 2.46), pi / 2)
    for x in (-4.32, 1.64, 4.42):
        g.place("Coffee" if x < 0 else "Table", (x, 1.25, 0))
        for side in (-1, 1):
            g.place("Chair", (x + 0.69 * side, 0.97, 0), side * 1.22)
    for x in (-5.31, -2.36, 2.36, 5.31):
        g.place("Booth", (x, -1.29, 0.12))
        g.place("Table", (x, -1.29, 0.12))
    # Complete the short sightline upstage behind the real window. This
    # reverse set is used only by street.py, never by the interior build.
    g.place("Wings", (0, 0, 0))
    g.box("Sconce pier", (6.823, 4.09, 2.25), (0.264, 0.28, 4.5), g.material("oxblood"))
    g.place("Sconce", (6.686, 4.081, 2.46), -pi / 2)
    # An amber pendant at the end of the drape in the reverse set.
    brass = g.material("brass", metal=0.74)
    before = set(bpy.context.scene.objects)
    g.rod((6.27, 3.23, 2.116), (6.27, 3.23, 4.43), 0.012, brass)
    g.lathe(
        "Bell",
        (6.27, 3.23, 2.081),
        [(0.124, 0), (0.126, 0.008), (0.086, 0.034), (0.031, 0.063), (0.017, 0.09)],
        brass,
    )
    g.ball("Amber opal", (6.27, 3.23, 1.982), (0.131, 0.131, 0.16), g.material("key", glow=2.59))
    for z in (1.969, 1.988):
        g.ring((6.27, 3.23, z), 0.132, 0.004, brass)
    for part in set(bpy.context.scene.objects) - before:
        part["reverse_only"] = True
    g.place("Table", (5.947, 2.777, 0))["reverse_only"] = True
    reverse_lights = set(bpy.context.scene.objects)
    st.lamp((5.95, 2.77, 0.99), None, 0.11, 4, "#ffac53")
    st.lamp((6.352, 3.705, 2.43), None, 0.25, 43, "#ffb25e")
    st.lamp((4.79, 1.633, 2.76), (5.76, 3.54, 1.76), (2.4, 1.3), 113, "#ff9458")
    st.lamp((7.754, 2.2, 3.32), (6.65, 3.39, 1.8), (2.41, 0.43), 73, "#ff9b4d")
    st.lamp((7.379, 1.47, 1.8), (6.6, 0.226, 1.61), (0.69, 1.64), 39, "#ff8d39")
    for source in set(bpy.context.scene.objects) - reverse_lights:
        source["reverse_only"] = True
    st.lamp((2, -0.21, 3.84), (3.44, 1, 0), (5, 3), 168, "#ffb56c")
    st.lamp((6.12, 3, 2.98), (6.93, 3.49, 1.43), (0.42, 1), 12, "#ffb561")


def main():
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.threads_mode = "FIXED"
    bpy.context.scene.render.threads = 16
    st.load()
    window()
    render(opts)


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
