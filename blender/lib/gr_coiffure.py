"""Parted, set and waved grooms in the head bone's rest frame, with tapered Cycles curves."""
from math import pi
import bpy
import numpy as np
import gr_kit as g
from gr_complexion import Finish,anchor,fitted

def strands(name,points,rad,mat):
    hair=bpy.data.hair_curves.new(name)
    n,k,_=points.shape
    hair.add_curves([k]*n)
    hair.attributes['position'].data.foreach_set('vector',np.ascontiguousarray(points,dtype='f').ravel())
    a=hair.attributes.new('radius','FLOAT','POINT')
    a.data.foreach_set('value',np.ascontiguousarray(np.broadcast_to(rad,(n,k)),dtype='f').ravel())
    hair.materials.append(mat)
    return g.attach(bpy.data.objects.new(name,hair))

def fibre(name,rgb,rough=.4):
    a=Finish(name,rgb,rough)
    n=a.node('BsdfHairPrincipled')
    n.parametrization='COLOR'
    n.inputs['Color'].default_value=(*rgb,1)
    n.inputs['Roughness'].default_value=rough
    if 'Random Color' in n.inputs:n.inputs['Random Color'].default_value=.22
    if 'Random Roughness' in n.inputs:n.inputs['Random Roughness'].default_value=.17
    a.put(n.outputs[0],a.nt.nodes['Material Output'].inputs['Surface'])
    return a.m

def groom(rig,head,number,seat,hero):
    cx,cy,cz,s,_=head
    rng=np.random.default_rng(g.seed+seat*139+number)
    woman=number%2==1
    # Pale ash, auburn, umber, espresso. A scattering of silver in the part.
    shade={45:(.054,.023,.014),8:(.092,.036,.015),31:(.023,.009,.007),1:(.102,.024,.009),
           43:(.114,.038,.013),6:(.012,.008,.007),44:(.033,.014,.010),
           7:(.122,.05,.018),18:(.042,.021,.016),36:(.072,.054,.044)}
    rgb=np.array(shade[number])*(.82+.13*(seat%4))
    silver=.015+(.19 if seat%7 in (0,5) else .015)
    if number==45:silver=.08
    part=(.34 if number in (45,7,8,44) else -.30)
    cut=number in (6,)
    # Scale the cranial vault independently of eyeball size.
    v=fitted(next(o for o in g.current.all_objects if o.type=='MESH' and len(o.data.vertices)==19158))
    skull=v[:13380]
    top=skull[:,2].max()-cz
    width=np.max(abs(skull[(skull[:,2]>cz+.020*s)&(skull[:,2]<cz+.055*s),0]))
    back=skull[skull[:,2]>cz,1].max()-cy
    height=top+s*(.022 if woman else .006 if cut else .009)
    width+=s*(.021 if woman else .006 if cut else .009)
    deep=(back+s*(.028 if woman else .016))*.5
    centre=cy+deep-(.006 if number==43 else .015)*s
    base=Finish('Roots',tuple(rgb*.43),.53).m
    lockmat=fibre('Finger waves' if woman else 'Brilliantine',rgb,.335 if not cut else .43)
    silvermat=fibre('Salt',(.38,.318,.261),.42)
    def envelope(t,u,side,noise,phase):
        # Longitude runs from the hairline back to the occiput. Sweep from
        # the part across each temple, gathering the last third over the ears.
        q=np.minimum(1,t/.704)
        # Stagger the part. Short front wisps comb back over the root
        # line while the longer strands lift into the main wave.
        line=part+.064*np.sin(13*u+seat)+.027*np.sin(47*u)+.073*phase
        a=line+(side*pi*.5-line)*q
        phi=(1-u)*(1.045-.50*np.sin(a)**4)-1.465*u
        phi+=.062*np.sin(q*pi)*np.sin(8*u+number)
        swell=np.sin(pi*q)**.85
        full=np.clip((.70-u)*1.75,0,1)
        lock=np.sin(42*u+1.7*np.sin(6*t)+phase)

        r=(.0035*lock+.0014*np.cos(93*u-5*t+phase)+noise)*(.4+.6*full)
        r+=(.010 if woman else .006)*np.sin(3*pi*q-8*u+phase*.11)*swell*full
        r+=(.006 if woman else .003)*np.exp(-((q-.342)/.29)**2)*full*(side*part<0)
        r-=.009*np.exp(-((q/.061)**2))
        r+=.0028*phase*np.sin(11*q+u*32)
        if cut:r*=.22
        x=(width+r*s)*np.sin(a)*np.cos(phi)
        y=centre-(deep+.019*s+r*s)*np.sin(phi)
        z=cz+(height+r*s)*np.cos(phi)*np.cos(a)
        if woman:
            # Soft front wave rolled away from the brow. Vary roll and
            # part with the set, keeping the hair out of the eyes.
            z+=s*(.006*np.sin(3*a+seat)+.006*np.sin(9*u+seat))*full
            x-=s*.011*np.cos(a)*full*np.sin(4*u+seat)
        y-=full*swell*s*(.005 if number==43 else .013 if woman else .007)
        v=np.clip((t-.704)/.296,0,1.12)
        if woman:
            # Set the ends back under the ear, or up into a rolled bob.
            z-=s*v*(.069+(.012 if number in (1,45) else .002)+.009*lock+.012*np.sin(4*u+seat))
            curl=2*pi*v+.95*np.sin(27*u)+seat
            x+=side*s*(.010*np.sin(curl)*np.sin(v*pi)-.020*v**3+.006*lock*v)
            y+=s*(.011*v+.011*np.sin(curl+1.4)*np.sin(v*pi))
            x+=side*s*.006*np.cos(2.4*pi*t+phase*.3)*np.sin(t*pi)
        else:
            length=.010+.048*np.clip((u-.19)*3.9,0,1)**.63
            z-=s*v*(length+.004*lock)
            x-=side*s*.014*v**1.5
            y+=s*.025*v
        return np.stack((x,y,z),axis=-1)
    # Closely fitted dark root layers behind translucent foreshortened fibres.
    for side in (-1,1):
        t,u=np.meshgrid(np.linspace(0,1,52),np.linspace(.018,1.02,91))
        cap=envelope(t*.900,u,side,-.006,0).reshape(-1,3)
        faces=[(j,j+1,j+53,j+52)[::side] for j in range(cap.shape[0]-52) if j%52<51]
        obj=g.mesh('Underdressing',(0,0,0),base,cap,faces,smooth=True)
        anchor(obj,rig)
    n=(37000 if woman else 33500) if hero else 3900
    for side in (-1,1):
        count=int(n*(.51-side*part*.36))
        steps=32 if hero else 17
        u=rng.random((count,1))**1.12
        t=np.linspace(0,1,steps)[None,:]
        phase=rng.normal(0,.41,(count,1))
        start=rng.uniform(-.004,.022,(count,1))
        end=rng.uniform(.800,1.115,(count,1))
        if cut:
            start=rng.uniform(.00,.88,(count,1))
            end=start+.118
        t=np.clip(start+(end-start)*t,0,1)
        stray=rng.random((count,1))<.031
        wander=rng.normal(0,.013,(count,1))+stray*rng.normal(.0,.029,(count,1))
        turn=u+np.sin(6*t+u*32+phase)*wander+.002*np.cos(17*t+phase)
        outer=rng.normal(.00045,.00235,(count,1))
        drift=outer+stray*.010*np.sin(5*t+phase)
        p=envelope(t,turn,side,drift,phase)
        comb=stray*s*np.sin(t*9+phase)
        p[:,:,0]+=side*.007*comb
        p[:,:,2]+=.004*comb
        p+=rng.normal(0,.00051 if not cut else .00065,p.shape)
        taper=(.000097 if hero else .00028)*s*rng.uniform(.71,1.1,(count,1))*np.linspace(1,.16,steps)**.52
        salt=rng.random(count)<silver
        for mask,mat in ((salt,silvermat),(~salt,lockmat)):
            anchor(strands('Marcel',p[mask],taper[mask],mat),rig)
    # Short hairs at the nape bridge the split between the combed sides.
    n=6300 if hero else 950
    t=np.linspace(0,1,13)[None,:]
    alpha=rng.uniform(-1.22,1.22,(n,1))+.04*np.sin(t*4)
    h=rng.uniform(-.008,.049,(n,1))-rng.uniform(.059,.071 if not woman else .074,(n,1))*t
    y=deep+.012*s+.005*s*np.sin(t*pi)+.14*h-.021*t**2*s
    p=np.stack([(width-.004)*np.sin(alpha)*(1-.18*t*t),centre+np.cos(alpha)*y,cz+s*h],2)
    anchor(strands('Nape',p,np.linspace(.000134,.000036,13),lockmat),rig)

