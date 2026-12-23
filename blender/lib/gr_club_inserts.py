"""Pickups for the Glass Room. All dimensions in metres, stage at +Y."""

from math import pi, sin, cos, tau
from contextlib import contextmanager
import bpy
from mathutils import Vector as V, Matrix
import sr_kit as k
import gr_kit as g
from gr_kit import box, roundel, lathe, rod, ball, ring, surface, cord, place
import gr_people as people
import gr_club_evening as evening
import gr_props as props
import figlib as pose
import glass_room as room

O = (0, 0, 0)
VIP = (-1.4, 1.46, 0)
VOLUNTEER = (-2.29, 1.71, 0)


@contextmanager
def group(name):
    parent = g.current
    c = g.group(name)
    yield c
    bpy.context.scene.collection.children.unlink(c)
    g.current = parent


def stock(names):
    if not g.library.is_file():
        raise FileNotFoundError("Build the club library with blender/build_club.py first")
    with bpy.data.libraries.load(str(g.library)) as (_, data):
        data.collections = names.split()
    if None in data.collections:
        raise ValueError(names)
    room.gold, room.wood, room.navy = g.brass, g.wood, g.material("midnight")
    room.black, room.chrome = g.dark, g.chrome


def suit(o, role):
    fabric = g.finish(role, 280, 0.58, 0, (1, 1, 1.5), 0.12)
    fabric.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.00021
    o.data.materials.clear()
    o.data.materials.append(fabric)
    if "female" not in o.name:
        # Preserve the fine tie stripes and ivory shirt on the packed suit UVs.
        shader = g.Shader(fabric)
        image = shader.node("TexImage")
        image.image = bpy.data.images.load(
            str(
                k.ROOT
                / "assets/mpfb/assets_pack/clothes/male_elegantsuit01/male_elegantsuit01_diffuse.png"
            ),
            check_existing=True,
        )
        luminance = shader.node("RGBToBW")
        shader.set(luminance.inputs[0], image.outputs[0])
        dye = shader.node("MixRGB")
        shader.set(
            dye.inputs[0], shader.math("MINIMUM", 1, shader.math("MULTIPLY", 31, luminance.outputs[0]))
        )
        shader.set(dye.inputs[1], shader.tree.nodes["Color Ramp"].outputs[0])
        shader.set(dye.inputs[2], image.outputs[0])
        shader.set(shader.tree.nodes["Principled BSDF"].inputs[0], dye.outputs[0])
    o.modifiers.new("Pressed seams", "SUBSURF").render_levels = 1
    o.modifiers.new("Turned edges", "SOLIDIFY").thickness = 0.0013


# Figure number, evening fabric, pitch, turn, gesture.
GUESTS = {
    "Toast": (31, "lipstick", 0.06, 22, "drink"),
    "Listen": (8, "midnight", 0.17, -28, "chin"),
    "Call": (45, "plum", 0.14, -18, "raise"),
    "Bid": (18, "ink", 0.08, 30, "bid"),
    "Aside": (7, "royal", 0.19, -33, "aside"),
    "Applaud": (6, "midnight", 0.035, 17, "clap"),
    "Look": (43, "oxblood", 0.08, 31, "chin"),
    "Watch": (1, "oxblood", .122, 11, "clap"),
    "Answer": (44, "ink", .098, -11, "bid"),
    "Lean": (36, "plum", 0.215, -35, "aside"),
}


def guest(name, featured=False, alias=None):
    number, role, pitch, turn, gesture = GUESTS[name]
    with group(alias or name) as c:
        rig = people.player(number, True, True)
        # Scale from shoe sole to seated hip, preserving each build.
        size = 0.59 / people.joint(rig, "LeftUpLeg").z
        rig.scale *= size
        rig.location *= size
        # The drum-player pose tucks the ankles under the seat frame.
        # Sit forward with feet together and shins nearly vertical.
        rig.location.z += .026
        for s, prefix in ((1,"Left"), (-1,"Right")):
            pose.aim(rig, prefix+"UpLeg", (s*.033,-1,-.128))
            pose.aim(rig, prefix+"Leg", (-s*.041,-.021,-1))
            pose.aim(rig, prefix+"Foot", (s*.16,-1,-.3))
        evening.plant_shoes(rig, c)
        pose.aim(rig, "Spine1", (0, -pitch, 1))
        pose.aim(rig, "Head", (0, 0.08, 1))
        pose.bend(rig, "Head", turn, "Y")
        head = people.joint(rig, "Head")
        for o in c.all_objects:
            if "elegantsuit" in o.name:
                suit(o, role)
            elif o.type == "MESH" and o.name.count(".") == 1:
                o.modifiers.new("Contour", "SUBSURF").render_levels = 1
        if name in ("Toast", "Aside", "Call"):
            pearl = g.material("ivory", 0.22, 0.25)
            neck = people.joint(rig, "Neck")
            # The back of the strand tucks inside the turned collar.
            for i in range(50):
                a = i * tau / 50
                front = max(0, cos(a))
                nape = max(0, -cos(a))
                offset = (
                    0.073 * sin(a),
                    -0.089 * front + 0.043 * nape - 0.005,
                    0.006 - 0.059 * front - 0.012 * nape,
                )
                ball("Pearl", neck + V(offset), (0.0054,) * 3, pearl)
        for s, prefix in ((1, "Left"), (-1, "Right")):
            for pb in rig.pose.bones:
                if pb.name.startswith(pose.P + prefix + "Hand") and pb.name != pose.P + prefix + "Hand":
                    pb.rotation_euler = (0, 0, 0)
            palm = (
                s * .113,
                -.396,
                .824 if gesture=="drink" else .816,
            )
            direction = (s * 0.08, -1, -0.133)
            across = (s, 0, 0)
            curl = 12
            if gesture == "drink" and s == 1:
                palm = (0.226, -0.334, head.z - 0.105)
                direction = (-0.54, -1, 0.12)
                across = (0, 0, -1)
                curl = 50
            elif gesture == "chin" and s == -1:
                palm = head + V((-0.062, -0.126, -0.075))
                direction = (0.3, 0.02, 1)
                across = (0, -1, 0)
                curl = 24
            elif gesture in ("raise", "bid") and s == (-1 if gesture == "raise" else 1):
                palm = (s * 0.318, -0.251, head.z + (0.235 if gesture == "raise" else 0.044))
                direction = (0.17 * s, -0.36, 1)
                across = (s, -0.47, 0)
                curl = 68
            elif gesture == "clap":
                palm = (s * 0.041, -0.398, head.z - 0.13 + 0.021 * s)
                direction = (-s * 0.14, -0.74, 1)
                across = (0, -1, -0.7)
                curl = 6
            elif gesture == "aside" and s == -1:
                palm = (-0.255, -0.354, 0.955)
                direction = (-0.24, -1, 0.55)
                across = (-1, 0, 0)
                curl = 11
            p = people.reach(rig, s, palm, curl, direction)
            people.roll_palm(rig, s, across)
            if gesture == "drink" and s == 1:
                props.coupe(p.x - 0.028, p.y - 0.013, p.z - 0.027, 0.116)
        evening.dress(rig, c, number, featured)


