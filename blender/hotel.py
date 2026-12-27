"""Render the hotel inserts from the library written by build_hotel.py.

Examples of arguments after -- (one shot per invocation)
    shot=13 frames=1:147 res=640x360 spp=16 device=cpu out=scratch/ht/motion
    shot=21 picks=1,15,42,72,152,212 out=assets/gen/blender/m3/hotel
    shot=38 picks=cues out=assets/gen/blender/m3/hotel
    shot=42 picks=cues out=assets/gen/blender/m3/hotel
    shot=h_woman out=assets/gen/blender/m3/hotel

All times are shot-local, one-based at 24 fps. Multiple frames resume by
skipping existing PNGs. A single requested frame always renders again.
"""

import json
import os
import sys
import time
import traceback
from math import atan2, cos, pi, sin
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]
import bpy
import gr_hotel as h
import gr_kit as g
import sr_kit as k
from gr_rivals import light
from mathutils import Euler
from mathutils import Vector as V

SHOTS = {s["id"]: s for s in json.loads((k.ROOT / "timing/map.json").read_text())["shots"]}
LENGTH = {n: SHOTS[n]["frames"] for n in ("13", "21", "37", "38", "39", "42", "43", "44") if n in SHOTS}  # 21 retired for 20a (decisions 56)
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
    if view in INSERTS:
        return insert_camera(view, f)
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
    if view in INSERTS:
        return insert_light(view)
    if view in ("13", "h_ledger"):
        p = V(h.TABLE)
        light(p + V((-312, 162, 265)), 5, "#ffda9f", 235, p, 128)
        light(p + V((211, -311, 650)), 15, "#ffefe1", 490, p, 208)
        light(p + V((583, 550, 436)), 12, "#bbccff", 500, p, 90)
    else:
        illuminate(view, scene)


def action(view, f):
    if view in INSERTS:
        return insert_action(view, f)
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
        p = V(
            (
                x,
                -71 - 28 * sin(pi * up) * ease(up, 0.17, 0.77) + 54 * thrust,
                63 + up * (55 + 77 * row - 63),
            )
        )
        o = O["Plug" + str(j)]
        o.location = p
        o.rotation_euler.x = angle
        tangent = V((0, -sin(angle), cos(angle)))
        a = V((x, -71, 9.6))
        b = p - 52.1 * tangent
        # Keep the first and last segments tangent at both ferrules.
        c = a + V((0, 0, (b.z - a.z) * 0.38))
        d = b - tangent * min(49, (b.z - a.z) * 0.55)
        for i, knot in enumerate(O["Line" + str(j)].data.splines[0].points):
            u = i / 40
            q = a * (1 - u) ** 3 + 3 * c * u * (1 - u) ** 2 + 3 * d * (1 - u) * u * u + b * u**3
            if i == 1:
                q.x, q.y = a.x, a.y
            if i == 39:
                q = b - tangent * (b - q).length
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
            loose = ease(t, 0.52, 1)
            # Draw the top sheet out first. Keep the tail on the same
            # incline until it is clear of the lip and the rest of the post.
            o.location = V(o["home"]) + V(
                ((n - 3) * 16 * loose, -(209 + n * 22) * t, 11 * t + 4 * n * loose)
            )
            o.rotation_euler = V(o["tilt"]) + V((0.19 * loose, 0, (n - 3) * 0.08 * loose))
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
        cam = aim(
            V(h.BOARD) + V((0, 0, 1272)), 2130 - 147 * t, (0.113 - 0.15 * t, -1, 0.056 - 0.05 * t), 43, 10
        )
        if view == "37":
            # Card 11b. Keep the original dolly and focus computed by aim().
            # Widen the field and place the brass corner left of the card.
            cam.data.lens = 30.5
            cam.data.shift_x = 288 / 1920
            cam.data.shift_y = -36 / 1920  # Keep the ceiling lamps above the top edge.
        return cam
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
    if view == "h_woman":
        # Stage the same seventh pose at the existing close-up mark.
        rig = next(o for o in O if o.type == "ARMATURE")
        rig.location.y = -11.01 - 6 * h.RUN_SPEED / 24


