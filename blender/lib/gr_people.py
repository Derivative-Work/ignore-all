"""Append live Mixamo rigs and solve a two-link reach in each player's local stage."""

import bpy
from math import sqrt
from mathutils import Matrix, Vector
import sr_kit as k
from gr_kit import cloth, finish, rod, shadow
import gr_kit as kit
import figlib as pose


def silhouette(obj):
    """Round the live pose after skinning. Hair cards would render as solid fins."""
    import bmesh

    if "afro01" in obj.name or "braid01" in obj.name:
        # Wrap the cut with a single cap, retaining the rig's hair weights.
        cap = bmesh.new()
        cap.from_mesh(obj.data)
        bmesh.ops.delete(cap, geom=list(cap.faces), context="FACES_ONLY")
        bmesh.ops.delete(cap, geom=list(cap.edges), context="EDGES_FACES")
        if "braid01" in obj.name:
            # Gather the hanging length into the chignon above the nape.
            top = max(v.co.z for v in cap.verts)
            nape = top - 0.201
            for v in cap.verts:
                # Compress the wave toward the nape and expose the forehead.
                t = min(1, max(0, (top - v.co.z - 0.066) / 0.12))
                v.co.x *= 1 - 0.26 * t
                if v.co.y < 0:
                    v.co.y *= 1 - 0.57 * t
            bmesh.ops.delete(cap, geom=[v for v in cap.verts if v.co.z < nape], context="VERTS")
        bmesh.ops.convex_hull(cap, input=list(cap.verts))
        bmesh.ops.delete(cap, geom=[v for v in cap.verts if not v.link_faces], context="VERTS")
        cap.to_mesh(obj.data)
        cap.free()
    sub = obj.modifiers.new("Stage outline", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 3 if "afro01" in obj.name else 2
    if "suit" in obj.name or "braid" in obj.name:
        smooth = obj.modifiers.new("Ease edges", "SMOOTH")
        smooth.iterations = 3
        smooth.factor = 0.54


def player(number, seated, owner=False):
    name = f"fig_{number:02d}_" + ("seated_play" if seated else "stand")
    with bpy.data.libraries.load(str(k.ROOT / "assets/figures/figures.blend")) as (_, data):
        data.collections = [name]
    figure = data.collections[0]
    kit.current.children.link(figure)
    rig = next(o for o in figure.objects if o.type == "ARMATURE")
    rig.animation_data_clear()
    # Normalize the tallest and shortest bodies without scaling their instruments.
    rig.scale *= {6: 0.8, 8: 1.09, 36: 0.922, 45: 0.953}.get(number, 1)
    for o in figure.objects:
        if o.type != "MESH":
            continue
        if owner:
            if "shoes" in o.name:
                for slot in o.material_slots:
                    slot.material = kit.finish("black", 98, 0.29)
            continue
        silhouette(o)
        fabric = shadow
        for slot in o.material_slots:
            slot.material = fabric
    if seated:
        for s, prefix in ((1, "Left"), (-1, "Right")):
            if number == 36:
                # Straddle a 13 inch snare. The right shoe rocks on the treadle.
                pose.aim(rig, prefix + "UpLeg", (s * 0.405, -1, -0.187 if s < 0 else -0.223))
                pose.aim(rig, prefix + "Leg", (-s * 0.036, 0.049, -1))
            else:
                pose.aim(rig, prefix + "UpLeg", (s * 0.14, -1, -0.22))
                pose.aim(rig, prefix + "Leg", (s * 0.114, 0.29 if owner else -0.12, -1))
            pose.aim(rig, prefix + "Foot", (s * 0.375 if owner else 0, -1, -0.3))
    pose.aim(rig, "Head", (0, -0.16 if owner else -0.34, 1))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    floor = min(
        (o.matrix_world @ Vector(p)).z
        for o in figure.objects
        if o.type == "MESH" and not o.hide_render
        for p in o.evaluated_get(dg).bound_box
    )
    # A subdivision pass rounds the outermost sole by a fraction of a millimetre.
    rig.location.z -= floor + (0 if owner else 0.00075)
    bpy.context.view_layer.update()
    print(
        number,
        "head",
        joint(rig, "Head"),
        "hip",
        joint(rig, "LeftUpLeg"),
        "shoulder",
        joint(rig, "LeftArm"),
        flush=True,
    )
    return rig


def joint(rig, bone):
    return rig.matrix_world @ rig.pose.bones[pose.P + bone].head


def reach(rig, side, goal, curl=26, direction=(0, -1, -0.18)):
    prefix = "Left" if side > 0 else "Right"
    shoulder, elbow, wrist = [joint(rig, prefix + b) for b in ("Arm", "ForeArm", "Hand")]
    a, b = (elbow - shoulder).length, (wrist - elbow).length
    hand = Vector(direction).normalized()
    span = Vector(goal) - hand * 0.08 - shoulder
    length = min(span.length, a + b - 0.002)
    axis = span.normalized()
    pole = Vector((side * 0.6, 0.35, -1))
    along = (a * a - b * b + length * length) / (2 * length)
    upper = axis * along + (pole - axis * pole.dot(axis)).normalized() * sqrt(
        max(0, a * a - along * along)
    )
    pose.arm(rig, side, upper, axis * length - upper, hand)
    pose.curl_fingers(rig, curl, 15, (prefix,))
    palm = joint(rig, prefix + "Hand") + 0.08 * hand
    print(prefix, palm, "error", round((Vector(goal) - palm).length, 3))
    return palm


def roll_palm(rig, side, across):
    """Roll the wrist so the index-to-little-finger line follows across."""
    prefix = "LeftHand" if side > 0 else "RightHand"
    hand = rig.pose.bones[pose.P + prefix]
    axis = (hand.tail - hand.head).normalized()

    def transverse(v):
        return (v - axis * axis.dot(v)).normalized()

    current = transverse(joint(rig, prefix + "Pinky1") - joint(rig, prefix + "Index1"))
    turn = Matrix.Translation(hand.head)
    rotation = current.rotation_difference(transverse(Vector(across))).to_matrix().to_4x4()
    hand.matrix = turn @ rotation @ turn.inverted() @ hand.matrix
    bpy.context.view_layer.update()


def owner(reverse=False):
    rig = player(44, True, True)
    pose.bend(rig, "Head", 32, "Y")
    for side in (-1, 1):
        target = (0.202, -0.448, 0.787) if side > 0 else (-0.123, -0.411, 0.7857)
        if reverse and side < 0:
            target = (-0.469, -0.366, 0.7857)
        reach(rig, side, target, 11, (side * 0.085, -1, -0.168))
        roll_palm(rig, side, (side, 0, 0))
    bpy.context.view_layer.update()
    objects = kit.current.all_objects
    tailor(next(o for o in objects if "elegantsuit" in o.name))
    groom(next(o for o in objects if "short02" in o.name), rig)
    shoes = next(o for o in objects if "shoes" in o.name)
    lace_shoes(shoes, rig)
    for prefix in ("Left", "Right"):
        ankle = joint(rig, prefix + "Foot")
        knee = joint(rig, prefix + "Leg")
        # Ribbed hose extends into the trouser cuff.
        rod(
            ankle,
            ankle + 0.29 * (knee - ankle),
            0.038,
            finish("ink", 310, 0.82, 0, (3, 3, 0.6)),
            "Sock",
            top=0.049,
        )


def lace_shoes(shoes, rig):
    from mathutils.bvhtree import BVHTree

    shoe = shoes.evaluated_get(bpy.context.evaluated_depsgraph_get())
    tree = BVHTree.FromPolygons(
        [shoe.matrix_world @ v.co for v in shoe.data.vertices],
        [p.vertices[:] for p in shoe.data.polygons],
    )
    for side in (-1, 1):
        foot = joint(rig, ("Left" if side > 0 else "Right") + "Foot")

        def upper(distance, offset):
            x = foot.x + side * 0.34 * distance + offset
            y = foot.y - distance + 0.34 * side * offset
            p, n, _, _ = tree.ray_cast((x, y, 0.226), (0, 0, -1))
            return p + n * 0.001 if p is not None else None

        for i in range(5):
            for slope in (-1, 1):
                path = [
                    upper(0.057 + 0.012 * i + slope * 0.006 * j / 8, 0.022 * j / 8)
                    for j in range(-8, 9)
                ]
                if all(path):
                    kit.cord("Waxed lace", path, 0.00165, kit.dark)
                    for p in path[::16]:
                        kit.ring(p, 0.003, 0.0007, kit.dark)


def shape_worsted(baked, rig):
    """Ease in the sleeve caps and shape the pulls along each posed sleeve."""
    from math import sin, exp

    arms = {}
    for side, prefix in ((-1, "Right"), (1, "Left")):
        root, elbow, wrist = [joint(rig, prefix + b) for b in ("Arm", "ForeArm", "Hand")]
        upper = (elbow - root).normalized()
        lower = (wrist - elbow).normalized()
        arms[side] = elbow, (upper + lower).normalized(), (lower - upper).normalized()

    def bell(t):
        return exp(-t * t)

    def tuck(d, width):
        # The rounded lip on the loaded side catches the key.
        return 0.76 * bell(d / width - 1.25) - bell(d / width)

    normals = [v.normal.copy() for v in baked.vertices]
    for vertex, normal in zip(baked.vertices, normals):
        x, y, z = vertex.co
        a = abs(x)
        if z < 0.5:
            continue
        if a < 0.225 and y > 0:
            tension = 0
            # Distance along the back from the reaching armhole.
            u = x + 0.182
            for start, slope, length, width, depth in (
                (0.92, 0.88, 0.123, 0.012, 0.008),
                (0.942, 0.34, 0.18, 0.014, 0.009),
                (0.905, -0.14, 0.16, 0.017, 0.011),
                (0.879, -0.68, 0.117, 0.011, 0.008),
            ):
                line = start + u * slope - 0.95 * u * u
                tension += depth * tuck(z - line, width + 0.027 * abs(u)) * bell((u - 0.031) / length)
            tension += 0.007 * tuck(x - 0.017 * sin(15 * z), 0.021) * bell((z - 1.014) / 0.091)
            tension += 0.008 * tuck(z - 0.84 - 0.52 * x, 0.016) * bell((x - 0.131) / 0.072)
            for height, slope, depth in (
                (0.606, -0.25, 0.009),
                (0.666, 0.16, 0.012),
                (0.702, 0.25, 0.007),
            ):
                tension += depth * tuck(
                    z - height - slope * x + 0.013 * sin(18 * x + height * 35), 0.015
                )
            fade = min(1, y / 0.052, (0.225 - a) / 0.045, max(0, (1.126 - z) / 0.054))
            vertex.co.y += fade * (tension - 0.0023 * bell(x / 0.006))
        if a > 0.16:
            elbow, axis, inside = arms[1 if x > 0 else -1]
            d = vertex.co - elbow
            if d.length < 0.155:
                t = axis.dot(d)
                bend = inside.dot(d)
                cross = axis.cross(inside).dot(d)
                ridges = 0
                for centre, slope, depth in (
                    (-0.063, 0.46, 0.006),
                    (-0.022, -0.19, 0.011),
                    (0.015, 0.53, 0.009),
                    (0.060, -0.29, 0.006),
                ):
                    ridges += depth * tuck(t - centre - slope * cross + 4 * cross * cross, 0.011)
                vertex.co += (
                    normal
                    * ridges
                    * min(1, max(0, (bend + 0.064) / 0.068))
                    * bell((d.length / 0.121) ** 3)
                )
        # Smooth batting follows the shoulder line beyond the armhole.
        pad = bell((a - 0.209) / 0.037) * bell((y + 0.012) / 0.082) * bell((z - 1.066) / 0.057)
        vertex.co.z += 0.008 * pad
        vertex.co += 0.004 * pad * normal
    baked.update()


def tailor(suit):
    """Classify the packed UV islands of the library dinner suit before subdivision."""
    from math import sin, cos, pi
    from mathutils.bvhtree import BVHTree

    fabric = finish("midnight", 425, 0.71, 0, (1, 1, 2), 0.1)
    lining = finish("midnight", 455, 0.65, 0, (1, 1, 2), 0.084)
    kit.weave(fabric, 0.00062, 0.000068)
    kit.weave(lining, 0.00062, 0.000059)
    horn = kit.material("black", rough=0.24)
    suit.data.materials.clear()
    for mat in (fabric, cloth, kit.material("royal"), horn, lining):
        suit.data.materials.append(mat)
    uv = suit.data.uv_layers.active.data
    # Boundaries measured on male_elegantsuit01_diffuse. The small islands above
    # the back are the two rows of cuff buttons and the jacket closure.
    for f in suit.data.polygons:
        u, v = sum((uv[i].uv for i in f.loop_indices), Vector((0, 0))) / len(f.loop_indices)
        if 0.31 < u < 0.38 and 0.54 < v < 0.65:
            f.material_index = 1
        if 0.318 < u < 0.39 and 0.54 < v < 0.9:
            f.material_index = 1
        if 0.35 < u < 0.49 and v > 0.81 and (u < 0.39 or v > 0.9 or u < 0.42 and v > 0.85):
            f.material_index = 2 if 0.36 < u < 0.418 and v < 0.924 else 1
        if u < 0.315 and v > 0.899 or 0.89 < u < 0.929 and 0.54 < v < 0.8:
            f.material_index = 3
        if 0.728 < u < 0.88 and v > 0.52 or u > 0.89 and v > 0.83:
            f.material_index = 4
    sub = suit.modifiers.new("Tailor", "SUBSURF")
    sub.levels = 2
    baked = bpy.data.meshes.new_from_object(suit.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    baked.transform(suit.matrix_world)
    suit.hide_render = True
    coat = kit.attach(bpy.data.objects.new("Seated worsted", baked))
    press = coat.modifiers.new("Pressed wool", "SMOOTH")
    press.factor = 0.52
    press.iterations = 2
    coat.modifiers.new("Turned edges", "SOLIDIFY").thickness = 0.0014
    shape_worsted(baked, suit.parent)
    tree = BVHTree.FromPolygons([v.co for v in baked.vertices], [f.vertices[:] for f in baked.polygons])
    # Follow the sewn boundary between each sleeve top and underpanel.
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(baked)
    for edge in bm.edges:
        if len(edge.link_faces) == 2 and {f.material_index for f in edge.link_faces} == {0, 4}:
            for vert in edge.verts:
                vert.co += vert.normal * 0.00044
    bm.to_mesh(baked)
    bm.free()

    def seam(name, line, r):
        points = []
        for x, z in line:
            p, n, _, _ = tree.ray_cast((x, 0.3, z), (0, -1, 0))
            if p is not None:
                points.append(p + n * 0.00012)
        if len(points) > 1:
            kit.cord(name, points, r, lining)

    seam("Centre back", [(0, 0.684 + i * 0.003) for i in range(155)], 0.00069)

    # Shape the overlapping edge of the closed kick pleat over the seated hips.
    def vent(u, v):
        x = -0.062 + (0.076 - 0.014 * v) * u
        z = 0.521 + 0.165 * v - 0.004 * u * (1 - v)
        p, n, _, _ = tree.ray_cast((x, 0.3, z), (0, -1, 0))
        return p + n * (0.0042 * u**2 * (1 - v**6) - 0.001 * (1 - u))

    kit.surface("Vent overlap", fabric, 26, 45, vent, thickness=0.0017)
    kit.cord("Vent stitching", [vent(0.977, i / 54) for i in range(55)], 0.00061, lining)
    for side in (-1, 1):
        # Carry the set-in seam over the crown and down the front.
        head = []
        for i in range(141):
            angle = -0.815 + 0.022 * i
            direction = Vector((0, cos(angle), sin(angle)))
            axis = Vector((side * (0.19 - 0.02 * cos(2 * angle) - 0.007 * sin(angle)), -0.022, 0.989))
            p, n, _, _ = tree.ray_cast(axis + direction * 0.27, -direction)
            if p is not None:
                head.append(p + n * 0.00005)
        kit.cord("Armscye", head, 0.00076, lining)
        seam(
            "Side body",
            [
                (side * (0.141 + 0.030 * t**4 - 0.012 * sin(pi * t)), 0.592 + 0.397 * t)
                for t in (i / 150 for i in range(151))
            ],
            0.00059,
        )

    # Continuous bias-cut fall. v starts at the hem, turns over the
    # stand and returns under the neckband. Ends run forward into lapels.
    def fall(u, v):
        angle = (0.5 - u) * 4.42
        t = min(v / 0.88, 1)
        roll = max(0, (v - 0.88) / 0.12)
        side = 1 - cos(angle)
        rx = 0.13 - 0.044 * t - 0.015 * roll
        ry = 0.096 - 0.028 * t - 0.008 * roll
        z = 1.133 + 0.045 * t - 0.009 * roll**2 + (0.0135 - 0.018 * t) * side
        z -= 0.055 * max(0, side - 0.73) ** 2
        return rx * sin(angle), -0.016 + ry * cos(angle) + 0.003 * sin(pi * t), z

    kit.surface("Collar fall", fabric, 160, 40, fall, thickness=0.0022)
    kit.cord("Felled edge", [fall(i / 160, 0.049) for i in range(161)], 0.00043, lining)


def groom(cap, rig):
    """Area-sample the short cut and grow tapered locks tangent to its scalp."""
    import numpy as np
    from mathutils import Matrix

    random = np.random.default_rng(kit.seed)
    evaluated = cap.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.data
    mesh.calc_loop_triangles()
    vertices = np.array([tuple(evaluated.matrix_world @ v.co) for v in mesh.vertices])
    triangles = vertices[[list(t.vertices) for t in mesh.loop_triangles]]
    crosses = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    area = np.linalg.norm(crosses, axis=1)

    def unit(x):
        return x / np.maximum(np.linalg.norm(x, axis=1)[:, None], 1e-9)

    head = rig.pose.bones[pose.P + "Head"]
    anchor = rig.matrix_world @ head.matrix @ Matrix.Translation((0, head.length, 0))
    for count, role in [(42500, "ink"), (4000, "walnut"), (2700, "chrome")]:
        index = random.choice(len(area), count, p=area / area.sum())
        root = (random.dirichlet([1, 1, 1], count)[:, :, None] * triangles[index]).sum(axis=1)
        normal = unit(crosses[index])
        origin = np.array([0.024, -0.061, 1.306])
        normal *= np.sign(((root - origin) * normal).sum(axis=1))[:, None]
        top = np.clip((root[:, 2] - 1.319) / 0.079, 0, 1)
        part = root[:, 0] + 0.6 * root[:, 1] + 0.033
        direction = np.stack(
            (0.43 * np.sign(part) * top + 0.21, 0.27 + 0.74 * top, -1 + top * 0.79), axis=1
        )
        tangent = unit(
            direction
            - normal * (direction * normal).sum(axis=1)[:, None]
            + random.normal(0, 0.063, root.shape)
        )
        length = (0.009 + 0.025 * top) * random.uniform(0.68, 1.09, count)
        points = []
        for t in np.linspace(0, 1, 7):
            lift = 0.0003 + (0.0022 + 0.006 * top) * np.sin(np.pi * t) - 0.004 * t * t * top
            points.append(root + tangent * (t * length)[:, None] + normal * lift[:, None])
        data = bpy.data.hair_curves.new("Side part")
        data.add_curves([7] * count)
        data.attributes["position"].data.foreach_set(
            "vector", np.stack(points, axis=1).astype("f").ravel()
        )
        radius = data.attributes.new("radius", "FLOAT", "POINT")
        radius.data.foreach_set("value", np.tile(np.linspace(0.000105, 0.000012, 7, dtype="f"), count))
        data.materials.append(kit.material(role, rough=0.34))
        obj = kit.attach(bpy.data.objects.new("Brilliantine", data))
        obj.parent = rig
        obj.parent_type = "BONE"
        obj.parent_bone = head.name
        obj.matrix_parent_inverse = anchor.inverted()