def fuzz(o,rig,number):
    """Comb short brow fibres through the library arch."""
    rng=np.random.default_rng(g.seed+number)
    atlas=fitted(o)
    v=atlas[np.array([p.vertices[:3] for p in o.data.polygons])]
    v=v[rng.integers(0,len(v),1450)]
    root=(rng.dirichlet([1,1,1],len(v))[:,:,None]*v).sum(axis=1)
    t=np.linspace(0,1,6)[None,:]
    x,y,z=root.T[:,:,None]
    u=np.clip((abs(x)-.01)/.049,0,1)
    length=rng.uniform(.65,1.23,x.shape)
    shape=np.stack((x+np.sign(x)*length*t*(.003+.003*u),
                    y-.001-.001*np.sin(pi*t)+t*u**2*.006,
                    z+t*length*(.0027-.004*u)+.0014*np.sin(t*pi)),axis=2)
    brown=fibre('Brow',(.035,.014,.009),.52)
    anchor(strands('Eyebrow hairs',shape,np.linspace(.000050,.000015,6),brown),rig)


def lashes(o,rig,number):
    """Upper lashes following the MPFB lashes01 rim. Roots tucked into the lid."""
    ring=fitted(o)[[21,20,19,18,1,0,2,3,4,5,6,7]]
    rng=np.random.default_rng(g.seed+117*number)
    m=fibre('Mascara',(.019,.007,.005),.43)
    for side in (-1,1):
        u=np.sort(rng.uniform(.045,.995,124 if number%2 else 88))
        k=u*(len(ring)-1)
        a=k.astype(int)
        root=ring[a]+(k-a)[:,None]*(ring[a+1]-ring[a])
        t=np.linspace(0,1,7)[None,:]
        h=(.3+.7*np.sin(pi*u*.82))[:,None]*rng.uniform(.74,1.24,(len(u),1))
        if number%2==0:h*=.73
        x=root[:,0,None]+.0057*h*t*(u[:,None]-.23+rng.normal(0,.12,h.shape))
        y=root[:,1,None]-.00094-.0076*h*(t-.23*t*t)
        z=root[:,2,None]+.00043+h*(.0049*t*t+.0008*t)
        points=np.stack((side*x,y,z),axis=2)
        anchor(strands('Upper lashes',points,np.linspace(.00012,.000014,7),m),rig)
