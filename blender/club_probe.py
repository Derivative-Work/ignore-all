"""The Volunteer on stage. Run club_probe_prints.py with project Python once.
Needs club.blend, street.blend (41) and the Hotel's confirmation card (40).
One shot per call through capped.sh, as for club_inserts.py.

shot=24 picks=cues res=1280x720 spp=64 device=cpu out=assets/gen/blender/m3/club_probe
shot=48 frames=1:256 res=640x360 spp=16 out=scratch/cp/probe_motion
shot=p_paper out=assets/gen/blender/m3/club_probe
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
SOMEONE, PERSON, SCREEN, WHATEVER = 35, 5, 51, 189
CAR, EXCHANGE_START, EXCHANGE_END, IS, SILENCE, LOWER = 31, 36, 48, 68, 71, 89
OPEN_FRAME, FALL, LAND, DIM, THIRD = 105, 149, 165, 30, 52
HELD_NOTE, CARRIER_IN, LEVER, WHOOSH, GONE = 3, 25, 36, 43, 58
THAT, WERENT, MINE = 61, 67, 89
SOURCE, MICROPHONE, PROCEED, NO, STOP = 92, 140, 230, 4, 10
CUES = {
    "6": [SOMEONE],
    "22": [PERSON, SCREEN, WHATEVER],
    "24": [CAR, IS, SILENCE, LOWER],
    "40": [FALL, LAND],
    "41": [51],
    "45": [HELD_NOTE, CARRIER_IN, LEVER, WHOOSH, GONE, THAT, WERENT, MINE],
    "46": [DIM, THIRD],
    "48": [SOURCE, MICROPHONE, PROCEED],
    "53": [NO],
    "59": [2, 98, 600, 1151],
}
LENGTH = {n: SHOTS[n]["frames"] for n in CUES}
DETAIL = {
    "p_envelope": ("24", 1),
    "p_note": ("24", IS),
    "p_scroll": ("40", 85),
    "p_card": ("40", LAND),
    "p_folder": ("45", 2),
    "p_tube": ("45", WHOOSH + 8),
    "p_teletype": ("48", MICROPHONE),
    "p_paper": ("48", 246),
    "p_credits": ("59", 1200),
    "p_band": ("48", 1),
    "test_probe": ("53", 5),
}


def ease(f, a, b):
    t = max(0, min(1, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def drive(shot, f):
    # No tail on the final syllable. Hold the last spoken sample through the cut.
    if shot == "53":
        f = min(f, STOP)
    idx = SHOTS[shot]["start_frame"] + f - 1
    sing = VOICE["sing"][idx]
    led = VOICE["led"][idx]
    # Four small reversals in one second in these takes. Use a centred
    # five-frame triangle so the light stays in phase with the raw iris.
    if shot in ("41", "48"):
        first = SHOTS[shot]["start_frame"]
        last = first + LENGTH[shot] - 1
        led = (
            sum(
                w * VOICE["led"][min(last, max(first, idx + j - 2))]
                for j, w in enumerate((1, 2, 3, 2, 1))
            )
            / 9
        )
    if shot == "46":
        led *= 1 - 2 * ease(f, DIM, THIRD) / 3
    rig = bpy.data.objects["probe"]
    rig["led"], rig["sing"] = led, sing
    rig.update_tag()
    return sing, led


def setup(view, scene):
    scene.world = bpy.data.worlds.new("Night")
    scene.world.color = k.col("midnight")[:3]
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -1.65
    shot = DETAIL.get(view, (view, 1))[0]
    if shot in ("46", "53"):
        stage.close_set(view)
    elif shot == "59":
        stage.dispatch_desk("p_credits")
    elif shot == "48":
        stage.dispatch_desk(view)
    elif shot == "45":
        stage.tube_set(view)
    elif shot == "40":
        stage.paperwork(view)
    elif shot == "24":
        stage.reading(view)
    elif shot == "22":
        stage.owner_table()
    elif shot in ("6", "41"):
        stage.approved(shot)
    else:
        raise ValueError(view)
    for im in bpy.data.images:
        if (
            im.source == "FILE"
            and im.filepath
            and not im.packed_file
            and not Path(bpy.path.abspath(im.filepath)).is_file()
        ):
            raise FileNotFoundError(im.filepath)


def shoulder_move(f):
    return ease(f, 1, WHATEVER), ease(f, WHATEVER, LENGTH["22"])


def camera(view, f, *, opening=False, screen=None):
    shot, f = DETAIL.get(view, (view, f))
    if shot == "59":
        return stage.credits_impression(f)
    sing, led = drive(shot, f)
    stage.club.tv.tune(shot, f, variant=screen)
    if shot in ("6","22","41"):
        from gr_seated_hands import owner
        owner(bpy.data.collections["Owner" if shot=="41" else "Owner reverse"],f)
    if shot in ("46", "53"):
        return stage.macro(view, sing, f)
    if shot in ("6", "41"):
        if shot == "41":
            stage.club.street.animate(shot, f, "lit")
        if shot == "6":
            turn = ease(f, SOMEONE - 7, SOMEONE) * (1 - ease(f, SOMEONE + 4, 49))
            bpy.data.objects["probe"].rotation_euler = (-0.32 + 0.15 * turn, 0, 2.35 - 1.02 * turn)
            stage.club.signal.pose(sing, turn)
        return stage.club.camera(f)
    if shot == "22":
        return stage.over_shoulder(ease(f, PERSON, SCREEN), *shoulder_move(f), f if opening else None)
    if shot == "24":
        return stage.mind_reading(
            view,
            f,
            sing,
            led,
            ease(f, EXCHANGE_START, EXCHANGE_END),
            ease(f, SILENCE - 1, SILENCE + 4),
            ease(f, LOWER, 116),
        )
    if shot == "40":
        progress = 0.27 * ease(f, 4, 35) + 0.34 * ease(f, 55, 91) + 0.39 * ease(f, 116, 160)
        return stage.digest(
            view,
            sing,
            progress,
            max(0, min(1, (f - FALL) / (LAND - FALL))),
            ease(f, OPEN_FRAME, FALL + 6),
        )
    if shot == "45":
        flight = max(0, min(1, (f - WHOOSH + 1) / (GONE - WHOOSH + 1)))
        return stage.dispatch(
            view, sing,
            ease(f, HELD_NOTE - 1, CARRIER_IN),
            ease(f, CARRIER_IN - 2, LEVER - 2),
            ease(f, LEVER - 2, WHOOSH - 1),
            flight,
            ease(f, LEVER, WHOOSH + 10) * (1 - ease(f, GONE, MINE)),
            ease(f, WHOOSH - 1, WHOOSH + 12),
            ease(f, LEVER, WHOOSH) * (1 - ease(f, GONE, WERENT)),
            .32 * ease(f, THAT, WERENT + 4) + .68 * ease(f, WERENT, MINE + 15),
        )
    if shot == "48":
        return stage.teletype(view, f, ease(f, 19, PROCEED))
    raise ValueError(shot)


def main():
    global stage
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1 :])
    opts.setdefault("out", "assets/gen/blender/m3/club_probe")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.materials()
    import gr_club_probe as stage

    render(opts)


def render(opts):
    view = opts["shot"]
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
    ensemble = gr_band.from_stage(opts.get("band", "v2"))
    bpy.context.view_layer.update()
    print("Built", view, round(time.monotonic() - start, 2), "s")
    print(scene.statistics(bpy.context.view_layer), flush=True)
    if view == "59":
        import credits_printer
        import shutil
        last_pose = None
    for f in frames:
        path = (
            out
            if out.suffix == ".png"
            else out / (f"{view}_{f:03}.png" if view in LENGTH else view + ".png")
        )
        if len(frames) > 1 and path.exists():
            continue
        tmp = path.with_name("." + path.name) if view == "59" else path
        if view == "59":
            # No other actor, animated light, camera or changing seed in this
            # insert. Expose a completely stationary pose as a film hold.
            state = credits_printer.state(f)
            if state == last_pose:
                shutil.copyfile(last_path, tmp)
                tmp.replace(path)
                print("Held", path, flush=True)
                continue
            last_pose, last_path = state, path
        start = time.monotonic()
        scene.frame_set(f)
        gr_band.perform(ensemble, view, f)
        cam = camera(view, f)
        path.parent.mkdir(parents=True, exist_ok=True)
        r.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        if tmp != path:
            tmp.replace(path)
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
