"""Isolated look comparison. Does not save a plate, alter the library or change a camera mark."""
import os, sys, json, traceback, time, resource, threading
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector as V
from club_crowd import Reverse,cp,k

VIEWS={'14':('14',32),'blue':('14',32),'listen':('14',32),'toast':('14',32),
       '51':('51',1),'owner':('5',23),'hand':('15b',50)}
PORTRAITS={'toast':(16,(-.14,1.32,.23)), 'listen':(17,(-.14,1.42,.34)), 'blue':(18,(-.79,1.34,.37))}

def sample_rss(stop, samples):
    # Pure OS telemetry. Only the main thread ever accesses Blender.
    with open('/proc/self/statm') as fp:
        page=os.sysconf('SC_PAGE_SIZE')/1048576
        while True:
            fp.seek(0)
            samples.append(round(int(fp.read().split()[1])*page))
            if stop.wait(.05):break


def record(scene,name,opts,out):
    width=int(opts.get('width',1920))
    cy=scene.cycles
    cy.samples=int(opts.get('spp',128))
    r=scene.render
    r.resolution_x,r.resolution_y=width,width*9//16
    r.filepath=str(out/(name+'.png'))
    start=time.time()
    print('LOOK START',name,start,flush=True)
    stop=threading.Event()
    rss=[]
    sampler=threading.Thread(target=sample_rss,args=(stop,rss))
    sampler.start()
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        stop.set()
        sampler.join()
    end=time.time()
    item=dict(name=name,job=opts['job'],start=start,end=end,seconds=round(end-start,3),
              rss_high_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),
              rss_mib=max(rss),rss_samples=len(rss),width=width,spp=cy.samples,camera=list(scene.camera.location),lens=scene.camera.data.lens)
    print('LOOK END',item,flush=True)
    (out/(name+'.json')).write_text(json.dumps(item,indent=2)+'\n')

def run(opts):
    out=Path(opts['out']).resolve()
    assert out.is_relative_to(k.ROOT/'scratch') or out.is_relative_to(k.ROOT/'assets/gen/blender/m4/people_test')
    out.mkdir(parents=True,exist_ok=True)
    assert opts.get("look","new") in ("new","old")
    revised=opts.get("look","new")=="new"
    take=None
    family=None
    for label in opts.get('views',','.join(VIEWS)).split(','):
        shot,f=VIEWS[label]
        batch='house' if shot in ('14','51') else shot
        if batch!=family:
            take=None
            family=batch
            start=time.monotonic()
            take=Reverse(opts) if family=='house' else cp.Take(shot,opts)
            if revised:
                import gr_portrait as look
                look.build(take,batch)
            print('LOOK SETUP',batch,time.monotonic()-start,flush=True)
        sc=take.scene
        if batch=='house':
            take.cue(shot)
            take.pose(f)
            if label in PORTRAITS:
                index,offset=PORTRAITS[label]
                p=take.people[index]
                # Use the seated actor's own head anchor so the two passes coincide.
                point=p.world@p.nod@p.at('Head')+V((0,0,.072 if label=="listen" else .050))
                eye=point+V(offset)
                sc.camera=k.camera('Portrait '+label,eye,point,73,4.2,(eye-point).length-.092)
        else:
            take.pose(f)
            take.actor.show(take.insert,take.insert)
            if label=='owner':
                cam=sc.camera
                point=V((-.755,1.32,1.132))
                sc.camera=k.camera('Reverse · shoulder',cam.location,point,65,4.6)
        if revised:
            look.focus(take,label)
        bpy.context.view_layer.update()
        record(sc,label+'_'+('after' if revised else 'before'),opts,out)

if __name__=='__main__':
    try:
        run(dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:]))
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
