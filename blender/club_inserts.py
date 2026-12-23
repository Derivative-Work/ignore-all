"""Glass Room inserts. Invoke through capped.sh as for glass_room.py.

Run .venv/bin/python blender/club_ink.py once after a change of sign copy or type.
The club library comes from build_club.py. Render one view per invocation.
Multi-frame jobs skip existing PNGs. Single frames overwrite.

shot=25 frames=1:125 res=640x360 spp=16 device=cpu out=scratch/cp/motion
shot=35 picks=cues out=assets/gen/blender/m3/club_inserts
shot=c_tote out=assets/gen/blender/m3/club_inserts
"""

import sys, os, traceback, time, json
from math import pi, sin, exp
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]
import bpy
import gr_kit as g
import sr_kit as k
import gr_band
from mathutils import Vector as V

LENGTH = {"25": 125, "35": 211, "49": 90, "54": 300, "55": 112}
NOW, VOLUNTEER, AUDIENCE, EXIT, COFFEE = 73, 72, 135, 182, 64
FIRST, REVOLUTION, HUNDRED = 2, 189, 8
CUES = {
    "25": [NOW],
    "35": [30, VOLUNTEER, 111, AUDIENCE, 160, EXIT, 195],
    "49": [COFFEE],
    "54": [FIRST, REVOLUTION, REVOLUTION + 9],
    "55": [HUNDRED],
}


