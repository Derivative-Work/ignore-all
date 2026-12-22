"""Run with -- set=room or -- set=48,22,.... Rays go to projected
evaluated geometry for each player and instrument present. Run set=room
first to also probe hypothetical stage marks in sets with no band.
Those rays go to an empty region, never counted as a visible player.
"""
from pathlib import Path
import sys, os, json, time, traceback
from functools import lru_cache
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in (".","lib","ep")]
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import gr_kit as g
import gr_band as band
import glass_room as room
import club_inserts as inserts
import club_exit as leave
import club_probe as probe

ROOT=Path("scratch/band/check/visibility")
ROOT.mkdir(exist_ok=True,parents=True)
rows={}
last_vertex={}
blockers={}


def candidates(vertices, transform):
    screen=vertices @ transform[:,:3].T+transform[:,3]
    w=screen[:,3:]
    return np.abs(screen[:,:3])<w


def sightline(scene, graph, camera, target, members, skip):
    eye=camera.matrix_world.translation.copy()
    if camera.data.type=="ORTHO":
        axis=-camera.matrix_world.col[2].xyz
        eye=target-axis*(target-eye).dot(axis)
    # Close cuts can hide hundreds of points on the same player behind
    # the platen or another musician. Intersect earlier blockers locally
    # before doing another full scene ray. Discard after each frame.
    for (other,_), (inv,tree) in blockers.items():
        if members and other in members:
            continue
        origin=inv @ eye
        vector=inv @ target-origin
        if tree.ray_cast(origin,vector.normalized(),max(0,vector.length-.00001))[0] is not None:
            return False
    for _ in range(10):
        direction=target-eye
        if direction.length<.001:
            break
        hit,point,normal,face,obj,m=scene.ray_cast(graph,eye,direction.normalized(),distance=direction.length+.001)
        if not hit:
            return members is None
        if members is not None and obj in members:
            return True
        if obj in skip or not obj.visible_camera or obj.hide_render:
            eye=point+.0004*direction.normalized()
        else:
            key=obj,tuple(m.translation)
            if key not in blockers and obj.type=="MESH":
                blockers[key]=(m.inverted_safe(),BVHTree.FromObject(obj,graph))
            break
    return False


def record_stage(ensemble,graph):
    probes={}
    for player in ensemble.players:
        parent=next(o for o in bpy.context.scene.objects if o.instance_collection==player.group)
        for o in player.group.all_objects:
            if o.type not in ("MESH","CURVE") or o.hide_render:
                continue
            obj=o.evaluated_get(graph)
            m=parent.matrix_world @ obj.matrix_world
            name=player.part+("/instrument" if o in player.objects else "/player")
            probes.setdefault(name,[]).extend(tuple(m @ Vector(p)) for p in obj.bound_box)
    import itertools
    bounds={}
    for name,points in probes.items():
        low,high=np.min(points,axis=0),np.max(points,axis=0)
        bounds[name]=np.array(list(itertools.product(*[np.linspace(a,b,5) for a,b in zip(low,high)])))
    np.savez(ROOT/"marks.npz",**bounds)


@lru_cache(maxsize=1)
def marks():
    return dict(np.load(ROOT/"marks.npz"))