# The first section carries the clip. The rest feeds over the right bullnose.
# Integrate inextensible panels along the paper, then ease the crease over
# the last few millimetres of each panel. No previous-frame positions.
LAST_PAIR = 203
LIFT = 166
CLIP_RELEASE = 182


def profile(f):
    w = h.PANEL
    rotation = 0.53 * ease(f, LIFT, FELL) - 0.43 * ease(f, FELL, LAST_PAIR)
    x = h.HINGE - h.SCROLL_LEAD * cos(rotation)
    z = h.PAD_Z + h.SCROLL_LEAD * sin(rotation)
    out = []
    for i in range(h.STEPS + 1):
        t = i / h.STEPS
        out.append((x + h.SCROLL_LEAD * t * cos(rotation), z - h.SCROLL_LEAD * t * sin(rotation), -rotation))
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
    # The flat paper has a set across its width. Pull that curl out of
    # both sides of each rising fold, including the nose of the crease
    # where the tangent itself is horizontal.
    relief = [
        1 - ease(max(abs(t) for _, _, t in path[max(0, i - 4) : i + 5]), 0.48, 1.26)
        if h.STEPS - 4 <= i and x < 1190
        else 1
        for i, (x, _, _) in enumerate(path)
    ]
    coords = []
    for j in range(h.ACROSS + 1):
        v = j / h.ACROSS
        for i, (x, z, a) in enumerate(path):
            curl = (abs(v - 0.5) * 2) ** 9 * (1.62 + 0.88 * sin(i * 0.116 + v * 3))
            curl += 0.52 * sin(v * 10 + i * 0.083) + 0.12 * cos(23 * v - i * 0.27)
            curl += 8 * max(0, 1 - i / 4) ** 2
            # Flatten the clipped margin and let the bent sheet turn
            # continuously through the creases rather than jumping normals.
            curl *= relief[i] * max(ease(i, 30, 34), ease(v, 0.12, 0.24))
            if 0 < i < len(path) - 1:
                a = atan2(path[i + 1][1] - path[i - 1][1], path[i + 1][0] - path[i - 1][0])
            coords.extend((x - sin(a) * curl, h.EDGE + v * h.DEPTH, z + cos(a) * curl))
    o.data.vertices.foreach_set("co", coords)
    o.data.update()
    # Retain the spring wire after the card is out of the inner loop.
    pivot = V((h.HINGE, h.EDGE, h.PAD_Z))
    M = h.Matrix.Rotation(rotation, 3, "Y")
    clip = O["Wire clip"]
    clip.location = pivot + M @ V((-223, 0, 0))
    clip.rotation_euler.y = rotation
    release = ease(f, CLIP_RELEASE, FELL)
    t = min(1, max(0, (f - FELL) / (OUT - FELL)))
    card = O["Confirmation slip"]
    start = pivot + M @ V((-130, -21 - 32 * release, 3.18))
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
    # Six waves, two shelves to each depth of the cart. Packets travel
    # straight out before tipping. The lower packet in each pair settles
    # first, so the next one lands on it instead of falling through it.
    stacks = {}
    for o in MAIL_ITEMS:
        _, i, j, n = o.name.split()
        stacks.setdefault((int(i), int(j)), {})[int(n)] = o

    for i in range(h.COLS):
        for lane in range(3):
            bottom = 201.5
            for j in (2 * lane, 2 * lane + 1):
                stack = stacks[i, j]
                parcel = 0 in stack
                rank = 5 - j
                offset = 0.86 * (1 + sin(2.74 * i + lane * 1.6))
                launch = (POUR - 1) + 2.16 * rank + offset
                t = f - launch
                eject = ease(t, 0, 4.6)
                free = ease(t, 2.5, 5.1)
                # Vary the hang by column, but share the fall within a pair.
                start = POUR + 6.3 + (2 - lane) * 4.32 + offset
                duration = 6.1 + lane * 1.65 + 0.54 * sin(i + lane)
                progress = max(0, min(1, (f - start) / duration))
                drop = progress**1.68
                fan = sin(pi * progress)
                wave = sin(3.51 * i + 4.3 * j)
                target_y = -410 + (1 - lane) * 154
                for n, o in stack.items():
                    home = V(o["home"])
                    settled = bottom + (
                        43.6 if n == 0 else (87.3 if parcel else 0) + 1.45 + (n - 1) * 4.21
                    )
                    x = home.x + free * ((i - 2.5) * -5 + 2 * sin(i * 3 + n))
                    y = home.y + (target_y - home.y) * eject
                    z = home.z + 9 * eject
                    z += (settled - z) * drop + (n - 1 + 6 * (j % 2)) * fan * 20
                    o.location = (x, y, z)
                    tilt = V(o["tilt"]) * (1 - free)
                    turn = (1 if i % 2 else -1) * fan
                    o.rotation_euler = tilt + V(
                        (
                            (0.75 + 0.12 * wave) * turn,
                            0.33 * wave * fan,
                            0.024 * sin(n * 2 + i) * free,
                        )
                    )
                bottom += (87.3 if parcel else 0) + max(stack) * 4.21 + 0.5


