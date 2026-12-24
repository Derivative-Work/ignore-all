"""House reverses, all in the same seats. shot=14,15a,33,51 out=assets/gen/blender/m4"""
import sys,os,json,traceback,time
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy
from mathutils import Vector as V
import club_plates as cp
from club_plates import g,k,voice,club
CAM={
    '14':((.32,3.06,2.28),(1.62,-1.50,1.02),18,8,3.6),
    '15a':((.94,2.79,1.578),(1.915,.522,1.363),36,5.6,2.46),
    '33':((3.28,2.813,2.26),(-1.227,-1.763,1.104),23,9,4.54),
    '51a':((4.006,2.671,1.28),(4.61,.253,1.439),26,6.3,2.13),
    '51b':((3.43,1.981,1.582),(2.38,-1.904,1.501),52,4.5,4.04)}
INTERVALS={'51':[(1,61),(295,387)]}
EXTRAS={'14':[1,19,86],'15a':[1,68,104],'33':[1,25,81,127],'51':[1,61,295,341,387]}


class Reverse:
    def __init__(self,opts,roles=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        g.current=None
        g.rng.seed(g.seed)
        g.materials()
        self.scene=bpy.context.scene
        cp.prepare(self.scene,opts.get('device','cpu'))
        import gr_house_call as house
        self.house=house
        house.dining.stock(house.dining.DINING+' Deck Stool VIP TV Bar Station Door Sconce Ceiling')
        with bpy.data.libraries.load(str(g.library)) as (_,data):
            data.collections=['Owner reverse']
        self.people=house.cast(roles)
        self.rig=house.site()
        self.full,self.empty=house.table()
        self.cams={n:k.camera('House '+n,*cam) for n,cam in CAM.items()}

    def cue(self,s):
        self.s=s
        self.start=voice.SHOTS[s]['start_frame']
        self.scene.frame_end=self.length=voice.SHOTS[s]['frames']
        for guest in self.people:
            guest.cue(s)
        for o in self.full:
            o.hide_render=s in ('33','51')
        for o in self.empty:
            o.hide_render=s not in ('33','51')
        self.spans=INTERVALS.get(s,[(1,self.length)])
        self.keys=sorted(set(EXTRAS[s]+self.house.WORD_START[s]))

    def pose(self,f,check=False):
        self.scene.frame_set(f)
        s=self.s
        self.angle=('51a' if f<=77 else '51b') if s=='51' else s
        self.scene.camera=self.cams[self.angle]
        if s in ('14','15a'):
            from gr_seated_hands import owner
            owner(bpy.data.collections['Owner reverse'],f)
        for guest in self.people:
            guest.pose(f)
        self.rig.rotation_euler=(-.124,0,-2.63)
        voice.drive(s,f)
        if not check:
            club.tv.tune(s,self.start+f-1)
        bpy.context.view_layer.update()

    def run(self,opts):
        out=Path(opts['out']).resolve()/self.s
        out.mkdir(parents=True,exist_ok=True)
        if self.s=='51':
            (out/'cuts.json').write_text(json.dumps(cp.crowd_cuts(),indent=2)+'\n')
        (out/'camera.json').write_text(json.dumps(dict(shot=self.s,keys=self.keys,
            angles={n:t for n,t in CAM.items() if n.startswith(self.s)},words=self.house.score(self.s)),indent=2))
        mode=opts.get('mode','all')
        frames=[f for a,b in self.spans for f in range(a,b+1)]
        if opts.get('picks'):
            frames=[int(n) for n in opts['picks'].split(',')]
        if mode=='check':
            from gr_house_check import audit
            audit(self,out,frames)
            return
        if mode=='proof':
            picks={'14':[1,15,38],'15a':[3,28,80],'33':[1,44],'51':[33,357]}
            frames=frames if opts.get('picks') else picks[self.s]
            for f in frames:
                self.render(f,out,int(opts.get('width',960)),int(opts.get('spp',10)))
            return
        if mode in ('keys','all'):
            for f in self.keys:
                self.render(f,out,1920,128)
        if mode in ('motion','all'):
            (out/'motion').mkdir(exist_ok=True)
            for f in frames:
                self.render(f,out/'motion',960,32)

    def render(self,f,out,width,samples):
        target=out/f'{self.s}_{f:03}.png'
        if target.exists():
            return
        t=time.monotonic()
        self.pose(f)
        self.scene.cycles.samples=samples
        r=self.scene.render
        r.resolution_x,r.resolution_y=width,width*9//16
        r.filepath=str(target)
        bpy.ops.render.render(write_still=True)
        print('House',target,width,samples,round(time.monotonic()-t,3),flush=True)


if __name__=='__main__':
    try:
        opts=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:])
        start=time.monotonic()
        house=Reverse(opts)
        print('Built',time.monotonic()-start,flush=True)
        for s in opts['shot'].split(','):
            house.cue(s)
            house.run(opts)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
