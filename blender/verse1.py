"""Stage inserts. shot=9a frames=1:256 res=640x360 spp=16 device=cpu out=scratch/verse1"""

import sys, os, time, traceback
from pathlib import Path
from math import sin, cos, pi, sqrt, exp
from mathutils import Vector as V, Matrix as M, Euler
import bpy

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", ".")]
import gr_kit as g
import sr_kit as k
import gr_puppet as p
from gr_pen import WORDS, DIPS, THIRD_END, LAST, WORD_END, STOP

LENGTH = {"8": 177, "9": 173, "9a": 256, "10": 123, "11": 70, "12": 115, "52": 62}
LIFT, TURN, LISTEN = 40, 72, 83
PLEASE, BOWL, BACK = 115, THIRD_END + 1, WORD_END
DROP, SLIDE, RELEASE, KNEES, FOLD, BOW, REST = 3, 30, 39, 47, 60, 70, 90
STRIKES = (12, 24, 36)
NAILS, FREE, CREAK, OPEN = 19, 45, 52, 75
MOTES = 29
ROLL, EDGE, TIP, CUT = 6, 29, 38, 41
CUES = {"8": 89, "9": LISTEN, "9a": PLEASE, "10": KNEES, "11": STRIKES[-1], "12": CREAK, "52": CUT}
# Workshop coordinates for the sideshow. In the club the boards lie at z=.45 m.
ORIGIN = V((0.32, 3.51, 1.189))
TRAP = V((-1.53, 3.43, 0.45))
# The carved blank (85 workshop units) is one sixth of a small adult.
UNIT = 0.00111
FLOOR_DROP = 0.739 / UNIT
OBJ = bpy.data.objects
I = M.Identity(3)
Z = V((0, 0, 1))


