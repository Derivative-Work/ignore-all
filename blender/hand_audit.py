"""CPU pose measurements only. No plate writes. Default out=scratch/hands.
test=actor,owner,seats,crowd. Run in the capped Blender process.
"""
import os,sys,json,traceback
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy
from mathutils.bvhtree import BVHTree
from types import SimpleNamespace
from club_crowd import cp,g,k
from gr_hand_check import angles,SIDES
import gr_seated_hands as seated

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.current=None
    g.materials()

def summary(who,rows,path):
    (path/(who+'.json')).write_text(json.dumps(rows,separators=(',',':')))
    worst=max((v['wrist'],f) for f,v in rows.items())
    span=[x for r in rows.values() for finger in r['curls'] for x in finger]
    print(who,len(rows),'peak bend',worst,'digit flexion',min(span),max(span),flush=True)

def actor(path):
    from gr_presenter import Presenter
    for shot,key in [('5','5'),('15b','15b'),('51','watch')]:
        if opts.get('shots') and shot not in opts['shots'].split(','):continue
        reset()
        *mark,yaw=cp.BLOCK[key]
        a=Presenter(mark,yaw,key!='5')
        take=SimpleNamespace(s=shot,actor=a,start=cp.voice.SHOTS[shot]['start_frame'],insert=key!='5')
        a.show(True,take.insert)
        record={}
        for f in range(1,cp.voice.SHOTS[shot]['frames']+1):
            if shot=='51' and not any(c['first']<=f<=c['last'] and c['plate'] in ('watch','lens') for c in cp.CUTS):
                continue
            cp.Take.performer(take,f)
            bpy.context.view_layer.update()
            for side in SIDES:
                data=record[str(f)+side]=angles(a.bones,side)
                if side=='Right' and key=='watch':
                    data['index']=(a.finger(side,'Index')-cp.PIN)[:]
                    data['thumb_tip']=(a.finger(side,'Thumb')-cp.PIN)[:]
                    tree=BVHTree.FromObject(a.skin,bpy.context.evaluated_depsgraph_get())
                    origin=a.skin.matrix_world.inverted()@cp.PIN
                    point,normal,_,d=tree.find_nearest(origin)
                    data['pin_mm']=round(1000*d*a.rig.scale.x,3)
                    data['pin_vector_mm']=[round(1000*v,2) for v in a.skin.matrix_world@point-cp.PIN]
                    data['inside']=(origin-point).dot(normal)<0
        summary('actor'+shot,record,path)

def owner(path):
    reset()
    import gr_club_exit as exit32
    import gr_house_check as checks
    person=exit32.Owner()
    exit32.table()
    person.skin=next(o for o in bpy.context.scene.objects if o.type=='MESH'
                     and len(o.data.vertices)==19158 and o.parent==person.rig)
    graph=bpy.context.evaluated_depsgraph_get()
    checks.hand_ids(person,graph)
    ids,faces=person.digits[checks.SIDES.index('Right')]
    plate=next(o for o in exit32.dishes.children if o.name.startswith('Saucer'))
    record={}
    for f in range(1,87):
        person.move(f)
        exit32.dishes.location=person.cup
        exit32.dishes.rotation_euler.z=person.cup_yaw
        bpy.context.view_layer.update()
        for side in SIDES:
            record[str(f)+side]=angles(person.bones,side)
        obj=plate.evaluated_get(graph)
        rim=BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],
                                 [p.vertices[:] for p in obj.data.polygons])
        skin=checks.skin_points(person.skin,graph)[ids]
        hand=BVHTree.FromPolygons(skin,faces)
        record[str(f)+'Right'].update(saucer_hits=len(hand.overlap(rim)),
             saucer_mm=round(1000*min(rim.find_nearest(v)[3] for v in skin),3))
    summary('exit',record,path)
    reset()
    with bpy.data.libraries.load(str(g.library)) as (_,data):
        data.collections=['Owner','Owner reverse']
    for c in data.collections:
        bpy.context.scene.collection.children.link(c)
        rig=next(o for o in c.all_objects if o.type=='ARMATURE')
        bones=seated.bones(rig)
        record={}
        for f in range(1,383):
            seated.owner(c,f)
            bpy.context.view_layer.update()
            for side in SIDES:record[str(f)+side]=angles(bones,side)
        summary(c.name,record,path)

