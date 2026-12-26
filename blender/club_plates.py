"""Glass Room locked plates. Local frames are 1-based. Blender 5.2.6.

shot=4 mode=all out=assets/gen/blender/m4/plates/4 device=gpu
shot=15b mode=check out=scratch/m4p
mode=proof takes comma-separated shots and optional picks (defaults to keys).
"""
import sys, os, traceback, time, json, shutil
from pathlib import Path
from math import pi,sin
from bisect import bisect_right

sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent/p) for p in ('lib','ep','.')]
import bpy
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
import gr_kit as g
import sr_kit as k
import glass_room as club
import club_probe as voice
import gr_band
import gr_hands
from gr_motion import smooth,T,Z
from gr_presenter import Presenter,SIDES,SOLE_LIFT
from gr_plate_props import aim,Watch,PIN,tent,Beams,CONTACT,TOGETHER

MUSIC=json.loads((k.ROOT/'timing/music_map.json').read_text())
VOLUNTEER,ONE,SCREEN,LIGHT=14,10,23,110
BECKON,TAKEOFF,CLEAR,LIFTED,LAND=14,20,41,64,96
VOICE,FADE,AWAY=26,43,59
WROTE,ORDERS,WATCHING,TODAY=23,50,87,123
READ,DARLING=10,24
HUNDRED,THEN,ASK,SPREAD=13,72,81,98
CUES={'4':[4,VOLUNTEER,29], '5':[ONE,SCREEN,LIGHT], '7':[BECKON,TAKEOFF,CLEAR,LIFTED,LAND],
      '15':[VOICE,FADE,AWAY], '15b':[WROTE,ORDERS,WATCHING,TODAY], '23':[READ,DARLING],
      '36':[13,CONTACT,41,TOGETHER], '47':[HUNDRED,THEN,ASK,SPREAD]}
# Individual primes on locked heads. Keep focus at the subject plane.
CAMERAS={
 '4':((1.05,.35,1.71),(0,3.35,1.765),65,1.65),
 '5':((.52,2.98,1.84),(-1.5,1.52,.91),40,4),
 '7':((1.39,-2.81,2.16),(-.895,2.48,1.16),37,6),
 '15':((1.16,1.18,2.036),(.018,3.50,1.958),95,2.4),
 '15b':((.94,1.54,1.523),(.778,3.11,1.402),67,5.6,1.425),
 '23':((.65,.41,1.71),(.352,3.38,1.636),54,4),
 '36':((.33,-2.47,1.65),(-.15,3.4,1.61),38,5.6),
 '47':((-.55,.19,1.748),(.31,3.39,1.653),59,4),
 'watch':((1.11,1.50,.973),(.83,3.13,1.559),57,8,1.602),
 'lens':((.84,2.956,1.471),(.84,3.096,1.409),18,13,.149),
 'face':((.19,1.46,1.94),(.018,3.47,1.96),82,2.8)}
BLOCK={
 '4':(.034,3.578,.45,.23),'5':(-.138,3.063,.45,-1.19),'7':(.024,3.59,.45,-.59),
 '15':(-.006,3.53,.45,.31),'15b':(.292,3.027,.45,1.49),'23':(-.068,3.48,.45,.23),
 '36':(.034,3.527,.45,-.09),'47':(-.038,3.426,.45,.05),
 'face':(0,3.49,.45,.16),'watch':(.346,3.049,.45,1.45)}
CHAIR=V((-2.29,1.71,.712))


def cuts():
    start=voice.SHOTS['51']['start_frame']
    length=voice.SHOTS['51']['frames']
    beats=[d-start+1 for d in MUSIC['downbeat_frames'] if start<=d<start+length]
    boundaries=[1,*beats[1:-1],length+1]
    sequence=('crowd','watch','lens','face','watch','lens','face','crowd','watch')
    assert len(sequence)==len(boundaries)-1,beats
    return [dict(first=a,last=b-1,edit=start+a-1,subject=s,
                 plate='face' if s=='crowd' else s)
            for a,b,s in zip(boundaries,boundaries[1:],sequence)]


CUTS=cuts()
CUES['51']=[c['first'] for c in CUTS]+[67,74,79,114,120,125,195,242,280,326,383]