def hall_camera(view, f):
    if view == "h_woman":
        return aim((-475, -11010, 775), 3010, (-0.35, -1, 0.076), 36, 8)
    if view == "h_corridor":
        return k.camera("Passage", (0.23, -19.8, 1.49), (0, -4.9, 1.32), 32, 11)
    # Let the runner pull away at 1.7 m/s. The door frames travel past
    # the lens at a steady speed. Finish the rise as the letters spill.
    rise = ease(f, 1, POUR + 7)
    eye = V((0.025, -21.42 + 2.5 * (f - 1) / 24, 1.09 + 0.61 * rise))
    target = V((0.11, 0.13, 0.48 + 0.7 * rise))
    return k.camera("Down the corridor", eye, target, 40, 11)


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


FEED, TEAR, CLOAKROOM = 58, 80, 89
ONE, HUNDRED, GOT, THROUGH, EARLIER = 98, 112, 123, 133, 161
CLOCKED, STAMP_READ = 38, 48
LIGHT_CHANGE, GLOW, SQUARE, CARD_HOLD = 50, 76, 102, 112
CUES.update({"42": THROUGH, "43": CLOCKED, "44": GLOW})
INSERT_CUES = {
    "42": [FEED, TEAR, CLOAKROOM, ONE, HUNDRED, GOT, THROUGH, EARLIER],
    "43": [CLOCKED, STAMP_READ],
    "44": [LIGHT_CHANGE, GLOW, CARD_HOLD],
}
INSERTS = {
    "42": "Till Tickets",
    "43": "Recorder",
    "44": "Study Ultraviolet",
    "h_register": "Till",
    "h_receipt": "Till",
    "h_tickets": "Tickets",
    "h_punch": "Tickets",
    "h_clock": "Recorder",
    "h_timecard": "Recorder",
    "h_blacklight": "Study Ultraviolet",
}
GROUPS.update(INSERTS)


def at_bar(view, f):
    return view in ("h_register", "h_receipt") or (view == "42" and f < CLOAKROOM)


def insert_camera(view, f):
    if at_bar(view, f):
        bpy.context.scene.render.use_motion_blur = False
        p = V(h.TILL)
        if view == "h_register":
            return aim(p + V((22, 0, 204)), 1178, (0.46, -1, 0.42), 56, 13)
        if view == "h_receipt":
            return aim(p + V((-157, -45, 380)), 339, (-0.66, -1, 0.32), 58, 18)
        t = ease(f, 9, 72)
        return aim(
            p + V((25 - 181 * t, 8 - 58 * t, 207 + 171 * t)),
            1142 * 0.38**t,
            (0.39 - 0.85 * t, -1, 0.43 + 0.04 * t),
            56,
            16,
        )
    if "Ultraviolet" in INSERTS[view]:
        return lamp_camera(view, f)
    if view in ("h_clock", "43", "h_timecard"):
        return clock_camera(view, f)
    return ticket_camera(view, f)


