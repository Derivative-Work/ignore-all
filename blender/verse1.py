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

LENGTH = {"8": 177, "9": 173, "9a": 256, "10": 123, "11": 70, "12": 115, "52": 62}
LIFT, TURN, LISTEN = 40, 72, 83
WORDS, WRITE, PLEASE, BOWL, BACK = 28, 61, 115, 189, 227
DROP, SLIDE, RELEASE, KNEES, FOLD, BOW, REST = 3, 30, 39, 47, 60, 70, 90
STRIKES = (12, 24, 36)
NAILS, CREAK = 19, 52
ROLL, EDGE, TIP, CUT = 6, 29, 38, 41
CUES = {"8": 89, "9": LISTEN, "9a": PLEASE, "10": KNEES, "11": STRIKES[-1], "12": CREAK, "52": CUT}
# Local mm of the sideshow. In the club the boards lie at z=.45 m.
ORIGIN = V((0.32, 3.51, 1.189))
TRAP = V((-1.53, 3.43, 0.45))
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


def scribble(j, t):
    x = -18 + t * (54 - 4 * sin(j * 7))
    a = 2 * pi * t * (10 + j * 0.65)
    # Asymmetric scratches with no alphabet or repeated glyphs.
    return V(
        (
            x + 1.4 * sin(a * 1.73),
            -163
            + j * 9
            + 1.58 * sin(a + 1.6 * cos(1.53 * a + j))
            + 1.49 * sin(a * 3.21 + j)
            + 0.6 * sin(a * 0.39),
            p.TABLE + 1.32,
        )
    )


RUNS = [(WORDS, WRITE - 4), (WRITE, PLEASE), (122, 151), (157, 181)]


def write(view, f):
    t = f if view == "9a" else 250 if view in ("10", "52") else 1
    tip = scribble(0, 0)
    for j, (a, b) in enumerate(RUNS):
        progress = min(1, max(0, (t - a) / (b - a)))
        if t >= a:
            tip = scribble(j, progress)
        elif j and RUNS[j - 1][1] < t:
            u = ease(t, RUNS[j - 1][1], a)
            tip = tip.lerp(scribble(j, 0), u) + Z * (4 * sin(pi * u))
        o = OBJ.get("Scratch %d" % j)
        if o:
            o.hide_render = progress == 0
            pts = o.data.splines[0].points
            for i, pt in enumerate(pts):
                pt.co = (*scribble(j, min(i / (len(pts) - 1), progress)), 1)
    tip.z += 4 * (1 - ease(t, WORDS - 6, WORDS)) + 4 * ease(t, 182, 188)
    return tip


