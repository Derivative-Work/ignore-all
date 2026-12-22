"""Band audit. -- part=vibes [start=0 count=...] checks consecutive edit frames.
Use the original armature modifiers including the MPFB face masks. Triangulate
only the hands for BVH, and move them into each obstacle's original frame.
"""
import sys, os, traceback, time, json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ("lib",".","ep")]
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
import gr_band as band
import gr_kit as g


def coords(mesh, matrix):
    v=np.empty(3*len(mesh.vertices),np.float32)
    mesh.vertices.foreach_get("co",v)
    return transform(v.reshape(-1,3),matrix)


def transform(xyz,m):
    mat=np.asarray(m)
    return xyz @ mat[:3,:3].T + mat[:3,3]


def faces(mesh):
    a=np.empty(3*len(mesh.loop_triangles),np.int32)
    mesh.loop_triangles.foreach_get("vertices",a)
    return a.reshape(-1,3)


class Geometry:
    def __init__(self,player):
        self.player=player
        graph=bpy.context.evaluated_depsgraph_get()
        self.body=next(o for o in player.group.all_objects if o.name.startswith("Human.") and o.name.split(".")[1].isdigit())
        obj=self.body.evaluated_get(graph)
        mesh=obj.data
        names={g.index:g.name.split(":")[-1] for g in obj.vertex_groups}
        groups=[next((names[w.group] for w in v.groups if "Hand" in names.get(w.group,"") and w.weight>.24),"") for v in mesh.vertices]
        triangles=faces(mesh)
        self.regions={}
        for side in band.SIDES:
            mask=np.array([n.startswith(side+"Hand") for n in groups])
            selected=triangles[mask[triangles].all(axis=1)]
            ids,order=np.unique(selected.ravel(),return_inverse=True)
            print(side,len(ids),mask.sum())
            assert len(ids)>50
            self.regions[side]=(ids,order.reshape(-1,3).tolist())
        self.obstacles=[]
        for o in player.objects:
            if o in getattr(player,"tools",[]) or o.name.startswith(("Bias skirt","Pinned bun")):
                continue
            obj=o.evaluated_get(graph)
            mesh=obj.to_mesh()
            points=coords(mesh,obj.matrix_world)
            tree=BVHTree.FromPolygons(points.tolist(),faces(mesh).tolist(),all_triangles=True)
            self.obstacles.append((o,tree,points.min(0),points.max(0)))
            obj.to_mesh_clear()

    def clearance(self, side, hand, triangles, values, graph):
        """Physical contact measurements, independent of onset scheduling."""
        p=self.player
        i=band.SIDES.index(side)
        if p.part=="vibes":
            ball=p.heads[i].evaluated_get(graph).matrix_world.translation
            values[side+" bar distance"]=min(tree.find_nearest(ball)[3]
                for o,tree,_,_ in self.obstacles if o.name.startswith("Key"))-.026
        elif p.part=="bongos":
            for s,name in [(-1,"hi"),(1,"lo")]:
                # Distance to a closed disc, including lateral misses.
                radial=np.hypot(hand[:,0]-.116*s,hand[:,1]+.485)
                values[side+" "+name]=np.hypot(np.maximum(radial-.1-.011*s,0),hand[:,2]-1.021).min()
        elif p.part=="bass":
            string=p.objects[-4]
            rock=p.held[string]
            xyz=transform(hand,p.yaw.inverted() @ rock.inverted())
            # Closest skinned sample on the outer gut, after pin rotation.
            z=xyz[:,2]
            t=(z-.629)/.981
            dx=xyz[:,0]-(.171+(.237-.043*1.61-.0156-.171)*t)
            dy=xyz[:,1]-(-.436+.091*t)
            values[side+" gut"]=np.hypot(dx,dy).min()-.0014
            if side=="Left":
                values["stop"]=min(np.hypot(dx-.016*j*(1-.35*t),dy).min()-.0014 for j in range(4))
        elif p.part=="trumpet" and not i:
            tree=BVHTree.FromPolygons(hand.tolist(),triangles,all_triangles=True)
            for j,digit in enumerate(p.FINGERS):
                button=p.objects[8+3*j]
                cap=button.evaluated_get(graph).matrix_world.translation
                top=cap+p.held[button].to_3x3() @ (band.Z*.0025)
                values[digit+" pad"]=tree.find_nearest(top)[3]
        elif p.part=="drums":
            tree=next(tree for o,tree,a,b in self.obstacles if o.name.startswith("Traps"))
            wires=p.tools[28*i+1:28*i+28]
            distances=[]
            for o in wires:
                wire=o.evaluated_get(graph)
                # Rod length is baked into this mesh's local Z axis.
                point=wire.matrix_world @ V((0,0,max(b[2] for b in wire.bound_box)))
                distances.append(tree.find_nearest(point)[3])
            values[side+" brush"]=min(distances)

    def frame(self,graph):
        p=self.player
        obj=self.body.evaluated_get(graph)
        verts=coords(obj.data,obj.matrix_world)
        rig=p.rig.evaluated_get(graph)
        contacts={}
        values={}
        for side,(ids,triangles) in self.regions.items():
            hand=verts[ids]
            self.clearance(side,hand,triangles,values,graph)
            wrist=side+"Hand"
            bone=rig.pose.bones[p.bones[wrist].name]
            target=p.moved[wrist] @ p.at(wrist)
            values[side+" wrist error"]=(rig.matrix_world @ bone.head-target).length
            values[side+" lowest"]=hand[:,2].min()
            foot=side+"Foot"
            ankle=rig.matrix_world @ rig.pose.bones[p.bones[foot].name].matrix
            before=p.origin[foot]
            anchor=getattr(p,"anchor",{}).get(side,V((0,0,0)))
            # The step target is absolute, so drift on the new foot mark is
            # measured as strictly as on the original mark.
            offset=V(p.metrics.get(side+" step",(0,0,0)))
            values[side+" foot slide"]=(ankle @ anchor-before @ anchor-offset).length
            cache={}
            for o,obstacle,lo,hi in self.obstacles:
                motion=p.held.get(o)
                if id(motion) not in cache:
                    points=transform(hand,motion.inverted()) if motion else hand
                    cache[id(motion)]=[points,points.min(0),points.max(0),None]
                entry=cache[id(motion)]
                points,a,b,tree=entry
                if (a>hi).any() or (b<lo).any():
                    continue
                if not tree:
                    tree=entry[3]=BVHTree.FromPolygons(points.tolist(),triangles,all_triangles=True)
                pairs=tree.overlap(obstacle)
                if pairs:
                    contacts[side+" "+o.name]=len(pairs)
        return dict(overlaps=contacts,**values,**p.metrics)


