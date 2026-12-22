"""Probe clearance in metres. Run through capped.sh with -- shots=24,40 out=scratch/ci/bvh
Use picks=1,3 for spot checks. No picks means every frame. Output is a JSON hit list per take.
"""
from pathlib import Path
import json
import os
import sys
import time
import traceback

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import club_probe as probe
import club_exit as leave
import club_inserts as inserts
import gr_kit as g


def build(view):
    """Use the actual builders and frame functions. The club plates have a static rig."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.materials()
    # The prop modules import the material instances at module load.
    for module in ("gr_club_exit", "gr_club_probe", "gr_club_inserts", "gr_people", "gr_props", "gr_club_evening"):
        sys.modules.pop(module, None)
    import gr_club_exit
    import gr_club_probe
    import gr_club_inserts
    leave.stage, probe.stage, inserts.sets = gr_club_exit, gr_club_probe, gr_club_inserts
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    if view.startswith("plate"):
        room = gr_club_probe.club
        number = view[5:]
        room.shot, room.led, room.sing = number, 1., 0.
        room.load_library()
        room.chrome, room.black = g.chrome, g.dark
        room.audience()
        if number in ("5", "6"):
            bpy.data.objects["Owner"].instance_collection = bpy.data.collections["Owner reverse"]
        # No other props are in reach. The stage front is at y >= 2.48.
        g.place("Deck", (0,0,0))
        return scene, lambda f: None, probe.SHOTS[number]["frames"]
    if view == "32":
        driver = leave
    elif view in inserts.LENGTH:
        driver = inserts
    else:
        driver = probe
    driver.setup(view, scene)
    # A camera has no contact surfaces. Avoid unlinking it and invalidating
    # the static band and furniture dependency graph on every frame.
    driver.k.camera = lambda *a, **kw: None
    return scene, lambda f: driver.camera(view, f), driver.LENGTH[view]


def family(obj):
    names = [obj.name]
    while obj.parent:
        obj = obj.parent
        names.append(obj.name)
    if "Signal lead" in names:
        if any(name.split(".")[0] == "Swivel" for name in names):
            return "plug"
        return "socket" if "Video input" in names else "lead"
    for side in "lr":
        if "probe.shoulder_" + side in names:
            return side
    if "probe" in names:
        return "shell"
    return "set"


def bounds(obj, matrix):
    corners = [matrix @ Vector(p) for p in obj.bound_box]
    return [(min(axis), max(axis)) for axis in zip(*corners)]


def intersects(a, b):
    for (x, y), (s, t) in zip(a, b):
        if x > t or s > y:
            return False
    return True


class Collider:
    """Retain Blender originals across dependency graph updates, never evaluated pointers."""
    def __init__(self, instance):
        self.object = instance.object.original
        self.mount = instance.parent.original if instance.is_instance else None
        self.name = self.object.name
        if self.mount:
            self.name = self.mount.name + "/" + self.name
            self.offset = instance.parent.matrix_world.inverted_safe() @ instance.matrix_world
        self.group = family(self.object)
        self.matrix = self.tree = None
        self.flexible = self.name.startswith(("Twist", "Continuous paper"))
        # The stock stool and club furniture never move relative to their
        # instances. Keep the transform obtained from the dependency graph.
        self.static = self.group == "set" and self.mount and not self.mount.name.startswith(
            ("Sliding cartridge", "Snap lid", "Feed", "Carriage", "Impression")
        )
        self.box = bounds(instance.object, instance.matrix_world)

    def update(self, graph):
        if self.static and self.matrix is not None:
            return
        if self.mount:
            transform = self.mount.evaluated_get(graph).matrix_world @ self.offset
        else:
            transform = self.object.evaluated_get(graph).matrix_world
        if self.matrix != transform or self.flexible:
            self.matrix = transform.copy()
            self.tree = None
            self.box = bounds(self.object.evaluated_get(graph), transform)

    def mesh(self, graph):
        if self.tree is None:
            obj = self.object.evaluated_get(graph)
            mesh = obj.to_mesh()
            coords = np.empty(len(mesh.vertices)*3, dtype=np.float32)
            mesh.vertices.foreach_get("co", coords)
            world = np.asarray(self.matrix)
            verts = coords.reshape(-1,3) @ world[:3,:3].T + world[:3,3]
            triangles = np.empty(len(mesh.loop_triangles)*3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("vertices", triangles)
            self.tree = BVHTree.FromPolygons(verts.tolist(), triangles.reshape(-1,3).tolist(), all_triangles=True)
            obj.to_mesh_clear()
        return self.tree


def parts(graph, centre):
    # A complete arm reaches 0.64 m from the centre. Allow for the
    # dispatch move and the lead to the TV. Include moving props even if
    # outside this volume on the first frame.
    radius = 1.18 if bpy.data.objects.get("Signal lead") else .96
    neighbourhood = [(x-radius, x+radius) for x in centre]
    for inst in graph.object_instances:
        obj = inst.object
        if obj.type not in ("MESH", "CURVE") or obj.hide_render:
            continue
        if inst.is_instance and inst.parent.original == obj.original:
            # A bevelled curve also reports its own evaluated mesh.
            continue
        if not intersects(bounds(obj, inst.matrix_world), neighbourhood) and not obj.name.startswith(
            ("Confirmation", "Continuous paper", "Address side", "Envelope", "Folded note")
        ):
            continue
        if obj.name.startswith(("Softbox", "Haze", "Silver return", "Spill receiver")):
            continue
        yield Collider(inst)


def mates(a, b):
    # Designed joints, e.g. pin through the elbow, crimp around a conductor.
    if a.group == b.group:
        if a.group == "lead":
            return False
        if a.group in ("l", "r"):
            # Distal jaws have to clear the upper links and shoulder.
            return not ("finger" in a.name+b.name and
                        ("upper" in a.name+b.name or "Shoulder" in a.name+b.name))
        return True
    if {a.group, b.group} == {"plug","shell"}:
        return "probe.shell" in (a.name,b.name)
    if {a.group, b.group} in ({"socket","lead"}, {"plug","lead"}):
        return True
    if a.group == "socket" and b.name.startswith("TV/"):
        return True
    # Only the inboard end of the shoulder bearing is fixed to the shell.
    return any(p.name.startswith("Shoulder bearing") and q.name.startswith(("probe.upper", "Shoulder joint"))
               for p,q in ((a,b),(b,a)))


def audience_pairs(graph, view):
    """Dressed figures against neighbours and furniture. A seated figure
    compresses its own cushion. Keep these contacts in the report separately
    from contacts with the timber, table, dishes, lamps and other guests.
    """
    people, fixtures = [], []
    for inst in graph.object_instances:
        obj = inst.object
        if obj.type not in ("MESH", "CURVE") or obj.hide_render:
            continue
        if inst.is_instance and inst.parent.original == obj.original:
            continue
        mount = inst.parent.original if inst.is_instance else None
        guest = mount and mount.get("audience")
        coat = view=="32" and obj.name.startswith(("Travelling worsted", "Oxford"))
        if view=="32" and not inst.is_instance and obj.name.startswith("Human."):
            coat = True
        carried = view=="32" and obj.parent and obj.parent.name=="Cup and saucer"
        tabletop = view=="25" and not mount and .705 < inst.matrix_world.translation.z < 1.04
        if not (guest or coat or carried or tabletop or (mount and mount.name.startswith((
                "Chair","Booth","Table","Coffee","Supper","Small party","Linen",
                "VIP","TV","Bistro","Damask","Name ","Reservation","Counter","Pushed back","Absent setting","Cleared cover")))):
            continue
        part = Collider(inst)
        chair = view=="49" and mount and mount.name.startswith("Pushed back")
        part.actor = "Owner" if coat else mount.name if (guest or chair) else None
        part.carried = bool(carried)
        part.static = not (view=="32" and (guest or coat or carried or
                           (mount and mount == leave.stage.chair)))
        part.flexible = bool(guest or coat)
        part.update(graph)
        if part.actor:
            people.append(part)
        else:
            fixtures.append(part)

    def near(a,b):
        # Include the full path of the travelling figure, and motion of
        # heads, hands and jackets in 32. Other shots have fixed poses.
        if view!="32":
            return intersects(a.box,b.box)
        if a.actor=="Owner" or b.carried or b.actor=="Owner":
            return all(lo < high and hi > low for (lo,hi),(low,high) in zip(
                b.box if a.actor=="Owner" else a.box, [(-1.6,.56),(-2.6,2.1),(-.1,2.)]))
        return all(lo < high+.33 and hi > low-.33
                   for (lo,hi),(low,high) in zip(a.box,b.box))

    pairs = [(a,b) for i,a in enumerate(people) for b in people[:i]+fixtures
             if a.actor!=b.actor and near(a,b)]
    print("Patrons", len({p.actor for p in people}), "candidate pairs", len(pairs), flush=True)
    return pairs


def check_audience(view, graph, pairs):
    if view=="32":
        for obj in {p for pair in pairs for p in pair if not p.static}:
            if obj.mount and obj.actor:
                # Shape keys and the attached garments deform. The guest
                # instance is stationary but the child's bone isn't.
                obj.offset = obj.object.evaluated_get(graph).matrix_world.copy()
            obj.update(graph)
    result = {}
    for a,b in pairs:
        if intersects(a.box,b.box):
            hits = a.mesh(graph).overlap(b.mesh(graph))
            if hits:
                result[a.name+" | "+b.name] = len(hits)
    return result


def inspect(view, out, picks):
    start = time.monotonic()
    scene, animate, length = build(view)
    scene.frame_end = length
    result = {}
    pairs = None
    rig = bpy.data.objects.get("probe")
    patrons = None
    include_house = view in ("25","32","35","49","54","55")
    for f in picks or range(1, length+1):
        if not rig and not include_house:
            assert "Signal lead" not in bpy.data.objects
            result[f] = None
            continue
        fixed = view.startswith('plate') or (include_house and view!='32')
        if not fixed:
            scene.frame_set(f)
        # Plates and 35 have one rigid sitting pose. Retain the same evaluated
        # geometry across camera and light changes, still intersect every frame.
        cam = None
        if pairs is None or not fixed:
            cam = animate(f)
            graph = bpy.context.evaluated_depsgraph_get()
        hits = {}
        if include_house:
            if patrons is None:
                patrons = audience_pairs(graph, view)
            hits = check_audience(view,graph,patrons)
        if not rig:
            result[f] = hits
            if cam:
                bpy.data.cameras.remove(cam.data, do_unlink=True)
            pairs = []
            continue
        if pairs is None:
            objects = list(parts(graph, rig.location))
            active = [o for o in objects if o.group != "set"]
            site = [o for o in objects if o.group == "set"]
            objects = active + site
            pairs = [(a,b) for i,a in enumerate(active) for b in active[:i] if not mates(a,b)]
            # Preselect static set meshes for each frame using the swept
            # volume of this pose, then test individual parts.
            assert any(o.group == "l" for o in active)
            print(view, len(active), "probe parts,", len(site), "nearby set parts", flush=True)
        if not fixed or active[0].matrix is None:
            for obj in objects:
                obj.update(graph)
        box = [(min(a.box[j][0] for a in active), max(a.box[j][1] for a in active)) for j in range(3)]
        near = [b for b in site if intersects(box,b.box)]
        candidates = pairs + [(a,b) for a in active for b in near if not mates(a,b)]
        for a,b in candidates:
            if intersects(a.box, b.box):
                overlap = a.mesh(graph).overlap(b.mesh(graph))
                if overlap:
                    hits[a.name+" | "+b.name] = len(overlap)
        result[f] = hits
        if cam:
            bpy.data.cameras.remove(cam.data, do_unlink=True)
        if f==1 or f%50==0:
            print(view, f, list(hits)[:15], flush=True)
    out.mkdir(parents=True, exist_ok=True)
    (out/(view+".json")).write_text(json.dumps(result,indent=1))
    print("Checked",view,len(result),round(time.monotonic()-start,2),"s",flush=True)


def main():
    args = dict(v.split("=",1) for v in sys.argv[sys.argv.index("--")+1:])
    picks = list(map(int,args["picks"].split(","))) if "picks" in args else None
    for view in args["shots"].split(","):
        inspect(view, Path(args["out"]), picks)


if __name__=="__main__":
    try:
        main()
    except BaseException:
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
