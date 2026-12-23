"""Opt-in second casting on the original club figure instances, before posing."""
import bpy
import numpy as np
from math import cos,sin,tau,pi
from mathutils import Vector as V
import glass_room as room
import gr_kit as g
import gr_portrait as old
import gr_cast_face as face
import gr_cast_hair as hair
from gr_complexion import Finish,coords,anchor,fitted
from gr_coiffure import lashes
def joint(rig,name):return rig.matrix_world @ rig.pose.bones[face.P+name].head

def bind(o,source):
    o.parent=source.parent
    o.parent_type=source.parent_type
    o.parent_bone=source.parent_bone
    o.matrix_parent_inverse=source.matrix_parent_inverse.copy()
    return o

def scarf(o,rig,seat,num,hero):
    """Cut the silk on the bias. Vary the catenary and the gather of each fold."""
    n=80
    neck=np.array(joint(rig,'Neck'))
    shoulders=joint(rig,'LeftArm').x
    v,a=np.meshgrid(np.linspace(0,1,33),np.arange(n)*tau/n,indexing='ij')
    ivory=num==45
    front=np.maximum(0,np.cos(a))
    left=np.sin(a)
    s=seat*.91
    # A low V on the satin wraps and a diagonally pinned fur collar on blue.
    dip=front**4*(.059 if ivory else .134)+.013*left*np.cos(s)
    bias=v+.061*np.sin(2*a+s)+.052*left
    drape=np.zeros_like(a)
    for j,(amount,width) in enumerate(((.007,.045),(.010,.099),(.016,.127),(.007,.054))):
        h=bias-(.09,.26,.59,.91)[j]-.061*np.sin(3*a+s+1.8*j)
        drape+=amount*(np.exp(-(h/width)**2)-.56*np.exp(-((h-width*.94)/width)**2))
    drape+=.0026*np.cos(28*v+9*left+s)*np.sin(a+4*v)
    # Keep the wrap clear of the shoulder caps and let the silk turn
    # down across the chest under its own weight.
    rx=.102+(.081+shoulders-.075)*np.sin(v*1.72)**.72
    y=(.096+.087*v+.035*front**2+(.002 if ivory else .018)*front**6+drape)
    z=-.002-.135*v-dip*(1-.4*v)+.06*np.sin(pi*v)**.74*left**2
    z+=.020*np.sin(2*a+num*.24)*v+.004*np.sin(7*a+3*v+s)+.44*drape
    pts=neck+np.stack([-(rx+drape)*left,-np.cos(a)*y-.005*v,z],2)
    o.data.vertices.foreach_set('co',pts.astype('f').ravel())
    o.data.update()
    sub=o.modifiers.new('Double faced silk','SUBSURF')
    sub.render_levels=2
    tint={31:(.185,.006,.019),43:(.095,.008,.055),1:(.445,.007,.015),
          45:(.85,.739,.555),7:(.016,.018,.059)}[num]
    m=Finish('Faille' if not ivory else 'Cashmere',tint)
    o.data.materials[0]=m.m
    old.textile(m.m,'worsted' if ivory else 'satin')
    i=m.p.inputs
    i['Roughness'].default_value=.67 if ivory else .415
    i['Sheen Weight'].default_value=.29 if ivory else .22
    i['Sheen Tint'].default_value=(*tint,1)
    for edge in (0,-1):
        bind(g.cord('Piped bias',pts[edge],.00155,m.m,True),o)
    if not hero:return
    if ivory:
        # Soft roll-neck under her mantlet. Knit ribs and a turned edge.
        knit=Finish('Royal blue',(.017,.035,.325),.68)
        old.textile(knit.m)
        def high(u,v):
            r=.072+.003*cos(9*v)+.00072*sin(166*u)+.067*v**3
            return neck+[r*sin(tau*u),r*cos(tau*u)*1.07-.012,.049-.14*v+.004*cos(9*u)]
        bind(g.surface('Turned knit',knit.m,200,34,high,True,.0012),o)
        bind(g.cord('Knit edge',[high(u,0) for u in np.arange(140)/140],.0026,knit.m,True),o)
        pos=pts[10,73]+(.0,-.004,.0)
        bind(g.ball('Brooch',pos,(.016,.007,.016),g.brass),o)
        for r in (.012,.015):
            path=[pos+(.95*r*sin(a),-.006,r*cos(a)) for a in np.arange(48)*tau/48]
            bind(g.cord('Milled bezel',path,.00087,g.brass,True),o)
        bind(g.ball('Pearl pin',pos+(0,-.009,0),(.006,.006,.006),Finish('Pearl',(.89,.72,.58),.24,.42).m),o)
        # Short fibre ends over the brushed surface, following the lay.
        rng=np.random.default_rng(g.seed+seat)
        u=rng.uniform(0,n,48000)
        v=rng.uniform(0,32,len(u))
        a=u.astype(int)
        b=v.astype(int)
        t=(u-a)[:,None]
        q=(v-b)[:,None]
        L=pts[b,a]*(1-t)+pts[b,(a+1)%n]*t
        R=pts[b+1,a]*(1-t)+pts[b+1,(a+1)%n]*t
        roots=L*(1-q)+R*q
        comb=(R-L)*rng.uniform(.3,1.26,(len(u),1))+rng.normal(0,.0012,roots.shape)
        path=np.stack([roots+comb*t for t in (0,.45,.79,1)],1)
        bind(hair.strands('Carded wool',path,np.linspace(.000085,.000016,4),m.m),o)

