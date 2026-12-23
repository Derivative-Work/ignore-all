"""Evaluate the audience in local set metres, then check against the support surfaces."""
from mathutils.bvhtree import BVHTree
import numpy as np
import bpy,json,time
from gr_house_call import skin_points,world,SIDES
from collections import defaultdict

def hand_ids(p,graph):
    groups={w.index:w.name.split(':')[-1] for w in p.skin.vertex_groups}
    mesh=p.skin.evaluated_get(graph).data
    head={v.index for v in mesh.vertices if any(w.weight>.49 and groups.get(w.group)=="Head" for w in v.groups)}
    ids=[np.array([v.index for v in mesh.vertices if any(
                  w.weight>.49 and groups.get(w.group,"").startswith(side+'Hand') for w in v.groups)])
            for side in SIDES]
    def isolate(verts):
        polys=[tuple(f.vertices) for f in mesh.polygons if f.vertices[0] in verts]
        ix=sorted(set(v for f in polys for v in f))
        lookup={v:i for i,v in enumerate(ix)}
        return np.array(ix),[tuple(lookup[v] for v in f) for f in polys]
    p.face=isolate(head)
    p.digits=[isolate(set(i)) for i in ids]
    return ids


def stats(p,graph):
    # Collect hand vertices from the pre-subdivision topology. Isolate
    # the actual digits (the armature modifier comes before the contour).
    if not hasattr(p,'ids'):
        p.ids=hand_ids(p,graph)
    skin=skin_points(p.skin,graph)
    centre=np.array(p.table)
    report=dict(jaw=round(p.vowel.value,3),stand=round(p.up_now,3),
                brace=round(p.load,3),extension_mm=round(max(p.metrics.values())*1000,1))
    foot=[]
    face=skin[p.face[0]]
    for side,ids,(indices,faces) in zip(SIDES,p.ids,p.digits):
        hand=skin[ids]
        if (hand.min(axis=0)<face.max(axis=0)).all() and (hand.max(axis=0)>face.min(axis=0)).all():
            head_tree=BVHTree.FromPolygons(face,p.face[1])
            hits=head_tree.overlap(BVHTree.FromPolygons(skin[indices],faces))
            if hits:
                report[side+'_cheek']=len(hits)
        d=np.linalg.norm(hand[:,:2]-centre[:2],axis=1)
        dz=hand[:,2]-p.top
        pad=d < p.radius-.002
        under=(dz<-.0015)&(dz>-.064)&pad
        if under.any():
            report[side+'_panel_mm']=round(float(1000*dz[under].min()),2)
        if side==p.palm and p.load>.999:
            report['contact_mm']=round(float(1000*np.min(dz[pad])),2) if pad.any() else None
        if p.glass and side==p.accent:
            obj=next(o for o,_ in p.glass if o.name.startswith('Champagne coupe'))
            pts=hand-np.array(obj.location)
            if not hasattr(p,'stem_report'):
                d=pts[(pts[:,2]>.014)&(pts[:,2]<.084)]
                contact=d[np.argmin(np.linalg.norm(d[:,:2],axis=1))]
                print('Stem',p.number,contact,flush=True)
                p.stem_report=True
            h=pts[:,2]
            r=np.linalg.norm(pts[:,:2],axis=1)
            stem=r[(h>.014)&(h<.084)]
            report['stem_mm']=round(float(1000*min(stem)-3),2) if len(stem) else None
            bowl=(h>.09)&(h<.135)&(r<np.interp(h,[.09,.096,.108,.122,.135],[.009,.028,.045,.054,.056]))
            report['inside_bowl']=int(bowl.sum())
        foot.append((p.rig.matrix_world@p.bones[side+'Foot'].head-p.at(side+'Foot')).length)
    report['ankle_mm']=round(max(foot)*1000,3)
    clothed=skin_points(p.suit,graph)
    if p.chair:
        q=world(clothed,p.chair.matrix_world.inverted()@p.world)
        pad=(abs(q[:,0])<.231)&(abs(q[:,1])<.2)&(q[:,2]>.41)
        if pad.any():
            report['seat_mm']=round(float(1000*(min(q[pad,2])-.512)),2)
        back=(abs(q[:,0])<.223)&(abs(q[:,1]+.26)<.038)&(abs(q[:,2]-.86)<.129)
        if back.any():
            report['back']=int(back.sum())
        report['glide_mm']=round(1000*p.chair.location.z,2)
    elif p.up_now<.15:
        x,y,z=p.seat
        q=world(clothed,p.world)
        centre=min([(-2.36,-1.29),(-2.36,-3.82),(2.36,-1.29),(2.36,-3.82),
                    (-5.31,-1.29),(-5.31,-3.82),(5.31,-1.29),(5.31,-3.82)],
                   key=lambda t:(t[0]-x)**2+(t[1]-y)**2)
        r=np.linalg.norm(q[:,:2]-centre,axis=1)
        pad=(r>.627)&(r<1.01)&(q[:,2]>z+.36)
        if pad.any():
            report['seat_mm']=round(float(1000*(min(q[pad,2])-z-.47)),2)
    return report

def audit(take,out,frames):
    log={}
    maxima=defaultdict(list)
    before=time.monotonic()
    for p in take.people:
        for m in p.skin.modifiers:
            if m.type=='SUBSURF':
                m.show_viewport=False
    for f in frames:
        take.pose(f,True)
        graph=bpy.context.evaluated_depsgraph_get()
        frame=log[f]={}
        for p in take.people:
            line=frame[p.number]=stats(p,graph)
            for key,val in line.items():
                if val is not None:
                    maxima[key].append((val,f,p.number))
        if f%25==0:
            print('Checked',take.s,f,round(time.monotonic()-before,2),flush=True)
    for key,values in maxima.items():
        print(take.s,key,len(values),min(values),max(values),flush=True)
    (out/'check.json').write_text(json.dumps(log,separators=(',',':')))