def seat(name, p, yaw, booth=False):
    if name not in bpy.data.collections:
        guest(name)
    if not booth:
        # Sit on the front half. Leave air between shins and nail heads.
        place("Chair", V(p)+V((-.047*sin(yaw),.047*cos(yaw),0)), yaw + pi)
    patron = place(name, p, yaw)
    if booth:
        patron.scale.z = (.616 - .042) / .616
    patron["audience"] = name


def preview_guests():
    stock("Chair")
    for i, name in enumerate(("Listen", "Toast", "Call", "Bid")):
        seat(name, ((i - 1.5) * 0.76, 0, 0), 0.36 - i * 0.2)
    box("Rehearsal floor", (0, 0, -0.04), (10, 10, 0.08), g.wood)


def occupied_table(position, second=False):
    # Leave the rear and side place settings free for the guests' hands.
    if "Shaded lamp" not in bpy.data.collections:
        with group("Shaded lamp"):
            props.lamp()
    name = "Small party" if second else "Supper"
    with group(name):
        props.pedestal()
        place("Bistro" if second else "Linen", O)
        place("Shaded lamp", (0.063, 0.053, 0.747 * 0.17)).scale = (0.83,) * 3
        props.coupe(0.234, -0.151, level=0.116)
        props.tumbler(-0.097, -0.201, level=0.03 if second else 0.051)
        if second:
            props.coupe(-0.255, -0.16, level=0)
            props.folded_linen(0.088, -0.248, 0.747, 0.175, 0.078, 1, 0.18)
        else:
            props.bud_vase(0.015, -0.134)
            props.folded_linen(-0.24, -0.148, 0.747, 0.123, 0.086, 1, -0.41)
            for z, m in ((0.749, g.red), (0.751, g.cloth), (0.753, g.red)):
                box("Matchbook", (0.121, -0.219, z), (0.048, 0.072, 0.0024), m, 0.001, 0.37)
    place(name, position)


def party():
    # Three chairs turned toward the action in the aisle. Keep both raised hands clear.
    occupied_table((1.64, 1.25, 0))
    seat("Toast", (0.935, 1.246, 0), 1.197)
    seat("Listen", (1.283, 1.905, 0), 0.445)
    seat("Call", (2.309, 1.378, 0), -1.073)


def rehearsal():
    stock("Chair Table Linen")
    party()
    box("Rehearsal floor", (0, 0, -0.04), (10, 10, 0.08), g.wood)


def imprint(stock, mask, ink):
    m = stock.copy()
    sh = g.Shader(m)
    path = g.library.with_name(mask + ".png")
    if not path.is_file():
        raise FileNotFoundError("Run .venv/bin/python blender/club_ink.py first")
    image = sh.node("TexImage", image=bpy.data.images.load(str(path), check_existing=True))
    image.image.colorspace_settings.name = "Non-Color"
    mixed = sh.node("MixRGB")
    base = sh.tree.nodes["Principled BSDF"].inputs["Base Color"]
    sh.set(mixed.inputs[0], image.outputs[0])
    sh.set(mixed.inputs[1], base.links[0].from_socket if base.is_linked else base.default_value[:])
    sh.set(mixed.inputs[2], k.col(ink))
    sh.set(base, mixed.outputs[0])
    return m


def map_print(obj, coord):
    uv = obj.data.uv_layers.new()
    for face in obj.data.polygons:
        for i in face.loop_indices:
            uv.data[i].uv = coord(obj.data.loops[i].vertex_index)


