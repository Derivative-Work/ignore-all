"""The Glass Room, M2. Metres, audience faces +Y. out is a directory or single still PNG."""
import os, sys, traceback, json, time
from pathlib import Path
from math import pi, sin, cos, radians
import bpy, bmesh
from mathutils import Vector
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / 'lib'))
import sr_kit as k

def material(role, metal=0, rough=.4, glow=0):
    m, p = k._principled(role)
    for key, value in [('Base Color', k.col(role)), ('Metallic',metal), ('Roughness',rough),
                       ('Emission Color',k.col(role)), ('Emission Strength',glow)]:
        p.inputs[key].default_value = value
    if role in ('lipstick','oxblood'):
        p.inputs['Sheen Weight'].default_value=.18
        p.inputs['Sheen Tint'].default_value=k.col('lipstick')
    return m

class Shader:
    def __init__(self, m):
        self.tree=m.node_tree

    def node(self, name, **props):
        n=self.tree.nodes.new('ShaderNode'+name)
        for key,value in props.items():
            setattr(n,key,value)
        return n

    def set(self, socket, value):
        if isinstance(value,bpy.types.NodeSocket):
            self.tree.links.new(value,socket)
        else:
            socket.default_value=value

    def math(self, op, *args):
        n=self.node('Math',operation=op)
        for i,v in enumerate(args):
            self.set(n.inputs[i],v)
        return n.outputs[0]

    def distance(self, point, center):
        n=self.node('VectorMath',operation='DISTANCE')
        self.set(n.inputs[0],point)
        self.set(n.inputs[1],center)
        return n.outputs['Value']

    def fade(self, radius):
        return self.math('POWER',self.math('MAXIMUM',0,self.math('SUBTRACT',1,radius)),2)


def boards():
    m,b=k._principled('Waxed walnut')
    g=Shader(m)
    xyz=g.node('TexCoord').outputs['Object']
    brick=g.node('TexBrick')
    for key,val in {'Vector':xyz,'Scale':1,'Brick Width':1.75,'Row Height':.18,
                    'Mortar Size':.004,'Mortar Smooth':.8,'Color1':k.col('walnut'),
                    'Color2':k.col('ink'),'Mortar':k.col('black')}.items():
        g.set(brick.inputs[key],val)
    stretch=g.node('VectorMath',operation='MULTIPLY')
    g.set(stretch.inputs[0],xyz)
    g.set(stretch.inputs[1],(1,38,1))
    grain=g.node('TexNoise')
    g.set(grain.inputs['Vector'],stretch.outputs[0])
    g.set(grain.inputs['Scale'],3)
    g.set(grain.inputs['Detail'],2)
    mix=g.node('MixRGB',blend_type='MULTIPLY')
    g.set(mix.inputs[0],.75)
    g.set(mix.inputs[1],brick.outputs[0])
    g.set(mix.inputs[2],grain.outputs[0])
    g.set(b.inputs['Base Color'],mix.outputs[0])
    g.set(b.inputs['Roughness'],g.math('ADD',.11,g.math('MULTIPLY',.14,grain.outputs[0])))
    g.set(b.inputs['Coat Weight'],.3)
    g.set(b.inputs['Coat Roughness'],.19)
    return m


