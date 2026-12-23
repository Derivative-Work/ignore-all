"""The house answers. All moves are seekable from the local word score.
Use each seated club rig as its own reference, including the sculpted evening wear.
"""
import json
from math import sin,cos,pi,tau,atan2
import numpy as np
import bpy
from mathutils import Vector as V, Matrix
import gr_kit as g
import sr_kit as k
import glass_room as room
import gr_club_exit as exit32
import gr_club_inserts as dining
import gr_club_probe as stage
import club_probe as voice
import gr_band
from gr_motion import Body, smooth, follow, filtered, T, I, Z, around
from gr_presenter import frame, SIDES

X,Y=V((1,0,0)),V((0,1,0))
WORD_START={'14':[6,32,37,56],'15a':[3,19,26,45],'33':[9,43],
            '51':[6,33,38,57,326,351,357,383]}
LINES=json.loads((k.ROOT/'timing/words.json').read_text())['lines']
def score(shot):
    start=voice.SHOTS[shot]['start_frame']
    timing=[(round(w['start']*24)+121-start,round(w['end']*24)+121-start)
            for line in LINES for w in line['words']
            if round(w['start']*24)+121-start in WORD_START[shot]]
    assert [a for a,b in timing]==WORD_START[shot]
    return timing

def expression(p):
    """Lip corners and cheeks lifted around a separate open-jaw key.
    Fit the upper dentition from the CC0 MPFB teeth_base to the lip split.
    """
    skin=p.skin
    pts=coords(skin.data)
    x,y,z=pts.T
    _,front,split=(pts[474]+pts[493])*.5
    corners=np.exp(-((abs(x)-.022)/.012)**2-((z-split)/.017)**2-((y-front)/.024)**2)
    cheek=np.exp(-((abs(x)-.039)/.022)**2-((z-split-.025)/.029)**2-((y-front)/.039)**2)
    smile=skin.shape_key_add(name="Smile to the stage",from_mix=False)
    offset=np.stack((x*.21*corners,.003*corners,.009*corners+.004*cheek),axis=1)
    smile.data.foreach_set("co",(pts+offset).astype('f').ravel())
    # Shape the dental insert to the actual morphed head, not the unisex basis.
    face=skin.shape_key_add(name='Lip registration',from_mix=True)
    x0,front,split=(face.data[474].co+face.data[493].co)*.5
    skin.shape_key_remove(face)
    if p.feature=='drink':
        # The lip curtain hides this guest's incisors on the open vowel.
        return smile
    path=k.ROOT/'assets/mpfb/assets_pack/teeth/teeth_base/teeth_base.obj'
    verts,faces=[],[]
    for line in path.read_text().splitlines():
        vals=line.split()
        if line.startswith('v '):
            a,b,c=map(float,vals[1:])
            verts.append((x0+.118*a,front+.009+.131*(1.32-c),split-.005+.116*(b-6.21)))
        if line.startswith('f '):
            indices=[int(v.split('/')[0])-1-2860 for v in vals[1:]]
            if min(indices)>=0:
                faces.append(indices)
    g.current=p.collection
    teeth=g.mesh('MPFB upper arch',(0,0,0),g.material('cream',rough=.47,glow=.105),verts[2860:],faces,smooth=True)
    g.current=None
    teeth.parent=p.rig
    teeth.matrix_parent_inverse=skin.matrix_parent_inverse.copy()
    teeth.matrix_basis=skin.matrix_basis.copy()
    grip=teeth.vertex_groups.new(name='mixamorig:Head')
    grip.add(list(range(len(teeth.data.vertices))),1,'REPLACE')
    teeth.modifiers.new('Maxilla','ARMATURE').object=p.rig
    return smile



def coords(mesh):
    buf=np.empty(3*len(mesh.vertices),'f')
    mesh.vertices.foreach_get('co',buf)
    return buf.reshape(-1,3)