def crowd_cuts():
    """The base pass retains face coverage as handles under both house inserts."""
    beats=[dict(c) for c in CUTS]
    beats[0].update(plate='51a')
    # Give the returning couple the downbeat before the frame 326 pickup.
    beats[6].update(subject='crowd',plate='51b',last=beats[7]['last'])
    del beats[7]
    return dict(fps=24,frames='local inclusive',cuts=beats,relative_to='assets/gen/blender/m4',
                sources={'51a':'51/motion','51b':'51/motion','watch':'plates/51/motion',
                         'face':'plates/51/motion','lens':'plates/51/motion'})


def phase(edit):
    beats=MUSIC['beat_frames']
    j=bisect_right(beats,edit)-1
    return j+(edit-beats[j])/(beats[j+1]-beats[j])


def ease(f,a,b):
    return smooth((f-a)/(b-a))


def prepare(scene,device):
    scene.world=bpy.data.worlds.new('Night')
    scene.world.color=k.col('midnight')[:3]
    scene.view_settings.view_transform='Standard'
    scene.view_settings.exposure=-1.65
    r=scene.render
    r.engine='CYCLES'
    r.threads_mode='FIXED'
    r.threads=16
    r.fps=24
    r.use_persistent_data=True
    r.resolution_percentage=100
    r.resolution_x,r.resolution_y=1920,1080
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    cy=scene.cycles
    cy.seed=g.seed
    cy.use_denoising=True
    cy.denoiser='OPENIMAGEDENOISE'
    cy.use_adaptive_sampling=True
    cy.adaptive_threshold=.05
    cy.adaptive_min_samples=8
    cy.max_bounces=8
    cy.diffuse_bounces=1
    cy.glossy_bounces=3
    cy.transmission_bounces=8
    cy.sample_clamp_indirect=4
    if device=='gpu':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use=d.type=='OPTIX'
        if not any(d.use for d in prefs.devices):
            raise RuntimeError('No OptiX device')
        cy.device='GPU'


