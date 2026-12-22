"""Shot 32. Load the approved club library, with an animated owner for this shot only.
shot=32 frames=1:86 res=640x360 spp=16 out=scratch/ce/exit_motion
shot=32 picks=cues res=1280x720 spp=64 device=cpu
"""

import sys, os, json, time, traceback
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]
import bpy
import sr_kit as k
import gr_band
import gr_kit as g

MAP = json.loads((k.ROOT / "timing/map.json").read_text())
SHOTS = {s["id"]: s for s in MAP["shots"]}
VOICE = json.loads((k.ROOT / "timing/voice.json").read_text())

LENGTH = {"32": SHOTS["32"]["frames"]}
CUES = {"32": [1, 6, 18, 30, 40, 47, 60, 86]}
DETAIL = {"e_rise": 18, "e_walk": 72, "e_jacket": 60, "e_table": 86}


def setup(view, scene):
    scene.world = bpy.data.worlds.new("Night")
    scene.world.color = k.col("midnight")[:3]
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -1.65
    stage.build(view)
    for im in bpy.data.images:
        if (
            im.source == "FILE"
            and im.filepath
            and not im.packed_file
            and not Path(bpy.path.abspath(im.filepath)).is_file()
        ):
            raise FileNotFoundError(im.filepath)


def camera(view, f):
    f = DETAIL.get(view, f)
    i = SHOTS["32"]["start_frame"] + f - 1
    return stage.animate(view, f, VOICE["led"][i], VOICE["sing"][i])


def main():
    global stage
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1 :])
    opts.setdefault("out", "assets/gen/blender/m3/club_exit")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.materials()
    import gr_club_exit as stage

    render(opts)


def render(opts):
    view = opts["shot"]
    if view not in LENGTH and view not in DETAIL:
        raise ValueError(f"Unknown shot {view}")
    length = LENGTH.get(view, 1)
    out = Path(opts["out"]).resolve()
    first, last = map(int, opts.get("frames", f"1:{length}").split(":"))
    frames = range(first, last + 1)
    if "picks" in opts:
        frames = (
            sorted({1, *CUES.get(view, []), length})
            if opts["picks"] == "cues"
            else list(map(int, opts["picks"].split(",")))
        )
    if (
        not frames
        or not 1 <= min(frames) <= max(frames) <= length
        or (len(frames) > 1 and out.suffix == ".png")
    ):
        raise ValueError("Invalid range or path")
    scene = bpy.context.scene
    scene.frame_end = length
    r = scene.render
    r.engine = "CYCLES"
    r.threads_mode = "FIXED"
    r.threads = 16
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = map(int, opts.get("res", "1280x720").split("x"))
    r.resolution_percentage = 100
    r.fps = 24
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    cy = scene.cycles
    cy.seed = g.seed
    cy.samples = int(opts.get("spp", 64))
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.05
    cy.adaptive_min_samples = min(4 if cy.samples <= 16 else 8, cy.samples)
    cy.max_bounces = 8
    cy.diffuse_bounces = 1
    cy.glossy_bounces = 3
    cy.transmission_bounces = 8
    cy.sample_clamp_indirect = 4
    if opts.get("device", "cpu") == "gpu":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        if not any(d.use for d in prefs.devices):
            raise RuntimeError("OptiX unavailable")
        cy.device = "GPU"
    start = time.monotonic()
    setup(view, scene)
    ensemble = gr_band.from_stage(opts.get("band", "v1"))
    bpy.context.view_layer.update()
    print("Built", view, round(time.monotonic() - start, 2), "s")
    print(scene.statistics(bpy.context.view_layer), flush=True)
    for f in frames:
        path = (
            out
            if out.suffix == ".png"
            else out / (f"{view}_{f:03}.png" if view in LENGTH else view + ".png")
        )
        if len(frames) > 1 and path.exists():
            continue
        start = time.monotonic()
        scene.frame_set(f)
        gr_band.perform(ensemble, view, f)
        cam = camera(view, f)
        path.parent.mkdir(parents=True, exist_ok=True)
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        print("Rendered", path, round(time.monotonic() - start, 3), "s", flush=True)
        bpy.data.cameras.remove(cam.data, do_unlink=True)


if __name__ == "__main__":
    try:
        main()
    except BaseException:  # noqa: BLE001 - exit Blender on every failure
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