def ease(f, a, b):
    t = max(0, min(1, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def studio():
    k.area_light("Key", (-1, -2, 3), (0, 0, 0.8), 170, 1.9, "ivory")
    k.area_light("Strip", (1, 1, 2), (0, 0, 0.8), 125, 1.2, "key", size_y=0.32)
    k.area_light("Bounce", (2, -1, 2), (0, 0, 0.8), 52, 1.4, "rim")


def setup(view, scene):
    global diners
    diners=[]
    scene.world = bpy.data.worlds.new("Night")
    scene.world.color = k.col("midnight")[:3]
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -1.5
    if view == "test_guests":
        sets.preview_guests()
        studio()
    elif view == "test_group":
        sets.rehearsal()
        studio()
    elif view == "test_cards":
        sets.stock("Chair Linen")
        sets.card_pair(1)
        k.area_light("Paper", (0.35, 2.44, 2), (0.12, 1.44, 0.8), 27, 0.65, "ivory")
        k.area_light("Velvet", (-0.64, 0.79, 1.66), (0.12, 1.34, 0.8), 26, 0.55, "key")
    elif view in ("25", "c_cards"):
        global pinspots
        pinspots = sets.reservations()
    elif view == "test_phone":
        sets.stock("Mic")
        sets.exchange()
        studio()
    elif view == "test_tube":
        sets.stock("Mic")
        sets.tube()
        studio()
    elif view == "test_exit":
        sets.stock("Mic Drop Deck")
        sets.exit_station()
        for name in ("Deck", "Drop"):
            g.place(name, (0, 0, 0))
        k.area_light("Key", (-1, 1.9, 3.5), (0, 3, 1.6), 150, 1.4, "ivory")
        k.area_light("Edge", (1, 4, 2.5), (0, 3, 1.6), 120, 1, "key")
    elif view in ("49", "c_ring", "test_ring"):
        sets.stock(sets.DINING + " TV")
        if view != "test_ring":
            sets.stalls()
            g.place("Chair", sets.VOLUNTEER, -0.79)
            g.place("Party", (1.64, 1.25, 0))
            g.place("Chair", (0.915, 1, 0), -0.94)
            k.area_light("On the booths", (-1, -1, 3.82), (0, -1, 0), 172, 3, "key")
        sets.coffee_table()
        k.area_light("Edge of stage", (-0.51, 2.68, 2.41), (-1, 1.47, 0.71), 70, 1.65, "key")
        k.area_light("Window", (-2.7, 0.154, 2.38), (-0.804, 1.173, 0.715), 54, 1.2, "rim")
        k.area_light("Pin", (-2.31, 1.84, 2.68), (-1.141, 1.61, 0.77), 42, 0.42, "ivory")
    elif view in ("54", "55", "test_tote", "c_tote", "c_flap"):
        global drums
        finish = sets.tote(view == "test_tote")
        before, after = json.loads((k.ROOT / "config/signs.json").read_text())["tote_board"]["numbers"]
        carry = view in ("55", "c_flap")
        start = before.rjust(3)
        lap = "".join(str((int(before) + i) % 10) for i in range(1, 11))
        states = (
            [a + b for a, b in zip(start, after)]
            if carry
            else [" ", " " + start[1], " " + start[2] + lap]
        )
        drums = [sets.wheel(i, s, finish) for i, s in enumerate(states)]
    elif view in ("35", "c_crowd", "c_wayout"):
        global stage_lights, bridge_start, bridge_voice
        timeline = json.loads((k.ROOT / "timing/map.json").read_text())
        bridge_start = next(s["start_frame"] for s in timeline["shots"] if s["id"] == "35")
        bridge_voice = json.loads((k.ROOT / "timing/voice.json").read_text())
        stage_lights = sets.bridge()
    else:
        raise ValueError(view)
    from gr_seated_hands import Seated, SCORE
    bpy.context.view_layer.update()
    for name in SCORE:
        c=bpy.data.collections.get(name)
        if c is not None:
            rig=next((o for o in c.all_objects if o.type=='ARMATURE'),None)
            if rig: diners.append(Seated(rig,name,c))
    for im in bpy.data.images:
        if (
            im.source == "FILE"
            and im.filepath
            and not im.packed_file
            and not Path(bpy.path.abspath(im.filepath)).is_file()
        ):
            raise FileNotFoundError(im.filepath)


def wheels(carry, f):
    for leaves in drums:
        # Only expose the bottom leaf, the leaves in flight and one poised
        # above them. Other leaves are inside the housing behind the stops.
        times = [100]
        for j in range(1, len(leaves) - 1):
            if carry:
                phase = (f - HUNDRED + 6) / 6
            elif j == 1:
                phase = (f - FIRST + 2.5) / 2.5
            else:
                phase = (f - REVOLUTION + 1 - 2 * (j - 2)) / 6
            times.append(phase)
        times.append(-100)
        bottom = max(j for j, t in enumerate(times) if t >= 1)
        poised = next(j for j, t in enumerate(times) if t <= 0)
        for j, (leaf, t) in enumerate(zip(leaves, times)):
            leaf.hide_render = not bottom <= j <= poised
            angle = pi * max(0, min(1, t)) ** 1.57
            if t > 1:
                angle -= 0.172 * abs(sin(6.82 * (t - 1))) * exp(-4.6 * (t - 1))
            leaf.rotation_euler.x = angle
            leaf.location.y = sets.BOARD[1] - 0.017 + 0.007 * int(t <= 0 or t >= 1)


MOVE, SETTLE, RETURN = 24, 5, 187
# Each mark holds until the next 24-frame move. A single short track
# keeps foreground tables out of the lens during the changes of focus.
ARC = ((-.31, -3.04, 2.53), (-.23, 1.75, .99), 30.5)
ON_PROBE = ((-.84, -2.53, 1.99), (-1.158, 1.5, .815), 75)
ON_PARTY = ((.01, -2.46, 1.94), (.751, 1.325, 1.047), 58)
ON_STAND = ((-.29, -2.42, 2.57), (-.36, 2.865, 1.572), 83)


def bridge_camera(view, f):
    cards, reflections, house, spots = stage_lights
    cue = {"c_crowd": AUDIENCE, "c_wayout": EXIT}.get(view, f)
    # The Volunteer is silent through this verse, including all three snaps.
    rig = bpy.data.objects["probe"]
    rig["led"] = bridge_voice["led"][bridge_start + cue - 1]
    rig["sing"] = bridge_voice["sing"][bridge_start + cue - 1]
    rig.update_tag()
    for lamp, level in house:
        lamp.data.energy = level * .019
    for (lamp, level), start in zip(spots, (VOLUNTEER, AUDIENCE, EXIT)):
        lamp.data.energy = level if cue >= start else 0
    for card in cards:
        card.hide_render = cue < VOLUNTEER
    for o in reflections:
        o.hide_render = cue < EXIT
    if view == "c_crowd":
        return k.camera(view, (.84, -1.425, 1.686), (.734, 1.303, 1.083), 40, 9)
    if view == "c_wayout":
        return k.camera(view, (-.42, .149, 2.084), (-.37, 2.84, 1.54), 47, 10)
    p, q, lens = ARC
    for end, (r, s, focal) in (
        (VOLUNTEER - SETTLE, ON_PROBE),
        (AUDIENCE - SETTLE, ON_PARTY),
        (EXIT - SETTLE, ON_STAND),
        (RETURN + MOVE, ARC),
    ):
        t = ease(f, end - MOVE, end)
        p, q = V(p).lerp(V(r), t), V(q).lerp(V(s), t)
        lens += (focal - lens) * t
    return k.camera(view, p, q, lens, 9)


def camera(view, f):
    for guest in diners:
        guest.pose(f,shot=view)
    sets.room.tv.tune(view, f)
    if view in ("35", "c_crowd", "c_wayout"):
        return bridge_camera(view, f)
    if view in ("54", "55", "test_tote", "c_tote", "c_flap"):
        wheels(
            view in ("55", "c_flap"),
            6 if view == "c_flap" else 30 if view.startswith(("test", "c_")) else f,
        )
        p = V(sets.BOARD)
        if view == "c_flap":
            return k.camera(view, p + V((0.833, -1.131, -0.267)), p + V((0.287, -0.045, 0)), 53, 11)
        if view in ("test_tote", "c_tote"):
            return k.camera(view, p + V((0.381, -2.66, -0.311)), p + V((0, 0, 0.061)), 54)
        t = ease(f, 1, 300) if view == "54" else 1 + ease(f, 1, 112)
        return k.camera(
            view,
            p + V((-0.943 + 0.294 * t, -5.081 + 0.381 * t, -1.76 + 0.092 * t)),
            p + V((0, 0, -0.125 + 0.075 * t)),
            55 + 4 * t,
            7,
        )

    if view == "test_cards":
        return k.camera(view, (-0.03, 2.52, 1.12), (0.12, 1.46, 0.82), 59, 8)
    if view in ("25", "c_cards"):
        for light in pinspots:
            light.data.energy = 480 if view == "c_cards" or f >= NOW else 0
        if view == "c_cards":
            return k.camera(view, (-0.116, 2.59, 1.206), (0.115, 1.464, 0.822), 55, 10)
        t = (f - 1) / 124
        x = 1.927 - 3.84 * (0.39 * t + 0.61 * ease(f, 8, 137))
        y = 1.34 + 0.175 * t
        return k.camera(view, (x + 0.34 - 0.73 * t, y + 1.995, 1.55), (x, y, .897), 39, 5.6)
    if view == "test_phone":
        return k.camera(view, (0.307, -0.713, 1.256), (0, 0, 0.917), 57)
    if view == "test_tube":
        return k.camera(view, (0.56, -1.13, 1.39), (0.045, -0.05, 1.133), 56)
    if view == "test_exit":
        return k.camera(view, (0.39, 0.32, 2.089), (-0.25, 3.284, 1.58), 49)
    if view in ("c_ring", "test_ring"):
        return k.camera(view, (-0.871, 1.88, 1.151), (-1.163, 1.626, 0.747), 74, 11)
    if view == "49":
        t = (f - 1) / 89
        return k.camera(
            view,
            (-1.531 - .084*t, 2.881 - .14*t, 1.529 - .045*t),
            (-.762 - .053*t, 1.51 + .051*t, .716),
            46 + 4*t,
            9,
        )
    if view == "test_group":
        return k.camera(view, (1.24, -2.8, 1.93), (1.64, 1.25, 1.05), 58)
    return k.camera(view, (0.1, -4.4, 1.43), (0, 0, 0.99), 51)


def main():
    global sets
    opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1 :])
    opts.setdefault("out", "assets/gen/blender/m3/club_inserts")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.materials()
    import gr_club_inserts as sets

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
