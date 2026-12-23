"""Surface tests in world metres for the verse blocking double, including inserts."""

from collections import Counter
import json
import bpy
from mathutils import Vector as V
from check_club import Collider, intersects


def contacts(take, props, graph):
    # Two points under each shoe, on the heel lift and under the ball.
    # Cast against actual cut floor pieces, including the moving lid.
    floor = [c for c in props if c.object.name.startswith(("Board", "Trimmed board", "Lid stave"))]
    gaps = {}
    for side, shoe in take.shoes.items():
        for part, y in (("heel", 0.025), ("ball", -0.133)):
            pt = shoe.matrix_world @ V((0, y, 0))
            ray = pt + V((0, 0, 0.05))
            hits = []
            for c in floor:
                if not all(lo <= pt[i] <= hi for i, (lo, hi) in enumerate(c.box[:2])):
                    continue
                loc = c.mesh(graph).ray_cast(ray, (0, 0, -1), 1.4)[0]
                if loc is not None:
                    hits.append((pt.z - loc.z) * 1000)
            gaps[side + " " + part] = min(hits, default=None)
    return gaps


def surfaces(graph):
    for ins in graph.object_instances:
        obj = ins.object
        if obj.type not in ("CURVE", "MESH", "FONT") or obj.hide_render or not obj.visible_camera:
            continue
        if ins.is_instance and (ins.parent.original == obj.original or ins.parent.hide_render):
            continue
        c = Collider(ins)
        c.matrix = ins.matrix_world.copy()
        yield c


def check(take, out, frames):
    report = {}
    counts = Counter()
    for f in frames:
        take.pose(f)
        graph = bpy.context.evaluated_depsgraph_get()
        actors = []
        props = []
        for c in surfaces(graph):
            (actors if c.object in take.actor.parts else props).append(c)
        hits = {}

        def test(c, p):
            if intersects(c.box, p.box):
                overlap = c.mesh(graph).overlap(p.mesh(graph))
                if overlap:
                    hits[c.name + " / " + p.name] = len(overlap)

        for c in actors:
            for p in props:
                test(c, p)
        record = dict(
            hits=hits, reach=take.actor.metrics.copy(), gap_mm=contacts(take, props, graph)
        )
        legs = [c for c in actors if c.name.startswith("Double pleat")]
        legs.sort(key=lambda c: sum(v.co.x for v in c.object.data.vertices))
        for j, c in enumerate(legs):
            side = ("Right", "Left")[j]
            for p in actors:
                if (
                    p.object in take.actor.cuffs
                    or p.object == take.actor.skin
                    or (p.object.parent in take.shoes.values())
                ):
                    test(c, p)
            trouser = c.object.evaluated_get(graph).data
            pts = [c.matrix @ v.co for v in trouser.vertices]
            record[side + "_hem_mm"] = 1000 * (min(p.z for p in pts) - 0.45)
        # The two halves of the same pair of trousers meet above the inseam.
        sides = [c.mesh(graph) for c in legs]
        seam = sides[0].overlap(sides[1])
        if seam:
            a = legs[0]
            mesh = a.object.evaluated_get(graph).data
            record["seam_min_z"] = min(
                (a.matrix @ mesh.vertices[v].co).z
                for i, j in seam
                for v in mesh.loop_triangles[i].vertices
            )
        if take.s == "12":
            plank = next(c for c in props if c.object.name.startswith("Stencilled plank"))
            # Minimum sampled vertex distance to the sawn board, logged separately
            # from full triangle/triangle intersection tests above.
            tree = plank.mesh(graph)
            for side, root in take.shoes.items():
                record[side + "_board_mm"] = 1000 * min(
                    tree.find_nearest(c.matrix @ v.co)[3]
                    for c in actors
                    if c.object.parent == root
                    and c.name.startswith(
                        ("Court sole", "Court heel", "Court upper", "Court welt", "Heel seat")
                    )
                    for v in c.object.evaluated_get(graph).data.vertices[:][::4]
                )
        counts.update(hits.keys())
        record["headroom"] = min(
            take.pixel(c.matrix @ V(pt))[1]
            for c in actors
            if "bob01" in c.name
            for pt in c.object.evaluated_get(graph).bound_box
        )
        for side in ("Left", "Right"):
            a = take.actor
            names = [side + n for n in ("UpLeg", "Leg", "Foot")]
            hip, knee, ankle = map(a.at, names)
            length = (hip - knee).length + (knee - ankle).length
            span = (a.pelvis @ hip - a.foot_motion[side] @ ankle).length
            record[side + "_spare_mm"] = 1000 * (length - span)
        if f in take.keys:
            take.record(f)
        report[f] = record
        if f % 25 == 0:
            print("Checked", take.s, f, flush=True)
    take.save(out)
    (out / "geometry.json").write_text(json.dumps(report, indent=1))
    print(take.s, len(report), "frames", len(counts), "pairs", counts.most_common(12), flush=True)