def insert_light(view):
    if "Ultraviolet" in INSERTS[view]:
        p = V(h.TABLE)
        light(p + V((-312, 162, 265)), 5, "#ffda9f", 235, p, 128).name = "Lamplight"
        light(p + V((60, -257, 625)), 12, "#ffe2c4", 487, p, 243).name = "Warm reflection"
        light(p + V((633, 526, 710)), 12, "#a7b3ff", 420, p, 137)
        light(p + V((-564, -301, 483)), 5, "#bebaff", 460, p, 230)
        light(p + V((0, 135, 116)), 0, "#7441ff", 289, p + V((0, -20, 0)), 37).name = "Blacklight"
        light(p + V((131, -254, 430)), 0, "#a465ff", 410, p, 96).name = "Violet bounce"
    if "Recorder" in INSERTS[view]:
        p = V(h.STAFF)
        light(p + V((-558, -701, 367)), 26, "#ffdaaf", 379, p, 578)
        light(p + V((453, -647, 715)), 22, "#ffd9bf", 520, p, 184)
        light(p + V((561, -364, -120)), 8, "#c5caff", 128, p, 470)
        light(p + V((-144, -643, -287)), 7, "#ffeddf", 396, p + V((0, -112, -75)), 155)
    if "Tickets" in INSERTS[view]:
        p = V(h.COATS)
        light(p + V((141, 31, 684)), 17, "#ffe1be", 503, p, 287)
        light(p + V((-461, 155, 477)), 11, "#afc1ff", 251, p, 363)
        light(p + V((-73, -583, 316)), 12, "#ffedd6", 620, p, 311)
        light(p + V((1945, 128, 981)), 93, "#ffdebe", 3720, p + V((1883, 21, 0)), 374)
        q = p + V((h.LAST_CHECK, 0, 0))
        light(q + V((-180, -311, 491)), 5, "#ffe3ce", 353, q, 173)
        light(q + V((290, 377, 522)), 6, "#c1cdff", 395, q, 285)
    if "Till" in INSERTS[view]:
        p = V(h.TILL)
        light(p + V((-503, -491, 1023)), 32, "#ffe0b6", 594, p + V((0, 0, 294)), 277)
        light(p + V((572, -450, 642)), 22, "#ffebd4", 212, p + V((0, 0, 255)), 715)
        light(p + V((-513, 421, 675)), 34, "#c5ceff", 144, p + V((0, 0, 326)), 623)
        light(p + V((321, 668, 915)), 41, "#ffb263", 668, p + V((0, 672, 0)), 211)
        light(p + V((0, -964, 243)), 14, "#f9d3c6", 717, p, 135)


def insert_action(view, f):
    if "Tickets" in INSERTS[view]:
        curl = O["Continuous cloak checks"].data.shape_keys.key_blocks["Lifting corner"]
        curl.value = ease(f, THROUGH, EARLIER)
    if "Till" in INSERTS[view]:
        receipt({"h_register": 1, "h_receipt": TEAR}.get(view, min(f, CLOAKROOM - 1)))
    elif "Recorder" in INSERTS[view]:
        clock_in(f if view == "43" else (STAMP_READ if view == "h_timecard" else 1))
    elif "Ultraviolet" in INSERTS[view]:
        reveal(GLOW if view == "h_blacklight" else f)


