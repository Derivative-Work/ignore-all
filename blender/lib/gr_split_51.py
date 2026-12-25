"""Complementary camera-ray passes for the moving shot 51f.

mode=plate removes the double in Reprise.pose. mode=screen shows the
foreground against transparent film. Both keep the lit stage on bounce rays.
"""
import json
import shutil
import time
import bpy
import numpy as np
from club_hybrid import complete,record


def foreground(take):
    scene=take.scene
    stool,=[o for o in scene.objects if o.instance_collection and o.instance_collection.name=='Stool']
    cast={1:('double',None,take.actor.parts),
          2:('watch',None,take.timepiece),
          3:('probe',None,{take.rig,*take.rig.children_recursive}),
          4:('stand',stool.instance_collection,stool)}
    keep=(take.actor.parts | take.timepiece | cast[3][2] |
          {stool,*stool.instance_collection.all_objects})
    assert bpy.data.objects['51f crystal'] in keep
    # Include collection sources and instancers. Leave their secondary
    # visibility alone, in particular the curtain reflected in the window.
    for obj in bpy.data.objects:
        if obj not in keep and obj.type not in ('CAMERA','LIGHT'):
            obj.visible_camera=False
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    return cast


def screen_depth(take,cast,tmp,folder,frames,span,width):
    from gr_hybrid_mattes import Mattes,grey
    near,far=span
    folder.mkdir(exist_ok=True,parents=True)
    matte=Mattes(take.scene,cast,tmp)
    for f in frames:
        path=folder/f'51f_{f:03}.png'
        if complete(path):continue
        start=time.time()
        take.pose(f,True)
        z,labels=matte.capture(width)
        assert np.isfinite(z).all() and (z>=0).all()
        hist=np.bincount(labels.ravel(),minlength=5)
        assert len(hist)==5 and hist[3]>0 and np.array_equal(labels>0,z>0),(f,hist)
        inv=np.divide(1,z,out=np.zeros_like(z),where=z>0)
        grey(path,np.rint(np.clip((inv-1/far)/(1/near-1/far),0,1)*255))
        info=dict(frame=f,seconds=round(time.time()-start,3),
                  pixels={name:int(hist[i]) for i,name in matte.names.items()})
        print('SCREEN Z',info,flush=True)
        (tmp/'measure'/f'51f_{f:03}_z.json').write_text(json.dumps(info)+'\n')


def split(take,opts,out,tmp,proof,check,span):
    screen=opts['mode']=='screen'
    if screen:cast=foreground(take)
    lo,hi=int(opts.get('start',201)),int(opts.get('stop',325))
    assert 201<=lo<=hi<=325
    frames=list(map(int,opts['picks'].split(','))) if proof else range(lo,hi+1)
    assert all(lo<=f<=hi for f in frames)
    dest=out/('screen/beauty' if screen else 'plate')
    dest.mkdir(parents=True,exist_ok=True)
    # Keep diagnostics and in-progress images away from the compositor.
    measure=tmp/'measure'
    track=tmp/'track.json'
    if track.is_file():
        take.track={int(k):v for k,v in json.loads(track.read_text()).items()}
    for f in frames:
        name=f'51f_{f:03}'
        path=dest/(name+'.png')
        if complete(path):continue
        take.pose(f,True)
        check(take,f)
        track.with_suffix('.part').write_text(json.dumps(take.track,indent=2)+'\n')
        track.with_suffix('.part').replace(track)
        record(take.scene,name,opts,measure)
        image=measure/path.name
        assert complete(image)
        # The wrapper mounts scratch and the render tree separately.
        pending=path.with_suffix('.part')
        shutil.move(image,pending)
        pending.replace(path)
    # Mattes switches off DOF and shutter for pinhole depth. Run it last.
    if screen:
        screen_depth(take,cast,tmp,out/'screen/depth',frames,span,640 if proof else 1280)
