"""Final chorus. Render sing or 51f with the club lights, band and blocking double.
Use out=scratch/... picks=... for 640 proofs. Full takes resume by PNG.
"""
import os, sys, json, traceback, shutil
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy, numpy as np
from mathutils import Vector as V, Matrix
from math import sin, pi, atan2
from club_plates import Take, g, k, voice, gr_band, gr_hands, SIDES, T, Z, SOLE_LIFT, smooth
from gr_plate_props import CHAIN
from club_hybrid import complete,record
from gr_reprise_check import xyz

DEST=k.ROOT/'assets/gen/blender/m4'
EYE=V((.84,3.27,1.376))
PIN=V((.536,3.051,1.773))
FRAME=((1.415,.915,1.743),(.46,3.327,1.661),47,7.1,2.67)
REAR=V((-.72,2.492,1.986))
END=V((.399,2.868,1.531))
BEARING=atan2(PIN.x-EYE.x,EYE.y-PIN.y)
ARC=.48
DEPTH=(.195,6.4)
RANGES={'sing':(78,200),'51f':(201,325)}

def wind(actor):
    """Fit the upper turns to the convex contour of the posed fingers."""
    from mathutils.geometry import convex_hull_2d
    vs=xyz(actor.skin,bpy.context.evaluated_depsgraph_get())
    vs=vs[np.linalg.norm(vs-np.asarray(PIN),axis=1)<.13]
    links=[]
    gold=next(o.active_material for o in bpy.data.objects if o.name.startswith('Hinged case'))
    for winding in (0,1):
        x=PIN.x-.016*winding
        slab=vs[abs(vs[:,0]-x)<.005]
        assert len(slab)>12
        q=[V((y,z)) for _,y,z in slab]
        hull=np.array([q[i] for i in convex_hull_2d(q)])
        hull=hull[np.roll(np.linalg.norm(np.diff(hull,axis=0,append=hull[:1]),axis=1),1)>1e-6]
        centre=hull.mean(0)
        hull+=.0016*(hull-centre)/np.linalg.norm(hull-centre,axis=1)[:,None]
        hull=np.roll(hull,-np.argmin(hull[:,1]),axis=0)
        if not winding: base=V((x,*hull[0]))
        path=np.vstack((hull,hull[:1]))
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        steps=max(8,round(d[-1]/.00625))
        knots=[V((x,*[np.interp(i*d[-1]/steps,d,v) for v in path.T])) for i in range(steps)]
        if winding:
            for u in (.25,.5,.75):
                knots.insert(0,base.lerp(knots[-1],1-u))
        for j,v in enumerate(knots):
            link=g.ring(v,.00246,.00068,gold)
            link.scale.y=1.92
            link.rotation_euler=((knots[(j+1)%len(knots)]-knots[j-1]).to_track_quat('Y','X') @
                                 Matrix.Rotation(j*pi/2+.47,3,'Y').to_quaternion()).to_euler()
            links.append(link)
    return base,links

