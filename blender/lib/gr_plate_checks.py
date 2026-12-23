"""Measured plate clearances. Compare evaluated mesh surfaces in set coordinates."""
import json
from collections import Counter
import bpy
from mathutils import Vector as V
from check_club import Collider, bounds, intersects, mates


def geometry(take,graph):
    moving, scenery=[],[]
    volume=[(-3,1.7),(.81,4.14),(.38,2.5)]
    for ins in graph.object_instances:
        o=ins.object
        if o.type not in ('CURVE','MESH','FONT') or o.hide_render or not o.visible_camera:
            continue
        if ins.is_instance and (ins.parent.original==o.original or ins.parent.hide_render):
            continue
        if o.name.startswith(('Softbox','Haze','Silver return','Spill receiver','Beam')):
            continue
        c=Collider(ins)
        if c.object in take.actor.parts:
            c.group='actor'
            c.flexible=True
        if c.object in getattr(take,'timepiece',[]):
            c.group='watch'
        if o.parent and (o.parent.name=='Reservation' or o.name.startswith('Seat card')):
            c.group='card'
        if c.group!='set':
            moving.append(c)
        elif intersects(c.box,volume):
            scenery.append(c)
    for obj in scenery:
        obj.update(graph)
    return moving,scenery


def inspect(take,out,frames):
    report={}
    cache={}
    counts=Counter()
    for f in frames:
        take.pose(f,True)
        graph=bpy.context.evaluated_depsgraph_get()
        if take.insert not in cache:
            cache[take.insert]=geometry(take,graph)
        active,site=cache[take.insert]
        for c in active:
            c.update(graph)
        hits={}
        for j,c in enumerate(active):
            for other in active[:j]+site:
                if not intersects(c.box,other.box) or mates(c,other):
                    continue
                overlap=c.mesh(graph).overlap(other.mesh(graph))
                if overlap:
                    tag=c.name+' / '+other.name
                    hits[tag]=len(overlap)
                    counts[tag]+=1
        soles=[c.box[2][0] for c in active if "shoes03" in c.name]
        record=dict(overlaps=hits,sole_z=min(soles) if soles else None,reach_m=take.actor.metrics.copy())
        if take.rig:
            iris=bpy.data.objects['probe.iris'].matrix_world
            record['iris']=list(iris.translation)
            record['probe']=list(take.rig.location)
            if take.insert:
                target=take.watch_centre if take.s=='51' else take.actor.finger('Right','Middle')
                direction=(target-iris.translation).normalized()
                axis=(iris.to_3x3() @ V((0,0,1))).normalized()
                record['aim_error_mrad']=1000*axis.cross(direction).length
        if take.s=='51' and take.insert:
            # Sample the surface of the first free chain link against her grip.
            hand=next(c for c in active if c.object==take.actor.skin)
            link=max((o for o in active if o.group=='watch'),key=lambda o:o.matrix.translation.z)
            tree=hand.mesh(graph)
            ring=link.object.evaluated_get(graph)
            mesh=ring.to_mesh()
            record['link_gap_mm']=1000*min(tree.find_nearest(link.matrix@v.co)[3] for v in mesh.vertices)
            ring.to_mesh_clear()
        if take.s=='36' and 24<=f<=38:
            skin=next(c for c in active if c.object==take.actor.skin)
            mic=[o for o in site if o.name.startswith('Mic/Crown')]
            peak=max(o.box[2][1] for o in mic)
            record['crown_m']=peak
            record['tip_distance_mm']=1000*skin.mesh(graph).find_nearest((-.32,3.18,peak))[3]
        if f in take.keys:
            take.record(f)
        report[f]=record
        if f%50==0:
            print('Checked',take.s,f,flush=True)
    take.save(out)
    (out/'geometry.json').write_text(json.dumps(report,indent=1))
    print(take.s,len(report),'frames',len(counts),'pairs',counts.most_common(12),flush=True)

