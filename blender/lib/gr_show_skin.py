"""Tungsten complexion and evening gloves on the locally cast figures."""
from math import cos,sin,tau
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
import gr_kit as g
from gr_complexion import Finish,anchor,fitted,shape,P
from gr_hands import basis
from gr_seated_hands import bones

DYE={1:(.131,.004,.013),7:(.009,.011,.064),31:(.047,.004,.009),45:(.009,.021,.158)}

def warm(body,portrait=True):
    for m in {slot.material for slot in body.material_slots if slot.name.startswith('Complexion')}:
        if m.get('amber'):continue
        m['amber']=True
        a=Finish('',mat=m)
        i=a.p.inputs
        base=i['Base Color'].links[0].from_socket
        dark='african' in m.name
        tint=(1.07,.855,.73,1) if dark else (.965,.736,.589,1)
        pig=a.mix(base,tint,1,'MULTIPLY')
        a.put(pig,i['Base Color'])
        i['Subsurface Radius'].default_value=(1,.32,.16)
        i['Subsurface Weight'].default_value=.225
        i['Subsurface Scale'].default_value=.0019
        i['Specular Tint'].default_value=(1,.817,.66,1)
        i['Coat Tint'].default_value=(1,.87,.74,1)
        # Bounce of light from the velvet under the chin, retaining the atlas.
        a.put(a.mix(pig,(1,.48,.28,1),1,'MULTIPLY'),i['Emission Color'])
        i['Emission Strength'].default_value=.023
    if portrait:
        # Store the facial area in neutral coordinates for the G channel of
        # the diagnostic EXR. Only pixels actually seen by the lens count.
        v=fitted(body)
        eye=v[14619:14667]
        centre=(eye.max(0)+eye.min(0))/2
        size=(np.ptp(eye[:,0])+np.ptp(eye[:,2]))/.058
        x,y,z=((v-centre)/size).T
        # Discrete per-polygon zones survive subdivision without interpolating
        # a cheek into a nose. Only the first-hit diagnostic material reads them.
        mesh=body.data
        indices=np.empty(len(mesh.loops),'i')
        starts=np.empty(len(mesh.polygons),'i')
        mesh.loops.foreach_get('vertex_index',indices)
        mesh.polygons.foreach_get('loop_start',starts)
        def mean(q):
            return np.add.reduceat(q[indices],starts)/np.diff(np.r_[starts,len(indices)])
        X,Y,Z=mean(v[:,0]/size),mean(y),mean(z)
        area=(Y<.043)&(Z>-.111)&(Z<.071)&(abs(X)<.081)
        eye=(abs(X)>.014)&(abs(X)<.049)&(Z>-.016)&(Z<.019)
        bridge=(abs(X)<=.014)&(Z>-.044)&(Z<.006)
        mouth=(abs(X)<.026)&(Z>-.084)&(Z<=-.044)
        zones=np.select([eye&(X<0),eye,bridge,mouth],[2,3,4,5],default=1)
        a=mesh.attributes.new('VisiblePortrait','FLOAT','FACE')
        a.data.foreach_set('value',(area*zones).astype('f'))

def fit(c,number):
    rig=next(o for o in c.all_objects if o.type=='ARMATURE')
    body=next(o for o in c.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
    warm(body)
    if number not in DYE:return
    saved=g.current
    g.current=c
    try:
        for o in c.all_objects:
            if o.name.startswith('Beading') and o.parent_bone.endswith('ForeArm'):o.hide_render=True
        gloves(rig,body,number)
    finally:g.current=saved

def gloves(rig,body,number):
    dye=DYE[number]
    satin=Finish('Silk gauntlet',dye,.31,.14)
    i=satin.p.inputs
    i['Sheen Weight'].default_value=.32
    i['Sheen Tint'].default_value=(*(x**.42 for x in dye),1)
    i['Coat Roughness'].default_value=.28
    thread=Finish('Raised welts',tuple(2.6*x for x in dye),.29,.25).m
    body.data.materials.append(satin.m)
    select={g.index for g in body.vertex_groups if 'Hand' in g.name}
    hands=[any(w.group in select and w.weight>.014 for w in v.groups) for v in body.data.vertices]
    for p in body.data.polygons:
        if any(hands[j] for j in p.vertices):p.material_index=len(body.data.materials)-1
    v=fitted(body)
    d=np.zeros_like(v)
    tree=BVHTree.FromPolygons(v.tolist(),[p.vertices[:] for p in body.data.polygons])
    b=bones(rig)
    for side in ('Left','Right'):
        forward,across,palm=basis(b,side)
        wrist=b[side+'Hand'].bone.head_local
        axis=(b[side+'ForeArm'].bone.head_local-wrist).normalized()
        normal=across.cross(axis).normalized()
        cross=axis.cross(normal)
        def edge(u,t):
            a=tau*u
            length=.057*t+.003*cos(a)
            width=1+.23*t+.036*sin(4*a+t*9)
            return wrist+axis*length+width*(cross*.036*cos(a)+normal*.031*sin(a))
        anchor(g.surface('Turnback',satin.m,48,10,edge,True,.001),rig,side+'ForeArm')
        for t in (.08,.86,1):
            anchor(g.cord('Rolled binding',[edge(j/48,t) for j in range(48)],.0016,thread,True),rig,side+'ForeArm')
        for j in (-1,0,1):
            pts=[]
            for t in np.linspace(0.,1.,18):
                centre=wrist+forward*(.018+(.054-.006*abs(j))*t)+across*(j*(.006+.008*t))
                p=tree.ray_cast(centre-palm*.044,palm,.073)[0]
                if p is not None:pts.append(p-palm*.00036)
            if len(pts)>2:anchor(g.cord('Three points',pts,.00105,thread),rig,side+'Hand')
        for finger in ('Index','Middle','Ring','Pinky','Thumb'):
            joint=b[side+'Hand'+finger+'3'].bone
            axis=np.array((joint.tail_local-joint.head_local).normalized())
            dist=v-np.array(joint.head_local)
            u=dist@axis
            off=dist-u[:,None]*axis
            radius=np.linalg.norm(off,axis=1)
            w=np.clip((.012-radius)/.004,0,1)*np.clip(u/.016,0,1)*np.clip((.04-u)/.008,0,1)
            d+=w[:,None]*(.0019*axis+.093*off)
    shape(body,'Finger ease',d)
