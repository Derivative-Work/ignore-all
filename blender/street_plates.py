"""M4. Locked pavement plates and a continuous optical insert for shot 29."""
import sys, os, traceback, json, time
from pathlib import Path
from math import pi,sin,cos
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy
from mathutils import Vector as V,Matrix
import club_plates as cp
from club_plates import k,g,Z,T,Presenter,SOLE_LIFT,SIDES,ease
from gr_presenter import finish
import gr_street as street

RAISE,READ,NOW,POUT=3,20,46,85
TAP,WORK,DONT=17,46,60
KEYS={'29':[1,RAISE,12,READ,40,NOW,51,73,POUT,101],'50':[1,4,TAP,28,42,WORK,DONT,70,106]}
BILL=V((20.605,-4.072,1.396))
CASE=V((7.532,-3.31,1.475))
TOUCH=V((7.5645,-3.543,1.253))
CAM={
 '29':((7.86,-2.84,1.44),(9.62,-1.36,1.424),42,7.1,2.22),
 # Centre the bill in the left eyecup, clear of card 9 on the right.
 'pov':((9.26,-1.166,1.527),tuple(BILL+V((0,-.65,-.04))),114),
 '50':((9.97,-4.416,1.568),(7.727,-3.723,1.445),35,8,2.27)}
cp.CAMERAS.update(CAM)


def art(card,filename,level):
    m=card.active_material.copy()
    card.active_material=m
    nodes=m.node_tree.nodes
    tex=next(n for n in nodes if n.type=='TEX_IMAGE')
    tex.image=bpy.data.images.load(str(g.library.parent/filename))
    del m['feed']
    p=nodes['Principled BSDF']
    power=p.inputs['Emission Strength']
    for link in list(power.links):
        m.node_tree.links.remove(link)
    power.default_value=level
    return power


def outside_bill():
    # A temporary double-width frame spanning the two cases under the soffit.
    for o in bpy.data.objects:
        if o.instance_collection and o.instance_collection.name.startswith('Film card') and o.location.y<0:
            o.hide_render=True
    root=k.empty('Two-sheet board',BILL)
    root.rotation_euler.z=-pi/2
    def local(o):
        o.parent=root
        return o
    local(g.box('Panel',(0,.041,0),(1.866,.076,1.296),g.wood,.016))
    src=next(o for o in bpy.data.collections['Film card 0'].objects if o.name.startswith('Window card'))
    card=local(g.attach(src.copy()))
    card.data=src.data.copy()
    card.location=(0,0,0)
    card.scale=(1.74/.76,1,1.16/1.14)
    for s in [-1,1]:
        for z,w,h,m in [(.606,.052,.036,g.brass),(.582,.009,.019,g.chrome),(.637,.012,.045,g.wood)]:
            local(g.box('Cross rail',(0,-h*.5,z*s),(1.847,h,w),m,.004))
            local(g.box('Stile',((z+.29)*s,-h*.5,0),(w,h,1.21),m,.004))
        for i in range(7):
            local(g.ball('Dome stud',(-.83+i*.276,-.039,s*.606),(.006,.004,.006),g.brass))
        local(g.rod((s*.811,.071,.45),(s*.811,.21,.45),.016,g.brass))
    street.lamp((20.184,-4.12,2.25),BILL,(1.41,.23),27,'#ffe1ad')
    return art(card,'m4_bill.png',1.42)