def ease(f, a, b):
    t = min(1, max(0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def rot(x=0, y=0, z=0):
    return Euler((x, y, z)).to_matrix()


def axis(d):
    z = d.normalized()
    y = z.cross(V((1, 0, 0))).normalized()
    return M((y.cross(z), y, z)).transposed()


def place(o, pos, r=I):
    o.location = pos
    o.rotation_euler = r.to_euler()


# The path and ink pixels have a shared clock, including subframe lifts.
PEN_LIFTS = ((19, 62), (103, 149))
CARD_TOP = V(p.CARD) + Z * (p.STOCK[2] / 2)
REST_TIP = V((-18, -136, p.TABLE + 5.16))
CLEAR_TIP = V((-54, -129, p.TABLE + 19))
trace = None


class Lettering:
    def __init__(self):
        import numpy as np

        with np.load(p.LIB.with_name("pen.npz")) as data:
            self.path = data["path"]
            self.starts = set(data["starts"])
            h, w = data["shape"]
            rgba = np.zeros((w * h, 4), dtype="float32")
            rgba[:, 3] = 1
            rgba[data["pixels"], 0] = data["strength"]
            rgba[data["pixels"], 1] = data["when"] / 512
        self.times = self.path[:, 2].tolist()
        image = bpy.data.images.new("Copperplate", width=int(w), height=int(h), float_buffer=True)
        image.colorspace_settings.name = "Non-Color"
        image.pixels.foreach_set(rgba.ravel())
        image.update()
        sh = g.Shader(OBJ["Pasteboard"].active_material)
        uv = sh.node("VectorMath", operation="MULTIPLY_ADD")
        sh.set(uv.inputs[0], sh.node("TexCoord").outputs["Object"])
        sh.set(uv.inputs[1], (1 / p.STOCK[0], 1 / p.STOCK[1], 0))
        sh.set(uv.inputs[2], (0.5, 0.5, 0))
        tex = sh.node("TexImage", image=image, extension="CLIP", interpolation="Closest")
        sh.set(tex.inputs[0], uv.outputs[0])
        channels = sh.node("SeparateXYZ")
        sh.set(channels.inputs[0], tex.outputs[0])
        self.clock = sh.node("Value").outputs[0]
        age = sh.math("MULTIPLY_ADD", channels.outputs[1], -512, self.clock)
        ink = sh.math("MULTIPLY", channels.outputs[0], sh.math("GREATER_THAN", age, -0.0001))
        wet = sh.math("MULTIPLY", ink, sh.math("LESS_THAN", age, 12))
        n = sh.tree.nodes
        bs = n["Principled BSDF"]
        sh.set(bs.inputs[0], p.colour(sh, n["Color Ramp"].outputs[0], ink, "#211528"))
        sh.set(bs.inputs["Roughness"], sh.math("MULTIPLY_ADD", wet, -0.47, 0.7))
        sh.set(bs.inputs["Coat Weight"], sh.math("MULTIPLY", wet, 0.23))

    def point(self, i):
        return CARD_TOP + V((*self.path[i, :2], 0))

    def letter(self, f):
        from bisect import bisect_left

        i = bisect_left(self.times, f)
        if i == 0:
            return self.point(0)
        if i >= len(self.times):
            return self.point(-1)
        a, b = self.times[i - 1 : i + 1]
        t = (f - a) / (b - a)
        here = self.point(i - 1).lerp(self.point(i), t)
        if i in self.starts:
            here += Z * min(8, (b - a) * 6) * sin(pi * t)
        return here


def write(view, f):
    if view not in ("9a", "10", "poem"):
        tip = REST_TIP.copy()
        if view == "8":
            for a, b in PEN_LIFTS:
                tip.z += 8.7 * sin(pi * ease(f, a, b)) ** 2
        return tip, I
    global trace
    if trace is None:
        trace = Lettering()
    t = f if view != "10" else 256 + f
    trace.clock.default_value = t
    if t <= WORDS:
        return REST_TIP.copy(), I
    for start, down, out, end in DIPS:
        if start <= t <= end:
            into = V(p.POT) + V((1.45, -1.28, 11.6))
            above = into + Z * 23
            if t <= down - 2:
                u = ease(t, start, down - 2)
                begin = REST_TIP if start == WORDS else trace.letter(start)
                tip = begin.lerp(above, u) + Z * (12 * sin(pi * u))
                angle = u
            elif t <= out + 2:
                tip = above.lerp(into, ease(t, down - 2, down) - ease(t, out, out + 2))
                angle = 1
            else:
                u = ease(t, out + 2, end)
                tip = above.lerp(trace.letter(end), u) + Z * (11 * sin(pi * u))
                angle = 1 - u
            return tip, M.Rotation(0.588 * angle, 3, V((0.66, 0.75, 0)))
    if THIRD_END < t < LAST:
        u = ease(t, THIRD_END, 197)
        tip = trace.letter(THIRD_END).lerp(CLEAR_TIP, u) + Z * 11 * sin(pi * u)
        return tip.lerp(trace.letter(LAST), ease(t, 210, LAST)), I
    if t > STOP:
        u = ease(t, STOP, 256)
        return trace.letter(STOP).lerp(CLEAR_TIP, u) + Z * 12 * sin(pi * u), I
    return trace.letter(t), I


def pose(view, f):
    rig = OBJ["Clerk"]
    bones = rig.pose.bones
    anchors = {}

    def bone(name, pos, r):
        b = bones[name]
        b.location = pos
        b.rotation_quaternion = r.to_quaternion()

    tip, grip = write(view, f)
    if view == "9a":
        # Turn the wrist to clear the bowed head, then open the grip angle
        # on the last line so the fingers leave the new word visible.
        _, _, up, title = DIPS[0]
        second_end, down, rise, third = DIPS[1]
        roll_in = ease(f, up, title) - ease(f, second_end, down - 2)
        roll_in += ease(f, rise + 2, third) - ease(f, THIRD_END, 197)
        roll_in += 0.263 * (ease(f, 210, LAST) - ease(f, STOP, 256))
        grip = rot(z=0.70 * roll_in) @ grip
    fall = f if view == "10" else 0
    lift = ease(f, LIFT - 3, LIFT + 15) if view == "9" else 0
    turn = ease(f, TURN, LISTEN) if view == "9" else 0
    look = (ease(f, BOWL, BOWL + 13) - ease(f, BACK - 12, BACK)) if view == "9a" else 0
    idle = sin((f - 1) * 0.096) if view != "10" else 0
    slip = ease(fall, DROP, SLIDE)
    drop = ease(fall, SLIDE, KNEES)
    fold = ease(fall, KNEES, FOLD)
    bow = ease(fall, FOLD - 2, BOW)
    settle = sin((fall - BOW) * 0.44) * (1 - ease(fall, BOW, REST)) if fall > BOW else 0
    # Pay out on the fly as he falls off the front left of the side table.
    slide = V((-209 * slip - 65 * drop, -129 * slip - 95 * drop, -FLOOR_DROP * drop))
    pull = ease(fall, DROP, DROP + 6)
    control = V((0, 0, 491 + idle * 1.7 - 39 * pull - 46 * fold)) + slide
    swing = rot(0.035 * idle - 0.091 * pull, -0.027 * idle + 0.16 * pull, 0.025 * idle)
    breath = sin((f - 1) * 0.071) if view == "8" else 0
    control += V((6.7 * breath, 0, 0))
    # Raise the cross and pay out silk as the lens cranes above the desk.
    fly = 595 * ease(f, 23, 140) if view == "9a" else 0
    control.z += fly
    bone("Control", control, swing)
    # The bar carries the pose controls. Pull the master through the fall
    # and pay out line independently at each guide. Re-evaluate without history.
    master = bones["Control"]
    for name, value in [
        ("lift", lift),
        ("turn", turn),
        ("look", look),
        ("fold", fold),
        ("bow", bow),
    ]:
        master[name] = value
    master["nib"] = tip[:]
    for j, name in enumerate(("L wrist", "R wrist", "L sleeve", "R sleeve", "Head")):
        master["slack " + name] = ease(fall, DROP + 3 * j, 15 + 3 * j)
    control = master.location.copy()
    swing = master.rotation_quaternion.to_matrix()
    slide = control - V((6.7 * breath, 0, 491 + fly + idle * 1.7 - 39 * pull - 46 * fold))

    def hook(name):
        return control + swing @ (V(p.HOOKS[name]) - Z * 4)

    # The pitch and height of the cross also drive the shoulders and the pen lift.
    pitch = 0.062 + 0.21 * slip - 0.24 * drop + 0.94 * fold + 0.027 * settle - 0.18 * swing[2][1]
    study = ease(f, 29, 145) - ease(f, 231, 256) if view == "9a" else 0
    pitch += 0.305 * study
    trunk = rot(pitch, -0.45 * slip + 0.46 * drop - 0.08 * study, -0.22 * slip + 0.35 * study)
    trunk = rot(y=-0.207 * study) @ trunk
    hip = slide + V((-22 * study, 0, 159 - 25.7 * drop - 27.52 * fold + 1.3 * idle))
    bone("Coat", hip, trunk)
    neck = hip + trunk @ V((0, 0, 148))
    lift, turn, look, bow = (master[prop] for prop in ("lift", "turn", "look", "bow"))
    head = rot(
        0.27
        + 0.034 * breath
        - 0.39 * lift
        - 0.40 * study
        - 0.13 * look
        + 0.2 * slip
        - 0.13 * drop
        + 0.37 * fold
        + 1.04 * bow
        + 0.061 * settle,
        -0.11 * turn - 0.17 * slip + 0.13 * drop + 0.018 * idle,
        0.04 + 0.28 * study + 0.027 * breath - 0.35 * turn + 0.77 * look - 0.23 * slip,
    )
    bone("Head", neck, head)
    anchors["Head"] = neck + head @ V((0, 0, p.PIN))
    for s, side in zip(p.SIDES, "LR"):
        thigh = hip + V((s * 30, 0, 0))
        # Knees tuck back under the hips, insteps trail after them.
        theta = 1.333 - 1.333 * drop + 0.70 * fold
        knee = thigh + 117 * V((0, -sin(theta), -cos(theta)))
        knee.z = max(knee.z, slide.z + 16.3)
        shin = rot((pi / 2 + 0.059) * drop)
        ankle = knee - shin @ Z * 110
        bone(side + " thigh", thigh, axis(knee - thigh))
        bone(side + " shin", knee, axis(ankle - knee))
        bone(side + " shoe", ankle, rot(-0.05 - 2.73 * drop, 0, 0.19 * s))
        shoulder = hip + trunk @ V((s * 59, 0, 115))
        target = V(master["nib"]) - grip @ p.TIP if s < 0 else V((66, -65, 248))
        if s > 0 and view != "10":
            target = V((58, -103, 247)).lerp(target, ease(f, 27, 53) if view == "9a" else 0)
        if view == "52":
            target = V((-59, -112, 173)) if s < 0 else V((53, -96, 247))
        loose = ease(fall, 6 if s < 0 else 10, 26 if s < 0 else 29)
        hang = shoulder + V((s * (53 - 12 * fold), -61 + 15 * fold, -137))
        hang.z = hang.z * (1 - fold) + (slide.z + (38 if s > 0 else 34)) * fold
        wrist = target.lerp(hang, loose)
        # The free hand skims over the page before dropping beyond the rim.
        # Keep the outside elbow high until its cuff has cleared the desk.
        clear = 0
        if fall and s > 0:
            clear = ease(fall, 8, 16) * (1 - ease(fall, 22, 30))
            skim = V(
                (
                    66 - 162 * ease(fall, 10, 23),
                    -65 - 137 * ease(fall, 9, 22),
                    247 + 39 * ease(fall, 9, 17) - 14 * ease(fall, 18, 22),
                )
            )
            wrist = skim.lerp(hang, ease(fall, 21, 31))
        if fall and s < 0:
            wrist.z += 39 * ease(fall, 7, 13) * (1 - ease(fall, 13, 20))
        delta = wrist - shoulder
        reach = min(166.6, delta.length)
        d = delta.normalized()
        wrist = shoulder + d * reach
        support = 1 - ease(fall, 19, 29)
        pole = V((s * 0.63, 0.28 + clear, -1 + support * (0.77 if s < 0 else 1.03) + 0.07 * clear))
        if view == "9a" and s > 0:
            pole = pole.lerp(V((0.78, 0.6, 0.39)), study)
        if view == "9a" and s < 0:
            pole = pole.lerp(V((-0.91, 0.06, 0.2)), ease(f, 35, 68) - ease(f, 235, 256))
        along = (reach**2 + 84**2 - 83**2) / (2 * reach)
        elbow = (
            shoulder
            + along * d
            + (pole - d * pole.dot(d)).normalized() * sqrt(max(0, 84**2 - along**2))
        )
        sleeve = axis(elbow - shoulder)
        bone(side + " sleeve", shoulder, sleeve)
        bone(side + " forearm", elbow, axis(wrist - elbow))
        palm = rot(1.07 * loose + 0.21 * fold, 0, s * 0.24 * loose)
        if s < 0:
            palm = palm @ grip
        elif view == "9a" or view == "10":
            palm = palm @ rot(z=-0.48 * (ease(f, 27, 53) if view == "9a" else 1 - ease(f, 4, 17)))
        bone(side + " wrist", wrist, palm)
        anchors[side + " sleeve"] = hip + trunk @ V((s * 64, 0, 138))
        anchors[side + " wrist"] = wrist + palm @ V((0, -9, 16.8))
    for j, name in enumerate(("L wrist", "R wrist", "L sleeve", "R sleeve", "Head")):
        top = hook(name)
        bottom = anchors[name]
        slack = master["slack " + name]
        sign = -1 if name.startswith("L") else 1
        silk = OBJ["Silk " + name]
        silk["slack"] = slack
        for i, pt in enumerate(silk.data.splines[0].points):
            t = i / 48
            # Shorten the belly at the crown so the last arc leaves the
            # screw eye outwards even while the cheek turns down.
            belly = min(88, 0.245 * (top.z - bottom.z))
            offset = V(
                (
                    sign * (1.2 * idle + slack * (48 + 12 * sin(j + 5 * t))),
                    slack * (-63 if j == 4 else 23 if j >= 2 else -38),
                    -belly * slack * t,
                )
            )
            if name == "Head":
                # Exit along the pin. At full bow its local up vector points
                # almost downstage, so a straight chord would enter the hair.
                outward = head @ Z
                handle = (bottom - top) * 0.29 + outward * 111 + V((72, -45, 0))
                pt.co = (*(top.lerp(bottom, t) + slack * 3 * t * t * (1 - t) * handle), 1)
            else:
                pt.co = (*(top.lerp(bottom, t) + sin(t * pi) * offset), 1)
    if "Barrel" in OBJ:
        barrel = OBJ["Barrel"]
        barrel.hide_render = view == "52"
        release = ease(fall, 6, 17)
        roll = ease(fall, 17, 32)
        off = ease(fall, 17, 26)
        tumble = ease(fall, 28, RELEASE + 4)
        coast = ease(fall, RELEASE + 4, 82)
        travel = V(
            (
                -38 - 112 * roll - 110 * tumble - 196 * coast,
                -209 - 47 * roll - 125 * tumble - 11 * coast,
                233.2 - 230 * off - FLOOR_DROP * tumble + 12 * sin(pi * coast) * exp(-6 * coast),
            )
        )
        tip = tip.lerp(travel, release)
        tip.z += 31 * sin(pi * release)
        delta = (grip @ p.PEN_AXIS).lerp(V((-0.12, -0.99, 0)), release).normalized()
        place(
            barrel, tip, delta.to_track_quat("Z", "Y").to_matrix() @ rot(z=-28 * roll - 81 * coast)
        )
    if "Solo" in OBJ:
        fruit = OBJ["Solo"]
        fruit.hide_render = view != "52"
        path = rolling(f)
        place(fruit, path, rot(0.14, (path.x - 67) / 24, 0.09))


def rolling(f):
    run = min(1, max(0, (f - ROLL) / (EDGE - ROLL)))
    over = min(1, max(0, (f - EDGE) / (TIP - EDGE))) ** 1.6
    slow = max(0, f - CUT)
    radius = 20 + 4 * sin((128 * run**1.6) / 24) ** 2
    x = 67 + 128 * run**1.6 + 35.5 * sin(pi * over / 2) + 11 * (1 - exp(-max(0, f - TIP) * 0.16))
    z = (
        230
        + radius
        - radius * (1 - cos(pi * over / 2))
        - min(3, max(0, f - TIP)) ** 2 * 3.4
        - 36 * (1 - exp(-slow * 0.16))
    )
    return V((x, -262, z))


def stage(view):
    floor = view in ("11", "12", "p_board", "p_trap")
    origin = TRAP if floor else ORIGIN
    names = ["Drop", "Deck"]
    if not floor:
        names.append("Side")
    if view == "8":
        names.append("Mic")
    with bpy.data.libraries.load(str(g.library)) as (_, data):
        data.collections = names
    # Keep the cloth. The fly rail and the bullion at house level are out of frame.
    drop = next(o for o in bpy.data.collections["Drop"].objects if o.name.startswith("Pinch"))
    g.attach(drop)
    m = drop.active_material
    b = m.node_tree.nodes["Principled BSDF"]
    sh = g.Shader(m)
    pos = sh.node("NewGeometry").outputs["Position"]
    wash = sh.fade(sh.math("MULTIPLY", 0.43, sh.distance(pos, (origin.x, 5.74, 1.47))))
    sh.set(b.inputs["Emission Color"], k.col("lipstick"))
    sh.set(b.inputs["Emission Strength"], sh.math("ADD", 0.023, sh.math("MULTIPLY", 0.59, wash)))
    m.cycles.emission_sampling = "NONE"
    if floor:
        floor_scene(view)
    else:
        if view in ("8", "10", "9a"):
            g.place("Deck", (0, 0, 0))
        else:
            for obj in bpy.data.collections["Deck"].objects:
                if obj.name.startswith(("Runner", "Riser", "Lip")):
                    g.attach(obj)
        if view == "8":
            g.place("Mic", (-0.32, 3.18, 0.45))
        table = g.place("Side", ORIGIN + V(p.SIDE) * 0.001 - Z * 0.739)
        for obj in table.instance_collection.objects:
            if obj.name.startswith("Veneer"):
                # Increase the number of sides on this close insert only.
                import bmesh

                bm = bmesh.new()
                bmesh.ops.create_cone(
                    bm, cap_ends=True, segments=192, radius1=0.345, radius2=0.345, depth=0.046
                )
                bm.to_mesh(obj.data)
                bm.free()
                for face in obj.data.polygons:
                    face.use_smooth = len(face.vertices) == 4
            if obj.name.startswith("Beading") and obj.location.z > 0.735:
                obj.hide_render = True
        with bpy.data.libraries.load(str(p.LIB)) as (_, data):
            data.collections = ["Marionette", "Secretary", "Reservoir", "Fruit dish", "Roll", "Nib"]
        root = k.empty("Miniature stage", ORIGIN)
        root.scale = (UNIT,) * 3
        troupe = bpy.data.collections["Marionette"]
        bpy.context.scene.collection.children.link(troupe)
        for o in troupe.objects:
            if not o.parent:
                o.parent = root
        if view == "52":
            OBJ["Pasteboard"].rotation_euler.x = pi
        if view == "poem":
            for o in list(bpy.context.scene.objects):
                o.hide_render = True
            page = g.attach(OBJ["Pasteboard"])
            page.parent = root
            root.hide_render = False
        for name, label, pos in [
            ("Secretary", "Writing desk", p.ZERO),
            ("Fruit dish", "Fruit bowl", p.BOWL),
            ("Reservoir", "Inkpot", p.ZERO),
            ("Roll", "Solo", p.ZERO),
            ("Nib", "Barrel", p.ZERO),
        ]:
            if view != "poem" and (name != "Reservoir" or view != "52"):
                g.place(name, pos, parent=root).name = label
    # One soft-edged tungsten spot and the return from the house.
    target = origin + (0.26 * Z if not floor else 0.03 * Z)
    if view == "8":
        target += V((-0.31, 0, 0.14))
    d = bpy.data.lights.new("Follow spot", "SPOT")
    light = g.attach(bpy.data.objects.new("Single special", d))
    light.location = target + V((-0.84, -1.44, 1.8))
    light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
    d.energy = 1550 if view == "10" else 1260
    d.color = k.lin("#ffe4c2")[:3]
    d.spot_blend = 0.65
    d.spot_size = 0.89 if view in ("8", "10") or floor else 0.53
    d.shadow_soft_size = 0.29


def camera(view, f):
    if view in ("11", "12", "p_trap", "p_board"):
        return floor_camera(view, f)
    if view == "poem":
        target = ORIGIN + CARD_TOP * UNIT
        return k.camera(view, target + Z * 0.357, target, 90)
    if view == "9a":
        # First bring the reservoir into view, then hold on face and card
        # for the glance. Follow the nib down for the final line.
        travel = ease(f, 18, 161)
        closer = ease(f, 211, 256)
        angle = 0.328 + 0.915 * travel + 0.21 * closer
        w = 603 - 276 * travel - 165 * closer
        aim = (
            V((66, -91, 291))
            .lerp(V((4, -109 + 30 * ease(f, 142, 185), 301)), travel)
            .lerp(CARD_TOP, closer)
        )
        target = ORIGIN + aim * UNIT
        sight = V(
            (-0.156 * (1 - travel) - 0.015 * travel * (1 - closer), -cos(angle), sin(angle))
        ).normalized()
        lens = 67 + 12 * travel
        eye = target + sight * (w * UNIT * lens / 36)
        focus = (eye - target).length + travel * (aim - CARD_TOP).dot(sight) * UNIT
        return k.camera(view, eye, target, lens, 16 + 68 * travel, focus)
    # lens, view width and a direction towards the camera in puppet space
    target, w, direction, lens, stop = {
        "8": ((-193, -90, 433), 1860, (0.08, -1, 0.083), 56, 4),
        "9": ((-29, -18, 330), 338, (0.36, -1, 0.037), 76, 9),
        "10": ((-8, -99, 266), 1220, (-0.31 - 0.41 * ease(f, 24, 55), -1, 0.19), 51, 12),
        "52": (
            (124 + 70 * ease(f, 6, 43), -163, 251 - 60 * ease(f, 18, 48)),
            711 - 194 * ease(f, 6, 48),
            (-0.28, -1, 0.18),
            67,
            11,
        ),
        "p_ear": ((-30, -4, 345), 46, (-1, -0.445, 0.028), 72, 42),
        "p_segments": ((154, -198, 309), 85, (-0.16, -1, 0.43), 69, 32),
        "p_face": ((1, -21, 344), 185, (-0.33, -1, 0.015), 72, 14),
        "p_suit": ((0, -12, 224), 333, (-0.76, -1, 0.15), 67, 16),
        "p_hands": ((2, -121, 257), 233, (-0.37, -1, 0.62), 66, 25),
        "p_bar": ((0, -61, 467), 387, (0.31, -1, 0.37), 69, 20),
        "p_tangerines": ((154, -158, 288), 269, (-0.16, -1, 0.42), 69, 18),
    }[view]
    if view == "10":
        t = ease(f, 28, 49)
        target = (
            -8 - 162 * ease(f, 6, 32) - 140 * t,
            -99 - 174 * t,
            266 - (FLOOR_DROP + 65) * t - 81 * ease(f, 50, 77),
        )
        w -= 304 * ease(f, 43, 86) + 66 * ease(f, 39, 47)
    unit = 0.001 if view == "8" else UNIT
    target = ORIGIN + V(target) * unit
    pos = target + V(direction).normalized() * (w * unit * lens / 36)
    return k.camera(view, pos, target, lens, stop)


def main():
    global OBJ
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    view = opts["shot"]
    card = view == "p_card"
    if card:
        view = "9a"
    length = 256 if view == "poem" else LENGTH.get(view, 1)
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
        raise ValueError("Invalid range or output directory")
    if card:
        frames = [256]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OBJ = bpy.data.objects
    scene = bpy.context.scene
    scene.frame_end = length
    scene.world = bpy.data.worlds.new("House bounce")
    scene.world.color = (0.29, 0.237, 0.243)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -1.65
    r = scene.render
    r.engine = "CYCLES"
    r.threads_mode = "FIXED"
    r.threads = 16
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = map(
        int, opts.get("res", "1920x1080" if card else "1280x720").split("x")
    )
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
    cy.adaptive_threshold = 0.048
    cy.adaptive_min_samples = min(cy.samples, 8)
    cy.max_bounces = 12
    cy.transmission_bounces = 10
    cy.transparent_max_bounces = 12
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 5
    cy.sample_clamp_indirect = 3
    if opts.get("device", "cpu") == "gpu":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        if not any(d.use for d in prefs.devices):
            raise RuntimeError("OptiX unavailable")
        cy.device = "GPU"
    stage(view)
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer), flush=True)
    for f in frames:
        path = (
            out
            if out.suffix == ".png"
            else out
            / (
                "p_card.png"
                if card
                else f"{view}_{f:03}.png"
                if view in LENGTH or view == "poem"
                else view + ".png"
            )
        )
        if len(frames) > 1 and path.exists():
            continue
        start = time.monotonic()
        scene.frame_set(f)
        if view in ("11", "12", "p_trap", "p_board"):
            hammer(view, f)
        elif view == "poem":
            write(view, f)
        else:
            pose(
                {"p_hands": "9a", "p_suit": "8", "p_face": "9", "p_ear": "9"}.get(view, view),
                {"p_hands": 77, "p_face": 57, "p_ear": 57}.get(view, f),
            )
        cam = camera(view, f)
        path.parent.mkdir(parents=True, exist_ok=True)
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        print("Rendered", path, round(time.monotonic() - start, 3), "s", flush=True)
        bpy.data.cameras.remove(cam.data, do_unlink=True)