def beacon(rig,back):
    # Give the kit emitters a luminous centre. Only the designated surfaces
    # receive spill, avoiding green indirect bounces into the rest of the set.
    objects=bpy.data.objects
    for part in ('led','iris','halo'):
        obj=objects['probe.'+part]
        obj.visible_diffuse=obj.visible_glossy=False
        m=obj.active_material
        m.cycles.emission_sampling='NONE'
        g=Shader(m)
        emission=next(n for n in g.tree.nodes if n.type=='EMISSION')
        strength=emission.inputs['Strength']
        strength.driver_remove('default_value')
        if part=='halo':
            k.drive(strength,'default_value',None,rig,'sing','7*x')
            continue
        if part=='led':
            radius=g.node('LayerWeight').outputs['Facing']
        else:
            radius=g.math('MULTIPLY',1/(.16*k.PROBE_R),g.distance(g.node('TexCoord').outputs['Object'],(0,0,0)))
        core=g.fade(radius)
        gain=g.node('Value').outputs[0]
        k.drive(gain,'default_value',None,rig,'led','x')
        g.set(strength,g.math('MULTIPLY',gain,g.math('ADD',3.2,g.math('MULTIPLY',48,core))))
    # Glossy-only softboxes. Facing fades the silhouette of each card.
    if shot in ('5','6'):
        for loc,scale,role in [((-2.91,2.05,1.34),(.23,.19,.52),'rim'),
                               ((-1.52,1.68,1.31),(.19,.26,.45),'key')]:
            cardmat=k.mat_emission('Silk reflection',role,1)
            cardmat.cycles.emission_sampling='NONE'
            g=Shader(cardmat)
            emission=next(n for n in g.tree.nodes if n.type=='EMISSION')
            facing=g.node('LayerWeight').outputs['Facing']
            g.set(emission.inputs['Strength'],g.math('MULTIPLY',5,g.fade(facing)))
            card=ball('Softbox',loc,scale,cardmat)
            card.visible_camera=card.visible_shadow=card.visible_diffuse=False
    back.active_material=back.active_material.copy()
    for obj,reach,power in [(objects['probe.shell'],.14,4),(back,.34,.92)]:
        m=obj.active_material
        m.cycles.emission_sampling='NONE'
        g=Shader(m)
        b=g.tree.nodes['Principled BSDF']
        if obj!=back:
            g.set(b.inputs['Roughness'],.145)
        # Coordinates in LED space, including the kit's parent scale.
        pos=g.node('TexCoord',object=objects['probe.led']).outputs['Object']
        d=g.math('MULTIPLY',rig.scale.x/reach,g.distance(pos,(0,0,0)))
        gain=g.node('Value').outputs[0]
        k.drive(gain,'default_value',None,rig,'led',f'{power}*x')
        g.set(b.inputs['Emission Color'],k.col('standby'))
        g.set(b.inputs['Emission Strength'],g.math('MULTIPLY',gain,g.fade(d)))


def mesh(name, loc, mat, vertices, faces, bevel=0, smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces)
    data.update()
    o=k.link(bpy.data.objects.new(name,data))
    o.location=loc
    data.materials.append(mat)
    if smooth:
        k.smooth(o)
    if bevel:
        k.bevel(o,bevel)
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return o

def solid(name, loc, path, height, mat, bevel=0):
    n=len(path)
    return mesh(name,loc,mat,[(x,y,z) for z in (-height/2,height/2) for x,y in path],
                [list(reversed(range(n))),list(range(n,2*n))]+
                [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],bevel)

def box(name,loc,dims,m,b=0,a=0):
    x,y,h=dims
    o=solid(name,loc,[(i*x/2,j*y/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],h,m,b)
    o.rotation_euler.z=a
    return o

def roundel(name,p,r,h,m,b=0,top=None):
    n=40
    o=mesh(name,p,m,[(s*cos(i*pi*2/n),s*sin(i*pi*2/n),z)
                     for z,s in [(-h/2,r),(h/2,r if top is None else top)] for i in range(n)],
           [list(reversed(range(n))),list(range(n,2*n))]+
           [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],b)
    for f in list(o.data.polygons)[2:]:
        f.use_smooth=True
    return o

def rod(p,q,r,m,name='Rod',top=None):
    p,q=Vector(p),Vector(q)
    o=roundel(name,(p+q)/2,r,(q-p).length,m,top=top)
    o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler()
    return o

def ball(name,p,r,m):
    bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=1)
    data=bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    o=k.link(bpy.data.objects.new(name,data))
    o.location=p
    o.scale=r
    data.materials.append(m)
    k.smooth(o)
    return o

def light(p,role,w,size,target=None,angle=None):
    d=bpy.data.lights.new(role,'SPOT' if angle else 'AREA' if target else 'POINT')
    o=k.link(bpy.data.objects.new(role,d))
    if target and not angle and shot in ('5','6'):
        o.visible_glossy=False
    d.energy=w
    d.color=k.col(role)[:3]
    o.location=p
    if target:
        o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if angle:
        d.spot_size=radians(angle)
        d.spot_blend=.38
    if angle or not target:
        d.shadow_soft_size=size
    else:
        d.size=size
    return o

