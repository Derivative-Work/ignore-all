"""The Glass Room, owner's exit. World metres. Audience faces +Y."""

from math import sin, cos, pi, sqrt, atan2
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
import gr_kit as g
import sr_kit as k
from figlib import P
from gr_kit import place, box
from gr_club_inserts import booth_place, booth_table, seat, VIP, VOLUNTEER, O, DINING, stock, stalls, coffee_mark
import gr_club_probe as stage
import glass_room as club
import gr_seated_hands as seated

PUSH, RISE, TAKE, LIFT, GRIP = 4, 6, 7, 15, 17
CHAIR_STOP, PIVOT, UP, SHOUT, ALL = 24, 25, 30, 40, 47
PREVIOUS, INSTRUCTIONS = 95, 129
SIDES = ((1, "Left"), (-1, "Right"))
Z = V((0, 0, 1))
FORWARD = V((0, -1, 0))


def yaw(angle):
    return Matrix.Rotation(angle, 3, "Z")


def pitch(angle):
    return Matrix.Rotation(angle, 3, "X")


def frame(rot, point):
    m = rot.to_4x4()
    m.translation = point
    return m


def aimed(rot, d):
    return rot.col[1].rotation_difference(d.normalized()).to_matrix() @ rot


def hinge(a, b, span, pole):
    """Knee or elbow, using two measured bone lengths as in ep/gait.py."""
    axis = span.normalized()
    d = max(abs(a - b) + 0.0001, min(span.length, a + b - 0.00003))
    x = (a * a - b * b + d * d) / (2 * d)
    tangent = (pole - axis * pole.dot(axis)).normalized()
    return x * axis + sqrt(max(0, a * a - x * x)) * tangent


