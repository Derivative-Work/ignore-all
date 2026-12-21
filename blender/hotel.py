"""Render the hotel inserts from the library written by build_hotel.py.

Examples of arguments after -- (one shot per invocation)
    shot=13 frames=1:147 res=640x360 spp=16 device=cpu out=scratch/ht/motion
    shot=21 picks=1,15,42,72,152,212 out=assets/gen/blender/m3/hotel
    shot=38 picks=cues out=assets/gen/blender/m3/hotel
    shot=h_woman out=assets/gen/blender/m3/hotel

All times are shot-local, one-based at 24 fps. Multiple frames resume by
skipping existing PNGs. A single requested frame always renders again.
"""

import os
import sys
import time
import traceback
from math import cos, pi, sin
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]
import bpy
import gr_hotel as h
import gr_kit as g
import sr_kit as k
from gr_rivals import light
from mathutils import Vector as V

LENGTH = {"13": 147, "21": 212, "37": 84, "38": 205, "39": 88}
BOOKED, SOLID, TURN, AGENTS = 20, 32, 74, 89
MAIL, BANK, CHAT, TAB = 9, 38, 67, 102
BANK_CUT, CHAT_CUT, TAB_CUT = 30, 54, 91
BOARD, ACT = 8, 51
CONFIRM, READ, TIDY, RULE, FELL, OUT = 50, 67, 121, 173, 186, 192
POUR, EMPTY = 47, 68
CUES = {"13": AGENTS, "21": TAB, "37": ACT, "38": OUT, "39": EMPTY}
GROUPS = {"13": "Study Ledger", "h_ledger": "Study Ledger"}
O = bpy.data.objects