class Take:
    def __init__(self,shot,opts):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        g.current=None
        g.rng.seed(g.seed)
        g.materials()
        import gr_club_probe as stage
        self.s=shot
        self.scene=bpy.context.scene
        self.start=voice.SHOTS[shot]['start_frame']
        self.length=voice.SHOTS[shot]['frames']
        self.keys=sorted(set([1,*CUES[shot],self.length]))
        self.scene.frame_end=self.length
        prepare(self.scene,opts.get('device','cpu'))
        club.shot=shot
        if shot=='5':
            stage.approved('6')
            from gr_ringside_live import Listener
            self.listener=Listener(club.signal,MUSIC)
            self.rig=bpy.data.objects['probe']
            for obj in self.scene.objects:
                if obj.instance_collection and obj.instance_collection.name in (*gr_band.NAMES.values(),'Mic'):
                    obj.hide_render=True
        else:
            stage.stock('Deck Drop Wings Mic Stool Side Valance Vibes Bongos Bass Kit Horn'
                        +(' VIP TV Chair' if shot=='7' else ''))
            valance,front=club.stage()
            valance.hide_render=True
            front[0].hide_render=shot not in ('4','7','36')
            self.rig=None if shot=='4' else stage.player()
            if self.rig:
                stage.spot()
            club.light((0,3.8,2.55),'key',210,.32,(0,5.74,1.83),78).data.spot_blend=1
            if shot=='7':
                self.ringside(stage)
            if shot=='36':
                self.beams=Beams()
            if shot=='51':
                before=set(self.scene.objects)
                self.watch=Watch()
                self.timepiece=set(self.scene.objects)-before
                self.softboxes=[o for o in self.scene.objects if o.name.startswith('Softbox')]
                # Net down the moving hot spot on the glass. The eye and the
                # dial must remain the two brightest points of the swing.
                for box in self.softboxes:
                    shader=g.Shader(box.active_material)
                    em=next(n for n in shader.tree.nodes if n.type=='EMISSION')
                    src=em.inputs['Strength'].links[0].from_socket
                    shader.set(em.inputs['Strength'],shader.math('MULTIPLY',.14,src))
        # Re-lay the microphone lead and its three strips of tape clear of
        # the performer's toe line, in this local append of the set only.
        for obj in bpy.data.collections['Deck'].objects:
            if obj.name.startswith('Gaffer'):
                obj.location.y-=.236
                obj.hide_render=shot not in ('4','36','7')
        if shot in ('4','36','7'):
            lead=next(o for o in bpy.data.collections['Mic'].objects if o.name.startswith('Braided lead'))
            for spline in lead.data.splines:
                for point in spline.points:
                    if point.co.z<.01:
                        point.co.y-=.236
        self.band=None if opts.get('mode') in ('marks','check') else gr_band.from_stage(opts.get('band','v2'))
        self.cameras={n:k.camera('Locked '+n,*CAMERAS[n]) for n in (
            ['watch','face','lens'] if shot=='51' else [shot])}
        self.players={}
        for n in (['watch','face'] if shot=='51' else [shot]):
            *mark,yaw=BLOCK[n]
            self.players[n]=Presenter(mark,yaw,n in ('15b','watch'))
        target=V((-.035,3.425,1.77))
        self.key=club.light((-1.22,1.46,3.76),'ivory',265 if shot=="15b" else 760 if shot!='36' else 390,.24,target,41)
        self.key.data.spot_blend=.65
        self.key.visible_glossy=False
        club.light((1.49,1.81,2.49),'ivory',65,.98,target).visible_glossy=False
        club.light((-.39,4.137,2.81),'key',79,.71,target).visible_glossy=False
        if shot in ('4','15','51','23','47'):
            self.bounce=club.light((-.3,2.42,2.19),'ivory',23,.54,(-.12,3.31,1.89))
        if shot in ('15b','51'):
            club.light((.34,2.06,1.92),'ivory',12,.63,(.80,2.966,1.476)).visible_glossy=False
        self.scene.frame_set(1)
        self.marks={}

    def ringside(self,stage):
        with bpy.data.libraries.load(str(g.library)) as (_,data):
            data.collections=['Owner reverse']
        g.place('VIP',(-1.4,1.46,0))
        g.place('TV',(-1.4,1.46,0),-.52)
        g.place('Chair',(-.69,1.32,0),1.32)
        g.place('Owner reverse',(-.69,1.32,0),-1.54)
        owner=bpy.data.collections['Owner reverse']
        head=next(o for o in owner.all_objects if o.type=='ARMATURE').pose.bones['mixamorig:Head']
        head.rotation_mode='XYZ'
        head.rotation_euler.y=-.54
        club.tv.set_back(g.place('Chair',(-2.29,1.71,0),-.79))
        self.card=tent()
        self.card.rotation_euler.z=.73
        club.parquet()
        g.box('House return',(-6.96,2,2.3),(.2,12,5),g.velvet)
        club.light((-2.55,.18,2.64),'ivory',164,1.35,CHAIR)
        club.light((.4,1.7,2.93),'rim',117,1.1,(-1.2,1.45,.95))

    def flight(self,f):
        rise=ease(f,TAKEOFF,CLEAR+5)
        cross=ease(f,34,86)
        lower=ease(f,72,LAND)
        # Swing downstage of the microphone and its lead. Tuck the elbows
        # while lifting past the seat back. The turn happens above the table.
        p=CHAIR.lerp(V((.84,3.27,1.376)),cross)
        p.y-=.54*sin(pi*cross)
        p.z=.712+1.014*rise-.350*lower
        self.rig.location=p
        self.rig.rotation_euler=(-.32+.29*rise-.092*lower,0,
                                 2.35-1.05*rise-1.89*ease(f,47,87))
        for side,sign in [('l',-1),('r',1)]:
            bpy.data.objects['probe.shoulder_'+side].rotation_euler.y=sign*(.14+.20*rise)
            self.rig['arm_'+side]=.44+.255*rise-.22*lower
        self.card.location=(-2.325,1.642,.5122)
        self.card.scale.z=.001+.999*ease(f,33,47)
        club.tv.tune('7',f)

    def performer(self,f):
        s=self.s
        actor=self.actor
        # Relaxed offset stance. Track the two soles separately on the entrance.
        travel=V((0,0,-.009))
        shoes=[V((0,0,0)),V((0,0,0))]
        turn=0
        look=.08*sin(.06*f)
        tip=.025
        if s=='4':
            travel.x=.275*(1-ease(f,1,VOLUNTEER+3))
            for j in range(2):
                t=ease(f,1+6*j,11+7*j)
                shoes[j]=V((.275*(1-t),0,.049*sin(pi*t)))
            look=.21-.14*ease(f,6,25)
        if s=='7':
            look=-.65+1.59*ease(f,38,88)
            turn=.36*ease(f,48,87)
            tip=-.16
        if s=='5':
            tip=-.34
        if s=='15b':
            travel.x=.203*ease(f,2,TODAY)
            travel.z-=.027
        actor.torso(travel,.014,0,.022,.024,turn,.54+.35*sin(.09*f),look,tip,.037)
        for i,side in enumerate(SIDES):
            actor.leg(side,T(shoes[i]+Z*SOLE_LIFT))
        a=actor.mark+travel
        lateral,front=actor.lateral,actor.forward
        for side,sign in zip(SIDES,(-1,1)):
            point=False
            goal=a+.258*sign*lateral+.119*front+.914*Z
            direction=.4*front-.9*Z
            thumb=front+.47*Z
            curl=.30
            spread=.067
            offset=None
            if s=='4':
                gesture=ease(f,4,22)*(1-ease(f,44,78))
                goal+=gesture*(.238*front+.166*Z+sign*.104*lateral)
                direction=front+(.83*gesture-.42)*Z
                thumb=Z-sign*lateral
            elif s=='5' and sign>0:
                t=ease(f,1,SCREEN)*(1-ease(f,55,100))
                goal=V((-.433-.155*t,2.732-.119*t,1.875-.220*t))
                direction=(-.40,-.65,-.78)
                thumb=(.42,-.63,.65)
                direction=V(direction)+Z*(.09-.13*ease(f,5,SCREEN+4))
                gr_hands.solo(actor,side,goal,direction,thumb,'point',.37*sin(f*.12))
                continue
            elif s=='7' and sign<0:
                call=ease(f,1,BECKON)*(1-ease(f,45,79))
                goal+=call*(.329*front+.387*Z)
                direction=front+.44*Z
                thumb=lateral
                curl=.1+.75*ease(f,BECKON,25)*(1-ease(f,25,34))
            elif s in ('23','47'):
                fan=ease(f,2 if s=='23' else THEN-7,DARLING if s=='23' else SPREAD)
                goal=a+front*.325+sign*lateral*(.105+.154*fan)+(1.00+.17*fan)*Z
                direction=Z-.64*sign*lateral
                thumb=-sign*lateral-.71*front
                curl=.36
                spread=.034
            elif s=='36' and sign<0:
                touch=ease(f,8,CONTACT)*(1-ease(f,CONTACT,57))
                goal+=touch*(.31*front+.508*Z)
                direction=(-.224,-.882,-.44)
                thumb=(.89,0,.24)
                point=True
                if touch>0:
                    # Finger arrives at the crown on the snare accent.
                    hover=ease(f,6,25)*(1-ease(f,36,58))
                    tap=ease(f,25,CONTACT)*(1-ease(f,CONTACT,36))
                    offset=V((-.165,3.425,1.31)).lerp(V((-.32,3.18,2.132)),hover)
                    offset+=V((.137,.045,0))*sin(pi*hover)-.08717*tap*Z
            if self.insert and sign<0:
                if s=='15b':
                    t=ease(f,5,TODAY)
                    lag=ease(f,12,TODAY+4)
                    arc=sin(pi*t)
                    goal=V((.481+.446*t,2.913-.048*arc,1.363-.022*arc+.148*lag))
                    direction=(.82+.175*lag,.045,.42-.21*lag)
                    thumb=(-.48-.44*lag,-.12,.91-.31*lag)
                    close=ease(f,ORDERS-3,TODAY+4)
                    direction=V(direction)+(.077*sin(pi*lag)-.098*close)*Z
                    gr_hands.solo(actor,side,goal,direction,thumb,'reach',
                                  .39*sin(.069*f)-.21*arc,close)
                else:
                    tilt=sin(pi*phase(self.start+f-1))
                    goal=PIN+V((-.113,0,.043))
                    gr_hands.solo(actor,side,goal,(.95,.016*tilt,-.28+.034*tilt),
                                  (.29,.02,.98),'pinch',.22*tilt,offset=PIN+V((.0024,.006,.0236)))
                continue
            if s in ('5','15b') or self.insert:
                gr_hands.solo(actor,side,goal,direction,thumb,'low',.33*sin(.1*f))
                continue
            actor.pose_hand(side,goal,direction,thumb,curl,spread,point,offset)

    def pose(self,f,check=False):
        s=self.s
        self.scene.frame_set(f)
        self.angle=next(c['plate'] for c in CUTS if c['first']<=f<=c['last']) if s=='51' else s
        self.camera=self.scene.camera=self.cameras[self.angle]
        self.insert=self.angle in ('watch','lens','15b')
        self.actor=self.players['watch' if self.angle=='lens' else self.angle]
        for obj in self.players.values():
            obj.show(obj is self.actor,self.insert)
        self.performer(f)
        if s in ('5','7'):
            from gr_seated_hands import owner
            owner(bpy.data.collections['Owner reverse'],f)
        if self.rig:
            sing,led=voice.drive(s,f)
            self.rig.rotation_euler=(-.087,0,-.419)
            if s=='5':
                self.rig.rotation_euler=(-.32,0,2.35-.032*sin(pi*ease(f,2,58)))
                club.signal.pose(sing,0)
                club.tv.tune(s,f,club.signal)
                self.listener.pose(f,self.start+f-1,self.rig,led)
            elif s=='7':
                self.flight(f)
            elif s=='15b':
                aim(self.rig,self.actor.finger('Right','Middle'))
            elif s=='51':
                self.bounce.visible_glossy=self.angle!='lens'
                for box in self.softboxes:
                    box.visible_glossy=self.angle!='lens'
                for obj in self.timepiece:
                    obj.hide_render=not self.insert
                self.watch_centre=self.watch.pose(phase(self.start+f-1))
                if self.insert:
                    aim(self.rig,self.watch_centre)
            elif s=='36':
                self.beams.pose(f)
        if not check:
            gr_band.perform(self.band,s,f)
        bpy.context.view_layer.update()


    def pixel(self,pt):
        x,y,z=world_to_camera_view(self.scene,self.camera,V(pt))
        return [round(1920*x,2),round(1080*(1-y),2)] if abs(z)>1e-7 else None

    def record(self,f):
        pts=self.actor.points()
        key=self.key.location-pts['head']
        inverse=self.camera.matrix_world.inverted()
        behind=[name for name,pt in pts.items() if (inverse@pt).z>=0]
        data=dict(frame=f,edit=self.start+f-1,camera=self.angle,
                  pixels={n:self.pixel(p) for n,p in pts.items()},
                  metres={n:list(p) for n,p in pts.items()},
                  key_from_world=list(key.normalized()),
                  key_from_camera=list(self.camera.matrix_world.to_3x3().inverted()@key.normalized()),
                  behind_camera=behind,
                  cropped_to_right_arm=self.insert,
                  arm_insert=self.insert)
        if self.rig:
            data['probe_px']=self.pixel(self.rig.location)
        if self.s=='51' and self.insert:
            data['watch_px']=self.pixel(self.watch_centre)
            if (inverse@self.watch_centre).z>=0:
                behind.append('watch')
        self.marks[f]=data

    def save(self,out):
        meta=dict(shot=self.s,resolution=[1920,1080],origin='upper left, y increases down',
                  projection='Signed perspective. Ignore behind_camera entries for placement. Feet mark the deck under each ankle.',
                  key_direction='unit vector toward source, camera +Y up and +Z toward viewer',
                  camera={n:dict(position=list(c.location),aim=CAMERAS[n][1],lens_mm=c.data.lens,
                                 sensor_mm=c.data.sensor_width,focus_m=c.data.dof.focus_distance,
                                 f_stop=c.data.dof.aperture_fstop) for n,c in self.cameras.items()},
                  frames=self.marks)
        (out/'marks.json').write_text(json.dumps(meta,indent=2)+'\n')
        if self.s=='51':
            (out/'cuts.json').write_text(json.dumps(crowd_cuts(),indent=2)+'\n')

    def render(self,path,width,samples,visible=False,shadow=False):
        if path is not None and path.exists():
            return
        r=self.scene.render
        self.actor.show(visible or self.insert,self.insert,shadow)
        if self.angle=="lens":
            # Flag the bright cuff and its double reflection in the moving glass.
            for part in self.actor.parts:
                part.visible_glossy=False
        r.resolution_x,r.resolution_y=width,width*9//16
        self.scene.cycles.samples=samples
        if path is None:
            bpy.ops.render.render(write_still=False)
            return
        path.parent.mkdir(parents=True,exist_ok=True)
        r.filepath=str(path)
        start=time.monotonic()
        bpy.ops.render.render(write_still=True)
        print('Plate',path.name,width,samples,round(time.monotonic()-start,3),flush=True)