def pose(view, f):
    rig = OBJ["Clerk"]
    bones = rig.pose.bones
    anchors = {}

    def bone(name, pos, r):
        b = bones[name]
        b.location = pos
        b.rotation_quaternion = r.to_quaternion()

    tip = write(view, f)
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
    slide = V((-209 * slip - 65 * drop, -129 * slip - 95 * drop, -739 * drop))
    pull = ease(fall, DROP, DROP + 6)
    control = V((0, 0, 529 + idle * 1.7 - 39 * pull - 46 * fold)) + slide
    swing = rot(0.035 * idle - 0.091 * pull, -0.027 * idle + 0.16 * pull, 0.025 * idle)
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
    slide = control - V((0, 0, 529 + idle * 1.7 - 39 * pull - 46 * fold))

    def hook(name):
        return control + swing @ (V(p.HOOKS[name]) - Z * 4)

    # The pitch and height of the cross also drive the shoulders and the pen lift.
    pitch = 0.062 + 0.21 * slip - 0.24 * drop + 0.94 * fold + 0.027 * settle - 0.18 * swing[2][1]
    trunk = rot(pitch, -0.45 * slip + 0.46 * drop, -0.22 * slip)
    hip = slide + V((0, 0, 159 - 25.7 * drop - 27.52 * fold + 1.3 * idle))
    bone("Coat", hip, trunk)
    neck = hip + trunk @ V((0, 0, 148))
    lift, turn, look, bow = (master[prop] for prop in ("lift", "turn", "look", "bow"))
    head = rot(
        0.27
        - 0.39 * lift
        + 0.097 * look
        + 0.2 * slip
        - 0.13 * drop
        + 0.37 * fold
        + 1.04 * bow
        + 0.061 * settle,
        -0.11 * turn - 0.17 * slip + 0.13 * drop + 0.018 * idle,
        0.04 - 0.35 * turn + 0.77 * look - 0.23 * slip,
    )
    bone("Head", neck, head)
    anchors["Head"] = neck + head @ V((0, 0, 138))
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
        target = V(master["nib"]) - p.TIP if s < 0 else V((58, -103, 247))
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
                    58 - 154 * ease(fall, 10, 23),
                    -103 - 99 * ease(fall, 9, 22),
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
                233.2 - 230 * off - 739 * tumble + 12 * sin(pi * coast) * exp(-6 * coast),
            )
        )
        tip = tip.lerp(travel, release)
        tip.z += 31 * sin(pi * release)
        delta = p.PEN_AXIS.lerp(V((-0.12, -0.99, 0)), release).normalized()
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
        if view in ("8", "10"):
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
        root.scale = (0.001,) * 3
        troupe = bpy.data.collections["Marionette"]
        bpy.context.scene.collection.children.link(troupe)
        for o in troupe.objects:
            if not o.parent:
                o.parent = root
        for j in range(len(RUNS)):
            g.cord(
                "Scratch %d" % j, [p.ZERO] * 181, 0.31, bpy.data.materials["Indian ink"]
            ).parent = root
        for name, label, pos in [
            ("Secretary", "Writing desk", p.ZERO),
            ("Fruit dish", "Fruit bowl", p.BOWL),
            ("Reservoir", "Inkpot", p.ZERO),
            ("Roll", "Solo", p.ZERO),
            ("Nib", "Barrel", p.ZERO),
        ]:
            if name != "Reservoir" or view != "52":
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
    t = (f - 1) / max(1, LENGTH.get(view, 2) - 1)
    if view in ("11", "12", "p_trap", "p_board"):
        return floor_camera(view, f)
    # lens, view width and a direction towards the camera in puppet space
    target, w, direction, lens, stop = {
        "8": ((-193, -90, 433), 1860, (0.08, -1, 0.083), 56, 4),
        "9": ((-37, -18, 348), 434, (0.36, -1, 0.037), 76, 9),
        "9a": ((66, -91, 316 - 4 * t), 659 - 123 * t, (-0.156 + 0.105 * t, -1, 0.34), 67, 16),
        "10": ((-8, -99, 266), 1220, (-0.31 - 0.41 * ease(f, 24, 55), -1, 0.19), 51, 12),
        "52": (
            (124 + 70 * ease(f, 6, 43), -163, 251 - 60 * ease(f, 18, 48)),
            711 - 194 * ease(f, 6, 48),
            (-0.28, -1, 0.18),
            67,
            11,
        ),
        "p_face": ((2, -32, 364), 278, (-0.22, -1, 0.015), 72, 14),
        "p_suit": ((0, -12, 224), 333, (-0.76, -1, 0.15), 67, 16),
        "p_hands": ((-9, -130, 254), 216, (-0.39, -1, 0.48), 66, 18),
        "p_bar": ((0, -61, 505), 387, (0.31, -1, 0.37), 69, 20),
        "p_tangerines": ((154, -158, 288), 269, (-0.16, -1, 0.42), 69, 18),
    }[view]
    if view == "10":
        t = ease(f, 28, 49)
        target = (
            -8 - 162 * ease(f, 6, 32) - 140 * t,
            -99 - 174 * t,
            266 - 804 * t - 81 * ease(f, 50, 77),
        )
        w -= 370 * ease(f, 43, 86)
    target = ORIGIN + V(target) * 0.001
    pos = target + V(direction).normalized() * (w * 0.001 * lens / 36)
    return k.camera(view, pos, target, lens, stop)