def house():
    box('Parquet',(0,0,-.08),(14,12,.16),wood)
    for y,z in [(-3.95,.24),(-1.45,.12)]:
        for s in [-1,1]:
            box('Terrace',(s*3.95,y,z/2),(5.9,2.5,z),wine,.02)
            box('Nosing',(s*3.95,y+1.25,z-.02),(5.9,.02,.035),gold)
    for y in [-6,6]:
        box('Wall',(0,y,2.25),(14,.12,4.5),navy)
    if shot!='plan':
        box('Ceiling',(0,0,4.56),(14,12,.12),navy)
    box('Door',(0,-5.91,1.22),(1.65,.09,2.44),wood,.03)
    for x in (-.83,0,.83):
        box('Door trim',(x,-5.85,1.22),(.035,.04,2.44),gold)
    for x in [-.12,.12]:
        rod((x,-5.79,.88),(x,-5.79,1.26),.03,gold)
        for z in [.88,1.26]:
            rod((x,-5.86,z),(x,-5.79,z),.02,gold)
    for s in [-1,1]:
        x=s*7
        for y,length,z,h in [(-3,6,2.25,4.5),(5,2,2.25,4.5),(2,4,.43,.86),(2,4,4,.99)]:
            box('Wall',(x,y,z),(.12,length,h),navy)
        if s<0:
            box('Wall',(x,2,2.18),(.12,4,2.64),navy)
        for z in [.86,3.52,4.14]:
            box('Rail',(s*6.92,0,z),(.09,12,.055),gold,.012)
        for y in [-5.7,-4,-2,0,4,5.7]:
            box('Pier',(s*6.86,y,2.25),(.22,.28,4.5),wine,.025)
            for j in [-1,1]:
                box('Fillet',(s*6.74,y+.12*j,2.25),(.02,.022,4.5),gold)
            ball('Sconce',(s*6.64,y,2.46),(.12,.12,.34),bulb)
            light((s*6.42,y,2.46),'key',32,.22)
    light((6.8,2,2.7),'rim',380,3,(0,1,1))
    if shot=='plan':
        return
    for y in [.1,3.9]:
        box('Window jamb',(6.94,y,2.19),(.16,.08,2.65),gold,.015)
    box('Night',(14,2,3),(.1,30,12),material('royal',glow=.7))
    for z in [1.51,3.09]:
        box('Dark border',(10.84,3.1,z),(.14,5.83,.074),material('royal',glow=.16),.025)
    for z,h,m,x in [(2.3,1.6,navy,11),(2.3,1.43,black,10.9)]:
        box('Rival marquee',(x,3.1,z),(.1,5.8 if x==11 else 5.48,h),m,.04)
    light((6.8,2,2.7),'rim',160,3,(0,1,1))