def receipt(f):
    """Arc length advances under a serrated edge. A tear runs from right to left."""
    m = O["Torn receipt"].data
    n, rows = h.SLIP_W, h.SLIP_H
    length = 7 + 235 * ease(f, FEED - 1, TEAR - 2)
    # Keep the serrations within the last few millimetres of stock.
    # At the start, a fixed UV exponent would double the paper back
    # through itself behind every tooth.
    edge_power = min(50, length / 4.84)
    t = max(0, f - TEAR)
    co = []
    for j in range(rows + 1):
        v = j / rows
        d = v * length
        theta = d / 80
        y = 25 - 80 * (1 - cos(theta))
        z = 339 + 80 * sin(theta)
        for i in range(n + 1):
            u = i / n
            # The right corner starts to lift two frames before the last
            # tooth lets go. Clear the steel rollers before pulling forward.
            phase = f - TEAR + 1.9 * u
            # Local flex stays at the blade. Most of the sheet inclines
            # as a unit, with the leading edge following the right hand side.
            flex = (1 - v) ** 6
            pull = ease(f + 0.72 * u, TEAR - 2.8, TEAR)
            lift = (1 - flex) * pull + flex * ease(phase, -1, -0.32)
            tear = (1 - flex) * pull + flex * ease(phase, -0.6, 0)
            saw = (i % 2 * 1.52 + 0.33 * sin(i * 8.2)) * ((1 - v) ** edge_power * tear - v**edge_power)
            ripple = 2.5 * sin(u * 4.3 + v * 3.9) * v
            co.extend(
                (
                    -155 + 80 * (u - 0.5) - t * 1.9 + v * tear * 4,
                    y - ripple - saw * sin(theta) - tear * (15 + 14 * u) - t * (12 + v * 3),
                    z + saw * cos(theta) + lift * (17 + 14 * u) + t * (3 + v * 5) - 2.23 * t * t,
                )
            )
    m.vertices.foreach_set("co", co)
    # Only reveal the ink that has passed the nip. The leading edge keeps its UV.
    uv = m.uv_layers.active.data
    for loop in m.loops:
        v = loop.vertex_index // (n + 1) / rows
        uv[loop.index].uv.y = 1 - (1 - v) * length / 242
    m.update()


def ticket_camera(view, f):
    p = V(h.COATS)
    if view == "h_tickets":
        return aim(p + V((10, 18, 60)), 537, (0.51, -1, 0.75), 55, 14)
    if view == "h_punch":
        return aim(p + V((h.LAST_CHECK, 0, 2)), 101, (0.018, -0.34, 1), 63, 18)
    # Count from 095. Ease into the last two numbers on "got", then
    # brake to centre the punch on "through". Integrating the deceleration
    # keeps the move continuous when rendering individual frames.
    approach = 1 - ease(f, CLOAKROOM, ONE)
    brake = (THROUGH - GOT) / 2
    remaining = max(0, THROUGH - f)
    if remaining < brake:
        remaining = brake / 2 + remaining**2 / (2 * brake)
    u = 1 - (remaining - brake / 2) / (THROUGH - ONE - brake / 2)
    travel = 0.4 * u + 0.6 * max(0, u) ** 4.5
    left = 4 * h.TICKET_PITCH * (1 - travel)
    follow = ease(f, ONE, THROUGH)
    hold = max(0, f - THROUGH) / (LENGTH["42"] - THROUGH)
    target = p + V(
        (
            h.LAST_CHECK - left - 78 * approach + 1.5 * hold,
            9 * approach - 3 + 3 * follow + hold,
            2 + 69 * approach,
        )
    )
    width = (147 - 33 * ease(f, ONE, GOT) - 13 * hold) * 2.56**approach
    d = V((0.52, -1, 0.78)).lerp(V((-0.12, -0.81, 1)), 1 - approach)
    d = d.lerp(V((0.012 + 0.021 * hold, -0.42 + 0.12 * hold, 1)), follow)
    return aim(target, width, d, 55, 18)


def clock_in(f):
    frame = f - CLOCKED
    hold = ease(frame, -5, 0) - ease(f, CLOCKED + 1, STAMP_READ - 1)
    press = ease(frame, -1, 0) - ease(frame, 1, 2)
    rebound = {0: -3.6, 1: 2.1, 2: -1.3, 3: 0.52, 4: -0.17}.get(frame, 0)
    cabinet = O["Time recorder"]
    cabinet.location.z = rebound
    cabinet.rotation_euler.y = rebound * 0.0016
    crosshead = O["Reciprocating head"]
    crosshead.location.z = -29 - 81.5 * hold
    crosshead.location.y = 0
    O["Ribbon"].location.y = -169 + 2.94 * press
    for s in h.S:
        O["Return spring " + str(s)].scale.z = (99 - 81.5 * hold) / 108
    # Change impressions under the ribbon when the cam is at full travel.
    card = O["Clock card"].data
    card.polygons.foreach_set("material_index", [int(f >= CLOCKED)] * len(card.polygons))
    card.update()