def main():
    global OBJ
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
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
        raise ValueError("Invalid range or output directory")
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
            else out / (f"{view}_{f:03}.png" if view in LENGTH else view + ".png")
        )
        if len(frames) > 1 and path.exists():
            continue
        start = time.monotonic()
        scene.frame_set(f)
        if view in ("11", "12", "p_trap", "p_board"):
            hammer(view, f)
        else:
            pose(
                {"p_hands": "9a", "p_suit": "8", "p_face": "9"}.get(view, view),
                {"p_hands": 93, "p_face": 57}.get(view, f),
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
                    o.location,
                    region,
                    0.034,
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
    hot = sh.fade(sh.math("MULTIPLY", 1.79, sh.distance(coords, (-0.067, -0.256, 0))))
    color = sh.node("MixRGB")
    sh.set(color.inputs[0], hot)
    sh.set(color.inputs[1], k.lin("#310f08"))
    sh.set(color.inputs[2], k.lin("#ff9439"))
    sh.set(b.inputs["Emission Color"], color.outputs[0])
    g.box("Foot of well", (-1.53, 3.43, 0.417), (0.792, 0.788, 0.001), m)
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
    if view == "12":
        from random import Random

        dust = Random(g.seed)
        m = g.material("key", rough=0.84, glow=1.15)
        for i in range(97):
            a = g.ball("Mote %d" % i, p.ZERO, (dust.uniform(0.39, 1.37),) * 3, m)
            a.parent = root
            a["path"] = (
                dust.uniform(-373, 373),
                dust.uniform(-402, -347),
                dust.uniform(0, 31),
                dust.uniform(60, 263),
                dust.uniform(-56, 55),
            )


def hammer(view, f):
    raising = view == "12"
    t = f if raising else 0
    creak = ease(t, CREAK - 3, CREAK + 19)
    wag = sin((t - CREAK) * 0.39) * exp(-max(0, t - CREAK) / 19) * ease(t, CREAK, CREAK + 6)
    OBJ["Hatch"].rotation_euler.x = -0.082 * creak - 0.007 * wag
    plank = OBJ["Pine"]
    # The first nail has caught. A wedge of daylight opens at the far end.
    drive = sum(ease(f, hit - 2, hit) for hit in STRIKES) if view == "11" else 3
    rise = 3 - drive
    r = rot(0.39 * creak + 0.058 * wag, -0.09 * creak - 0.034 * wag - 0.004 * rise, 0.014)
    pos = V((0, p.PLANK_Y, 4.17 + rise * 2.33 + 165 * creak + 24 * wag))
    place(plank, pos, r)
    if view == "p_trap":
        plank.hide_render = True
    for i, (x, y) in enumerate(p.NAIL_XY):
        pull = ease(t, NAILS + i * 3, CREAK + 3 * i)
        height = p.THICK + 2.15 + pull * (50 + 3 * i) + (rise * 14 if i == 3 else 0)
        nail = OBJ["Nail %d" % i]
        nail.hide_render = view == "p_trap"
        place(nail, (x, y, height), rot(0.04 * i * pull, 0.08 * (i - 2) * pull, 0.17))
    if view == "11":
        end = STRIKES[-1]
        # At contact the hammer face and the struck ferrule share a plane.
        if f <= end:
            phase = f % 12
            up = ease(phase, -6 if f < STRIKES[0] else 0, 7) * (1 - ease(phase, 7, 12))
        else:
            up = 0.26 * ease(f, end, end + 5) + 0.52 * ease(f, end + 6, end + 24)
        pivot = V((252, 0, 65))
        strike = pos + r @ (nail.location + V((0, 0, 2)))
        swing = rot(0, 0.74 * up, 0.04 * up)
        place(
            OBJ["Claw"], strike + r @ (pivot - swing @ pivot + V((0, 44 * up, 38 * up))), r @ swing
        )
    b = bpy.data.materials["Understage"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Strength"].default_value = 2.8 * creak
    b.inputs["Base Color"].default_value = k.lin("#130b0f")
    for i in range(2):
        bpy.data.lights["Leak %d" % i].energy = 0.43 * creak
    if raising:
        for i in range(97):
            mote = OBJ["Mote %d" % i]
            x, y, delay, h, drift = mote["path"]
            age = min(1, max(0, (t - CREAK - delay) / 56))
            mote.hide_render = not 0 < age < 1
            mote.location = (x + age * drift + 8 * sin(8 * age + i), y - 27 * age, age * h + 8)
            mote.scale = (1.27 * sin(age * pi) ** 0.54 * (1 + 0.41 * sin(i)),) * 3


def floor_camera(view, f):
    target, w, d, lens, stop = {
        "11": ((0.105, -0.124, 0.07), 1.76, (0.12, -1, 1.43), 59, 10),
        "12": ((0.0, -0.146, 0.17), 1.55, (-0.17, -1, 0.218), 57, 9),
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