class Reprise(Take):
    def __init__(self,opts):
        import club_plates as cp
        cp.BLOCK['face']=(.066,3.36,.45,1.20)
        super().__init__('51',opts)
        self.scene.cycles.adaptive_threshold=.026
        self.actor=self.players['face']
        # The close angle sees the shell's artificial spill below the dome.
        # Keep the driven iris and dome, and flag only this separate emitter.
        shell=bpy.data.objects['probe.shell'].active_material.node_tree
        glow=shell.nodes['Principled BSDF'].inputs['Emission Strength']
        for link in list(glow.links):shell.links.remove(link)
        glow.default_value=0
        # Net the porcelain by a stop. The blued minute hand crosses the
        # same patch as the returning iris late in the move.
        dial=next(o for o in self.timepiece if o.name.startswith('Porcelain'))
        base=dial.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        base.default_value=tuple(.52*x for x in base.default_value[:3])+(1.,)
        for needle in self.timepiece:
            if needle.name.startswith('Blued steel'):
                needle.active_material=needle.active_material.copy()
                needle.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.062,.055,.079,1.)
        self.players['watch'].show(False)
        self.actor.show(True)
        self.insert=False
        self.angle=opts['views']
        self.clean_plate=self.angle=='51f' and opts.get('mode')=='plate'
        self.camera=self.scene.camera=k.camera(self.angle,*FRAME)
        # Strike the spare table on the return, beyond the stool.
        for item in self.scene.objects:
            if item.instance_collection and item.instance_collection.name=='Side':
                item.hide_render=True
        self.key.data.energy*=.62
        from gr_club_probe import return_wing
        return_wing()
        self.rig['arm_l']=self.rig['arm_r']=.25
        # Sweep the heavy fringe away from the downstage eye.
        for o in self.actor.parts:
            if 'bob01' in o.name and o.type=='MESH':
                for v in o.data.vertices:
                    x,y,z=v.co
                    v.co.z+=.073*smooth((-y-.078)/.045)*smooth((1.52-z)/.062)
                o.data.update()
        self.actor.skin.modifiers['Smooth knuckles'].render_levels=2
        self.body(78)
        bpy.context.view_layer.update()
        self.pin,self.coils=wind(self.actor)
        self.timepiece.update(self.coils)
        if self.angle=='51f':
            # Expose the brass dial over 5/8 frame so the fastest part of the
            # pass reads as a sweep. Mattes disables shutter integration.
            self.scene.render.use_motion_blur=True
            self.scene.render.motion_blur_shutter=.625
            for j in range(200,327):
                angle,_=self.swing(j)
                self.watch.root.rotation_euler=(0,-angle,BEARING)
                self.watch.root.keyframe_insert('rotation_euler',frame=j)
                self.watch.case.rotation_euler=(pi/2-.16,0,.092-.17*angle)
                self.watch.case.keyframe_insert('rotation_euler',frame=j)
        self.bounce.visible_glossy=False
        for o in self.softboxes:o.visible_glossy=False
        self.track={}
        print('BASE',self.pin,'head',self.actor.points()['head'],'reach',self.actor.metrics,flush=True)

    def swing(self,f):
        phase=gr_band.beat(self.start+f-1)-gr_band.beat(self.start+200)
        return ARC*sin(.5*pi*phase),.126*sin(.5*pi*phase-.35)

    def body(self,f):
        a=self.actor
        t=max(0,f-200)
        breath=.45*sin(.095*t)+.18*sin(.14*t)
        a.torso(V((.003*breath,0,-.009)),.017,.0,.043+.012*breath,.025,.046,
                .53+breath,-.078,.309,.025)
        for side in SIDES:a.leg(side,T(Z*SOLE_LIFT))
        gr_hands.solo(a,'Left',a.mark+.213*a.lateral-.032*a.forward+.906*Z,
                      .23*a.forward-Z,a.forward+.33*Z,'low',breath)
        gr_hands.solo(a,'Right',PIN+V((-.098,.025,.075)),(.96,-.11,.108),(.05,0,1),
                      'pinch',0,offset=PIN+V((.002,.008,.038)))

    def pose(self,f,visible=True):
        self.scene.frame_set(f)
        a=self.actor
        self.body(f)
        a.show(visible)
        if self.angle=='51f':
            # show() resets glossy visibility every frame. The composite
            # replaces only the camera view of this actor. Exclude her
            # from both mirror paths and paths through either crystal.
            for obj in a.parts:
                obj.visible_glossy=False
                obj.visible_transmission=False
                if self.clean_plate:obj.visible_camera=False
        for o in self.timepiece:o.hide_render=not visible
        self.led=voice.drive(self.s,f)[1]
        root=self.watch.root
        root.location=self.pin
        angle=follow=0.
        if self.angle=='sing':
            self.rig.rotation_euler=(-.47,0,-.62)
        else:
            t=(f-201)/124
            u=.89*smooth(t)+.11*t
            # One full oscillation per bar. The head echoes the motion
            # at lower amplitude and slightly behind the watch.
            angle,follow=self.swing(f)
            self.rig.rotation_euler=(-.286-.025*sin(angle)**2,0,BEARING+follow)
            c=self.camera
            c.location=REAR.lerp(END,u)+V((0,-.31,.07))*sin(pi*u)
            target=V((.54,3.27,1.643)).lerp(V((.693,3.146,1.441)),u)
            c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
            c.data.lens=42
            c.data.dof.aperture_fstop=13
            c.data.dof.focus_distance=(EYE-c.location).length-.229
        root.rotation_euler=(0,-angle,BEARING)
        self.watch.case.rotation_euler=(pi/2-.16,0,(.83 if self.angle=='sing' else .092)-.17*angle)
        gr_band.perform(self.band,self.s,f)
        bpy.context.view_layer.update()
        self.watch_centre=self.watch.case.matrix_world.translation
        self.record(f)
        marker=self.marks[f]
        iris=bpy.data.objects['probe.iris'].matrix_world.translation
        marker.update(watch_px=self.pixel(self.watch_centre),pin_px=self.pixel(self.pin),
                      led_px=self.pixel(iris),watch_m=list(self.watch_centre),pin_m=list(self.pin))
        self.track[f]=dict(angle=angle,follow=follow,led=self.led,iris=marker['led_px'],
                           pin=marker['pin_px'],watch=marker['watch_px'],camera=list(self.camera.location))
        print('POSE',f,self.track[f],flush=True)

    def marks_out(self,path):
        c=self.camera
        data=dict(shot='51',resolution=[1920,1080],origin='upper left, y increases down',
                  projection='Signed perspective. Feet mark the deck under each ankle.',
                  key_direction='unit vector toward source, camera +Y up and +Z toward viewer',
                  camera={'sing':dict(position=list(c.location),aim=FRAME[1],lens_mm=c.data.lens,
                     sensor_mm=c.data.sensor_width,focus_m=c.data.dof.focus_distance,
                     f_stop=c.data.dof.aperture_fstop)},frames=self.marks)
        (path/'marks.json').write_text(json.dumps(data,indent=2)+'\n')