def cut_floor():
    """Trim only the appended deck. Retain each board's grain coordinates."""
    pivot = TRAP + V((0, 0.41, 0.013))
    door = k.empty("Hatch", pivot)

    def hinged(obj):
        obj.parent = door
        obj.location -= pivot

    def clipped(poly, idx, edge, side):
        result = []
        for i, b in enumerate(poly):
            a = poly[i - 1]
            if (a[idx] < edge) != (b[idx] < edge):
                result.append(a.lerp(b, (edge - a[idx]) / (b[idx] - a[idx])))
            if side * (b[idx] - edge) >= 0:
                result.append(b)
        return result

    for o in list(bpy.data.collections["Deck"].objects):
        x, y, z = o.location
        if o.name.startswith("Board") and abs(x - TRAP.x) < 0.48:
            points = [v.co.xy.copy() for v in list(o.data.vertices)[:4]]

            def piece(region, moving=False):
                if len(region) < 3:
                    return
                cut = g.solid(
                    "Lid stave" if moving else "Trimmed board",
                    o.location + Z * (0.011 if moving else 0),
                    region,
                    0.012 if moving else 0.034,
                    o.active_material,
                    0.0014,
                )
                if moving:
                    hinged(cut)

            left, right = TRAP.x - 0.4 - x, TRAP.x + 0.4 - x
            for side, xcut in ((-1, left), (1, right)):
                piece(clipped(points, 0, xcut, side))
            strip = clipped(clipped(points, 0, left, 1), 0, right, -1)
            piece(clipped(strip, 1, 3.03, -1))
            piece(clipped(strip, 1, 3.83, 1))
            width = 0.39
            lid = clipped(clipped(points, 0, TRAP.x - width - x, 1), 0, TRAP.x + width - x, -1)
            piece(clipped(clipped(lid, 1, 3.04, 1), 1, 3.82, -1), True)
        else:
            g.attach(o)
            if (
                o.name.startswith(("Recess", "Beading", "Rod"))
                and (V((x, y)) - V((-1.53, 3.10))).length < 0.069
            ):
                hinged(o)
            if o.name.startswith("Heel") and len(o.data.splines):
                px, py = o.data.splines[0].points[0].co[:2]
                if abs(px + 1.53) < 0.49 and abs(py - 3.43) < 0.42:
                    o.hide_render = True
    for s in p.SIDES:
        for h in (-1, 1):
            g.box(
                "Corner cap",
                (-1.53 + s * 0.408, 3.43 + h * 0.408, 0.454),
                (0.023, 0.023, 0.003),
                g.brass,
                0.001,
            )
            g.screw((-1.53 + s * 0.408, 3.43 + h * 0.408, 0.456), g.brass)
        for j in range(5):
            x = -1.53 + s * 0.274 + (j - 2) * 0.023
            g.rod((x - 0.0105, 3.84, 0.463), (x + 0.0105, 3.84, 0.463), 0.0081, g.brass, "Knuckle")
        for i in range(-2, 3):
            g.screw((-1.53 + s * 0.41, 3.43 + i * 0.17, 0.454), g.brass)
            g.screw((-1.53 + i * 0.17, 3.43 + s * 0.41, 0.454), g.brass)
        for i in (-1, 1):
            r = g.roundel(
                "Flush screw",
                (-1.53 + s * 0.041, 3.092 + i * 0.041, 0.453),
                0.004,
                0.0015,
                g.brass,
                0.00034,
            )
            hinged(r)
    g.box("Well", (-1.53, 3.43, 0.4162), (0.798, 0.798, 0.00034), g.material("black"))
    # A luminous lining beneath the gap, occluded by the planks.
    m = g.material("amber")
    m.name = "Understage"
    b = m.node_tree.nodes["Principled BSDF"]
    sh = g.Shader(m)
    coords = sh.node("TexCoord").outputs["Object"]
    hot = sh.fade(sh.math("MULTIPLY", 1.53, sh.distance(coords, (-0.033, -0.054, 0))))
    color = sh.node("MixRGB")
    sh.set(color.inputs[0], hot)
    sh.set(color.inputs[1], k.lin("#310f08"))
    sh.set(color.inputs[2], k.lin("#ff9439"))
    sh.set(b.inputs["Emission Color"], color.outputs[0])
    g.box("Foot of well", (-1.53, 3.43, 0.417), (0.792, 0.788, 0.001), m)
    # The recessed lip exposes this warm return beneath the opening.
    g.box("Lit reveal", TRAP + V((0, -0.384, -0.011)), (0.774, 0.003, 0.034), m)
    for i in range(2):
        data = bpy.data.lights.new("Leak %d" % i, "POINT")
        obj = g.attach(bpy.data.objects.new("Leak", data))
        obj.location = TRAP + V((0.37 * (2 * i - 1), -0.333, 0.021))
        obj.visible_glossy = False
        data.shadow_soft_size = 0.072
        data.color = k.lin("#ff913d")[:3]
    return door