class Owner:
    def __init__(self):
        with bpy.data.libraries.load(str(g.library)) as (_, data):
            data.collections = ["Owner reverse"]
        collection = data.collections[0]
        bpy.context.scene.collection.children.link(collection)
        bpy.context.view_layer.update()
        rig = next(o for o in collection.all_objects if o.type == "ARMATURE")
        self.rig = rig
        self.bones = {p.name[len(P) :]: p for p in rig.pose.bones}
        self.rest = {n: p.bone.matrix_local.copy() for n, p in self.bones.items()}
        self.seated = {n: rig.matrix_world @ p.matrix for n, p in self.bones.items()}
        self.base = {n: p.matrix_basis.copy() for n, p in self.bones.items()}
        self.suit = next(o for o in collection.all_objects if "elegantsuit" in o.name)
        self.suit.hide_render = True
        self.shoes = next(o for o in collection.all_objects if "shoes" in o.name)
        for ob in collection.objects:
            if ob.name.startswith(("Collar fall", "Felled edge")):
                self.mount(ob, "Spine2")
            elif ob.name.startswith(("Beading", "Waxed lace")):
                ob.hide_render = True
            elif ob.name.startswith("Sock"):
                ob.hide_render = True
            elif ob.type != "CURVES":
                ob.hide_render = True
        self.fit_shoes()
        rig.matrix_world = Matrix.Identity(4)
        for p in self.bones.values():
            p.rotation_mode = "QUATERNION"
        self.pose = {}

    def fit_shoes(self):
        """Rigid soles. Keep both toe boxes independent of the trouser weights."""
        import bmesh
        from mathutils.bvhtree import BVHTree

        self.shoes.hide_render = True
        self.pair = {}
        for side, name in SIDES:
            shoe = g.attach(bpy.data.objects.new("Oxford", self.shoes.data.copy()))
            bm = bmesh.new()
            bm.from_mesh(shoe.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x * side < 0], context="VERTS")
            bm.to_mesh(shoe.data)
            bm.free()
            # The original high gaiter was weighted to the shin. Narrow it
            # inside the trouser leg now the foot has its own transform.
            ankle = self.rest[name + "Foot"].translation
            for v in shoe.data.vertices:
                if v.co.z > 0.09:
                    length = v.co.z - 0.09
                    fall = min(1, length / 0.043)
                    v.co.x += (ankle.x - v.co.x) * 0.62 * fall
                    v.co.y += (ankle.y - v.co.y) * 0.62 * fall
                    v.co.z = 0.09 + 0.27 * length
            self.pair[name] = shoe
            ankle = self.rest[name + "Foot"].translation
            g.rod(ankle - Z * 0.008, ankle + Z * 0.052, 0.021, g.dark, "Hose", top=0.019).parent = shoe
            tree = BVHTree.FromPolygons(
                [v.co for v in shoe.data.vertices], [p.vertices[:] for p in shoe.data.polygons]
            )
            foot = self.rest[name + "Foot"].translation
            for i in range(5):
                for slope in (-1, 1):
                    path = []
                    for j in range(-8, 9):
                        p = foot + V((0.021 * j / 8, -0.033 - 0.012 * i + slope * 0.006 * j / 8, 0.17))
                        hit, n, _, _ = tree.ray_cast(p, -Z)
                        if hit is not None:
                            path.append(hit + n * 0.001)
                    if len(path) == 17:
                        g.cord("Lace", path, 0.0015, g.dark).parent = shoe
                        for p in path[::16]:
                            g.ring(p, 0.003, 0.0007, g.dark).parent = shoe
        # Sole lows measured on the library shoe, relative to its ankle joint.
        self.ankle_height = self.rest["LeftFoot"].translation.z - min(
            v.co.z for v in self.pair["Left"].data.vertices
        )

        self.sole = [
            v.co - self.rest["LeftFoot"].translation
            for v in self.pair["Left"].data.vertices
            if v.co.z < 0.044
        ]

    def mount(self, o, bone):
        o.parent = self.rig
        o.parent_type = "BONE"
        o.parent_bone = P + bone
        o.matrix_parent_inverse = (
            self.seated[bone] @ Matrix.Translation((0, self.bones[bone].length, 0))
        ).inverted()

    def neutral(self, n):
        parent = self.bones[n].parent
        if not parent:
            return self.rest[n]
        pn = parent.name[len(P) :]
        return self.pose[pn] @ self.rest[pn].inverted() @ self.rest[n]

    def orient(self, n, rot):
        self.pose[n] = frame(rot, self.neutral(n).translation)

    def head(self, n):
        return self.neutral(n).translation

    def solve(self, name, second, goal, pole, rotation):
        a, b = self.bones[name].length, self.bones[second].length
        span = goal - self.head(name)
        upper = hinge(a, b, span, pole)
        self.orient(name, aimed(rotation @ self.rest[name].to_3x3(), upper))
        self.orient(second, aimed(rotation @ self.rest[second].to_3x3(), span - upper))

    def apply(self):
        for name, p in self.bones.items():
            p.matrix_basis = (
                self.neutral(name).inverted() @ self.pose[name]
                if name in self.pose
                else self.base[name]
            )
        for side, shoe in self.pair.items():
            name = side + "Foot"
            shoe.matrix_world = self.pose[name] @ self.rest[name].inverted()
        self.rig.update_tag()

    def torso(self, pos, angle, lean, look, body_turn=0, bank=0):
        self.pose = {}
        self.root = pos
        self.hips = yaw(angle)
        self.chest = yaw(angle + body_turn) @ Matrix.Rotation(bank, 3, "Y") @ pitch(lean)
        self.pose["Hips"] = frame(self.hips @ self.rest["Hips"].to_3x3(), pos)
        for n, share in (("Spine", 0.76), ("Spine1", 0.96), ("Spine2", 1), ("Neck", 1), ("Head", 1)):
            q = self.hips.to_quaternion().slerp(self.chest.to_quaternion(), share)
            rot = q.to_matrix()
            if n in ("Neck", "Head"):
                rot = yaw(look) @ pitch(0.12 + 0.36 * lean)
            self.orient(n, rot @ self.rest[n].to_3x3())
        for s, side in SIDES:
            n = side + "Shoulder"
            self.pose[n] = self.neutral(n)

    def legs(self, feet, f):
        # Limit the pelvis height geometrically at double support.
        limit = 0
        for s, side in SIDES:
            joint = self.head(side + "UpLeg")
            ankle = feet[side][0]
            reach = self.bones[side + "UpLeg"].length + self.bones[side + "Leg"].length - 0.002
            limit = max(
                limit, joint.z - ankle.z - sqrt(max(0, reach**2 - (ankle - joint).xy.length_squared))
            )
        if limit > 0:
            self.root -= Z * limit
            for m in self.pose.values():
                m.translation -= Z * limit
        for s, side in SIDES:
            ankle, rot = feet[side]
            pole = (self.hips @ V((0.12 * s, -1, 0)) + rot @ FORWARD).normalized()
            if s < 0:
                # Lead the pivot with the knee to clear the edge of the table.
                pole = yaw(0.46 * sin(pi * ease(f, 18, 33))) @ pole
            self.solve(side + "UpLeg", side + "Leg", ankle, pole, self.hips)
            self.orient(side + "Foot", rot @ self.rest[side + "Foot"].to_3x3())

    def arms(self, f):
        # Palm on the cloth. The near hand takes the rim from the side.
        press = ease(f, PUSH, 10)
        take = ease(f, TAKE, GRIP)
        lift = ease(f, LIFT, UP)
        release = ease(f, GRIP, UP + 4)
        turn = yaw(-1.54).to_quaternion().slerp(self.chest.to_quaternion(), lift).to_matrix()
        turn = yaw(turn.to_euler().z + .79 * ease(f, 21, 35))
        travel = self.root + self.chest @ V(
            (-.354 + .249 * ease(f, 20, 34), -.354 + .012 * self.beat, .119)
        )
        travel.z = self.root.z + 0.124
        drink = CUP.lerp(travel, lift)
        drink.x += 0.18 * ease(f, TAKE, LIFT) * (1 - lift) + 0.062 * sin(pi * lift)
        edge = 0.028 * ease(f, TAKE, 10) * (1 - ease(f, 12, 19))
        drink.x += edge
        drink.z += 0.064 * sin(pi * lift)
        self.cup = drink
        self.cup_yaw = turn.to_euler().z + 1.54
        for s, side in SIDES:
            hand = side + "Hand"
            arm = side + "Arm"
            fore = side + "ForeArm"
            shoulder = self.head(arm)
            if s > 0:
                wrist = V((-1.059, 1.113, 0.825 - 0.0055 * press))
                loose = (
                    self.chest @ V((0.087, -0.102 - 0.168 * self.beat, -0.421 + 0.058 * self.beat))
                    + shoulder
                )
                wrist = wrist.lerp(loose, release)
                wrist.x += 0.132 * sin(pi * release)
                wrist.z += 0.085 * sin(pi * release)
                # Stay over the cloth, then rotate the relaxed hand inward.
                first = yaw(-1.54) @ self.seated[hand].to_3x3()
                last = aimed(
                    self.chest @ self.rest[hand].to_3x3(),
                    self.chest @ V((0.075, -0.31 - 0.37 * self.beat, -1)),
                )
                handrot = first.to_quaternion().slerp(last.to_quaternion(), release).to_matrix()
            else:
                start = V((-0.99 + edge, 1.769, 0.8228))
                grip = drink + turn @ V((-0.00884, 0.16517, 0.00635))
                wrist = start.lerp(grip, take)
                wrist += V((0.038, 0.072, 0.030)) * sin(pi * take)
                # Fingertip corrections fitted to the outer lip as the wrist
                # rolls under the saucer. The table is still supporting it.
                if TAKE < f < GRIP:
                    wrist += V(RIM_CONTACT[f - TAKE - 1]) * 0.001
                handrot = (
                    turn
                    @ pitch(0.349 * take)
                    @ Matrix.Rotation(-3.154 * take, 3, "Y")
                    @ self.seated[hand].to_3x3()
                )
            pole = self.chest @ V((s * 0.53, 0.45, -1))
            self.solve(arm, fore, wrist, pole, self.chest)
            self.orient(hand, handrot)
            if s < 0:
                thumb = hand + "Thumb1"
                natural = self.neutral(thumb) @ self.base[thumb]
                self.pose[thumb] = frame(
                    turn
                    @ pitch(-0.165 * take)
                    @ yaw(0.493 * take)
                    @ turn.inverted()
                    @ natural.to_3x3(),
                    natural.translation,
                )
            error = (self.pose[hand].translation - wrist).length
            if error > 0.005:
                print("Wrist", f, side, round(error, 4))

    def foot(self, side, f):
        """Absolute footfalls. Pivot about the toe for push-off, then clear the boards."""
        events = FOOTFALLS[side]
        height = self.ankle_height
        point = V((*events[0][2:4], height))
        angle = events[0][-1]
        roll = 0
        for start, end, x, y, heading in events[1:]:
            if f < start - 3:
                break
            goal = V((x, y, height))
            if f >= end:
                angle = heading
                point = goal
                continue
            u = max(0, (f - start) / (end - start))
            t = ease(u, 0, 1)
            angle += (heading - angle) * t
            point = point.lerp(goal, t)
            swing = sin(pi * u)
            point.z += 0.049 * swing**2
            point.x += 0.025 * swing * (1 if side == "Left" else -1)
            if start == PIVOT:
                # Draw the trailing foot in under the hips during the turn.
                point.x += 0.045 * swing**2
            roll = 0.55 * ease(f, start - 3, start + 0.85) * (1 - ease(u, 0.2, 0.78)) - 0.16 * sin(
                pi * ease(u, 0.63, 1)
            )
            # Distance from ankle to toe contact patch, in the last's coordinates.
            pivot = V((0, -0.151 if roll > 0 else 0.048, -height))
            point += yaw(angle) @ (pivot - pitch(roll) @ pivot)
            # Roll around the actual tangent of the toe cap, keeping contact
            # until lift and allowing the shoe's sprung tip to clear the boards.
            floor = min(p.y * sin(roll) + p.z * cos(roll) for p in self.sole)
            point.z = 0.049 * swing**2 - floor
            break
        point.z += 0.006 * (1 - ease(point.y, 0.464, 0.555))
        return point, yaw(angle) @ pitch(roll)

    def move(self, f):
        self.beat = cos((f - 39) * pi / 12) * ease(f, 27, 46)
        sway = sin((f - 28) * pi / 12) * ease(f, 26, 42)
        lead = self.beat
        lean = 0.53 * ease(f, 2, 15) - 0.462 * ease(f, 17, UP + 2) + 0.019 * sway**2
        track = route(f)
        pos = V(
            (
                track.x + 0.026 * sway,
                track.y - 0.036 * ease(f, 36, 51),
                # Settle into the first plant out of the pivot before the full stride.
                0.67
                + 0.278 * ease(f, RISE + 3, UP)
                - 0.044 * self.beat**2
                - 0.006 * sin(pi * ease(f, 34, 44)) ** 2,
            )
        )
        angle = (
            -1.54 * (1 - ease(f, 16, 36))
            + 0.26 * ease(f, 26, 38) * (1 - ease(f, 39, 57))
            + 0.098 * lead
        )
        self.torso(
            pos, angle, lean, -1.014 * (1 - ease(f, 8, 35)) - 0.027 * lead, -0.178 * lead, -0.044 * sway
        )
        feet = {name: self.foot(name, f) for s, name in SIDES}
        self.legs(feet, f)
        self.arms(f)
        self.apply()
        # Keep the saucer level. Relax the four pads under its lip, and
        # let the empty hand curl as its weight comes off the cloth.
        take=ease(f,TAKE,GRIP)
        release=ease(f,GRIP,UP+4)
        seated.fingers(self.bones,'Left','low',.4*self.beat,.42*sin(.21*f),1-release)
        seated.fingers(self.bones,'Right','saucer',0,.13*sin(.18*f),1-take)
        self.bones['RightHandThumb1'].matrix_basis=self.neutral('RightHandThumb1').inverted()@self.pose['RightHandThumb1']


