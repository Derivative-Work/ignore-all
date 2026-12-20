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


def materials():
    global wood, brass, velvet, red, cloth, glass, chrome, dark, carpet, china, silk, shadow
    wood = finish("walnut", 6, 0.29, 0, (0.7, 17, 9))
    brass = finish("gold", 95, 0.26, 0.8, (1, 1, 5))
    velvet = finish("oxblood", 160, 0.7, 0, (4, 3, 1), 0.19)
    red = finish("lipstick", 130, 0.66, 0, (4, 3, 1), 0.15)
    cloth = finish("cream", 460, 0.77, 0, (1, 2, 1), 0.14)
    glass = material("ivory", rough=0.072)
    glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.95
    chrome = k.mat_chrome("Nickel")
    dark = material("ink")
    carpet = finish("oxblood", 190, 0.86)
    china = material("ivory", rough=0.22)
    silk = material("key", glow=1.65)
    shadow = k.mat_emission("Silhouette", "shadow", 0.32)


def linen():
    # Pin the contact patch. The free annulus falls under gravity over the bullnose.
    top = roundel("Form", (0, 0, 0.714), 0.443, 0.05, wood, 0.012)
    top.modifiers.new("Table collision", "COLLISION")
    top.collision.thickness_outer = 0.003

    def cut(u, v):
        a = tau * u
        r = 0.38 + v * (0.418 + 0.018 * sin(5 * a) + 0.01 * cos(3 * a))
        return r * cos(a), r * sin(a), 0.747 + 0.004 * v * sin(17 * a + cos(a * 7))

    sheet = surface("Damask", cloth, 160, 20, cut, True)
    pin = sheet.vertex_groups.new(name="Pressed")
    pin.add(list(range(320)), 1, "REPLACE")
    sim = sheet.modifiers.new("Gravity", "CLOTH")
    sim.settings.vertex_group_mass = pin.name
    sim.settings.quality = 6
    sim.settings.bending_stiffness = 0.22
    sim.collision_settings.distance_min = 0.002
    scene = bpy.context.scene
    for frame in range(1, 39):
        scene.frame_set(frame)
    baked = bpy.data.meshes.new_from_object(sheet.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    sheet.modifiers.clear()
    sheet.data = baked
    bpy.data.objects.remove(top, do_unlink=True)
    for v in baked.vertices:
        x, y, z = v.co
        if v.index < 480:
            v.co.z = 0.747
        elif z < 0.7:
            # Pull in the flare below the rim to clear chair arms.
            v.co.xy = v.co.xy * (1 - 0.51 * (0.7 - z))
    sheet.modifiers.new("Relax", "SUBSURF").render_levels = 2
    sheet.modifiers.new("Linen edge", "SOLIDIFY").thickness = 0.0015
    bm = bmesh.new()
    bm.from_mesh(baked)
    bm.verts.ensure_lookup_table()
    bm.faces.new([bm.verts[i] for i in reversed(range(160))])
    bm.to_mesh(baked)
    bm.free()
    print("Hem range", min(v.co.z for v in baked.vertices), max(v.co.z for v in baked.vertices))


def fringe(path, length):
    """A linked eight-cord bullion repeat, aligned to the local hem tangent."""
    from math import atan2

    cord("Braid", path, 0.013, brass)
    if "Bullion" not in bpy.data.meshes:
        verts = []
        faces = []
        for j in range(8):
            for step in range(7):
                for side in range(6):
                    i = len(verts)
                    a = tau * side / 6
                    verts.append(
                        (
                            (j - 3.5) * 0.005 + 0.0022 * cos(a) + 0.001 * sin(step + j),
                            0.0022 * sin(a) + 0.0008 * cos(step + j),
                            -step * 0.014,
                        )
                    )
                    if step:
                        b = i + 1 if side < 5 else i - 5
                        faces.append((i - 6, i, b, b - 6))
        repeat = mesh("Bullion", (0, 0, 0), brass, verts, faces, smooth=True)
        current.objects.unlink(repeat)
    for p, q in zip(path, path[1:]):
        delta = Vector(q) - Vector(p)
        count = max(1, round(delta.length / 0.04))
        for j in range(count):
            o = attach(bpy.data.objects.new("Fringe", bpy.data.meshes["Bullion"]))
            o.location = Vector(p) + delta * ((j + 0.5) / count)
            o.rotation_euler.z = atan2(delta.y, delta.x)
            o.scale = (delta.length / (0.04 * count), 1, length / 0.084 * rng.uniform(0.91, 1.04))