def ease(f, a, b):
    t = min(1, max(0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def aim(p, width, d, lens=58, stop=12):
    q = V(p) * 0.001
    return k.camera("Hotel", q + V(d).normalized() * width * lens / 36000, q, lens, stop)


def camera(view, f):
    if view in ("13", "h_ledger"):
        close = view == "h_ledger"
        t = ease(f, -14, TURN)
        u = ease(f, TURN - 14, AGENTS)
        v = ease(f, AGENTS, 170)
        y = 0 if close else 60 - 112 * t + 54 * u - 53 * v
        return aim(
            V(h.TABLE) + V((0, y, 29)),
            571 if close else 437 + 115 * u - 101 * v,
            (0.031, -0.53 if close else -0.39, 1),
            56,
            17,
        )
    return detail(view, f)


def setup(view, scene):
    scene.world = bpy.data.worlds.new("Midnight")
    scene.world.color = (0.152, 0.126, 0.164)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -2.12
    if view in ("13", "h_ledger"):
        p = V(h.TABLE)
        light(p + V((-312, 162, 265)), 5, "#ffda9f", 235, p, 128)
        light(p + V((211, -311, 650)), 15, "#ffefe1", 490, p, 208)
        light(p + V((583, 550, 436)), 12, "#bbccff", 500, p, 90)
    else:
        illuminate(view, scene)


def action(view, f):
    if view == "13":
        h.turn(ease(f, TURN, AGENTS))
    elif view != "h_ledger":
        animate(view, f)


BEATS = ["h_slots", "h_teller", "h_switchboard", "h_spike"]
GROUPS.update({"h_teller": "Teller", "h_switchboard": "Patch", "h_spike": "Spike", "h_slots": "Slots"})
GROUPS["21"] = "Slots Teller Patch Spike"


def beat(f):
    return BEATS[sum(f >= c for c in (BANK_CUT, CHAT_CUT, TAB_CUT))]


def detail(view, f):
    shot = beat(f) if view == "21" else view
    if shot == "h_teller":
        t = ease(f, BANK_CUT, CHAT_CUT)
        return aim(
            V(h.TELLER) + V((0, -92 - 63 * t, 134 - 63 * t)),
            1200 - 236 * t,
            (-0.19, -1, 0.62 + t * 0.15),
            48,
            13,
        )
    if shot == "h_switchboard":
        return aim(V(h.PATCH) + V((0, -42, 146)), 657 if view == "21" else 892, (0.155, -1, 0.39), 53, 15)
    if shot == "h_spike":
        t = ease(f, 76, 230)
        return aim(
            V(h.BAR) + V((0, 0, 48 + 224 * t if view == "21" else 161)),
            362 if view == "21" else 682,
            (0.21 - t * 0.41, -1, 0.33 + t * 0.13),
            62,
            15,
        )
    return hotel_camera(shot, f)


def illuminate(view, scene):
    for name, origin, energy in zip(BEATS[1:], (h.TELLER, h.PATCH, h.BAR), (0.78, 0.71, 0.46)):
        if view == name or view == "21":
            p = V(origin)
            light(p + V((-465, -366, 843)), 53 * energy, "#ffdeaf", 469, p, 182)
            light(p + V((477, -566, 480)), 32 * energy, "#e2e6ff", 185, p, 570)
            light(p + V((266, 488, 656)), 64 * energy, "#ffd597", 644, p, 106)
    if view not in BEATS[1:]:
        hotel_lights(view, scene)


def animate(view, f):
    shot = beat(f) if view == "21" else view
    if view == "21":
        # Evaluate all four beats even across a jump or a backwards seek.
        if "Mail 2 2 1" in O:
            hotel_action("h_slots", min(f, BANK_CUT - 1))
        if "Pay out" in O:
            O["Pay out"].location.y = 267 - 366 * ease(f, BANK_CUT + 1, BANK + 9)
        if "Plug0" in O:
            connect(f)
        return
    if shot == "h_teller":
        O["Pay out"].location.y = -99
    elif shot == "h_switchboard":
        connect(81)
    elif shot != "h_spike":
        hotel_action(shot, f)


JACKS = (62, CHAT, 73, 80, 87)


def connect(f):
    for j, (x, row) in enumerate(h.CIRCUITS):
        t = f - JACKS[j]
        up = ease(t, -9, -2)
        swing = ease(t, -8, -2)
        thrust = ease(t, -3, 0)
        angle = -pi / 2 * swing
        p = V((x, -71 - 50 * sin(pi * up) + 54 * thrust, 57 + up * (55 + 77 * row - 57)))
        o = O["Plug" + str(j)]
        o.location = p
        o.rotation_euler.x = angle
        tangent = V((0, -sin(angle), cos(angle)))
        a = V((x, -71, 7))
        b = p - 51 * tangent
        c = a + V(((8 + 4 * j) * up, -66 * up, (b.z - a.z) * 0.54))
        d = b - tangent * (89 * up) - V((0, 0, 24 * up))
        for i, knot in enumerate(O["Line" + str(j)].data.splines[0].points):
            u = i / 40
            q = a * (1 - u) ** 3 + 3 * c * u * (1 - u) ** 2 + 3 * d * (1 - u) * u * u + b * u**3
            knot.co = (*q, 1)
        O["Counterweight" + str(j)].location.z = -384 + (b - a).length * 0.5
        bs = bpy.data.materials["Signal" + str(j)].node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Strength"].default_value = 14 * ease(t, -1, 0)


def hotel_camera(view, f):
    if view == "h_slots":
        t = ease(f, 1, BANK_CUT)
        return aim(
            V(h.SLOTS) + V((-118, -13 - 153 * t, 1490 - 38 * t)),
            899 - 152 * t,
            (0.28, -1, 0.24 + 0.08 * t),
            49,
            14,
        )
    return lobby_camera(view, f)


def hotel_lights(view, scene):
    if view in ("h_slots", "21"):
        p = V(h.SLOTS) + V((-120, 0, 1520))
        light(p + V((-493, -768, 350)), 52, "#ffcf98", 522, p, 280)
        light(p + V((934, -1096, 90)), 49, "#c8d4ff", 507, p, 864)
    else:
        lobby_lights(view, scene)


def hotel_action(view, f):
    if view == "h_slots":
        for n in range(1, 6):
            o = O[f"Mail 2 2 {n}"]
            a = MAIL + (5 - n) * 3
            t = ease(f, a - 6, a + 8)
            o.location = V(o["home"]) + V(
                ((n - 3) * 16 * t, -(173 + n * 22) * t, 34 * t - 1.9 * max(0, f - a - 6) ** 2)
            )
            o.rotation_euler = V(o["tilt"]) + V((0.4 * t, 0, (n - 3) * 0.13 * t))
    else:
        lobby_action(view, f)


FRONT = "Lobby Desk Keys Slots Scroll"
HALL = "Lobby Hall Desk Keys Slots Cart"
GROUPS.update(
    {
        "37": "Lobby Board",
        "h_board": "Lobby Board",
        "38": FRONT,
        "h_desk": FRONT,
        "h_scroll": "Desk Scroll",
        "h_card": "Desk Scroll",
        "39": HALL + " Runner",
        "h_cart": "Cart Slots Lobby",
        "h_corridor": HALL,
        "h_woman": HALL + " Runner",
    }
)


def lobby_camera(view, f):
    if view in ("37", "h_board"):
        t = ease(f, -20, 114) if view == "37" else 0.53
        return aim(
            V(h.BOARD) + V((0, 0, 1272)), 2130 - 147 * t, (0.113 - 0.15 * t, -1, 0.056 - 0.05 * t), 43, 10
        )
    if view == "h_cart":
        return aim(V(h.CART) + V((0, 0, 393)), 2410, (-0.31, -1, 0.261), 48, 11)
    if view in ("39", "h_corridor", "h_woman"):
        return hall_camera(view, f)
    return desk_camera(view, f)


def lobby_lights(view, scene):
    scene.view_settings.exposure = -2.28
    scene.world.color = (0.069, 0.051, 0.099)
    if view in ("37", "h_board"):
        p = V(h.BOARD) + V((0, 0, 1335))
        light(p + V((-931, -1311, 840)), 149, "#ffdfb5", 860, p, 490)
        light(p + V((1092, -990, 584)), 108, "#fff1dc", 560, p, 1060)
        light(p + V((431, 240, 1325)), 112, "#ffb464", 1266, p, 143)
    if view in ("38", "h_scroll", "h_card", "h_desk"):
        desk_lights()
        if view in ("h_scroll", "h_card"):
            return
    if view == "h_cart":
        light((-260, -1330, 1760), 175, "#ffe2ba", 1270, (1060, 850, 730), 775)
    night = 0.41 if view in ("38", "h_desk") else 1
    for x in (-3150, 3150):
        light((x, 1550, 2040), 34, "#ffb569", 244)
    light((601, -402, 2860), 261 * night, "#ffdaab", 1337, (1040, 1490, 1190), 571)
    light((-1490, -1016, 2570), 159 * night, "#ffcb94", 1071, (-1400, 1390, 1470), 435)
    light((3670, -2171, 2284), 206 * night, "#aabbff", 1530, (0, 0, 800), 460)
    light((-3380, -3825, 2060), 42, "#ffc585", 410)
    if view in ("39", "h_corridor", "h_woman"):
        hall_lights(view)


def lobby_action(view, f):
    if view in ("38", "h_scroll", "h_card", "h_desk"):
        memory(f if view == "38" else {"h_scroll": 89, "h_card": 199, "h_desk": 1}[view])
    if view == "39":
        cascade(f)


# The first section carries the clip. The rest feeds over the right bullnose.
# Integrate inextensible panels along the paper, then ease the crease over
# the last few millimetres of each panel. No previous-frame positions.
LAST_PAIR = 203
LIFT = 166
CLIP_RELEASE = 182


def profile(f):
    w = h.PANEL
    rotation = 0.53 * ease(f, LIFT, FELL) - 0.43 * ease(f, FELL, LAST_PAIR)
    x = h.HINGE - h.LEAD * cos(rotation)
    z = h.PAD_Z + h.LEAD * sin(rotation)
    out = []
    for i in range(h.STEPS + 1):
        t = i / h.STEPS
        out.append((x + h.LEAD * t * cos(rotation), z - h.LEAD * t * sin(rotation), -rotation))
    x, z = h.HINGE, h.PAD_Z
    for i in range(h.PAIRS):
        start = TIDY + i * (LAST_PAIR - TIDY - 12) / (h.PAIRS - 1)
        a = (1.492 + 0.018 * sin(i * 13)) * ease(f, start, start + 12)
        for direction in (1, -1):
            for n in range(1, h.STEPS + 1):
                theta = a * direction
                if x > 1230:
                    theta = -min(pi / 2, (x - 1230) / 27)
                # A rounded let-down over the edge of the desk.
                if z < h.PAD_Z - 27:
                    theta = -pi / 2 - 0.07 * sin(z * 0.021)
                x += w / h.STEPS * cos(theta)
                z += w / h.STEPS * sin(theta)
                out.append((x, z, theta))
    for _ in range(2):
        out = (
            out[:1]
            + [
                tuple(0.18 * a + 0.64 * b + 0.18 * c for a, b, c in zip(*out[j - 1 : j + 2]))
                for j in range(1, len(out) - 1)
            ]
            + out[-1:]
        )
    return out, rotation


def memory(f):
    path, rotation = profile(f)
    o = O["Continuous roll"]
    coords = []
    for j in range(h.ACROSS + 1):
        v = j / h.ACROSS
        for i, (x, z, a) in enumerate(path):
            curl = (abs(v - 0.5) * 2) ** 9 * (1.62 + 0.88 * sin(i * 0.116 + v * 3))
            curl += 0.52 * sin(v * 10 + i * 0.083) + 0.12 * cos(23 * v - i * 0.27)
            curl += 8 * max(0, 1 - i / 4) ** 2
            coords.extend((x - sin(a) * curl, h.EDGE + v * h.DEPTH, z + cos(a) * curl))
    o.data.vertices.foreach_set("co", coords)
    o.data.update()
    # Retain the spring wire after the card is out of the inner loop.
    pivot = V((h.HINGE, h.EDGE, h.PAD_Z))
    M = h.Matrix.Rotation(rotation, 3, "Y")
    clip = O["Wire clip"]
    clip.location = pivot + M @ V((-223, 0, 1))
    clip.rotation_euler.y = rotation
    release = ease(f, CLIP_RELEASE, FELL)
    t = min(1, max(0, (f - FELL) / (OUT - FELL)))
    card = O["Confirmation slip"]
    start = pivot + M @ V((-130, -21 - 32 * release, 4.3))
    landed = V((-312, -218, 5.1))
    card.location = start.lerp(landed, t)
    card.location.z = start.z + (landed.z - start.z) * t**1.57
    card.rotation_euler = (
        0.31 * sin(pi * t),
        rotation * (1 - t) - 0.16 * sin(t * pi),
        -0.15 * t - 0.04 * release,
    )


def desk_camera(view, f):
    p = V(h.DESK)
    if view == "h_desk":
        return aim(p + V((447, 160, 232)), 3914, (0.23, -1, 0.38), 46, 13)
    if view == "h_scroll":
        return aim(p + V((-233, -67, 24)), 548, (0.073, -0.68, 1), 53, 18)
    if view == "h_card":
        return aim(p + V((-304, -212, 5)), 372, (-0.1, -0.66, 1), 65, 17)
    # A long dolly in, hovering briefly over the attached card. Rise to
    # include the feed as it folds and chase the card to the desk.
    t = ease(f, 9, READ)
    u = ease(f, 102, 142)
    v = ease(f, 159, FELL)
    drop = ease(f, FELL - 2, OUT + 2)
    target = V((424, 101, 211)).lerp(V((-283, -59, 10)), t)
    target += V((238, 84, 58)) * u + V((-165, -95, 0)) * v + V((-47, -114, -59)) * drop
    width = 3820 * (0.111**t) + 564 * u - 425 * v - 56 * drop
    d = V((0.32, -1, 0.415)).lerp(V((0.04, -0.55, 1)), t)
    d += V((-0.53, -0.55, 0)) * u + V((0.23, 0.32, 0)) * v
    return aim(p + target, width, d, 47 + 10 * t, 16)


def desk_lights():
    p = V(h.DESK)
    light(p + V((-633, 202, 246)), 6, "#ffd08c", 135)
    light(p + V((-546, -310, 895)), 32, "#ffdeb5", 621, p + V((-274, 0, 15)), 235)
    light(p + V((671, -630, 1022)), 36, "#ccd5ff", 493, p, 628)
    light(p + V((1204, 266, 721)), 38, "#ffc082", 565, p + V((1042, 0, 0)), 315)


def cascade(f):
    # Top row leads. The letters clear the face before they can tumble.
    # Six overlapping waves empty the last pigeonhole by EMPTY.
    for o in MAIL_ITEMS:
        _, col, row, layer = o.name.split()
        i, j, n = int(col), int(row), int(layer)
        phase = (h.ROWS - 1 - j) * 2.24 + (5 - n) * 0.49 + 1.14 * (1 + sin(i * 6.94 + j + n * 0.59))
        t = f - POUR - phase
        exit_slot = ease(t, 0, 4.6)
        home = V(o["home"])
        progress = max(0, min(1, (t - 2.91) / (7.15 + j * 0.94 + 0.93 * sin(i * 4 + n * 1.14))))
        drop = progress**1.63
        fall = ease(progress, 0, 1)
        seed = 11 * i + 63 * j + 15 * n
        p = home + V((0, -249 * exit_slot, 14 * exit_slot))
        p.x += fall * (98 * sin(seed) - p.x * 0.128)
        p.y += fall * (-410 + 109 * sin(seed * 0.91) - p.y)
        p.z += drop * (314 + (5 - j) * 54 + n * 14 + 32 * cos(seed) - p.z)
        o.location = p
        angle = 1 if i % 2 else -1
        o.rotation_euler = V(o["tilt"]) + V(
            (
                sin(pi * progress) * 1.3 + 0.21 * fall,
                angle * fall * pi + 0.98 * sin(pi * progress) * cos(seed),
                1.04 * fall * cos(seed) + 0.22 * sin(pi * progress),
            )
        )


def hall_camera(view, f):
    if view == "h_woman":
        return aim((-475, -11010, 775), 3010, (-0.35, -1, 0.076), 36, 8)
    if view == "h_corridor":
        return k.camera("Passage", (0.23, -19.8, 1.49), (0, -4.9, 1.32), 32, 11)
    t = ease(f, 3, 82)
    eye = V((-0.19, -31.69 + 2.7 * t, 1.54 + 0.32 * t))
    target = V((0.085 + 0.21 * t, 0.13, 1.37 - 0.12 * t))
    return k.camera("Down the corridor", eye, target, 66 + 27 * t, 11)


MAIL_ITEMS = []


def hall_lights(view):
    global MAIL_ITEMS
    MAIL_ITEMS = [o for o in O if o.name.startswith("Mail ")]
    for i in range(h.BAYS):
        y = h.HALL_END - (i + 0.5) * h.BAY
        if i in (0, 3, 6):
            light((0, y, 3180), 52, "#ffdbad", 661, (0, y, 0))
        for s in h.S:
            if h.lit(i, s):
                light((s * 1460, y + s * 856, 2080), 20, "#ffbc7a", 270)
    light((0, -5190, 2584), 132, "#bdcaff", 1485, (-445, -10531, 1121), 1946)
    light((1264, -172, 2161), 137, "#ffddad", 954, (1040, 1460, 1148), 1209)
    light((700, -927, 1130), 89, "#c1cdff", 1176, (1040, 1031, 429), 356)
    light((-1472, -3394, 2433), 149, "#eeac78", 823, (-91, -7777, 1028), 806)
    if view == "h_woman":
        light((-1571, -12400, 2216), 136, "#ffdeb8", 1040, (-520, -11170, 1191), 771)
        light((1147, -9380, 2477), 203, "#ffe9cf", 1170, (-415, -11170, 975), 443)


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
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.05
    cy.adaptive_min_samples = min(4 if cy.samples <= 16 else 8, cy.samples)
    cy.max_bounces = 4
    cy.diffuse_bounces = 1
    cy.glossy_bounces = 3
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
        scene.frame_set(7 if view == "h_woman" else f)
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
    with bpy.data.libraries.load(str(h.LIB.with_name(opts.get("lib", h.LIB.name)))) as (_, data):
        data.collections = GROUPS[opts["shot"]].split()
    for group in data.collections:
        bpy.context.scene.collection.children.link(group)
    render(opts)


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