def check(take,f):
    graph=bpy.context.evaluated_depsgraph_get()
    if take.angle=='51f':
        parts=take.actor.parts
        assert parts.isdisjoint(take.timepiece)
        assert {take.actor.skin,take.actor.suit,*take.actor.cuffs}<=parts
        assert any('bob01' in o.name for o in parts)
        actor=[o.evaluated_get(graph) for o in parts if o.type=='MESH']
        assert all(o.hide_render for o in take.players['watch'].parts if o.type=='MESH')
        assert all(o.visible_camera!=take.clean_plate and not o.hide_render and not o.visible_glossy
                   and not o.visible_transmission for o in actor)
        props=[o.evaluated_get(graph) for o in take.timepiece if o.type in ('MESH','CURVE')]
        take.track[f]['visibility']=dict(actor=len(actor),camera=sum(o.visible_camera for o in actor),
            shadows=sum(o.visible_shadow for o in actor),diffuse=sum(o.visible_diffuse for o in actor),
            props_camera=sum(o.visible_camera and not o.hide_render for o in props),
            glossy=sum(o.visible_glossy for o in actor),transmission=sum(o.visible_transmission for o in actor),
            timepiece=len(props),reflected=sum(o.visible_glossy and not o.hide_render for o in props))
    def points(items):
        return np.vstack([xyz(o,graph) for o in items if o.type=='MESH' and len(o.data.vertices)])
    actor=points(take.actor.parts)
    probe=points(take.rig.children_recursive)
    top=np.asarray(take.pin)
    bob=np.asarray(take.watch_centre)
    camera=np.asarray(take.camera.location)
    def nearest(vertices,p):
        return float(np.linalg.norm(vertices-p,axis=1).min())
    def line(vs,a,b):
        length=b-a
        t=np.clip(((vs-a)@length)/np.dot(length,length),0,1)
        return float(np.min(np.linalg.norm((vs-a)-t[:,None]*length,axis=1)))
    # The balance, bow and case all fit a 55 mm sphere. First 36 mm of
    # chain at the wound grip excluded from the body clearance test.
    clear=dict(watch_body=nearest(actor,bob)-.055,watch_probe=nearest(probe,bob)-.055,
               chain_body=line(actor,top+(bob-top)*.14,bob)-.005,
               chain_probe=line(probe,top,bob)-.005,body_shell=nearest(actor,EYE)-.20,
               camera_body=nearest(actor,camera),camera_chain=line(camera[None,:],top,bob),
               camera_watch=nearest(camera[None,:],bob)-.055)
    from mathutils.kdtree import KDTree
    near=actor[np.linalg.norm(actor-np.asarray(EYE),axis=1)<.48]
    if len(near):
        tree=KDTree(len(probe))
        for i,v in enumerate(probe):tree.insert(v,i)
        tree.balance()
        clear['arm_probe']=min(tree.find(v)[2] for v in near)
    rods=points([o for s in ('l','r') for o in bpy.data.objects['probe.shoulder_'+s].children_recursive])
    radial=np.linalg.norm(rods[:,:2]-np.asarray(EYE.xy),axis=1)
    clear['rods_stool']=float(np.maximum(radial-.224,rods[:,2]-1.193).min())
    clear['watch_stool']=bob[2]-1.193-.055
    clear['body_stool']=float(np.linalg.norm(actor[:,:2]-np.asarray(EYE.xy),axis=1).min()-.255)
    take.track[f]['clear_mm']={k:round(float(v)*1000,2) for k,v in clear.items()}
    print('GAP',f,take.track[f]['clear_mm'],flush=True)
    if min(clear.values())<=0:raise RuntimeError((f,clear))

