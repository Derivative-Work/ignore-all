"""Backstage inserts. shot=17 picks=cues res=1280x720 spp=64 device=cpu out=scratch/bs"""

import os, sys, json, traceback, time
from pathlib import Path
from math import pi, sin, cos, exp

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", ".", "ep")]
import bpy
from mathutils import Vector as V
import sr_kit as k
import gr_kit as g
import gr_backstage as b

SHOTS = {
    s["id"]: s
    for s in json.loads((k.ROOT / "timing/map.json").read_text())["shots"]
    if s["id"] in ("16", "17", "18", "19", "20", "34")
}
VOICE = json.loads((k.ROOT / "timing/voice.json").read_text())
SIGN, CROWD = 197, 201
STOP, TILT, READ = 55, 78, 95
OPEN, FILL = 20, 48
KEY, CLOSING, GONE = 56, 62, 80
SNAP, UP, SETTLE = 75, 78, 110  # original blind studies
SNAP20, UP20, SETTLE20 = 28, 31, 63
FILL20 = 24
TV_FILL, TV_FRAMES = 89, 95  # previous TV passes, selected only by screen=
CUES = {"16": SIGN, "17": READ, "18": OPEN, "19": KEY, "20": UP20, "34": CROWD}
HALL_VIEWS = {
    "17",
    "18",
    "19",
    "b_brick",
    "b_rack",
    "hamper",
    "board",
    "copper",
    "tools",
    "b_corridor",
    "b_door",
    "b_plate",
    "handle",
    "pins",
    "rail",
    "bucket",
    "ramp",
    "cage",
    "brace",
    "chairs",
    "runner",
    "junction",
}
WINDOW_VIEWS = {
    "20",
    "b_neighbour",
    "shaft",
    "paper",
    "sill",
    "b_blind",
    "b_view",
    "b_roll",
    "b_chair",
    "b_tv",
    "b_lamp",
    "cord",
    "closed",
    "pulley",
}
TABLE_VIEWS = {
    "b_table",
    "handglass",
    "coffee",
    "perfume",
    "tins",
    "paper_wads",
    "b_vanity",
    "puff",
    "glass",
    "pot",
    "brush",
    "cases",
    "grips",
    "sticks",
}
O = bpy.data.objects