# Frame of toe-off, next plant, x, y and yaw. Step away from the chair
# with the left foot, then gather into the central aisle with the right.
FOOTFALLS = {
    "Left": (
        (0, 0, -1.018, 1.225, -1.314),
        (17, 25, -.621, 1.127, -.082),
        (41, 51, -.215, .35, 0.201),
        (65, 75, -.063, -.806, 0.133),
    ),
    "Right": (
        (0, 0, -0.892, 1.418, -1.496),
        (PIVOT, 39, -.607, .926, .135),
        (53, 63, -.306, -.223, -0.046),
        (77, 87, -.197, -1.422, -0.077),
    ),
}


def route(f):
    """Cubic pelvis path. End tangents at the walk knots are metres/frame."""
    keys = (
        (1, -0.748, 1.32, 0, 0),
        (4, -0.748, 1.32, 0, 0),
        (11, -0.592, 1.32, 0, 0),
        (21, -0.649, 1.292, 0, -0.01),
        (28, -.679, 1.206, .006, -.014),
        (39, -.555, 1.052, .019, -.024),
        (51, -.339, .63, .011, -.0485),
        (63, -.248, .068, 0.006, -0.0488),
        (75, -.171, -.517, 0.003, -0.05),
        (87, -.118, -1.116, 0.004, -0.05),
    )
    for a, b in zip(keys, keys[1:]):
        if a[0] <= f <= b[0]:
            span = b[0] - a[0]
            u = (f - a[0]) / span
            pos = V(a[1:3]).lerp(V(b[1:3]), ease(u, 0, 1))
            return pos + span * u * (1 - u) * ((1 - u) * V(a[3:]) - u * V(b[3:]))
    raise ValueError(f)


