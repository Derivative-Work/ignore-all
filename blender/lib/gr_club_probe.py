"""The Volunteer and its props. Metres, looking down -Y, Z up."""

from math import sin, cos, pi, tau, sqrt, exp
import bpy
from mathutils import Vector as V, Matrix
import sr_kit as k
import gr_kit as g
from gr_kit import box, roundel, rod, ring, lathe, cord, surface, place
from gr_club_inserts import stock, group, stalls, DINING, VIP, VOLUNTEER, front_pin, map_print, tube
from club_probe_prints import OUTPUT, KEYS
import glass_room as club

O = (0, 0, 0)
SEAT = V((0.84, 3.27, 1.376))


def ease(f, a, b):
    t = max(0, min(1, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def player(pos=SEAT):
    rig = k.probe(loc=pos, scale=0.2 / k.PROBE_R, led_role="standby")
    dummy = box("Spill receiver", (0, 0, -1), (0.001,) * 3, g.dark)
    dummy.hide_render = True
    cards = club.beacon(rig, dummy)
    club.club_joints()
    for card, offset in zip(cards, ((-0.54, -0.38, 0.51), (0.46, -0.37, 0.57))):
        card.location = V(pos) + V(offset)
    # Same satin rods as the corridor. Smooth enough to fill the lens shot.
    for side in "lr":
        for part in ("upper", "fore"):
            arm = bpy.data.objects["probe." + part + "_" + side]
            arm.data = club.stage_arm(arm.data)
        for j in (-1, 1):
            finger = bpy.data.objects[f"probe.finger_{side}{j}"]
            finger.active_material = g.material("walnut", 0.6, 0.34)
            finger.modifiers.new("Soft jaws", "BEVEL").width = 0.115
    for part in ("shell", "lens", "joint_l", "joint_r", "bezel", "halo"):
        obj = bpy.data.objects["probe." + part]
        obj.modifiers.new("Turned edge", "SUBSURF").render_levels = (
            2 if part in ("bezel", "lens") else 1
        )
    refine_iris()
    rig["arm_l"] = rig["arm_r"] = 0.43
    return rig


def refine_iris():
    import bmesh

    iris = bpy.data.objects["probe.iris"]
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=144, radius=k.PROBE_R * 0.16)
    bm.to_mesh(iris.data)
    bm.free()


def velvet():
    for o in bpy.data.collections["Drop"].objects:
        if o.name.startswith("Pinch"):
            g.attach(o.copy())


def return_wing():
    # The pull-back looks down the side of the riser into the wings.
    box("Wing return", (3.87,4.94,1.94), (.095,4.8,3.9), g.velvet, .02)
    box("Wing deck", (3.38,4.8,.402), (1.06,3.55,.089), g.wood, .003)


def spot(target=SEAT):
    p = V(target)
    for name, offset, power, size, role in (
        ("Box", (-0.73, -1.54, 1.4), 63, 1.18, "ivory"),
        ("Bounce", (1.43, -0.64, 0.67), 38, 0.72, "key"),
        ("Edge", (-0.32, 0.63, 1.41), 43, 0.64, "rim"),
    ):
        k.area_light(name, p + V(offset), p, power, size, role).visible_glossy = False
    club.light((0.7, 2.45, 4.19), "key", 830, 0.115, (0.84, 3.27, 0.48), 31).visible_glossy = False
    club.light((0.12, 3.989, 2.04), "key", 98, 0.91, (0.14, 5.73, 1.62)).visible_glossy = False


def close_set(view):
    stock("Drop Stool")
    if view != "test_probe":
        velvet()
        place("Stool", (0.84, 3.27, 0.45))
    player()
    spot()


def macro(view, sing, f):
    rig = bpy.data.objects["probe"]
    rig.rotation_euler = (-0.052, 0, -0.123 if view == "46" else 0)
    if view == "test_probe":
        return k.camera(view, SEAT + V((0.278, -0.985, 0.225)), SEAT, 47)
    if view == "46":
        p = SEAT + V((-0.165, -1.05 + 0.053 * ease(f, 1, 61), 0.186))
        target = SEAT + V((-0.019, -0.175, 0.057))
        # M5 card 14. Put the lens on the left, with the shoulder joints
        # below the card throughout the vocal lift.
        cam = k.camera(view, p, target, 44, 8)
        cam.data.shift_x, cam.data.shift_y = 403 / 1920, 82 / 1920
        return cam
    return k.camera(view, SEAT + V((0, -1.12, 0.15)), SEAT + V((0, -0.114, 0.048)), 57, 10)


def approved(shot):
    """Use the actual club lights and blocking. Only the kit parameters change."""
    club.shot, club.sing, club.led = shot, 0.0, 1.0
    club.wine = g.material("oxblood", rough=0.75)
    club.navy, club.black = g.material("midnight"), g.material("ink")
    club.chrome = k.mat_chrome("Polished")
    club.load_library()
    club.wood = g.finish("walnut", 7, 0.29, 0, (1, 11, 3))
    club.gold = g.finish("gold", 94, 0.26, 0.76)
    cards = club.audience()
    # The window is out of frame on the reverse. On the wide side use one
    # instance of Avenue so changing cameras needn't relink 36,000 objects.
    from types import SimpleNamespace

    street = club.street
    try:
        club.street = SimpleNamespace(load=lambda: None)
        club.house()
    finally:
        club.street = street
    if shot == "41":
        with bpy.data.libraries.load(str(street.library)) as (_, data):
            data.collections = ["Avenue"]
        place("Avenue", O)
    club.stage()
    club.lighting().hide_render = True
    for lamp in bpy.context.scene.objects:
        if lamp.type == "LIGHT" and lamp.data.type == "AREA":
            lamp.visible_glossy = False
    owner = bpy.data.collections["Owner reverse" if shot == "6" else "Owner"]
    bpy.data.objects["Owner"].instance_collection = owner
    look_at_screen(owner)
    if shot == "41":
        arm = bpy.data.objects["probe.upper_r"]
        arm.data = club.stage_arm(arm.data)
        rig = bpy.data.objects["probe"]
        rig.location = SEAT + V((0, 0, .0005))
        rig.rotation_euler = (-0.115, 0, -1.715)
        cards[0].location = (0.287, 2.81, 1.907)
        cards[1].location = (0.465, 3.802, 1.844)
    refine_iris()


def look_at_screen(owner):
    rig = next(o for o in owner.all_objects if o.type == "ARMATURE")
    head = rig.pose.bones["mixamorig:Head"]
    head.rotation_mode = "XYZ"
    head.rotation_euler.y = 32 * pi / 180


def owner_table():
    stock("Deck VIP TV Stool Drop Chair Wings")
    with bpy.data.libraries.load(str(g.library)) as (_, data):
        data.collections = ["Owner reverse"]
    # Turn the whole place setting towards the stage. His shoulder, receiver
    # and the distant singer form three separate planes in the reverse.
    place("VIP", VIP, -2.25)
    place("TV", VIP, -2.77)
    chair = V(VIP) + Matrix.Rotation(-2.25,3,"Z") @ V((.71,-.14,0))
    place("Chair", chair, 1.32-2.25)
    place("Owner reverse", chair, -1.54-2.25)
    rig = next(o for o in bpy.data.collections["Owner reverse"].all_objects if o.type=="ARMATURE")
    head = rig.pose.bones["mixamorig:Head"]
    head.rotation_mode = "XYZ"
    head.rotation_euler.y = .41
    place("Deck", O)
    place("Stool", (.84,3.27,.45))
    velvet()
    place("Wings", O)
    box("Apron backing", (0,6.43,1.91), (18,.07,3.82), g.velvet)
    box("Wing return", (4.2,4.7,1.91), (.09,3.4,3.82), g.velvet)
    for part in bpy.data.collections["Deck"].objects:
        if part.name.startswith("Gaffer"):
            part.hide_render = True
    box("Floor", (0,0,-.045), (10,6,.09), g.wood)
    player()
    spot()
    for p, target, role, w, d in (
        ((-2.0, -2.4, 3.7), (-3, -1, 0), "key", 170, 4),
        ((-2.2, 2.2, 3.1), (-1.4, 1.45, 0.68), "ivory", 88, 1.5),
        ((0.4, 0.21, 2.39), (-1.22, 1.34, 0.77), "rim", 82, 1.4),
    ):
        club.light(p, role, w, d, target).visible_glossy = False


def shoulder_camera(push, drift, opening=None):
    """Shot 22 optics only. Both framings share the same moving nodal point."""
    eye = V((-2.48 - .08*push + .06*drift, -.43 + .21*push - .16*drift, 1.55 + .05*drift))
    target = V((-.06 + .11*push - .09*drift, 3.27, .86 + .047*push + .021*drift))
    lens = 41 + 5*push - 3*drift
    if opening is not None and opening < 61:
        # Centre of the curved phosphor in the instanced cabinet. Interpolate
        # unit sight lines so the distant target doesn't pull the pan early.
        tv = bpy.data.objects["TV"]
        face = next(o for o in tv.instance_collection.objects if o.name.startswith("Phosphor"))
        centre = tv.matrix_world @ (face.matrix_world @ V((-.037, .17, .946))
                                    - tv.instance_collection.instance_offset)
        q = ease(opening, 7, 61)
        # Let the widening field lead the pan slightly so the lower bezel
        # stays in shot as the camera tilts back up to the stage.
        pan = q - .16*q*(1-q)
        target = eye + (centre-eye).normalized().lerp((target-eye).normalized(), pan)
        # Carry the very slight outward creep into the start of the zoom.
        close = 136.5 * exp(-.0015 * (opening-1) * (1-q)**3)
        lens = close * (lens / close)**q
    return k.camera("Across his shoulder", eye, target, lens, 32, 3.5)


def over_shoulder(turn, push, drift, opening=None):
    rig = bpy.data.objects["probe"]
    rig.rotation_euler = (-.04 + .135*turn, 0, .43 - 1.17*turn)
    return shoulder_camera(push, drift, opening)


def paper(role="cream"):
    stock = g.finish(role, 715, 0.68)
    stock.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.000038
    return stock


def printed(name, light=False):
    """Red stores a single impression. Gate the ink by the second channel's word clock."""
    m = paper("ivory")
    s = g.Shader(m)
    base = s.tree.nodes["Principled BSDF"]
    path = OUTPUT / ("probe_" + name + ".png")
    if not path.is_file():
        raise FileNotFoundError(
            "Run .venv/bin/python blender/club_probe_prints.py to prepare " + path.name
        )
    data = bpy.data.images.load(str(path), check_existing=True)
    data.colorspace_settings.name = "Non-Color"
    read = s.node("TexImage", image=data, extension="CLIP")
    split = s.node("SeparateColor")
    s.set(split.inputs[0], read.outputs[0])
    clock = s.node("Value").outputs[0]
    impression = s.math("LESS_THAN", split.outputs[1], clock)
    ink = s.math("MULTIPLY", impression, split.outputs[0])
    wash = s.node("MixRGB")
    s.set(wash.inputs[0], ink)
    s.set(wash.inputs[1], k.col("ivory"))
    s.set(wash.inputs[2], k.col("midnight") if light else k.col("ink"))
    s.set(base.inputs[0], wash.outputs[0])
    gain = s.node("Value").outputs[0]
    gain.default_value = 0
    if light:
        # Backlight falls off across the width of the enclosed slip.
        distance = s.distance(s.node("TexCoord").outputs["UV"], (0.52, 0.52, 0))
        falloff = s.fade(s.math("MULTIPLY", 1.18, distance))
        wash_green = s.node("MixRGB")
        s.set(wash_green.inputs[0], ink)
        s.set(wash_green.inputs[1], k.col("standby"))
        s.set(wash_green.inputs[2], k.col("ink"))
        s.set(base.inputs["Emission Color"], wash_green.outputs[0])
        s.set(base.inputs["Emission Strength"], s.math("MULTIPLY", gain, s.math("ADD", 0.4, falloff)))
        m.cycles.emission_sampling = "NONE"
    return m, clock, gain


def sheet(name, mat, width, height, point, thickness):
    sheet = surface(name, mat, width, height, point, thickness=thickness)
    map_print(sheet, lambda i: ((i % (width + 1)) / width, (i // (width + 1)) / height))
    return sheet


def bind(part, root):
    part.parent = root
    return part


def envelope(index):
    root = k.empty("Correspondence", SEAT)
    stock = paper()
    m, clock, power = printed("note" + str(index), True)

    # Broad bow from a single grip and two short, pressed creases at the corners.
    def fold(u, v, d):
        x, z = 0.31 * (u - 0.5), 0.15 * (v - 0.5)
        r = abs(u - 0.5)
        d += 0.011 * r * r + 0.0011 * sin(6 * u + v * 3 + index) + 0.00045 * sin(4 * v + u * 12)
        d += 0.0014 * exp(-(((u + v - 0.19) * 26) ** 2)) - 0.00072 * exp(-(((u - v - 0.63) * 33) ** 2))
        return x, d, z

    def skin(name, mat, pattern):
        return bind(sheet(name, mat, 76, 34, lambda u, v: fold(*pattern(u, v)), 0.00022), root)

    skin("Address side", stock, lambda u, v: (u, v, 0.002))
    skin("Folded note • verso", stock, lambda u, v: (0.04 + 0.92 * u, 0.073 + 0.854 * v, 0.0009))
    skin("Folded note • recto", m, lambda u, v: (0.04 + 0.92 * u, 0.073 + 0.854 * v, 0))
    # Translucent envelope with an overlapping gummed flap. Lower the optical
    # density locally as the light shines through from inside.
    tissue = stock.copy()
    s = g.Shader(tissue)
    density = s.node("Value").outputs[0]
    mix = s.node("MixShader")
    s.set(mix.inputs[0], density)
    s.set(mix.inputs[1], s.tree.nodes["Principled BSDF"].outputs[0])
    s.set(mix.inputs[2], s.node("BsdfTransparent").outputs[0])
    out = next(n for n in s.tree.nodes if n.type == "OUTPUT_MATERIAL")
    s.set(out.inputs["Surface"], mix.outputs[0])
    skin("Envelope pocket", tissue, lambda u, v: (u, v, -0.00085))

    def lip(u):
        return 0.35 + 1.25 * sqrt((u - 0.5) ** 2 + 0.00036)

    skin("Envelope seal", tissue, lambda u, v: (u, v + (1 - v) * lip(u), -0.00128))
    shadow = g.material("gold", rough=0.9)
    for path in (
        [(i / 100, lip(i / 100)) for i in range(101)],
        [(0, 0), (0.376, 0.51)],
        [(1, 0), (0.624, 0.51)],
    ):
        if len(path) == 2:
            (x, z), (xx, zz) = path
            path = [(x + (xx - x) * i / 40, z + (zz - z) * i / 40) for i in range(41)]
        bind(cord("Fold shade", [fold(x, z, -0.00132) for x, z in path], 0.00036, shadow), root)
    for u in (0, 1):
        skin("Envelope return", stock, lambda a, b: (u, b, -0.001 + 0.003 * a))
    skin("Envelope spine", stock, lambda a, b: (a, 0, -0.001 + 0.003 * b))
    return root, clock, power, density


def reach(side, point, sing, outward, normal, opening=.006, purchase=.009, guide=None):
    """Seat the jaws on opposite faces. Point is on the edge of the work.
    Work in metres in the singing body's frame, then restore kit units.
    """
    objects = bpy.data.objects
    rig = objects["probe"]
    shoulder = objects["probe.shoulder_" + side]
    elbow = objects["probe.elbow_" + side]
    wrist = objects["Wrist " + side]
    for part in (shoulder, elbow, wrist):
        if part.animation_data:
            part.animation_data_clear()
        part.rotation_mode = "QUATERNION"

    scale = k.PROBE_R / .2
    body = rig.rotation_euler.to_matrix()
    local = Matrix.Rotation(.16 * sing, 3, "X") @ body.transposed()
    z = (local @ outward).normalized()
    y = z.cross(local @ normal).normalized()
    attitude = Matrix((y.cross(z), y, z)).transposed().to_quaternion()
    grip = local @ (point - rig.location - body @ V((0, 0, .06 * sing)))
    # 29.4 mm from hinge to tip. The narrow cuff stays outside the edge.
    arm = grip + z * (.0294 - purchase) - shoulder.location / scale
    axis = arm.normalized()
    pole = V((.95 if side == "r" else -.95, .12, -.62))
    if guide is not None:
        pole = V(guide)
    bend = (pole - pole.dot(axis) * axis).normalized()
    d = arm.length
    # The sliding forearm can extend through its bearing at full stretch.
    length = max(.18, d - .140)
    a = (d*d + .22**2 - length**2) / (2*d)
    upper = axis*a + sqrt(max(0, .22**2 - a*a)) * bend
    lower = (arm - upper).to_track_quat("-Z", "Y")
    shoulder.rotation_quaternion = upper.to_track_quat("-Z", "Y")
    elbow.rotation_quaternion = shoulder.rotation_quaternion.inverted() @ lower
    rod = objects["probe.fore_" + side]
    rod.scale.z = length / .18
    rod.location.z = -.5 * length * scale
    wrist.location.z = -length * scale
    wrist.rotation_quaternion = lower.inverted() @ attitude
    for jaw in (-1, 1):
        objects[f"probe.finger_{side}{jaw}"].location.x = jaw * (.0025 + opening/2) * scale


def reading(view):
    global letters
    close_set(view)
    letters = [envelope(i) for i in range(2)]


def mind_reading(view, f, sing, led, exchange, cut, lower):
    rig = bpy.data.objects["probe"]
    rig.rotation_euler = (0.37 - 0.16 * cut + 0.16 * lower, 0, -0.018)
    for i, (root, clock, gain, density) in enumerate(letters):
        side = 1 if i else -1
        down = 1 - ease(exchange, 0.29, 1) + lower if i else ease(exchange, 0, 0.71)
        glow = (1 - down) * (1 - cut if i else 1)
        root.location = SEAT + V(
            (
                side * (0.003 + 0.218 * down),
                -0.32 + 0.144 * down - 0.011 * (1 - i),
                -0.035 - 0.252 * down,
            )
        )
        root.rotation_euler = (
            -0.21 - 0.37 * down,
            -side * (0.037 + 0.88 * down),
            side * (0.033 + 0.36 * down),
        )
        rotation = root.rotation_euler.to_matrix()
        edge = root.location + rotation @ V((side*.155, .0036, -.014))
        reach("r" if i else "l", edge, sing, rotation.col[0]*side, rotation.col[1], .006)
        clock.default_value = (f + 0.5) / 255
        gain.default_value = glow * led * 6.1
        density.default_value = 0.015 + 0.945 * glow
    if view in ("p_envelope", "p_note"):
        return k.camera(view, SEAT + V((0.097, -0.97, 0.077)), SEAT + V((0, -0.33, -0.031)), 61, 7)
    return k.camera(view, SEAT + V((-0.036, -1.36, 0.053)), SEAT + V((0, -0.267, 0.036)), 54, 10)


def print_stock(master):
    """The same stock for the probe's typescript and the hotel's card."""
    m = paper()
    s = g.Shader(m)
    tex = s.node("TexImage", image=bpy.data.images.load(str(OUTPUT / master)))
    s.set(s.tree.nodes["Principled BSDF"].inputs[0], tex.outputs[0])
    return m


def confirm_card():
    def point(u, v):
        x, y = (u - 0.5) * 207, (v - 0.5) * 74.52
        d = max(0, x - y - 122)
        return (
            (x - 0.38 * d) / 1000,
            (y + 0.38 * d) / 1000,
            (0.17 * sin(x * 0.07 + y * 0.03) + 0.019 * d * d) / 1000,
        )

    card = sheet("Confirmation", print_stock("hotel_card.png"), 96, 36, point, 0.00072)
    card.modifiers.new("Cut edge", "BEVEL").width = 0.00014
    return card


PANELS = 10
RUN = PANELS * 24
ACROSS = 24


# Distance down the strip in mm at each pinch, with a slight bias across
# the sheet. The same material lines drive the print and the hinges.
CREASE = (0, 82, 142, 234, 307, 376, 471, 535, 613, 683, 770)
SKEW = (0, -9, 6, 11, -5, -2, 8, -10, 5, -7, 0)


def stock_position(i, v):
    return (CREASE[i] + SKEW[i]*(v-.5)) * .001


def folds(progress):
    rows = {}
    def point(u, v):
        if v not in rows:
            row = [V(O)]
            for i in range(PANELS):
                delay = abs(i-4.5)*.046
                t = ease(progress, delay, .66 + delay + .083*sin(i*4))
                angle = (-1)**i * (.12 + (1.16 + .092*cos(i*2.2))*t)
                angle += .064*sin(i*1.7) + .031*cos(i*2.1)*(v-.5)
                width = stock_position(i+1, v) - stock_position(i, v)
                row.append(row[-1] + width*V((cos(angle),sin(angle),0)))
            rows[v] = row
        row = rows[v]
        x = u * PANELS
        i = min(int(x), PANELS-1)
        h = x-i
        p = row[i].lerp(row[i+1], h) - row[-1]*.5
        curl = (1-progress)*(.034*sin(u*tau+v*.71) + .006*sin(pi*h))
        sag = .013*sin(pi*u)+.011*sin(u*tau+progress*7)
        # Fold the upper far corner towards the audience.
        dog = max(0, .029 - (1-u)*.87 - (1-v)*.204)
        p += V((-.051*progress - .72*dog, -.327-.082*ease(progress,.23,.82)+curl+.036*(v-.5)-.62*dog,
                -.086+.204*(v-.5)-sag-.73*dog))
        return p
    return point


def paperwork(view):
    global strip, rule
    stock("Stool Deck Drop")
    for fastener in bpy.data.collections["Deck"].objects:
        if fastener.name.startswith("Gaffer"):
            fastener.hide_render = True
    place("Deck", O)
    place("Stool", (0.84, 3.27, 0.45))
    velvet()
    return_wing()
    player()
    spot()
    # The unfolded sheet matches the master edge to edge. Keep its UVs
    # attached to the same creases as digest() moves the vertices.
    strip = sheet("Continuous paper", print_stock("probe_scroll.png"), RUN, ACROSS, folds(0), 0.00033)
    uv = strip.data.uv_layers.active
    for loop in strip.data.loops:
        j, n = divmod(loop.vertex_index, RUN+1)
        i = min(n//24, PANELS-1)
        t = n/24-i
        v = j/ACROSS
        uv.data[loop.index].uv = (((1-t)*stock_position(i,v)+t*stock_position(i+1,v))/.77, v)
    strip.location = SEAT
    rule = confirm_card()
    club.light((0.37, 2.78, 1.7), "ivory", 16, 0.51, (0.32, 3.3, 0.45)).visible_glossy = False


def digest(view, sing, progress, drop, tilt):
    rig = bpy.data.objects["probe"]
    rig.rotation_euler = (0.409, 0, -0.063 * progress)
    point = folds(progress)
    verts = [v for j in range(ACROSS + 1) for i in range(RUN + 1) for v in point(i / RUN, j / ACROSS)]
    strip.data.vertices.foreach_set("co", verts)
    strip.data.update()
    for side, u in (("l", 0), ("r", 1)):
        tip = point(u, .64)
        tangent = tip - point(.002 if u == 0 else .998, .64)
        normal = tangent.cross(point(u, .66) - tip)
        reach(side, SEAT + tip, sing, tangent, normal, opening=.0024)
    # Card rides with the left pocket. Its lower edge escapes first, then the slip
    # tips onto its back in the draught. Follow it with the camera, never with the lens.
    tuck = point(0, 0.35) + V((0, 0.115, 0))
    start = SEAT + tuck
    end = SEAT + V((-0.474, 0.127, 0.451 - SEAT.z))
    glide = sin(drop * pi / 2)
    rule.location = (
        start.x + .108 + glide * (end.x - start.x - .108),
        start.y + (end.y - start.y) * ease(drop, 0.41, 1),
        start.z + (end.z - start.z) * drop**1.53,
    )
    rule.rotation_euler = (
        pi / 2 * (1 - drop) + 0.38 * sin(tau * drop),
        0.45 * sin(pi * drop),
        0.05 + 0.46 * sin(tau * drop) - 0.27 * drop,
    )
    if view == "p_card":
        return k.camera(view, end + V((-0.171, -0.524, 0.692)), end, 88, 9)
    if view == "p_scroll":
        return k.camera(view, SEAT + V((0.32, -1.22, 0.146)), SEAT + V((-0.029, -0.28, -0.102)), 44, 8)
    # Widen before the release. Both the singer and the fallen card
    # remain in frame through the end of the line.
    eye = SEAT + V((-.52 - .39*tilt, -1.95 - .37*tilt, .263 + .82*tilt))
    target = SEAT + V((-.043 - .142*tilt, -.18 + .13*tilt, -.012 - .308*tilt))
    return k.camera(view, eye, target, 50 - 10*tilt, 13)


# The brass receiver, in the station's local coordinates from shot 35.

STATION = V((0.22, 3.39, 0.45))
PLATE = Matrix.Rotation(-0.31, 3, "Z")
BORE = V((0, -0.012, 1.104))
THROAT = Matrix.Rotation(1.73, 3, "X")
TIP = V((0, 0, 1))


def at_station(p):
    return STATION + PLATE @ V(p)


def file_wallet():
    """Half-folded wallet, tab and a few leaves rolled to fit the two-inch radius."""
    manila = paper("gold")
    for tone, colour in zip(
        manila.node_tree.nodes["Color Ramp"].color_ramp.elements, ("#b97830", "#f8c96e")
    ):
        tone.color = k.lin(colour)
    ivory = paper()
    root = k.empty("File tab", O)

    def page(j, u, v):
        across = (u - 0.5) * 1.96
        z = v * (0.154 + (j % 4) * 0.001)
        if j == 0:
            # A rounded tab projects from the back sheet only.
            z += 0.023 * v * ease(u, 0.36, 0.44) * (1 - ease(u, 0.91, 0.96))
        elif j == 5:
            z -= 0.019 * v
        radius = 0.056
        return (
            radius * sin(across),
            0.014 - radius * (1 - cos(across)) + 0.0014 * j + 0.0021 * v * v * sin(u * 5 + j * 1.3),
            z,
        )

    for j in range(6):
        cover = j in (0, 5)
        leaf = surface(
            "Cover" if cover else "Enclosure",
            manila if cover else ivory,
            64,
            16,
            lambda u, v: page(j, u, v),
            thickness=0.0006 if cover else 0.00025,
        )
        bind(leaf, root)
    bind(
        surface(
            "Standing crease",
            manila,
            60,
            14,
            lambda u, v: (
                page(0, u, 0)[0],
                page(0, u, 0)[1] + 0.0035 * (1 - cos(pi * v)),
                -0.0035 * sin(v * pi),
            ),
            thickness=0.00051,
        ),
        root,
    )
    return root


def canister():
    shell = g.finish("oxblood", 154, 0.38)
    with group("Sliding cartridge"):
        lathe(
            "Leather cylinder",
            O,
            [
                (0, -0.211),
                (0.058, -0.211),
                (0.064, -0.202),
                (0.064, -0.011),
                (0.063, 0),
                (0.06, 0),
                (0.059, -0.006),
                (0.059, -0.191),
                (0, -0.191),
            ],
            shell,
            88,
        )
        for z in (-0.183, -0.085, -0.012):
            lathe(
                "Crimp",
                O,
                [(0.063, z - 0.012), (0.066, z - 0.009), (0.066, z + 0.008), (0.064, z + 0.01)],
                g.brass,
            )
            for s in (-1, 1):
                ring((0, 0, z + 0.007 * s), 0.066, 0.0014, g.wood)
        roundel("Felt seal", (0, 0, -0.2), 0.071, 0.016, g.dark, 0.003)
        rod((-0.025, -0.064, 0), (0.025, -0.064, 0), 0.006, g.brass, "Hinge pin")
        for x in (-0.019, 0.019):
            box("Hinge lug", (x, -0.063, -0.007), (0.01, 0.01, 0.021), g.brass, 0.003)
    with group("Snap lid"):
        roundel("Felt buffer", (0, 0.064, 0.009), 0.071, 0.018, g.dark, 0.003)
        roundel("Cap", (0, 0.064, 0.019), 0.063, 0.009, g.brass, 0.002)
        roundel("Inset", (0, 0.064, 0.025), 0.044, 0.004, g.wood, 0.001)
        ring((0, 0.064, 0.027), 0.046, 0.002, g.brass)
        for x in (-0.052, 0.052):
            g.screw((x, 0.064, 0.024), g.dark)
        cord(
            "Folding handle",
            g.rounded_path(
                [
                    (-0.032, 0.064, 0.025),
                    (-0.032, 0.064, 0.045),
                    (0.032, 0.064, 0.045),
                    (0.032, 0.064, 0.025),
                ],
                0.013,
            ),
            0.005,
            g.brass,
        )
        rod((-0.014, 0, 0), (0.014, 0, 0), 0.0069, g.brass, "Knuckle")
    cart = place("Sliding cartridge", O)
    lid = place("Snap lid", (0, -0.064, 0), parent=cart)
    return cart, lid


def tube_set(view):
    global cartridge, cap, folder, valve
    stock("Drop Deck Stool")
    place("Deck", O)
    velvet()
    box("Return velvet", (0, 6.41, 0.774), (7, 0.11, 1.54), g.velvet, 0.04)
    with group("Receiver") as station:
        tube()
        # Keep the original bell and its rolled rim. The fixed dummy becomes
        # a moving carrier and a length of pipe becomes inspection glass.
        dummy = next(o for o in station.objects if o.instance_collection)
        station.objects.unlink(dummy)
        for part in list(bpy.data.collections["Dispatch"].objects)[:2]:
            o = g.attach(part.copy())
            o.location = BORE + THROAT @ part.location
            o.rotation_euler.x = 1.73
        for o in station.objects:
            if o.name.startswith("Sleeve rub"):
                o.hide_render = True
            if o.name.startswith("Dispatch pedestal"):
                for v in o.data.vertices:
                    if v.co.z > 2:
                        v.co.z = 1.289
        roundel("Up pipe", (0, 0, 2.91), 0.078, 2.26, g.brass, 0.002)
        lathe(
            "Borosilicate",
            O,
            [(0.078, 1.28), (0.078, 1.784), (0.074, 1.784), (0.074, 1.28)],
            g.glass,
            96,
        )
        for side in (-1, 1):
            rod(
                (side * 0.074, -0.028, 1.31),
                (side * 0.074, -0.028, 1.76),
                0.004,
                g.brass,
                "Sight frame",
            )
        lathe("Bore shadow", BORE, [(0, 0.104), (0.082, 0.104)], g.dark).rotation_euler.x = 1.73
        # Dark rear half keeps the inspection port readable against the red cloth.
        surface(
            "Inspection liner",
            g.dark,
            48,
            1,
            lambda u, v: (0.08 * cos(pi * u), 0.08 * sin(pi * u), 1.28 + 0.49 * v),
            thickness=0.002,
        )
        for z in (1.352, 1.731):
            ring((0, 0, z), 0.079, 0.0035, g.brass)
    place("Receiver", STATION, -0.31)
    cartridge, cap = canister()
    folder = file_wallet()
    # The carrier trips the valve as its lower rim clears the catch.
    valve = k.empty("Trip lever", at_station((.166,0,1.05)))
    valve.rotation_euler.z = -.31
    for label in ("Lever", "Grip", "Palm rest"):
        part = station.objects[label]
        station.objects.unlink(part)
        g.attach(part)
        part.parent = valve
        part.location -= V((.166,0,1.05))
    foot = at_station((-.392,-.31,0))
    stool = place("Stool", foot, -.31)
    # Wind the piano stool up to the centre of the loading port.
    stool.scale.z = .905 / .726
    player(foot + V((0,0,1.105)))
    spot(at_station((-0.1, -0.33, 1.22)))
    club.light(
        at_station((0.097, -0.714, 0.847)), "ivory", 10, 0.252, at_station((0, -0.341, 1.071))
    ).visible_glossy = False
    club.light(
        at_station((0.28, -0.76, 1.91)), "key", 36, 0.38, at_station((0, 0, 1.09))
    ).visible_glossy = False


def dispatch(view, sing, insert, shut, push, flight, rise, release, trip, regret):
    valve.rotation_euler.x = 1.2*trip
    rig = bpy.data.objects["probe"]
    rig.rotation_euler = (
        .34 - .25*shut - .14*release + .51*regret,
        -.045*regret,
        1.185 + .13*insert + .107*push - .167*release - .34*regret,
    )
    # Keep the sphere planted even during the long sustained vowel.
    rig.location = at_station((-.392, -.31, 1.105)) - rig.rotation_euler.to_matrix() @ V((0,0,.06*sing))
    snout = BORE + THROAT @ TIP * (0.272 - 0.075 * push)
    base = snout.lerp(V((0, 0, 1.03)), ease(flight, 0, 0.32)) + TIP * 0.99 * ease(flight, 0.24, 1)
    axis = PLATE @ Matrix.Rotation(1.73 * (1 - ease(flight, 0.135, 0.36)), 3, "X")
    cartridge.location = at_station(base)
    cartridge.rotation_euler = axis.to_euler()
    cap.rotation_euler.x = 1.85 * (1 - shut)
    wallet = axis @ Matrix.Rotation(-0.985 * (1 - insert), 3, "X")
    folder.rotation_euler = wallet.to_euler()
    folder.location = cartridge.location + axis @ TIP * (0.012 - 0.19 * insert)
    # From the cut edge of the wallet to the outside of the felt rim.
    # Pull the wrist clear before the spring lid closes on the folder.
    outward = -PLATE.col[0]
    edge = folder.location + wallet @ V((-.0466, -.0015, .142))
    change = ease(insert, .43, .82)
    lid = cap.rotation_euler.to_matrix()
    rim = at_station(snout) + PLATE @ THROAT @ (cap.location + lid @ V((-.071, .064, .009)))
    hand = edge.lerp(rim, change) + outward * (.032*sin(change*pi))
    hand = hand.lerp(at_station((-.169, -.46, .91)), release)
    reach("l", hand, sing, outward, wallet.col[1], .020, .005 - .006 * change)

    # Brace on the brass band. Retract radially, clear of the bell lip,
    # before lowering the arm beside the pedestal.
    brace = at_station(snout + THROAT @ V((-.062, .034, -.010)))
    brace += (outward*.016 + PLATE @ THROAT @ V((0,.043,.044))) * ease(push, .18, .98)
    hand = brace.lerp(at_station((-.238, .137, .854)), release)
    hand += PLATE @ V((.001, -.038, .006)) * sin(pi * min(1., release * 2))
    reach("r", hand, sing, outward, PLATE @ THROAT.col[1], .011, -.0005, guide=(.88,.24,-.75))
    target = V((-0.139, -0.249, 1.104))
    if view == "p_folder":
        return k.camera(
            view, at_station((0.316, -0.81, 1.708)), at_station((-0.012, -0.352, 1.098)), 76, 11
        )
    if view == "p_tube":
        return k.camera(view, at_station((-0.24, -1.24, 1.41)), at_station((0, -0.025, 1.346)), 34, 10)
    p = V((.520, -1.865, 1.55 - .15*rise))
    target.z += .261*rise - .074 - .014*regret
    # Keep the original pull-back ratio as the camera follows the
    # cartridge, with the whole lever stroke to the left of card 14.
    cam = k.camera(view, at_station(p), at_station(target), (41 - 5 * rise) * (33 / 41), 13)
    cam.data.shift_x = 460 / 1920
    return cam


def printer_stand(iron):
    # Cast trestles with pads, through bolts and a lower stretcher.
    for x in (-0.272, 0.272):
        for s in (-1, 1):
            foot = (x, s * 0.207, 0.014)
            roundel("Rubber foot", foot, 0.033, 0.025, g.dark, 0.005)
            roundel("Adjuster", foot, 0.026, 0.061, g.brass, 0.005)
            rod(foot, (x, s * 0.117, 0.628), 0.022, iron, "Raked web", 0.035)
            rod((x + 0.017, s * 0.207, 0.036), (x + 0.026, s * 0.117, 0.617), 0.009, iron, "Stiffener")
        box("Trestle", (x, 0, 0.063), (0.058, 0.473, 0.047), iron, 0.018)
        box("Top bearer", (x, 0, 0.611), (0.083, 0.468, 0.054), iron, 0.012)
        rod((x, -0.172, 0.259), (x, 0.172, 0.259), 0.014, g.brass)
    rod((-0.273, 0.169, 0.245), (0.273, 0.169, 0.245), 0.018, iron)
    box("Apron", (0, 0, 0.649), (0.726, 0.557, 0.042), g.wood, 0.018)
    box("Lipping", (0, 0, 0.65), (0.73, 0.561, 0.009), g.brass, 0.004)
    box("Isolator", (0, 0, 0.674), (0.668, 0.486, 0.013), g.dark, 0.004)
    cord(
        "Braided mains",
        g.rounded_path(
            [
                (0.29, 0.153, 0.765),
                (0.326, 0.255, 0.683),
                (0.32, 0.286, 0.53),
                (0.247, 0.253, 0.071),
                (0.29, 0.245, 0.005),
                (0.485, 0.214, 0.005),
                (0.71, 0.29, 0.005),
                (0.943, 0.325, 0.005),
                (1.38, 0.222, 0.005),
                (1.68, 0.184, 0.005),
            ],
            0.061,
        ),
        0.005,
        g.dark,
    )


def keyboard(iron):
    box("Key tray", (0, -0.159, 0.744), (0.587, 0.207, 0.083), iron, 0.024)
    box("Escutcheon", (0, -0.154, 0.783), (0.568, 0.181, 0.024), g.brass, 0.01)
    box("Felt", (0, -0.154, 0.79), (0.558, 0.17, 0.02), g.dark, 0.008)
    cap = paper("cream")
    # Three staggered banks of letters. The two long shift keys select
    # letters and figures. The isolated red key is the line break.
    for row, widths in enumerate(((1.5, *[1]*7, 1.5), (1.25, *[1]*9, 1.25), (1,)*10)):
        pitch = .043
        x = -.5*sum(widths)*pitch
        for i, width in enumerate(widths):
            centre = x + width*pitch*.5
            x += pitch*width
            y = -.182+.043*row
            z = .82+.011*row
            special = width>1
            rod((centre,y,.79),(centre,y,z),.005,g.chrome,"Key stem")
            box("Skirt", (centre,y,z), (width*pitch-.003,.039,.019), g.dark,.005)
            box("Key top", (centre,y,z+.009), (width*pitch-.006,.034,.015),
                iron if special else cap,.005)
    for x in (-.241,.241):
        box("Service key", (x,-.18,.828),(.047,.036,.027),g.red if x<0 else iron,.006)
    box("Space", (0,-.226,.818),(.285,.034,.024),cap,.006)
    for x in (-.199,.199):
        box("Return", (x,-.226,.818),(.075,.034,.024),iron,.006)


def cabinet(iron):
    box("Oil pan", (0, 0, 0.707), (0.659, 0.475, 0.058), iron, 0.022)
    box("Cover join", (0, 0.073, 0.773), (0.664, 0.337, 0.081), g.dark, 0.018)
    box("Crankcase", (0, 0.073, 0.757), (0.666, 0.342, 0.096), iron, 0.021)
    box("Motor cover", (0, 0.073, 0.867), (0.664, 0.341, 0.119), iron, 0.024)
    box("Worn lip", (0, -0.093, 0.886), (0.622, 0.016, 0.008), g.brass, 0.003)
    for x in (-0.289, 0.289):
        for i in range(6):
            box("Vent", (x, -0.098, 0.824 + 0.009 * i), (0.043, 0.004, 0.005), g.dark, 0.002)
        box("Pillar", (x, 0.033, 0.949), (0.079, 0.219, 0.125), iron, 0.024)
        rod((x, -0.088, 0.954), (x, -0.071, 0.954), 0.018, g.brass, "Oil cap")
        front_pin(x, -0.092, 0.954)
        for a in (-1, 1):
            front_pin(x + a * 0.021, -0.094, 0.775, 0.004)
    for i in range(11):
        box("Louvre", (0.33, 0.031 + 0.014 * i, 0.843), (0.009, 0.008, 0.058), g.dark, 0.003)
    for y in (0.043, 0.133):
        rod((0.328, y, 0.799), (0.363, y, 0.799), 0.018, g.chrome, "Plug")
    cord(
        "Motor jumper",
        g.rounded_path(
            [
                (0.346, 0.043, 0.799),
                (0.398, 0.043, 0.799),
                (0.398, 0.133, 0.799),
                (0.346, 0.133, 0.799),
            ],
            0.03,
        ),
        0.012,
        g.dark,
    )
    # Spools and the two straight runs of the ribbon below the writing line.
    for x in (-0.183, 0.183):
        for z in (0.928, 0.945):
            roundel("Spool", (x, -0.049, z), 0.044, 0.003, g.dark, 0.001)
            ring((x, -0.049, z), 0.044, 0.0014, g.brass)
        roundel("Ribbon", (x, -0.049, 0.937), 0.038, 0.016, g.dark, 0.001)
        roundel("Shaft", (x, -0.049, 0.948), 0.009, 0.013, g.brass, 0.002)
        for j in range(5):
            a = j * tau / 5
            roundel("Port", (x + 0.027 * cos(a), -0.049 + 0.027 * sin(a), 0.947), 0.008, 0.001, iron)
    for z in (0.965, 0.985):
        rod((-0.29, -0.042, z), (0.29, -0.042, z), 0.005, g.chrome, "Carriage guide")
    box("Ink ribbon", (0, -0.019, 0.983), (0.521, 0.001, 0.014), g.dark, 0.0003)
    for i in range(78):
        box("Rack", ((i - 38.5) * 0.0063, -0.046, 0.962), (0.0029, 0.004, 0.007), g.brass, 0.0005)


def hood(iron):
    # Sloping cast cover. A broad open window leaves the slug rack and
    # the current line visible. The top seam parts for the continuous web.
    for s in (-1,1):
        x = s*.307
        box("Cover cheek",(x,.041,1.017),(.086,.315,.214),iron,.026)
        box("Brass margin", (s*.263,-.119,1.026),(.005,.008,.163),g.brass,.002)
        for j in range(7):
            box("Vent slot",(x,-.118,1.035+.008*j),(.041,.006,.0038),g.dark,.0016)
        for z in (.962,1.095):
            front_pin(x,-.122,z,.005)
    box("Paper well", (0,.114,1.032),(.584,.192,.188),iron,.02)
    box("Printer hood",(0,-.023,.927),(.646,.242,.064),iron,.021)
    box("Window lip",(0,-.145,.953),(.559,.012,.009),g.brass,.004)
    box("Web guide", (0,.014,1.107),(.542,.03,.036),g.dark,.008)
    rod((-.27,-.001,1.115),(.27,-.001,1.115),.006,g.chrome,"Paper guide")
    for x in (-.25,.25):
        rod((x,-.061,1.02),(x,-.046,1.124),.006,g.brass,"Spring guide")
    for i in range(9):
        box("Heat louvre",(.349,.046+.014*i,1.037),(.006,.009,.081),g.dark,.003)


def feed(iron):
    # Rear of the roll stays inside the open-topped hood. The leading
    # edge peels forward and descends to the platen inside the housing.
    centre = V((0,.121,1.172))
    radius = .089
    for side in (-1,1):
        x = side*.267
        box("Roll bearing", (x,.115,1.137),(.042,.116,.16),iron,.018)
        for r in (.088,.084,.081,.071,.057,.052,.031):
            ring((side*.238,.121,1.172),r,.00072,g.wood).rotation_euler.y = pi/2
    rod(centre-V((.237,0,0)),centre+V((.237,0,0)),radius,paper(),"Supply roll")
    rod(centre-V((.311,0,0)),centre+V((.311,0,0)),.014,g.brass,"Stock arbor")
    for side in (-1,1):
        rod((side*.305,.121,1.172),(side*.319,.121,1.172),.029,g.dark,"Retainer")
    surface("Feed length",paper(),12,28,lambda u,v: ((u-.5)*.474,
            .032-.012*v*v, 1.172-.105*v),thickness=.0005)
    with group("Feed"):
        rod((-0.293, 0, 0), (0.293, 0, 0), 0.036, g.dark, "Rubber platen")
        rod((-0.359, 0, 0), (0.359, 0, 0), 0.011, g.chrome, "Feed shaft")
        for s in (-1, 1):
            rod((s * 0.326, 0, 0), (s * 0.363, 0, 0), 0.031, iron, "Thumbwheel")
            for r in (0.029, 0.019, 0.009):
                ring((s * 0.364, 0, 0), r, 0.0014, g.brass).rotation_euler.y = pi / 2
            for j in range(21):
                a = j * tau / 21
                y, z = 0.031 * cos(a), 0.031 * sin(a)
                rod((s * 0.329, y, z), (s * 0.36, y, z), 0.002, g.brass, "Flute")
    with group("Carriage"):
        box("Type box", (0, 0, 0), (0.069, 0.082, 0.042), iron, 0.006)
        for s in (-1, 1):
            box("Ribbon fork", (s * 0.027, 0, 0.021), (0.006, 0.046, 0.03), g.brass, 0.002)
            front_pin(s * 0.024, -0.042, 0.004, 0.004)
        for i in range(6):
            box("Slug", ((i - 2.5) * 0.006, -0.032, 0.005), (0.004, 0.029, 0.015), g.chrome, 0.001)
    with group("Impression"):
        box("Hammer", (0, -0.018, 0), (0.017, 0.015, 0.055), g.chrome, 0.003)
        box("Type face", (0, -0.01, 0.021), (0.019, 0.014, 0.012), g.dark, 0.001)


WIRE = V((1.53, 3.264, 0.45))
ADVANCE = 0.474 / 1560


def tractor_margins(stock):
    """Round holes on half-inch centres, cut through both faces of the web."""
    sh = g.Shader(stock)
    uv = sh.node("SeparateXYZ")
    sh.set(uv.inputs[0],sh.node("TexCoord").outputs["UV"])
    edge = sh.math("ABSOLUTE", sh.math("SUBTRACT", uv.outputs[0], .5))
    dx = sh.math("SUBTRACT", sh.math("MULTIPLY",edge,.474),.229)
    pitch = sh.math("FRACT",sh.math("MULTIPLY",uv.outputs[1],23))
    dz = sh.math("MULTIPLY",sh.math("SUBTRACT",pitch,.5),.0127)
    radius = sh.math("ADD",sh.math("MULTIPLY",dx,dx),sh.math("MULTIPLY",dz,dz))
    sh.set(sh.tree.nodes["Principled BSDF"].inputs["Alpha"],
           sh.math("GREATER_THAN",radius,.00285**2))


def dispatch_desk(view):
    global page, clock, platen, carriage, hammer
    if view in ("p_teletype", "p_paper", "p_credits"):
        stock("Drop Deck Stool")
        place("Stool", (0.84, 3.27, 0.45))
        velvet()
        place("Deck", O)
    else:
        stock("Stool Deck Drop Wings Bass Bongos Kit Horn Vibes Mic Side Valance")
        valance, front = club.stage()
        if view != 'p_band':
            return_wing()
        valance.hide_render = True
        for o in front:
            o.hide_render = o.name != "Stool" or view == "p_band"
        club.light((0, 3.8, 2.55), "key", 220, 0.32, (0, 5.74, 1.83), 78).data.spot_blend = 1
    if view != "p_credits":
        player()
    spot()
    if view == "p_band":
        for o in bpy.data.objects["probe"].children_recursive:
            o.hide_render = True
        club.shot = "d_band"
        return
    with group("Page printer"):
        iron = g.finish("midnight", 185, 0.37, 0.22, (3, 1, 1))
        for s, colour in zip(
            iron.node_tree.nodes["Color Ramp"].color_ramp.elements, ("#19151f", "#37354a")
        ):
            s.color = k.lin(colour)
        iron.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.000071
        printer_stand(iron)
        cabinet(iron)
        hood(iron)
        keyboard(iron)
        feed(iron)
    place("Page printer", WIRE)
    platen = place("Feed", WIRE + V((0, 0.04, 1.006)))
    carriage = place("Carriage", WIRE + V((0, -0.067, 0.965)))
    hammer = place("Impression", O, parent=carriage)
    if view == "p_credits":
        credits_web()
    else:
        stock_roll, clock, _ = printed("wire")
        tractor_margins(stock_roll)

        # The fresh paper unrolls just in front of the platen. The unused length
        # travels inside the cover while the stock roll sits behind the head.
        def outgoing(u, v):
            z = v * 960 * ADVANCE
            return ((u - 0.5) * 0.474, 0.002 + 0.126 * z + 0.016 * sin(v * pi) + 0.004 * (u - 0.5) ** 2, z)

        page = sheet("Wire service", stock_roll, 64, 96, outgoing, 0.00048)
    club.light(
        WIRE + V((0.34, -0.676, 1.7)), "ivory", 23, 0.72, WIRE + V((0, 0, 1))
    ).visible_glossy = False
    club.light(
        WIRE + V((0.64, 0.326, 1.43)), "key", 15, 0.48, WIRE + V((0, 0, 0.76))
    ).visible_glossy = False


def impression(f):
    # One impression per spoken word. For a line return, move the feed first
    # and run the type box left while there is still a blank over the hammer.
    i = max([i for i, (on, _, _, _) in enumerate(KEYS) if on <= f], default=-1)
    on, row, col, word = KEYS[i] if i >= 0 else (0, 0, 0, "")
    next_frame, next_row = KEYS[i + 1][:2] if i + 1 < len(KEYS) else (270, row)
    end = min(next_frame - 1, on + len(word) + 1)
    x = col + round(len(word) * ease(f, on, end))
    if next_row > row:
        feed = ease(f, max(on + 1, next_frame - 4), next_frame)
        x *= 1 - feed
        row += feed
    clock.default_value = (f + 0.5) / 255
    paper_z = 1.026 - (960 - 146 - 103 * row) * ADVANCE
    page.location = WIRE + V((0, -0.062, paper_z))
    platen.rotation_euler.x = -row * 103 * ADVANCE / 0.036
    carriage.location.x = WIRE.x + ADVANCE * (120 + 60 * x - 780)
    hammer.rotation_euler.x = 0.1 - 0.95 * ease(f, on - 1, on) * (1 - ease(f, on, on + 2))


def teletype(view, f, move):
    if view == "p_band":
        return club.camera(f)
    impression(f)
    rig = bpy.data.objects["probe"]
    rig.rotation_euler = (0.117, 0, 0.219)
    if view == "p_teletype":
        return k.camera(view, WIRE + V((.855, -1.64, 1.68)), WIRE + V((0, 0, .987)), 44, 12)
    if view == "p_paper":
        return k.camera(view, WIRE + V((0.022, -0.975, 1.183)), WIRE + V((0, -0.024, 1.136)), 54, 10)
    start = SEAT + V((1.631, -2.398, .711))
    finish = WIRE + V((-.175, -1.428, 1.249))
    target = (SEAT + V((0.346, 0, 0.034))).lerp(WIRE + V((-0.018, 0, 1.112)), move)
    return k.camera(view, start.lerp(finish, move), target, 38 + 23 * move, 9)


def credits_web():
    """Continuous forms in 48's paper path. Move the web past a fixed platen."""
    import credits_printer as c
    global page, clock, paper_feed
    c.validate()
    m = paper("ivory")
    sh = g.Shader(m)
    base = sh.tree.nodes["Principled BSDF"]
    base.inputs["Specular IOR Level"].default_value = .07
    # A travelling material coordinate in metres carries the fibres, ink,
    # perforations and tractor holes together, including fractional feeds.
    paper_feed = sh.node("Value", label="Web travel").outputs[0]
    clock = sh.node("Value", label="Impression").outputs[0]
    uv = sh.node("SeparateXYZ")
    sh.set(uv.inputs[0], sh.node("TexCoord").outputs["UV"])
    op = sh.math
    x = op("MULTIPLY", op("SUBTRACT", uv.outputs[0], .5), c.STOCK)
    z = op("SUBTRACT", op("ADD", .981 - c.LINE,
                          op("MULTIPLY", uv.outputs[1], .318)), paper_feed)
    fibre = sh.node("CombineXYZ")
    sh.set(fibre.inputs[0], x)
    sh.set(fibre.inputs[1], z)
    sh.set(sh.tree.nodes["Noise Texture"].inputs[0], fibre.outputs[0])
    col = op("ADD", c.COLS/2, op("DIVIDE", x, c.PITCH))
    row = op("SUBTRACT", .5, op("DIVIDE", z, c.LEADING))
    pos = sh.node("CombineXYZ")
    sh.set(pos.inputs[0], op("DIVIDE", col, c.COLS))
    sh.set(pos.inputs[1], op("SUBTRACT", 1, op("DIVIDE", row, c.ROWS)))
    image = bpy.data.images.load(str(c.MASTER))
    image.colorspace_settings.name = "Non-Color"
    raster = sh.node("TexImage", image=image, extension="CLIP")
    sh.set(raster.inputs[0], pos.outputs[0])
    cell = op("ADD", op("MULTIPLY", c.COLS, op("FLOOR", row)), op("FLOOR", col))
    coverage = op("MULTIPLY", op("LESS_THAN", cell, clock), raster.outputs[0])

    margin = op("ABSOLUTE", x)
    dx = op("SUBTRACT", margin, .229)
    dz = op("SUBTRACT", op("FLOORED_MODULO", z, .0127), .00635)
    holes = op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dz, dz))
    sh.set(base.inputs["Alpha"], op("GREATER_THAN", holes, .00285**2))
    # Perforated strip inside each tractor margin.
    seam = op("LESS_THAN", op("ABSOLUTE", op("SUBTRACT", margin, .219)), .00019)
    perf = op("MULTIPLY", seam, op("LESS_THAN", op("FLOORED_MODULO", z, .003175), .00185))
    wash = sh.node("MixRGB")
    sh.set(wash.inputs[0], op("MAXIMUM", coverage, op("MULTIPLY", perf, .35)))
    # A less yellow stock for the ungraded close-up, with headroom for
    # the light on the top right of the web.
    for e, strength in zip(sh.tree.nodes["Color Ramp"].color_ramp.elements, (.57, .65)):
        e.color = (*(v * strength for v in (.84, .92, .99)), 1)
    sh.set(wash.inputs[1], sh.tree.nodes["Color Ramp"].outputs[0])
    sh.set(wash.inputs[2], k.col("ink"))
    sh.set(base.inputs["Base Color"], wash.outputs[0])

    def path(u,v):
        return ((u-.5)*c.STOCK, -.015 + .006*v - .002*sin(pi*v)
                + .00065*cos(2*pi*u)*sin(pi*v), .981+.318*v)

    page = sheet("Credits web", m, 80, 64, path, .00038)
    page.location = WIRE
    # The narrower slug on this carriage clears the freshly struck line.
    head = next(o for o in bpy.data.collections["Impression"].objects if o.name.startswith("Type face"))
    head.scale.x = .51
    shaft = next(o for o in bpy.data.collections["Impression"].objects if o.name.startswith("Hammer"))
    shaft.scale.x = .72
    # Raised rib and rivet on the narrower hammer, only fitted to this head.
    box("Rib", (0, -.0256, .001), (.0032, .0016, .024), g.chrome, .0007).parent = hammer
    rod((0, -.027, .017), (0, -.025, .017), .0025, g.brass, "Slug pin").parent = hammer
    club.light(WIRE + V((-.024, -.62, .81)), "ivory", 3.2, .8,
               WIRE + V((0, 0, 1.04))).visible_glossy = False


def credits_impression(f):
    import credits_printer as c
    rows, col, hit, gate = c.state(f)
    clock.default_value = gate
    paper_feed.default_value = rows * c.LEADING
    platen.rotation_euler.x = -rows * c.LEADING / .036
    carriage.location.x = WIRE.x + (col+.5-c.COLS/2) * c.PITCH
    hammer.location = (0, .023 if hit else .005, .015 if hit else .009)
    hammer.rotation_euler.x = -.85 if hit else .1
    return k.camera("p_credits", WIRE+V((0,-1.394,1.152)), WIRE+V((0,-.014,1.090)), 90)