def stage():
    edge=[(2.85*i/60,2.48+.52*(i/60)**2) for i in range(-60,61)]+[(2.85,5.8),(-2.85,5.8)]
    for z,h,m in [(.2,.4,wine),(.06,.042,gold),(.39,.04,gold),(.43,.04,boards())]:
        solid('Apron',(0,0,z),edge,h,m,.009)
        edge=[(x*1.002,y-.004) for x,y in edge]
    box('Bandstand',(0,4.92,.54),(5.52,1.45,.18),wood,.028)
    box('Footrail',(0,4.185,.59),(5.45,.025,.028),gold)
    def curtain(x,y,w,h,m,count,depth):
        n=count*20
        v=[(x+w*(i/n-.5),y+depth*(sin(i*pi/10)+.23*sin(i*pi/5)),z)
           for i in range(n+1) for z in [0,h]]
        return mesh('Velvet',(0,0,0),m,v,[(i,i+2,i+3,i+1) for i in range(0,n*2,2)],smooth=True)
    velvet=red.copy()
    g=Shader(velvet)
    b=g.tree.nodes['Principled BSDF']
    d=g.distance(g.node('NewGeometry').outputs['Position'],(-.7,5.74,1.7))
    g.set(b.inputs['Emission Color'],k.col('key'))
    g.set(b.inputs['Emission Strength'],g.math('MULTIPLY',.85,g.fade(g.math('MULTIPLY',.55,d))))
    curtain(0,5.74,13.9,4.5,velvet,39,.115)
    for s in [-1,1]:
        curtain(s*4.89,3.64,3.98,4.48,wine,10,.17)
        for j in range(3):
            box('Portal',(s*(2.94+j*.115),3.47-j*.07,2.21),(.105,.17,4.42),gold,.04)
    if shot!='plan':
        curtain(0,3.38,6.6,.83,wine,22,.073).location.z=3.67
        for z in [3.62,3.7,4.22]:
            box('Valance braid',(0,3.27,z),(6.61,.09,.055),gold,.02)
        for j in range(-4,5):
            box('Sunburst',(.36*sin(j*.25),3.195,3.69+.36*cos(j*.25)),(.037,.045,.93-.1*abs(j)),gold,.014).rotation_euler.y=j*.25
        ball('Medallion',(0,3.14,3.66),(.19,.056,.19),gold)
    for x in (-1.94,-1.12):
        box('Trap seam',(x,3.43,.451),(.014,.84,.002),black)
    for y in (3.01,3.85):
        box('Trap seam',(-1.53,y,.451),(.83,.014,.002),black)
    x,y=-.32,3.18
    roundel('Foot',(x,y,.475),.16,.05,chrome,.014)
    rod((x,y,.49),(x,y,1.84),.015,chrome)
    for z in [.55,1.28,1.8]:
        roundel('Collar',(x,y,z),.023,.055,chrome,.006)
    box('Microphone',(x,y,1.94),(.135,.112,.206),chrome,.05)
    for j in range(-4,5):
        for s in [-1,1]:
            box('Grille',(x+s*.032,y-.054,1.94+j*.016),(.052,.009,.008),black,.003)
    for s in [-1,1]:
        rod((x+s*.078,y,1.8),(x+s*.078,y,1.94),.009,chrome)
    rod((x-.078,y,1.8),(x+.078,y,1.8),.01,chrome)
    x,y=.84,3.27
    roundel('Stool',(x,y,1.155),.223,.09,wood,.022)
    for i in range(4):
        a=i*pi/2+.785
        rod((x+.25*cos(a),y+.25*sin(a),.46),(x+.14*cos(a),y+.14*sin(a),1.12),.028,wood)
        rod((x+.21*cos(a),y+.21*sin(a),.71),(x-.21*sin(a),y+.21*cos(a),.71),.016,gold)
    for z,r in [(.48,.25),(1.18,.345)]:
        roundel('Side table',(2.22,3.44,z),r,.06,wood,.018)
    rod((2.22,3.44,.48),(2.22,3.44,1.17),.045,gold)

def band():
    m=k.mat_emission('Silhouette','shadow',.32)
    for i,x in enumerate([-2.12,-1.08,0,1.07,2.17]):
        y=5.1
        z=2.15 if i in [0,2,4] else 1.85
        ball('Player',(x,y,z),(.118,.135,.159),m)
        rod((x,y,z),(x,y,z-.25),.076,m)
        ball('Jacket',(x,y,z-.47),(.231,.15,.36),m)
        for s in [-1,1]:
            knee=(x+s*.14,4.87,1.05)
            rod((x+s*.1,y,z-.69),knee,.094,m)
            rod(knee,(x+s*.16,4.85,.67),.073,m)
            ball('Shoe',(x+s*.16,4.79,.68),(.08,.15,.05),m)
            elbow=(x+s*.266,4.99,z-.55)
            hand=(x+s*.13,4.66,[1.59,1.47,1.68+s*.35,1.44,2.03][i])
            if i==4:
                elbow=(x+s*.22-.11,4.9,z-.38)
                hand=(x-.24+s*.06,4.74,2.05)
            ball('Elbow',elbow,(.067,)*3,m)
            rod((x+s*.16,y,z-.28),elbow,.067,m)
            rod(elbow,hand,.05,m)
            ball('Hand',hand,(.048,.072,.05),m)
            if i==0:
                end=(x+s*.31,4.41,1.52)
                rod(hand,end,.01,m)
                ball('Mallet',end,(.033,)*3,m)
                rod((x+s*.42,4.48,.63),(x+s*.42,4.48,1.47),.022,m)
            if i==1:
                roundel('Bongo',(x+s*.16,4.57,1.29),.102,.26,m,top=.147)
                roundel('Rim',(x+s*.16,4.57,1.425),.156,.035,m)
            if i==3:
                for j in range(-3,4):
                    rod(hand,(x+s*.24+j*.018,4.45,1.33),.004,m)
                roundel('Snare',(x+s*.24,4.45,1.24),.188,.17,m)
                rod((x+s*.24,4.45,.63),(x+s*.24,4.45,1.24),.015,m)
        if i==0:
            for j in range(13):
                u=x-.45+j*.075
                box('Bar',(u,4.49,1.47),(.07,.42,.038),m)
                roundel('Resonator',(u,4.45,1.18+j*.014),.029,.54-j*.028,m)
        if i==1:
            rod((x,4.57,.63),(x,4.57,1.34),.025,m)
        if i==2:
            for h,r in [(1.02,.29),(1.41,.215)]:
                ball('Bass',(x-.1,4.62,h),(r,.15,r),m)
            rod((x-.1,4.62,.63),(x-.1,4.62,1),.016,m)
            rod((x-.1,4.62,1.35),(x+.24,4.62,2.51),.041,m)
            ball('Scroll',(x+.24,4.62,2.51),(.061,.05,.087),m)
        if i==3:
            rod((x,4.28,.92),(x,4.67,.92),.29,m)
            rod((x+.39,4.78,.63),(x+.39,4.78,1.76),.012,m)
            ball('Ride',(x+.39,4.78,1.76),(.25,.25,.024),m)
        if i==4:
            rod((x,4.99,2.1),(x-.42,4.69,2.1),.023,m)
            rod((x-.41,4.7,2.1),(x-.65,4.61,2.1),.022,m,top=.124)
            rod((x-.65,4.61,2.1),(x-.74,4.58,2.1),.08,m,top=.035)
            for j in range(3):
                rod((x-.22-j*.04,4.74,1.98),(x-.22-j*.04,4.74,2.17),.014,m)
        light((x,5.43,.85),'tangerine',170,.18,(x,5.76,2.1),78)

