"""House-side additions for the hybrid. All tailoring happens on local instances.
The colour and gesture of the second casting survive into the control passes.
"""
import bpy
import numpy as np
from math import pi, tau, sin
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import gr_cast as cast
from gr_cast import g, room, face, hair, Finish, anchor, fitted

# millimetres, relative to the fitted portrait sculpts. Changes to the brow
# use the original field on lashes and brows as well as the head itself.
# vault width/height, mandible, chin length & projection, malar width &
# projection, bridge, tip, wing, nose drop, supraorbital ridge
PROFILE = {
    'blue': (3,-1,3,-2,-2,1,1,-1,1,1,1,0),
    'redstole': (1,0,-2,0,2,2,1,0,2,1,0,1),
    'bob51': (-1,-2,-2,3,2,0,2,1,0,0,2,1),
    'shawl51': (-1,-3,1,-2,1,2,1,-1,-1,1,-1,0),
    'glass': (-1,-2,3,0,2,1,2,0,1,0,0,0),
    'left51': (-1,-2,1,3,2,-1,0,1,1,-1,1,0),
    'moustache51': (0,1,-1,-2,2,-1,-1,-1,0,1,0,-1),
    'grey51': (-2,-4,0,3,4,-1,0,2,3,-1,3,-1),
}

# Part, crown height, temple, fall from ear, fringe, wave. Turn the two
# bobs under the jaw, shorten the swept up style, let the long curls fall.
SETS = {'blue':(.41,11,18,89,-16,.12), 'redstole':(-.42,13,22,151,5,1.29),
        'shawl51':(-.32,19,14,47,8,.65), 'bob51':(-.31,10,16,84,-4,.12)}
# receding corners, central hairline, length at nape, depth at sides,
# crown, quiff, bias of the comb and fraction of grey in sideburns
BARBER = {20:(63,50,-32,2.3,6,3,0,.69), 7:(76,64,-32,3.6,11,6,0,.93),
          17:(63,54,-41,4.2,11,7,-.79,.02), 21:(69,56,-44,4,12,7,-.61,.05)}

