"""Append live Mixamo rigs and solve a two-link reach in each player's local stage."""

import bpy
from math import sqrt
from mathutils import Matrix, Vector
import sr_kit as k
from gr_kit import cloth, finish, rod, shadow
import gr_kit as kit
import figlib as pose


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
        fabric = shadow
        for slot in o.material_slots:
            slot.material = fabric
    if seated:
        for s, prefix in ((1, "Left"), (-1, "Right")):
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
    rig.location.z -= floor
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


def owner(reverse=False):
    rig = player(44, True, True)
    pose.bend(rig, "Head", 32, "Y")
    for side in (-1, 1):
        target = (0.202, -0.448, 0.787) if side > 0 else (-0.123, -0.411, 0.7857)
        if reverse and side < 0:
            target = (-0.469, -0.366, 0.7857)
        reach(rig, side, target, 11, (side * 0.085, -1, -0.168))
        # Match the plane of the knuckles to the tabletop, preserving the wrist aim.
        prefix = "Left" if side > 0 else "Right"
        hand = rig.pose.bones[pose.P + prefix + "Hand"]
        axis = (hand.tail - hand.head).normalized()
        across = joint(rig, prefix + "HandPinky1") - joint(rig, prefix + "HandIndex1")
        across = (across - axis * axis.dot(across)).normalized()
        horizontal = Vector((side, 0, 0))
        horizontal = (horizontal - axis * axis.dot(horizontal)).normalized()
        turn = Matrix.Translation(hand.head)
        hand.matrix = (
            turn
            @ across.rotation_difference(horizontal).to_matrix().to_4x4()
            @ turn.inverted()
            @ hand.matrix
        )
        bpy.context.view_layer.update()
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


def tailor(suit):
    """Classify the packed UV islands of the library dinner suit before subdivision."""
    from math import sin, exp, cos, pi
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
    coat.modifiers.new("Turned edges", "SOLIDIFY").thickness = 0.0014
    # Wrinkles radiate out from the sleeve heads and compress across the waist.
    normals = [v.normal.copy() for v in baked.vertices]
    for vertex in baked.vertices:
        x, y, z = vertex.co
        a = abs(x)
        if z < 0.5:
            continue
        if a < 0.196 and y > 0:
            load = exp(-(((z - 0.903 + 0.38 * (0.18 - a)) / 0.117) ** 2))
            ripples = 0.0075 * sin(101 * z - 43 * a + 1.3 * sin(17 * x) - x * 7) * load * (0.2 + 4 * a)
            ripples += 0.003 * sin(92 * z + cos(21 * x)) * exp(-(((z - 0.73) / 0.084) ** 2))
            ripples -= 0.004 * exp(-((x / 0.006) ** 2))
            vertex.co.y += ripples * min(1, y / 0.05) * min(1, max(0, (1.13 - z) / 0.05))
        elif a > 0.185 and 0.72 < z < 1.12:
            elbow = exp(-(((z - 0.811) / 0.066) ** 2) - ((y + 0.096) / 0.097) ** 2)
            vertex.co += normals[vertex.index] * (
                0.006 * sin(157 * (z - y * 0.75) + 18 * x) * elbow
                + 0.004 * exp(-(((a - 0.206) / 0.025) ** 2) - ((z - 1.07) / 0.033) ** 2)
            )
    baked.update()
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
                points.append(p + n * 0.00035)
        if len(points) > 1:
            kit.cord(name, points, r, lining)

    seam("Centre back", [(0, 0.684 + i * 0.003) for i in range(155)], 0.00125)

    # Shape the overlapping edge of the closed kick pleat over the seated hips.
    def vent(u, v):
        x = -0.062 + (0.076 - 0.014 * v) * u
        z = 0.521 + 0.165 * v - 0.004 * u * (1 - v)
        p, n, _, _ = tree.ray_cast((x, 0.3, z), (0, -1, 0))
        return p + n * (0.0042 * u**2 * (1 - v**6) - 0.001 * (1 - u))

    kit.surface("Vent overlap", fabric, 26, 45, vent, thickness=0.0017)
    kit.cord("Vent stitching", [vent(0.977, i / 54) for i in range(55)], 0.00061, lining)
    for s in (-1, 1):
        seam(
            "Armscye",
            [
                (s * (0.211 - 0.044 * sin(pi * t)), 0.883 + 0.19 * t)
                for t in [i / 80 for i in range(81)]
            ],
            0.00105,
        )
        seam("Shoulder", [(s * (0.081 + i * 0.0018), 1.135 - i * 0.00089) for i in range(71)], 0.00093)

    # A bias cut collar rolls outward below the existing white neckband.
    def fall(u, v):
        # Sample the seated shoulder instead of revolving a freestanding collar.
        f = 2 * u - 1
        x = f * (0.099 - 0.006 * v)
        z = 1.143 + 0.035 * v - 0.01 * f * f - 0.027 * v * f * f + 0.002 * sin(4 * f)
        p, _, _, _ = tree.ray_cast((x, 0.26, z), (0, -1, 0))
        return x, p.y + (0.004 + 0.004 * sin(pi * v) + 0.003 * v**6) * (1 - 1.39 * f**6), z

    kit.surface("Collar fall", fabric, 144, 24, fall, thickness=0.0026)
    for v in (0.045, 0.93):
        kit.cord("Roll stitching", [fall(i / 144, v) for i in range(145)], 0.00062, lining)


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
