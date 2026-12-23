"""Separate house look and crowd control renders. No plate output.
views=14,15a,33,51a or views=51b or views=35. frames=1:61 for 51a.
mode=beauty|guides|all. Use out=scratch/... for lower resolution proofs.
"""
import sys,os,shutil,time,traceback
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy

from club_crowd import Reverse,cp,k,g
from people_look import record

KEYS={'14':32,'15a':45,'33':43,'35':135,'51a':1,'51b':295}
RANGES={'14':(1.39,9.9),'51a':(.81,8.65),'51b':(2.85,8.95)}

def bridge(opts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.current=None
    g.rng.seed(g.seed)
    g.materials()
    sc=bpy.context.scene
    cp.prepare(sc,opts['device'])
    import club_inserts as ci
    import gr_club_inserts as sets
    import gr_hybrid as look
    ci.sets=sets
    # Match the dyes of the same featured figures at the ringside tables.
    for name,tone in [('Call','royal'),('Toast','midnight'),('Listen','ink')]:
        num,_,*rest=sets.GUESTS[name]
        sets.GUESTS[name]=(num,tone,*rest)
    ci.setup('35',sc)
    sc.frame_set(KEYS['35'])
    sc.camera=ci.camera('35',KEYS['35'])
    look.show(sc,True)
    for name,role in [('Watch',6),('Listen',17),('Toast',16),('Call',18)]:
        look.tailor(bpy.data.collections[name],sets.GUESTS[name][0],role)
        from types import SimpleNamespace
        rig=next(o for o in bpy.data.collections[name].all_objects if o.type=="ARMATURE")
        bones={b.name.split(":")[-1]:b for b in rig.pose.bones}
        side="Left" if name=="Toast" else "Right"
        look.fingers(SimpleNamespace(bones=bones,base={n:b.matrix_basis.copy() for n,b in bones.items()},
                     accent=side,palm="Left" if side=="Right" else "Right",glass=name=="Toast",phase=role))
    return sc

def run(opts):
    out=Path(opts['out']).resolve()
    proof=out.is_relative_to(k.ROOT/'scratch')
    assert proof or out==k.ROOT/'assets/gen/blender/m4/hybrid'
    assert opts['device']=='gpu'
    views=opts['views'].split(',')
    assert set(views)<=set(KEYS)
    assert len(views)==1 or not {'51b','35'}.intersection(views)
    tmp=k.ROOT/'scratch/hybrid'/opts['job']
    tmp.mkdir(parents=True,exist_ok=True)
    measures=tmp/'measure'
    measures.mkdir(exist_ok=True)
    begin=time.time()
    take=None
    if views==['35']:
        scene=bridge(opts)
    else:
        take=Reverse(opts)
        import gr_hybrid as look
        scene=take.scene
        ids=look.build(take,'51b' in views)
        look.show(scene)
    scene.cycles.adaptive_threshold=.026
    print('BUILD',round(time.time()-begin,2),flush=True)
    def pose(view,f):
        if take:
            shot='51' if view.startswith('51') else view
            if getattr(take,'s',None)!=shot:take.cue(shot)
            take.pose(f)
            assert take.angle==view
            if view in ('14','15a','33'):
                look.point(take.people[18])
            look.cast.focus(take,'51' if view=='51a' else view)
            bpy.context.view_layer.update()
    def frames(view):
        if 'frames' not in opts:return [KEYS[view]]
        assert view=='51a'
        a,b=map(int,opts['frames'].split(':'))
        assert 1<=a<=b<=61
        return range(a,b+1)
    mode=opts.get('mode','all')
    if mode!='guides':
        for view in views:
            folder=out/view/'beauty'
            folder.mkdir(parents=True,exist_ok=True)
            for f in frames(view):
                name=f'{view}_{f:03}'
                pose(view,f)
                record(scene,name,opts,folder)
                shutil.move(folder/(name+'.json'),measures/(name+'.json'))
    if mode!='beauty' and take:
        from gr_hybrid_mattes import Mattes
        masks=Mattes(scene,ids,tmp)
        for view in views:
            if view not in RANGES: continue
            for f in frames(view):
                pose(view,f)
                masks.frame(out/view,view,f,RANGES[view],opts)
            masks.save(out/view,view,RANGES[view],opts)

if __name__=='__main__':
    try:
        run(dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]))
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