def crop(rig, head, num, seat, hero, *, profile=False):
    """A fitted scalp, taper and native curves. Short sides are clipped to
    the actual skull rather than ending in the long front section of a wig."""
    if seat not in BARBER:
        return salon(rig,head,num,seat,hero)
    _,cy,cz,s,_=head
    rng=np.random.default_rng(g.seed+seat*139+num)
    rgb,salt,grey=hair.CUTS[face.CHAIRS[seat]][:3]
    if seat==20:
        rgb,salt,grey=(.013,.009,.009),(.49,.459,.428),.135
    if seat==7: rgb,grey=(.17,.164,.17),.76
    rec,fore,back,clip,crown,lift,bias,temple=BARBER[seat]
    if profile:
        clip,crown,lift=2.1,9,2
        rgb,salt,grey=(.105,.099,.094),(.835,.827,.802),.73
    skin=next(o for o in g.current.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
    v=(fitted(skin)-[0,cy,cz])/s
    polys=[p.vertices[:] for p in skin.data.polygons if p.material_index==0
           and max(p.vertices)<13380 and v[p.vertices[0],2]>-.11]
    tree=BVHTree.FromPolygons(v,polys)
    n,m=156,38
    a=np.arange(n)*tau/n-pi
    u=abs(a)
    line=np.interp(u,[0,.28,.60,.82,.96,1.04,1.125,1.20,1.34,1.61,1.85,2.02,2.11,2.33,2.69,pi],
                   [fore,fore+2,rec-7,rec-2,rec-11,34,-7,-8,11,16,10,-12,-24,back+6,back,back-2])
    line+=.94*np.cos(16*a+seat)+.63*np.sin(21*a)
    if profile:
        # In the long-lens side view follow the indentation behind the ear
        # and taper down across the back of the skull onto the neck.
        line=np.interp(u,[0,.25,.49,.75,.95,1.07,1.12,1.18,1.23,1.28,1.37,
                          1.52,1.75,1.94,2.02,2.13,2.30,2.64,pi],
                       [61,64,72,77,68,51,26,-6,-12,3,10,13,9,-4,-21,-30,-41,-54,-55])
        line=(np.roll(line,1)+2*line+np.roll(line,-1))*.25
        line+=1.33*np.sin(24*a)+.94*np.cos(39*a)
    center=np.array([0,.078,.021])
    grid=np.zeros((n,m+1,3))
    for i,theta in enumerate(a):
        x,y=np.sin(theta),-np.cos(theta)
        z=line[i]*.001
        pt=tree.ray_cast((0,.078,z),(x,y,0))[0]
        radius=np.hypot(pt.x,pt.y-.078) if pt is not None else .078
        # Low horizontal rays can meet the inner mouth at the centre of
        # the head. Establish the nape latitude from the exterior instead.
        if profile and z<-.002:
            outer=tree.ray_cast((.18*x,.078+.18*y,z),(-x,-y,0))[0]
            radius=np.hypot(outer.x,outer.y-.078) if outer else .078
            radius=np.clip(radius,.062,.094)
        el=np.arctan2(z-center[2],radius)
        for j,e in enumerate(np.linspace(el,pi/2,m+1)):
            d=(x*np.cos(e),y*np.cos(e),np.sin(e))
            if profile:
                outer=tree.ray_cast(center+.175*np.array(d),tuple(-v for v in d),.14)[0]
                grid[i,j]=outer if outer is not None else tree.ray_cast(center,d)[0]
            else:
                grid[i,j]=tree.ray_cast(center,d)[0]
    # The ear is a separate material. Bridge any open rays along its
    # attachment with the two adjacent scalp samples, never the pinna.
    for ring in grid.transpose(1,0,2):
        ok=np.isfinite(ring).all(1)
        if ok.all():continue
        if ok.mean()<.88:raise ValueError('Incomplete scalp')
        for component in ring.T:
            component[~ok]=np.interp(a[~ok],a[ok],component[ok],period=tau)
    def comb(a,t,wander=0,filament=False):
        w=(a+pi)%tau*n/tau
        i=w.astype(int)%n
        b=(i+1)%n
        h=t.clip(0,1)*m
        j=h.astype(int).clip(0,m-1)
        mix=(w%1)[...,None]
        p=grid[i,j]*(1-mix)+grid[b,j]*mix
        q=grid[i,j+1]*(1-mix)+grid[b,j+1]*mix
        pt=p+(q-p)*(h-j)[...,None]
        radial=pt-center
        rx,ry,rz=np.moveaxis(radial,-1,0)
        height=np.clip((rz+.01)/.09,0,1)
        sweep=np.exp(-((ry+.041)/.051)**2-(rx/.058)**4)
        thickness=clip+(crown-clip)*height**2+lift*sweep
        thickness*=np.clip(t*(12 if seat==20 else 7),0,1)**.68
        thickness*=1+.09*np.cos(720*rx-185*rz+seat)*height
        if profile:
            thickness+=1.27*height*np.cos(rx*416+6*rz)*np.clip(12*t,0,1)
            thickness*=np.clip(1.04+6*rz,.18,1)
        # A barber's hard part, running back from the right temple.
        if seat in (20,17,21):
            dist=abs(rx-(-1 if seat==20 else 1)*(.042+.09*(ry+.06)))
            width=.0032 if seat==20 else .0035
            thickness*=1-.98*np.exp(-(dist/width)**2)*(ry<.028)
        thickness=np.maximum(.065,thickness+(.34 if filament else -1.55)+wander)
        radial/=np.linalg.norm(radial,axis=-1,keepdims=True)
        return (pt+radial*.001*thickness[...,None])*s+[0,cy,cz]
    p=comb(a[:,None],np.linspace(0,1,m+1)[None,:]).reshape(-1,3)
    faces=[]
    for i in range(n):
        for j in range(m):
            a1=i*(m+1)+j
            b1=((i+1)%n)*(m+1)+j
            faces.append((a1,b1,b1+1,a1+1))
    base=Finish('Taper',tuple(np.array(rgb)*.75+np.array(salt)*grey*.3),.49).m
    anchor(g.mesh('Fade',(0,0,0),base,p,faces,smooth=True),rig)
    count=39000
    a=rng.uniform(-pi,pi,(count,1))
    t=rng.uniform(.003,1,(count,1))**1.4
    high=np.clip(t*1.5+.64*np.cos(a),0,1)
    steps=10
    f=np.linspace(0,1,steps)[None,:]
    length=(.071+.244*high)*rng.uniform(.68,1.5,(count,1))
    # Sweep off the face. Continue from the crown down into the nape.
    glide=length*f
    slide=np.cos(a)
    v=t+glide*slide
    az=a+glide*(np.sin(a)*.85+bias*high)+rng.normal(0,.036,t.shape)*f
    v=np.where(v<0,t*(1-f),v)
    az+=np.where(v>1,pi-2*az,0)
    v=1-abs(1-v)
    wave=rng.normal(.15,.4,t.shape)+rng.uniform(.5,2.,t.shape)*np.sin(f*pi)
    pts=comb(az,v,wave*(.6+high),True)
    pts+=rng.normal(0,.00016,pts.shape)
    if profile:
        pts[:,:,2]-=s*rng.uniform(0,.006,t.shape)*np.exp(-v*33)
    light=rng.random(t.shape)<grey+(temple-grey)*np.clip((1-t)*1.85-.47,0,1)*np.sin(a)**2
    for flag,tone in ((False,rgb),(True,salt)):
        ids=light[:,0]==flag
        rad=.000093*s*np.linspace(1,.18,steps)**.67
        anchor(hair.strands('Comb back',pts[ids],rad,hair.fibre('Brushed',tone,.39)),rig)
    # The section above the brow is set on a comb. Individual sections
    # rise and turn back at different heights, breaking the outline.
    count=12900
    a=rng.uniform(-.85,.86,(count,1))
    v=rng.uniform(-.016,.11,(count,1))
    steps=18
    t=np.linspace(0,1,steps)[None,:]
    f=t*rng.uniform(.55,.94,v.shape)
    theta=a+f*(.5*np.sin(a)+bias)+rng.normal(0,.027,v.shape)*np.sin(pi*t)
    broad=np.exp(-(a/.75)**4)
    lift={7:12,17:8,20:3,21:10}[seat]
    if profile:lift=5
    rise=(lift+1.9*np.sin(7*a+seat)+rng.normal(0,1.65,v.shape))*broad
    arc=np.sin(t*pi)**.74
    sweep=comb(theta,f+v,rise*arc,True)
    sweep[:,:,2]+=s*.001*rise*np.sin(t*tau)*.58
    sweep[:,:,1]-=s*.001*rise*np.sin(t*tau)*.31
    if profile:
        sweep[:,:,1]+=s*.011*arc**2
        sweep[:,:,2]+=s*.004*arc
    sweep[:,:,2]+=s*.001*rng.normal(0,1.45,v.shape)*(1-t)**3
    if seat in (17,21):
        sweep[:,:,0]+=s*bias*.024*broad*arc
        sweep[:,:,2]+=s*.004*np.sin(5*a+1.28)*arc
    sweep[:,:,0]+=s*.0013*np.sin(16*a+7*t)*arc
    if seat!=7:
        part=abs((sweep[:,0,0]/s)-(-.042 if seat==20 else .042))<.0024
        sweep=sweep[~part]
    bright=rng.random(len(sweep))<(.39 if seat==20 else grey)
    for flag,tone in ((False,rgb),(True,salt)):
        anchor(hair.strands('Wave',sweep[bright==flag],np.linspace(.000092,.000011,steps)*s,
                            hair.fibre('Set',tone,.325)),rig)

salon=hair.groom

def tailor(collection,number,seat,jaw=None,*,profile=False):
    name=face.CHAIRS.get(seat)
    # Restrict the pattern overrides to this one fitting. The original plates
    # and both earlier comparison builders still use their own measurements.
    model=face.MODELS.get(name)
    cut=hair.CUTS.get(name)
    try:
        if name in PROFILE:
            face.MODELS[name]=tuple(a+b for a,b in zip(model,PROFILE[name]))+model[12:]
        if name in SETS:
            hair.CUTS[name]=cut[:3]+SETS[name]
        from functools import partial
        hair.groom=partial(crop,profile=profile)
        cast.person(collection,number,seat,jaw)
    finally:
        hair.groom=salon
        if model: face.MODELS[name]=model
        if cut: hair.CUTS[name]=cut
    for o in list(collection.all_objects):
        if o.name.startswith('Turned knit'):
            # Keep the ribbing inside the fur all the way to the brooch.
            v=cast.coords(o.data.vertices)
            end=np.clip((v[:,2].max()-v[:,2]-.068)/.071,0,1)
            center=np.mean(v[:200,1])
            v[:,1]=center+(v[:,1]-center)*(1-.51*end**2)
            depth=v[:,2].max()-v[:,2]
            v[:,0]*=1+.149*np.exp(-((depth-.059)/.025)**2)-.37*end**2
            o.data.vertices.foreach_set('co',v.astype('f').ravel())
            o.data.update()
        if seat==18 and o.name.startswith('Beading') and o.parent_bone.endswith('ForeArm'):
            o.hide_render=True
        if o.name.startswith('Evening wrap'):
            hem=next((m for m in o.modifiers if m.type=='SOLIDIFY'),None)
            if not hem:hem=o.modifiers.new('Turned under','SOLIDIFY')
            hem.thickness=.0048 if seat==18 else .0027
            hem.offset=0
        if 'elegantsuit' in o.name and not number%2 and not o.hide_render:
            revere(o,seat)
        if number in (1,45) and o.type=='MESH' and len(o.data.vertices)==19158:
            # The stock glove mask was cut on undeformed X and left parts
            # of the thumb bare on these two builds. Cover to the sleeve.
            knit=Finish('Kid',(.818,.705,.526),.58).m
            o.data.materials.append(knit)
            hand_groups={group.index for group in o.vertex_groups if 'Hand' in group.name}
            influence=np.array([sum(w.weight for w in v.groups if w.group in hand_groups)
                                for v in o.data.vertices])
            for poly in o.data.polygons:
                if any(influence[j]>.02 for j in poly.vertices):
                    poly.material_index=len(o.data.materials)-1

def revere(o,seat):
    # Roll each lapel edge and stand the shirt points proud of the chest.
    # The fitted atlas keeps both flaps registered to their weights in motion.
    uv=o.data.uv_layers.active.data
    d=np.zeros((len(o.data.vertices),3),'f')
    for loop in o.data.loops:
        j=loop.vertex_index
        u,v=uv[loop.index].uv
        x,y=700*u,700*(1-v)
        if not 47<y<200 or abs(o.data.vertices[j].co.x)>.175:continue
        if 335<x<432:
            fold=min(abs(x-354+.29*max(0,114-y)-.42*max(0,y-120)),
                     abs(x-417-.14*max(0,111-y)+.33*max(0,y-120)))
            d[j,1]=-.009*np.exp(-(fold/6)**2-((y-125)/64)**4)
            d[j,2]=.005*np.exp(-((y-116)/6)**2-(fold/8)**2)
        elif 244<x<326:
            for a,b in ((260,66),(289,81)):
                d[j,1]-=.004*np.exp(-((x-a)/9)**2-((y-b)/12)**2)
    if not o.data.shape_keys:o.shape_key_add(name='Basis')
    face.shape(o,'Turn of cloth',d)

def fingers(p):
    # Spread about the palm normal in rest space. Preserve each wrist target,
    # the hand gripping the coupe and the finger that's pointing.
    for side in ('Left','Right'):
        if side==p.accent and p.glass: continue
        hand=side+'Hand'
        def root(s):return p.bones[hand+s].bone.head_local
        axis=(root('Middle1')-root('')).cross(root('Index1')-root('Pinky1')).normalized()
        gain=(.45 if side==p.palm else 1)*(.91+.18*sin(p.phase))
        for digit,angle in zip(('Thumb','Index','Middle','Ring','Pinky'),(.09,.175,.054,-.08,-.224)):
            name=hand+digit+'1'
            b=p.bones[name]
            local=b.bone.matrix_local.to_3x3().inverted()@axis
            grip=p.base[name]
            if side==p.accent and digit!='Thumb':
                # Ease out the library's uniform 68-degree fist. Preserve
                # Call's pointing index and the cup round Listen's mouth.
                bend={'Index':.19,'Middle':.32,'Ring':.47,'Pinky':.51}[digit]
                if grip.to_quaternion().angle>.98:
                    for j in (2,3):
                        key=hand+digit+str(j)
                        p.bones[key].matrix_basis=Matrix.Identity(4).lerp(p.base[key],bend*.89)
                    grip=Matrix.Identity(4).lerp(grip,bend)
            b.matrix_basis=Matrix.Rotation(angle*gain,4,local)@grip

def point(p):
    """Turn the pointing glove edge off the camera axis. Keep its original
    wrist mark, shoulder-to-wrist line and timing across all three reverses."""
    from gr_motion import around
    key='RightHand'
    grip=p.moved[key]
    wrist=grip@p.at(key)
    lift=around(wrist,(1,0,0),-.49)@grip
    direction=lift@p.at(key+'Middle1')-wrist
    p.set(key,around(wrist,direction,-.77)@lift,p.moved['RightForeArm'])
    palm=p.bones[key].bone.head_local
    def root(digit):return p.bones[key+digit+'1'].bone.head_local
    normal=(root('Middle')-palm).cross(root('Index')-root('Pinky')).normalized()
    for digit,angle,bend in [('Index',.19,.04),('Middle',.035,.22),
                            ('Ring',-.125,.33),('Pinky',-.31,.44)]:
        for i in (1,2,3):
            bone=p.bones[key+digit+str(i)]
            local=bone.bone.matrix_local.to_3x3().inverted()@normal
            bone.matrix_basis=(Matrix.Rotation(angle if i==1 else 0,4,local)@
                               Matrix.Rotation(bend if i==1 else .73*bend,4,'X'))

def build(take,second=False):
    roles={13:20,20:13} if second else {}
    ids={}
    for p in take.people:
        role=roles.get(p.number,p.number)
        number=take.house.dining.GUESTS[p.code][0]
        tailor(p.collection,number,role,p.vowel,profile=second and role==7)
        fingers(p)
        # Keep render-level subdivision where the face can fill the shot.
        if role not in face.CHAIRS:
            for o in p.collection.all_objects:
                for mod in o.modifiers:
                    if mod.type=='SUBSURF': mod.render_levels=min(1,mod.render_levels)
        ids[role+1]=(face.CHAIRS.get(role,f'{p.code.lower()}_{role:02}'),p.collection,p.instance)
    owner=bpy.data.collections['Owner reverse']
    cast.person(owner,44,42,owner=True)
    ids[43]=('owner',owner,take.full[-1])
    return ids


def practicals(bridge=False):
    """Dim only the house fixtures, even where a bulb shares a shader with
    the stage. Retain the pleats and make the shade a visible emitter."""
    dim={}
    for room_name,level in [('Ceiling',.018),('Sconce',.254),('Bar',.045)]:
        c=bpy.data.collections.get(room_name)
        if c and not bridge:
            for o in c.all_objects:dim[o]=level
    for o in bpy.data.objects:
        if o.name.split('.')[0]=='Silk' and o.type=='MESH' and len(o.data.vertices)>500:
            dim[o]=None
    for o,level in dim.items():
        for slot in o.material_slots:
            m=slot.material
            if not m or not m.node_tree: continue
            p=m.node_tree.nodes.get('Principled BSDF')
            if not p:continue
            ini=p.inputs['Emission Strength'].default_value
            if ini==0:continue
            local=m.copy()
            slot.link='OBJECT'
            slot.material=local
            p=local.node_tree.nodes['Principled BSDF']
            p.inputs['Emission Strength'].default_value=ini*level if level else (1.68 if bridge else 4.65)
            if level is None:
                p.inputs['Emission Color'].default_value=(1,.498,.208,1)

def amber(pos,watts,size,target=None,cone=None):
    o=room.light(pos,'key',watts,size,target,cone)
    o.data.color=(1,.532,.281)
    if cone:o.data.spot_blend=.89
    return o

def show(scene,bridge=False):
    practicals(bridge)
    if bridge:
        # Leave all three snap cues and stage units alone.
        for o in scene.objects:
            if o.type=='LIGHT' and o.name.startswith('House'):o.data.energy*=.14
        amber((.813,1.283,1.12),1.15,.084)
        return
    # Only the house rigs in gr_house_call.site. Do not touch the spot at
    # the stool, its modelling sources or the light on the backcloth.
    for o in list(scene.objects):
        if o.type!='LIGHT':continue
        d=o.data
        x,y,z=o.location
        if d.type=='POINT':
            if abs(x)>6:
                d.energy=5.2
                d.color=(1,.491,.23)
            elif d.energy==4:
                # Light escaping beneath the shade and from its upper aperture.
                gain=1 if y>0 else .69 if y>-2 else .38
                d.energy=3.2*gain
                d.color=(1,.592,.33)
                amber((x,y,z+.229),9.7*gain,.136)
        if d.type=='AREA' and d.energy in (253,189,39,215,217,110):
            d.energy*=.13 if y>2 else .047
    for x in (-4.46,1.76,4.63):
        room.light((x+.99,2.91,2.81),'ivory',136,.72,(x,.86,1.58),76).data.spot_blend=.86
        room.light((x-.69,-.33,2.64),'ivory',132,.3,(x,1.34,1.58),67).data.spot_blend=.83
        room.light((x-1.84,2.68,2.29),'ivory',112,.60,(x,.99,1.49),64).data.spot_blend=.84
        amber((x-.22,1.509,1.163),6.2,.179,(x-.74,.708,1.42),96)
    for x in (-5.31,-2.36,2.36,5.31):
        room.light((x-.89,1.12,2.88),'ivory',56,.45,(x,-1.6,1.6),42).data.spot_blend=.93
        amber((x+.44,-3.38,2.66),33,.34,(x,-1.63,1.58),56)
    # The bar is kept down even on the reverse into the back corner.
    amber((3.23,-2.38,2.44),56,.46,(2.68,-4.12,1.6),47)
    room.light((2.12,-4.92,2.38),'ivory',78,.32,(2.65,-4.02,1.63),62).data.spot_blend=.83

    # Side spill across the rail, flagged off the rear wall.
    room.light((4.19,1.44,2.64),'ivory',71,.52,(2.25,-1.44,1.60),47).data.spot_blend=.82
    room.light((3.68,2.26,2.09),'ivory',48,.34,(4.82,.42,1.63),59).data.spot_blend=.87
    room.light((2.49,2.3,2.31),'ivory',55,.39,(1.05,.76,1.54),42).data.spot_blend=.83