def m6_motion(take,opts,*,render=None,**pose_args):
    """Motion PNGs only, directly in out. Keep local numbers across cut gaps."""
    out=Path(opts['out']).resolve()
    if not any(out.is_relative_to(k.ROOT/d) for d in ('scratch','assets/gen/blender/m6/plates')):
        raise ValueError('Use scratch or the M6 plates tree')
    width,height=map(int,opts['res'].split('x'))
    samples=int(opts['spp'])
    if width<=0 or height*16!=width*9 or samples<1:
        raise ValueError('Expected 16:9 resolution and positive spp')
    frames=[]
    if 'picks' in opts:
        frames=list(map(int,opts['picks'].split(',')))
    else:
        for span in opts['frames'].split(','):
            first,last=map(int,span.split(':'))
            if last<first:
                raise ValueError(span)
            frames.extend(range(first,last+1))
    if not frames or min(frames)<1 or max(frames)>take.length:
        raise ValueError(f'Outside shot {take.s}')
    out.mkdir(parents=True,exist_ok=True)
    draw=render or take.render
    warmup=int(opts.get('warmup',0))
    for f in frames:
        path=out/f'{take.s}_{f:03}.png'
        if path.is_file() and path.stat().st_size:
            continue
        if warmup:
            # M4 rendered 128-sample keys before these 32-sample sequences.
            # Cycles retains sampling data across renders. Recreate that state
            # for CHECK only, without writing a key or changing the seed.
            take.pose(1)
            take.render(None,64,warmup)
            warmup=0
        start=time.monotonic()
        take.pose(f,**pose_args)
        # Publish only complete frames. An interrupted render can be restarted.
        tmp=out/('.'+path.name)
        tmp.unlink(missing_ok=True)
        draw(tmp,width,samples)
        tmp.replace(path)
        print('Rendered',path,round(time.monotonic()-start,3),'s',flush=True)