def chair(x,y,a):
    def pos(u,v,z):
        return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z)
    for s in [-1,1]:
        for t in [-1,1]:
            rod(pos(s*.22,t*.21,0),pos(s*.18,t*.18,.45),.022,wood)
        rod(pos(s*.19,-.21,.43),pos(s*.19,-.26,.96),.022,gold)
    box('Seat',pos(0,0,.455),(.5,.46,.11),red,.05,a)
    return box('Back',pos(0,-.26,.86),(.485,.082,.27),wine,.04,a)

def table(x,y,z=0,vip=False):
    roundel('Base',(x,y,z+.026),.29,.052,wood,.015)
    rod((x,y,z+.05),(x,y,z+.71),.052,gold)
    roundel('Linen',(x,y,z+.72),.444,.05,cloth,.015)
    verts=[]
    for i in range(144):
        a=i*pi/72
        for r,h in [(.44,.738),(.495+.027*sin(18*a),.39+.03*cos(6*a))]:
            verts.append((r*cos(a),r*sin(a),h))
    mesh('Drape',(x,y,z),cloth,verts,[(i,i+1,(i+3)%288,(i+2)%288) for i in range(0,288,2)],smooth=True)
    if vip:
        return
    roundel('Lamp',(x,y,z+.765),.097,.04,gold,.012)
    rod((x,y,z+.78),(x,y,z+1.06),.015,gold)
    roundel('Silk',(x,y,z+1.094),.155,.18,shade,top=.08)
    for r,h in [(.155,1.005),(.082,1.183)]:
        roundel('Binding',(x,y,z+h),r,.012,gold)
    light((x,y,z+.97),'key',2,.07)

