"""CPU motion and contact measurements on the crowd. No render calls."""
import sys,os,traceback,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
from mathutils.bvhtree import BVHTree
import bpy
from club_crowd import cp,g,k
from gr_hand_check import angles

def measure(p,graph):
    skin=house.skin_points(p.skin,graph)
    def surface(parts):
        ids,polys=parts
        return BVHTree.FromPolygons(skin[ids],polys)
    hands=[surface(digit) for digit in p.digits]
    head=surface(p.face)
    def gap(i,b):
        return round(min((hit[3] for v in skin[p.ids[i]] if (hit:=b.find_nearest(v,.08))[0] is not None),default=.08)*1000,2)
    axis=p.chest.to_3x3().inverted()
    gap_vec=min(((h[3],axis@(h[0]-house.V(v))) for v in skin[p.ids[0]] if (h:=hands[1].find_nearest(v,.08))[0] is not None),default=(.08,[]),key=lambda q:q[0])
    return dict(diff=[round(x*1000,2) for x in gap_vec[1]],gap=gap(0,hands[1]),hits=len(hands[0].overlap(hands[1])),
                head=[gap(i,head) for i in range(2)],face_hits=[len(hand.overlap(head)) for hand in hands])

def table():
    from gr_seated_hands import Seated
    import numpy as np
    house.dining.guest("Listen")
    c=bpy.data.collections["Listen"]
    g.place("Listen",(0,0,0))
    bpy.context.view_layer.update()
    p=Seated(next(o for o in c.all_objects if o.type=='ARMATURE'),"Listen",c)
    p.pose(135)
    for m in p.skin.modifiers:
        if m.type=='SUBSURF':m.show_viewport=False
    graph=bpy.context.evaluated_depsgraph_get()
    graph.update()
    ids=checks.hand_ids(p,graph)[1]
    groups={v.index for v in p.suit.vertex_groups if v.name.split(':')[-1] in ('LeftArm','LeftForeArm','LeftHand')}
    sleeve_ids=[v.index for v in p.suit.evaluated_get(graph).data.vertices if any(w.group in groups and w.weight>.4 for w in v.groups)]
    for shot,xy,yaw,start in [('35',(.388,-.901),.32,135),('25',(.357,-.655),.445,73)]:
        centre=(house.Matrix.Rotation(-yaw,3,'Z')@house.V((*xy,0))).xy
        heights=[]
        sleeve=[]
        for f in range(start-17,start+20):
            p.pose(f,shot=shot)
            graph.update()
            hand=house.skin_points(p.skin,graph)[ids]
            z=hand[np.linalg.norm(hand[:,:2]-np.asarray(centre),axis=1)<.444,2]
            suit=house.skin_points(p.suit,graph)[sleeve_ids]
            cuff=suit[(np.linalg.norm(suit[:,:2]-np.asarray(centre),axis=1)<.444)&(suit[:,0]>0)]
            if len(cuff):sleeve.append(float(cuff[:,2].min()))
            if f==start:print('anchor',shot,p.moved['LeftForeArm']@p.at('LeftForeArm'),p.moved['LeftHand']@p.at('LeftHand'))
            heights.append(float(z.min()) if len(z) else 1.)
        print('Height',shot,min(heights),max(heights),'sleeve',min(sleeve,default=None),flush=True)

def run(opts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.current=None
    g.rng.seed(g.seed)
    g.materials()
    global house,checks
    import gr_house_call as house
    import gr_house_check as checks
    if opts.get('table'):return table()
    house.dining.stock('Chair')
    people=house.cast(set(map(int,opts['roles'].split(','))) if 'roles' in opts else None)
    for p in people:
        for o in p.collection.all_objects:
            if o and o.type!='ARMATURE' and o!=p.skin:o.hide_viewport=True
        for m in p.skin.modifiers:
            if m.type=='SUBSURF':m.show_viewport=False
    graph=bpy.context.evaluated_depsgraph_get()
    graph.update()
    for p in people:p.ids=checks.hand_ids(p,graph)
    if opts.get('fit'):
        from gr_crowd_arms import CONTACT,play
        limits={p.number:[.03,.065] for p in people}
        for p in people:
            p.cue('51')
            p.pose(27)
            p.action={'clap':1.}
        for _ in range(10):
            for p in people:
                CONTACT[p.number]=sum(limits[p.number])/2
                play(p,27,0,0,0)
            graph.update()
            for p in people:
                limits[p.number][int(not measure(p,graph)['hits'])]=CONTACT[p.number]
        print('Fit', {n:round(hi+.00019,5) for n,(lo,hi) in limits.items()},flush=True)
        return
    for view in opts['views'].split(','):
        s='51' if view.startswith('51') else view
        for p in people:p.cue(s)
        a,b={'51a':(1,61),'51b':(295,387)}.get(view,(1,cp.voice.SHOTS[s]['frames']))
        log={}
        for f in range(a,b+1):
            for p in people:p.pose(f)
            graph.update()
            rows=log[f]={}
            for p in people:
                if s=='33' and p.prev and f==1:
                    for joint,m in p.outgoing.items():
                        assert max(abs(e) for line in (p.bones[joint].matrix_basis-m) for e in line)<1.e-5
                row=rows[p.number]=dict(gesture=p.action,beat=p.beat)
                for side in house.SIDES:
                    points=[p.rig.matrix_world@p.bones[side+n].head for n in ('Arm','ForeArm','Hand','HandMiddle3')]
                    row[side]=dict(joints=[list(pt) for pt in points],wrist=angles(p.bones,side)['wrist'])
                if opts.get('mesh')!='none' and (opts.get('mesh')=='full' or p.number in (6,7,16,17,18,19,20,21) or
                        any(p.action.get(n,0)>.95 for n in ('cup','call','clap')) and p.beat==round(p.beat)):
                    row.update(measure(p,graph))
        out=k.ROOT/'scratch/arms'/opts.get('job','check')
        out.mkdir(parents=True,exist_ok=True)
        (out/(view+'.json')).write_text(json.dumps(log,separators=(',',':')))
        print(view,len(people),len(log),flush=True)

if __name__=='__main__':
    try:run(dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]))
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