def card(index):
    paper = g.finish("cream", 670, 0.66)
    paper.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.000029
    for stop, tone in zip(paper.node_tree.nodes["Color Ramp"].color_ramp.elements, (0.78, 1.09)):
        stop.color = (*(tone * c for c in k.col("cream")[:3]), 1)

    def tent(u, v):
        # One scored sheet, crease radius about 1 mm.
        t = 2 * v - 1
        x = (0.5 - u) * 0.248
        bow = 0.003 * sin(index + u * 3.3) + 0.0022 * sin(4 * u + v * 5)
        # Round corners of the two standing feet and put a kink through
        # the card at the centre table. Keep the feet flush with the linen.
        d = max(0, .006-.248*min(u,1-u))
        edge = max(0, .006-.123*(1-abs(t)))
        corner = max(0, 1-.006/max(.0001,(d*d+edge*edge)**.5))
        x -= d*corner*(1 if u<.5 else -1)
        curl = max(0, .041-.248*u-.13*abs(t))
        bow += (.29 if index==2 else .055)*curl
        bow += .0013*cos(21*u+index)*max(0,1-abs(t)*11)
        return (
            x,
            -t * .052 + bow,
            edge*corner + .113*(1 - (t*t + .00016)**.5) - (.17 if index==2 else .012)*curl + 0.001 + 0.002 * cos(5 * u + index) * (1 - t * t),
        )

    # Finger oil on the edge and a narrow discolouration at the score.
    sh = g.Shader(paper)
    uv = sh.node("TexCoord").outputs["UV"]
    split = sh.node("SeparateXYZ")
    sh.set(split.inputs[0], uv)
    distance = sh.distance(uv, (.085 if index%2==0 else .92, .28+.06*sin(index), 0))
    oval = sh.fade(sh.math("MULTIPLY", 10, distance))
    ridge = sh.math("SINE", sh.math("MULTIPLY", 1400, distance))
    thumb = sh.math("MULTIPLY", oval, sh.math("ADD", .235, sh.math("MULTIPLY", .103, ridge)))
    score = sh.math("ABSOLUTE", sh.math("SUBTRACT", split.outputs[1], .98))
    stain = sh.node("MixRGB")
    sh.set(stain.inputs[0],sh.math("ADD",thumb,sh.math("MULTIPLY",.26,sh.fade(sh.math("MULTIPLY",37,score)))))
    sh.set(stain.inputs[1],sh.tree.nodes["Color Ramp"].outputs[0])
    sh.set(stain.inputs[2],k.col("walnut"))
    sh.set(sh.tree.nodes["Principled BSDF"].inputs[0],stain.outputs[0])
    shell = surface("Book fold", paper, 112, 96, tent, thickness=.00068)
    shell.data.materials.append(imprint(paper, f"guest{index}", "midnight"))
    for f in shell.data.polygons:
        if f.index < 112 * 48:
            f.material_index = 1
    map_print(shell, lambda i: ((i % 113) / 112, (i // 113) / 48))
    # Two-key ruled border, blind impression inside a narrow bronze filet.
    for d, r, m in [(0.006, 0.00053, g.brass), (0.0085, 0.00025, g.wood)]:
        path = []
        for i in range(4):
            for j in range(49):
                t = j / 49
                u = (t, 1, 1 - t, 0)[i]
                v = (0, t, 1, 1 - t)[i]
                p = V(
                    tent(
                        d / 0.248 + u * (1 - 2 * d / 0.248), 0.5 * (d / 0.123 + v * (1 - 2 * d / 0.123))
                    )
                )
                path.append(p + V((0, 0.00035, 0.00018)))
        cord("Blind rule", path, r, m, True)


def card_pair(i):
    if "Reservation" not in bpy.data.collections:
        with group("Reservation"):
            props.pedestal()
    for j in range(2):
        with group(f"Name {2 * i + j}"):
            card(2 * i + j)
    x = 1.99 - 1.87 * i
    y = 1.25 + 0.09 * i
    place("Reservation", (x, y, 0))
    place(("Bistro", "Linen", "Damask")[i], (x, y, 0))
    for j, s in enumerate((1, -1)):
        place(
            "Chair",
            (x + s * 0.37, y - 0.595 - 0.042 * sin(8 * i + j), 0),
            s * (0.4 + 0.18 * sin(i + j)),
        )
        place(
            f"Name {2 * i + j}",
            (x + s * 0.166, y + 0.092 + 0.026 * cos(i * 2 + j), 0.747),
            s * 0.091 + 0.08 * sin(i + j),
        )
    props.coupe(x + 0.322, y - 0.123, level=0)
    props.coupe(x - 0.33, y - 0.127, level=0)
    props.folded_linen(x, y - 0.216, 0.747, 0.153, 0.107, 1, 0.26)
    return (x, y + 0.115, 0.802)


def dim_practicals(level):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Emission Strength"].default_value *= level
            elif n.type == "EMISSION":
                n.inputs["Strength"].default_value *= level


def booth_place(p, a):
    return (p[0]+.745*sin(a),p[1]-.745*cos(a),p[2])


def booth_table(name,p,yaw):
    # Leave space for the fall of the dresses between cushion and linen.
    table = place(name, (p[0],p[1]+.39,p[2]), yaw)
    table.scale.xy = (.72,.72)


def house_party(tote=False,bridge=False):
    """The six seats reserved for the names are kept free. Fill the flanks
    and two tiers of booths, allowing room for full skirts."""
    rows = [
        ("Watch","Listen"),("Lean","Look"),("Call","Bid"),("Answer","Aside"),
        ("Listen","Call"),("Toast","Applaud"),("Look","Lean"),("Bid","Watch"),
    ]
    for i, names in enumerate(rows):
        x = (-5.31,-2.36,2.36,5.31)[i%4]
        y,z = (-1.29,.12) if i<4 else (-3.82,.24)
        # The camera looks up from the right terrace in the tote shots.
        if tote and i==2:
            continue
        p = (x,y,z)
        place("Booth",p)
        booth_table("Coffee" if i%2 else "Table",p,.33*i)
        for a,name in zip((-.647,.647),names):
            seat(name,booth_place(p,a),pi+.41*a,True)
    for s, names in ((-1,("Listen","Toast","Call")), (1,("Look","Applaud","Answer"))):
        x,y = (3.495,.49) if tote and s==1 else ((3.66 if bridge else 4.31)*s,1.25)
        if not bridge and not tote and s<0:
            x -= .55  # two chair backs, braid and nail-head clearance at the last place card
        place("Table",(x,y,0))
        angles = (-.68,.42,1.92) if tote and s==1 else (-1.38,.21,1.64)
        if tote and s<0:
            angles = (-1.57,0,1.57,pi)
            names = (*names,"Applaud")
        for a,name in zip(angles, names):
            seat(name,(x+1.071*sin(a),y-1.071*cos(a),0),pi+a*.89)


def stalls(occupied=False, exit_house=False):
    room.parquet()
    carpet = room.carpet()
    box("Aisle", (0, -2.68, 0.003), (1.99, 6.5, 0.006), carpet, 0.002)
    for s in (-1, 1):
        box("Binding", (s * 0.963, -2.68, 0.007), (0.028, 6.5, 0.006), g.brass, 0.002)
        for y, z in ((-1.45, 0.12), (-3.95, 0.24)):
            box("Terrace", (s * 3.95, y, z / 2), (5.9, 2.5, z), carpet, 0.01)
            box("Nosing", (s * 3.95, y + 1.25, z - 0.02), (5.9, 0.02, 0.035), g.brass, 0.004)
        for y in (-5, -3, -1, 1, 3, 5):
            place("Bay", (s * 6.94, y, 0), -s * pi / 2)
        for x in (() if occupied else (2.36, 5.31)):
            p = (s * x, -1.29, 0.12)
            place("Booth", p)
            if exit_house:
                booth_table("Table",p,-s*x)
            else:
                place("Coffee" if s > 0 else "Table", p, -s * x)
    for x in (-6, -4, -2, 0, 2, 4, 6):
        place("Bay", (x, -5.934, 0), pi)


DINING = "Bay Booth Party Table Coffee Chair Linen Damask Bistro"


def reservations():
    stock(DINING)
    dim_practicals(0.103)
    stalls(occupied=True)
    house_party()
    spots = []
    for i in range(3):
        p = card_pair(i)
        x, y, z = p
        # One companion at the end of each table. The two named chairs
        # still read as vacant when the pinspots come up.
        seat(("Applaud","Aside","Watch")[i],(x-1.058,y-.07,0),1.82)
        k.area_light("Pool on chairs", (x - 0.31, y - 0.88, 1.9), (x, y, 0.9), 12, 0.77, "key")
        for side in (-1, 1):
            focus = (x + side * 0.164, y, 0.799)
            spots.append(room.light((x + side * 0.29, y + 1.51, 2.94), "ivory", 398, 0.033, focus, 8.1))
    k.area_light("House low", (0, 3.1, 2.97), (0, 1.1, 0.63), 48, 4, "rim")
    k.area_light("Bar", (-1, -3, 3), (0, -1, 0.7), 49, 4, "key")
    return spots


def enamel():
    m = g.finish("black", 84, 0.21, 0.03)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Coat Weight"].default_value = 0.48
    p.inputs["Coat Roughness"].default_value = 0.17
    m.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.000027
    return m


def front_pin(x, y, z, r=0.006):
    rod((x, y + 0.004, z), (x, y - 0.001, z), r, g.brass, "Machine screw")
    slot = box("Worn slot", (x, y - 0.0012, z), (r * 1.35, 0.0005, r * 0.19), g.dark, 0.00016)
    slot.rotation_euler.y = g.rng.uniform(-pi, pi)


def dial(bakelite):
    with group("Return dial"):
        roundel("Escutcheon", O, 0.072, 0.012, bakelite, 0.004)
        roundel("Porcelain", (0, 0, 0.0064), 0.062, 0.003, g.china, 0.001)
        ring((0, 0, 0.008), 0.065, 0.001, g.brass)
        roundel("Dial plate", (0, 0, 0.01), 0.0608, 0.005, g.brass, 0.001)
        for i in range(10):
            a = 0.13 + i * 0.526
            p = (0.046 * cos(a), 0.046 * sin(a), 0.0126)
            roundel("Recess", p, 0.0102, 0.00042, g.dark)
            ring(p, 0.0104, 0.0011, g.chrome)
            roundel("Well", (p[0], p[1], 0.01289), 0.0089, 0.00015, g.china)
        roundel("Dial drum", (0, 0, 0.013), 0.031, 0.008, bakelite, 0.003)
        roundel("Card under mica", (0, 0, 0.017), 0.022, 0.001, g.china)
        ring((0, 0, 0.017), 0.023, 0.00145, g.brass)
        for r in (0.026, 0.028):
            ring((0, 0, 0.0167), r, 0.00042, g.chrome)
        cord(
            "Finger stop",
            g.rounded_path(
                [(0.047, -0.049, 0.005), (0.047, -0.049, 0.024), (0.025, -0.029, 0.024)], 0.004
            ),
            0.0032,
            g.chrome,
        )
    wheel = place("Return dial", (0, -0.065, 0.093))
    wheel.scale = (0.824,) * 3
    wheel.rotation_euler.x = 0.572


def telephone():
    """Desk set with inclined dial, switch hooks, moulded receiver and braided leads."""
    black = enamel()
    box("Rubber foot", (0, 0, 0.009), (0.223, 0.242, 0.017), g.dark, 0.007)
    box("Skirt", (0, 0, 0.025), (0.235, 0.25, 0.034), black, 0.012)
    # Sections of the injection moulding, half-width, depth, offset, height.
    sections = [
        (0.114, 0.122, 0, 0.027),
        (0.114, 0.122, 0, 0.039),
        (0.112, 0.121, 0, 0.046),
        (0.106, 0.119, 0, 0.053),
        (0.099, 0.078, 0.032, 0.108),
        (0.097, 0.063, 0.042, 0.119),
        (0.092, 0.057, 0.043, 0.128),
        (0.082, 0.052, 0.045, 0.132),
        (0.001, 0.001, 0.045, 0.132),
    ]

    def shell(u, v):
        w, d, y, z = sections[round(v * (len(sections) - 1))]

        def square(t):
            return t / (abs(t) + 0.000001) ** 0.754

        return w * square(cos(tau * u)), y + d * square(sin(tau * u)), z

    surface("Bakelite", black, 120, len(sections) - 1, shell, True)
    dial(black)
    for s in (-1, 1):
        for y in (0.009, 0.087):
            box("Cradle", (s * 0.065, y, 0.14), (0.024, 0.018, 0.062), black, 0.008)
        roundel("Plunger", (s * 0.065, 0.048, 0.139), 0.011, 0.026, g.chrome, 0.002)
        # Two flaring ends, a threaded cover and a raised shoulder at the seam.
        p = (s * 0.121, 0.048, 0.106)
        profile = [
            (0, 0),
            (0.042, 0),
            (0.046, 0.003),
            (0.047, 0.008),
            (0.047, 0.019),
            (0.045, 0.023),
            (0.043, 0.026),
            (0.043, 0.036),
            (0.04, 0.053),
            (0.034, 0.067),
            (0.022, 0.075),
            (0.012, 0.077),
            (0, 0.077),
        ]
        lathe("Receiver", p, profile, black, 80)
        for z, r in ((0.01, 0.047), (0.022, 0.045), (0.028, 0.043)):
            ring((p[0], p[1], p[2] + z), r, 0.00084, g.dark)
        for i in range(5):
            t = g.rng.uniform(-2.8, -0.6)
            cord(
                "Handling wear",
                [
                    (
                        p[0] + 0.0471 * cos(t + j * 0.003),
                        p[1] + 0.0471 * sin(t + j * 0.003),
                        0.119 + 0.00038 * i,
                    )
                    for j in range(25)
                ],
                0.000074,
                g.wood,
            )

    def grip(u, v):
        q = 2 * v - 1
        return (
            0.132 * q,
            (0.021 + 0.013 * q**4) * cos(tau * u) + 0.048,
            0.185 - 0.033 * q * q + (0.016 + 0.006 * q * q) * sin(tau * u),
        )

    surface("Handset", black, 64, 64, grip, True)
    # The slack receiver flex crosses the lip of the stand and hangs in a U.
    path = []
    for i in range(1101):
        t = i / 1100
        radius = 0.008 * sin(pi * t) ** 0.25
        a = 68 * pi * t
        path.append(
            (
                -0.156 - 0.082 * sin(pi * t) + 0.054 * t - 0.054 * sin(tau * t) + radius * cos(a),
                0.058 - 0.107 * t + radius * sin(a),
                0.144 - 0.102 * t - 0.31 * sin(pi * t) ** 2,
            )
        )
    cord("Coiled lead", path, 0.00232, black)
    for x, y, z in (path[0], path[-1]):
        rod((x + 0.01, y, z), (x - 0.009, y, z), 0.0067, g.dark, "Grommet")
    cord(
        "Line cord",
        g.rounded_path(
            [
                (0, 0.096, 0.033),
                (0.04, 0.159, 0.006),
                (0.07, 0.206, 0.001),
                (0.079, 0.217, -0.034),
                (0.082, 0.204, -0.61),
                (0.062, 0.266, -0.789),
                (0.004, 0.373, -0.808),
                (-0.44, 0.56, -0.808),
                (-1.07, 0.55, -0.808),
            ],
            0.115,
            steps=24,
        ),
        0.004,
        black,
    )


def exchange():
    """Turned walnut telephone stand, with inset leather top."""
    with group("Telephone"):
        telephone()
    place("Telephone", (0, 0, 0.813), 0.085)
    lathe(
        "Walnut stand",
        O,
        [
            (0, 0),
            (0.194, 0),
            (0.203, 0.012),
            (0.196, 0.033),
            (0.169, 0.048),
            (0.1, 0.061),
            (0.077, 0.09),
            (0.048, 0.11),
            (0.037, 0.144),
            (0.037, 0.194),
            (0.031, 0.211),
            (0.031, 0.63),
            (0.042, 0.663),
            (0.047, 0.682),
            (0.051, 0.735),
            (0.134, 0.764),
            (0.195, 0.767),
            (0.2, 0.771),
            (0.2, 0.806),
            (0.196, 0.81),
            (0, 0.81),
        ],
        g.wood,
        96,
    )
    for z, r in (
        (0.025, 0.2),
        (0.136, 0.04),
        (0.181, 0.038),
        (0.671, 0.046),
        (0.709, 0.05),
        (0.774, 0.199),
        (0.801, 0.199),
    ):
        ring((0, 0, z), r, 0.003, g.brass)
    roundel("Inlaid hide", (0, 0, 0.81), 0.186, 0.006, g.velvet, 0.002)
    ring((0, 0, 0.813), 0.18, 0.0011, g.brass)


def carrier():
    with group("Dispatch"):
        # The bore and return flange are hollow. A felt seal rides on each cap.
        lathe(
            "Bell throat",
            O,
            [
                (0.082, 0),
                (0.083, 0.072),
                (0.087, 0.105),
                (0.097, 0.136),
                (0.114, 0.153),
                (0.119, 0.16),
                (0.116, 0.165),
                (0.109, 0.165),
                (0.088, 0.146),
                (0.078, 0.124),
                (0.074, 0.095),
                (0.074, 0),
            ],
            g.brass,
            104,
        )
        ring((0, 0, 0.162), 0.115, 0.006, g.brass)
        lathe(
            "Leather carrier",
            O,
            [(0.062, 0.051), (0.063, 0.123), (0.064, 0.224), (0.062, 0.236), (0, 0.236)],
            g.finish("oxblood", 158, 0.52),
            80,
        )
        for z in (0.151, 0.217):
            roundel("End band", (0, 0, z), 0.066, 0.017, g.brass, 0.002)
            ring((0, 0, z), 0.066, 0.0023, g.wood)
        roundel("Felt buffer", (0, 0, 0.236), 0.071, 0.019, g.dark, 0.004)
        roundel("Cap", (0, 0, 0.247), 0.062, 0.01, g.brass, 0.003)
        roundel("Recess", (0, 0, 0.252), 0.044, 0.004, g.wood, 0.001)
        ring((0, 0, 0.254), 0.046, 0.002, g.brass)
        for s in (-1, 1):
            g.screw((0, s * 0.053, 0.253), g.dark)
        cord(
            "Folded handle",
            g.rounded_path(
                [(-0.032, 0, 0.25), (-0.032, 0, 0.274), (0.032, 0, 0.274), (0.032, 0, 0.25)], 0.013
            ),
            0.005,
            g.brass,
        )
    place("Dispatch", (0, -0.012, 1.104)).rotation_euler.x = 1.73


def tube():
    dark = g.finish("walnut", 53, 0.34, 0.62, (2, 2, 13))
    metal = g.finish("brass", 56, 0.32, 0.8, (1, 1, 6))
    lathe(
        "Dispatch pedestal",
        O,
        [
            (0, 0),
            (0.178, 0),
            (0.18, 0.029),
            (0.167, 0.04),
            (0.155, 0.047),
            (0.15, 0.067),
            (0.102, 0.107),
            (0.078, 0.153),
            (0.078, 0.82),
            (0.096, 0.862),
            (0.107, 0.901),
            (0.109, 1.192),
            (0.105, 1.25),
            (0.079, 1.28),
            (0.078, 4.03),
        ],
        metal,
        96,
    )
    for i in range(32):
        a = i * pi / 16
        roundel("Reed", (0.078 * cos(a), 0.078 * sin(a), 0.492), 0.0034, 0.632, dark, 0.0015)
    for z in (0.155, 0.82, 1.285, 1.784, 2.84, 3.97):
        roundel("Coupling", (0, 0, z), 0.09, 0.062, dark, 0.005)
        for h in (-0.024, 0.024):
            ring((0, 0, z + h), 0.09, 0.005, g.brass)
        for i in range(8):
            a = i * pi / 4
            ball("Rivet", (0.09 * cos(a), 0.09 * sin(a), z), (0.006,) * 3, g.brass)
    for z in (0.901, 0.927, 1.219, 1.242):
        ring((0, 0, z), 0.109, 0.006, g.brass)
    for x in (-0.121, 0.121):
        rod((x, 0.032, 0.068), (x, 0.032, 4.03), 0.014, dark, "Return line")
        for z in (0.56, 1.285, 1.784, 2.84, 3.97):
            box("Saddle", (x * 0.765, 0.033, z), (0.109, 0.049, 0.029), g.brass, 0.006)
            front_pin(x, 0.008, z)
    carrier()
    rod((0.081, 0, 1.05), (0.166, 0, 1.05), 0.052, dark, "Valve")
    rod((0.15, 0, 1.05), (0.176, 0, 1.05), 0.046, g.brass, "Lever pivot")
    rod((0.166, 0, 1.05), (0.259, -0.115, 1.293), 0.012, g.brass, "Lever", top=0.009)
    rod((0.259, -0.115, 1.293), (0.289, -0.15, 1.364), 0.019, g.dark, "Grip", top=0.025)
    ball("Palm rest", (0.289, -0.15, 1.364), (0.028,) * 3, enamel())
    for i in range(9):
        x = g.rng.uniform(-0.04, 0.04)
        cord(
            "Sleeve rub",
            [
                (
                    x + 0.012 * t,
                    -((0.078**2 - (x + 0.012 * t) ** 2) ** 0.5) - 0.00006,
                    1.411 + 0.002 * i + t * 0.00045,
                )
                for t in range(2)
            ],
            0.00019,
            dark,
        )


def exit_station(offset=O):
    with group("Push to send"):
        tube()
    with group("Trunk call"):
        exchange()
    mount = k.empty("Send station", offset)
    place("Mic", (-0.32, 3.18, 0.45), parent=mount)
    place("Push to send", (0.22, 3.39, 0.45), -0.31, mount)
    place("Trunk call", (-0.81, 3.293, 0.45), 0.18, mount)
    cord(
        "Microphone lead",
        g.rounded_path(
            [
                (-0.32, 3.18, 0.461),
                (-0.2, 3.48, 0.455),
                (0.02, 3.69, 0.455),
                (1.24, 3.78, 0.455),
                (2.7, 3.44, 0.455),
            ],
            0.32,
        ),
        0.005,
        g.dark,
    ).parent = mount


def coffee_mark():
    """Wicking into the linen itself. Position is the retired cup's local centre."""
    sheet = next(iter(bpy.data.collections["Linen"].objects))
    m = sheet.active_material.copy()
    sheet.active_material = m
    sh = g.Shader(m)
    pos = sh.node("TexCoord").outputs["Object"]
    d = sh.distance(pos, (0.257, 0.158, 0.747))

    def noise(scale):
        node = sh.node("TexNoise")
        sh.set(node.inputs[0], pos)
        sh.set(node.inputs["Scale"], scale)
        return node.outputs[0]

    def mul(a, b):
        return sh.math("MULTIPLY", a, b)

    def add(a, b):
        return sh.math("ADD", a, b)

    # A dragged wet outer rim, lighter inside, a broken partial second print.
    radius = add(d, add(mul(noise(88), 0.004), mul(noise(1220), 0.0024)))

    def feather(x, width):
        return sh.math("MAXIMUM", 0, add(1, mul(sh.math("ABSOLUTE", x), -1 / width)))

    wet = feather(add(radius, -0.043), 0.0037)
    outer = feather(add(radius, -0.0444), 0.00132)
    pool = sh.math("MINIMUM", 1, sh.math("MAXIMUM", 0, mul(add(0.045, mul(radius, -1)), 480)))
    coffee = add(mul(0.29, pool), add(mul(0.82, wet), mul(0.61, outer)))
    stain = mul(coffee, add(0.27, mul(noise(28), 1.16)))
    for x, y, r in (
        (0.213, 0.177, 0.0028),
        (0.215, 0.191, 0.0018),
        (0.217, 0.184, 0.0042),
        (0.286, 0.111, 0.0014),
        (0.295, 0.132, 0.002),
    ):
        dot = feather(sh.distance(pos, (x, y, 0.747)), r)
        stain = add(stain, mul(dot, 1.8))
    drier = feather(sh.distance(pos, (0.219, 0.15, 0.747)), 0.034)
    thread = sh.node("SeparateXYZ")
    sh.set(thread.inputs[0], pos)
    warp, weft = [sh.math("SINE", mul(tau / 0.00083, t)) for t in thread.outputs[:2]]
    fibres = mul(add(0.98, mul(0.17, mul(warp, weft))), add(1, mul(-0.85, drier)))
    stain = mul(stain, fibres)
    mixed = sh.node("MixRGB")
    base = sh.tree.nodes["Principled BSDF"].inputs[0]
    sh.set(mixed.inputs[0], sh.math("MINIMUM", 0.94, stain))
    sh.set(mixed.inputs[1], base.links[0].from_socket)
    sh.set(mixed.inputs[2], k.lin("#753311"))
    sh.set(base, mixed.outputs[0])


def coffee_table():
    coffee_mark()
    from gr_club_exit import CHAIR_END, CHAIR_ANGLE
    with group("Absent setting"):
        props.pedestal()
        place("Linen", O)
        props.tumbler(-0.28, -0.077)
        toast = (g.finish("walnut", 760), g.finish("key", 710), g.finish("brass", 900))
        for i in range(27):
            x, y = g.rng.choice(((0.184, 0.152), (0.236, 0.234), (0.161, 0.201), (0.284, 0.091)))
            r = g.rng.uniform(0.00065, 0.00265)
            p = (x + g.rng.uniform(-0.026, 0.026), y + g.rng.uniform(-0.018, 0.018), 0.747 + r * 0.37)
            crumb = ball("Crumb", p, (r, 1.39 * r, 0.786 * r), toast[i % 3])
            crumb.rotation_euler = (0.34 * i, 0.31 * i, i)
            for v in crumb.data.vertices:
                v.co *= g.rng.uniform(0.79, 1.21)
    place("Absent setting", VIP)
    place("TV", VIP, -0.52)
    with group("Pushed back"):
        place("Chair", O)
        props.napkin(0.025, 0.019, 0.512, 1.78)
    place("Pushed back", CHAIR_END, CHAIR_ANGLE)


BOARD = (3.911, 2.89, 2.686)
PITCH = 0.368


def drum(x, metal, black):
    rod((x - 0.179, 0.099, 0), (x + 0.179, 0.099, 0), 0.084, black, "Split flap drum")
    for s in (-1, 1):
        rod((x + s * 0.167, 0.099, 0), (x + s * 0.174, 0.099, 0), 0.113, metal, "Index wheel")
        for j in range(10):
            a = j * tau / 10
            rod(
                (x + s * 0.161, 0.099 + 0.094 * cos(a), 0.094 * sin(a)),
                (x + s * 0.179, 0.099 + 0.094 * cos(a), 0.094 * sin(a)),
                0.005,
                g.brass,
                "Trunnion",
            )
        box("Guide", (x + s * 0.177, 0.001, 0), (0.017, 0.076, 0.5), black, 0.003)
        for direction in (-1, 1):
            z = 0.226 * direction
            box("Bank stop", (x + s * 0.131, -0.017, z), (0.019, 0.036, 0.029), metal, 0.004)
            front_pin(x + s * 0.131, -0.035, z, 0.004)
        box("Journal", (x + s * 0.167, -0.017, 0), (0.026, 0.033, 0.062), metal, 0.006)
        for z in (-0.019, 0.019):
            front_pin(x + s * 0.166, -0.034, z, 0.0048)
        rod((x + s * 0.152, -0.017, 0), (x + s * 0.171, -0.017, 0), 0.013, g.brass, "Bearing")
    for direction in (-1, 1):
        for j in range(1, 5):
            stack = box(
                "Waiting leaves", (x, 0.014 * j, 0.121 * direction), (0.316, 0.004, 0.221), black, 0.002
            )
            stack.rotation_euler.x = -0.074 * direction * j
            box("Leaf edge", (x, 0.024 * j, 0.231 * direction), (0.313, 0.003, 0.0013), metal, 0.00055)
        for i in range(4):
            z = direction * (0.249 + 0.004 * i)
            box("Reveal", (x, 0.003, z), (0.331, 0.027, 0.0023), metal, 0.001)
    g.face_frame(x, -0.005, 0, 0.337, 0.484, 0.008, metal, 0.015)


def flap(old, new, stock):
    """A two-sided leaf. The underside carries the bottom half of the following digit."""
    key = "Fall " + old + " to " + new
    if key in bpy.data.collections:
        return key
    with group(key):
        box("Japanned aluminium", (0, 0, 0.112), (0.319, 0.004, 0.216), stock, 0.0018)
        for s, digit in ((-1, old), (1, new)):
            if digit != " ":
                m = imprint(stock, "wheel" + digit, "ivory")
                # Matte neutral print under the hood. Keep a little
                # diffuse shading so the falling leaves still turn in light.
                sh = g.Shader(m)
                shader = sh.tree.nodes["Principled BSDF"]
                ink = shader.inputs[0].links[0].from_socket
                level = sh.node("RGBToBW")
                sh.set(level.inputs[0],ink)
                sh.set(shader.inputs[0], sh.math("MULTIPLY",.065,level.outputs[0]))
                sh.set(shader.inputs["Emission Color"],level.outputs[0])
                shader.inputs["Emission Strength"].default_value = 2.12
                shader.inputs["Specular IOR Level"].default_value = .014
                face = surface(
                    "Stoved enamel",
                    m,
                    1,
                    1,
                    lambda u, v: ((u - 0.5) * 0.31, s * 0.00204, 0.004 + 0.216 * v),
                )
                map_print(face, lambda i: (i % 2, 0.5 - s * (0.004 + 0.216 * (i // 2)) / 0.44))
        for i in range(11):
            x = (i - 5) * 0.027
            rod(
                (x - 0.0129, 0, 0),
                (x + 0.0129, 0, 0),
                0.0043,
                g.brass if i % 2 else g.dark,
                "Piano hinge",
            )
        for direction in (-1, 1):
            box(
                "Polished edge",
                (0, direction * 0.00186, 0.218),
                (0.313, 0.00056, 0.0015),
                g.wood,
                0.0002,
            )
            for i in range(14):
                x = g.rng.uniform(-0.154, 0.154)
                z = g.rng.uniform(0.2169, 0.219)
                cord(
                    "Nick",
                    [
                        (x, direction * 0.00204, z),
                        (x + g.rng.uniform(0.001, 0.015), direction * 0.00204, z + 0.00037),
                    ],
                    0.00031,
                    g.chrome,
                )
    return key


def board_case():
    metal = g.finish("brass", 73, 0.32, 0.78, (1, 5, 15))
    black = enamel()
    box("Back pan", (0, 0.233, 0), (1.278, 0.073, 0.642), black, 0.024)
    g.face_frame(0, 0.116, 0, 1.203, 0.576, 0.068, black, 0.242, 0.012)
    g.face_frame(0, -0.007, 0, 1.232, 0.613, 0.043, metal, 0.056, 0.008)
    g.face_frame(0, -0.031, 0, 1.18, 0.561, 0.009, g.brass, 0.016)
    g.face_frame(0, -0.034, 0, 1.257, 0.632, 0.009, g.brass, 0.012)
    for s in (-1, 1):
        for i in range(11):
            x = 0.121 * (i - 5)
            front_pin(x, -0.0372, s * 0.302, 0.0073)
        for j in range(-2, 3):
            front_pin(s * 0.612, -0.0372, j * 0.113, 0.0073)
        for j in range(7):
            box(
                "Cooling vent",
                (s * 0.637, 0.124, (j - 3) * 0.048),
                (0.004, 0.169, 0.024),
                g.dark,
                0.003,
            )
            box(
                "Louvre",
                (s * 0.642, 0.124, (j - 3) * 0.048 + 0.01),
                (0.014, 0.183, 0.007),
                metal,
                0.003,
            )
        rod((s * 0.501, 0.182, 0.26), (s * 0.501, 0.182, 1.76), 0.019, metal, "Hanger")
        for z in (0.354, 0.47, 1.54):
            roundel("Lock nut", (s * 0.501, 0.182, z), 0.026, 0.045, g.brass, 0.004)
        box("Strap", (s * 0.501, 0.172, 0), (0.069, 0.23, 0.664), metal, 0.005)
        box("Hook", (s * 0.48, -0.097, 0.345), (0.032, 0.266, 0.024), metal, 0.004)
    for i in (-1, 0, 1):
        drum(PITCH * i, metal, black)
    # Rolled brass hood, white enamel inside, continuous frosted lamp.
    surface(
        "Reflector hood",
        metal,
        2,
        48,
        lambda u, v: (1.27 * (u - 0.5), -0.223 + 0.126 * cos(pi * v), 0.342 + 0.082 * sin(pi * v)),
        thickness=0.006,
    )
    for s in (-1, 1):
        rod(
            (-0.636, -0.223 + s * 0.126, 0.342),
            (0.636, -0.223 + s * 0.126, 0.342),
            0.006,
            g.brass,
            "Rolled rim",
        )
        ring((s * 0.599, -0.223, 0.345), 0.027, 0.006, metal).rotation_euler.y = pi / 2
        rod((s * 0.58, -0.223, 0.345), (s * 0.63, -0.223, 0.345), 0.026, black, "Socket")
    rod((-0.58, -0.223, 0.345), (0.58, -0.223, 0.345), 0.019, g.material("key", glow=2.7), "Opal tube")


def tote(trial=False):
    stock("Wings Drop Chair Table Booth Coffee")
    dim_practicals(0.025)
    with group("Counter"):
        board_case()
    place("Counter", BOARD)
    if not trial:
        place("Wings", O)
        # Extend only the backing velvet above the crop. Omit hidden trim.
        for o in bpy.data.collections["Drop"].objects:
            if o.name.startswith("Pinch"):
                g.attach(o.copy()).scale.z = 1.35
        # Looking from the aisle past the last table. The hood and stripes
        # of light are forward of the guests, leaving only their profiles.
        house_party(tote=True)
    x, y, z = BOARD
    k.area_light("Hood", (x, y - 0.288, z + 0.294), BOARD, 5.7, 1.12, "ivory", size_y=0.045)
    k.area_light("Rail", (x - 1.91, y - 1.76, z + 0.97), BOARD, 86, 0.57, "key", size_y=1.97)
    k.area_light("Silk", (x + 2.17, y - 1.569, z - 0.76), BOARD, 62, 0.38, "rim", size_y=1.44)
    k.area_light("Velvet", (x + 0.75, 2.9, 1.65), (x, 3.6, 2.72), 36, 1.33, "lipstick")
    leaf = g.finish("shadow", 143, .93, 0)
    leaf.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .015
    leaf.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.000076
    return leaf


def wheel(i, states, finish):
    # A bottom leaf already down, then one double-faced leaf per change,
    # and the final upright leaf. Only the outer leaves show at rest.
    leaves = []
    for j, (a, b) in enumerate(zip(" " + states, states + " ")):
        leaf = place(flap(a, b, finish), BOARD)
        leaf.location.x += PITCH * (i - 1)
        leaves.append(leaf)
    rod(
        (BOARD[0] + PITCH * (i - 1) - 0.162, BOARD[1] - 0.017, BOARD[2]),
        (BOARD[0] + PITCH * (i - 1) + 0.162, BOARD[1] - 0.017, BOARD[2]),
        0.004,
        g.brass,
        "Axle",
    )
    return leaves


# Just for the three pools. Rotate the complete ringside setting to show
# the lens, socket and screen from the stalls.
BRIDGE_TABLE = V((-1.73, 1.59, 0))
BRIDGE_YAW = -2.95
BRIDGE_SEAT = BRIDGE_TABLE + Matrix.Rotation(BRIDGE_YAW, 3, "Z") @ (V(VOLUNTEER) - V(VIP))


def volunteer():
    x, y, _ = BRIDGE_SEAT
    chair = k.empty("Volunteer chair", BRIDGE_SEAT)
    chair.rotation_euler.z = BRIDGE_YAW - .79
    room.tv.set_back(chair)
    for source in bpy.data.collections["Chair"].objects:
        obj = k.link(source.copy())
        obj.parent = chair
        if source.name.startswith("Back"):
            obj.data = obj.data.copy()
            back = obj
    probe = k.probe(loc=(x, y, room.tv.SEATED), scale=0.2 / k.PROBE_R, led_role="standby", led=1.0)
    probe["sing"] = 0.0
    cards = room.beacon(probe, back)
    room.club_joints()
    probe["arm_l"] = probe["arm_r"] = 0.44
    probe.rotation_euler = (-.32, 0, BRIDGE_YAW + 2.35)
    room.tv.Link(probe, BRIDGE_TABLE, BRIDGE_YAW)
    for card, delta in zip(cards, ((-.49, -.63, .61), (.61, -.51, .51))):
        card.location = probe.location + V(delta)
    return cards


def bridge():
    stock("TV Deck Drop Wings Mic Chair Linen Damask Booth Table Coffee Bay")
    dim_practicals(.003)
    stalls(occupied=True)
    # Fit the four near costumes before the other seats instance them.
    for name in ("Watch", "Listen", "Toast", "Call"):
        guest(name, featured=True)
    house_party(bridge=True)
    occupied_table((.75, 1.23, 0))
    seat("Toast", (-.234, .931, 0), 1.38)
    seat("Listen", (.362, 2.131, 0), .32)
    seat("Call", (1.839, 1.468, 0), -1.073)
    seat("Watch", (1.154,.285,0), pi+.57)
    place("TV", BRIDGE_TABLE, BRIDGE_YAW - .52)
    with group("Cleared cover"):
        props.pedestal()
        place("Damask", O)
    place("Cleared cover", BRIDGE_TABLE, BRIDGE_YAW)
    for part in ("Deck", "Drop", "Wings"):
        place(part, O)
    exit_station((-.07, -.405, 0))
    cards = volunteer()
    # House down, with a trace of blue on the backcloth, just enough to
    # keep motion readable between picks. No moving sources on the crowd.
    house = [
        k.area_light("House", (0, -0.5, 4.29), (0, 1, 0), 580, 5, "key"),
        k.area_light("Stage", (0, 3.49, 3.79), (0, 5.64, 1.65), 231, 4, "lipstick"),
    ]
    k.area_light("Standby wash", (0, 3.816, 3.68), (0, 5.6, 1.36), 16, 4, "lipstick")
    k.area_light("Exit spill", (-3, -1.75, 4), (0, 1.2, 0.42), 11, 4.1, "rim")
    spots = []
    for title, loc, aim, power, diameter in (
        ("Volunteer", (-.44, -.39, 4.24), (-1.02, 1.46, .702), 1490, 20),
        ("Audience", (.85, -1.24, 4.4), (.74, 1.2, 1.02), 1750, 34),
        ("Exit", (-.77, -.11, 4.36), (-.373, 2.88, 1.456), 2060, 28),
    ):
        lamp = room.light(loc, "ivory", power, 0.087, aim, diameter)
        lamp.name = title
        lamp.data.spot_blend = 0.247
        spots.append(lamp)
    # Soft returns in the chrome only. No additional pool on the cloth.
    reflections = []
    for x, z, role in ((-1.57, 1.867, "ivory"), (1.105, 2.151, "key")):
        m = k.mat_emission("Silk", role, 5.8)
        m.cycles.emission_sampling = "NONE"
        o = box("Silver return", (x, 2.168, z), (0.344, 0.019, 1.26), m, 0.008)
        o.visible_camera = o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
        reflections.append(o)
    return cards, reflections, [(l, l.data.energy) for l in house], [(l, l.data.energy) for l in spots]
