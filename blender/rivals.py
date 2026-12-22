"""shot=27 frames=1:93 res=640x360 spp=16 device=cpu out=scratch/rv/motion"""

import os, sys, time, traceback
from math import pi, sin, cos, exp
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", ".")]
import bpy
from mathutils import Vector as V
import gr_kit as g
import sr_kit as k
import gr_rivals as rv

LENGTH = {"27": 93, "28": 90, "30": 98, "31": 49}
TILT, APPROACH, SETTLE, CLICKS, LAST_CLICK = 34, 38, 47, 48, 82
APPROACH_PAGE, WRITE, CLEAR_PAGE = 23, rv.clerk.WRITE, 90
GRAND, HEAD = 61, 87
TWITCH, EAR = (10, 30), 39
RABBIT_VIEWS = ("31", "muzzle", "r_rabbit", "r_rabbit_front")
CUES = {"27": CLICKS, "28": WRITE, "30": GRAND, "31": EAR}
GROUPS = {
    "27": "Studio Camera Screen Panel SwitchHand",
    "28": "Desk Recorder Pad PenHand",
    "30": "Steps Bill",
    "31": "House Hat Rabbit",
    "r_camera": "Camera Studio",
    "r_hand": "SwitchHand",
    "r_panel": "Panel",
    "r_recorder": "Recorder Desk",
    "r_notepad": "Pad PenHand Desk",
    "r_steps": "Steps",
    "r_poster": "Steps Bill",
    "r_hat": "Hat House",
    "r_rabbit": "House Hat Rabbit",
    "r_rabbit_front": "House Hat Rabbit",
    "r_ears": "House Hat Rabbit",
    "r_paws": "House Hat Rabbit",
    "wide": "House Hat Rabbit",
}
O = bpy.data.objects