def audience():
    for s in [-1,1]:
        for x in [2.36,5.31]:
            for y,z in [(-3.82,.24),(-1.29,.12)]:
                table(x*s,y,z)
                for r,t,h,d,m in [(.61,.47,.24,.48,red),(.99,.16,.532,1.064,wine),(1,.15,1.072,.026,gold)]:
                    path=[(s*x+q*sin(i*.024),y-q*cos(i*.024)) for q,indices in
                          [(r+t,range(-60,61)),(r,range(60,-61,-1))] for i in indices]
                    solid('Banquette',(0,0,z+h),path,d,m,.035 if d>.1 else .009)
        for x in ([4.32] if s<0 else [1.64,4.42]):
            table(s*x,1.25)
            for j in [-1,1]:
                chair(s*x+j*.66,.92,j*1.07)
    table(-1.4,1.46,vip=True)
    back=chair(-2.29,1.71,-.79)
    chair(-.69,1.32,1.32)
    owner=k.empty('Owner rig',(-.69,1.32,0))
    before=set(bpy.context.scene.objects)
    suit=material('midnight')
    ball('Owner',(-.69,1.32,.827),(.192,.265,.367),suit)
    ball('Hair',(-.71,1.32,1.296),(.137,.12,.168),black)
    roundel('Collar',(-.7,1.32,1.15),.09,.105,cloth)
    for s in [-1,1]:
        v=1.32+s*.14
        rod((-.68,v,.587),(-1.08,v,.55),.077,suit)
        rod((-1.08,v,.55),(-1.04,v,.08),.065,suit)
        ball('Oxford',(-1.096,v,.064),(.144,.073,.064),black)
        ball('Sleeve',(-.76,v+s*.11,.704),(.075,)*3,suit)
        rod((-.69,v+s*.05,1),(-.76,v+s*.11,.704),.075,suit)
        rod((-.76,v+s*.11,.704),(-1.08,v+s*.1,.8),.057,suit)
        ball('Cuff',(-1.08,v+s*.1,.8),(.04,.055,.054),cloth)
        ball('Hand',(-1.18,v+s*.1,.783),(.065,.046,.038),wood)
    for obj in bpy.context.scene.objects:
        if obj in before:
            continue
        obj.parent=owner
        obj.location-=owner.location
    owner.rotation_euler.z=-.25
    a=-.52
    def tv(u,v,z):
        return (-1.4+u*cos(a)-v*sin(a),1.46+u*sin(a)+v*cos(a),z)
    box('Receiver',tv(0,0,.935),(.49,.256,.38),wood,.054,a)
    box('Bezel',tv(0,.125,.946),(.44,.04,.315),gold,.019,a)
    box('Blank CRT',tv(-.028,.148,.946),(.349,.048,.27),material('ivory',glow=2),.023,a)
    for h in [.89,1]:
        rod(tv(.181,.14,h),tv(.181,.17,h),.023,black)
    probe=k.probe(loc=(-2.29,1.71,.71),scale=.2/k.PROBE_R,led_role='standby',led=led)
    probe["sing"]=sing
    beacon(probe,back)
    probe['arm_l']=probe['arm_r']=.44
    probe.rotation_euler=( -.32,0,2.35)
    light((-2.94,1.69,1.32),'rim',16,.65,probe.location)
    light((-1.52,1.68,1.34),'key',10,.42,probe.location)

def lighting():
    light((0,-2,4.12),'rim',350,5,(0,1,0))
    light((0,-.4,2.1),'rim',120,2,(0,3,.45))
    light((0,.2,3.9),'key',420,4,(0,3,1))
    for s in [-1,1]:
        light((s*4,1,3.1),'key',260,2,(s*4,3.7,2))
        light((s*3,-4,3.9),'key',195,3,(s*3,-3,.5))
    light((.2,2.83,4.24),'key',3600,.12,(.25,3.33,.45),36)
    start=(-4.9,-5.4,4.27)
    end=(0,3.35,.45)
    light(start,'key',6200,.08,end,15).data.spot_blend=.94
    light((0,3.8,2.55),'key',220,.32,(0,5.74,1.83),78).data.spot_blend=1
    # Emissive volume gives a soft chord-length falloff without noisy scattering.
    # Haze pass for house views only. Keep the plate and reverse angles clean.
    if shot not in ('plan','4','5','6'):
        m=bpy.data.materials.new('Haze')
        m.use_nodes=True
        nodes=m.node_tree.nodes
        out=nodes.get('Material Output')
        nodes.remove(nodes.get('Principled BSDF'))
        vol=nodes.new('ShaderNodeVolumePrincipled')
        vol.inputs['Density'].default_value=0
        # Generated Z runs down the cone. Normalize radial distance by
        # the local radius and taper both ends to zero before the caps.
        g=Shader(m)
        xyz=g.node('TexCoord').outputs['Generated']
        split=g.node('SeparateXYZ')
        g.set(split.inputs[0],xyz)
        x,y,z=split.outputs
        u,v=[g.math('SUBTRACT',a,.5) for a in (x,y)]
        r2=g.math('ADD',g.math('MULTIPLY',u,u),g.math('MULTIPLY',v,v))
        width=g.math('ADD',.015,g.math('MULTIPLY',.485,z))
        profile=g.fade(g.math('DIVIDE',r2,g.math('MULTIPLY',width,width)))
        length=g.math('MULTIPLY',z,g.math('SUBTRACT',1,z))
        g.set(vol.inputs['Emission Strength'],g.math('MULTIPLY',.4,g.math('MULTIPLY',profile,length)))
        vol.inputs['Emission Color'].default_value=k.col('key')
        m.node_tree.links.new(vol.outputs[0],out.inputs['Volume'])
        beam=rod(start,Vector(start)+1.25*(Vector(end)-Vector(start)),.045,m,'Follow spot',1.49)
        beam.visible_shadow=False
        beam.visible_diffuse=False
        beam.visible_glossy=False