def seats(path):
    reset()
    import gr_club_inserts as dining
    import gr_house_check as mesh
    from gr_house_call import skin_points
    for code in opts.get('seats',','.join(seated.SCORE)).split(','):
        dining.guest(code)
        c=bpy.data.collections[code]
        g.place(code,(0,0,0))
        bpy.context.view_layer.update()
        rig=next(o for o in c.all_objects if o.type=='ARMATURE')
        p=seated.Seated(rig,code,c)
        p.skin=next(o for o in c.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
        graph=bpy.context.evaluated_depsgraph_get()
        for o in list(c.all_objects):
            if o.type=='MESH' and o!=p.skin:o.hide_viewport=True
        for m in p.skin.modifiers:
            if m.type=='SUBSURF':m.show_viewport=False
        graph.update()
        ids=mesh.hand_ids(p,graph)
        record={}
        def contact():
            skin=skin_points(p.skin,graph)
            digit=[BVHTree.FromPolygons(skin[index],faces) for index,faces in p.digits]
            hits=len(digit[0].overlap(digit[1]))
            left=skin[ids[0]]
            gap=min((q[3] for v in left if (q:=digit[1].find_nearest(v,.024))[0] is not None),default=.024)
            return dict(hits=hits,gap_mm=round(gap*1e3,3))
        if opts.get('fit')=='yes' and code in seated.CLAPS:
            hit,period,_=seated.CLAPS[code]
            lo,hi=.015,.105
            for _ in range(13):
                mid=(lo+hi)/2
                seated.CLAPS[code]=hit,period,mid
                p.pose(hit)
                bpy.context.view_layer.update()
                if contact()['hits']:lo=mid
                else:hi=mid
            seated.CLAPS[code]=hit,period,round(hi+.00036,5)
            print('CLAP FIT',code,seated.CLAPS[code],flush=True)
        for f in range(1,301):
            p.pose(f)
            bpy.context.view_layer.update()
            for side in SIDES:
                record[str(f)+side]=angles(p.bones,side)
            if code in seated.CLAPS:
                record[str(f)+'Left'].update(contact())
        summary(code,record,path)
        for o in list(c.all_objects):o.hide_viewport=True


def crowd(path):
    # Only the actors are needed. Keep skin geometry during the rise for
    # hand to table tests on the same undisplaced topology as the club QA.
    reset()
    import gr_house_call as house
    import gr_house_check as checks
    import numpy as np
    house.dining.stock('Chair')
    people=house.cast()
    for p in people:
        for o in list(p.collection.all_objects):
            if o.type!='ARMATURE' and o!=p.skin:
                o.hide_viewport=True
        for m in p.skin.modifiers:
            if m.type=='SUBSURF':m.show_viewport=False
    graph=bpy.context.evaluated_depsgraph_get()
    graph.update()
    for p in people:p.ids=checks.hand_ids(p,graph)
    exit_record={}
    for f in range(1,87):
        for p in people[:6]:p.old.shout(f)
        graph.update()
        for p in people[:6]:
            for side in SIDES:
                exit_record[f'{f}:{p.number}:{side}']=angles(p.bones,side)
    summary('crowd32',exit_record,path)
    for shot in opts.get('shots','33,14,15a,51').split(','):
        for p in people:p.cue(shot)
        record={}
        from club_crowd import INTERVALS
        for a,b in INTERVALS.get(shot,[(1,cp.voice.SHOTS[shot]['frames'])]):
            if opts.get('rise')=='yes':b=min(b,53)
            for f in range(a,b+1):
                for p in people:p.pose(f)
                graph.update()
                for p in people:
                    skin=house.skin_points(p.skin,graph)
                    for side in SIDES:
                        data=record[f'{f}:{p.number}:{side}']=angles(p.bones,side)
                        ids=p.ids[house.SIDES.index(side)]
                        hand=skin[ids]
                        d=np.linalg.norm(hand[:,:2]-np.array(p.table)[:2],axis=1)
                        dz=hand[d<p.radius-.002,2]-p.top
                        if len(dz)>0:
                            data['table_mm']=round(float(1000*min(dz)),2)
                        data['load']=round(p.load,4) if side==p.palm else 0
                        if side==p.accent and p.glass:
                            pts=hand-np.array(next(o.location for o,_ in p.glass if o.name.startswith('Champagne coupe')))
                            h=pts[:,2]
                            r=np.linalg.norm(pts[:,:2],axis=1)
                            stem=r[(h>.014)&(h<.084)]
                            data['stem_mm']=round(float(min(stem)*1000-3),2) if len(stem) else None
                            data['in_bowl']=int(((h>.09)&(h<.135)&(r<np.interp(h,[.09,.096,.108,.122,.135],[.009,.028,.045,.054,.056]))).sum())
                        face=skin[p.face[0]]
                        if (hand.min(0)<face.max(0)).all() and (hand.max(0)>face.min(0)).all():
                            indices,faces=p.digits[house.SIDES.index(side)]
                            hits=BVHTree.FromPolygons(face,p.face[1]).overlap(BVHTree.FromPolygons(skin[indices],faces))
                            if hits:data['cheek']=len(hits)
                if f==1 and shot=='33':
                    for p in people[:6]:
                        for name,wanted in p.outgoing.items():
                            assert max(abs(x) for row in (p.bones[name].matrix_basis-wanted) for x in row)<1e-5
                if f%25==0:print('Measured',shot,f,flush=True)
        summary('crowd'+shot,record,path)

if __name__=='__main__':
    try:
        opts=dict(arg.split('=',1) for arg in sys.argv[sys.argv.index('--')+1:])
        dest=Path(opts.get('out','scratch/hands')).resolve()
        assert dest.is_relative_to(k.ROOT/'scratch')
        dest.mkdir(parents=True,exist_ok=True)
        for name in opts['test'].split(','):
            # Direct material imports belong to a single Blender file.
            for module in ('gr_house_call','gr_house_check','gr_club_inserts','gr_club_exit','gr_club_evening','gr_people','gr_props','gr_club_probe'):
                sys.modules.pop(module,None)
            {'owner':owner,'actor':actor,'seats':seats,'crowd':crowd}[name](dest)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)