def floor_scene(view):
    g.materials()
    cut_floor()
    with bpy.data.libraries.load(str(p.LIB)) as (_, data):
        data.collections = (
            ["Plank"]
            + ["Spike %d" % i for i in range(4)]
            + (["Hammer", "Grip", "Brace"] if view == "11" else [])
        )
    root = k.empty("Hatch scale", TRAP)
    root.scale = (0.001,) * 3
    plank = g.place("Plank", p.ZERO, parent=root)
    plank.name = "Pine"
    for i in range(4):
        g.place("Spike %d" % i, p.ZERO, parent=plank).name = "Nail %d" % i
    if view == "11":
        mallet = g.place("Hammer", p.ZERO, parent=root)
        mallet.name = "Claw"
        g.place("Grip", (252, 103, 99), parent=mallet).name = "Striking hand"
        g.place("Brace", (-425, 91, 57), parent=plank).name = "Holding hand"
        global sleeve_rest
        sleeve_rest = []
        for o in bpy.data.collections["Grip"].objects:
            if o.type == "MESH" and o.name.startswith("Rolled sleeve"):
                sleeve_rest.extend((v, v.co.copy()) for v in o.data.vertices if v.co.y > 214)
    if view == "12":
        from random import Random

        dust = Random(g.seed)
        m = g.material("key", rough=0.84, glow=1.15)
        for i in range(MOTES):
            a = g.ball("Mote %d" % i, p.ZERO, (dust.uniform(0.39, 1.37),) * 3, m)
            a.parent = root
            a["path"] = (
                dust.uniform(-373, 373),
                dust.uniform(-402, -347),
                dust.uniform(0, 31),
                dust.uniform(58, 166),
                dust.uniform(-56, 55),
            )