def ease(f, a, b):
    t = min(1, max(0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def camera(view, f):
    def aim(target, width, direction, lens=60, stop=11):
        pos = V(target) * 0.001
        return k.camera(view, pos + V(direction).normalized() * width * lens / 36000, pos, lens, stop)

    if view == "27":

        def pose(t):
            push = ease(t, 1, TILT)
            # Remap the eased move to allow for the rapidly shortening
            # eye-to-target distance. Keep both tracks straight.
            u = ease(t, TILT, SETTLE)
            tilt = 1.67 * u / (1 + 0.67 * u)
            eye = V((476, -3200 + 165 * push, 2080)).lerp(V((-80, -1388, 1464)), tilt)
            target = V((-9, 60, 1617 + 2 * push)).lerp(rv.PANEL + V((111, -57, 67)), tilt)
            target.x -= 84 * ease(t, CLICKS, CLICKS + 10)
            track = ease(t, CLICKS, 93)
            target += V((-23, 117, 12)) * track
            eye += V((-214, 73, -51)) * track
            return 0.001 * eye, 0.001 * target, 43 + tilt * 5.5

        cam = k.camera(view, *pose(f), 10)
        for t in (f - 1, f + 1, f):
            p, q, _ = pose(t)
            cam.location = p
            cam.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler()
            for key in ("location", "rotation_euler"):
                cam.keyframe_insert(key, frame=t)
        return cam
    if view == "28":
        t = ease(f, 14, 44)
        u = ease(f, 42, 82)
        target = V((-122, -8, 114)).lerp(V((158, -17, 139)), t)
        target += V((-8, -20, 0)) * u
        return aim(target, 707 - 356 * t - 104 * u, (-0.08 - 0.27 * t, -1, 1.54 - 0.56 * t), 60, 18)
    if view == "30":
        t = ease(f, -9, GRAND)
        end = ease(f, 67, HEAD + 4)
        eye = V((-7314, -1710, -2090)).lerp(V((-219, -2276, 1480)), t)
        eye.y -= 411 * sin(pi * t)
        eye = eye.lerp(V((-49, -1086, 1610)), end)
        target = V((-2930, -1145, -729)).lerp(V((0, -22, 1550)), t)
        target.z += 216 * sin(t * pi)
        target = target.lerp(V((41, -31, 1591)), end)
        return k.camera(view, 0.001 * eye, 0.001 * target, 26 + 13 * t + 11 * end, 9)
    if view == "31":
        t = ease(f, 1, 49)
        return aim((-12, -5, 949 + 135 * t), 1369 - 588 * t, (0.103, -1, 0.129 + t * 0.016), 73, 6.3)
    return aim(
        *{
            "r_camera": ((-562, 5, 1581), 1710, (0.36, -1, 0.26)),
            "r_hand": ((-130, -697, 1008), 456, (-0.91, -1, 0.72), 62, 17),
            "r_steps": ((-2750, -1432, -980), 3800, (-1, -0.044, 0.46), 39, 13),
            "r_hat": ((0, 0, 922), 555, (-0.083, -1, 0.21), 68, 13),
            "r_rabbit": ((-28, -40, 1091), 258, (0.15, -1, 0.095), 74, 20),
            "r_rabbit_front": ((-25, -44, 1097), 245, (-sin(0.518), -cos(0.518), 0.028), 83, 24),
            "muzzle": ((-57, -98, 1077), 95, (-0.52, -1, 0.04), 80, 20),
            "r_paws": ((-55, -102, 1014), 229, (-0.39, -1, 0.42), 75, 19),
            "r_ears": ((0, 11, 1196), 279, (-0.435, -1, 0.12), 88, 16),
            "trim": ((627, 239, 946), 371, (-0.245, -1, 0.14), 67, 16),
            "wide": ((0, 0, 647), 2670, (0.115, -1, 0.085), 60, 12),
            "buck": ((0, 0, 1127), 704, (0.07, -1, 0.175), 68, 12),
            "table": ((0, 0, 766), 952, (-0.13, -1, 0.31), 58, 8),
            "r_poster": ((0, -21, 1550), 2065, (-0.085, -1, 0.035), 52, 10),
            "door": ((954, 0, 1514), 6091, (-0.53, -1, 0), 42, 13),
            "r_notepad": ((171, -18, 130), 466, (-0.24, -1, 1.73), 62, 20),
            "r_recorder": ((-165, -31, 81), 724, (0.18, -1, 1.49), 62, 15),
            "r_panel": ((-206, -728, 927), 434, (0.5, -1, 0.87), 55, 18),
            "r_screen": ((640, -230, 1600), 1820, (-0.55, -1, 0.1)),
        }[view]
    )


# Each stroke is traced on the spherical cap of its bat. Lift clear on
# the return, then traverse one pitch or index the carriage to a new row.
def key_machine():
    hits = [
        (row, col) for row in range(3) for col in (range(6, 0, -1) if row % 2 == 0 else range(1, 7))
    ]

    def state(i, t):
        row, col = hits[i]
        lever = O[f"Throw {row} {col}"]
        s = (-1) ** row
        a = s * 0.56 * (1 - 2 * ease(t, -0.48, 0.48))
        offset = V((23 * sin(a) + s * 13, 0, 23 * cos(a) + 3))
        return lever, a, rv.toggle_position(row, col) + offset

    for i in range(len(hits)):
        mid = CLICKS + (LAST_CLICK - CLICKS) * i / (len(hits) - 1)
        for j in range(-4, 5):
            t = j / 8
            lever, a, _ = state(i, t)
            lever.rotation_euler.y = a
            lever.keyframe_insert("rotation_euler", index=1, frame=mid + t)
        for j in range(-4, 12):
            t = j / 8
            _, _, p = state(i, t)
            if t > 0.5:
                nextpos = state(i + 1, -0.5)[2] if i + 1 < len(hits) else p + V((0, 0, 34))
                p = p.lerp(nextpos, ease(t, 0.5, 1.5))
                if i + 1 < len(hits):
                    p.z += 23 * sin(pi * (t - 0.5)) ** 2
            key_wrist(p, mid + t)
    start = state(0, -0.5)[2]
    key_wrist(start + V((32, 0, 43)), APPROACH)
    key_wrist(start + V((3, 0, 20)), CLICKS - 3)


def key_wrist(p, f):
    for name, point in [("Traveller", p), ("Gantry slide", (rv.PANEL.x + 788, p.y + 32, p.z + 89))]:
        o = O[name]
        o.location = point
        o.keyframe_insert("location", frame=f)
        o.cycles.motion_steps = 3
    yoke = O["Yoke"]
    yoke.location.y = p.y + 32
    yoke.keyframe_insert("location", index=1, frame=f)


class Clerk:
    """Read the font mask and pencil path from the same subframe clock."""

    def __init__(self):
        import numpy as np

        c = rv.clerk
        with np.load(c.CACHE) as data:
            self.path = data["path"]
            self.times = self.path[:, 2].tolist()
            self.lifts = set(data["starts"])
            pixels = np.zeros((c.H * c.W, 4), dtype="f")
            pixels[:, 3] = 1
            pixels[data["offset"], 0] = data["strength"]
            pixels[data["offset"], 1] = data["when"] / 128
        im = bpy.data.images.new("Clerk graphite", width=c.W, height=c.H, float_buffer=True)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        sh = rv.Patina(O["Top leaf"].active_material)
        uv = sh.node("VectorMath", operation="MULTIPLY_ADD")
        sh.set(uv.inputs[0], sh.xyz)
        sh.set(uv.inputs[1], (1 / 180, 1 / 234, 0))
        sh.set(uv.inputs[2], (0.5, 0.5, 0))
        tex = sh.node("TexImage", image=im, extension="CLIP", interpolation="Closest")
        sh.set(tex.inputs[0], uv.outputs[0])
        ink = sh.node("SeparateXYZ")
        sh.set(ink.inputs[0], tex.outputs[0])
        self.clock = sh.node("Value").outputs[0]
        visited = sh.math("LESS_THAN", ink.outputs[1], self.clock)
        sh.tint("#271e26", sh.math("MULTIPLY", ink.outputs[0], visited))

    def paper(self, f):
        self.clock.default_value = (f + 0.00001) / 128

    def point(self, t):
        from bisect import bisect_right

        def at(i):
            return V(rv.leaf(*self.path[i, :2]))

        if t < WRITE:
            u = ease(t, APPROACH_PAGE, WRITE)
            return V((32, -69, 13)).lerp(at(0), u) + V((0, 0, 9 * sin(pi * u) ** 2))
        if t >= rv.clerk.STOP:
            return at(-1) + V((21, -7, 15)) * ease(t, rv.clerk.STOP, CLEAR_PAGE)
        j = bisect_right(self.times, t)
        a, b = self.times[j - 1 : j + 1]
        if j in self.lifts:
            u = ease(t, a, b)
            return at(j - 1).lerp(at(j), u) + V((0, 0, min(4, 3 * (b - a)) * sin(pi * u) ** 2))
        return at(j - 1).lerp(at(j), (t - a) / (b - a))

    def place(self, t):
        O["Writer"].location = rv.PAD + self.point(t) - V(rv.TIP_ORIGIN)

    def keys(self):
        # Include the ends of even the very short strokes and every lift.
        o = O["Writer"]
        frames = {j / 48 for j in range(APPROACH_PAGE * 48, CLEAR_PAGE * 48 + 1)}
        frames.update(round(t, 5) for span in rv.clerk.SPANS for t in span)
        for t in sorted(frames):
            self.place(t)
            o.keyframe_insert("location", frame=t)
        o.cycles.motion_steps = 4


def write_keys():
    clerk.keys()
    for s in (-1, 1):
        o = O["Reel " + str(s)]
        for f in range(0, 92):
            o.rotation_euler.z = s * 0.43 + 0.14 - f * (0.138 + 0.034 * s)
            o.keyframe_insert("rotation_euler", index=2, frame=f)


def light_desk():
    rv.light((-413, -343, 996), 62, "#fff6ea", 525, (0, 0, 0), 145)
    rv.light((440, 270, 621), 41, "#e9edff", 470, (0, 0, 100), 75)
    rv.light((624, -591, 382), 23, "#ffdfbd", 286, (110, 0, 122), 350)


def setup(view, scene):
    global clerk, move_nose
    if view in RABBIT_VIEWS:
        move_nose = prepare_nose()
    scene.world = bpy.data.worlds.new("Studio bounce")
    scene.world.color = (0.24, 0.23, 0.25)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -2.48
    if view in (
        "31",
        "r_hat",
        "r_rabbit",
        "r_rabbit_front",
        "r_paws",
        "r_ears",
        "buck",
        "table",
        "wide",
        "trim",
        "muzzle",
    ):
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = k.lin("#765e58")
        scene.view_settings.exposure = -1.28
        rv.house_bounce(scene.world)
        rv.stage_lights(view == "r_ears")
        return
    if view in ("30", "r_steps", "r_poster", "door"):
        scene.world.use_nodes = True
        rv.night(scene.world)
        scene.view_settings.exposure = -1.07
        rv.hill_light()
        return
    if view in ("28", "r_recorder", "r_notepad"):
        light_desk()
    else:
        rv.studio_light()
    if view in ("28", "r_notepad"):
        clerk = Clerk()
    if view == "28":
        write_keys()
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = 0.46
    if view == "27":
        key_machine()
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = 0.84


def prepare_nose():
    """Keep the hair, whisker roots and nasal folds attached to the moving face.
    Rest coordinates are read once. Only the small patch around the nose moves.
    """
    import numpy as np

    keys, coats = [], []
    for o in O["Low carriage"].children:
        if not o.name.startswith(
            (
                "Cheeks",
                "Groom Cheeks",
                "Philtrum",
                "Lip crease",
                "Vibrissae",
                "Pad fur",
                "Nostril",
                "Lower rim",
                "Upper rim",
            )
        ):
            continue
        data = o.data
        hair = o.type == "CURVES"
        coords = data.attributes["position"].data if hair else data.vertices
        field = "vector" if hair else "co"
        rest = np.empty((len(coords), 3), dtype="f")
        coords.foreach_get(field, rest.ravel())
        # locks() gives each strand in one hair object the same point count.
        size = len(coords) // len(data.curves) if hair else 1
        x, y, z = rest[::size].T
        falloff = (x / 20) ** 2 + ((y + 94) / 17) ** 2 + ((z - 116) / 12) ** 2
        weight = np.exp(-falloff)
        if o.name.startswith("Vibrissae"):
            # Carry the whiskers by their roots. A little more travel at the tip.
            weight = weight[:, None] * (1 + np.linspace(0, 0.57, size, dtype="f"))
            weight = weight.ravel()
        else:
            weight = np.repeat(weight, size)
        delta = weight[:, None] * np.array([0, -0.72, 2.78], dtype="f")
        if not hair:
            if not data.shape_keys:
                o.shape_key_add(name="Basis")
            key = data.shape_keys.key_blocks.get("Lift") or o.shape_key_add(name="Lift")
            key.slider_min = -1
            key.data.foreach_set("co", (rest + delta).ravel())
            keys.append(key)
        else:
            coats.append((data, rest, delta))

    def pose(t):
        for key in keys:
            key.value = t
        for data, rest, delta in coats:
            data.attributes["position"].data.foreach_set("vector", (rest + delta * t).ravel())
            data.update_tag()

    return pose


def action(view, f):
    if view in RABBIT_VIEWS:
        twitch = sum(
            exp(-(((f - a) / 1.12) ** 2)) - 0.29 * exp(-(((f - a - 1.7) / 1.25) ** 2)) for a in TWITCH
        )
        for s in (-1, 1):
            for name in ("Nostril ", "Lower rim ", "Upper rim "):
                O[name + str(s)].data.shape_keys.key_blocks["Open"].value = max(0, 0.14 + 0.84 * twitch)
        move_nose(twitch)
        ear = O["Listening 1"]
        turn = ease(f, EAR - 2, EAR + 3) - 0.11 * ease(f, EAR + 3, EAR + 7)
        ear.rotation_euler = (-0.23 - 0.186 * turn, 0.255 + 0.183 * turn, 0.48 + 1.43 * turn)
    if view in ("30", "r_poster") and "Broadside" in O:
        t = f if view == "30" else GRAND
        O["Broadside"].data.shape_keys.key_blocks["Lift"].value = (
            0.52 + 0.39 * sin(0.218 * t + 0.47) + 0.085 * sin(0.42 * t + 0.54)
        )
    if view == "28":
        clerk.paper(f)
    if view == "r_notepad":
        clerk.paper(CLEAR_PAGE)
        clerk.place(CLEAR_PAGE)


def render(opts):
    view = opts["shot"]
    length = LENGTH.get(view, 1)
    out = Path(opts["out"]).resolve()
    first, last = map(int, opts.get("frames", f"1:{length}").split(":"))
    frames = range(first, last + 1)
    if "picks" in opts:
        frames = (
            [1, CUES[view], length]
            if opts["picks"] == "cues"
            else list(map(int, opts["picks"].split(",")))
        )
    if not 1 <= min(frames) <= max(frames) <= length or (len(frames) > 1 and out.suffix == ".png"):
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
    # Resolve the sparse transmitted light between guard hairs in the backlit study.
    cy.use_adaptive_sampling = True
    if view == "r_ears":
        cy.denoising_input_passes = "RGB_ALBEDO"
    cy.adaptive_threshold = 0.05
    cy.adaptive_min_samples = min(8, cy.samples)
    cy.max_bounces = 6
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 4
    cy.transmission_bounces = 6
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
    setup(view, scene)
    bpy.context.view_layer.update()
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
        action(view, f)
        cam = camera(view, f)
        path.parent.mkdir(parents=True, exist_ok=True)
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        print("Rendered", path, round(time.monotonic() - start, 3), "s", flush=True)
        bpy.data.cameras.remove(cam.data, do_unlink=True)


def main():
    global O
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    O = bpy.data.objects
    with bpy.data.libraries.load(str(rv.LIB)) as (_, data):
        data.collections = GROUPS[opts["shot"]].split()
    for group in data.collections:
        bpy.context.scene.collection.children.link(group)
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