def run(opts):
    view=opts['views']
    lo,hi=RANGES[view]
    out=Path(opts['out']).resolve()
    proof=out.is_relative_to(k.ROOT/'scratch')
    assert proof or out==DEST/('hybrid/51f' if view=='51f' else 'plates/51/sing')
    assert opts['device']=='gpu'
    tmp=k.ROOT/'scratch/hybrid'/opts['job']
    measure=tmp/'measure'
    measure.mkdir(parents=True,exist_ok=True)
    if proof:
        opts.update(width='640',spp=opts.get('spp','12'))
    take=Reprise(opts)
    # Scratch-only controls separate the watch's glossy contribution
    # from the transmitted LED and the foreground pass of the dial.
    study=opts.get('study','')
    if study:
        assert proof and view=='51f' and opts['mode']=='beauty'
        assert study in ('stock','stock_without','without')
    if view=='51f' and not study.startswith('stock'):
        from gr_reprise_glass import crystal
        crystal(take)
    if study.endswith('without'):
        for obj in take.timepiece:obj.visible_glossy=False
    if opts.get('mode') in ('plate','screen'):
        assert view=='51f' and not study
        from gr_split_51 import split
        return split(take,opts,out,tmp,proof,check,DEPTH)
    # Optional inclusive checkpoint for serial, resumable beauty batches.
    if 'stop' in opts:
        assert not proof and view=='51f' and opts['mode']=='beauty'
        assert lo<=int(opts['stop'])<=hi
        hi=int(opts['stop'])
    folder=out/('motion' if view=='sing' else 'beauty')
    folder.mkdir(exist_ok=True,parents=True)
    frames=list(map(int,opts['picks'].split(','))) if proof else range(lo,hi+1)
    def expose(f,still=False):
        name='51_078_standin' if still else f'51_{f:03}' if view=='sing' else f'51f_{f:03}'
        path=out if still else folder
        target=path/(name+'.png')
        if complete(target):return
        record(take.scene,name,opts,path)
        shutil.move(path/(name+'.json'),measure/(name+'.json'))
    if view=='sing':
        take.pose(78,True)
        expose(78,True)
    for f in frames:
        take.pose(f,view=='51f')
        check(take,f)
        expose(f)
    (tmp/'track.json').write_text(json.dumps(take.track,indent=2)+'\n')
    if view=='sing':
        take.marks_out(out)
    if view=='51f' and opts.get('mode')!='beauty' and (not proof or opts.get('guides')=='yes'):
        from gr_hybrid_mattes import Mattes
        masks=Mattes(take.scene,{44:('hypnotist',None,take.actor.parts)},tmp)
        for f in frames:
            name=f'51f_{f:03}'
            done=measure/(name+'_guides.json')
            if done.exists() and all(complete(out/q/(name+'.png')) for q in ('depth','ids','people')):
                masks.seen.setdefault(view,set()).update([44])
                continue
            take.pose(f)
            masks.frame(out,view,f,DEPTH,opts)
        masks.save(out,view,DEPTH,opts)

if __name__=='__main__':
    try:
        run(dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]))
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