def swing_hammer(f, contact, seat):
    # With the striking face centred at the origin in the hammer model,
    # identity at each impact puts both planes into exact coincidence.
    if f <= STRIKES[-1]:
        hit = next(h for h in STRIKES if h >= f)
        q = f - hit + 12
        if hit == STRIKES[0]:
            q = 3 + 0.75 * q
        height = (1.0, 0.91, 1.04)[STRIKES.index(hit)]
        up = height * ease(q, -0.95, 7) * (1 - ease(q, 7, 12) ** 1.48)
    else:
        dt = f - STRIKES[-1]
        up = 0.236 * ease(dt, 0, 4) - 0.11 * ease(dt, 4, 9) + 0.68 * ease(dt, 9, 28)
    # Flex about the elbow, then turn the hammer in the forearm.
    # The forearm's longitudinal axis passes through wrist and elbow.
    elbow = V((252, 103 + 247, 99))
    flex = rot(-0.413 * up, 0, -0.146 * up)
    roll = rot(0, 1.059 * up)
    rotation = seat @ flex @ roll
    place(OBJ["Claw"], contact + seat @ elbow - rotation @ elbow, rotation)
    # Bend the cloth above the crook back up to the shoulder. Always
    # work from the rest mesh, even if the requests are out of sequence.
    direction = rotation.transposed() @ V((-0.07, 0.939, 0.336)) - V((0, 1, 0))
    for vertex, rest in sleeve_rest:
        bend = rest.y - 247
        weight = max(0, bend) if abs(bend) > 33 else (bend + 33) ** 2 / 132
        vertex.co = rest + direction * weight
    sleeve_rest[0][0].id_data.update()


