"""Backstage clearances. Run through capped.sh with out=scratch/bs/arms/check
Optional shots=17,19 picks=1,55. Defaults include the complete edit lengths.
"""

import json
import os
import sys
import time
import traceback
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
import backstage as shots

VIEWS = "16,17,18,19,b_door,b_corridor,b_rack,b_brick,b_plate"


class Collider:
    """World-space evaluated triangle BVH as in check_club. The backstage
    collections are linked directly. No instances or simulated meshes here.
    """

    def __init__(self, obj, graph):
        self.obj = obj
        self.name = obj.name
        self.kind = self.name.split(".")[0]
        self.path = []
        while obj.parent:
            obj = obj.parent
            self.path.append(obj.name)
        self.root = obj.name
        self.parent = self.path[0] if self.path else ""
        # Use tight evaluated bounds. A curve's object-space bounding box
        # may include a sizeable allowance for its bevel and control points.
        evaluated = self.obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", coords)
        self.local = coords.reshape(-1, 3)
        evaluated.to_mesh_clear()
        self.matrix = self.tree = None
        self.update(graph)

    def update(self, graph):
        evaluated = self.obj.evaluated_get(graph)
        matrix = evaluated.matrix_world
        if self.matrix is None or self.matrix != matrix:
            self.matrix = matrix.copy()
            self.tree = None
            world = np.asarray(matrix)
            self.verts = self.local @ world[:3, :3].T + world[:3, 3]
            self.box = np.array([self.verts.min(axis=0), self.verts.max(axis=0)])

    def mesh(self, graph):
        if self.tree is None:
            obj = self.obj.evaluated_get(graph)
            mesh = obj.to_mesh()
            try:
                assert len(mesh.vertices) == len(self.verts)
                triangles = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
                mesh.loop_triangles.foreach_get("vertices", triangles)
                self.tree = BVHTree.FromPolygons(
                    self.verts.tolist(), triangles.reshape(-1, 3).tolist(), all_triangles=True
                )
            finally:
                obj.to_mesh_clear()
        return self.tree


class Group(list):
    def bounds(self):
        self.low, self.high = np.array([o.box for o in self]).transpose(1, 0, 2)
        self.minimum = self.low.min(axis=0)
        self.maximum = self.high.max(axis=0)

    def update(self, graph):
        for o in self:
            o.update(graph)
        self.bounds()

    def candidates(self, other):
        # Cull whole assemblies, then match individual bounding boxes.
        indices = np.flatnonzero(
            ((other.low <= self.maximum) & (other.high >= self.minimum)).all(axis=1)
        )
        low, high = other.low[indices], other.high[indices]
        for i, j in zip(
            *np.where(((self.low[:, None] <= high) & (self.high[:, None] >= low)).all(axis=2))
        ):
            a, b = self[i], other[indices[j]]
            if a is not b and (self is not other or i < indices[j]):
                yield a, b


def link(part):
    for side in "lr":
        if "probe.shoulder_" + side in part.path:
            return side
    return ""


def mates(a, b):
    """Only the fixed body fittings and neighbouring links at each pivot.
    Never exempt an entire arm, or either pair of opposing fingers.
    """
    if not link(a) and not link(b):
        return True
    if link(a) and link(b) and link(a) != link(b):
        return False
    for end, other in ((a, b), (b, a)):
        if end.kind == "Shoulder bearing" and other.name.startswith(
            ("Shoulder joint", "probe.upper")
        ):
            return True
    if not link(a) or not link(b):
        return False
    if a.name.startswith("probe.finger") and b.name.startswith("probe.finger"):
        return False
    return any(
        a.name.startswith(group) and b.name.startswith(group)
        for group in (
            ("Shoulder joint", "probe.upper"),
            ("probe.upper", "probe.joint", "Pivot", "Axle recess", "probe.fore"),
            ("probe.fore", "Jaw pin", "Swivel pin"),
            ("Jaw pin", "Swivel pin", "probe.finger"),
        )
    )