def ease(f, a, b):
    t = max(0, min(1, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def frame(p, w, d=(0, -1, 0), lens=50, stop=9):
    return k.camera("Camera", V(p) + V(d).normalized() * w * lens / 36, p, lens, stop)


def passage(view):
    # The matte is Cycles coverage of this backing, including occlusion and DOF.
    # Keep its warm radiance on secondary paths even for the holdout pass.
    m, bdf = k._principled("Daylight")
    sh = g.Shader(m)
    em = sh.node("Emission")
    sh.set(em.inputs[0], k.lin("#fff0d8"))
    sh.set(em.inputs[1], 3.06)
    surf = em.outputs[0]
    if view == "18":
        mix = sh.node("MixShader")
        sh.set(mix.inputs[0], sh.node("LightPath").outputs["Is Camera Ray"])
        sh.set(mix.inputs[1], surf)
        sh.set(mix.inputs[2], sh.node("Holdout").outputs[0])
        surf = mix.outputs[0]
        bpy.context.scene.render.film_transparent = True
        bpy.context.scene.render.image_settings.color_mode = "RGBA"
    sh.set(sh.tree.nodes["Material Output"].inputs["Surface"], surf)
    g.box("Photo backing", (0, 0.43, 1.28), (3, 0.024, 3), m)
    # Close the set at the wing opening for these cameras.
    g.box("Passage return", (3.89, 0.64, 1.31), (3.67, 0.1, 3.3), b.paint("#382133"))
    if view not in ("17", "19"):
        return
    import glass_room as club

    club.black = g.material("ink")
    club.chrome = k.mat_chrome("Polished")
    rig = k.probe(scale=0.2 / k.PROBE_R, led_role="standby")
    # The chair receiving LED spill in the club is absent here.
    carrier = g.box("Spill receiver", (0, 0, -1), (0.01,) * 3, club.black)
    carrier.hide_render = True
    cards = club.beacon(rig, carrier)
    for o in cards:
        o.hide_render = True
    # Same outboard sockets, elbow hardware and pivoted jaws as the club.
    # Build these before the threshold shader visits the rig in 19.
    club.club_joints()
    for side in "lr":
        for segment in ("upper", "fore"):
            arm = O["probe." + segment + "_" + side]
            arm.data = club.stage_arm(arm.data)
        for j in (-1, 1):
            jaw = O[f"probe.finger_{side}{j}"]
            jaw.active_material = g.material("walnut", 0.6, 0.34)
            jaw.modifiers.new("Soft jaws", "BEVEL").width = 0.115
    for part in ("shell", "lens", "joint_r", "joint_l"):
        O["probe." + part].modifiers.new("Contour", "SUBSURF").render_levels = 1
    if view == "19":
        # As each surface passes the threshold it disappears into scattered light.
        mats = {o.active_material for o in rig.children_recursive if o.active_material}
        for m in mats:
            sh = g.Shader(m)
            out = sh.tree.nodes["Material Output"].inputs[0]
            sep = sh.node("SeparateXYZ")
            sh.set(sep.inputs[0], sh.node("NewGeometry").outputs["Position"])
            mix = sh.node("MixShader")
            sh.set(mix.inputs[0], sh.math("MULTIPLY_ADD", sep.outputs[1], 2.38, 0.046))
            sh.set(mix.inputs[1], out.links[0].from_socket)
            sh.set(mix.inputs[2], sh.node("BsdfTransparent").outputs[0])
            sh.set(out, mix.outputs[0])
    k.bloom(bpy.context.scene, threshold=3.1, size=0.26, mix=0.21)


# Leave the closing still smile out of the broadcast. The blind is opaque
# before the first source frame, so no earlier material is required.
TV_START = 65


def broadcast(frame, width, study=False):
    source = 1 + ((frame - TV_START) * 25 + 12) // 24
    if not 1 <= source <= 163:
        raise ValueError("Broadcast outside take")
    nodes = O["Phosphor"].active_material.node_tree.nodes
    picture = bpy.data.images.load(str(b.BROADCAST / f"{source:04}.jpg"), check_existing=True)
    nodes["Programme"].inputs[0].default_value = 1.0
    old = None
    for node in nodes:
        if node.label == "Broadcast":
            old = node.image
            node.image = picture
    if old and old != picture and not old.users:
        bpy.data.images.remove(old)
    nodes["Scan contrast"].outputs[0].default_value = (
        0.0 if study else 0.081 * ease(width * (0.16 + 0.3 * ease(frame, UP, 178)), 315, 840)
    )
    print("Broadcast", frame, source, flush=True)


def push20(f):
    """From the approved first camera to a square-on view of the holland."""
    q = ease(f, 1, FILL20)
    wall = V(b.SASH)
    # The pull swings back down as the reel pays out. Leave headroom for
    # that return above the picture even at the end of the shutter on 33.
    eye = wall + V((-2.538, 0.041, 1.495)).lerp(V((-1.69, -0.06, 1.318)), q)
    aim = wall + V((3.345, -0.027, 1.483)).lerp(V((3.345, -0.06, 1.318)), q)
    # Ease in stops, bringing in the slow optical creep before the dolly stops.
    lens = 19.1 * (36 / 19.1) ** q * exp(0.004 * (f - FILL20) * q**3)
    return eye, aim, lens


def push_tv(f):
    """Return eye, aim, focal length and approximate fraction of width occupied by glass."""
    t = ease(f, 1, TV_FRAMES)
    q = ease(f, UP20, TV_FILL)
    # The middle of the curved CRT in cabinet space, with the camera
    # finishing on its normal. Keep the original track along the room.
    tube = O["Phosphor"].matrix_world
    centre = tube @ V((-0.037, 0.17, 0.946))
    normal = (tube.to_3x3() @ V((0, 1, 0))).normalized()
    y = -2.538 + 0.441 * t + 1.94 * q
    wall = V(b.SASH)
    eye = wall + V((y, 0.041, 1.495))
    eye = eye.lerp(centre + normal * ((eye.x - centre.x) / normal.x), q)
    aim = (wall + V((3.345, -0.027, 1.483))).lerp(centre, q * (2 - q))
    # Interpolate focal length in stops. Blend in the last 0.24% per frame
    # before the end of the zoom so there is no stop or jump at frame 89.
    short = 19.1 + 1.15 * t
    lens = short * (300 / short) ** q * exp(0.0024 * (f - TV_FILL) * q**3)
    fraction = 0.44 * lens / (36 * (centre - eye).length)
    return eye, aim, lens, fraction


def action(view, f, screen=None):
    if "Phosphor" in O and view in WINDOW_VIEWS:
        width = bpy.context.scene.render.resolution_x
        if view != "20":
            broadcast(178, width, view == "b_neighbour")
        else:
            nodes = O["Phosphor"].active_material.node_tree.nodes
            if not screen:
                # The original broadcast keeps the same phase at the reveal.
                original = f + (UP - UP20)
                if original < TV_START:
                    nodes["Programme"].inputs[0].default_value = 0.0
                else:
                    broadcast(original, width)
            if screen in (None, "white"):
                # Fade the lines in proportion to the new projected tube width.
                nodes["Scan contrast"].outputs[0].default_value = 0.081 * ease(
                    width * push_tv(f)[3], 315, 840
                )
    if "Holland" in O:
        raised = view in WINDOW_VIEWS and view not in ("cord", "closed")
        if view == "20":
            spring(f, SNAP20, UP20, SETTLE20)
        else:
            spring(SETTLE if raised else 1)
    if "Rouge 16" in O:
        crowded = view in ("34", "b_mirror")
        O["Rouge 16"].hide_render = crowded
        O["Rouge 34"].hide_render = not crowded
        # Leave the foxing and dust mask in place. A film on the silver
        # between the fresh strokes softens the reflected screen behind them.
        nodes = O["Silvered glass"].active_material.node_tree.nodes
        nodes["Silver roughness"].inputs[0].default_value = 0.109 if crowded else 0.028
        nodes["Silver density"].inputs[0].default_value = float(crowded)
    if view in ("17", "18", "19"):
        a = 0
        if view == "18":
            a = ease(f, 1, OPEN)
        if view == "19":
            a = 1 - 0.5 * ease(f, CLOSING, SHOTS[view]["frames"])
        O["Door swing"].rotation_euler.z = a * 1.662
    if view in ("17", "19"):
        rig = O["probe"]
        idx = SHOTS[view]["start_frame"] + f - 1
        for channel in ("sing", "led"):
            rig[channel] = VOICE[channel][idx]
        rig["arm_l"] = 0.04
        rig["arm_r"] = 0.07
        if view == "17":
            t = 1 - (1 - min(1, (f - 1) / (STOP - 1))) ** 1.62
            yaw = 1.19 + 0.76 * ease(f, 30, STOP) + 0.76 * ease(f, TILT + 3, READ + 3)
            rig.location = (-3.53 + 3.161 * t, -1.127 + 0.228 * t, 1.002 + 0.045 * sin(t * pi))
            rig.rotation_euler = (-0.49 * ease(f, TILT, READ - 5), 0, yaw)
        else:
            u = (f - 1) / (KEY - 1)
            rig.location = (
                -0.369 + 0.369 * ease(f, 1, KEY),
                -0.899 + 0.899 * u**1.47,
                1.002 + 0.042 * sin(u * pi),
            )
            rig.rotation_euler = (-0.49 * (1 - ease(f, 1, 43)), 0, 2.71 + 0.43 * ease(f, 1, 47))
        k.refresh()


def spring(f, snap=SNAP, up=UP, settle=SETTLE):
    """Holland blind. Torsion release, stop, then a damped free pendulum.
    A travelling bend in the line lags behind the rail by up to two frames.
    """
    t = ease(f, snap - 1, up)
    age = max(0, f - up)
    swing = exp(-age * 0.066) * (1 - ease(f, settle - 8, settle))
    height = b.DOWN + t * b.RISE
    O["Blind hem"].location.z = height
    O["Holland"].scale.z = b.ROLLER - height
    O["Roller"].rotation_euler.x = t * b.RISE / 0.041
    # Spring end caps coast after the batten reaches its stop. Give the
    # pull an extra 42 cm of line from the small reel in the batten.
    coast = min(1, max(0, (f - snap + 1) / (up + 6 - snap + 1)))
    O["Recoil"].rotation_euler.x = 2 * pi * 2.05 * (1 - (1 - coast) ** 1.24)
    length = 0.138 + 0.421 * ease(f, snap - 1, up + 3)
    cord = O["Blind cord"].data.splines[0].points
    tip = V((0, 0, 0))
    for j, knot in enumerate(cord):
        u = j / (len(cord) - 1)
        a = (
            0.49 * sin((f - snap + 1 - u) * 0.86) * ease(f, snap - 1, up) * (1 - ease(f, up, up + 4))
            + swing
            * (
                0.59 * sin(0.326 * (age - 1.21 * u) + 0.42)
                + 0.266 * exp(-age * 0.19) * sin(age * 0.87 - u * 4.18)
            )
            * t
        )
        curl = -0.42 * exp(-age * 0.201) * t * (1 - ease(f, settle - 6, settle))
        if j:
            tip += length / (len(cord) - 1) * V((sin(a) * cos(curl), sin(curl), -cos(a) * cos(curl)))
        knot.co = (*tip, 1)
    ob = O["Ring and pull"]
    ob.location = tip
    ob.rotation_euler = (
        curl,
        -a - 0.274 * sin(age * 0.41) * swing * t,
        0.55 * sin(age * 0.47) * swing * t,
    )


def holland_density():
    """Let the backlight pick up the holland's existing yarns at close range."""
    # Local to this sheet. The lath and the drum also use the library linen.
    cloth = O["Holland"]
    cloth.active_material = cloth.active_material.copy()
    p = b.Patina(cloth.active_material)
    weave = p.tree.nodes["Bump"].inputs["Height"].links[0].from_socket
    # Slight variations along the warp and weft. Preserve the rail shadow
    # and average transmission. This changes radiance, never coverage.
    warp = p.noise(410, (1, 1, 0.08))
    weft = p.noise(610, (0.06, 1, 1))
    slubs = p.l("SUBTRACT", p.l("ADD", warp, weft), 1)
    fibres = p.l("SUBTRACT", p.noise(690, (1, 1, 1.67)), 0.5)
    variation = p.l("MULTIPLY_ADD", slubs, 0.68, p.l("MULTIPLY", fibres, 0.72))
    relief = p.l("MULTIPLY_ADD", weave, 0.29, variation)
    gain = p.node("Value").outputs[0]
    strength = p.bs.inputs["Emission Strength"]
    p.set(strength, p.l("MULTIPLY", strength.links[0].from_socket,
                        p.l("MULTIPLY_ADD", gain, relief, 1)))
    return gain


def key_blind(length):
    """Cycles evaluates animated transforms and the bent spline inside the shutter."""
    for ob in bpy.data.collections["Blind"].all_objects:
        if ob.type in ("CURVE", "MESH"):
            ob.cycles.motion_steps = 3
    for step in range(4 * (SNAP20 - 1), 4 * length + 2):
        f = step / 4
        spring(f, SNAP20, UP20, SETTLE20)
        O["Blind hem"].keyframe_insert("location", index=2, frame=f)
        O["Holland"].keyframe_insert("scale", index=2, frame=f)
        for name in ("Roller", "Recoil"):
            O[name].keyframe_insert("rotation_euler", index=0, frame=f)
        for key in ("location", "rotation_euler"):
            O["Ring and pull"].keyframe_insert(key, frame=f)
        for knot in O["Blind cord"].data.splines[0].points:
            knot.keyframe_insert("co", frame=f)


def camera(view, f, screen=None):
    if view in WINDOW_VIEWS:

        def world(p):
            return V(b.SASH) + V((p[1], -p[0], p[2]))

        if view == "20":
            eye, aim, lens = push_tv(f)[:3] if screen else push20(f)
            focus = b.SASH[0] - 0.26 - eye.x
            if screen and f >= UP20:
                focus = (O["Phosphor"].matrix_world @ V((-0.037, 0.17, 0.946)) - eye).length
            return k.camera(view, eye, aim, lens, 8, focus)
        p, w, d, lens, stop = {
            "b_blind": ((0, -0.246, 2.257), 2.5, (-0.179, -1, 0.136), 41, 11),
            "b_roll": ((0, -0.139, 2.296), 2.241, (-0.116, -1, 0.202), 34, 11),
            "b_neighbour": ((0.003, 3.46, 1.348), 2.314, (0, -1, 0.014), 77, 13),
            "shaft": ((1.248, 2.34, 1.368), 1.32, (-0.51, -1, 0.19), 54, 11),
            "paper": ((-0.292, 3.09, 0.915), 0.79, (0.15, -1, 0.57), 44, 13),
            "sill": ((-0.536, -0.02, 0.791), 0.985, (-0.33, -1, 0.45), 54, 9),
            "b_view": ((0, 2.416, 1.522), 3.62, (0.018, -1, -0.038), 32, 11),
            "closed": ((0, -0.125, 1.503), 3.85, (-0.13, -1, 0.02), 20, 11),
            "pulley": ((-0.826, -0.016, 2.165), 0.472, (0.385, -1, -0.46), 52, 9),
            "cord": ((0.648, -0.185, 0.599), 0.664, (0.193, -1, 0.113), 49, 11),
            "b_tv": ((0.244, 3.359, 1.247), 1.108, (-0.218, -1, 0.068), 44, 10),
            "b_chair": ((-0.625, 3.35, 0.929), 2.28, (0.24, -1, 0.012), 27, 11),
            "b_lamp": ((0.889, 3.889, 1.421), 1.529, (-0.257, -1, 0.025), 35, 9),
        }[view]
        return frame(world(p), w, (d[1], -d[0], d[2]), lens, stop)

    if view in TABLE_VIEWS or view in (
        "16",
        "34",
        "b_mirror",
        "b_lipstick",
        "b_edge",
        "b_towel",
        "b_coat",
        "cards",
        "wig",
        "coat",
        "reverse",
        "cloth",
        "socket",
    ):
        if view == "16":
            # Travelling obliquely across the silver, losing the last letters
            # above the frame before coming to rest over the unsigned corner.
            t = ease(f, 1, SIGN)
            x = -0.624 + 1.58 * t
            z = 1.827 - 0.721 * t
            w = 1.136 - 0.559 * t
            args = ((x, 0, z), w, (-0.21 + 0.41 * t, -1, 0.046), 51, 6.3)
        elif view in ("34", "b_mirror"):
            t = ease(f, 1, SHOTS["34"]["frames"]) if view == "34" else 1
            args = (
                (0.092 * (1 - t), 0, 1.507),
                0.51 + 2.423 * t,
                (-0.17 * (1 - t), -1, 0.01),
                31 + 19 * (1 - t),
                8,
            )
        else:
            args = {
                "b_lipstick": ((-0.051, -0.005, 1.683), 1.126, (0.116, -1, 0.058), 68, 8),
                "b_edge": ((1.084, 0, 1.067), 0.485, (0.18, -1, 0.083), 55, 13),
                "b_towel": ((1.068, -0.756, 0.539), 0.958, (0.18, -1, 0.08), 59, 11),
                "b_coat": ((-0.486, -1.34, 0.66), 1.85, (0.48, -1, 0.39), 25, 11),
                "b_table": ((0, -0.327, 0.805), 3.09, (0, -1, 1), 38, 13),
                "handglass": ((-0.748, -0.484, 0.82), 0.55, (0.1, -1, 1.25), 51, 12),
                "coffee": ((0.533, -0.272, 0.84), 0.35, (-0.18, -1, 0.854), 53, 12),
                "perfume": ((-0.54, -0.223, 0.878), 0.38, (0.64, -1, 0.31), 53, 12),
                "tins": ((0.081, -0.25, 0.815), 0.435, (0.15, -1, 1.2), 54, 12),
                "paper_wads": ((-0.547, -0.486, 0.827), 0.316, (-0.12, -1, 0.825), 52, 12),
                "b_vanity": ((0, -0.31, 0.955), 2.884, (0.11, -1, 0.47), 37, 10),
                "puff": ((-0.324, -0.363, 0.841), 0.397, (0.27, -1, 0.65), 56, 13),
                "pot": ((-0.659, -0.315, 0.83), 0.279, (-0.38, -1, 0.63), 62, 14),
                "brush": ((0.316, -0.464, 0.814), 0.698, (-0.37, -1, 1.37), 62, 13),
                "cases": ((-0.214, -0.31, 0.832), 0.206, (0.164, -1, 0.29), 54, 14),
                "sticks": ((0.178, -0.437, 0.809), 0.305, (0.27, -1, 1.24), 52, 11),
                "grips": ((-0.076, -0.477, 0.797), 0.305, (0.19, -0.74, 1.6), 53, 14),
                "cards": ((-1.046, -0.013, 1.14), 0.643, (0.586, -1, 0.37), 39, 11),
                "glass": ((0.713, -0.399, 0.87), 0.275, (0.41, -1, 0.43), 62, 13),
                "wig": ((-1.107, -0.38, 1.07), 0.914, (-0.58, -1, 0.15), 55, 8),
                "coat": ((-0.458, -1.11, 0.62), 1.84, (0.4, -1, 0.067), 25, 10),
                "reverse": ((-0.191, -2.764, 1.31), 4.1, (0.04, 1, 0.011), 18, 8),
                "cloth": ((1.018, -0.54, 0.723), 1.02, (0.47, -1, 0.84), 47, 10),
                "socket": ((-0.612, -0.04, 2.091), 0.488, (0.38, -1, 0.153), 47, 10),
            }[view]
        return frame(V(b.VANITY) + V(args[0]), *args[1:])

    if view == "17":
        t = ease(f, 1, STOP)
        q = ease(f, TILT + 3, READ)
        aim = V((-2.507 + 2.37 * t, -0.78 + 0.52 * t, 1.13 + 0.031 * t)).lerp(
            V((0, -0.076, b.PLATE)), q
        )
        eye = V((-0.56 + 1.215 * t, -2.335 + 0.093 * t, 1.253)).lerp(V((0.186, -1.411, 1.444)), q)
        # M5 card 5. Keep the dome below the card on approach. Lead
        # the zoom with the tilt so the brass passes under the corner
        # before it comes back to the centre of the READ composition.
        cam = k.camera(view, eye, aim, (27 + 7 * t + 30 * q) * (0.96 + 0.04 * q), 6)
        cam.data.shift_x = -(9 * (1 - q) + 136 * ease(f, TILT + 1, 88) * (1 - ease(f, 88, READ))) / 1920
        cam.data.shift_y = (15 + 31 * (1 - ease(f, 28, STOP + 4))
                            + 321 * ease(f, TILT, 88) - 248 * ease(f, 88, READ)) / 1920
        return cam
    if view == "18":
        t = ease(f, 1, FILL)
        cam = k.camera(view, (-0.135 * (1 - t), -2.314 + 1.746 * t, 1.257), (0, 0.06, 1.257), 27, 14)
        # Clear the same corner as the door swings. Rejoin the original
        # projection before the photographic aperture fills the frame.
        cam.data.shift_x = -148 * (1 - ease(f, 4, 36)) / 1920
        return cam
    if view == "19":
        t = ease(f, 1, SHOTS[view]["frames"])
        return k.camera(
            view,
            (-1.136 + 0.44 * t, -2.313, 1.26),
            (-0.108 + 0.108 * t, -0.227 + 0.254 * t, 1.148),
            28,
            10,
        )

    return frame(
        *{
            "b_brick": ((1.222, -0.04, 2.1), 1.136, (-0.435, -1, -0.073), 51, 12),
            "b_rack": ((-3.315, -0.352, 0.921), 3.868, (0.786, -1, 0.089), 20, 12),
            "hamper": ((2.164, -0.36, 0.375), 1.724, (0.59, -1, 0.5), 39, 10),
            "board": ((-2.143, -0.054, 1.55), 1.353, (0.39, -1, -0.06), 49, 12),
            "copper": ((-0.884, -0.149, 0.597), 1.546, (0.29, -1, 0.12), 44, 10),
            "tools": ((-4.764, -0.285, 0.876), 3.21, (0.16, -1, 0.112), 22, 11),
            "b_corridor": ((-0.65, -1.21, 1.22), 5.31, (-1, -0.074, 0.027), 22, 11),
            "rail": ((-3.4, -0.32, 1), 3.4, (0.26, -1, 0.03), 21, 8),
            "pins": ((-3.11, -2.18, 1.1), 2.52, (0.45, 1, 0.15), 25, 9),
            "bucket": ((-1.254, -0.20, 0.65), 1.25, (0.25, -1, 0.31), 43, 8),
            "b_plate": ((0, -0.075, b.PLATE), 0.68, (0.15, -1, 0.08), 66, 14),
            "b_door": ((0, 0, 1.12), 4.89, (-0.13, -1, 0.03), 17, 11),
            "cage": ((1.17, -0.169, 2.041), 0.765, (-0.74, -1, -0.19), 53, 11),
            "junction": ((1.52, -0.119, 1.38), 0.611, (0.49, -1, 0.31), 58, 11),
            "brace": ((2.071, -2.09, 0.427), 1.813, (-0.52, 1, 0.23), 32, 12),
            "chairs": ((2, -0.394, 0.55), 2.34, (-0.43, -1, 0.16), 24, 11),
            "ramp": ((0, -0.072, 0.116), 1.432, (-0.593, -1, 0.318), 42, 11),
            "runner": ((0.6, -1.142, 0.02), 1.341, (-1, 0.08, 0.62), 29, 10),
            "handle": ((-0.435, -0.1, 0.945), 0.47, (0.47, -1, 0.28), 58, 14),
        }[view]
    )


def prepare(view):
    """Shared scene dressing for the camera and the clearance sweep."""
    if (
        view in ("34", "b_mirror", "16", "b_lipstick", "b_edge", "b_towel", "b_coat", "cloth", "coat")
        or view in TABLE_VIEWS
    ):
        b.fit_vanity(early=view not in ("34", "b_mirror"))
    if view in ("17", "18", "19", "b_plate", "b_door", "b_corridor"):
        passage(view)


def data_pass(scene):
    """Trace only the primary hit. Clear panes pass the ray without tinting UV."""
    r, cy = scene.render, scene.cycles
    r.use_compositing = r.use_motion_blur = False
    r.filter_size = 0.01
    r.dither_intensity = 0
    cy.use_denoising = cy.use_adaptive_sampling = False
    cy.max_bounces = 0
    scene.world.color = (0, 0, 0)
    scene.view_settings.exposure = 0
    # Keep Standard for display. Bypass its sRGB transfer for the data file.
    fmt = r.image_settings
    fmt.color_depth = "16"
    fmt.color_management = "OVERRIDE"
    fmt.view_settings.view_transform = "Raw"
    fmt.view_settings.exposure = 0
    black = b.paint("#000000")
    sh = g.Shader(black)
    sh.set(sh.tree.nodes["Material Output"].inputs[0], sh.node("Emission").outputs[0])
    sh.tree.nodes["Emission"].inputs["Strength"].default_value = 0
    for obj in scene.objects:
        if obj == O["Phosphor"]:
            continue
        if obj.type == "LIGHT" or obj.name.startswith(("Crown glass", "Old glass", "Dry wipe")):
            obj.hide_render = True
        else:
            for slot in obj.material_slots:
                slot.material = black


def render(opts):
    view = opts["shot"]
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Backstage bounce")
    scene.world.color = (0.16, 0.11, 0.13)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -1.65
    if "Rouge 16" in O and view not in WINDOW_VIEWS:
        scene.view_settings.exposure = -3.55
    r = scene.render
    r.engine = "CYCLES"
    r.threads_mode = "FIXED"
    r.threads = 16
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = map(int, opts.get("res", "1280x720").split("x"))
    r.resolution_percentage = 100
    if "border" in opts:
        # Pixel edges in the full frame, origin at top left. No lens changes.
        x, y, right, bottom = map(int, opts["border"].split(","))
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = x / r.resolution_x, right / r.resolution_x
        r.border_min_y, r.border_max_y = 1 - bottom / r.resolution_y, 1 - y / r.resolution_y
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
    reveal, screen = opts.get("reveal"), opts.get("screen")
    if reveal is not None and (view != "20" or reveal != "alpha" or screen is not None):
        raise ValueError("reveal=alpha is for 20 only and excludes screen=")
    length = TV_FRAMES if screen and view == "20" else SHOTS.get(view, {}).get("frames", 1)
    scene.frame_end = length
    last = 60 if view == "18" else length
    a, z = map(int, opts.get("frames", f"1:{last}").split(":"))
    frames = range(a, z + 1)
    if "picks" in opts:
        frames = (
            [1, CUES[view], FILL if view == "18" else length]
            if opts["picks"] == "cues"
            else list(map(int, opts["picks"].split(",")))
        )
    out = Path(opts["out"]).resolve()
    if not 1 <= min(frames) <= max(frames) <= length or (len(frames) > 1 and out.suffix == ".png"):
        raise ValueError("Invalid frames or path")
    if reveal:
        # Keep the approved opening and its bounced light. PNG stores straight alpha.
        b.screen_variant(O["Phosphor"], "white")
        r.image_settings.color_mode = "RGBA"
        density = holland_density()
        key_blind(length)
    if screen is not None:
        if view != "20" or screen not in ("black", "white", "uv"):
            raise ValueError("screen=white|black|uv is for 20 only")
        b.screen_variant(O["Phosphor"], screen)
        if screen == "uv":
            data_pass(scene)
    prepare(view)
    if view in TABLE_VIEWS and "White bounce" not in O:
        # Two small bounces off the lower surround for the cosmetics insert.
        for x, power in [(0.68, 1.7), (-0.23, 1.6)]:
            b.lamp(V(b.VANITY) + V((x, -0.14, 0.851)), power, "#ffead3", 0.042, shine=True)
        b.lamp(
            V(b.VANITY) + V((1.43, -0.64, 1.43)),
            18,
            "#ffdeae",
            0.41,
            V(b.VANITY) + V((0.73, -0.41, 0.864)),
        )
        # Pale bounce seen through the water but kept out of the silver.
        for x in (0.66, 0.758):
            ivory = b.paint("#ffe6ce", glow=9)
            sh = g.Shader(ivory)
            mix = sh.node("MixShader")
            sh.set(mix.inputs[0], sh.fade(sh.node("LayerWeight").outputs["Facing"]))
            sh.set(mix.inputs[1], sh.node("BsdfTransparent").outputs[0])
            sh.set(mix.inputs[2], sh.tree.nodes["Principled BSDF"].outputs[0])
            sh.set(sh.tree.nodes["Material Output"].inputs[0], mix.outputs[0])
            card = g.ball(
                "White bounce",
                V(b.VANITY) + V((x, -0.32, 0.888)),
                (0.022, 0.02, 0.118),
                ivory,
            )
            card.visible_camera = card.visible_diffuse = card.visible_glossy = card.visible_shadow = (
                False
            )
    if opts.get("preview") == "Door":
        b.lamp((-0.66, -1.47, 2.24), 112, "#ffdaac", 1.24, (0, 0, 1.22), True)
        b.lamp((1, -1.3, 1.52), 43, "#bec9ff", 0.85, (0, 0, 1), True)
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer), flush=True)
    for f in frames:
        path = (
            out
            if out.suffix == ".png"
            else out / (f"{view}_{f:03}.png" if view in SHOTS else view + ".png")
        )
        if (
            (len(frames) > 1 or screen or reveal)
            and path.exists() and path.stat().st_size
            and (view != "18" or path.with_name(path.stem + "_mask.png").exists())
        ):
            continue
        start = time.monotonic()
        scene.frame_set(f)
        if reveal:
            # By the time the hem moves, the field lies entirely inside the
            # cloth. Keep the room and trim on the wide shot, then let primary
            # rays through the opening reach transparent film. Secondary rays
            # still see all of the window and the apartment.
            moving = f >= SNAP20
            r.use_motion_blur = r.film_transparent = moving
            # A 45 degree shutter keeps the fast-moving ring legible.
            r.motion_blur_shutter = 0.125
            density.default_value = ease(f, 11, FILL20)
            for name in ("Sash", "Neighbour"):
                for ob in bpy.data.collections[name].all_objects:
                    if ob.type in ("MESH", "CURVE"):
                        ob.visible_camera = not moving
        action(view, f, "white" if reveal else screen)
        cam = camera(view, f, screen)
        if screen == "uv":
            cam.data.dof.use_dof = False
        path.parent.mkdir(parents=True, exist_ok=True)
        target = path.with_name("." + path.name) if screen or reveal else path
        r.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        if screen or reveal:
            target.replace(path)
        if view == "18":
            import subprocess

            subprocess.run(
                [
                    str(k.ROOT / ".venv/bin/python"),
                    str(k.ROOT / "blender/lib/gr_aperture.py"),
                    str(path),
                ],
                check=True,
            )
        print("Rendered", path, round(time.monotonic() - start, 3), "s", flush=True)
        bpy.data.cameras.remove(cam.data, do_unlink=True)


def load_set(view):
    global O
    bpy.ops.wm.read_factory_settings(use_empty=True)
    O = bpy.data.objects
    hall = view in HALL_VIEWS
    groups = (
        ["Door", "Hall", "Flats"]
        if hall
        else [n for n in b.parts() if n not in ("Door", "Hall", "Flats")]
    )
    if view in WINDOW_VIEWS:
        groups = ["Sash", "Blind", "Neighbour"]
    with bpy.data.libraries.load(str(b.LIB)) as (_, data):
        data.collections = groups
    for col in data.collections:
        bpy.context.scene.collection.children.link(col)


def main():
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    load_set(opts["shot"])
    if opts["shot"] in ("16", "34"):
        master = b.LIB.with_name(f"drag{opts['shot']}.png")
        if not master.exists():
            import subprocess
            subprocess.run([str(k.ROOT / ".venv/bin/python"), "-B",
                            str(k.ROOT / "blender/lib/gr_wax_strokes.py")], check=True)
        b.replace_deposit(int(opts["shot"]))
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
