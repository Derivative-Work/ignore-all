"""Re-render only 50's clean moving plate, preserving all old deliveries."""
import os,sys,traceback,shutil
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy
from street_plates import Pavement,k
from people_look import record
from club_hybrid import complete

def run(opts):
    out=Path(opts['out']).resolve()
    proof=out.is_relative_to(k.ROOT/'scratch')
    assert proof or out==k.ROOT/'assets/gen/blender/m4/plates/50/motion_r2'
    assert opts['device']=='gpu'
    take=Pavement('50',opts)
    out.mkdir(parents=True,exist_ok=True)
    tmp=k.ROOT/'scratch/hybrid'/opts['job']/'measure'
    tmp.mkdir(parents=True,exist_ok=True)
    rays=('camera','diffuse','glossy','transmission','volume_scatter','shadow')
    # Keep the sweep across the street but flag the rectangle itself out
    # of the glass. The tap has already ended before the flare crosses it.
    take.rake.visible_glossy=take.rake.visible_transmission=opts.get('flare')=='yes' and proof
    for f in ([62] if proof else range(1,take.length+1)):
        stem=f'50_{f:03}'
        measure=out/(stem+'.json')
        if complete(out/(stem+'.png')):
            if measure.is_file():shutil.move(measure,tmp/measure.name)
            continue
        take.pose(f)
        take.actor.show(False)
        for o in take.actor.parts:
            o.hide_render=True
            for ray in rays:setattr(o,'visible_'+ray,False)
        bpy.context.view_layer.update()
        record(take.scene,stem,dict(opts,width=960,spp=32),out)
        # Under the GPU wrapper these directories are separate bind mounts.
        shutil.move(measure,tmp/measure.name)

if __name__=='__main__':
    try:run(dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]))
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
