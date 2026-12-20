"""The two theatres, in metres. Shop elevations are drawn facing local -Y."""

import json
from math import pi, sin, cos, tau, atan2
from random import Random

import bpy
from mathutils import Vector, Matrix
import gr_kit as g
from gr_kit import (
    box,
    ball,
    rod,
    cord,
    ring,
    lathe,
    solid,
    roundel,
    surface,
    face_frame,
    rounded_path,
    Shader,
    repeat_mesh,
)
import sr_kit as k

library = g.library.with_name("street.blend")
SIGNS = json.loads((k.ROOT / "config/signs.json").read_text())
CLUB = (9.24, -5.55, 0)
ANGLE = 1.029
APEX = (17.56, 6.15, 0)
WING = 10.4
BEND = 0.291
SMOKED_OPAL = "#272338"
SIDES = (-1, 1)
rng = Random(g.seed)

# All times are local, one-based film frames.
STRIKES = (3, 7, 11)
LAST_TUBE, DOWNBEAT = 14, 32
CHASE, OPENED, MONDAY, FULL = 50, 58, 73, 80
LENGTH = {"2": 79, "26": 95, "41": 94, "3": 69}


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def circuits(view, f, rival="dark"):
    state = {}
    for i in range(3):
        if view != "2" or f >= DOWNBEAT:
            gain = 1
        elif f >= LAST_TUBE:
            gain = 0.72 + 0.28 * ease((f - LAST_TUBE) / (DOWNBEAT - LAST_TUBE))
        else:
            gain = next(
                (p for start, p in zip(STRIKES, (0.55, 0.88, 1)) if start <= f < start + 2 and i < 2), 0
            )
        state[f"gas{i}"] = gain
    state["club"] = sum(state.values()) / 3
    if view == "26":
        edge = float(f >= CHASE)
        top = (0.47 + 0.53 * ease((f - OPENED) / 5)) if f >= OPENED else 0
        lower = (0.45 + 0.55 * ease((f - MONDAY) / (FULL - MONDAY))) if f >= MONDAY else 0
    else:
        edge = top = lower = float(
            view in ("s_rival", "booth") or (view != "s_rival_dark" and rival == "lit")
        )
    state.update(edge=edge, upper=top, lower=lower, steady=1)
    for i in range(4):
        phase = (i - (f - 1) // 3) % 4
        state[f"chase{i}"] = (1, 0.6, 0.095, 0.21)[phase]
        state[f"race{i}"] = edge * (1, 0.42, 0.045, 0.14)[(i - (f - CHASE) // 2) % 4]
    return state


def animate(view, frame, rival="dark"):
    if rival not in ("lit", "dark"):
        raise ValueError("rival=lit or rival=dark")
    gains = circuits(view, frame, rival)
    for m in bpy.data.materials:
        if "feed" in m:
            m.node_tree.nodes["Dimmer"].outputs[0].default_value = gains[m["feed"]]
        if "steam" in m:
            m.node_tree.nodes["Updraft"].outputs[0].default_value = frame / 24
    for lamp in bpy.data.lights:
        if "feed" in lamp:
            lamp.energy = lamp["watts"] * gains[lamp["feed"]]
    for obj in bpy.data.objects:
        if "swing" in obj:
            obj.rotation_euler.x = 0.034 * sin(frame * 0.087 + obj["swing"])


def paint(name, colour, rough=0.36, metal=0):
    m, p = k._principled("Street " + name)
    p.inputs[0].default_value = k.lin(colour) if colour.startswith("#") else k.col(colour)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


def worn(role, scale, rough, metal=0, depth=0.00028, grain=(1, 1, 1)):
    m = g.finish(role, scale, rough, metal, grain)
    m.name = "Street " + role
    m.node_tree.nodes["Bump"].inputs["Distance"].default_value = depth
    return m


def current(m, feed, colour, watts, edge=None):
    """Keep bright practicals in reflections. Area sources supply their diffuse throw."""
    sh = Shader(m)
    p = sh.tree.nodes["Principled BSDF"]
    m.cycles.emission_sampling = "NONE"
    m["feed"] = feed
    level = sh.node("Value", name="Dimmer").outputs[0]
    sh.set(p.inputs["Emission Strength"], sh.math("MULTIPLY", level, watts))
    if edge:
        ramp = sh.node("ValToRGB")
        sh.set(ramp.inputs[0], sh.node("LayerWeight").outputs["Facing"])
        for key, c, stop in zip(ramp.color_ramp.elements, (colour, edge), (0.035, 0.33)):
            key.position, key.color = stop, k.lin(c)
        sh.set(p.inputs["Emission Color"], ramp.outputs[0])
    else:
        sh.set(p.inputs["Emission Color"], k.lin(colour))
    return m


def finishes():
    global gold, bronze, steel, rubber, noir, lacquer, porcelain, oxide, enamel, wire, tubes, glass
    gold = worn("gold", 81, 0.236, 0.81, 0.00017, (1, 1, 5))
    bronze = worn("brass", 53, 0.345, 0.68)
    steel = worn("chrome", 125, 0.19, 0.94, 0.000085, (1, 2, 9))
    rubber = worn("ink", 194, 0.61)
    noir = paint("Japanned iron", "#171426", 0.27, 0.5)
    lacquer = paint("Burgundy", "#870e1a", 0.236, 0.23)
    porcelain = worn("ivory", 98, 0.26, depth=0.000082)
    oxide = worn("walnut", 103, 0.75)
    enamel = worn("midnight", 31, 0.26, 0.24, 0.00031)
    wire = paint("Lead", "#423a49", 0.38, 0.54)
    glass = g.crystal(1.5, rough=0.016)
    tubes = [
        current(paint("Ruby", "#b74b42", 0.19), f"gas{i}", "#ff8167", 26, "#ff0802") for i in range(3)
    ]
    tubes += [
        current(paint("Warm outline", "#c8bdd0", 0.18), "gas1", "#ffe7a3", 13, "#ff8d28"),
        current(paint("Cherry", "#887985", 0.24), "upper", "#ff6442", 24, "#ff0305"),
        current(paint("Pearl", "#948798", 0.24), "upper", "#fff5e0", 16, "#ffc478"),
    ]


def local(point, angle=ANGLE, origin=CLUB):
    return Vector(origin) + Matrix.Rotation(angle, 3, "Z") @ Vector(point)


def panel(name, path, y, depth, mat, bevel=0.001):
    o = solid(name, (0, y, 0), path, depth, mat, bevel)
    o.rotation_euler.x = pi / 2
    return o


def vertical_ring(x, y, z, r, b, m):
    o = ring((x, y, z), r, b, m)
    o.rotation_euler.x = pi / 2
    return o


def fastening(x, y, z, r=0.009, rust=False, metal=None):
    if rust:
        a = rng.uniform(0.015, 0.106)
        path = [(x + r * (1 - i * 0.09) * rng.uniform(0.5, 1.75), z - i * a / 10) for i in range(11)]
        path += [
            (x - r * 0.25, z - a * 0.67),
            (x - r * 0.8, z - a * 0.29),
            (x - r * 1.6, z + r),
            (x + r * 0.7, z + r),
        ]
        panel("Run from bolt", path, y - 0.00019, 0.00036, oxide, 0)
        rod((x, y, z), (x, y - 0.001, z), r * 1.38, oxide)
    rod((x, y, z), (x, y - 0.003, z), r, metal or steel)
    a = rng.random() * pi
    slot = box("Screw slot", (x, y - 0.0031, z), (1.56 * r, 0.0005, 0.21 * r), rubber)
    slot.rotation_euler.y = a


# Plotter strokes in cap-height units. Extra strokes terminate behind the main run.
BENDS = {
    "T": [[(0, 1), (0.74, 1)], [(0.37, 0.98), (0.37, 0)]],
    "H": [[(0, 0), (0, 1)], [(0.67, 0), (0.67, 1)], [(0.02, 0.5), (0.65, 0.5)]],
    "E": [[(0.62, 1), (0, 1), (0, 0), (0.62, 0)], [(0.02, 0.5), (0.52, 0.5)]],
    "G": [
        [
            (0.71, 0.82),
            (0.6, 1),
            (0.18, 1),
            (0, 0.81),
            (0, 0.19),
            (0.18, 0),
            (0.57, 0),
            (0.72, 0.16),
            (0.72, 0.45),
            (0.4, 0.45),
        ]
    ],
    "L": [[(0, 1), (0, 0), (0.56, 0)]],
    "A": [[(0, 0), (0.36, 1), (0.41, 1), (0.77, 0)], [(0.15, 0.34), (0.62, 0.34)]],
    "S": [
        [
            (0.65, 0.85),
            (0.54, 1),
            (0.15, 1),
            (0, 0.87),
            (0, 0.66),
            (0.16, 0.55),
            (0.52, 0.46),
            (0.66, 0.34),
            (0.66, 0.14),
            (0.51, 0),
            (0.13, 0),
            (0, 0.16),
        ]
    ],
    "R": [
        [(0, 0), (0, 1), (0.48, 1), (0.66, 0.87), (0.66, 0.62), (0.5, 0.49), (0.04, 0.49)],
        [(0.34, 0.46), (0.7, 0)],
    ],
    "O": [
        [
            (0.4, 0),
            (0.54, 0),
            (0.73, 0.22),
            (0.73, 0.78),
            (0.54, 1),
            (0.18, 1),
            (0, 0.78),
            (0, 0.22),
            (0.18, 0),
            (0.36, 0),
        ]
    ],
    "M": [[(0, 0), (0, 1), (0.42, 0.36), (0.84, 1), (0.84, 0)]],
}


def tube_run(points, circuit, height=0.057, loop=False, detail=True):
    """Both electrodes turn 180 degrees towards the pan under opaque stop-off."""
    path = [Vector((x, -height, z)) for x, z in points]
    tube = cord("12 mm glass", path, 0.006, tubes[circuit], loop)
    tube.data.bevel_resolution = 6 if detail else 3
    if not detail:
        return
    if circuit < 3:
        # Red enamel stroke behind the tube catches the glow along the bend.
        red = channels[circuit]
        trace = cord("Ruby channel", [(p.x, 0.009, p.z) for p in path], 0.024, red, loop)
        trace.data.bevel_resolution = 6
    if not loop:
        for end, adjacent in ((0, 1), (-1, -2)):
            p = path[end]
            v = (p - path[adjacent]).normalized()
            turn = [
                p + 0.014 * (sin(a) * v + Vector((0, 1 - cos(a), 0)))
                for a in [j * pi / 24 for j in range(25)]
            ]
            q = turn[-1]
            cord("Blockout", turn + [q - 0.044 * v], 0.0061, rubber).data.bevel_resolution = 5
            rod(q - 0.032 * v, q - 0.053 * v, 0.0077, steel)
            rod(q - 0.05 * v, q - 0.088 * v, 0.0102, rubber)
            for d in (0.053, 0.059, 0.082):
                rod(q - d * v, q - (d + 0.002) * v, 0.0118, noir)
            x, y, z = q - 0.088 * v
            cord(
                "High tension",
                [
                    (x, y, z),
                    (x - 0.015 * v.x, y + 0.004, z - 0.015 * v.z),
                    (x - 0.025 * v.x, 0, z - 0.025 * v.z),
                ],
                0.004,
                rubber,
            )
    length = 0
    next_clip = 0.153 if not loop else 0.1
    for a, b in zip(path, path[1:] + path[:1] if loop else path[1:]):
        length += (b - a).length
        while length >= next_clip:
            p = b - (length - next_clip) * (b - a).normalized()
            x, y, z = p
            rod((x, 0, z), (x, -0.012, z), 0.014, steel)
            rod((x, -0.012, z), (x, y + 0.006, z), 0.0085, glass)
            for depth in (-0.016, y + 0.008):
                rod((x, depth, z), (x, depth - 0.004, z), 0.011, glass)
            v = (b - a).normalized()
            normal = Vector((v.z, 0, -v.x))
            cord(
                "Spring tie",
                [
                    p + 0.007 * (cos(t) * normal + Vector((0, -sin(t), 0)))
                    for t in [j * tau / 24 for j in range(25)]
                ],
                0.00135,
                steel,
            )
            next_clip += 0.264


def neon():
    global channels
    channels = [current(paint("Ruby backing", "#77131b"), f"gas{i}", "#ff0803", 0.54) for i in range(3)]
    z = 4.73

    def silhouette(d):
        half = [
            (0, 0.635 - d),
            (2.65 - d, 0.635 - d),
            (2.65 - d, 0.495 - d),
            (2.94 - d, 0.495 - d),
            (2.94 - d, 0.33 - d),
            (3.14 - d, 0.33 - d),
            (3.14 - d, -0.33 + d),
            (2.94 - d, -0.33 + d),
            (2.94 - d, -0.495 + d),
            (2.65 - d, -0.495 + d),
            (2.65 - d, -0.635 + d),
            (0, -0.635 + d),
        ]
        return rounded_path(
            [(s * x, z + h) for s in (-1, 1) for x, h in half[::(-s)] if x], 0.115, True, 18
        )

    panel("Sign pan", silhouette(0), 0.116, 0.221, lacquer, 0.012)
    panel("Porcelain enamel", silhouette(0.03), 0.006, 0.012, enamel, 0.004)
    tube_run(silhouette(0.079), 3, 0.039, True)
    cord("Rolled trim", [(x, -0.009, h) for x, h in silhouette(0.029)], 0.012, gold, True)
    for i in range(-7, 8):
        for s in SIDES:
            fastening(i * 0.348, -0.001, z + s * 0.447, 0.010, True)
    for side in SIDES:
        for i in range(3):
            tube_run(
                [
                    (side * 2.55, z + (i - 1) * 0.14),
                    (side * (2.97 - 0.18 * abs(i - 1)), z + (i - 1) * 0.14),
                ],
                i,
            )
    letters = SIGNS["club_neon"]["text"]
    widths = [
        max(x for segment in BENDS[ch] for x, _ in segment) if ch != " " else 0.29 for ch in letters
    ]
    dx = 4.83 / (sum(widths) + 0.196 * (len(widths) - 1))
    x = -2.415
    group = 0
    for ch, w in zip(letters, widths):
        if ch == " ":
            group += 1
        else:
            for stroke in BENDS[ch]:
                cut = 0.16 if ch in "OSG" else 0.055 if ch == "R" else 0.031
                tube_run(
                    rounded_path([(x + dx * u, z + 0.662 * (v - 0.5)) for u, v in stroke], cut), group
                )
        x += dx * (w + 0.196)
    for s in SIDES:
        x = s * 2.35
        box("Transformer", (x, 0.316, z), (0.46, 0.23, 0.39), wire, 0.022)
        box("Lid", (x, 0.43, z), (0.48, 0.04, 0.403), steel, 0.012)
        for i in range(6):
            box("Louvre", (x, 0.452, z + 0.041 * i - 0.12), (0.32, 0.013, 0.016), noir, 0.005)
        for j in SIDES:
            rod((x + 0.128 * j, 0.33, z + 0.18), (x + 0.128 * j, 0.33, z + 0.261), 0.031, porcelain)
            cord(
                "Cable",
                rounded_path(
                    [
                        (x + 0.128 * j, 0.33, z + 0.26),
                        (x + 0.137 * j, 0.33, z + 0.41),
                        (x + 0.293 * j, 0.27, z + 0.51),
                        (x + 0.37 * j, 0.23, z + 0.34),
                        (x + 0.4 * j, 0.18, z + 0.12),
                    ],
                    0.12,
                ),
                0.009,
                rubber,
            )
        box("Sign post", (x, 0.185, 4.184), (0.078, 0.093, 0.41), noir, 0.008)


def lamp(loc, target, size, watts, colour, feed="steady", reflection=False):
    data = bpy.data.lights.new("Street light", "AREA" if target else "POINT")
    o = g.attach(bpy.data.objects.new("Pool", data))
    data["feed"], data["watts"] = feed, watts
    data.color = k.lin(colour)[:3]
    o.location = loc
    o.visible_glossy = o.visible_transmission = reflection
    if target:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        data.shape = "RECTANGLE"
        data.size, data.size_y = size
    else:
        data.shadow_soft_size = size
    return o


def lighting():
    lamp((9.97, -6.92, 2.27), (7.22, -5.42, 1.24), (0.136, 1.81), 72, "#ffdd9c", reflection=True)
    lamp((10.18, -3.39, 2.02), (7.22, -5.52, 1.34), (0.256, 1.69), 79, "#ffca77", reflection=True)
    lamp((10.68, -5.76, 2.41), (12.42, -9.42, -0.13), (2.37, 0.61), 356, "#ff993d")
    lamp((9.77, -5.78, 3.91), (11.8, -8.09, -0.16), (4.34, 0.119), 186, "#ff2406", "club", True)
    lamp((16.48, -5.61, 5.9), (19.61, -1.44, 3.2), (2.1, 2.2), 539, "#6387ff", reflection=False)
    lamp((14.68, -7.65, 3.12), (20.73, 1.68, 3.15), (0.43, 3.37), 272, "#ffc16b", reflection=True)
    lamp((14, 1.75, 4.68), (14, -6.51, 0), (6.711, 1.1), 954, "#1c49ff")
    lamp((10.67, -6.06, 2.81), (13, -9.68, 0), (1.81, 0.11), 124, "#ff1808", "club", True)
    lamp((13, -4, 12), (7, -4, 4), (13, 9), 2450, "#648aff")
    lamp((13, 3, 10), (21, 4, 3), (13, 7), 2150, "#678cff")
    lamp((15.33, 13.19, 5.83), (19.68, 13.93, 3.6), (3.9, 2.07), 532, "#4169ff", reflection=True)
    lamp(local((0, -0.32, 4.77)), local((0, 0, 4.77)), (5, 0.45), 215, "#ff1007", "club")
    lamp(local((0, -0.18, 4.34)), local((0, -3, 0.1)), (5, 0.6), 280, "#ff1608", "club")
    lamp((8.97, -4.9, 2.6), (7, -5.3, 0.7), (2.4, 1.45), 490, "#ffbf69")
    lamp((9.38, -4.56, 2.5), (11, -5.5, 0), (3, 1), 210, "#ffab51")
    lamp((10.2, -4, 5.6), (7, -4, 6), (5, 2), 928, "#ff0905", "club")


def assets():
    return {
        "Upper": (upper, (0, 0, 0), 0),
        "Block": (block, (0, 0, 0), 0),
        "Furniture": (furniture, (0, 0, 0), 0),
        "Road": (road, (0, 0, 0), 0),
        "Steam": (steam, (0, 0, 0), 0),
        "Rival": (rival, (0, 0, 0), 0),
        "Front": (front, (7, 0, 0), pi / 2),
        "Posters": (posters, (0, 0, 0), 0),
        "Doors": (doors, (7.17, -5.55, 0), pi / 2),
        "Canopy": (canopy, (0, 0, 0), 0),
        "Board": (board, CLUB, ANGLE),
        "Neon": (neon, CLUB, ANGLE),
        "Light": (lighting, (0, 0, 0), 0),
    }


def load():
    with bpy.data.libraries.load(str(library)) as (_, data):
        data.collections = ["Avenue"]
    bpy.context.scene.collection.children.link(data.collections[0])


def opal(feed):
    m = current(
        paint("Opal", SMOKED_OPAL if feed != "steady" else "#dab993", 0.29),
        feed,
        "#ffeed3" if feed != "steady" else "#ffdfa2",
        4.15 if feed != "steady" else 3.48,
    )
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    xyz = sh.node("SeparateXYZ")
    sh.set(xyz.inputs[0], sh.node("TexCoord").outputs["Generated"])
    # The tube inside the cabinet is brightest along the middle of the panel.
    x, z = [
        sh.math("POWER", sh.math("ABSOLUTE", sh.math("MULTIPLY_ADD", xyz.outputs[i], 2, -1)), 8)
        for i in (0, 2)
    ]
    falloff = sh.math("SUBTRACT", 1, sh.math("MULTIPLY", 0.27, sh.math("MAXIMUM", x, z)))
    sh.set(
        b.inputs["Emission Strength"],
        sh.math("MULTIPLY", falloff, b.inputs["Emission Strength"].links[0].from_socket),
    )
    return m


def typecase(spec, finish):
    font = bpy.data.fonts.load(
        str(k.ROOT / "remotion/public/fonts" / spec["font"]), check_existing=True
    )
    letters = {}
    for ch in sorted(set("".join(spec["lines"])) - {" "}):
        data = bpy.data.curves.new("Sort", "FONT")
        data.body, data.font = ch, font
        data.resolution_u = 12
        data.extrude = 0.016
        data.bevel_depth = 0.0027
        data.bevel_resolution = 2
        obj = g.attach(bpy.data.objects.new("Block", data))
        letters[ch] = obj
    bpy.context.view_layer.update()
    glyphs = {}
    for ch, obj in letters.items():
        bounds = list(zip(*obj.bound_box))
        d = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        width = max(bounds[0]) - min(bounds[0])
        d.transform(Matrix.Translation((-min(bounds[0]) - width / 2, -min(bounds[1]), 0)))
        d.materials.append(finish)
        glyphs[ch] = d, width, max(bounds[1]) - min(bounds[1])
        bpy.data.objects.remove(obj, do_unlink=True)
    return glyphs


def board(width=6, bottom=2.88, pitch=0.597, rival=False):
    spec = SIGNS["rival_board" if rival else "club_board"]
    # The newer house has die-cut foil pressed flush against smoked glass.
    # Without backlight it takes the same reflections, keeping the bill a surprise.
    glyphs = typecase(spec, paint("Letter", SMOKED_OPAL if rival else "#231d30", 0.29))
    trim = steel if rival else gold
    case = enamel if rival else lacquer
    box(
        "Display case", (0, 0.135, bottom + pitch), (width + 0.13, 0.26, 2 * pitch + 0.136), case, 0.039
    )
    face_frame(0, -0.018, bottom + pitch, width + 0.024, 2 * pitch + 0.029, 0.065, trim, 0.087)
    face_frame(0, -0.055, bottom + pitch, width - 0.042, 2 * pitch - 0.029, 0.015, noir)
    shadow = current(paint("Letter shadow", "#24202b"), "steady", "#ffcd83", 0.6)
    carrier = g.crystal(1.47, rough=0.019)
    carrier.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.092
    for j, line in enumerate(spec["lines"]):
        z = bottom + pitch * (1.5 - j)
        feed = ("upper", "lower")[j] if rival else "steady"
        box("Diffuser", (0, 0.001, z), (width, 0.03, pitch - 0.004), opal(feed), 0.006)
        gap = 0.106
        spans = [glyphs[c][1] if c != " " else 0.292 for c in line]
        sy = pitch * (0.742 if not j else 0.715) / glyphs["T"][2]
        sx = (width * (0.64 if not j else 0.9)) / (sum(spans) + gap * (len(line) - 1))
        x = -sx * (sum(spans) + gap * (len(line) - 1)) / 2
        for c, span in zip(line, spans):
            x += sx * span / 2
            if c != " ":
                d, w, h = glyphs[c]
                base = z - sy * glyphs["T"][2] / 2 + rng.uniform(-0.008, 0.008)
                skew = rng.uniform(-0.016, 0.016)
                letter = g.attach(bpy.data.objects.new("Changeable letter", d))
                letter.location = (x, -0.01453 if rival else -0.039, base)
                letter.scale = (sx, sy, 0.028 if rival else 0.65)
                letter.rotation_euler = (pi / 2, skew, 0)
                if not rival:
                    box(
                        "Clear slide",
                        (x, -0.025, z),
                        (sx * w + 0.027, 0.006, pitch - 0.015),
                        carrier,
                        0.002,
                    )
                    back = repeat_mesh(letter, (x + 0.008, -0.015, base - 0.012))
                    back.scale = (sx * 1.025, sy * 1.015, 0.041)
                    back.rotation_euler = letter.rotation_euler
                    back.material_slots[0].link = "OBJECT"
                    back.material_slots[0].material = shadow
                for side in SIDES:
                    box(
                        "Rail clip",
                        (x, -0.024, z + side * pitch * 0.474),
                        (0.028, 0.021 if rival else 0.017, pitch * 0.064),
                        wire,
                        0.003,
                    )
            x += sx * (span / 2 + gap)
    for j in range(3):
        z = bottom + pitch * j
        box("Runner", (0, -0.031, z), (width, 0.048, 0.019), wire, 0.005)
        for s in SIDES:
            box("Lip", (0, -0.049, z + 0.01 * s), (width, 0.014, 0.009), trim, 0.003)
        for i in range(-4, 5):
            fastening(i * width * 0.116, -0.056, z, 0.0065, metal=trim)
    for s in SIDES:
        for i in range(5):
            fastening(s * (width / 2 + 0.012), -0.062, bottom + pitch * i / 2, 0.009, metal=trim)


def component(name, builder, *args):
    """Keep a stocked fitting off the stage. Instance it with g.place."""
    if name not in bpy.data.collections:
        parent = g.current
        group = g.group(name)
        builder(*args)
        bpy.context.scene.collection.children.unlink(group)
        g.current = parent
    return name


def bulb(index, rival):
    feed = ("race" if rival else "chase") + str(index)
    m = current(paint("Frosted lamp", "#928280", 0.23), feed, "#ffcb73", 20, "#ff8422")
    lathe(
        "Glazed socket",
        (0, 0, 0),
        [
            (0.015, 0),
            (0.02, 0.002),
            (0.021, 0.007),
            (0.018, 0.01),
            (0.016, 0.017),
            (0.017, 0.02),
            (0.017, 0.024),
            (0.013, 0.025),
        ],
        porcelain,
        24,
    )
    lathe(
        "Screw cap",
        (0, 0, 0),
        [
            (0.013, 0.024),
            (0.014, 0.025),
            (0.013, 0.027),
            (0.014, 0.028),
            (0.013, 0.03),
            (0.014, 0.031),
            (0.012, 0.033),
        ],
        bronze,
        24,
    )
    profile = [(0.011, 0.032), (0.012, 0.036), (0.016, 0.041)]
    for i in range(16):
        a = -1 + (pi / 2 + 1) * i / 15
        profile.append((0.029 * cos(a), 0.067 + 0.029 * sin(a)))
    lathe("Round lamp", (0, 0, 0), profile, m, 28 if rival else 48)


def globe(point, index, rival=False, front=False):
    name = component(("Race" if rival else "Chase") + str(index % 4), bulb, index % 4, rival)
    lamp = g.place(name, point)
    lamp.rotation_euler.x = pi / 2 if front else pi


def canopy():
    corners = [(7.05, -8.54), (7.63, -8.54), (11.03, -2.89), (11.03, -1.31), (7.05, -1.31)]
    edge = rounded_path(corners, 0.23, True, 18)
    solid("Soffit", (0, 0, 2.727), edge, 0.214, bronze, 0.016)
    for z, r, m in [
        (2.635, 0.022, gold),
        (2.674, 0.014, noir),
        (2.706, 0.018, gold),
        (2.768, 0.036, lacquer),
        (2.81, 0.018, gold),
        (2.843, 0.025, bronze),
    ]:
        cord("Continuous ogee", [(x, y, z) for x, y in edge], r, m, True)
    box("South return", (7.384, -8.173, 3.46), (0.538, 0.124, 1.227), lacquer, 0.032)
    for i in range(30):
        y = -8.18 + 0.229 * i
        limit = min(10.91, 7.44 + (y + 8.54) * 0.602)
        if limit < 7.58:
            continue
        box("Pressed panel", ((limit + 7.32) / 2, y, 2.616), (limit - 7.32, 0.223, 0.014), gold, 0.005)
        for j in range(int((limit - 7.55) / 0.218)):
            globe((limit - 0.339 - j * 0.218, y, 2.61), i + j)
    for j in range(2):
        for i in range(49):
            globe(local(((i - 24) * 0.129, -0.099 + 0.099 * j, 2.612)), i + j)
    # Northern return and chrome ribs.
    for x, y, w, angle in [(10.78, -2.15, 1.54, pi / 2), (9.04, -1.46, 3.93, pi)]:
        box("Canopy return", (x, y, 3.456), (w, 0.205, 1.222), lacquer, 0.054, angle)
        for i in range(7):
            p = local((0, -0.102, 2.967 + 0.159 * i), angle, (x, y, 0))
            box("Fluting", p, (w, 0.048, 0.044), gold, 0.018, angle)
            if i % 2 == 1:
                cord(
                    "Ruby return",
                    [
                        local((s * (w / 2 - 0.045), -0.145, 2.968 + 0.159 * i), angle, (x, y, 0))
                        for s in SIDES
                    ],
                    0.011,
                    tubes[0],
                )
    for y, pier in ((-2.64, -2.99), (-1.6, -0.61)):
        start, end = Vector((10.78, y, 3.95)), Vector((7.19, pier, 6.03))
        rod(start, end, 0.031, noir)
        for t in (0.08, 0.74, 0.86):
            rod(start.lerp(end, t), start.lerp(end, t + 0.044), 0.058, bronze)
        box("Anchor", (7.145, pier, 6.03), (0.17, 0.269, 0.39), wire, 0.018)
        box("Cleat", (10.78, y, 4.019), (0.27, 0.085, 0.189), bronze, 0.012)


def leaf(x, side):
    # Radial quads between the porthole and the four edges of the brass skin.
    angles = [i * tau / 128 for i in range(128)]
    angles += [atan2(h, s * 0.445) % tau for s in SIDES for h in (-1.654, 0.77)]
    angles.sort()

    def skin(u, v):
        a = angles[round(u * len(angles)) % len(angles)]
        limit = min(
            0.445 / max(0.0001, abs(cos(a))), (0.77 if sin(a) > 0 else 1.654) / max(0.0001, abs(sin(a)))
        )
        r = 0.19 + (limit - 0.19) * v
        return x + r * cos(a), -0.046, 1.664 + r * sin(a)

    o = surface("Ported leaf", door_brass, len(angles), 1, skin, True, -0.079)
    o.data.shade_flat()
    k.bevel(o, 0.003)
    o.modifiers.new("Planish", "WEIGHTED_NORMAL")
    face_frame(x, -0.049, 1.22, 0.788, 2.321, 0.015, bronze)
    for z, h in [(1.66, 1.127), (0.61, 0.562)]:
        face_frame(x, -0.053, z, 0.639, h, 0.018, gold)
        face_frame(x, -0.053, z, 0.696, h + 0.061, 0.008, bronze)
    rod((x, 0.03, 1.664), (x, 0.045, 1.664), 0.202, enamel)
    rod((x, -0.05, 1.664), (x, -0.034, 1.664), 0.191, glass)
    for r, b, y, m in [
        (0.188, 0.014, -0.064, noir),
        (0.204, 0.025, -0.058, bronze),
        (0.187, 0.006, -0.079, gold),
        (0.23, 0.012, -0.055, gold),
    ]:
        vertical_ring(x, y, 1.664, r, b, m)
    for i in range(12):
        a = i * pi / 6
        fastening(x + 0.205 * cos(a), -0.083, 1.664 + 0.205 * sin(a), 0.006, metal=gold)
    box("Kick plate", (x, -0.062, 0.139), (0.824, 0.018, 0.217), bronze, 0.007)
    for s in SIDES:
        for z in (0.06, 0.22):
            fastening(x + s * 0.382, -0.071, z, 0.007)
        px = x + s * 0.274
        box("Escutcheon", (px, -0.059, 0.99), (0.091, 0.02, 0.162), bronze, 0.011)
        rod((px, -0.068, 0.99), (px, -0.145, 0.99), 0.019, gold)
        for z in (0.935, 1.045):
            fastening(px, -0.07, z, 0.006)
    rod((x - 0.332, -0.138, 0.99), (x + 0.332, -0.138, 0.99), 0.026, gold)
    for s in SIDES:
        ball("End cap", (x + s * 0.332, -0.138, 0.99), (0.015, 0.027, 0.027), bronze)
    for z in (0.34, 1.22, 2.161):
        lathe(
            "Barrel hinge",
            (x + side * 0.448, -0.064, z),
            [
                (0.009, -0.076),
                (0.016, -0.067),
                (0.013, -0.062),
                (0.013, -0.006),
                (0.016, 0),
                (0.013, 0.006),
                (0.013, 0.062),
                (0.017, 0.065),
                (0.009, 0.076),
            ],
            gold,
            32,
        )
    box("Door check", (x, -0.073, 2.325), (0.276, 0.071, 0.062), bronze, 0.009)
    cord(
        "Link",
        [(x, -0.1, 2.352), (x + side * 0.235, -0.184, 2.39), (x + side * 0.336, -0.073, 2.474)],
        0.012,
        gold,
    )


def stanchion(x, y):
    lathe(
        "Weighted brass post",
        (x, y, -0.025),
        [
            (0, 0),
            (0.144, 0),
            (0.148, 0.008),
            (0.144, 0.019),
            (0.129, 0.022),
            (0.125, 0.028),
            (0.106, 0.03),
            (0.059, 0.051),
            (0.042, 0.072),
            (0.034, 0.091),
            (0.034, 0.102),
            (0.023, 0.111),
            (0.021, 0.859),
            (0.032, 0.874),
            (0.035, 0.891),
            (0.031, 0.931),
            (0.039, 0.941),
            (0.039, 0.951),
            (0.023, 0.96),
        ],
        gold,
        72,
    )
    for r, h in ((0.129, 0.022), (0.032, 0.104), (0.032, 0.886), (0.034, 0.929)):
        ring((x, y, h - 0.025), r, 0.004, bronze)
    ball("Ball finial", (x, y, 0.964), (0.051,) * 3, gold).modifiers.new(
        "Turned", "SUBSURF"
    ).render_levels = 1
    for s in SIDES:
        vertical_ring(x + 0.041 * s, y, 0.879, 0.017, 0.004, bronze)


def doors():
    global door_brass
    door_brass = worn("gold", 4.4, 0.334, 0.72, 0.00054, (2.6, 1, 1))
    for s in SIDES:
        leaf(0.448 * s, s)
        box("Door stop", (s * 0.916, 0.013, 1.229), (0.072, 0.117, 2.463), bronze, 0.009)
        for j in range(7):
            x = s * (0.94 + 0.026 * j)
            box(
                "Fluted jamb",
                (x, -0.037, 1.24),
                (0.033, 0.106, 0.025 + 2.45),
                gold if j % 2 == 0 else bronze,
                0.013,
            )
    for i in range(4):
        box(
            "Door head",
            (0, -0.032, 2.46 + 0.041 * i),
            (2.19, 0.115, 0.048),
            bronze if i % 2 else gold,
            0.013,
        )
    # Dressed stone lip and brass divider strips.
    stone = worn("cream", 182, 0.285, depth=0.00039)
    ramp = stone.node_tree.nodes["Color Ramp"].color_ramp
    ramp.elements[0].position = 0.39
    ramp.elements[0].color = k.col("ink")
    ramp.elements[1].position = 0.532
    solid(
        "Terrazzo",
        (0, 0, -0.016),
        [(-1.42, -0.6), (1.42, -0.6), (1.09, 0.065), (-1.09, 0.065)],
        0.043,
        stone,
        0.009,
    )
    for y in (-0.537, -0.48, -0.1):
        box("Inlaid strip", (0, y, 0.006), (2.09 - y, 0.012, 0.004), gold, 0.001)
    coir = worn("walnut", 420, 0.87, depth=0.004)
    box("Bound mat", (0, -0.725, -0.007), (1.58, 0.684, 0.028), rubber, 0.012)
    for j in range(40):
        box("Coir ribs", (0, -1.037 + j * 0.016, 0.009), (1.529, 0.014, 0.012), coir, 0.004)
    box("Runner", (0, -2.15, -0.018), (1.815, 3.15, 0.014), g.pile("oxblood", True), 0.006)
    for s in SIDES:
        for x in (0.81, 0.844):
            box("Loom stripe", (s * x, -2.148, -0.0107), (0.016, 3.145, 0.001), bronze)
        for j in range(3):
            stanchion(s * 1.01, -0.83 - 1.35 * j)
    velvet = g.pile("lipstick", False)
    for s in SIDES:
        for i in range(2):
            x = s * 1.01
            y = -0.83 - 1.35 * i
            pts = []
            for j in range(81):
                t = 0.042 + 0.916 * j / 80
                pts.append((x, y - 1.35 * t, 0.886 - (0.279 + 0.031 * i) * 4 * t * (1 - t)))
            cord("Velvet cord", pts, 0.026, velvet).data.bevel_resolution = 5
            for p, q in [(pts[0], y), (pts[-1], y - 1.35)]:
                step = (Vector((x, q, 0.884)) - Vector(p)).normalized()
                rod(Vector(p) - 0.047 * step, p, 0.029, gold)
                rod(p, (x, q, 0.884), 0.01, bronze)
                ring(
                    (x, q + (0.046 if p == pts[-1] else -0.046), 0.884), 0.017, 0.005, gold
                ).rotation_euler.y = pi / 2


def case(index, rival=False):
    metal = steel if rival else gold
    m = worn("cream", 456, 0.659, depth=0.000096)
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    tex = sh.node("TexImage")
    tex.image = bpy.data.images.load(str(library.parent / f"litho{index}.png"), check_existing=True)
    if not tex.image.packed_file:
        tex.image.pack()
    split = sh.node("SeparateXYZ")
    sh.set(split.inputs[0], sh.node("TexCoord").outputs["Generated"])
    vec = sh.node("CombineXYZ")
    sh.set(vec.inputs[0], split.outputs[0])
    sh.set(vec.inputs[1], split.outputs[2])
    sh.set(tex.inputs[0], vec.outputs[0])
    sh.set(b.inputs[0], tex.outputs[0])
    current(m, "upper" if rival else "steady", "#ffffff", 1.5 if rival else 0.84)
    sh.set(b.inputs["Emission Color"], tex.outputs[0])
    box("Poster back", (0, -0.029, 0), (0.887, 0.068, 1.295), noir, 0.015)
    box("Window card", (0, -0.065, 0), (0.76, 0.004, 1.14), m, 0.001)
    for w, h, d, breadth, mat in [
        (0.778, 1.158, -0.077, 0.019, porcelain),
        (0.805, 1.185, -0.09, 0.036, metal),
        (0.848, 1.228, -0.071, 0.053, bronze if not rival else noir),
        (0.89, 1.27, -0.058, 0.022, metal),
    ]:
        face_frame(0, d, 0, w, h, breadth, mat, 0.076)
    box("Glazing", (0, -0.097, 0), (0.793, 0.005, 1.172), glass, 0.001)
    for s in SIDES:
        for t in SIDES:
            fastening(0.421 * s, -0.111, 0.613 * t, 0.006)
        roundel("Hinge", (-0.45, -0.086, 0.38 * s), 0.014, 0.123, metal, 0.002)
        for z in (-0.043, 0.043):
            ring((-0.45, -0.086, 0.38 * s + z), 0.014, 0.003, noir)
    rod((0.423, -0.106, -0.27), (0.423, -0.134, -0.27), 0.024, metal)
    box("Keyway", (0.423, -0.135, -0.27), (0.004, 0.002, 0.028), noir, 0.001)
    box("Picture lamp", (0, -0.108, 0.667), (0.654, 0.19, 0.071), metal, 0.023)
    strip = current(paint("Tube light", "ivory"), "upper" if rival else "steady", "#ffda8e", 4)
    rod((-0.285, -0.16, 0.634), (0.285, -0.16, 0.634), 0.019, strip)
    for s in SIDES:
        box("Cap", (s * 0.3, -0.159, 0.636), (0.033, 0.054, 0.052), noir, 0.011)


def posters():
    for i, y in enumerate((-7.8, -3.31, -2.06, -9.04)):
        g.place(component(f"Lobby card {i}", case, i), (7.465, y, 1.475), pi / 2)
        lamp((7.76, y, 2.075), (7.5, y, 1.48), (0.42, 0.08), 4, "#ffcf86")


def front():
    grout = worn("walnut", 164, 0.68)
    tiles = [worn("ink", 11 + i, 0.17 + i * 0.025, 0.19, 0.00036) for i in range(4)]
    ruby = worn("oxblood", 19, 0.205, 0.127)
    runs = g.Masonry()
    # Returns at the vestibule, a real 4 m opening to the dining room.
    for left, right, low, high in [
        (-10.1, -7, 0, 4.52),
        (-4.1, 0, 0, 4.52),
        (0, 4, 0, 0.85),
        (0, 4, 3.51, 4.52),
        (4, 6.5, 0, 4.52),
        (-7, -4.1, 2.6, 4.52),
    ]:
        box(
            "Tile bed",
            ((left + right) / 2, -0.247, (high + low) / 2),
            (right - left, 0.365, high - low),
            grout,
        )
        n = round((high - low) / 0.143)
        pitch = (high - low) / n
        for j in range(n):
            z = low + (j + 0.5) * pitch
            cursor = left
            while right - cursor > 0.005:
                w = min(right - cursor, 0.151 if cursor == left and j % 2 else 0.302)
                if right - cursor - w < 0.032:
                    w = right - cursor
                m = ruby if j in (1, 2, 17, 18) and low == 0 else rng.choice(tiles)
                depth = 0.033 + rng.uniform(-0.002, 0.002)
                runs.add(
                    (cursor + w / 2, -0.43 - depth / 2, z), (w - 0.004, depth + 0.002, pitch - 0.004), m
                )
                if rng.random() < 0.061:
                    x = cursor + 0.004
                    a = z - pitch * 0.5 + 0.003
                    panel(
                        "Chipped corner",
                        [
                            (x, a),
                            (x + 0.018, a),
                            (x + 0.008, a + 0.005),
                            (x + 0.004, a + 0.013),
                            (x, a + 0.014),
                        ],
                        -0.432 - depth,
                        0.0006,
                        bronze if j % 3 else grout,
                        0,
                    )
                cursor += w
        for z in [low + 0.062, high - 0.054]:
            box("Scotia", ((left + right) / 2, -0.454, z), (right - left, 0.059, 0.091), noir, 0.014)
            box(
                "String course",
                ((left + right) / 2, -0.484, z + 0.044),
                (right - left, 0.016, 0.013),
                gold,
                0.005,
            )
    box("Foundation", (-1.8, -0.23, -0.049), (16.6, 0.458, 0.105), noir, 0.006)
    runs.build("Glazed stretcher", 0.004)
    for s in SIDES:
        for j in range(18):
            x = -5.55 + s * 1.265
            box(
                "Canted reveal",
                (x, -0.308, 0.072 + j * 0.144),
                (0.53, 0.106, 0.141),
                ruby if j % 4 else noir,
                0.004,
                -s * 0.72,
            )
        for x in (1.13, 1.45):
            roundel(
                "Corner bead",
                (-5.55 + s * x, -0.19 - (x - 1.13) * 0.89, 1.298),
                0.035,
                2.6,
                gold,
                0.005,
            )
    face_frame(2, -0.461, 2.181, 4.027, 2.692, 0.089, gold, 0.095)
    face_frame(2, -0.225, 2.181, 3.914, 2.629, 0.082, noir, 0.52)
    box("Stone sill", (2, -0.282, 0.827), (4.264, 0.793, 0.11), bronze, 0.022)
    for s in SIDES:
        box("Corbel", (2 + s * 1.694, -0.541, 0.648), (0.127, 0.211, 0.254), bronze, 0.024)
    for z, w, d, m in (
        (4.02, 0.083, 0.55, bronze),
        (4.17, 0.226, 0.597, lacquer),
        (4.34, 0.134, 0.64, noir),
        (4.433, 0.062, 0.672, gold),
        (4.527, 0.129, 0.741, bronze),
    ):
        box("Cornice", (2.004, -d / 2, z), (9.02, d, w), m, 0.018)


def rival_face():
    board(WING - 0.22, 2.974, 0.786, True)
    box("Fascia", (0, 0.127, 3.76), (WING, 0.24, 2.204), noir, 0.027)
    for s in SIDES:
        for j in range(3):
            z = 3.76 + s * (0.895 + j * 0.093)
            box("Mirror raceway", (0, -0.003, z), (WING, 0.048, 0.089), steel, 0.012)
            for i in range(79):
                globe(((i - 39) * 0.131, -0.028, z), i + j, True, True)
        for i in range(12):
            globe((s * 5.089, -0.041, 3.044 + i * 0.129), i, True, True)
        for j in range(2):
            z = 3.76 + s * (1.17 + 0.087 * j)
            box("Stainless lip", (0, 0.061, z), (WING, 0.215, 0.089), steel, 0.019)
            tube_run([(-5.19, z), (5.19, z)], 4, 0.092, detail=False)
            cord("Ruby strip", [(-5.19, -0.042, z), (5.19, -0.042, z)], 0.022, tubes[4])
    for i in range(-10, 11):
        box("Vertical joint", (i * 0.492, 0.268, 3.76), (0.042, 0.047, 2.443), wire, 0.009)


def blade():
    # A stainless double-sided fin with successive chevrons, no lettering.
    contour = rounded_path(
        [
            (-0.75, 4.91),
            (0.75, 4.91),
            (0.75, 9.16),
            (0.52, 9.16),
            (0.52, 9.53),
            (0, 9.91),
            (-0.52, 9.53),
            (-0.52, 9.16),
            (-0.75, 9.16),
        ],
        0.099,
        True,
    )
    panel("Blade", contour, 0, 0.323, steel, 0.02)
    for s in SIDES:
        panel("Recess", [(x * 0.91, 5 + 0.962 * (z - 5)) for x, z in contour], s * 0.168, 0.025, enamel)
        for i in range(5):
            z = 5.25 + i * 0.761
            for dy in (0, 0.131):
                a = rounded_path(
                    [(-0.511, z + 0.363 + dy), (0, z + dy), (0.511, z + 0.363 + dy)], 0.091
                )
                cord(
                    "Chasing arrow", [(x, s * 0.212, h) for x, h in a], 0.032, tubes[4 if i % 2 else 5]
                )
        for j in SIDES:
            cord(
                "Blade edge",
                [(0.656 * j, s * 0.224, 5), (0.656 * j, s * 0.224, 9.053)],
                0.021,
                tubes[4],
            )
        for i in range(8):
            a = i * tau / 8
            cord(
                "Burst",
                [(d * cos(a), s * 0.213, 9.167 + d * sin(a)) for d in (0.08, 0.29 if i % 2 else 0.39)],
                0.018,
                tubes[5],
            )
    for z in (5.56, 7.05, 8.82):
        box("Cantilever", (0.9, 0, z), (1.79, 0.16, 0.158), wire, 0.017)
        box("Anchor", (1.753, 0, z), (0.112, 0.48, 0.46), steel, 0.016)


def ticket_booth():
    # Splayed and rounded eaves over a curved glass enclosure.
    def line(r):
        return [(r * cos(i * pi / 72), -r * sin(i * pi / 72)) for i in range(72, -1, -1)]

    for z, r, h, m in [
        (0.452, 0.871, 0.946, lacquer),
        (0.071, 0.902, 0.14, steel),
        (0.896, 0.884, 0.064, steel),
        (0.982, 0.995, 0.119, noir),
        (2.374, 0.931, 0.239, enamel),
        (2.256, 1.001, 0.062, steel),
        (2.508, 0.992, 0.07, steel),
        (2.552, 0.931, 0.066, noir),
    ]:
        solid("Ticket office", (0, 0, z), line(r), h, m, 0.013)
    for i in range(61):
        a = i * pi / 60
        x, y = 0.868 * cos(a), -0.868 * sin(a)
        rod((x, y, 0.108), (x, y, 0.887), 0.014, steel)
    for i in range(7):
        if i == 3:
            continue
        a = i * pi / 6
        x, y = 0.813 * cos(a), -0.813 * sin(a)
        rod((x, y, 1), (x, y, 2.31), 0.023, steel)
    cashier = g.crystal(1.49, rough=0.024)
    cashier.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.14
    # Flat panes let the small objects on the counter read across the street.
    # Two side lights on each side of a single broad speaking panel.
    angles = [i * pi / 6 for i in (0, 1, 2, 4, 5, 6)]
    for a, b in zip(angles, angles[1:]):
        first = Vector((0.813 * cos(a), -0.813 * sin(a), 1.644))
        last = Vector((0.813 * cos(b), -0.813 * sin(b), 1.644))
        run = last - first
        box(
            "Cashier glass",
            (first + last) / 2,
            (run.length, 0.009, 1.228),
            cashier,
            0.002,
            atan2(run.y, run.x),
        )
    lamp((0, -0.36, 2.16), (0, -0.74, 1), (0.68, 0.32), 35, "#ffba57", "upper")
    for i in range(4):
        box(
            "Ticket stack",
            (0.238, -0.582, 1.058 + i * 0.012),
            (0.125, 0.086, 0.012),
            porcelain,
            0.002,
            i * 0.033,
        )
    box("Till", (-0.31, -0.423, 1.163), (0.274, 0.319, 0.272), bronze, 0.039)
    box("Drawer", (-0.31, -0.583, 1.107), (0.235, 0.022, 0.083), noir, 0.009)
    box("Cash tray", (0, -0.803, 1.051), (0.334, 0.362, 0.018), steel, 0.008)
    box("Curtain behind cashier", (0, -0.007, 1.667), (1.61, 0.078, 1.271), lacquer, 0.015)
    for i in range(-7, 8):
        rod((0.092 * i, -0.047, 1.045), (0.092 * i, -0.047, 2.241), 0.037, lacquer)
    for j in range(3):
        vertical_ring(0, -0.711, 1.644, 0.073 + 0.023 * j, 0.006, steel)
    for j in range(9):
        box("Grille", (0, -0.714, 1.59 + 0.013 * j), (0.122, 0.011, 0.007), wire, 0.003)
    for z in (2.34, 2.408):
        cord("Ticket ribbon", [(x, y, z) for x, y in line(0.944)], 0.012, tubes[4])


def foyer():
    """A short promenade seen in depth through the bank of glass doors."""
    box("Lobby", (24.27, 5.9, 2.64), (1.28, 23.6, 5.5), enamel, 0.041)
    box("Ceiling", (22.27, 5.92, 3.81), (2.89, 23.72, 2.861), noir, 0.02)
    box("Step", (22.2, 5.92, 0.039), (3.072, 23.71, 0.127), wire, 0.015)
    for y in (-5.64, 17.36):
        box("Return", (22.23, y, 1.26), (2.86, 0.36, 2.47), enamel, 0.018)
    plush = worn("oxblood", 115, 0.78)
    lamp_glass = current(paint("Lobby light", "ivory"), "upper", "#ffd181", 6)

    def pleats(u, v):
        y = 17.42 - 23.27 * u
        a = y * 27.5 + 0.53 * sin(y * 6.8) + v * 0.57 * cos(y * 4.8)
        x = 23.472 + (0.062 + 0.025 * sin(3.4 * y)) * (cos(a) + 0.15 * sin(a * 2))
        return x, y, 0.134 + v * 2.253

    surface("Velvet", plush, 1488, 7, pleats)
    for i in range(9):
        y = -4.98 + 2.74 * i
        box("Pilaster", (23.28, y, 1.267), (0.31, 0.423, 2.38), bronze, 0.014)
        box("Backplate", (23.117, y, 1.512), (0.066, 0.271, 0.88), noir, 0.057)
        roundel("Sconce", (23.045, y, 1.52), 0.105, 0.674, lamp_glass, 0.033)
        for z in (1.178, 1.277, 1.763, 1.862):
            roundel("Collar", (23.045, y, z), 0.116, 0.035, steel, 0.006)
    for y in (-2.1, 3.36, 8.84, 14.32):
        lamp((22.17, y, 2.256), (23.38, y, 0.741), (4.41, 0.31), 249, "#ffac59", "upper")


def rival():

    for s in SIDES:
        a = -pi / 2 - s * BEND
        centre = local((-s * WING / 2, 0, 0), a, APEX)
        g.place(component("Double bill", rival_face), centre, a)
        lamp(
            local((0, -0.42, 3.84), a, centre),
            local((0, -4, 0.5), a, centre),
            (7, 1),
            455,
            "#ffae81",
            "upper",
        )
        lamp(
            local((0, 0.45, 2.38), a, centre),
            local((0, 1, 0), a, centre),
            (6, 0.9),
            282,
            "#ffb462",
            "edge",
        )
    a, b = APEX[:2]
    end = b - WING * cos(BEND)
    for z, h, m in [(2.538, 0.189, wire), (2.432, 0.044, steel), (4.91, 0.117, noir)]:
        solid(
            "V canopy",
            (0, 0, z),
            [(a, b), (20.56, end), (21.11, end), (21.11, 2 * b - end), (20.56, 2 * b - end)],
            h,
            m,
            0.013,
        )
    for i in range(-9, 10):
        x = a + 0.32 + abs(i) * 0.31
        box("Soffit seam", ((x + 21) / 2, b + i, 2.412), (21 - x, 0.042, 0.018), steel, 0.004)
        for j in range(int((21 - x) / 0.465)):
            globe((x + 0.465 * j, b + i, 2.408), i - j, True)
    g.place(component("Fin", blade), (19.21, 5.96, 0))
    g.place(component("Kiosk", ticket_booth), (20.816, 1.428, 0), -pi / 2)
    foyer()
    lamp((18.94, 1.8, 2.07), (21, 1.5, 1), (6, 0.34), 199, "#ffbd7b", "edge")
    lamp((17.9, 6.85, 2.07), (21, 8, 1), (6, 0.34), 174, "#ffbd7b", "edge")
    for i in range(-5, 17):
        y = i + 0.428
        if i in (-5, -4, 1, 6, 7, 12, 13, 16):
            box("Poster pier", (21.154, y, 1.368), (0.696, 1, 2.604), enamel, 0.027)
            if i != 1:
                g.place(
                    component("Film card " + str(i % 4), case, i % 4, True), (20.81, y, 1.386), -pi / 2
                )
            continue
        for d, m in ((0, steel), (0.114, noir)):
            for s in SIDES:
                box(
                    "Storefront stile",
                    (20.964, y + s * (0.468 - d / 2), 1.219),
                    (0.065, 0.056, 2.23 - d),
                    m,
                    0.007,
                )
                box(
                    "Rail",
                    (20.964, y, 1.219 + s * (1.098 - d / 2)),
                    (0.066, 0.918 - d, 0.057),
                    m,
                    0.006,
                )
        box("Tempered glass", (20.967, y, 1.23), (0.012, 0.854, 2.124), glass, 0.002)
        for z in (0.244, 1.09):
            box("Door crosspiece", (20.951, y, z), (0.082, 0.902, 0.138), steel, 0.009)
        for s in SIDES:
            rod((20.929, y + 0.277 * s, 1.09), (20.844, y + 0.277 * s, 1.09), 0.017, wire)
        rod((20.844, y - 0.315, 1.09), (20.844, y + 0.315, 1.09), 0.021, steel)
    for y in (-5.563, -4.927, 16.795, 17.406):
        for j in range(8):
            roundel("Fluted corner", (20.725, y + 0.068 * j, 2.499), 0.041, 5.083, steel, 0.009)


def wet(role, scale, sidewalk=False):
    """Standing water smooths the coarse aggregate, leaving a shallow wind ripple."""
    m = worn(role, scale, 0.26, 0.12, 0.0012)
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    point = sh.node("NewGeometry").outputs["Position"]

    def texture(frequency, detail):
        node = sh.node("TexNoise")
        sh.set(node.inputs[0], point)
        sh.set(node.inputs["Scale"], frequency)
        sh.set(node.inputs["Detail"], detail)
        return node.outputs[0]

    edge = sh.node("ValToRGB")
    sh.set(edge.inputs[0], texture(0.97, 6))
    for e, pos, v in zip(
        edge.color_ramp.elements, (0.419, 0.488) if sidewalk else (0.489, 0.559), (0, 1)
    ):
        e.position = pos
        e.color = (v, v, v, 1)
    dry = edge.outputs[0]
    grit = sh.tree.nodes["Noise Texture"].outputs[0]
    wave = texture(24, 3)
    bump = sh.tree.nodes["Bump"]
    sh.set(bump.inputs["Distance"], 0.0036)
    sh.set(bump.inputs["Strength"], 0.35)
    sh.set(
        bump.inputs["Height"],
        sh.math(
            "ADD",
            sh.math("MULTIPLY", wave, 1.17),
            sh.math("MULTIPLY", dry, sh.math("MULTIPLY", grit, 0.8 if sidewalk else 1.42)),
        ),
    )
    sh.set(b.inputs["Roughness"], sh.math("MULTIPLY_ADD", dry, sh.math("MULTIPLY", grit, 0.431), 0.059))
    sh.set(b.inputs["Metallic"], sh.math("MULTIPLY_ADD", dry, -0.28, 0.48))
    sh.set(b.inputs["Coat Weight"], 0.34)
    sh.set(b.inputs["Coat Roughness"], sh.math("MULTIPLY_ADD", dry, 0.176, 0.044))
    sh.set(b.inputs["Coat Normal"], bump.outputs[0])
    return m


def drain(x, y):
    box("Drain interior", (x, y, -0.184), (0.6, 1.042, 0.017), rubber, 0.006)
    for s in SIDES:
        box("Iron rim", (x + s * 0.28, y, -0.159), (0.041, 1.039, 0.049), iron, 0.006)
        box("Iron rim", (x, y + s * 0.5, -0.159), (0.531, 0.04, 0.049), iron, 0.005)
        for t in SIDES:
            roundel("Stud", (x + s * 0.28, y + t * 0.467, -0.134), 0.014, 0.005, steel, 0.001)
    for i in range(-7, 8):
        box("Grating", (x, y + i * 0.063, -0.16), (0.53, 0.028, 0.049), iron, 0.005)
    box("Spine", (x, y, -0.165), (0.036, 0.982, 0.048), iron, 0.005)


def road():
    global iron
    iron = worn("chrome", 113, 0.345, 0.74, depth=0.0024)
    asphalt = wet("ink", 128)
    concrete = wet("brass", 192, True)
    for e in concrete.node_tree.nodes["Color Ramp"].color_ramp.elements:
        e.color = (*[c * 0.44 for c in k.lin("#968686")[:3]], 1)
    kerb = worn("chrome", 114, 0.34, 0.176, 0.0026)
    for e in kerb.node_tree.nodes["Color Ramp"].color_ramp.elements:
        e.color = (*[c * 0.42 for c in e.color[:3]], 1)
    box("Wet asphalt", (14.2, 0, -0.278), (7.15, 82, 0.18), asphalt)
    slabs = g.Masonry()
    for s in SIDES:
        edge = 14.2 + 3.2 * s
        box("Subgrade", (edge + s * 2, 0, -0.167), (3.97, 82, 0.18), rubber)
        for j in range(-33, 33):
            slabs.add((edge + s * 0.083, j * 1.24 + 0.62, -0.129), (0.176, 1.234, 0.205), kerb)
            for i in range(3):
                slabs.add(
                    (
                        edge + s * (0.773 + 1.2 * i),
                        1.24 * j + 0.62,
                        -0.068 + rng.uniform(-0.0013, 0.0013),
                    ),
                    (1.194, 1.231, 0.085),
                    concrete,
                )
        # Gutter, open under the grating.
        for a, b in [(-41, -9.83), (-9.83, -8.63), (-7.57, -6.32), (-6.32, -5.09), (-5.09, 41)]:
            box(
                "Channel",
                (edge - s * 0.31, (a + b) / 2, -0.205),
                (0.63, b - a - 0.003, 0.065),
                kerb,
                0.008,
            )
        start = len(g.current.objects)
        drain(edge - s * 0.31, -8.1)
        for part in list(g.current.objects)[start:]:
            part.location.z -= 0.034
    slabs.build("Flags and curb", 0.007)
    x, y = 12.78, -8.97
    for r, z, m in (
        (0.418, -0.185, noir),
        (0.397, -0.181, iron),
        (0.366, -0.176, noir),
        (0.349, -0.174, iron),
    ):
        roundel("Utility cover", (x, y, z), r, 0.013, m, 0.003)
        ring((x, y, z + 0.006), r - 0.005, 0.0024, steel)
    for i in range(-6, 7):
        for j in range(-6, 7):
            if i * i + j * j < 40:
                box(
                    "Raised tread",
                    (x + 0.049 * i, y + 0.049 * j, -0.166),
                    (0.034, 0.016, 0.006),
                    iron,
                    0.002,
                    0.65 * (-1) ** j,
                )
    for s in SIDES:
        roundel("Lift socket", (x + s * 0.322, y, -0.165), 0.017, 0.003, rubber, 0.001)
    # Crumbling tar and gravel washed up against the channels.
    gravel = Random(g.seed)
    chips = {rubber: ([], []), iron: ([], [])}
    for i in range(465):
        x, y = 11.623 + 0.132 * gravel.random() ** 3, gravel.uniform(-12, -3.1)
        size = gravel.uniform(0.001, 0.0085)
        vertices, faces = chips[iron if i % 7 == 0 else rubber]
        k0 = len(vertices)
        n = gravel.randint(4, 7)
        angle = gravel.random() * tau
        vertices.append((x + 0.26 * size, y, -0.188 + gravel.uniform(0.29, 0.81) * size))
        for j in range(n):
            a, r = angle + tau * j / n, gravel.uniform(0.64, 1.28) * size
            vertices.append((x + r * cos(a), y + r * sin(a), -0.188 - size * 0.19))
            faces.append((k0, k0 + 1 + j, k0 + 1 + (j + 1) % n))
    for m, (vertices, faces) in chips.items():
        g.mesh("Grit", (0, 0, 0), m, vertices, faces)
    tar = wet("shadow", 76)
    for i in range(32):
        x, y = rng.uniform(11.97, 16.46), rng.uniform(-16, 25)
        block = [
            (
                x + (0.47 + rng.uniform(-0.043, 0.043)) * cos(a),
                y + (0.824 + rng.uniform(-0.063, 0.063)) * sin(a),
            )
            for a in (j * tau / 32 for j in range(32))
        ]
        solid("Repair", (0, 0, -0.1877), block, 0.0018, tar)
    for i in range(68):
        x, y = rng.uniform(11.3, 16.74), rng.uniform(-18, 26)
        a = rng.uniform(0, tau)
        points = []
        for j in range(rng.randint(12, 46)):
            points.append((x, y, -0.187))
            a += rng.uniform(-0.71, 0.71)
            x += 0.045 * cos(a)
            y += 0.063 * sin(a)
        cord("Fissure", points, rng.uniform(0.0015, 0.0051), rubber)


def steam():
    m = paint("Steam", "ivory")
    m["steam"] = 1
    sh = Shader(m)
    sh.tree.nodes.remove(sh.tree.nodes["Principled BSDF"])
    xyz = sh.node("TexCoord").outputs["Generated"]
    pos = sh.node("SeparateXYZ")
    sh.set(pos.inputs[0], xyz)
    x, y, z = pos.outputs
    clock = sh.node("Value", name="Updraft").outputs[0]
    shift = sh.node("CombineXYZ")
    sh.set(shift.inputs[2], sh.math("MULTIPLY", clock, -0.344))
    sh.set(shift.inputs[1], sh.math("MULTIPLY", clock, -0.093))
    flow = sh.node("VectorMath", operation="ADD")
    sh.set(flow.inputs[0], xyz)
    sh.set(flow.inputs[1], shift.outputs[0])
    noise = sh.node("TexNoise")
    sh.set(noise.inputs[0], flow.outputs[0])
    sh.set(noise.inputs["Scale"], 6.4)
    sh.set(noise.inputs["Detail"], 4)
    sh.set(noise.inputs["Distortion"], 0.37)
    billow = sh.math("MAXIMUM", 0, sh.math("MULTIPLY_ADD", noise.outputs[0], 3, -1.28))
    dx = sh.math("SUBTRACT", x, sh.math("MULTIPLY_ADD", z, 0.22, 0.392))
    dy = sh.math("SUBTRACT", y, sh.math("MULTIPLY_ADD", z, 0.29, 0.35))
    d2 = sh.math("ADD", sh.math("MULTIPLY", dx, dx), sh.math("MULTIPLY", dy, dy))
    shape = sh.fade(sh.math("DIVIDE", d2, sh.math("MULTIPLY_ADD", z, 0.086, 0.038)))
    volume = sh.node("VolumePrincipled")
    sh.set(volume.inputs["Density"], 0)
    sh.set(volume.inputs["Emission Color"], k.lin("#b29aff"))
    sh.set(
        volume.inputs["Emission Strength"],
        sh.math("MULTIPLY", 3.28, sh.math("MULTIPLY", billow, sh.math("MULTIPLY", shape, sh.fade(z)))),
    )
    sh.set(sh.tree.nodes["Material Output"].inputs["Volume"], volume.outputs[0])
    o = box("Steam", (11.46, -7.83, 0.69), (1.33, 1.79, 1.66), m)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def sky(scene):
    world = scene.world
    world.use_nodes = True
    sh = Shader(world)
    xyz = sh.node("SeparateXYZ")
    sh.set(xyz.inputs[0], sh.node("TexCoord").outputs["Normal"])
    twilight = sh.node("ValToRGB")
    sh.set(twilight.inputs[0], sh.math("ABSOLUTE", xyz.outputs[2]))
    ramp = twilight.color_ramp
    ramp.elements[0].color = k.lin("#418eff")
    ramp.elements[1].color = k.lin("#080f4f")
    ramp.elements.new(0.34).color = k.lin("#1234bc")
    sh.set(sh.tree.nodes["Background"].inputs[0], twilight.outputs[0])
    sh.set(sh.tree.nodes["Background"].inputs[1], 2.23)


def lamppost():
    iron = worn("shadow", 94, 0.34, 0.62)
    lathe(
        "Standard",
        (0, 0, 0),
        [
            (0, 0),
            (0.193, 0),
            (0.197, 0.033),
            (0.183, 0.054),
            (0.178, 0.083),
            (0.152, 0.092),
            (0.142, 0.12),
            (0.128, 0.53),
            (0.118, 0.594),
            (0.127, 0.609),
            (0.126, 0.631),
            (0.086, 0.674),
            (0.069, 0.739),
            (0.072, 0.787),
            (0.048, 3.715),
            (0.079, 3.767),
            (0.074, 3.84),
            (0.103, 3.95),
            (0.107, 4.031),
            (0.136, 4.063),
            (0.145, 4.099),
            (0.142, 4.139),
        ],
        iron,
        64,
    )
    for r, z in (
        (0.18, 0.062),
        (0.138, 0.132),
        (0.127, 0.579),
        (0.073, 0.766),
        (0.054, 3.684),
        (0.079, 3.768),
        (0.104, 3.957),
        (0.141, 4.101),
    ):
        ring((0, 0, z), r, 0.008, bronze)
    for i in range(18):
        a = tau * i / 18
        rod((0.14 * cos(a), 0.14 * sin(a), 0.122), (0.12 * cos(a), 0.12 * sin(a), 0.581), 0.009, iron)
    for i in range(8):
        a = tau * i / 8
        rod(
            (0.164 * cos(a), 0.164 * sin(a), 0.01),
            (0.164 * cos(a), 0.164 * sin(a), 0.079),
            0.012,
            bronze,
        )
    diffuser = current(paint("Milk glass", "ivory"), "steady", "#ffcd80", 9, "#fe992e")
    profile = [
        (0.109, 4.12),
        (0.162, 4.164),
        (0.196, 4.219),
        (0.218, 4.31),
        (0.202, 4.441),
        (0.172, 4.54),
        (0.11, 4.594),
        (0.101, 4.645),
        (0.058, 4.686),
        (0.008, 4.694),
    ]
    lathe("Acorn", (0, 0, 0), profile, diffuser, 80).modifiers.new("Blown", "SUBSURF").render_levels = 2
    for i in range(6):
        a = i * tau / 6
        cord("Cage", [(r * cos(a), r * sin(a), z) for r, z in profile], 0.007, iron)
    for r, z in profile[2:8:3]:
        ring((0, 0, z), r, 0.009, iron)
    lathe(
        "Cap",
        (0, 0, 4.624),
        [
            (0.131, 0),
            (0.136, 0.018),
            (0.079, 0.056),
            (0.039, 0.116),
            (0.036, 0.15),
            (0.045, 0.172),
            (0.029, 0.21),
            (0, 0.249),
        ],
        iron,
        56,
    )
    lamp((0.08, 0, 4.01), None, 0.252, 278, "#ffbd6f", reflection=True)


def hydrant():
    red = worn("lipstick", 137, 0.354, 0.33, 0.00071)
    lathe(
        "Hydrant",
        (0, 0, 0),
        [
            (0.136, 0),
            (0.143, 0.047),
            (0.112, 0.073),
            (0.109, 0.181),
            (0.134, 0.189),
            (0.135, 0.222),
            (0.119, 0.239),
            (0.122, 0.568),
            (0.144, 0.581),
            (0.145, 0.614),
            (0.119, 0.627),
            (0.114, 0.661),
            (0.103, 0.691),
            (0.084, 0.712),
            (0.05, 0.724),
            (0.051, 0.746),
            (0, 0.746),
        ],
        red,
        64,
    )
    for z in (0.198, 0.591):
        ring((0, 0, z), 0.139, 0.005, noir)
        for i in range(9):
            a = i * tau / 9
            roundel("Nut", (0.13 * cos(a), 0.13 * sin(a), z + 0.024), 0.012, 0.038, bronze, 0.003)
    box("Stem", (0, 0, 0.756), (0.056, 0.056, 0.045), bronze, 0.007)
    for i in range(3):
        a = i * pi / 2
        v = Vector((cos(a), sin(a), 0))
        p = Vector((0, 0, 0.43))
        for d, r, m in [
            (0.1, 0.078, red),
            (0.162, 0.091, red),
            (0.206, 0.079, noir),
            (0.216, 0.068, red),
            (0.249, 0.041, bronze),
        ]:
            rod(p + d * v, p + (d + (0.017 if d == 0.206 else 0.063)) * v, r, m)
        box("Nut", p + 0.321 * v, (0.045, 0.051, 0.051), red, 0.005)
    for i in range(29):
        t = i / 28
        p = (0.227 * (1 - t) + 0.06 * t, 0.042 + 0.184 * t, 0.406 - 0.175 * sin(t * pi))
        ring(p, 0.013, 0.0026, noir).rotation_euler = (pi / 2, 0, 0.76 + pi / 2 * (i % 2))


def basket():
    for i in range(36):
        a = tau * i / 36
        rod((0.194 * cos(a), 0.194 * sin(a), 0), (0.276 * cos(a), 0.276 * sin(a), 0.76), 0.0065, noir)
    for i in range(13):
        ring((0, 0, i * 0.063), 0.194 + i * 0.0068, 0.006 if i not in (0, 1, 11, 12) else 0.012, wire)
    roundel("Base", (0, 0, 0.061), 0.203, 0.037, noir, 0.009)
    for i in range(4):
        a = tau * i / 4
        o = box("Strap", (0.233 * cos(a), 0.233 * sin(a), 0.38), (0.013, 0.043, 0.76), noir, 0.004, a)
        o.rotation_euler.y = 0.107


def furniture():
    for x, y in [
        (10.51, -12.87),
        (10.54, 6.18),
        (10.51, 13),
        (17.93, -6.69),
        (17.95, 14),
        (17.99, 26),
        (10.46, 24),
    ]:
        g.place(component("Acorn standard", lamppost), (x, y, -0.025))
    g.place(component("Standpipe", hydrant), (10.47, -9.33, -0.024), -0.358)
    g.place(component("Street bin", basket), (10.49, -1.43, -0.024))
    for i, y in enumerate((-11, 2, 12, 22)):
        for j in range(3):
            z = 9.41 + i * 0.381 + j * 0.177
            path = [
                (6.91 + 14.25 * t, j * 0.25 + sin(t * pi) * 0.35, -(1.55 + 0.22 * j) * sin(pi * t))
                for t in [n / 80 for n in range(81)]
            ]
            o = cord("Suspended wire", path, 0.012, wire)
            o.location = (0, y, z)
            o["swing"] = i + j * 0.49


def brickwork(tone):
    m = worn("walnut", 98, 0.716, depth=0.002)
    sh = Shader(m)
    p = sh.tree.nodes["Principled BSDF"]
    bricks = sh.node("TexBrick")
    xyz = sh.node("SeparateXYZ")
    sh.set(xyz.inputs[0], sh.node("TexCoord").outputs["Object"])
    plane = sh.node("CombineXYZ")
    for j, i in enumerate((0, 2, 1)):
        sh.set(plane.inputs[j], xyz.outputs[i])
    sh.set(bricks.inputs[0], plane.outputs[0])
    for j, c in enumerate([tone, "#392028", "#8d6c5c"]):
        sh.set(bricks.inputs[j + 1], k.lin(c))
    for key, v in [
        ("Scale", 1),
        ("Brick Width", 0.254),
        ("Row Height", 0.083),
        ("Mortar Size", 0.004),
        ("Mortar Smooth", 0.84),
    ]:
        sh.set(bricks.inputs[key], v)
    noise = sh.tree.nodes["Noise Texture"].outputs[0]
    ramp = sh.node("MixRGB", blend_type="MULTIPLY")
    sh.set(ramp.inputs[0], 0.64)
    sh.set(ramp.inputs[1], bricks.outputs[0])
    sh.set(ramp.inputs[2], noise)
    sh.set(p.inputs[0], ramp.outputs[0])
    bump = sh.tree.nodes["Bump"]
    sh.set(bump.inputs["Height"], sh.math("MULTIPLY_ADD", bricks.outputs[1], -1.13, noise))
    sh.set(bump.inputs["Distance"], 0.004)
    return m


def sash(kind):
    frame = worn("walnut", 37, 0.373, depth=0.00018)
    stone = worn("chrome", 29, 0.57, depth=0.0016)
    pane = paint("Sky reflection", "#111227", 0.145, 0.436)
    if kind > 1:
        current(pane, "steady", "#ffaf57" if kind == 2 else "#ef8444", 1.4)
    else:
        current(pane, "steady", "#2a3c91", 0.273 if kind == 1 else 0.056)
    box("Lintel", (0, -0.102, 1.089), (1.416, 0.271, 0.239), stone, 0.012)
    box("Drip", (0, -0.126, 1.233), (1.483, 0.344, 0.069), stone, 0.013)
    for s in SIDES:
        box("Shoulder", (s * 0.528, -0.106, -1.118), (0.155, 0.259, 0.235), stone, 0.014)
        box("Reveal", (s * 0.602, -0.083, 0), (0.075, 0.175, 2.021), stone, 0.006)
    box("Sill", (0, -0.139, -0.997), (1.421, 0.386, 0.124), stone, 0.017)
    box("Sub sill", (0, -0.128, -1.065), (1.389, 0.271, 0.046), stone, 0.007)
    face_frame(0, -0.126, 0.019, 1.124, 1.887, 0.082, frame, 0.125)
    for j in SIDES:
        z = 0.019 + j * 0.446
        y = -0.106 - j * 0.027
        box("Sash pane", (0, y, z), (1.071, 0.014, 0.897), pane, 0.003)
        face_frame(0, y - 0.021, z, 1.023, 0.859, 0.049, noir, 0.056)
        box("Meeting rail", (0, y - 0.056, 0.022), (1.062, 0.062, 0.051), frame, 0.006)
        box("Muntin", (0, y - 0.03, z), (0.021, 0.041, 0.872), frame, 0.003)
    if kind in (1, 2):
        blind = paint("Slats", "#29233a", 0.438)
        if kind == 2:
            current(blind, "steady", "#ffba67", 0.335)
        for j in range(29 if kind == 2 else 16):
            y = -0.159 if j < 19 else -0.104
            slat = box("Venetian blind", (0, y, 0.841 - 0.041 * j), (1.003, 0.017, 0.027), blind, 0.004)
            slat.rotation_euler.x = 0.34
    if kind == 3:
        drape = current(worn("oxblood", 19, 0.71), "steady", "#bf4123", 0.37)
        for s in SIDES:
            surface(
                "Drapery",
                drape,
                51,
                8,
                lambda u, v: (
                    s * (0.518 - u * (0.21 + 0.15 * v)),
                    -0.158 + 0.012 * sin(19 * u + 3 * v),
                    -0.875 + 1.788 * v,
                ),
                thickness=0.004,
            )


def escape():
    iron = worn("shadow", 72, 0.345, 0.64)
    blocks = g.Masonry()
    for j in range(3):
        z = 0.148 + 3.072 * j
        for d in (0, -1.22):
            blocks.add((0, d, z), (4.357, 0.067, 0.156), iron)
            rod((-2.18, d, z + 1.099), (2.18, d, z + 1.099), 0.022, iron)
        for x in (-2.126, -1.075, 0.01, 1.075, 2.126):
            blocks.add((x, -0.61, z), (0.061, 1.286, 0.128), iron)
            blocks.add((x, -1.22, z + 0.59), (0.039, 0.039, 1.056), iron)
            # Three brackets are rooted in the brick piers between windows.
            if 0.5 < abs(x) < 1.8:
                continue
            rod((x, -1.148, z), (x, 0.174, z - 1.046), 0.024, iron)
            box("Gusset", (x, 0.091, z - 0.972), (0.146, 0.19, 0.289), iron, 0.009)
            for t in (-1, 1):
                fastening(x, -0.006, z - 0.968 + t * 0.086, 0.016)
        for i in range(54):
            x = (i - 26.5) * 0.08
            blocks.add((x, -0.802, z + 0.08), (0.044, 0.846, 0.04), iron)
            if j == 0 or abs(x) > 1.6:
                blocks.add((x, -0.194, z + 0.08), (0.044, 0.378, 0.04), iron)
            if i % 2:
                blocks.add((x, -1.222, z + 0.59), (0.019, 0.019, 1.035), iron)
        for s in SIDES:
            rod((2.12 * s, 0, z + 1.09), (2.12 * s, -1.22, z + 1.09), 0.022, iron)
            for i in range(8):
                blocks.add((s * 2.12, -i * 0.15, z + 0.593), (0.021, 0.021, 1.043), iron)
        if j < 2:
            side = (-1) ** j
            for d in (-0.074, -0.708):
                o = box("Stringer", (0, d, z + 1.526), (4.28, 0.059, 0.148), iron, 0.007)
                o.rotation_euler.y = -side * 0.791
                rod((-side * 1.51, d, z + 0.981), (side * 1.51, d, z + 4.053), 0.024, iron)
            for i in range(16):
                x = side * (i - 7.5) * 0.189
                h = z + 0.12 + i * 0.192
                blocks.add((x, -0.39, h), (0.231, 0.684, 0.042), iron)
                if i % 2:
                    blocks.add((x, -0.707, h + 0.47), (0.022, 0.022, 0.989), iron)
    for x in (-1.94, -1.427):
        rod((x, -1.29, -0.48), (x, -1.29, 2.21), 0.021, iron)
        for z in (0.069, 1.083):
            box("Guide", (x, -1.241, z), (0.067, 0.17, 0.065), wire, 0.008)
    for i in range(9):
        rod((-1.94, -1.289, -0.435 + i * 0.301), (-1.427, -1.289, -0.435 + i * 0.301), 0.014, iron)
    blocks.build("Ironwork", 0.003, 1)


def tenement(width, base, rows, tone, escape_x=None):
    height = rows * 3.072 + 0.578
    box("Masonry", (0, 3, base + height / 2), (width, 6, height), brickwork(tone), 0.016)
    count = round(width / 2.4)
    for j in range(rows):
        for i in range(count):
            x = width * ((i + 0.5) / count - 0.5)
            z = base + 1.566 + j * 3.072
            kind = rng.choices([0, 1, 2, 3], weights=[6, 3, 1, 1])[0]
            g.place(component("Sash " + str(kind), sash, kind), (x, 0, z))
    for s in SIDES:
        x = s * (width / 2 - 0.181)
        box("End pier", (x, -0.05, base + height / 2), (0.374, 0.147, height), brickwork(tone), 0.007)
        rod((x - s * 0.32, -0.067, base), (x - s * 0.32, -0.067, base + height), 0.059, wire)
        for i in range(2 * rows):
            roundel(
                "Drain collar", (x - s * 0.32, -0.067, base + 0.42 + 1.54 * i), 0.072, 0.098, noir, 0.01
            )
    top = base + height
    stone = worn("chrome", 42, 0.62)
    for h, d, z, m in [
        (0.068, 0.176, -0.644, stone),
        (0.314, 0.151, -0.437, wire),
        (0.071, 0.267, -0.249, stone),
        (0.126, 0.351, -0.146, wire),
        (0.121, 0.47, -0.03, stone),
    ]:
        box("Crown", (0, -d / 2, top + z), (width, d, h), m, 0.008)
    for i in range(count * 6):
        box(
            "Dentil",
            (width * ((i + 0.5) / (count * 6) - 0.5), -0.182, top - 0.384),
            (0.198, 0.135, 0.226),
            stone,
            0.009,
        )
    if escape_x is not None:
        g.place(component("Fire stairs", escape), (escape_x, -0.161, base + 0.244))


def upper():
    lamp((11.427, 6.01, 9.566), (7.16, 2.82, 7.23), (2, 4), 840, "#4674ff", reflection=True)
    g.place(component("Hotel", tenement, 16.66, 4.508, 4, "#aa4433", 5.89), (7.19, -1.8, 0), pi / 2)
    g.place(
        component("Apartments", tenement, 23.68, 4.98, 4, "#8b4443", -6.95), (20.98, 5.9, 0), -pi / 2
    )


def neighbour(width, rows, tone):
    count = round(width / 2.4)
    pier = -width / count * (0.5 if count % 2 else 1)
    tenement(width, 3.963, rows, tone, pier if rows >= 3 else None)
    box("Ground floor", (0, 2, 1.983), (width, 4, 4.22), brickwork(tone))
    stone = worn("chrome", 69, 0.41)
    count = round(width / 3)
    w = width / count
    for j in range(count):
        x = (j + 0.5) * w - width / 2
        for i in range(9):
            box(
                "Pier",
                (x - w / 2 + 0.217, -0.135, 0.19 + 0.428 * i),
                (0.393, 0.341, 0.412),
                stone,
                0.014,
            )
        box("Shopfront", (x + 0.199, -0.028, 1.853), (w - 0.518, 0.067, 2.849), enamel, 0.013)
        face_frame(x + 0.199, -0.097, 1.853, w - 0.501, 2.865, 0.097, wire)
        for d in (-0.346, 0.346):
            box("Glazing bar", (x + 0.199 + d, -0.091, 1.853), (0.033, 0.092, 2.84), wire, 0.003)
        box("Transom", (x + 0.199, -0.091, 2.607), (w - 0.501, 0.094, 0.045), wire, 0.006)
        box("Sill", (x + 0.199, -0.118, 0.416), (w - 0.487, 0.248, 0.124), stone, 0.009)
    for z, d, h in [
        (3.526, 0.389, 0.136),
        (3.708, 0.317, 0.226),
        (3.863, 0.459, 0.092),
        (3.974, 0.663, 0.136),
    ]:
        box("Cornice", (0, -d / 2, z), (width, d, h), stone, 0.012)


def block():
    for i, (w, r, tone) in enumerate([(11, 3, "#694b4d"), (13, 2, "#aa5441"), (10, 4, "#746074")]):
        component(f"Neighbour {i}", neighbour, w, r, tone)
    for x, y, side, order in [
        (7.08, 6.511, 1, (0, 1, 2)),
        (7, -10.1, -1, (1, 2, 0)),
        (21, 17.72, 1, (2, 0, 1)),
        (21, -5.908, -1, (0, 2, 1)),
    ]:
        for i in order:
            w = (11, 13, 10)[i]
            g.place(f"Neighbour {i}", (x, y + side * w / 2, 0), pi / 2 if x < 10 else -pi / 2)
            y += side * w
    for y in (-40, 40):
        for i in range(3):
            g.place(
                f"Neighbour {i}", (3 + 11.32 * i, y + (0.32 if i == 2 else 0), 0), 0 if y > 0 else pi
            )
        box("Closing block", (14, y * 1.077, 4), (28, 2, 10), wire)
        for x, h in [(8.6, 12.21), (13, 10.844), (17.16, 11.438)]:
            box("Chimney", (x, y * 1.048, h), (0.77, 0.934, 2.084), brickwork("#764243"), 0.01)
            box("Chimney cap", (x, y * 1.048, h + 1.04), (0.88, 1.024, 0.141), wire, 0.01)
        lamp((14, 0.58 * y, 7), (14, y, 4), (9, 9), 2730, "#375eff")