# World XYZ corrections in millimetres for frames between first touch and grip.
RIM_CONTACT = (
    (4, -10, -2),
    (11, -15, -3),
    (12, -25, -14),
    (10, -26, -14),
    (6, -15, -16),
    (1, -3, -20),
    (0, 14, -18),
    (-1, 7, -17),
    (0, 0, -7),
)
CUP = V(VIP) + V((0.257, 0.158, 0.747))
CHAIR_START = V((-0.69, 1.32, 0))
CHAIR_END = V((-0.194, 1.463, 0))
CHAIR_ANGLE = 1.014
ease = stage.ease


def table():
    global chair, dishes, linen_skirt, linen_rest
    stock(DINING + " Deck Stool VIP TV Bar")
    chair = place("Chair", CHAIR_START, 1.32)
    place("TV", VIP, -0.52)
    place("Chair", VOLUNTEER, -0.79)
    # Take the entire service from the club collection, including the spoon.
    dishes = k.empty("Cup and saucer", CUP)
    setting = bpy.data.collections["VIP"]
    for part in list(setting.objects):
        if part.instance_collection:
            setting.objects.unlink(part)
        elif part.location.z > 0.74 and part.location.x > 0:
            setting.objects.unlink(part)
            g.attach(part)
            part.parent = dishes
            part.location -= CUP - V(VIP)
    # Keep the stain local to this table.
    linen = next(iter(bpy.data.collections["Linen"].objects))
    clean = linen.active_material
    coffee_mark()
    marked = linen.copy()
    marked.data = linen.data.copy()
    linen.active_material = clean
    g.attach(marked)
    marked.location = VIP
    linen_skirt = marked.data
    linen_rest = field(linen_skirt.vertices, "co")
    place("VIP", VIP)


def build(view):
    global owner, tailor, probe, guests
    guests = audience()
    owner = Owner()
    tailor = Tailoring(owner)
    table()
    house()
    probe = stage.player()
    probe.rotation_euler = (-0.124, 0, -2.63)
    stage.spot()