def main():
    args=dict(a.split("=",1) for a in sys.argv[sys.argv.index("--")+1:])
    first=int(args.get("start",0))
    last=first+int(args.get("count",band.MUSIC["n_frames"]-first))
    frames=range(first,last)
    if "picks" in args:
        frames=sorted(set(int(f) for f in args["picks"].split(",")))
    part=args["part"]
    scene=bpy.context.scene
    scene.render.threads_mode="FIXED"
    scene.render.threads=16
    with bpy.data.libraries.load(str(g.library)) as (_,data):
        data.collections=[band.NAMES[part]]
    g.place(band.NAMES[part],(0,0,0))
    p=band.ensemble([part],args.get("band","v1")).players[0]
    if args.get("band")=="v2":
        # Leave the skin with its original subdivision and masks. Updating
        # coats or hair in the depsgraph cannot change the hand triangles.
        for child in p.group.children:
            for obj in list(child.objects):
                if obj.type=="MESH" and not obj.name.split(".")[1].isdigit():
                    child.objects.unlink(obj)
        bpy.context.view_layer.update()
    check=Geometry(p)
    folder=Path(args.get("out","scratch/band/check"))
    folder.mkdir(exist_ok=True,parents=True)
    cache=folder/(part+".partial")
    samples={}
    if args.get("refresh")=="footwork":
        # Weight uses a symmetric 9-frame filter. Include the longest
        # follow-through response as well as both planted approaches.
        assert part=="vibes" and args.get("band")=="v2"
        previous=json.loads((folder/"vibes.json").read_text())
        assert len(previous)==band.MUSIC["n_frames"]
        changed=set()
        for key,row in previous.items():
            j=int(key)
            for side,(offset,height) in p.steps.items():
                if row[side+" step"]!=[offset[j],0.,height[j]]:
                    changed.update(range(max(0,j-10),min(len(previous),j+50)))
        frames=sorted(changed)
        samples={int(f):d for f,d in previous.items() if int(f) not in changed}
        print("Rechecking footwork",len(changed),"frames")
    if args.get("refresh")=="transfers":
        # The added arc is multiplied by 4*r*(1-r) in brush(). At the
        # endpoints, both the scored position and the fan angle are identical.
        assert part=="drums" and args.get("band")=="v2"
        previous=json.loads((folder/"drums.json").read_text())
        frames=[int(f) for f,r in enumerate(p.transfer) if 0<r<1]
        changed=set(frames)
        samples={int(f):d for f,d in previous.items() if int(f) not in changed}
        assert len(samples)+len(changed)==band.MUSIC["n_frames"]
    if args.get("refresh")=="holds":
        assert args.get("band","v1")=="v1", "v2 breathes through holds"
        # Only the general rests changed. Re-evaluate their actual fixed
        # poses and retain the measured moving frames from the full pass.
        originals=json.loads((folder/(part+".json")).read_text())
        samples={int(f):v for f,v in originals.items() if int(f) not in band.HOLDS}
        frames=sorted(band.HOLDS)
    if args.get("resume") and cache.exists():
        samples={int(f):v for f,v in json.loads(cache.read_text()).items()}
    t=time.monotonic()
    held={}
    for f in frames:
        if f in samples:
            continue
        if args.get("refresh")=="holds" and band.HOLDS[f] in held:
            samples[f]=held[band.HOLDS[f]]
            continue
        p.pose(f)
        graph=bpy.context.evaluated_depsgraph_get()
        samples[f]=check.frame(graph)
        if args.get("refresh")=="holds":
            held[band.HOLDS[f]]=samples[f]
        if (f-first+1)%100==0:
            print(part,f,round(time.monotonic()-t,3),flush=True)
        if args.get("resume") and (f-first+1)%500==0:
            cache.write_text(json.dumps(dict(sorted(samples.items())),default=float))
    cache.write_text(json.dumps(dict(sorted(samples.items())),default=float))
    cache.replace(folder/(part+".json"))
    print(part,"checked",len(samples),round(time.monotonic()-t,3))

try:
    main()
except BaseException:
    traceback.print_exc()
    sys.stderr.flush()
    sys.stdout.flush()
    os._exit(1)
sys.stdout.flush()
os._exit(0)