def tailor(c,rig,seat,num,hero):
    # Use the fitted suit and its original tailor's pattern.
    for o in list(c.all_objects):
        if o.name.startswith(('Clasp','Bow','Knot','Rolled selvedge')):
            o.hide_render=True
        if o.name.startswith('Gathered stole'):
            o.name='Evening wrap'
            scarf(o,rig,seat,num,hero)
    old.garments(c,rig,num,seat,hero)
    for o in list(c.all_objects):
        if 'elegantsuit' in o.name and not o.hide_render and num%2==0:
            a=Finish('',mat=o.active_material)
            color=a.p.inputs['Base Color']
            tint={20:(.43,.52,.86,1),13:(.42,.48,.76,1),7:(.77,.73,.71,1),
                  17:(.82,.78,.77,1),21:(.62,.63,.71,1)}.get(seat,(.84,.81,.81,1))
            src=color.links[0].from_socket
            dark=a.math('LESS_THAN',src,.13)
            a.put(a.mix(src,tint,dark,'MULTIPLY'),color)
            if hero and 'Cloth give' in o.modifiers:
                o.modifiers['Cloth give'].strength=.0023
                selvedge(o.active_material,seat)
                shirt(o)

def person(c,num,seat,jaw=None,owner=False):
    last=g.current
    g.current=c
    hero=seat in face.CHAIRS
    rig=next(o for o in c.all_objects if o.type=='ARMATURE')
    body=next(o for o in c.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
    head=face.geometry(body,rig,seat,num,jaw)
    face.hands(body,rig)
    face.finish(body,rig,num,seat,head)
    for o in list(c.all_objects):
        if o.name.startswith('MPFB upper arch') or any(s in o.name for s in (
            'low-poly','bob0','short0','long0','afro0','ponytail0','braid0')):
            o.hide_render=True
        if o.name.startswith('Brilliantine'):
            o.hide_render=not owner
            if owner:
                shade={42500:(.015,.007,.004),4000:(.042,.017,.009),2700:(.075,.042,.028)}
                o.data.materials[0]=hair.fibre('Short curls',shade[len(o.data.curves)],.345)
                hair.curls(o,o.data.materials[0])
                hair.ringlets(o)
        if owner:
            if 'short02' in o.name:o.hide_render=False
            if o.name.startswith('Seated worsted'):
                old.textile(o.active_material)
            continue
        if 'eyelashes01' in o.name:
            face.adapt(o,head,seat)
            if hero:
                o.hide_render=True
                lashes(o,rig,num)
                face.lids(o,rig,head,jaw,seat)
        if 'eyebrow' in o.name:
            face.adapt(o,head,seat)
            if hero:
                brow(o,rig,seat,num)
    if hero:
        sub=next((m for m in body.modifiers if m.type=='SUBSURF'),None)
        if not sub:sub=body.modifiers.new('Fine skin','SUBSURF')
        sub.render_levels=2
    if not owner:
        face.eyes(rig,head,seat,hero)
        hair.groom(rig,head,num,seat,hero)
        if seat==20:hair.moustache(body,rig,head)
        tailor(c,rig,seat,num,hero)
    g.current=last

def arm(actor):
    old.arms(actor)
    buttonholes(actor)
    face.hands(actor.skin,actor.rig)
    mat=next(s.material for s in actor.skin.material_slots if s.name.startswith('Complexion'))
    face.retouch(actor.skin,mat,-1)
    for o in actor.cuffs:
        if o.name.startswith('Silk covered button'):
            o.scale*=1.06
            a=Finish('Jet',(.004,.003,.004),.22,.78)
            a.p.inputs['Coat Roughness'].default_value=.095
            o.data.materials[0]=a.m
        if o.name.startswith('Dinner sleeve'):
            for p in o.data.vertices:
                x,y,z=p.co
                w=.0017*sin(172*z+33*x-46*y)+.0008*sin(264*z-89*x+33*y)
                p.co+=V((w*x/.043,w*y/.043,.0011*cos(68*x+29*y)))

def build(take,kind,*,second_angle=False):
    sc=take.scene
    sc.cycles.adaptive_threshold=.018
    if kind=='house':
        # The two cuts used the same library actor in two different
        # positions. Keep his double distinct within each camera's cast.
        roles={13:20,20:13} if second_angle else {}
        assert len({roles.get(p.number,p.number) for p in take.people})==len(take.people)
        for p in take.people:
            num=take.house.dining.GUESTS[p.code][0]
            person(p.collection,num,roles.get(p.number,p.number),p.vowel)
        person(bpy.data.collections['Owner reverse'],44,42,owner=True)
        old.pool(sc)
        # A hot edge from stage right and amber spill returning from the floor.
        for x in (1.71,4.49):
            room.light((x+.46,.077,2.36),'ivory',171,.22,(x,1.41,1.55),71).data.spot_blend=.74
            room.light((x-.12,1.49,1.12),'key',4.4,.11)
        room.light((-.11,-.83,2.12),'key',78,.46,(.22,-2.8,1.53),73)
        if second_angle:
            room.light((3.71,-2.27,2.43),'ivory',118,.37,(2.68,-3.94,1.53),52)
            room.light((2.04,-4.66,2.51),'key',57,.22,(2.68,-3.94,1.53),67)
        room.light((3.09,-.47,1.83),'ivory',24,.63,(2,-1.35,1.44))

        room.light((2.13,.13,2.56),'ivory',98,.55,(2.42,-1.26,1.68),59).data.spot_blend=.82
        room.light((1.07,-1.99,2.17),'key',89,.38,(2.36,-1.48,1.54),72).data.spot_blend=.86
        room.light((4.14,2.22,2.35),'ivory',65,.54,(4.52,1.12,1.6),62)
    elif kind=='5':
        person(bpy.data.collections['Owner reverse'],44,42,owner=True)
        room.light((-1.89,.76,2.53),'key',42,.65,(-.76,1.26,1.26))
        room.light((.48,.07,1.89),'ivory',44,.46,(-.76,1.26,1.26))
    elif kind=='15b':
        arm(take.players['15b'])
        take.key.data.energy*=.56
        room.light((.42,2.04,1.794),'ivory',2.1,.25,(.76,2.24,1.48),63)

    bpy.context.view_layer.update()

def focus(take,label):
    old.focus(take,label)
    if label=='51b':
        c=take.scene.camera.data
        c.dof.aperture_fstop=3.35
        c.dof.focus_distance=3.45
    if label not in ('owner','hand'):
        take.scene.view_settings.exposure=-1.84


def selvedge(mat,seat):
    """Packed evening-suit UVs. Puckered pick stitch, revere, collar points,
    buttonhole, cross grain and a dimple in the four-in-hand."""
    a=Finish('',mat=mat)
    i=a.p.inputs
    src=i['Base Color'].links[0].from_socket
    # Draw the relief inside the islands. Unused texels are uniform.
    w=1536
    y,x=np.mgrid[:w,:w].astype('f')*(700/w)
    depth=np.zeros_like(x)
    dye=np.ones_like(x)
    def seam(p,q,width,raised=1.,stitch=True):
        ext=9*width
        x0,x1=sorted((p[0],q[0]))
        y0,y1=sorted((p[1],q[1]))
        sl=np.s_[int((y0-ext)*w/700):int((y1+ext)*w/700)+1,
                 int((x0-ext)*w/700):int((x1+ext)*w/700)+1]
        dx,dy=q[0]-p[0],q[1]-p[1]
        length=np.hypot(dx,dy)
        u,v=x[sl]-p[0],y[sl]-p[1]
        along=np.clip((u*dx+v*dy)/length,0,length)
        d=((u-along*dx/length)**2+(v-along*dy/length)**2)**.5
        order=.64+.36*np.cos(4.1*along) if stitch else 1.
        edge=np.exp(-(d/width)**2)*order
        lip=np.exp(-((d-width*2)/width)**2)
        depth[sl]+=raised*(-.5*edge+.18*lip)
        dye[sl]+=.27*lip-.52*edge
    seam((252,17),(265,61),.55,.55)
    seam((265,61),(284,48),.52,.55)
    seam((290,79),(337,48),.57,.55)
    seam((281,62),(278,69),1.3,1.4,False)
    seam((272,68),(257,109),.87,.54,False)
    for a0,b0 in [((341,72),(355,114)),((355,114),(342,124)),
                  ((342,124),(371,194)),((422,74),(416,111)),
                  ((416,111),(428,120)),((428,120),(397,191)),
                  ((289,159),(304,152)),((360,115),(352,119))]:
        seam(a0,b0,.76)
    seam((416,128),(423,125),1.11,1.3,False)
    seam((415,129),(425,125),.65,1.2)
    relief=bpy.data.images.get('Worsted relief')
    if not relief:
        relief=bpy.data.images.new('Worsted relief',width=w,height=w,float_buffer=True)
        rgba=np.stack([depth+.5,dye,dye*.5,np.ones_like(x)],2)
        relief.pixels.foreach_set(np.ascontiguousarray(rgba[::-1],dtype='f').ravel())
        relief.update()
    tex=a.node('TexImage')
    tex.image=relief
    split=a.node('SeparateColor')
    a.put(tex.outputs[0],split.inputs[0])
    a.put(a.mix(src,split.outputs[1],.91,'MULTIPLY'),i['Base Color'])
    normal=i['Normal'].links[0].from_socket
    a.bump(split.outputs[0],.0031,.75,normal)
    i['Sheen Weight'].default_value=.09
    # The owner and the two men from the same base suit should not all
    # arrive in the same tie.
    if seat in (21,7):
        atlas=next(n for n in a.nt.nodes if n.type=='TEX_IMAGE' and n.image!=relief)
        original=atlas.image
        atlas.image=original.copy()
        w,h=atlas.image.size
        buf=np.empty(w*h*4,'f')
        atlas.image.pixels.foreach_get(buf)
        cloth=buf.reshape(h,w,4)
        tie=cloth[int(.815*h):int(.925*h),int(.35*w):int(.418*w),:3]
        t=np.clip(28*(tie[:,:,0]-tie[:,:,2])-.08,0,1)
        tone=(.18,.21,.28) if seat==7 else (.16,.23,.37)
        tie[:]=tie*(1-t[:,:,None])+np.array(tone)*t[:,:,None]
        atlas.image.pixels.foreach_set(buf)
        atlas.image.update()

def brow(o,rig,seat,num):
    """Replace the visible library card by layered, tapered brow hairs."""
    o.hide_render=True
    v=fitted(o)
    # Fit at the brow plane and let the tails taper towards the temple.
    rng=np.random.default_rng(g.seed+seat*47)
    faces=v[[p.vertices[:3] for p in o.data.polygons]]
    a=faces[rng.integers(0,len(faces),1470 if seat!=7 else 2100)]
    root=(rng.dirichlet([1.1,1.1,1.1],len(a))[:,:,None]*a).sum(1)
    root+=rng.normal(0,.00081,root.shape)
    root[:,1]+=.00038
    root[:,2]+=.00093*np.sin(108*abs(root[:,0])+seat)
    t=np.linspace(0,1,7)[None,:]
    x,y,z=root.T[:,:,None]
    u=np.clip((abs(x)-.012)/.044,0,1)
    x1=x+np.sign(x)*(.002+.007*u)*rng.uniform(.65,1.39,x.shape)*t
    y1=y-.00048-.0016*np.sin(pi*t)+t*u*u*.004
    z1=z+(.00296-.0048*u)*t+.0011*np.sin(t*pi)+rng.normal(0,.0008,x.shape)*t
    pts=np.stack((x1,y1,z1),axis=2)
    tint=(.073,.067,.063) if seat==7 else (.029,.014,.01)
    if seat==21:tint=(.054,.022,.009)
    color=hair.fibre('Brow hairs',tint,.48)
    anchor(hair.strands('Brows',pts,np.linspace(.000071,.000013,7),color),rig)

def buttonholes(actor):
    for o in list(actor.cuffs):
        if o.name.startswith('Silk covered button'):
            z=o.location.z
            m=Finish('Button twist',(.036,.018,.012),.38).m
            for offset in (-.001,.001):
                path=[]
                for j in range(40):
                    theta=.006*j
                    r=.04238+(z-.024)*.013+.00013*sin(2.2*j)
                    path.append((cos(theta)*r,sin(theta)*r,z+offset+.00017*cos(2.2*j)))
                part=g.cord('Bound buttonhole',path,.00036,m)
                part.parent=o.parent
                actor.parts.add(part)
        elif o.name.startswith('Faille cuff'):
            o.scale.z=1.35
            o.location.z=-.0095
            i=o.active_material.node_tree.nodes['Principled BSDF'].inputs
            i['Sheen Weight'].default_value=.52
            i['Roughness'].default_value=.31


def shirt(o):
    """Press the collar tips and a raised tie knot into the original skinning."""
    uv=o.data.uv_layers.active.data
    d=np.zeros((len(o.data.vertices),3),'f')
    for l in o.data.loops:
        u,v=uv[l.index].uv
        x,y=700*u,700*(1-v)
        if not (243<x<342 and 12<y<114):continue
        j=l.vertex_index
        # Keep adjacent cuffs on their own island.
        if abs(o.data.vertices[j].co.x)>.128:continue
        d[j,1]=-.006*np.exp(-((x-278)/8)**4-((y-62)/6)**2)
        d[j,1]+=.0027*np.exp(-((x-277+.33*(y-68))/1.8)**2-((y-71)/5)**2)
        weight=max(np.exp(-((x-u)/6)**2-((y-v)/9)**2) for u,v in ((259,69),(289,82)))
        d[j,2]=-.007*weight
        d[j,1]-=.0036*weight
        if y<57:d[j,2]+=.006*np.exp(-((x-281)/17)**2-((y-49)/9)**2)
    if not o.data.shape_keys:o.shape_key_add(name='Basis')
    face.shape(o,'Half Windsor',d)