def field_stop(cam):
    # In camera coordinates, feather the edges of the two overlapping exit pupils.
    mat=g.material('ink')
    sh=g.Shader(mat)
    split=sh.node('SeparateXYZ')
    sh.set(split.inputs[0],sh.node('TexCoord').outputs['Generated'])
    x,y=split.outputs[:2]
    a=sh.math('SUBTRACT',sh.math('ABSOLUTE',sh.math('MULTIPLY',sh.math('SUBTRACT',x,.5),16/9)),.30)
    b=sh.math('SUBTRACT',y,.5)
    d=sh.math('ADD',sh.math('MULTIPLY',a,a),sh.math('MULTIPLY',b,b))
    p=sh.tree.nodes['Principled BSDF']
    sh.set(p.inputs['Alpha'],street.ramp_mask(sh,d,.195,.235))
    p.inputs['Specular IOR Level'].default_value=0
    w=36/cam.data.lens*1.01
    stop=g.mesh('Eyecups',(0,0,-1),mat,[(x*w,y*w*9/16,0) for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[(0,1,2,3)])
    stop.parent=cam
    stop.visible_shadow=stop.visible_glossy=stop.visible_diffuse=False
    return stop


def binocular():
    root=k.empty('Mother of pearl glasses',(0,0,0))
    ivory=finish('Pearl',(.84,.626,.362),.23,coat=.372)
    black=finish('Vulcanite',(.013,.006,.009),.33)
    lens=finish('Blue black glass',(.012,.019,.039),.08,coat=.9)
    for s in (-1,1):
        x=.0355*s
        for z,r,r2,h,m in [(.003,.015,.015,.009,black),(.009,.016,.015,.004,g.brass),
            (.021,.013,.014,.021,black),(.042,.016,.023,.043,ivory),
            (.064,.024,.024,.005,g.brass),(.086,.022,.025,.041,ivory),
            (.104,.026,.026,.006,g.brass),(.108,.025,.025,.004,black),
            (.110,.023,.023,.001,lens)]:
            part=g.roundel('Galilean',(x,0,z),r,h,m,.00065,top=r2)
            part.parent=root
        for z in [.024,.028,.055,.058,.066]:
            g.ring((x,0,z),.016+.17*(z-.024),.00085,g.brass).parent=root
    for z in (.012,.044):
        g.rod((-.035,0,z),(.035,0,z),.004,g.brass).parent=root
    g.roundel('Focusing wheel',(0,0,.029),.011,.017,black,.002).parent=root
    for i in range(28):
        a=i*pi/14
        g.roundel('Reed',(.011*cos(a),.011*sin(a),.029),.00063,.014,g.brass).parent=root
    return root


def pursed_lips(skin):
    """Pout at the end of the question, registered to the painted lip polygons."""
    from math import exp
    ids={v for poly in skin.data.polygons if skin.material_slots[poly.material_index].material.name.startswith('Carmine')
         for v in poly.vertices}
    centre=sum((skin.data.vertices[v].co for v in ids),V())/len(ids)
    if not skin.data.shape_keys:
        skin.shape_key_add(name='Basis')
    pout=skin.shape_key_add(name='Missed me',from_mix=False)
    for p in pout.data:
        x,y,z=p.co-centre
        w=exp(-((x/.028)**2+(y/.021)**2+(z/.017)**2))
        p.co+=w*V((-.35*x,-.009,.19*z-.011*(abs(x)/.023)**2))
    return pout


class Pavement(cp.Take):
    def __init__(self,s,opts):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        g.current=None
        g.rng.seed(g.seed)
        g.materials()
        self.s=s
        self.scene=bpy.context.scene
        self.start=cp.voice.SHOTS[s]['start_frame']
        self.length=cp.voice.SHOTS[s]['frames']
        self.keys=KEYS[s]
        self.scene.frame_end=self.length
        cp.prepare(self.scene,opts.get('device','cpu'))
        self.scene.cycles.transparent_max_bounces=12
        street.load()
        street.sky(self.scene)
        k.bloom(self.scene,threshold=3.21,size=.378,mix=.426)
        self.rig=None
        self.insert=False
        self.marks={}
        if s=='29':
            self.power=outside_bill()
            self.actor=Presenter((9.27,-1.166,-.025),.65)
            self.pout=pursed_lips(self.actor.skin)
            self.glasses=binocular()
            self.key=street.lamp((8,-2.72,2.72),(9.24,-1.12,1.45),(.86,.54),396,'#ffdda8')
        else:
            panel=next(o for o in bpy.data.collections['Lobby card 1'].objects if o.name.startswith('Window card'))
            self.power=art(panel,'m4_lobby.png',1.13)
            self.actor=Presenter((7.995,-4.033,-.025),1.98)
            self.key=street.lamp((9.25,-4.71,2.65),(8,-4.04,1.25),(.74,.71),53,'#ffe7cd')
        self.cameras={n:k.camera('Locked '+n,*CAM[n]) for n in ([s,'pov'] if s=='29' else [s])}
        if s=='29':
            self.stop=field_stop(self.cameras['pov'])
        self.scene.view_settings.exposure=-2.02
        # A passing taxi throws a soft pool across the case and the sidewalk.
        self.rake=street.lamp((12,-8,1.1),(7.5,-3.4,1.4),(.89,.57),86,'#ffda9a',reflection=True)

    def pose(self,f,pov=False):
        s=self.s
        self.angle='pov' if pov else s
        self.camera=self.scene.camera=self.cameras[self.angle]
        self.scene.frame_set(f)
        street.animate('s_rival',self.start+f-1,'lit')
        self.rake.location.y=-11+f*.149
        self.power.default_value=(1.57 if s=='29' else 1.54)+.063*sin(f*.088)
        actor=self.actor
        front,side=actor.forward,actor.lateral
        lift=ease(f,RAISE,READ-2)*(1-ease(f,41,59))
        tap=ease(f,2,TAP)*(1-ease(f,28,49))
        face=ease(f,40,61)
        actor.torso(-.012*Z,.014,0,.019,.03,.11 if s=='50' else -.08,.35+.3*sin(.081*f),
                    -.35+1.104*lift-.864*face if s=='29' else 1.01*tap-.45,
                    .09-.09*lift-.18*ease(f,74,POUT) if s=='29' else .127*tap,.082*sin(f*.066))
        if s=='29':
            self.pout.value=ease(f,73,POUT)
            self.stop.hide_render=not pov
            eye=actor.nod@(actor.at('Head')+Z*.093+front*.128)
            axis=(Matrix.Rotation(-.78,3,'Z')@front).lerp((actor.nod.to_3x3()@front).normalized(),lift).normalized()
            across=axis.cross(Z).normalized()*-1
            vertical=axis.cross(across)
            self.glasses.location=(actor.mark+1.177*Z+.289*front).lerp(eye,lift)
            self.glasses.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
        for sign,hand in zip((-1,1),SIDES):
            actor.leg(hand,T(Z*SOLE_LIFT))
            if s=='29':
                pos=self.glasses.location+axis*.042+sign*.1158*across
                actor.pose_hand(hand,pos-.092*vertical,vertical-.12*axis,-axis,.47)
            else:
                goal=actor.mark+sign*.25*side+.092*front+.88*Z
                if sign<0:
                    actor.pose_hand(hand,goal,-Z+.2*front,front)
                else:
                    offset=V((8.019,-3.667,.887)).lerp(TOUCH+V((.00222,0,0)),tap)
                    offset.x+=.17*sin(pi*tap)
                    actor.pose_hand(hand,goal,V((.03,.24,-1)).lerp(V((-.96,.43,.25)),tap),Z+.25*front,.3,.02,True,offset)
        bpy.context.view_layer.update()

    def record(self,f):
        super().record(f)
        if self.s=='50':
            self.marks[f].update(poster_px=[self.pixel(CASE+V((0,y,z))) for z in (.57,-.57)
                                            for y in ((-.38,.38) if z>0 else (.38,-.38))],
                                  tap_px=self.pixel(TOUCH),tap_frame=TAP)
        else:
            self.marks[f]['glasses_px']=self.pixel(self.glasses.location)

    def render(self,path,width,samples,visible=False,shadow=False):
        if self.s=='29':
            for o in self.glasses.children:
                o.hide_render=not visible
        super().render(path,width,samples,visible,shadow)


def run(s,opts):
    take=Pavement(s,opts)
    if opts.get('mode')=='m6':
        return cp.m6_motion(take,opts,pov=opts.get('pov')=='1')
    out=Path(opts['out']).resolve()/s
    out.mkdir(exist_ok=True,parents=True)
    mode=opts.get('mode','all')
    proof=mode=='proof'
    if s=='29':
        cuts=dict(fps=24,frames='local inclusive',cuts=[
            dict(first=1,last=READ-1,plate='29'),dict(first=READ,last=NOW-1,plate='pov'),
            dict(first=NOW,last=take.length,plate='29')])
        (out/'cuts.json').write_text(json.dumps(cuts,indent=2)+'\n')
    if mode=='check':
        check(take,out)
        return
    for pov in ([False,True] if s=='29' else [False]):
        folder=out/'pov' if pov else out
        frames=[1,READ,40,NOW-1,101] if pov else take.keys
        if proof:
            frames=[29] if pov else ([2,25,85] if s=='29' else [1,17,60])
        for f in frames:
            take.pose(f,pov)
            stem=f'{s}_{f:03}'
            if not pov:
                take.record(f)
            if proof:
                take.render(folder/(stem+'.png'),960,10,not pov)
            else:
                take.render(folder/(stem+'.png'),1920,128)
                if not pov:
                    take.render(folder/(stem+'_standin.png'),1920,128,True)
        if not proof:
            for f in range(1,take.length+1):
                path=folder/'motion'/f'{s}_{f:03}.png'
                if not path.exists():
                    take.pose(f,pov)
                    take.render(path,960,32)
    take.save(out)


def check(take,out):
    from mathutils.bvhtree import BVHTree
    records=[]
    for f in (range(1,take.length+1) if not options.get("picks") else map(int,options["picks"].split(","))):
        take.pose(f)
        graph=bpy.context.evaluated_depsgraph_get()
        def surface(o):
            e=o.evaluated_get(graph)
            m=e.to_mesh()
            result=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],
                                        [p.vertices[:] for p in m.polygons])
            e.to_mesh_clear()
            return result
        actor=take.actor
        skin=surface(actor.skin)
        if take.s=='50':
            pane=next(o for o in bpy.data.collections['Lobby card 1'].objects if o.name.startswith('Glazing'))
            world=T(CASE+V((-.067,0,0)))@Matrix.Rotation(pi/2,4,'Z')@pane.matrix_world
            tree=BVHTree.FromPolygons([world@v.co for v in pane.data.vertices],
                                      [p.vertices[:] for p in pane.data.polygons])
            gap=skin.find_nearest(TOUCH)[3]
            hits=[o.name for o in (actor.skin,actor.suit) if surface(o).overlap(tree)]
        else:
            hits=[o.name for o in take.glasses.children if skin.overlap(surface(o))]
            barrels=[o for o in take.glasses.children if o.name.startswith('Galilean')]
            gap=min(skin.find_nearest(o.matrix_world@v.co)[3] for o in barrels for v in o.data.vertices)
            # Also test the palm samples against the long faces between end caps.
            import numpy as np
            body=actor.skin.evaluated_get(graph)
            xyz=np.empty(3*len(body.data.vertices),'f')
            body.data.vertices.foreach_get('co',xyz)
            m=np.array(take.glasses.matrix_world.inverted()@body.matrix_world)
            xyz=xyz.reshape(-1,3)@m[:3,:3].T+m[:3,3]
            close=xyz[(abs(xyz[:,0])<.071)&(abs(xyz[:,1])<.035)&(abs(xyz[:,2]-.055)<.067)]
            for o in barrels:
                tree=surface(o)
                for v in close:
                    gap=min(gap,tree.find_nearest(take.glasses.matrix_world@V(v))[3])
        records.append(dict(f=f,gap_mm=round(gap*1000,3),hits=hits,arm=dict(actor.metrics)))
    (out/'check.json').write_text(json.dumps(records,indent=1))
    print(take.s,'overlaps',sum(bool(q['hits']) for q in records),'closest',min(q['gap_mm'] for q in records),flush=True)


if __name__=='__main__':
    try:
        options=dict(a.split('=',1) for a in sys.argv[sys.argv.index('--')+1:])
        for s in options['shot'].split(','):
            run(s,options)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)

