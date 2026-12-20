"""Append live Mixamo rigs and solve a two-link reach in each player's local stage."""

import bpy
from math import sqrt
from mathutils import Vector
import sr_kit as k
from gr_kit import cloth, finish, lathe, rod, shadow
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
        if owner and "suit" not in o.name:
            continue
        fabric = finish("midnight", 280, 0.68, 0, (2, 1, 1), 0.07) if owner else shadow
        for slot in o.material_slots:
            slot.material = fabric
    if seated:
        for s, prefix in ((1, "Left"), (-1, "Right")):
            pose.aim(rig, prefix + "UpLeg", (s * 0.14, -1, -0.22))
            pose.aim(rig, prefix + "Leg", (s * 0.02, -0.12, -1))
            pose.aim(rig, prefix + "Foot", (0, -1, -0.3))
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
        target = (0.251, -0.369, 0.777) if side > 0 else (-0.092, -0.423, 0.785)
        if reverse and side < 0:
            target = (-0.386, -0.402, 0.779)
        reach(rig, side, target, 16)
        pose.bend(rig, ("Left" if side > 0 else "Right") + "Hand", side * 79, "Y")
        wrist = joint(rig, ("Left" if side > 0 else "Right") + "Hand")
        rod(wrist, wrist + Vector((0, 0.035, 0.001)), 0.039, cloth, "Linen cuff")
    neck = joint(rig, "Neck")
    lathe(
        "Shirt collar",
        neck,
        [(0.086, -0.018), (0.089, -0.003), (0.079, 0.036), (0.066, 0.036), (0.066, -0.005)],
        cloth,
    ).scale.y = 0.9