def inspect(view,f,cam,ensemble,skip=()):
    scene=bpy.context.scene
    graph=bpy.context.evaluated_depsgraph_get()
    blockers.clear()
    record=dict(edit=band.edit_frame(view,f),visible=[],bounds=[],rays=0)
    proj=cam.calc_matrix_camera(graph,x=1920,y=1080) @ cam.matrix_world.inverted()
    if ensemble:
        if view in ("d_band","p_band"):
            record_stage(ensemble,graph)
        for player in ensemble.players:
            root=next(o for o in scene.objects if o.instance_collection==player.group)
            if root.hide_render:
                continue
            for body in (True,False):
                name=player.part+("/player" if body else "/instrument")
                parts={o for o in player.group.all_objects if o.type in ("MESH","CURVE") and
                       not o.hide_render and (o not in player.objects or o.name.startswith(("Bias skirt","Pinned bun")))==body}
                # On a moving camera try the last clear vertex first, with
                # this frame's evaluated coordinates and a fresh ray.
                previous,vertex=last_vertex.get(name,(None,0))
                def priority(obj):
                    first=obj.name.startswith(("Bell","Traps","Carved","Bongos","Bias skirt","Human.male","Key"))
                    return (obj.name!=previous,not first,obj.name)
                for o in sorted(parts,key=priority):
                    obj=o.evaluated_get(graph)
                    world=root.matrix_world @ obj.matrix_world
                    clip=np.array(proj @ world)
                    test=candidates(np.array(obj.bound_box),clip)
                    if not test.any(0).all():
                        # A wide object can cover the view with no corner inside.
                        bounds=np.array(obj.bound_box) @ clip[:,:3].T+clip[:,3]
                        if ((bounds[:,:3]>bounds[:,3:]).all(0) | (bounds[:,:3]<-bounds[:,3:]).all(0)).any():
                            continue
                    if name not in record["bounds"]:
                        record["bounds"].append(name)
                    if o.name==previous and obj.type=="MESH" and vertex<len(obj.data.vertices):
                        v=obj.data.vertices[vertex].co
                        if candidates(np.asarray([v]),clip).all():
                            record["rays"]+=1
                            if sightline(scene,graph,cam,world @ v,parts,skip):
                                record["visible"].append(name)
                                break
                    mesh=obj.to_mesh()
                    vertices=np.empty(len(mesh.vertices)*3,dtype=np.float32)
                    mesh.vertices.foreach_get("co",vertices)
                    obj.to_mesh_clear()
                    vertices=vertices.reshape(-1,3)
                    within=np.flatnonzero(candidates(vertices,clip).all(1))
                    for index in within[::max(1,len(within)//36)]:
                        v=vertices[index]
                        record["rays"]+=1
                        if sightline(scene,graph,cam,world @ Vector(v),parts,skip):
                            last_vertex[name]=o.name,int(index)
                            record["visible"].append(name)
                            break
                    if name in record["visible"]:
                        break
    else:
        record["unmounted"]=True
        # Supplement the absence check with a counterfactual. Record open
        # sightlines to the standard stage marks separately from what is
        # actually in these partial sets. Never add geometry to their renders.
        record["open_marks"]=[]
        for name,points in marks().items():
            within=points[candidates(points,np.asarray(proj)).all(1)]
            if len(within):
                record["bounds"].append(name)
                for idx in (len(within)//2,0,len(within)-1):
                    record["rays"]+=1
                    if sightline(scene,graph,cam,Vector(within[idx]),None,skip):
                        record["open_marks"].append(name)
                        break
    rows.setdefault(view,{})[f]=record
    if f==1 or f%40==0:
        print(view,f,record,flush=True)
    if f%40==0 or f==band.LENGTH.get(view,1):
        save(view)


def save(view):
    (ROOT/(view+".json")).write_text(json.dumps(rows[view]))


def other(view):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.materials()
    for module in ("gr_club_exit","gr_club_probe","gr_club_inserts","gr_people","gr_props","gr_club_evening"):
        sys.modules.pop(module,None)
    import gr_club_exit,gr_club_probe,gr_club_inserts
    leave.stage,probe.stage,inserts.sets=gr_club_exit,gr_club_probe,gr_club_inserts
    scene=bpy.context.scene
    scene.render.threads_mode="FIXED"
    scene.render.threads=16
    driver=(leave if view=="32" or view.startswith("e_") else
            inserts if view in inserts.LENGTH or view.startswith("c_") else probe)
    driver.setup(view,scene)
    ensemble=band.from_stage()
    resume=ROOT/(view+".json")
    if resume.exists() and "resume=1" in sys.argv:
        rows[view]={int(k):v for k,v in json.loads(resume.read_text()).items()}
    for f in range(len(rows.get(view,{}))+1,band.LENGTH.get(view,1)+1):
        scene.frame_set(f)
        band.perform(ensemble,view,f)
        cam=driver.camera(view,f)
        inspect(view,f,cam,ensemble)
        bpy.data.cameras.remove(cam.data,do_unlink=True)
    save(view)


def main():
    start=time.monotonic()
    args=dict(arg.split("=",1) for arg in sys.argv[sys.argv.index("--")+1:])
    for view in args["set"].split(","):
        if args.get("resume")=="1" and view!="room" and (ROOT/(view+".json")).exists():
            if len(json.loads((ROOT/(view+".json")).read_text()))==band.LENGTH.get(view,1):
                continue
        if view=="room":
            existing=Path("assets/gen/blender/m3/club").glob("*.png")
            views=",".join(sorted(set(p.stem if not p.stem.startswith("3_") else "3" for p in existing)))
            sys.argv.extend(("shot=d_band","out=scratch/band/check","views="+args.get("only",views)))
            def plate(name,f,cam,ensemble,skip):
                # 6 also has a separate performance in club_probe.py.
                if name=="6":
                    inspect("plate_6",f,cam,ensemble,skip)
                    rows["plate_6"][f]["edit"]=band.edit_frame("6",f)
                    if f==band.LENGTH["6"]:
                        save("plate_6")
                else:
                    inspect(name,f,cam,ensemble,skip)
            room.main(plate)
        else:
            other(view)
        print("Elapsed",time.monotonic()-start,flush=True)

try:
    main()
except BaseException:
    traceback.print_exc()
    sys.stderr.flush()
    sys.stdout.flush()
    os._exit(1)
sys.stdout.flush()
os._exit(0)