def animate(view, f, led, sing):
    club.tv.tune("32", f)
    probe["led"], probe["sing"] = led, sing
    probe.update_tag()
    for guest in guests:
        guest.shout(f)
    owner.move(f)
    tailor.drape(owner, f)
    dishes.location = owner.cup
    dishes.rotation_euler.z = owner.cup_yaw
    release_linen(owner, f)
    slide = chair_travel(f)
    chair.location = CHAIR_START.lerp(CHAIR_END, slide)
    chair.rotation_euler.z = 1.32 + (CHAIR_ANGLE - 1.32) * slide
    if view == "32":
        return k.camera(view, (0.748, 4.58, 1.755), (0.457, 3.27, 1.431), 33, 10, 1.55)
    if view == "e_table":
        return k.camera(view, (0.43, 2.93, 2.115), (-0.746, 1.505, 0.699), 35, 8)
    if view == "e_walk":
        return k.camera(view, (0.924, 2.393, 1.108), owner.root - Z * 0.061, 32, 6)

    if view == "e_jacket":
        return k.camera(view, owner.root + V((-0.37, 1.71, 0.57)), owner.root + Z * 0.218, 42)
    if view == "e_rise":
        return k.camera(view, (0.526, 2.595, 1.803), (-0.839, 1.37, 1.024), 35)
    raise ValueError(view)


def field(vertices, name):
    out = np.empty(len(vertices) * 3, np.float32)
    vertices.foreach_get(name, out)
    return out.reshape((-1, 3))


def bell(d):
    return np.exp(-d * d)


def fold(d, w):
    # Two flanks of a pressed fold. Make the lip softer than the trough.
    return 0.76 * bell((d / w - 1.24) * 0.88) - bell(d / w)


def ramp(d):
    t = np.clip(d, 0, 1)
    return t * t * (3 - 2 * t)