def run(shot,opts):
    mode=opts.get('mode','all')
    if mode=='m6':
        return m6_motion(Take(shot,opts),opts)
    out=Path(opts['out']).resolve()
    if mode in ('check','proof') or ',' in opts['shot']:
        out=out/shot
    out.mkdir(parents=True,exist_ok=True)
    start=time.monotonic()
    take=Take(shot,opts)
    print('Stage',shot,round(time.monotonic()-start,2),flush=True)
    requested=opts.get('picks')
    picks=take.keys if not requested else [int(x) for x in requested.split(',')]
    if mode=='marks':
        for f in take.keys:
            take.pose(f,check=True)
            take.record(f)
        take.save(out)
        return
    if mode=='check':
        from gr_plate_checks import inspect
        inspect(take,out,picks if requested else range(1,take.length+1))
        return
    if mode in ('proof','keys','all'):
        for f in picks:
            take.pose(f)
            take.record(f)
            stem=f'{shot}_{f:03}'
            standin=out/(stem+'_standin.png')
            if mode=='proof':
                take.render(standin,int(opts.get('width',768)),int(opts.get('spp',12)),True)
            else:
                clean=out/(stem+'.png')
                take.render(clean,1920,128)
                if take.insert:
                    shutil.copyfile(clean,standin)
                else:
                    take.render(standin,1920,128,True)
                    if shot in ('7','36'):
                        take.render(out/'shadows'/(stem+'.png'),1920,128,shadow=True)
        take.save(out)
    if mode in ('motion','all'):
        first,last=map(int,opts.get('frames',f'1:{take.length}').split(':'))
        for f in range(first,last+1):
            image=out/'motion'/f'{shot}_{f:03}.png'
            if not image.exists():
                take.pose(f)
                take.render(image,960,32)
    print('Finished',shot,round(time.monotonic()-start,2),flush=True)


if __name__=='__main__':
    try:
        args=dict(arg.split('=',1) for arg in sys.argv[sys.argv.index('--')+1:])
        for shot in args['shot'].split(','):
            run(shot,args)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)