def hammer(view, f):
    raising = view == "12"
    t = f if raising else 0
    creak = ease(t, CREAK - 3, OPEN)
    # A damped overshoot once the released end springs up.
    wobble = (
        sin((t - OPEN + 5) * 0.345)
        * exp(-max(0, t - OPEN + 5) / 12)
        * ease(t, OPEN - 10, OPEN - 2)
        * (1 - ease(t, OPEN + 24, OPEN + 40))
    )
    OBJ["Hatch"].rotation_euler.x = -0.026 * creak - 0.002 * wobble
    plank = OBJ["Pine"]
    drive = sum(ease(f, hit - 1, hit) for hit in STRIKES) if view == "11" else 3
    rise = 3 - drive
    bounce = 0
    if view == "11":
        for hit in STRIKES:
            dt = f - hit
            if 0 < dt < 6:
                bounce += 8.9 * exp(-0.54 * dt) * abs(sin(1.19 * dt))
    # The heads of the two left-hand nails define one stationary axis.
    # Rotation around it also takes the board down onto its seat in 11.
    hinge = V((p.NAIL_XY[0][0], 0, p.THICK + 2.15))
    level = rot(z=0.014)
    angle = 35 * pi / 180 * creak + 0.065 * wobble + (0.0048 * rise + 0.001 * bounce)
    r = level @ rot(y=-angle)
    pos = V((0, p.PLANK_Y, 4.17)) + level @ hinge - r @ hinge
    place(plank, pos, r)
    plank.hide_render = view == "p_trap"
    for i, (x, y) in enumerate(p.NAIL_XY):
        pull = ease(t, NAILS + (3 if i == 2 else 0), FREE - (3 if i == 3 else 0)) if i >= 2 else 0
        height = p.THICK + 2.15 + pull * (51 if i == 3 else 46) + (rise * 13.5 if i == 3 else 0)
        nail = OBJ["Nail %d" % i]
        nail.hide_render = view == "p_trap"
        turn = rot(0.028 * i * pull, 0.066 * (i - 2) * pull, 0.17)
        place(nail, (x, y, height), turn)
    if view == "11":
        swing_hammer(f, pos + r @ (nail.location + Z * 2), r)
    b = bpy.data.materials["Understage"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Strength"].default_value = 4.38 * creak
    b.inputs["Base Color"].default_value = k.lin("#130b0f")
    for i in range(2):
        bpy.data.lights["Leak %d" % i].energy = 1.18 * creak
    if raising:
        for i in range(MOTES):
            mote = OBJ["Mote %d" % i]
            x, y, delay, h, drift = mote["path"]
            age = min(1, max(0, (t - CREAK - delay) / 56))
            mote.hide_render = not 0 < age < 1
            mote.location = (x + age * drift + 8 * sin(8 * age + i), y - 27 * age, age * h + 8)
            mote.scale = (1.27 * sin(age * pi) ** 0.54 * (1 + 0.41 * sin(i)),) * 3


def floor_camera(view, f):
    target, w, d, lens, stop = {
        "11": ((0.125, -0.124, 0.133), 1.71, (0.021, -1, 0.98), 59, 10),
        "12": ((0.0, -0.146, 0.25), 1.76, (-0.17, -1, 0.218), 57, 9),
        "p_trap": ((0, 0, 0.012), 1.91, (-0.31, -1, 1.49), 64, 18),
        "p_board": ((0, -0.191, 0.034), 1.23, (0.08, -1, 1.35), 67, 14),
    }[view]
    target = TRAP + V(target)
    return k.camera(view, target + V(d).normalized() * w * lens / 36, target, lens, stop)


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
