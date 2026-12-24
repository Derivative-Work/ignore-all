"""Separate house look and crowd control renders. No plate output.
views=14,15a,33,51a or views=51b or views=51c,51d,51e. Other views singly.
Production defaults to full local intervals. Resume with the same job name.
mode=beauty|guides|all. Use out=scratch/... for lower resolution proofs.
"""
import sys,os,shutil,time,traceback
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy,json
import gr_show_skin as skin

from club_crowd import Reverse,cp,k,g
from people_look import record

KEYS={'14':32,'15a':45,'33':43,'35':135,'51a':1,'51b':295}
RANGES={'15a':(.97,9.7),'33':(1.02,12.7),'14':(1.39,9.9),'51a':(.81,8.65),'51b':(2.85,8.95)}

KEYS.update({'3':1,'5':23,'6':35,'7':64,'22':51,'25':73,'32':40,'54':189,'55':8,
             '15b':50,'51c':62,'51d':201,'51e':388})
RANGES.update({'3':(.68,13.),'5':(.47,8.9),'6':(.68,9.),'7':(3.1,9.7),'22':(.72,7.1),
               '25':(1.19,9.5),'32':(1.15,11.5),'35':(1.88,9.8),'54':(.48,6.6),'55':(.48,6.6),
               '15b':(.91,4.9),'51c':(.99,5.),'51d':(.99,5.),'51e':(.99,5.)})

def spans():
    result={s:(1,p['frames']) for s,p in cp.voice.SHOTS.items()}
    cuts=json.loads((k.ROOT/'assets/gen/blender/m4/plates/51/cuts.json').read_text())['cuts']
    names=iter(('51c','51d','51e'))
    for cut in cuts:
        if cut['subject'] in ('watch','crowd'):
            result[next(names) if cut['subject']=='watch' else cut['plate']]=(cut['first'],cut['last'])
    return result

def complete(p):
    if not p.exists() or p.stat().st_size<32:return False
    with p.open('rb') as f:
        f.seek(-8,2)
        return f.read()==bytes.fromhex('49454e44ae426082')

def run(opts):
    out=Path(opts['out']).resolve()
    proof=out.is_relative_to(k.ROOT/'scratch')
    assert proof or out==k.ROOT/'assets/gen/blender/m4/hybrid'
    assert opts['device']=='gpu'
    views=opts['views'].split(',')
    assert set(views)<=set(KEYS)
    assert len(views)==1 or set(views)<={'14','15a','33','51a'} or set(views)<={'51c','51d','51e'}
    tmp=k.ROOT/'scratch/hybrid'/opts['job']
    tmp.mkdir(parents=True,exist_ok=True)
    measures=tmp/'measure'
    measures.mkdir(exist_ok=True)
    begin=time.time()
    take=None
    if views[0] not in ('14','15a','33','51a','51b'):
        import gr_hybrid_scenes
        scene,ids,perform=gr_hybrid_scenes.prepare(opts,views)
    else:
        roles=None
        if proof and 'roles' in opts:
            roles=set(map(int,opts['roles'].split(',')))
        take=Reverse(opts,roles)
        import gr_hybrid as look
        scene=take.scene
        ids=look.build(take,'51b' in views)
        for p in take.people:skin.fit(p.collection,take.house.dining.GUESTS[p.code][0])
        skin.fit(ids[43][1],44)
        look.show(scene)
        if opts.get('extension')=='yes':
            # Cull the banks wholly outside each of the two fixed cones.
            # Keep the casting order, materials and furniture unchanged.
            keep={6,7,12,13} if views==['51b'] else set(range(6,10))|set(range(12,16))|{19,20,21}
            for patron in take.people:
                patron.instance.hide_render=patron.number not in keep
    limits=spans()
    if opts.get('extension')=='yes':
        limits.update({'51a':(62,77),'51b':(388,438)})
    scene.frame_end=max(limits[v][1] for v in views)
    scene.cycles.adaptive_threshold=.026
    print('BUILD',round(time.time()-begin,2),flush=True)
    def pose(view,f):
        if take:
            shot='51' if view.startswith('51') else view
            if getattr(take,'s',None)!=shot:take.cue(shot)
            take.pose(f)
            assert take.angle==view
            look.cast.focus(take,'51' if view=='51a' else view)
            bpy.context.view_layer.update()
            if opts.get('extension')=='yes' and mode!='guides':
                from gr_reprise_check import crowd
                crowd(take,f,measures)
        else:perform(view,f)
    def frames(view):
        if 'picks' in opts:
            return [int(n) for n in opts['picks'].split(',')]
        if not proof or opts.get('full')=='yes':
            a,b=limits[view]
        else:a=b=KEYS[view]
        if 'frames' in opts:a,b=map(int,opts['frames'].split(':'))
        assert limits[view][0]<=a<=b<=limits[view][1]
        return range(a,b+1)
    mode=opts.get('mode','all')
    if mode!='guides':
        for view in views:
            folder=out/view/'beauty'
            folder.mkdir(parents=True,exist_ok=True)
            for f in frames(view):
                name=f'{view}_{f:03}'
                if complete(folder/(name+'.png')) and (measures/(name+'.json')).exists():continue
                pose(view,f)
                if take and opts.get('audit')=='yes':
                    import gr_hand_check
                    gr_hand_check.record(take.people,f,measures)
                record(scene,name,opts,folder)
                shutil.move(folder/(name+'.json'),measures/(name+'.json'))
    if opts.get('studies')=='yes':
        assert take and proof and mode=='beauty'
        import gr_arm_study
        gr_arm_study.run(take,pose,opts,out,record,complete)
    if mode!='beauty':
        from gr_hybrid_mattes import Mattes
        masks=Mattes(scene,ids,tmp)
        for view in views:
            if view not in RANGES: continue
            for f in frames(view):
                name=f'{view}_{f:03}'
                done=measures/(name+'_guides.json')
                if done.exists() and all(complete(out/view/d/(name+'.png')) for d in ('depth','ids','people')):
                    visible=json.loads(done.read_text())['pixels']
                    masks.seen.setdefault(view,set()).update(i for i,n in masks.names.items() if n in visible)
                    continue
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