def camera(frame):
    if shot=='3':
        t=(frame-1)/68
        t=t*t*(3-2*t)
        return k.camera('Crane',(1.25*(1-t),-5.58+6.58*t,4.12-2.18*t),
                        (0,3,1.02+.61*t),19-3.3*t)
    if shot=='plan':
        c=k.camera('Plan',(0,0,20),(0,0,0))
        c.data.type='ORTHO'
        c.data.ortho_scale=22
        return c
    return k.camera(shot,*{
        'wide':((0,-5.74,1.98),(0,2.5,1.43),14),
        '4':((1.05,.35,1.71),(0,3.35,1.765),65,1.65),
        '5':((.52,2.98,1.84),(-1.5,1.52,.91),40,4),
        '6':((-1.71,2.46,1.135),(-2.29,1.71,.72),34,5.6)
    }[shot])

def main():
    global led,sing,shot,wood,wine,red,gold,navy,black,chrome,cloth,bulb,shade
    opts=dict(arg.split('=',1) for arg in sys.argv[sys.argv.index('--')+1:])
    shot=opts['shot']
    led,sing=float(opts.get('led',1)),float(opts.get('sing',0))
    if not (0<=led<=1 and 0<=sing<=1):
        raise ValueError('led and sing must be between 0 and 1')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new('Blue hour')
    scene.world.color=k.col('midnight')[:3]
    scene.view_settings.view_transform='Standard'
    scene.view_settings.exposure=-1.65
    r=scene.render
    r.engine='CYCLES'
    r.resolution_x,r.resolution_y=map(int,opts.get('res','1280x720').split('x'))
    r.resolution_percentage=100
    r.fps=24
    r.threads_mode='FIXED'
    r.threads=16
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    cy=scene.cycles
    cy.seed=json.loads((k.ROOT/'config/seeds.json').read_text())['main']
    cy.samples=int(opts.get('spp',32))
    cy.use_denoising=True
    cy.denoiser='OPENIMAGEDENOISE'
    cy.max_bounces=3
    cy.volume_biased=True
    cy.volume_step_rate=.35
    cy.sample_clamp_indirect=3
    if opts.get('device','cpu')=='gpu':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use=d.type=='OPTIX'
        if not any(d.use for d in prefs.devices):
            raise RuntimeError('OptiX unavailable')
        cy.device='GPU'
    wood=material('walnut',rough=.28)
    wine,red=material('oxblood',rough=.75),material('lipstick',rough=.73)
    gold=material('gold',.72,.25)
    navy,black=material('midnight'),material('ink')
    chrome=k.mat_chrome('Polished')
    cloth=material('cream',rough=.81)
    bulb,shade=material('key',glow=3),material('gold',glow=1.5)
    house()
    stage()
    band()
    audience()
    lighting()
    scene.frame_end=69 if shot=='3' else 1
    first,last=map(int,opts.get('frames',f'1:{scene.frame_end}').split(':'))
    out=Path(opts['out']).resolve()
    if not 1<=first<=last<=scene.frame_end or (first!=last and out.suffix=='.png'):
        raise ValueError('Check frame range and output directory')
    for f in range(first,last+1):
        scene.frame_set(f)
        camera(f)
        path=out if out.suffix=='.png' else out/(f'3_{f:03}.png' if shot=='3' else shot+'.png')
        if first!=last and path.exists():
            print('Existing',path)
            continue
        path.parent.mkdir(parents=True,exist_ok=True)
        r.filepath=str(path)
        t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        print('Rendered',path,round(time.monotonic()-t,2),'s')

if __name__=='__main__':
    try:
        main()
    except BaseException:
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush(); os._exit(0)