def fixed_pairs(still):
    """Independent garments (including their wooden hangers) vs each other,
    the entire steel structure, and scenery. Seams within one sewn costume,
    bearings within the rack and the bucket hardware are fixed assemblies.
    """

    def select(condition):
        group = Group(o for o in still if condition(o))
        if group:
            group.bounds()
        return group

    clothes = select(lambda o: o.parent.startswith("Wardrobe"))
    assert len(set(o.parent for o in clothes)) == 8
    yield from (
        (a, b)
        for a, b in clothes.candidates(still)
        if not b.parent.startswith("Wardrobe") or a.parent < b.parent
    )
    if clothes[0].root == "Rack":
        # The unparented bail and two pins belong to the pail. The wall hook
        # and its escutcheon are permanent fittings.
        def fire(o):
            if o.root in ("Galvanised fire pail", "Soda acid") or o.kind == "Bail":
                return True
            x, y, z = o.matrix.translation
            return (
                o.kind == "Rod"
                and abs(x + 1.254) < 0.19
                and abs(y + 0.218) < 0.001
                and abs(z - 0.655) < 0.001
            )

        tools = select(fire)
        assert any(o.kind == "Copper cylinder" for o in tools)
        assert any(o.kind == "Galvanised fire pail" for o in tools)
        for a, b in tools.candidates(still):
            if not fire(b) or (a.root == "Soda acid" and b.root != "Soda acid"):
                yield a, b
    else:
        # The clothes rail and the loose dressing-table props are reflected.
        # Compare loose items against the wood, chair, glass and one another.
        vanity = select(
            lambda o: (
                o.root == "Dressing table"
                and o.kind
                not in (
                    "Chipped paint",
                    "Scorch",
                    "Rouge dragged by rag",
                    "Spilt powder",
                    "Stain",
                    "Worn edge",
                )
            )
        )
        room = select(lambda o: o.root in ("Dressing room", "Vanity glass"))
        for a, b in vanity.candidates(room):
            if (
                a.kind in ("Plinth", "Glide")
                and b.kind == "Dressing room boards"
                and a.box[0, 2] >= b.box[1, 2] - 1e-7
            ):
                # Feet resting on the floor, no penetration.
                continue
            yield a, b
        for a, b in vanity.candidates(vanity):
            names = {a.kind, b.kind}
            if "Worn walnut" in names:
                surface, prop = (a, b) if a.kind == "Worn walnut" else (b, a)
                if prop.box[0, 2] >= surface.box[1, 2] - 1e-7:
                    # Horizontal bases intentionally resting on the polish.
                    continue
            if names in (
                {"Compact lid", "Rod"},
                {"Powder puff", "Satin band"},
                {"Powder puff", "Beading"},
                {"Bakelite lid", "Beading"},
            ):
                # Hinge axle, stitched elastic and the two metal edge trims.
                continue
            if a.parent != b.parent:
                yield a, b
            elif a.parent == "Chair and coat" and bool(a.obj.get("coat")) != bool(b.obj.get("coat")):
                yield a, b
            elif a.parent == "Dressing table" and any(
                o.kind in ("Grip", "Blotted tissue", "Stick", "Bakelite lid", "Powder puff")
                for o in (a, b)
            ):
                yield a, b


def inspect(view, out, picks):
    start = time.monotonic()
    shots.load_set(view)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.frame_end = shots.SHOTS.get(view, {}).get("frames", 1)
    # Neither camera placement nor focal length drives a mesh. Build the
    # actual camera once to avoid invalidating the graph on each pose.
    shots.prepare(view)
    shots.camera(view, 1)
    results = {}
    gap_mm = {}
    for f in picks or range(1, scene.frame_end + 1):
        scene.frame_set(f)
        shots.action(view, f)
        graph = bpy.context.evaluated_depsgraph_get()
        if not results:
            # Coverage backing is a compositing plane. The silk bounces and
            # spill proxy are lighting controls, never solid scenery.
            objects = [
                Collider(o, graph)
                for o in scene.objects
                if o.type in ("MESH", "CURVE", "FONT")
                and not o.hide_render
                and not o.name.startswith(
                    ("Silk bounce", "Spill receiver", "Photo backing", "White bounce")
                )
            ]
            rig = Group(o for o in objects if o.root == "probe")
            door = Group(o for o in objects if o.root == "Door swing")
            still = Group(o for o in objects if o.root not in ("Door swing", "probe"))
            assert bool(rig) == (view in ("17", "19")) and bool(door) == (view != "16")
            still.bounds()
            pairs = list(fixed_pairs(still))
            print(
                view,
                len(rig),
                "probe parts",
                len(door),
                "leaf parts",
                len(still),
                "fixed meshes",
                len(pairs),
                "fixed candidates",
                flush=True,
            )
        checks = list(pairs)
        if door:
            door.update(graph)
            checks.extend(door.candidates(still))
        if rig:
            rig.update(graph)
            # Surface intersection alone would miss a jaw completely buried
            # in the sphere. Bound the clearance to the full design radius.
            centre = shots.O["probe.body"].evaluated_get(graph).matrix_world.translation
            for o in rig:
                if link(o):
                    gap = 1000 * (o.mesh(graph).find_nearest(centre)[3] - 0.2)
                    gap_mm[o.name] = min(gap, gap_mm.get(o.name, float("inf")))
            checks.extend(rig.candidates(door))
            checks.extend(rig.candidates(still))
            checks.extend((a, b) for a, b in rig.candidates(rig) if not mates(a, b))
        hits = []
        for a, b in checks:
            overlaps = a.mesh(graph).overlap(b.mesh(graph))
            if overlaps:
                hits.append([a.name, b.name, len(overlaps)])
        results[f] = hits
        if f == 1 or f % 50 == 0:
            print(view, f, len(checks), "pairs", len(hits), "hits", hits[:5], flush=True)
    if gap_mm:
        print(
            view,
            "minimum arm clearances in mm",
            {k: round(v, 3) for k, v in gap_mm.items()},
            flush=True,
        )
        assert min(gap_mm.values()) > 0
    (out / (view + ".json")).write_text(json.dumps(results, indent=1) + "\n")
    print(
        view,
        len(results),
        "frames",
        sum(bool(h) for h in results.values()),
        "with contacts",
        round(time.monotonic() - start, 2),
        "seconds",
        flush=True,
    )
    return any(results.values())


def main():
    opts = dict(s.split("=", 1) for s in sys.argv[sys.argv.index("--") + 1 :])
    out = Path(opts["out"])
    out.mkdir(parents=True, exist_ok=True)
    picks = list(map(int, opts["picks"].split(","))) if "picks" in opts else None
    failed = [view for view in opts.get("shots", VIEWS).split(",") if inspect(view, out, picks)]
    if failed:
        raise RuntimeError("Check contacts in " + ", ".join(failed))


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
