"""Build the reusable pieces. Pass preview=Name to check a single asset."""

import os, sys, time, traceback
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep")]
import gr_kit as g
import bpy


def main():
    started = time.monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    g.materials()
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1 :])
    # Each round cloth drops under gravity once. Pass simulate=1 to renew all four caches.
    assets = {}
    for variant, name in enumerate(("Linen", "Bistro", "Damask", "Lap")):
        cache = g.library.with_name(name + "_pressed.blend")
        if not cache.exists() or "simulate" in opts or opts.get("renew") == name:
            cache.parent.mkdir(parents=True, exist_ok=True)
            scene.frame_set(1)
            linen = g.group(name)
            g.linen(variant)
            bpy.data.libraries.write(str(cache), {linen}, fake_user=True)
            scene.collection.children.unlink(linen)
        else:
            with bpy.data.libraries.load(str(cache)) as (_, data):
                data.collections = [name]
        for part in bpy.data.collections[name].objects:
            part.active_material = g.cloth
        assets[name] = (None, (0, 0, 0.55), 1.4)
    import gr_props as props

    assets.update(
        {
            "Booth": (props.booth, (0, -0.58, 0.59), 2.5),
            "Bag": (props.bag, (0, 0, 0.603), 0.37),
            "Chair": (props.chair, (0, 0, 0.51), 1.4),
            "Table": (props.table, (0, 0, 0.75), 1.34),
            "Coffee": (lambda: props.table(setting_name="Coffee"), (0, 0, 0.88), 1.24),
            "Cleared": (lambda: props.table(setting_name="Cleared"), (0, 0, 0.88), 1.24),
            "Party": (lambda: props.table(setting_name="Party"), (0, 0, 0.88), 1.24),
            "VIP": (lambda: props.table(True), (0, 0, 0.72), 1.32),
            "TV": (props.television, (0, 0, 0.946), 0.65),
        }
    )
    assets.update(
        {
            "Mic": (props.microphone, (0, 0, 1.47), 0.38),
            "Stool": (props.stool, (0, 0, 0.36), 1.05),
            "Side": (props.side_table, (0, 0, 0.38), 1.08),
        }
    )
    sys.path.append(str(Path(__file__).parent))
    for part, build in [
        ("Vibes", props.vibes),
        ("Bongos", props.percussion),
        ("Bass", props.bass),
        ("Kit", lambda: props.percussion(True)),
        ("Horn", props.trumpet),
    ]:
        assets[part] = (build, (0, -0.3, 0.958), 2.95)
    import gr_stage as stage

    assets.update(
        {
            "Deck": (stage.deck, (-1.53, 3.11, 0.45), 1.63),
            "Wings": (stage.wings, (3.8, 3.6, 0.48), 1.6),
            "Valance": (stage.valance, (0, 3.3, 3.98), 2.3),
            "Drop": (
                lambda: stage.drape(0, 5.74, 13.88, 0, 42, g.pile("lipstick", True)),
                (0, 5.7, 1),
                1.6,
            ),
        }
    )
    import gr_house as house

    for name, build, z, w in [
        ("Station", house.service, 0.66, 2.15),
        ("Bay", house.bay, 2.1, 5.6),
        ("Sconce", house.sconce, 0, 0.89),
        ("Door", house.door, 1.25, 3.45),
        ("Bar", house.bar, 1.24, 3.47),
        ("Window", house.window, 2.16, 4.35),
        ("Ceiling", house.ceiling, 4.44, 4.2),
    ]:
        assets[name] = (build, (0, 0, z), w)
    import gr_people as people

    assets["Owner reverse"] = (lambda: people.owner(True), (0, 0, 1.06), 0.94)
    assets["Owner"] = (people.owner, (0, 0, 1.06), 0.94)
    for name, (builder, target, width) in assets.items():
        if "preview" in opts and name not in opts["preview"].split(","):
            continue
        if builder:
            g.group(name)
            builder()
        collection = bpy.data.collections[name]
        if name in scene.collection.children:
            scene.collection.children.unlink(collection)
        if name in opts.get("preview", "").split(","):
            preview(name, target, width, opts)
    if "preview" not in opts:
        for image in bpy.data.images:
            if image.source == "FILE" and image.filepath and not image.packed_file:
                path = Path(bpy.path.abspath(image.filepath))
                if not path.is_file():
                    raise FileNotFoundError(path)
        bpy.data.libraries.write(
            str(g.library),
            {bpy.data.collections[n] for n in assets},
            fake_user=True,
            path_remap="RELATIVE_ALL",
        )
    print(
        "Build seconds",
        time.monotonic() - started,
        "polygons",
        sum(len(m.polygons) for m in bpy.data.meshes),
    )


def preview(name, target, width, opts):
    scene = bpy.context.scene
    g.current = None
    instance = g.place(name, (0, 0, 0))
    scene.world = bpy.data.worlds.new("Warm")
    scene.world.color = (0.35, 0.29, 0.24)
    r = scene.render
    r.engine = "CYCLES"
    width_px = int(opts.get("size", 480))
    r.resolution_x, r.resolution_y = width_px, width_px * 3 // 4
    r.resolution_percentage = 100
    scene.cycles.samples = int(opts.get("spp", 5))
    scene.cycles.max_bounces = 16
    scene.cycles.transmission_bounces = 14
    scene.cycles.seed = g.seed
    scene.cycles.use_denoising = True
    lamp = bpy.data.lights.new("Soft", "AREA")
    lamp.energy = 60 * width**2
    lamp.size = width
    light = g.attach(bpy.data.objects.new("Key", lamp))
    light.location = g.Vector(target) + g.Vector((-0.6, -0.8, -1 if name == "Ceiling" else 1)) * width
    light.rotation_euler = (g.Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
    if name.startswith("Owner") or name in ("Booth", "Chair", "Bag"):
        light.location = g.Vector(target) + g.Vector((-0.6, 0.9, 1)) * width
        light.rotation_euler = (g.Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
    if "detail" in opts:
        target, width = {
            "Table": ((-0.115, -0.128, 0.843), 0.72),
            "Chair": ((0, -0.2, 0.85), 0.62),
            "Booth": ((0.871, -0.2, 0.49), 1.24),
            "Deck": ((1.32, 2.584, 0.479), 0.727),
            "Wings": ((3.46, 3.34, 0.26), 1.35),
            "Drop": ((0, 5.74, 0.276), 1.25),
        }.get(name, (target, width))
    angle = float(opts.get("angle", 0.36))
    angle += {"Horn": 1.46, "Bongos": 0, "Kit": -0.06, "Vibes": 0.018}.get(name, 0)
    cam = g.k.camera(
        "Study",
        g.Vector(target)
        + g.Vector((g.sin(angle), -g.cos(angle), -1.4 if name == "Ceiling" else 0.15)) * width * 1.6,
        target,
        52,
    )
    r.filepath = str(g.k.ROOT / "scratch" / ("study" + opts.get("pass", "") + name + ".png"))
    bpy.ops.render.render(write_still=True)
    for o in (light, cam, instance):
        bpy.data.objects.remove(o, do_unlink=True)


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
