"""Reference fitting for the house. Opt in here only, never save production frames.
Use look=previous for matching views which the first look test didn't photograph.
"""
import sys,os,time,traceback
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from people_look import record,Reverse,cp,k,V,bpy
from gr_complexion import fitted
from bpy_extras.object_utils import world_to_camera_view
import numpy as np

# Original portrait marks and a second set beside the two chorus cameras.
# Choose the first open vowel for each guest, including the individual delay.
PORTRAITS={
 'redstole':(16,(-.14,1.32,.23),.050), 'glass':(17,(-.14,1.42,.34),.072),
 'blue':(18,(-.79,1.34,.37),.050),
 'left51':(21,(-1.16,.84,.14),.055), 'moustache51':(20,(-.46,1.35,.25),.058),
 'shawl51':(19,(-.23,1.41,.13),.053),
 'grey51':(7,(.02,1.34,.21),.057),'bob51':(6,(.28,1.34,.19),.052)}
VIEWS={'14':('14',32),'blue':('14',32),'glass':('14',32),'redstole':('14',32),
       '51':('51',1),'left51':('51',6),'moustache51':('51',8),'shawl51':('51',6),
       '51b':('51',295),'grey51':('51',326),'bob51':('51',328),
       'owner':('5',23),'hand':('15b',50)}

def survey(take):
    for p in take.people:
        b=p.skin
        v=fitted(b)
        path=k.ROOT/'scratch/m4pl2'/('neutral%d.npz'%p.number)
        np.savez(path,v=v,mi=[q.material_index for q in b.data.polygons],
                 f=np.array([list(q.vertices) for q in b.data.polygons],dtype=object),
                 name=p.code)
        print('FIT',p.number,p.code,len(v),flush=True)

def view(take,label,f,batch):
    sc=take.scene
    take.pose(f)
    if batch=='house':
        if label in PORTRAITS:
            index,offset,lift=PORTRAITS[label]
            p=take.people[index]
            point=p.world@p.nod@p.at('Head')+V((0,0,lift))
            eye=point+V(offset)
            sc.camera=k.camera('Portrait '+label,eye,point,73,4.2,(eye-point).length-.092)
            print('Vowel',label,p.vowel.value,point,flush=True)
        else:
            for p in take.people:
                head=p.world@p.nod@p.at('Head')+V((0,0,.06))
                x,y,z=world_to_camera_view(sc,sc.camera,head)
                if z>.1 and -.1<x<1.1 and -.1<y<1.1:
                    print('Seen',label,p.number,p.code,round(1920*x),round(1080*(1-y)),round(z,2))
    else:
        take.actor.show(take.insert,take.insert)
        if label=='owner':
            sc.camera=k.camera('Reverse · shoulder',sc.camera.location,(-.755,1.32,1.132),65,4.6)

def run(opts):
    out=Path(opts['out']).resolve()
    assert out.is_relative_to(k.ROOT/'scratch') or out==k.ROOT/'assets/gen/blender/m4/people_test2'
    out.mkdir(parents=True,exist_ok=True)
    previous=opts.get('look')=='previous'
    if previous:
        import gr_portrait as look
    else:
        import gr_cast as look
    family=None
    for label in opts.get('views',','.join(VIEWS)).split(','):
        shot,f=VIEWS[label]
        batch='house' if shot in ('14','51') else shot
        second_angle=not previous and label in ('51b','grey51','bob51')
        if (batch,second_angle)!=family:
            take=None
            family=(batch,second_angle)
            start=time.monotonic()
            take=Reverse(opts) if batch=='house' else cp.Take(shot,opts)
            if batch=='house' and opts.get('survey'):survey(take)
            if previous:
                look.build(take,batch)
            else:
                look.build(take,batch,second_angle=second_angle)
            print('SETUP',batch,time.monotonic()-start,flush=True)
        if batch=='house':take.cue(shot)
        view(take,label,f,batch)
        look.focus(take,label)
        bpy.context.view_layer.update()
        record(take.scene,label+('_m405' if previous else ''),opts,out)
if __name__=='__main__':
    try:
        run(dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:]))
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
