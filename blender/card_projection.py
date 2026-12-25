"""Project the protected M5 subjects in shots 17, 18, 37, 45 and 46.
This is a measurement pass. Use shot=N out=scratch/... through capped.sh.
"""
import sys, os, traceback, json
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).parent / p) for p in ("lib", "ep", ".")]
import bpy
import numpy as np


def setup(view):
    if view == "37":
        import hotel
        bpy.ops.wm.read_factory_settings(use_empty=True)
        hotel.O = bpy.data.objects
        scene = bpy.context.scene
        with bpy.data.libraries.load(str(hotel.h.LIB)) as (_, data):
            data.collections = hotel.GROUPS[view].split()
        for group in data.collections:
            scene.collection.children.link(group)
        hotel.setup(view, scene)
        def camera(f):
            hotel.action(view, f)
            return hotel.camera(view, f)
        return camera, hotel.LENGTH[view]

    if view in ("17", "18"):
        import backstage as bs
        bs.load_set(view)
        bs.prepare(view)
        def camera(f):
            bs.action(view, f)
            return bs.camera(view, f)
        return camera, bs.SHOTS[view]["frames"]

    import club_probe as cp
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cp.g.materials()
    import gr_club_probe
    cp.stage = gr_club_probe
    cp.setup(view, bpy.context.scene)
    return lambda f: cp.camera(view, f), cp.LENGTH[view]


def subjects(view):
    objects = bpy.data.objects
    if view == "37":
        # Check the entire framed face, including projecting brass mitres.
        for obj in bpy.data.collections["Board"].all_objects:
            if obj.type != "MESH" or obj.hide_render or not obj.visible_camera:
                continue
            if obj.name.startswith("Press-in sort"):
                yield "letter", obj, None
            elif obj.matrix_world.translation.z > .75:
                yield "board", obj, None
        return
    if view in ("17","18"):
        for obj in objects["Door swing"].children_recursive:
            if obj.name.startswith(("Oxide shadow","Nameplate")):
                yield "plate", obj, None
            if obj.name.startswith(("Return lever","Inside lever")):
                yield "handle", obj, None
        # Bound both rosettes, the lock, mounts and the inside handle together.
        from gr_backstage import HINGE
        shape = np.array([(x,y,z) for x in (-.54,-.33) for y in (-.164,.15)
                          for z in (.800,1.024)]) - HINGE
        yield "handle", objects["Door swing"], shape
    if view != "18":
        for obj in objects["probe"].children_recursive:
            if obj.type not in ("MESH","CURVE") or obj.hide_render or not obj.visible_camera:
                continue
            kind = "probe"
            if obj.name in ("probe.led","probe.halo","probe.iris"):
                kind = obj.name[6:]
            elif obj.name.startswith(("probe.fore","probe.upper","probe.joint","probe.finger",
                                      "Shoulder", "Jaw pin", "Swivel pin")):
                kind = "arm"
            yield kind, obj, None
    if view == "45":
        import gr_club_probe as stage
        for obj in stage.valve.children_recursive:
            yield "lever", obj, None
        for obj in stage.folder.children_recursive:
            yield "envelope", obj, None
        for item in (stage.cartridge, stage.cap):
            for obj in item.instance_collection.objects:
                yield "carrier", obj, item
        receiver, = (o for o in bpy.context.scene.objects
                     if o.instance_collection and o.instance_collection.name == "Receiver")
        for obj in receiver.instance_collection.objects:
            if obj.name.startswith("Beading") and obj.location.z > 1.31:
                continue
            if obj.name.startswith(("Bell throat","Bore shadow","Valve","Lever pivot",
                                    "Dispatch pedestal","Beading")):
                yield "mouth", obj, receiver


def vertices(obj,graph):
    ev = obj.evaluated_get(graph)
    mesh = ev.to_mesh()
    co = np.empty(3*len(mesh.vertices),dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    return co.reshape(-1,3)


def margin(view, x, y):
    """A lower bound in delivery pixels, including projected polygon interiors.

    In corner coordinates a separating line has a nonnegative normal. Maximise
    the smallest signed projection on it over a quadrant. The two axes alone
    suffice far from the corner. Close to it also test diagonal separation,
    so e.g. the empty corner of a sphere's bounding box isn't counted.
    """
    if x.max()<0 or y.max()<0 or x.min()>1920 or y.min()>1080:
        return None
    if view in ("17", "18"):
        u,v = x-894,y-429
    elif view == "37":
        u,v = 1326-x,y-429
    else:
        u,v = 1026-x,y-508
    gap = max(u.min(),v.min())
    if gap<110 and u.min()<200 and v.min()<200:
        lo,hi = 0.,np.pi/2
        for _ in range(18):
            a = .5*(lo+hi)
            c,s = np.cos(a),np.sin(a)
            d = c*u+s*v
            i = np.argmin(d)
            gap = max(gap,d[i])
            if c*v[i]>s*u[i]:
                lo = a
            else:
                hi = a
    return round(float(gap),4)


def inspect(opts):
    view = opts["shot"]
    camera, length = setup(view)
    scene = bpy.context.scene
    scene.frame_end = length
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    scene.render.resolution_x, scene.render.resolution_y = 1920,1080
    subjects_by_mesh = []
    results = {}
    for f in range(1,(120 if view=="18" else length)+1):
        scene.frame_set(f)
        cam = camera(f)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        if f == 1:
            for kind,obj,src in subjects(view):
                if isinstance(src,np.ndarray):
                    co,src = src,None
                else:
                    co = vertices(obj,graph)
                if len(co):
                    subjects_by_mesh.append((kind,obj,src,co))
            print("Checking",view,[(kind,o.name) for kind,o,src,co in subjects_by_mesh],flush=True)
        proj = cam.calc_matrix_camera(graph,x=1920,y=1080) @ cam.matrix_world.inverted()
        bounds, gaps = {}, {}
        for kind,obj,src,co in subjects_by_mesh:
            world = obj.evaluated_get(graph).matrix_world
            if src is not None:
                world = src.evaluated_get(graph).matrix_world @ world
            m = np.asarray(proj @ world)
            xyz = co @ m[[0,1,3],:3].T + m[[0,1,3],3]
            if xyz[:,2].max() < .01:continue
            if xyz[:,2].min() <= .01:
                # The opening door passes outside the right plane before
                # crossing the eye. Prove separation in homogeneous space.
                assert (xyz[:,0]>xyz[:,2]).all(), (view,f,obj.name)
                continue
            uv = xyz[:,:2]/xyz[:,2:]
            x,y = (uv*[960,-540]+[960,540]).T
            bounds.setdefault(kind,{})[obj.name] = [round(float(v),3)
                                                   for v in (x.min(),y.min(),x.max(),y.max())]
            d = margin(view,x,y)
            if d is not None and (kind not in gaps or gaps[kind][0]>d):
                gaps[kind] = [d,obj.name]
        c = cam.data
        results[f] = dict(location=list(cam.location),rotation=list(cam.rotation_euler),
                          camera=[c.lens,c.shift_x,c.shift_y,c.dof.focus_distance,c.dof.aperture_fstop],
                          bounds=bounds, gaps=gaps)
        bpy.data.cameras.remove(c,do_unlink=True)
    out = Path(opts["out"]).resolve()
    assert out.is_relative_to(Path("scratch").resolve())
    out.mkdir(exist_ok=True,parents=True)
    (out/(view+".json")).write_text(json.dumps(results)+"\n")


if __name__ == "__main__":
    try:
        inspect(dict(x.split("=",1) for x in sys.argv[sys.argv.index("--")+1:]))
    except BaseException:
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
