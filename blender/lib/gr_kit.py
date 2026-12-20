"""Reusable set construction in metres. Profiles run from foot to crown."""

import json
from math import pi, sin, cos, tau, exp
from random import Random
import bpy, bmesh
from mathutils import Vector
import sr_kit as k


def material(role, metal=0, rough=0.4, glow=0):
    m, p = k._principled(role)
    for key, value in [
        ("Base Color", k.col(role)),
        ("Metallic", metal),
        ("Roughness", rough),
        ("Emission Color", k.col(role)),
        ("Emission Strength", glow),
    ]:
        p.inputs[key].default_value = value
    if role in ("lipstick", "oxblood"):
        p.inputs["Sheen Weight"].default_value = 0.18
        p.inputs["Sheen Tint"].default_value = k.col("lipstick")
    return m


def mesh(name, loc, mat, vertices, faces, bevel=0, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    o = attach(bpy.data.objects.new(name, data))
    o.location = loc
    data.materials.append(mat)
    if smooth:
        k.smooth(o)
    if bevel:
        k.bevel(o, bevel)
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return o


def solid(name, loc, path, height, mat, bevel=0):
    n = len(path)
    return mesh(
        name,
        loc,
        mat,
        [(x, y, z) for z in (-height / 2, height / 2) for x, y in path],
        [list(reversed(range(n))), list(range(n, 2 * n))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        bevel,
    )


def box(name, loc, dims, m, b=0, a=0):
    x, y, h = dims
    o = solid(
        name, loc, [(i * x / 2, j * y / 2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]], h, m, b
    )
    o.rotation_euler.z = a
    return o


def roundel(name, p, r, h, m, b=0, top=None):
    n = 40
    o = mesh(
        name,
        p,
        m,
        [
            (s * cos(i * pi * 2 / n), s * sin(i * pi * 2 / n), z)
            for z, s in [(-h / 2, r), (h / 2, r if top is None else top)]
            for i in range(n)
        ],
        [list(reversed(range(n))), list(range(n, 2 * n))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        b,
    )
    for f in list(o.data.polygons)[2:]:
        f.use_smooth = True
    return o


def rod(p, q, r, m, name="Rod", top=None):
    p, q = Vector(p), Vector(q)
    o = roundel(name, (p + q) / 2, r, (q - p).length, m, top=top)
    o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    return o


def ball(name, p, r, m):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1)
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    o = attach(bpy.data.objects.new(name, data))
    o.location = p
    o.scale = r
    data.materials.append(m)
    k.smooth(o)
    return o


seed = json.loads((k.ROOT / "config/seeds.json").read_text())["main"]
rng = Random(seed)
library = k.ROOT / "assets/gen/blender/lib/club.blend"
current = None


def attach(o):
    return k.link(o, current)


def group(name):
    global current
    current = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(current)
    return current


def place(name, p, a=0, parent=None):
    o = attach(bpy.data.objects.new(name, None))
    o.instance_type = "COLLECTION"
    o.instance_collection = bpy.data.collections[name]
    o.location = p
    o.rotation_euler.z = a
    o.parent = parent
    return o


def surface(name, m, n, h, point, wrap=False, thickness=0):
    stride = n if wrap else n + 1
    vertices = [point(i / n, j / h) for j in range(h + 1) for i in range(stride)]
    faces = []
    for j in range(h):
        for i in range(n):
            a, b = j * stride + i, j * stride + (i + 1) % stride
            faces.append((a, b, b + stride, a + stride))
    o = mesh(name, (0, 0, 0), m, vertices, faces, smooth=True)
    if thickness:
        o.modifiers.new("Backing", "SOLIDIFY").thickness = thickness
    return o


def lathe(name, p, profile, m, n=48):
    def point(u, v):
        r, z = profile[round(v * (len(profile) - 1))]
        return max(0.00005, r) * cos(tau * u), max(0.00005, r) * sin(tau * u), z

    o = surface(name, m, n, len(profile) - 1, point, True)
    o.location = p
    return o


def cord(name, path, r, m, loop=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = r
    data.bevel_resolution = 2
    data.use_fill_caps = True
    spline = data.splines.new("POLY")
    spline.points.add(len(path) - 1)
    for knot, p in zip(spline.points, path):
        knot.co = (*p, 1)
    spline.use_cyclic_u = loop
    data.materials.append(m)
    return attach(bpy.data.objects.new(name, data))


def ring(p, r, b, m):
    o = cord(
        "Beading", [(r * cos(i * tau / 72), r * sin(i * tau / 72), 0) for i in range(72)], b, m, True
    )
    o.location = p
    return o


def screw(p, m):
    x, y, z = p
    roundel("Screw", p, 0.005, 0.002, m, 0.0006)
    box("Slot", (x, y, z + 0.001), (0.008, 0.001, 0.0004), dark, a=rng.random() * pi)


def tuft(u, v):
    # Compress along the bias, with deeper wells at the intersections.
    a, b = abs(sin(pi * (u + v))), abs(sin(pi * (u - v)))
    return (a * b + 0.001) ** 0.31 - 0.62 * exp(-5 * (a * a + b * b))


def finish(role, scale, rough=0.47, metal=0, grain=(1, 1, 1), pile=0):
    m = material(role, metal, rough)
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]

    def feed(kind, output, socket):
        node = tree.nodes.new("ShaderNode" + kind)
        tree.links.new(node.outputs[output], socket)
        return node

    bump = feed("Bump", 0, bs.inputs["Normal"])
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.00055 if metal else 0.0016
    noise = feed("TexNoise", 0, bump.inputs["Height"])
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 4
    mapping = feed("VectorMath", 0, noise.inputs[0])
    mapping.operation = "MULTIPLY"
    mapping.inputs[1].default_value = grain
    feed("TexCoord", "Object", mapping.inputs[0])
    ramp = feed("ValToRGB", 0, bs.inputs["Base Color"])
    tree.links.new(noise.outputs[0], ramp.inputs[0])
    for e, f in zip(ramp.color_ramp.elements, (0.46, 1.32)):
        e.color = (*[c * f for c in k.col(role)[:3]], 1)
    bs.inputs["Sheen Weight"].default_value = pile
    return m


def walnut_veneer():
    """Continuous figure around the waterfall corners under clear lacquer."""
    m = finish("walnut", 56, 0.28, 0, (1, 28, 1))
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Coat Weight"].default_value = 0.22
    bs.inputs["Coat Roughness"].default_value = 0.205
    tree.nodes["Bump"].inputs["Distance"].default_value = 0.000095
    tree.nodes["Bump"].inputs["Strength"].default_value = 0.14
    coords = tree.nodes.new("ShaderNodeTexCoord")
    grain = tree.nodes.new("ShaderNodeVectorMath")
    grain.operation = "MULTIPLY"
    grain.inputs[1].default_value = (0.8, 5.3, 2.05)
    tree.links.new(coords.outputs["Object"], grain.inputs[0])
    curl = tree.nodes.new("ShaderNodeTexNoise")
    tree.links.new(grain.outputs[0], curl.inputs[0])
    curl.inputs["Scale"].default_value = 3.5
    curl.inputs["Detail"].default_value = 3
    curl.inputs["Distortion"].default_value = 0.29
    # Let the fine pores meander along the broad, flat-cut growth bands.
    growth = tree.nodes.new("ShaderNodeMath")
    growth.operation = "MULTIPLY"
    growth.inputs[1].default_value = 18
    tree.links.new(curl.outputs[0], growth.inputs[0])
    bands = tree.nodes.new("ShaderNodeMath")
    bands.operation = "PINGPONG"
    bands.inputs[1].default_value = 1
    tree.links.new(growth.outputs[0], bands.inputs[0])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    tree.links.new(bands.outputs[0], ramp.inputs[0])
    ramp.color_ramp.interpolation = "EASE"
    for e, gain in zip(ramp.color_ramp.elements, (0.51, 2.32)):
        e.color = (*(c * gain for c in k.col("walnut")[:3]), 1)
    pore = ramp.color_ramp.elements.new(0.29)
    pore.color = (*(c * 0.65 for c in k.col("walnut")[:3]), 1)
    blend = tree.nodes.new("ShaderNodeMixRGB")
    blend.inputs[0].default_value = 0.69
    tree.links.new(bs.inputs["Base Color"].links[0].from_socket, blend.inputs[1])
    tree.links.new(ramp.outputs[0], blend.inputs[2])
    tree.links.new(blend.outputs[0], bs.inputs["Base Color"])
    return m


def pile(role, nap):
    """Long brushed theatre pile or short, crushed upholstery velvet."""
    m = finish(role, 143, 0.69, 0, (3, 3, 1), 0.22 if nap else 0.13)
    tree = m.node_tree
    tree.nodes["Bump"].inputs["Distance"].default_value = 0.00023
    coord = tree.nodes.new("ShaderNodeTexCoord")
    scale = tree.nodes.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (4, 4, 0.92) if nap else (4.6, 4, 5)
    tree.links.new(coord.outputs["Object"], scale.inputs[0])
    brushed = tree.nodes.new("ShaderNodeTexNoise")
    brushed.inputs["Scale"].default_value = 3.7
    tree.links.new(scale.outputs[0], brushed.inputs[0])
    mix = tree.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.47
    tree.links.new(brushed.outputs[0], mix.inputs[0])
    facing = tree.nodes.new("ShaderNodeLayerWeight")
    tree.links.new(facing.outputs["Facing"], mix.inputs[2])
    ramp = tree.nodes["Color Ramp"]
    tree.links.new(mix.outputs[0], ramp.inputs[0])
    for e, factor in zip(ramp.color_ramp.elements, (0.51, 1.54 if nap else 1.34)):
        e.color = (*[c * factor for c in k.col(role)[:3]], 1)
    return m


def crystal(index=1.5, tint=(1, 1, 1), rough=0.02):
    m = material("ivory", rough=rough)
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*tint, 1)
    bs.inputs["Transmission Weight"].default_value = 1
    bs.inputs["IOR"].default_value = index
    # Transmit the pool of lamp light through the stemware on shadow paths.
    switch = tree.nodes.new("ShaderNodeMixShader")
    tree.links.new(tree.nodes.new("ShaderNodeLightPath").outputs["Is Shadow Ray"], switch.inputs[0])
    tree.links.new(bs.outputs[0], switch.inputs[1])
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs[0].default_value = (*[v * 0.95 for v in tint], 1)
    tree.links.new(clear.outputs[0], switch.inputs[2])
    tree.links.new(switch.outputs[0], tree.nodes["Material Output"].inputs["Surface"])
    return m


def pressed_linen():
    m = finish("cream", 65, 0.71, 0, (1, 1, 1), 0.08)
    weave(m, 0.00051, 0.000033)
    tree = m.node_tree
    for e, factor in zip(tree.nodes["Color Ramp"].color_ramp.elements, (0.925, 1.035)):
        e.color = (*[c * factor for c in k.col("cream")[:3]], 1)
    return m


def materials():
    global wood, brass, velvet, red, cloth, glass, chrome, dark, carpet, china, silk, shadow
    wood = finish("walnut", 6, 0.29, 0, (0.7, 17, 9))
    brass = finish("gold", 95, 0.26, 0.8, (1, 1, 5))
    velvet = pile("oxblood", False)
    red = pile("lipstick", False)
    cloth = pressed_linen()
    glass = crystal()
    chrome = k.mat_chrome("Nickel")
    dark = material("ink")
    carpet = finish("oxblood", 190, 0.86)
    china = material("ivory", rough=0.22)
    silk = material("key", glow=1.65)
    shadow = k.mat_emission("Silhouette", "shadow", 0.32)


def linen(variant=0):
    # Pin the contact patch. The free annulus falls under gravity over the bullnose.
    top = roundel("Form", (0, 0, 0.714), 0.443, 0.05, wood, 0.012)
    top.modifiers.new("Table collision", "COLLISION")
    top.collision.thickness_outer = 0.003

    def cut(u, v):
        a = tau * u
        drop = 0.258 if variant == 3 else 0.40
        r = 0.38 + v * (drop + 0.004 * sin((5 + variant) * a))
        return (
            r * cos(a),
            r * sin(a),
            0.747 + 0.006 * v * sin((15 + variant * 2) * a + cos(a * 7) + variant),
        )

    sheet = surface("Damask", cloth, 160, 20, cut, True)
    pin = sheet.vertex_groups.new(name="Pressed")
    pin.add(list(range(320)), 1, "REPLACE")
    sim = sheet.modifiers.new("Gravity", "CLOTH")
    sim.settings.vertex_group_mass = pin.name
    sim.settings.quality = 6
    sim.settings.bending_stiffness = 0.22
    sim.collision_settings.distance_min = 0.002
    colliders = []
    if variant == 3:
        # Padded collision envelopes fitted to the seated thighs in table space.
        for y in (-0.29, -0.006):
            thigh = ball("Thigh collider", (0.489, y, 0.566), (0.26, 0.115, 0.121), cloth)
            thigh.rotation_euler.y = -0.218
            thigh.modifiers.new("Leg", "COLLISION")
            colliders.append(thigh)
        sim.collision_settings.use_self_collision = True
        sim.collision_settings.self_distance_min = 0.003
    scene = bpy.context.scene
    for frame in range(1, 69):
        scene.frame_set(frame)
    baked = bpy.data.meshes.new_from_object(sheet.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    sheet.modifiers.clear()
    sheet.data = baked
    bpy.data.objects.remove(top, do_unlink=True)
    for leg in colliders:
        bpy.data.objects.remove(leg, do_unlink=True)
    for v in baked.vertices:
        x, y, z = v.co
        if v.index < 480:
            v.co.z = 0.747
        elif z < 0.7 and variant != 3:
            # Pull in the flare below the rim to clear chair arms.
            v.co.xy = v.co.xy * (1 - 0.81 * (0.7 - z))
    # Press the quarters with a soft 1.1 mm ridge.
    # The circular top needs interior vertices for those creases.
    # The last four rings form a doubled, rolled edge in the subdivided surface.
    sheet.vertex_groups.new(name="Hem").add(list(range(3200, 3360)), 1, "REPLACE")
    sheet.modifiers.new("Relax", "SUBSURF").levels = 1
    sheet.modifiers.new("Linen edge", "SOLIDIFY").thickness = 0.0015
    bm = bmesh.new()
    bm.from_mesh(baked)
    bm.verts.ensure_lookup_table()
    rim = [bm.verts[i] for i in range(3200, 3360)]
    inner = [bm.verts[i] for i in range(160)]
    for step in range(1, 18):
        row = [
            bm.verts.new(
                (
                    0.38 * (1 - step / 18) * cos(tau * i / 160),
                    0.38 * (1 - step / 18) * sin(tau * i / 160),
                    0.747,
                )
            )
            for i in range(160)
        ]
        for i in range(160):
            bm.faces.new((row[i - 1], row[i], inner[i], inner[i - 1]))
        inner = row
    bm.faces.new(list(reversed(inner)))
    for offset in ((-0.001, -0.002), (-0.003, -0.002), (-0.004, 0.001), (-0.004, 0.007)):
        row = []
        for i, p in enumerate(rim):
            point = baked.vertices[3200 + i].co.copy()
            point.xy = point.xy * (1 + offset[0] / point.xy.length)
            point.z += offset[1]
            row.append(bm.verts.new(point))
        for i in range(160):
            bm.faces.new((rim[i - 1], rim[i], row[i], row[i - 1]))
        rim = row
    bm.to_mesh(baked)
    bm.free()
    bpy.context.view_layer.update()
    relaxed = bpy.data.meshes.new_from_object(
        sheet.evaluated_get(bpy.context.evaluated_depsgraph_get())
    )
    sheet.modifiers.clear()
    sheet.data = relaxed
    for v in relaxed.vertices:
        x, y, z = v.co
        if z > 0.72:
            v.co.z += 0.0011 * sum(exp(-((d / 0.0032) ** 2)) for d in (x, y))
    relaxed.update()
    print("Hem range", min(v.co.z for v in baked.vertices), max(v.co.z for v in baked.vertices))


def rope(name, path, radius):
    """Three lays following a polyline in the vertical plane."""
    from math import ceil

    for strand in range(3):
        points = []
        distance = 0
        for p, q in zip(path, path[1:]):
            step = Vector(q) - Vector(p)
            n = max(1, ceil(step.length / (radius * 0.52)))
            normal = step.cross(Vector((0, -1, 0))).normalized()
            for i in range(n):
                a = tau * ((distance + step.length * i / n) / (radius * 5.2) + strand / 3)
                points.append(
                    Vector(p) + step * i / n + 0.5 * radius * (normal * sin(a) + Vector((0, cos(a), 0)))
                )
            distance += step.length
        cord(name, points, radius * 0.57, brass)


def tassel(x, y, z, lean=0):
    first = len(current.objects)
    lathe(
        "Tassel head",
        (x, y, z),
        [
            (0.013, 0),
            (0.015, -0.022),
            (0.025, -0.031),
            (0.032, -0.052),
            (0.031, -0.065),
            (0.017, -0.081),
            (0.018, -0.094),
            (0.033, -0.103),
            (0.034, -0.111),
            (0.02, -0.117),
        ],
        brass,
    )
    for height, r in ((0.02, 0.016), (0.056, 0.033), (0.091, 0.021), (0.108, 0.034)):
        ring((x, y, z - height), r, 0.0026, brass)
    for i in range(66):
        a = i * 2.4
        r = 0.015 + 0.013 * (i % 3)
        cord(
            "Silk floss",
            [
                (
                    x + (r * (0.56 + 0.55 * t) + 0.002 * sin(t * 8 + a)) * cos(a),
                    y + r * (0.55 + 0.58 * t) * sin(a),
                    z - 0.107 - (0.153 + 0.004 * sin(i)) * t,
                )
                for t in [j / 9 for j in range(10)]
            ],
            0.0024,
            brass,
        )

    if lean:
        from mathutils import Matrix

        pivot = Matrix.Translation((x, y, z))
        tilt = pivot @ Matrix.Rotation(lean, 4, "Y") @ pivot.inverted()
        bpy.context.view_layer.update()
        for part in list(current.objects)[first:]:
            part.matrix_world = tilt @ part.matrix_world


def fringe(path, length):
    """Four twisted bullion drops per linked repeat along the hem."""
    from math import ceil

    path = list(map(Vector, path))
    cord("Heading tape", path, 0.009, brass)
    rope("Braid", [p + Vector((0, -0.008, 0)) for p in path], 0.007)
    strands = 1 if length < 0.1 else 4
    name = "Swag drop" if strands == 1 else "Bullion"
    if name not in bpy.data.meshes:
        verts = []
        faces = []
        for j in range(strands):
            for strand in (-1, 1):
                for step in range(21):
                    angle = step * 0.91 + j
                    t = step / 20
                    for side in range(5):
                        i = len(verts)
                        a = tau * side / 5
                        verts.append(
                            (
                                (j - (strands - 1) / 2) * 0.007
                                + 0.00155 * (cos(a) + strand * cos(angle)),
                                0.00155 * (sin(a) + strand * sin(angle)) - 0.004 * t * t,
                                -t * (0.101 + 0.001 * sin(j)),
                            )
                        )
                        if step:
                            b = i + 1 if side < 4 else i - 4
                            faces.append((i - 5, i, b, b - 5))
        repeat = mesh(name, (0, 0, 0), brass, verts, faces, smooth=True)
        current.objects.unlink(repeat)
    for p, q in zip(path, path[1:]):
        delta = q - p
        count = max(1, ceil(delta.xy.length / (0.0085 * strands)))
        for j in range(count):
            o = attach(bpy.data.objects.new("Fringe", bpy.data.meshes[name]))
            o.location = p + delta * ((j + 0.5) / count)
            o.rotation_euler = delta.to_track_quat("X", "Z").to_euler()
            o.rotation_euler.y = 0
            o.scale = (delta.xy.length / (0.007 * strands * count), 1, length / 0.101)


def weave(m, pitch, depth):
    """Two crossed threads measured in object space, with the warp on the bias."""
    tree = m.node_tree

    def node(kind):
        return tree.nodes.new("ShaderNode" + kind)

    point = node("TexCoord").outputs["Object"]
    product = node("Math")
    product.operation = "MULTIPLY"
    for i in range(2):
        dot = node("VectorMath")
        dot.operation = "DOT_PRODUCT"
        tree.links.new(point, dot.inputs[0])
        dot.inputs[1].default_value = Vector((1, 0.65, 1 if i else -1)).normalized() * tau / pitch
        yarn = node("Math")
        yarn.operation = "SINE"
        tree.links.new(dot.outputs[1], yarn.inputs[0])
        tree.links.new(yarn.outputs[0], product.inputs[i])
    bump = tree.nodes["Bump"]
    tree.links.new(product.outputs[0], bump.inputs["Height"])
    bump.inputs["Distance"].default_value = depth


class Shader:
    def __init__(self, m):
        self.tree = m.node_tree

    def node(self, kind, **props):
        n = self.tree.nodes.new("ShaderNode" + kind)
        for key, value in props.items():
            setattr(n, key, value)
        return n

    def set(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, op, *args):
        n = self.node("Math", operation=op)
        for i, v in enumerate(args):
            self.set(n.inputs[i], v)
        return n.outputs[0]

    def distance(self, point, center):
        n = self.node("VectorMath", operation="DISTANCE")
        self.set(n.inputs[0], point)
        self.set(n.inputs[1], center)
        return n.outputs["Value"]

    def fade(self, radius):
        return self.math("POWER", self.math("MAXIMUM", 0, self.math("SUBTRACT", 1, radius)), 2)


def rounded_path(points, cut, closed=False, steps=12):
    """Trim polyline corners and form a tangent quadratic elbow between the cuts."""
    points = list(map(Vector, points))
    result = []
    for i, p in enumerate(points):
        if not closed and i in (0, len(points) - 1):
            result.append(p)
            continue
        a, b = points[i - 1] - p, points[(i + 1) % len(points)] - p
        r = min(cut, 0.48 * a.length, 0.48 * b.length)
        for j in range(steps + 1):
            t = j / steps
            result.append(p + r * ((1 - t) ** 2 * a.normalized() + t * t * b.normalized()))
    return result


def face_frame(x, y, z, w, h, section, mat, depth=None, bevel=None):
    """Frame facing local -Y, sizes measured to centre of section."""
    d = depth or section
    b = min(section, d) * 0.19 if bevel is None else bevel
    for s in (-1, 1):
        box("Stile", (x + s * w / 2, y, z), (section, d, h + section), mat, b)
        box("Rail", (x, y, z + s * h / 2), (w - section, d, section), mat, b)


def repeat_mesh(master, loc, angle=0):
    obj = attach(bpy.data.objects.new(master.name.split(".")[0], master.data))
    obj.location = loc
    obj.rotation_euler.z = angle
    return obj


class Masonry:
    """Batch independent blocks sharing a finish before rounding their edges."""

    def __init__(self):
        self.blocks = {}

    def add(self, centre, dims, mat):
        verts, faces = self.blocks.setdefault(mat, ([], []))
        x, y, z = centre
        w, d, h = (v / 2 for v in dims)
        n = len(verts)
        verts.extend(
            (x + i * w, y + j * d, z + s * h)
            for s in (-1, 1)
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        )
        for quad in (
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ):
            faces.append(tuple(n + i for i in quad))

    def build(self, name, bevel=0, segments=2):
        for mat, (vertices, faces) in self.blocks.items():
            o = mesh(name, (0, 0, 0), mat, vertices, faces, bevel)
            if bevel:
                o.modifiers[0].segments = segments