def world(pts,m):
    mat=np.asarray(m)
    return pts@mat[:3,:3].T+mat[:3,3]

def arc(m,t):
    return I.lerp(m,t)

def skin_points(obj,graph):
    vm=obj.evaluated_get(graph)
    return world(coords(vm.data),vm.matrix_world)

class Patron(Body):
    at=gr_band.Player.at
    set=gr_band.Player.set

    def __init__(self,i,identity,seat,angle,centre,booth,match=False):
        self.number=i
        self.code=identity
        name=identity if match or identity not in bpy.data.collections else f'{identity} row {i}'
        spec=list(dining.GUESTS[identity])
        self.chair=None
        if name!=identity:
            if spec[0]%2:
                spec[1]=('plum','midnight','lipstick','royal','oxblood')[i%5]
            else:
                spec[1]=('midnight','ink','walnut','oxblood')[i%4]
            dining.GUESTS[name]=tuple(spec)
        self.feature=spec[4]
        self.prev=match
        if booth:
            # Reuse 32's exact positions, azimuth, raised finger and jaw rig.
            delay=i//2+(i%2)-1 if match else i%3
            self.old=exit32.Guest(name,seat,angle/.41,delay)
            self.vowel=self.old.vowel
        else:
            dining.seat(name,seat,pi+angle)
            self.vowel=exit32.open_jaw(bpy.data.collections[name])
            self.chair=next(o for o in reversed(list(bpy.context.scene.objects))
                       if o.instance_collection and o.instance_collection.name=='Chair'
                            and (o.location-V(seat)).length<.12)
            self.chair_base=self.chair.location.copy()
            self.chair_yaw=self.chair.rotation_euler.z
        self.collection=c=bpy.data.collections[name]
        self.instance=next(o for o in bpy.context.scene.objects if o.instance_collection==c)
        self.seat=V(seat)
        self.booth=booth
        self.rig=rig=next(o for o in c.all_objects if o.type=='ARMATURE')
        self.skin=next(o for o in c.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
        self.suit=next(o for o in c.all_objects if 'elegantsuit' in o.name)
        self.shoes=next(o for o in c.all_objects if 'shoes' in o.name)
        self.skirt=None
        self.phase=(i*2.39996)%tau
        self.glass=[]
        for part in c.objects:
            if part.name.startswith('Knife pleats'):
                self.skirt=part
                self.seated=coords(part.data)
            elif part.name.startswith(('Blind hem','Bow','Knot')):
                # These suits already have a woven four-in-hand in their UVs.
                part.hide_render=True
            elif part.name.startswith('Pearl') and not part.parent:
                dining.evening.on_bone(part,rig)
            elif self.feature=='drink' and not part.parent:
                self.glass.append((part,part.location.copy()+V((0,0,.060))))
        # Opening frame of 33 must match the outgoing back-row six, before
        # the next syllable takes their weight off the banquet cushions.
        if match:
            self.old.shout(86)
        if not match:
            self.instance.scale.x*=1+.064*sin(i*11.2)
            self.instance.scale.y*=1+.045*cos(i*5.33)
        bpy.context.view_layer.update()
        self.bones={b.name.split(':')[-1]:b for b in rig.pose.bones}
        if identity=='Call' and not match:
            for idx in range(1,4):
                self.bones['RightHandIndex'+str(idx)].rotation_euler.x=.042
            bpy.context.view_layer.update()
        self.origin={n:rig.matrix_world@b.matrix for n,b in self.bones.items()}
        self.base={n:b.matrix_basis.copy() for n,b in self.bones.items()}
        self.metrics={}
        self.moved={}
        self.prepare_body()
        self.world=self.instance.matrix_world.copy()
        self.table=self.world.inverted()@V(centre)
        self.radius=(.72 if booth else 1)*.444
        self.top=.747/self.instance.scale.z
        self.palm='Left' if self.feature in ('chin','raise','aside') else 'Right'
        self.accent='Right' if self.palm=='Left' else 'Left'
        self.table_grip=self.brace()
        self.look=atan2(seat[0],3.41-seat[1])-angle
        self.stand={}
        for side in SIDES:
            hip,knee,ankle=[self.at(side+n) for n in ('UpLeg','Leg','Foot')]
            self.stand[side]=min(.452,(knee-hip).length+(ankle-knee).length+ankle.z-hip.z-.018)
        self.up=min(self.stand.values())
        self.move=-(self.at('LeftFoot').y+self.at('RightFoot').y)*.43
        if self.skirt:
            # Preserve the pleating, open the darts over the knees on the way up.
            a,v=np.meshgrid(np.linspace(-pi/2,pi/2,113),np.linspace(0,1,31))
            a,v=a.ravel(),v.ravel()
            wav=(.011*np.sin(15*a+1.4*v+i)+.008*np.sin(26*a-2*v+i))*(.2+.8*v)
            w=.151+.158*v+wav
            self.hanging=np.stack((np.sin(a)*w,.031-np.cos(a)*(.184+.085*v+wav),
                              self.at('Spine').z+.066-.646*v+.012*np.cos(7*a)*v),axis=1)
        # Limit the hanging jacket tail and the back of the skirt to the
        # upholstered surface. The proxy follows the actual sliding chair.
        self.cushion()
        self.dye(i,match)
        self.smile=expression(self)
        if self.feature=='chin' and match:
            # Keep 32's bone matrices at the cut. Offset the inherited contact
            # between the curled tips and the chin as she starts to shout.
            groups={w.index for w in self.skin.vertex_groups if 'RightHand' in w.name}
            patch=self.skin.vertex_groups.new(name='Chin rest')
            for vert in self.skin.data.vertices:
                weight=sum(w.weight for w in vert.groups if w.group in groups)
                if weight>0:
                    patch.add([vert.index],min(1,weight),'REPLACE')
            pad=self.chin=self.skin.modifiers.new('Fingertip clearance','DISPLACE')
            pad.direction='X'
            pad.vertex_group=patch.name
            pad.mid_level=0
            pad.strength=0
        if self.glass:
            # Set the stem tangent to the curled fingers. Keep the bowl above the thumb.
            graph=bpy.context.evaluated_depsgraph_get()
            glass=next(p for o,p in self.glass if o.name.startswith('Champagne coupe'))
            hand=skin_points(self.skin,graph)-np.asarray(glass)
            zone=hand[(hand[:,2]>.014)&(hand[:,2]<.084)]
            nearest=zone[np.argmin(np.linalg.norm(zone[:,:2],axis=1))]
            dr=V((nearest[0],nearest[1],0))
            slide=dr-dr.normalized()*.0043
            self.glass=[(o,p+slide) for o,p in self.glass]
        print('Patron',i,name,round(self.up,3),round(self.move,3),flush=True)

    def cushion(self):
        if self.booth:
            # The six-seater banquette has a curved front and shallow crown.
            centre=self.world@self.table+V((0,-.39,.471))
            back=self.seat-centre
            axis=atan2(back.x,-back.y)
            # Transform the arc from set space to allow for the patron's build.
            pts=[self.world.inverted()@(centre+V((r*sin(axis+u*.05),-r*cos(axis+u*.05),0)))
                 for u in range(-20,21) for r in (.615,1.025)]
            faces=[(i,i+1,i+3,i+2) for i in range(0,80,2)]
        else:
            pts=[(x,y,.513) for x,y in [(-.241,-.212),(.241,-.212),(.241,.212),(-.241,.212)]]
            faces=[(0,1,2,3)]
        g.current=self.collection
        proxy=g.mesh("Seat support",(0,0,0),g.dark,pts,faces)
        g.current=None
        proxy.hide_render=True
        proxy.display_type='WIRE'
        self.proxy=proxy
        mod=self.suit.modifiers.new("Sit on upholstery","SHRINKWRAP")
        mod.target=proxy
        mod.wrap_method='PROJECT'
        mod.use_project_z=True
        mod.use_negative_direction=False
        mod.use_positive_direction=True
        mod.project_limit=.114

    def dye(self,i,match):
        if match or i<6:
            return
        for part in self.collection.all_objects:
            if part.type!='MESH' or not part.parent==self.rig or part==self.suit:
                continue
            hair=any(key in part.name for key in ('braid','bob','hair','afro','short','ponytail'))
            if not hair and part!=self.skin:
                continue
            for slot in part.material_slots:
                if slot.material is None or not slot.material.use_nodes:
                    continue
                if not hair and not 'skin' in slot.name.lower():
                    continue
                m=slot.material=slot.material.copy()
                tree=m.node_tree
                bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
                if bs is None:
                    continue
                base=bs.inputs['Base Color']
                dye=tree.nodes.new('ShaderNodeMixRGB')
                dye.blend_type='MIX' if hair else 'MULTIPLY'
                dye.inputs[0].default_value=(.76 if i%3==0 else .35) if hair else .31
                dye.inputs[2].default_value=([(.053,.014,.009,1),(.19,.067,.024,1),
                    (.011,.007,.019,1),(.38,.29,.22,1)][i%4] if hair else
                    (.83+.25*cos(i),.77+.24*cos(i),.71+.23*cos(i),1))
                if base.is_linked:
                    tree.links.new(base.links[0].from_socket,dye.inputs[1])
                else:
                    dye.inputs[1].default_value=base.default_value
                tree.links.new(dye.outputs[0],base)

    def brace(self):
        side=self.palm
        sign=1 if side=='Left' else -1
        n=side+'Hand'
        w=self.at(n)
        fingers=self.at(n+'Middle1')-w
        across=self.at(n+'Index1')-self.at(n+'Pinky1')
        # Follow the rim, slightly to the side of the place setting.
        a=self.table.xy.to_3d().normalized()
        t=V((-a.y,a.x,0))
        centre=self.table-a*(self.radius+.003)+t*.092*sign
        # Offset to the measured lowest fingertip on each cuff pattern.
        pad={'Call':17.78,'Look':19.57,'Listen':23.02,'Bid':21.29,'Applaud':15.76,
             'Aside':19.14,'Watch':19.12,'Answer':23.85,'Toast':19.09,'Lean':18.72}
        centre.z=self.top+.027+(pad[self.code]+.6)*.001
        rot=frame(a,-sign*t)@frame(fingers,across).inverted()
        return T(centre-.078*a)@rot@T(-w)

    def cue(self,shot):
        self.s=shot
        i=self.number
        offset=(-1,0,1,0,2,-1,1)[i%7]
        times=np.arange(-48,490,dtype=float)
        jaw=np.zeros_like(times)
        attack=jaw.copy()
        for onset,end in score(shot):
            elapsed=times-onset-offset
            width=max(3,min(32,end-onset))
            u=np.clip((elapsed+2)/3,0,1)*np.clip((width+3-elapsed)/4,0,1)
            jaw=np.maximum(jaw,u*(.33+.66*np.cos((.265+.012*(i%4))*(elapsed-1))**2))
            attack+=np.exp(-((elapsed-1.3)/(4.5+.33*(i%6)))**2)
        self.vowels=jaw
        self.shout=filtered(attack,1.8,2)
        self.lag=follow(attack,2+.14*(i%6))
        self.sink=follow(self.shout,3.4)
        self.lead=(-10+(i*7%13)) if shot=='14' else (4+i*5%19)
        if shot in ('15a','51'):
            self.lead=-52
        self.duration=21+i*5%9

    def pose(self,f):
        j=f+48
        i=self.number
        phi=self.phase
        r=f-self.lead
        up=smooth((r-4)/self.duration)
        bend=smooth((r+5)/14)*(1-smooth((r-10)/self.duration))
        active=smooth((f-1)/6) if self.s=='33' else 1
        if self.feature=='chin' and self.prev:
            clearance=.012+.008*smooth((f-1)/2) if i==1 else .027
            self.chin.strength=-clearance*(1-smooth((f-4)/3)) if self.s=='33' else 0.
        bend*=active
        amp=self.shout[j]*active
        lag=self.lag[j]*active
        echo=self.sink[j]*active
        sway=sin(f*(.067+.003*(i%7))+phi)
        breathe=sin(f*.123+phi*.8)
        turn=smooth((f-({'14':67,'15a':58,'33':64,'51':398}[self.s]))/16)
        laugh=turn*(.5+.5*sin(f*.46+phi))
        self.smile.value=active*(.72+.128*sway+.15*abs(laugh))
        self.vowel.value=.83*max(self.vowels[j],.39*abs(laugh),.073+.053*breathe)*active
        shift=up*up*(3-2*up)
        travel=V(((.036*sway+.012*sin(.21*f+phi))*up,
                  -self.move*(.23*bend+.94*shift)-.018*amp*up,
                  self.up*up-.014*lag*up+.006*breathe*up))
        if self.chair:
            push=smooth((r+1)/22)
            self.chair.location=self.chair_base+(.161 if i%3==2 else .224)*push*(self.world.to_3x3()@Y)
            self.chair.rotation_euler.z=self.chair_yaw+.208*push*(-1 if i%2 else 1)
            self.proxy.matrix_world=self.world.inverted()@T(self.chair.location)@Matrix.Rotation(self.chair.rotation_euler.z,4,'Z')
        self.up_now=up
        self.travel=travel
        to_stage=min(.99,max(-.99,self.look))
        # Shoulder rotation eases in before the torso. Heads turn to table companions.
        friend=1 if i%2 else -1
        if i>=16:
            friend=(-1,1,1)[(i-16)%3]
        glance=(.62*friend*turn+.069*sway+.057*sin(.049*f+phi))
        if i==16:
            glance-=.28*up
        returning=self.s=='51' and f>=295
        if returning and i in (6,7):
            # Catch one another's eye on the pickup, then call out to the stage.
            glance+=((.96 if i==6 else .67)*friend)*(1-smooth((f-299)/22))
            if i==6:
                glance-=.31
        torso_turn=up*to_stage*.39+.034*sway*active
        torso_turn+=(.217 if self.palm=='Right' else -.217)*bend
        tip=.134*lag-.082*amp-.13*echo-.073*turn
        self.torso(travel,.067*sway*up,.024*up*breathe,
                   .516*bend+.082*amp-.093*up,.038*sway*active,torso_turn,
                   active*(.46+.54*breathe+.59*amp),
                   active*(glance+(.0 if self.booth else to_stage*.62)*up),
                   tip-.24*bend-.047*active,.073*sway*active)
        for side in SIDES:
            self.leg(side,I,knee_out=.068+.105*up)
        # Preserve the original seated rig on the cut. The new knee planes
        # then blend into the planted sole solution over the first few frames.
        if self.s=='33' and f==1:
            for side in SIDES:
                for part in ('UpLeg','Leg','Foot'):
                    name=side+part
                    self.bones[name].matrix_basis=self.base[name]
        if self.skirt:
            cloth=self.seated*(1-up)+(self.hanging+np.array(travel))*up
            cloth[:,1]-=.043*bend*np.clip((cloth[:,2]-.57)*6,0,1)
            cloth[:,0]+=.012*up*sin(.106*(f-4)+phi)*np.clip((.80-cloth[:,2])*3,0,1)
            self.skirt.data.vertices.foreach_set('co',cloth.astype('f').ravel())
            self.skirt.data.update()
        load=smooth((r+4)/13)*(1-smooth((r-12)/(self.duration*.53)))
        self.load=load
        for side,sign in [('Left',1),('Right',-1)]:
            wrist=self.at(side+'Hand')
            n=side+'Hand'
            new_chin=self.feature=='chin' and not self.prev and side==self.accent
            # Alternate cheers, toasts, a cupped hand, and individual points.
            if side==self.palm:
                released=T(V((.25*sign,-.254-.042*lag+travel.y,.929+.08*sway+.079*echo)))@T(-wrist)
                grip=I.lerp(released,up)
                grip=grip.lerp(self.table_grip,load)
            elif self.feature=='drink':
                pos=V((.269+.051*sway,-.215-.052*amp+travel.y,1.083+.264*up+.111*lag+.031*breathe))
                grip=T((pos-wrist)*active)

            else:
                elbow=self.feature in ('bid','raise')
                cup=self.feature in ('aside','chin') or i in (6,20)
                if cup:
                    face=self.nod@(self.at('Head')+V((sign*.158,-.19,-.096)))
                    if returning and i==6:
                        face+=V((-.045,-.022,-.061-.15*(1-smooth((f-301)/22))))
                    face+=V((sign*.078,-.094,-.178))*turn
                    pos=face+V((.015*sway,-.027*amp,.041*echo))
                    rot=frame((-.18*sign,-.12,1),(.16*sign,1,.22))@frame(
                         self.at(n+'Middle1')-wrist,self.at(n+'Index1')-self.at(n+'Pinky1')).inverted()
                    grip=T(pos)@rot@T(-wrist)
                else:
                    pos=V((sign*((.292+.052*sway) if elbow else (.212+.089*sway)),-.288-.056*amp+travel.y,
                         (1.076 if elbow else .963)+.38*up+.206*lag+.051*breathe))
                    if returning and i==7:
                        pos+=V((-.05,-.053,-.316))*(1-smooth((f-303)/22))
                    grip=T(pos-wrist)
                    grip=around(pos,X,-.41*lag-.22*up)@grip
                    if self.feature=='raise':
                        aim=frame((-.11,-1,.30+.42*lag),(-.08,0,1))@frame(
                            self.at(n+'Middle1')-wrist,self.at(n+'Index1')-self.at(n+'Pinky1')).inverted()
                        grip=T(pos)@aim@T(-wrist)
                grip=arc(grip,1 if new_chin else active)
            # Limit the reaching arc as the torso comes away from the table.
            shoulder=self.chest@self.at(side+'Arm')
            elbow=self.at(side+'ForeArm')
            limit=(self.at(side+'Arm')-elbow).length+(wrist-elbow).length-.012
            delta=grip@wrist-shoulder
            if delta.length>limit:
                weight=1-load if side==self.palm else 1.
                grip=T(delta.normalized()*((limit-delta.length)*weight))@grip
            if self.glass and side==self.accent:
                for part,p in self.glass:
                    part.location=p+grip.translation
            self.reach(side,grip,.079*amp+.032*up,.086*lag+(.224*load if side==self.palm else 0),.31+.068*sway,
                       .068*sway,-Z+.14*Y)
            if self.s=='33' and f<7 and self.feature!="drink" and not new_chin:
                for part in ('Shoulder','Arm','ForeArm','Hand'):
                    name=side+part
                    self.bones[name].matrix_basis=self.base[name] if f==1 else self.base[name].lerp(self.bones[name].matrix_basis,active)


BOOTHS=[
    (-2.36,-1.29,('Call','Look')),(-2.36,-3.82,('Listen','Bid')),
    (-5.31,-1.29,('Applaud','Aside')),(2.36,-1.29,('Watch','Answer')),
    (5.31,-1.29,('Bid','Lean')),(-5.31,-3.82,('Listen','Watch')),
    (2.36,-3.82,('Toast','Applaud')),(5.31,-3.82,('Look','Aside'))]
TABLES=[(1.76,('Toast','Listen','Call')),(4.63,('Look','Applaud','Answer')),
        (-4.46,('Aside','Bid','Toast'))]

def cast():
    people=[]
    for row,(x,y,pair) in enumerate(BOOTHS):
        p=(x,y,.12 if y>-2 else .24)
        for a,who in zip((-.647,.647),pair):
            people.append(Patron(len(people),who,dining.booth_place(p,a),.41*a,
                                 (x,y+.39,p[2]),True,row<3))
    for x,trio in TABLES:
        for a,who in zip((-1.23,.01,1.27),trio):
            p=(x+1.033*sin(a),1.375-1.033*cos(a),0)
            people.append(Patron(len(people),who,p,.78*a,(x,1.375,0),False))
    return people

def site():
    dining.stalls(occupied=True)
    for x,y,pair in BOOTHS:
        p=(x,y,.12 if y>-2 else .24)
        g.place('Booth',p)
        dining.booth_table('Coffee' if x>0 else 'Table',p,pi)
        room.light((x,y+.39,p[2]+.974),'key',4,.085)
    for x,_ in TABLES:
        g.place('Coffee',(x,1.375,0),pi)
        room.light((x,1.375,.98),'key',4,.085)
    g.box('Rear',(0,-6,2.25),(14,.12,4.5),room.navy)
    g.place('Door',(0,-5.84,0),pi)
    g.place('Bar',(4.08,-5.573,0),pi)
    g.place('Station',(-4.02,-5.56,0),pi)
    g.place('Ceiling',(0,0,0))
    for sign in (-1,1):
        g.box('Side',(sign*7,0,2.25),(.12,12,4.5),room.navy)
        for y in (-4,-2,0,2):
            g.place('Sconce',(sign*6.74,y,2.46),-sign*pi/2)
            room.light((sign*6.42,y,2.46),'key',24,.18)
        for y in (-1,-3.4):
            room.light((3.48*sign,y+1.81,3.215),'ivory',253,2.83,
                       (3.24*sign,y-.4,1.39)).visible_glossy=False
        room.light((4.36*sign,-4.85,2.61),'key',39,1.7,(4.36*sign,-5.67,1.64))
        room.light((3.56*sign,-4.57,3.27),'key',189,1.84,(sign*2.74,-1.42,1.5))
    room.light((1.36,2.95,3.22),'ivory',215,2.85,(1.86,.42,1.31))
    room.light((-3.87,2.73,3.19),'ivory',217,2.48,(-4,.67,1.15))
    room.light((4.62,2.09,2.64),'rim',110,1.33,(2.03,.558,1.35))
    g.place('Deck',(0,0,0))
    g.place('Stool',(.84,3.27,.45))
    rig=stage.player()
    stage.spot()
    return rig

def table():
    # Keep the original back view at the early shows, the vacated place after 32.
    full=[g.place('VIP',dining.VIP),g.place('Chair',exit32.CHAIR_START,1.32),
          g.place('Owner reverse',exit32.CHAIR_START,-1.54)]
    stage.look_at_screen(bpy.data.collections['Owner reverse'])
    g.place('TV',dining.VIP,-.52)
    g.place('Chair',dining.VOLUNTEER,-.79)
    empty=[g.place('Chair',exit32.CHAIR_END,exit32.CHAIR_ANGLE)]
    linen=next(iter(bpy.data.collections['Linen'].objects))
    clean=linen.active_material
    dining.coffee_mark()
    marked=linen.copy()
    marked.data=linen.data.copy()
    linen.active_material=clean
    marked.location=dining.VIP
    empty.append(g.attach(marked))
    with dining.group('Left behind'):
        dining.props.pedestal()
        dining.props.tumbler(-.28,-.077)
    empty.append(g.place('Left behind',dining.VIP))
    return full,empty