def clock_camera(view, f):
    p = V(h.STAFF)
    if view == "h_clock":
        return aim(p + V((128, -128, -4)), 1248, (-0.33, -1, 0.09), 52, 15)
    if view == "h_timecard":
        return aim(p + V((0, -164, -99)), 173, (-0.055, -1, 0.069), 66, 19)
    t = ease(f, 1, 36)
    u = ease(f, CLOCKED + 2, STAMP_READ + 3)
    target = V((117, -143, 5)).lerp(V((0, -164, -85)), t) + V((0, 0, -14 * u))
    width = 1228 * 0.214**t - 79 * u
    return aim(p + target, width, (-0.24 + 0.3 * t, -1, 0.055), 54, 16)


def reveal(f):
    # One switch event. Only the fluorescence builds over the following beat.
    uv = f >= LIGHT_CHANGE
    O["Lamplight"].data.energy = 0 if uv else 6
    O["Warm reflection"].data.energy = 0 if uv else 14
    O["Blacklight"].data.energy = 1.65 if uv else 0
    O["Violet bounce"].data.energy = 5.2 if uv else 0
    for key, value in (
        ("Silk", 0 if uv else 3.2),
        ("Violet tube", 9 if uv else 0),
        ("White card", 1 if uv else 0),
    ):
        nodes = O[key].active_material.node_tree.nodes
        nodes["Principled BSDF"].inputs["Emission Strength"].default_value = value
    nodes = O["White card"].active_material.node_tree.nodes
    nodes["Ink response"].inputs[1].default_value = 8.5 * ease(f, LIGHT_CHANGE, GLOW)


def lamp_camera(view, f):
    p = V(h.TABLE)
    if view == "h_blacklight":
        return aim(p + V((0, 71, 61)), 649, (-0.095, -1, 0.872), 56, 16)
    t = ease(f, -10, LIGHT_CHANGE)
    a = V((-96, 101, 129)).lerp(V((-54, 80, 104)), t)
    d = V((0.17, -1, 0.86 + 0.16 * t))
    if f <= LIGHT_CHANGE:
        return aim(p + a, 1067 - 192 * t, d, 54, 16)

    # Settle onto the printed face. Interpolate pitch and roll explicitly
    # because a look-at loses its up direction directly over the card.
    card = O["White card"].matrix_world
    start = (-d).to_track_quat("-Z", "Y").to_euler()
    end = card.to_euler()
    # Finish levelling before the last ten frames of the push.
    turn = ease(f, LIGHT_CHANGE, SQUARE)
    rotation = Euler(tuple(x + (y - x) * turn for x, y in zip(start, end)))
    progress = min(1, (f - LIGHT_CHANGE) / (CARD_HOLD - LIGHT_CHANGE))
    push = 1 - (1 - progress) ** 3 * (1 + 3 * progress)
    centre = card @ V((0, 0, 4.44))
    target = ((p + a) * 0.001).lerp(centre, 1 - (1 - push) ** 1.66)
    width = 0.875 * (0.300 / 0.875) ** push

    # The stock curls at the corners. Reduce perspective continuously by
    # backing off and narrowing the film gate together before the parallel
    # projection takes over. The 300 mm field preserves the old end size.
    gate = 36 * (1 - 31 / 32 * ease(f, GLOW, SQUARE))
    eye = target + rotation.to_matrix().col[2] * (width * 54 / gate)
    cam = k.camera("Hotel", eye, target, 54, 16)
    cam.rotation_euler = rotation
    cam.data.sensor_width = gate
    if f >= SQUARE:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = width
        cam.data.dof.use_dof = False
    return cam


def render(opts):
    view = opts["shot"]
    length = LENGTH.get(view, 1)
    out = Path(opts["out"]).resolve()
    first, last = map(int, opts.get("frames", f"1:{length}").split(":"))
    frames = range(first, last + 1)
    if "picks" in opts:
        frames = (
            [1, *INSERT_CUES.get(view, [CUES[view]]), length]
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