def mark_coat(suit):
    """Tag the connected jacket, so the trousers under the skirt deform independently."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(suit.data)
    coat = bm.verts.layers.float.new("Coat")
    stack = [max(bm.verts, key=lambda v: v.co.z)]
    while stack:
        v = stack.pop()
        if v[coat]:
            continue
        v[coat] = 1
        stack.extend(e.other_vert(v) for e in v.link_edges)
    bm.to_mesh(suit.data)
    bm.free()


class Tailoring:
    """Press the cloth in pattern space, then fit it over the posed figure.
    All weights use the original mesh, even for changes of shot or frame order.
    """

    def __init__(self, owner):
        suit = owner.suit
        mark_coat(suit)
        skin = next(m for m in suit.modifiers if m.type == "ARMATURE")
        skin.show_viewport = False
        mesh = bpy.data.meshes.new_from_object(
            suit.evaluated_get(bpy.context.evaluated_depsgraph_get())
        )
        skin.show_viewport = True
        self.mesh = mesh
        coat = g.attach(bpy.data.objects.new("Travelling worsted", mesh))
        coat.modifiers.new("Facings", "SOLIDIFY").thickness = 0.0014
        self.rest = field(mesh.vertices, "co")
        self.coat = np.empty(len(mesh.vertices), np.float32)
        mesh.attributes["Coat"].data.foreach_get("value", self.coat)
        self.seams = []
        self.cut_seams()
        self.cut_folds(owner)

    def cut_seams(self):
        # Locate stitches on triangles once. Barycentric coordinates keep the
        # seam on the cloth even where an underarm folds back over itself.
        from mathutils.bvhtree import BVHTree
        from mathutils.geometry import barycentric_transform

        mesh = self.mesh
        mesh.calc_loop_triangles()
        tri = np.empty(3 * len(mesh.loop_triangles), np.int32)
        mesh.loop_triangles.foreach_get("vertices", tri)
        tri = tri.reshape((-1, 3))
        tree = BVHTree.FromPolygons(self.rest.tolist(), tri.tolist(), all_triangles=True)
        basis = [V(axis) for axis in Matrix.Identity(3)]

        def stitch(name, r, rays):
            faces = []
            weights = []
            for origin, d in rays:
                p, _, i, _ = tree.ray_cast(origin, d)
                if p is None:
                    continue
                corners = [V(x) for x in self.rest[tri[i]]]
                faces.append(tri[i])
                weights.append(barycentric_transform(p, *corners, *basis))
            thread = g.cord(name, [(0, 0, 0)] * len(faces), r, mesh.materials[4])
            self.seams.append((thread, np.array(faces), np.array(weights, np.float32)))

        stitch("Back seam", 0.0008, [((0, 0.4, 0.979 + 0.003 * i), FORWARD) for i in range(155)])
        for side in (-1, 1):
            rays = []
            for i in range(151):
                t = i / 150
                x = side * (0.139 + 0.031 * t**4 - 0.012 * sin(pi * t))
                rays.append(((x, 0.4, 0.862 + 0.432 * t), FORWARD))
            stitch("Side back", 0.00064, rays)
            rays = []
            for i in range(135):
                a = -0.79 + 0.022 * i
                d = V((0, cos(a), sin(a)))
                p = V((side * (0.19 - 0.02 * cos(2 * a) - 0.007 * sin(a)), -0.022, 1.292))
                rays.append((p + 0.26 * d, -d))
            stitch("Sleeve head", 0.00082, rays)

    def cut_folds(self, owner):
        x, y, z = self.rest.T
        a = abs(x)
        self.back = self.coat * ramp(y / 0.067) * ramp((0.234 - a) / 0.063) * ramp((1.44 - z) / 0.054)
        self.hem = self.coat * ramp((1.023 - z) / 0.205)
        self.pad = (
            0.008 * bell((a - 0.209) / 0.037) * bell((y + 0.012) / 0.088) * bell((z - 1.375) / 0.054)
        )
        self.arms = {}
        for s, key in SIDES:
            joint = owner.rest[key + "ForeArm"].translation
            axis = (
                owner.rest[key + "Hand"].translation - owner.rest[key + "Arm"].translation
            ).normalized()
            self.arms[key] = (self.rest - joint) @ np.array(axis), ramp((s * x - 0.221) / 0.044)

    def drape(self, owner, f):
        source = owner.suit.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        co = field(source.vertices, "co")
        normal = field(source.vertices, "normal")
        x, y, z = self.rest.T
        walking = ease(f, 26, 45)
        swing = walking * cos((f - 41) * pi / 12)
        bend = 1 - ease(f, 16, UP + 2)
        across = (
            0.011 * bell((z - 1.279) / 0.106) * fold(x + 0.013 * np.sin(17 * z) + 0.009 * swing, 0.021)
        )
        across -= 0.0022 * bell(x / 0.007)
        # Pulls spread from each armhole. The free arm relaxes at release.
        for s, key in SIDES:
            tension = 0.55 if s < 0 else 0.32 + 0.21 * owner.beat
            tension += bend * (0.84 - 0.105 * s - tension)
            u = 0.182 - s * x
            for h, slope, length, w, depth in (
                (1.23, 0.88, 0.117, 0.012, 0.009),
                (1.25, 0.29, 0.173, 0.016, 0.011),
                (1.205, -0.28, 0.16, 0.018, 0.009),
                (1.17, -0.79, 0.116, 0.013, 0.008),
            ):
                line = h + u * (slope + 0.17 * tension) - u * u + 0.012 * s + 0.007 * sin(h * 55) * s
                line += .013*np.sin(22*u+h*43+s) + .011*swing*np.sin(13*u+s)
                across += (
                    tension * depth * (1+.28*sin(h*97+s))
                    * fold(z-line, w+.053*abs(u)) * bell((u-.041)/(length*(1+.34*sin(h*97-s))))
                )
        for h, slope, depth in ((0.918, -0.25, 0.011), (0.977, 0.16, 0.014), (1.032, 0.25, 0.008)):
            across += (
                depth
                * (.28 + .64 * bend) * bell((x + .09*sin(h*113))/.173)
                * fold(z - h - (slope + 0.086 * swing) * x + 0.013 * np.sin(18 * x + h * 35), 0.017)
            )
        relief = across * self.back + 0.53 * self.pad
        for s, key in SIDES:
            along, mask = self.arms[key]
            a, b, c = [owner.pose[key + n].translation for n in ("Arm", "ForeArm", "Hand")]
            u, v = (b - a).normalized(), (c - b).normalized()
            amount = min(1, (v - u).length * 0.84)
            inside = (v - u).normalized()
            cross = np.array(u.cross(inside))
            relative = co - np.array(b)
            side = (relative * cross).sum(1)
            pinch = ramp(((relative * np.array(inside)).sum(1) + 0.06) / 0.063)
            for h, slope, d in (
                (-0.068, 0.37, 0.006),
                (-0.026, -0.2, 0.010),
                (0.019, 0.51, 0.008),
                (0.063, -0.24, 0.006),
            ):
                relief += (
                    d * pinch * amount * mask
                    * fold(along-h-side*slope+3*side**2+.011*np.sin(side*37+h*71+s),
                           .016+.005*sin(h*72-s))
                )
            # Back of the knee and the soft break over the shoe.
            ankle, knee, hip = [owner.pose[key + n].translation for n in ("Foot", "Leg", "UpLeg")]
            flex = 1 - (hip - knee).normalized().dot((knee - ankle).normalized())
            trouser = (1 - self.coat) * ramp(s * x / 0.035)
            t = z - 0.021 * np.sin(x * 24 + owner.beat * s)
            relief += (
                trouser
                * (0.32 + flex)
                * ramp((y + 0.088) / 0.105)
                * (0.012 * fold(t - 0.49, 0.016) + 0.009 * fold(t - 0.539, 0.014))
            )
            relief += trouser * (
                0.007 * fold(t - 0.132, 0.017) + 0.004 * fold(t - 0.18 + 0.012 * swing, 0.019)
            )
        co += normal * relief[:, None]
        co[:, 2] += self.pad
        # Lower panels swing with a two-frame lag. Spread the split vent
        # on rising and let it close between steps.
        open_vent = 0.011 * sin(pi * ease(f, RISE, UP)) + 0.008 * abs(swing)
        vent = self.back * self.hem * bell(x / 0.106)
        spread = np.sign(x) * open_vent * vent + 0.014 * swing * self.hem
        flare = (0.016 + 0.029 * bend + 0.019 * swing * np.tanh(24 * x)) * self.hem * self.back
        # The unweighted corner of each vent hangs clear of the seat.
        # Ease out the inward hook left by the library's thigh weights.
        drop = ramp((0.958 - z) / 0.066) * self.back * bend * ramp((0.162 - abs(x)) / 0.066)
        along = np.sum((co - np.array(owner.root)) * np.array(owner.hips.col[1]), axis=1)
        line = 0.133 - 0.19 * (0.92 - z) - 0.73 * x * x + 0.004 * np.sin(55 * x)
        flare += drop * (line - along - flare)
        co += spread[:, None] * np.array(owner.hips.col[0]) + flare[:, None] * np.array(
            owner.hips.col[1]
        )
        if f < GRIP:
            # The seat is sprung. Flatten the underside of the trousers
            # against its rounded front edge, allowing 7 mm for the nap.
            slide = chair_travel(f)
            centre = CHAIR_START.lerp(CHAIR_END, slide)
            angle = 1.32 + (CHAIR_ANGLE - 1.32) * slide
            side, depth, height = ((co - centre) @ np.array(yaw(angle))).T
            edge = np.maximum(abs(side) - 0.20, abs(depth) - 0.18)
            loaded = 0.505 - 0.04 * ramp(edge / 0.055)
            contact = ramp((0.075 - edge) / 0.036) * ramp((height - 0.267) / 0.134)
            co[:, 2] += contact * np.maximum(0, loaded - height)
        self.mesh.vertices.foreach_set("co", co.ravel())
        self.mesh.update()
        for thread, faces, weights in self.seams:
            points = np.ones((len(faces), 4), np.float32)
            points[:, :3] = np.einsum("ijk,ij->ik", co[faces] + 0.00018 * normal[faces], weights)
            thread.data.splines[0].points.foreach_set("co", points.ravel())


class Guest:
    def __init__(self, name, p, angle, delay):
        angle *= .41
        seat(name, p, pi + angle, True)
        collection = bpy.data.collections[name]
        rig = next(o for o in collection.all_objects if o.type == "ARMATURE")
        bones = rig.pose.bones
        if name == "Call":
            # Read as a point at the act, even in the soft background.
            # The other three fingers keep the existing closed grip.
            for joint, angle in enumerate((.04, .072, .058), 1):
                bones[P + f"RightHandIndex{joint}"].rotation_euler.x = angle
            for joint in (2, 3):
                bones[P + f"RightHandThumb{joint}"].rotation_euler.x = .72
        self.delay = delay
        self.vowel = open_jaw(collection)
        # Everyone faces the microphone. Keep the line of sight independent
        # of the travelling figure, including the end seats on the curve.
        head = bones[P + "Head"]
        azimuth = atan2(p[0] + 0.32, 3.18 - p[1]) - angle
        m = frame(
            yaw(azimuth) @ pitch(-0.034) @ head.bone.matrix_local.to_3x3(), head.matrix.translation
        )
        head.matrix = m
        bpy.context.view_layer.update()
        self.actions = []

        def remember(n, amount):
            joint = bones[P + n]
            basis = joint.matrix_basis.copy()
            axes = joint.matrix.to_3x3().normalized()
            self.actions.append((joint, basis, axes, amount))

        remember("Spine1", 0.081 + 0.007 * delay)
        remember("Head", -.29)
        for part in collection.objects:
            if part.name.startswith("Pearl"):
                pos = part.matrix_world.copy()
                part.parent = rig
                part.parent_type = "BONE"
                part.parent_bone = P + "Spine2"
                chest = bones[P + "Spine2"]
                part.matrix_parent_inverse = (
                    rig.matrix_world @ chest.matrix @ Matrix.Translation((0, chest.length, 0))
                ).inverted()
                part.matrix_basis = pos

        self.hand_rig = seated.Seated(rig, name, collection) if name in (
            'Call','Look','Listen','Bid','Applaud','Aside') else None

    def shout(self, f, hands=True):
        t = f - self.delay
        # Word starts drive separate jaw and neck envelopes. The last two
        # fall beyond this cut, so there is no anticipation of them here.
        attack = self.vowel.value = 0.
        for onset, hold in ((SHOUT,3), (ALL,14), (PREVIOUS,9), (INSTRUCTIONS,12)):
            attack += ease(t,onset-4,onset+1)*(1-.86*ease(t,onset+hold,onset+hold+6))
            vowel = ease(t,onset-2,onset+1)*(1-ease(t,onset+hold,onset+hold+3))
            self.vowel.value = max(self.vowel.value,vowel)
        for joint, basis, axes, amount in self.actions:
            angle = amount * attack
            joint.matrix_basis = basis @ (axes.inverted() @ pitch(angle) @ axes).to_4x4()
        if hands and self.hand_rig:
            self.hand_rig.pose(f,attack,shot='32')


def audience():
    people = []
    for row, (centre,names) in enumerate((
        ((-2.36,-1.29,.12),("Call","Look")),
        ((-2.36,-3.82,.24),("Listen","Bid")),
        ((-5.31,-1.29,.12),("Applaud","Aside")),
    )):
        for a,name in zip((-.647,.647),names):
            people.append(Guest(name,booth_place(centre,a),a,row+int(a>0)-1))
    return people


def house():
    # Reverse angle and house practicals from 22.
    stalls(exit_house=True)
    box("Rear wall", (0, -6, 2.25), (14, 0.12, 4.5), club.navy)
    box("Side wall", (-7, 0, 2.25), (0.12, 12, 4.5), club.navy)
    place("Deck", O)
    place("Stool", (0.84, 3.27, 0.45))
    place("Coffee", (-4.32, 1.25, 0), 0.3)
    place("Chair", (-3.55, 0.87, 0), 1.31)
    place("Chair", (-5.14, 0.82, 0), -1.18)
    for s in (-1, 1):
        for x in (2.36, 5.31):
            p = (x * s, -3.82, 0.24)
            place("Booth", p)
            booth_table("Table", p, s * x)
    place("Bar", (4.08, -5.573, 0), pi)
    for p, target, role, power, size in (
        ((-2.0, -2.4, 3.7), (-3, -1, 0), "key", 170, 4),
        ((-2.2, 2.2, 3.1), (-1.4, 1.45, 0.68), "ivory", 88, 1.5),
        ((-1.49, -2.52, 3.4), (0.03, -1.37, 1.13), "key", 48, 2.25),
        ((0.4, 0.21, 2.39), (-1.22, 1.34, 0.77), "rim", 82, 1.4),
    ):
        club.light(p, role, power, size, target).visible_glossy = False


def chair_travel(f):
    return 0.34 * ease(f, PUSH, 12) + 0.66 * ease(f, 9, CHAIR_STOP)


def release_linen(owner, f):
    """The loose skirt tucks under the top at the two knees, then drops."""
    cloth = linen_rest.copy()
    if f < UP + 8:
        x, y, z = linen_rest.T
        inset = 0
        for _, side in SIDES:
            knee = owner.pose[side + "Leg"].translation - V(VIP)
            # Both long folds are drawn under the rim as the knee advances.
            d = y - knee.y
            push = 0.164 * ramp((0.548 - knee.x) / 0.252)
            profile = bell((d / 0.171) ** 2) * ramp((0.699 - z) / 0.098)
            inset = np.maximum(inset, push * profile)
        inset *= ramp((x - 0.16) / 0.132) * (1 - ease(f, UP - 3, UP + 8))
        cloth[:, 0] -= inset
        cloth[:, 2] += inset * 0.21 * ramp((0.611 - z) / 0.177)
    linen_skirt.vertices.foreach_set("co", cloth.ravel())
    linen_skirt.update()


def open_jaw(collection):
    """A single corrective shape on each MPFB head. The lips are separate
    loops, so diffuse a lower-lip weight along edges, never across the gap.
    """
    body = next(o for o in collection.all_objects if o.type == "MESH" and len(o.data.vertices) == 19158)
    key = body.shape_key_add(name="House vowel", from_mix=False)
    points = field(body.data.vertices, "co")
    x, y, z = points.T
    # Centre vertices on the upper and lower lip of the series base mesh.
    _, front, split = (points[474] + points[493]) * 0.5
    w = (
        ramp((split - z + 0.014) / 0.026)
        * ramp((z - split + 0.11) / 0.062)
        * ramp((front + 0.111 - y) / 0.063)
    )
    # Hold the lower lip and the chin together while the cheeks stretch.
    below = (z < split) & (z > split - 0.033) & (abs(x) < 0.016) & (y < front + 0.009)
    above = (z >= split) & (abs(x) < 0.017) & (y < front + 0.008)
    edges = np.empty(2 * len(body.data.edges), np.int32)
    body.data.edges.foreach_get("vertices", edges)
    a, b = edges.reshape((-1, 2)).T
    i, j = np.concatenate((a, b)), np.concatenate((b, a))
    count = np.maximum(1, np.bincount(i, minlength=len(w)))
    for _ in range(20):
        w[below], w[above] = 1, 0
        w = 0.41 * w + 0.59 * np.bincount(i, weights=w[j], minlength=len(w)) / count
    axis = np.array([0.0, front + 0.095, split + 0.036])
    rotation = np.array(pitch(.341))
    target = points + w[:, None] * ((points - axis) @ (rotation.T - np.eye(3)))
    key.data.foreach_set("co", target.astype(np.float32).ravel())
    return key
