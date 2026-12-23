"""Second fitting of the gr_coiffure comb. Salon shapes in head space."""
import numpy as np
from math import pi
from gr_coiffure import strands,fibre,groom as house_cut
from gr_complexion import Finish,anchor,fitted,g,coords
from gr_cast_face import CHAIRS

# root shade, pale shade, percentage grey, part, extra height and width,
# length past ear, forelock lift, degree of wave
CUTS={
 'blue':((.032,.024,.03),(.71,.68,.68),.31,.34,14,22,99,-11,.19),
 'glass':((.034,.008,.004),(.249,.072,.022),.065,.46,17,7,31,15,.48),
 'redstole':((.023,.009,.006),(.14,.061,.029),.085,-.43,18,22,147,6,1.03),
 'left51':((.097,.038,.011),(.361,.196,.085),.135,.26,19,7,27,16,.55),
 'moustache51':((.017,.011,.012),(.368,.325,.294),.16,.5,10,5,27,6,.26),
 'shawl51':((.036,.011,.005),(.152,.049,.019),.12,-.29,27,18,56,12,.72),
 'grey51':((.062,.061,.069),(.65,.671,.718),.69,-.18,15,8,29,11,.38),
 'bob51':((.009,.006,.009),(.041,.027,.031),.12,-.36,16,21,97,-2,.19)}
def groom(rig,head,num,seat,hero):
    name=CHAIRS.get(seat)
    if name not in CUTS:return house_cut(rig,head,num,seat,False)
    cx,cy,cz,s,_=head
    rng=np.random.default_rng(g.seed+seat*139+num)
    rgb,salt,frac,part,dz,dx,length,lift,wave=CUTS[name]
    woman=num%2
    # Match the width of the sculpted temple, the crown and the occiput.
    v=fitted(next(o for o in g.current.all_objects if o.type=='MESH' and len(o.data.vertices)==19158))
    skull=v[:13380]
    h=skull[:,2]-cz
    height=h.max()+s*.001*dz
    width=np.max(abs(skull[(h>.02*s)&(h<.055*s),0]))+s*.001*dx
    deep=(skull[h>0,1].max()-cy+s*.022)*.5
    centre=cy+deep-.015*s
    base=Finish('Roots',tuple(np.array(rgb)*.55),.43).m
    lockmat=fibre('Pomade',rgb,.317 if name!='blue' else .365)
    silvermat=fibre('Frost',salt,.38)
    def comb(t,u,side,noise,phase):
        # Longitude decreases towards the nape. Roll the front over the brow,
        # train the sides back behind the ears, and turn under the ends.
        q=np.minimum(1,t/.67)
        end=np.maximum(0,(t-.67)/.33)
        line=part+.037*np.sin(u*12+seat)+.025*phase
        full=np.clip((.71-u)*1.62,0,1)
        a=line+(side*pi*.5-line)*q
        if not woman:
            # The top sweeps away from the forehead, the short side
            # is swept back behind the ear. Taper at the nape.
            a+=side*.114*np.sin(pi*q)*np.sin(pi*u)

        broad=side*part<0
        roll=np.sin(pi*q)**.86
        phi=(1-u)*(1.037-.49*np.sin(a)**4)-1.54*u
        phi+=.056*np.sin(q*pi)*np.sin(7*u+seat)
        wavelet=np.sin(41*u+.6*np.sin(4*t)+phase)
        curl=np.sin(3*pi*q-8*u+.17*phase)
        r=noise+.0025*wavelet+wave*(.0058*curl*roll*full+.00086*np.cos(93*u-5*t+phase))
        r+=.006*roll*full*broad-.005*np.exp(-(q/.061)**2)+.002*phase*np.sin(7*q+u*26)
        if name in ('grey51','moustache51'):
            r*=.86
        x=(width+r*s)*np.sin(a)*np.cos(phi)
        y=centre-(deep+.019*s+r*s)*np.sin(phi)
        z=cz+(height+r*s)*np.cos(phi)*np.cos(a)
        front=np.exp(-((u-.044)/.143)**2)
        crest=roll*front*(.5+.67*broad)
        z+=.001*s*lift*crest
        if not woman:
            z+=s*(.006*front+.006*np.sin(pi*q)*roll*full)
            y+=s*front*(.009-.016*crest)
            z-=s*.007*np.sin(pi*q)*np.sin(pi*u)

        y-=s*(.009+.003*woman)*roll*full
        if woman:
            # Dense, lightly curved fringe across the silver bob.
            if name=='blue':
                z-=s*.014*front*(.58+q)*broad
                y-=s*.008*front
            z+=s*(.004*np.sin(3*a+seat)+.003*np.sin(10*u+seat))*full
            x-=s*.006*np.cos(a)*full*np.sin(4*u+seat)
            length_factor=(1+.05*np.sin(6*u+seat)+wave*.032*wavelet)
            z-=s*end*.001*length*length_factor
            clock=2.45*pi*end+.59*np.sin(22*u)+seat
            flare=.011 if name=='redstole' else .005
            x+=side*s*(flare*wave*np.sin(clock)*np.sin(pi*end)+.005*end*wavelet*wave)
            x+=side*s*(.008*np.sin(pi*end)-.024*end**3)
            y+=s*(.002*end+.012*wave*np.cos(clock)*np.sin(pi*end))
            if name=='redstole':
                x+=side*s*.006*end
                y+=s*.012*end
            if name=='shawl51':
                y+=s*.023*end
            if name in ('bob51','blue'):
                y-=s*.015*np.sin(pi*end)
            x+=side*s*.006*wave*np.cos(2.4*pi*t+.3*phase)*np.sin(t*pi)
        else:
            # Taper into the sideburn. Short, combed back quiffs, no shag at nape.
            z-=s*end*(length*.001+.028*np.clip((u-.22)*3,0,1)+.002*wavelet)
            x-=side*s*.009*end**1.5*np.cos(phi)
            x+=side*s*(.003*wavelet*roll+.004*front*end)
            ear=np.exp(-((u-.24)/.16)**2)
            z+=s*end*(.019*front+.028*ear+.004*phase)
            x-=side*s*end*.008*ear
            z+=s*(.004*front*roll+.004*wavelet*end)


            y+=s*(.030*end*front-.024*(1-front)*end**1.5+.012*roll*full)
            y-=s*.008*crest
            if name in ('grey51','moustache51'):
                y+=s*.003*full
                z+=s*.004*front
        return np.stack((x,y,z),axis=-1)
    for side in (-1,1):
        t,u=np.meshgrid(np.linspace(0,1,52),np.linspace(.019,1.03,89))
        cap=comb(t*.949,u,side,-.005,0).reshape(-1,3)
        faces=[(j,j+1,j+53,j+52)[::side] for j in range(cap.shape[0]-52) if j%52<51]
        anchor(g.mesh('Root layer',(0,0,0),base,cap,faces,smooth=True),rig)
        n=int((33200 if woman else 26900)*(.51-side*part*.34))
        steps=31
        u=rng.uniform(0,1.05,(n,1))**1.14
        t=np.linspace(0,1,steps)[None,:]
        phase=rng.normal(0,.41,(n,1))
        start=rng.uniform(-.006,.019,(n,1))
        end=rng.uniform(.946,1.071,(n,1)) if woman else rng.uniform(.828,1.061,(n,1))
        t=np.clip(start+(end-start)*t,0,1)
        stray=rng.random((n,1))<.05
        wander=rng.normal(0,.008,(n,1))+stray*rng.normal(.0,.025,(n,1))
        turn=u+np.sin(6*t+u*32+phase)*wander+.0016*np.cos(17*t+phase)
        drift=rng.normal(.00027,.0034,(n,1))+stray*.012*np.sin(5*t+phase)
        p=comb(t,turn,side,drift,phase)
        p+=rng.normal(0,.00032,p.shape)
        taper=.000096*s*rng.uniform(.71,1.13,(n,1))*np.linspace(1,.145,steps)**.52
        bright=np.full_like(u,frac)
        if name=='blue':
            bright+=.43*np.cos(46*u+side*2)+.19*(u<.18)-.22*(u>.32)
        if name=='moustache51':
            bright+=.39*(u<.091)
        selection=(rng.random((n,1))<bright).ravel()
        for mask,mat in ((selection,silvermat),(~selection,lockmat)):
            anchor(strands('Comb',p[mask],taper[mask],mat),rig)
        if name=='moustache51':
            n=6700
            u=rng.uniform(.075,.72,(n,1))
            t=rng.uniform(.48,.84,(n,1))+.155*np.linspace(0,1,9)[None,:]
            p=comb(t,u,side,.0021,rng.normal(0,.22,(n,1)))
            anchor(strands('Grey temple',p,np.linspace(.000119,.000036,9),silvermat),rig)
    if not woman:
        forelock(name,head,rig,centre,height,width,deep,lockmat,silvermat,rng)
    # Bridge the back seam under the bob.
    n=4300
    t=np.linspace(0,1,12)[None,:]
    az=rng.uniform(-1.18,1.18,(n,1))+.025*np.sin(t*4)
    h=rng.uniform(-.005,.049,(n,1))-rng.uniform(.055,.068 if not woman else length*.001+.01,(n,1))*t
    y=deep+.012*s+.005*s*np.sin(t*pi)+.14*h-.021*t**2*s
    p=np.stack([(width-.004)*np.sin(az)*(1-.18*t*t),centre+np.cos(az)*y,cz+s*h],2)
    anchor(strands('Nape',p,np.linspace(.000134,.000036,12),silvermat if seat==7 else lockmat),rig)

def moustache(body,rig,head):
    """Salt and pepper, hair roots interpolated on the skin above the lip."""
    rng=np.random.default_rng(g.seed+913)
    v=fitted(body)
    _,_,_,s,lip=head
    x,y,z=((v-lip)/s).T
    near=(abs(x)<.035)&(y<.019)&(z>0)&(z<.023)
    n=4800
    a=rng.uniform(-1,1,(n,1))
    h=rng.uniform(.009,.016,(n,1))-.008*a**2
    w=np.exp(-((a*.025-x[near])/.0029)**2-((h-z[near])/.0029)**2)
    d=(w@y[near])[:,None]/np.maximum(1e-11,w.sum(1,keepdims=True))
    t=np.linspace(0,1,9)[None,:]
    a2=np.tanh(a*10)
    q=np.stack((.024*a+(.003*a2+.002*a)*t,
                d-.0024-.003*np.sin(t*2.2)+.003*t*a*a,
                h-t*rng.uniform(.004,.009,h.shape)),2)
    q+=rng.normal(0,.00032,q.shape)
    grey=rng.random(n)<.47
    for i,shade in ((grey,(.292,.267,.252)),(~grey,(.019,.009,.006))):
        o=strands('Pencil moustache',lip+s*q[i],np.linspace(.000118,.000031,9),fibre('Whisker',shade,.43))
        anchor(o,rig)
        f=o.driver_add('location',2).driver
        var=f.variables.new()
        var.type='SINGLE_PROP'
        var.targets[0].id_type='KEY'
        var.targets[0].id=body.data.shape_keys
        var.targets[0].data_path=body.data.shape_keys.key_blocks['House vowel'].path_from_id('value')
        f.expression=var.name+'*0.003'

def curls(o,mat):
    """Set the rear hair in curls around the owner's existing scalp guides."""
    n=len(o.data.curves)
    buf=np.empty(n*7*3,'f')
    o.data.attributes['position'].data.foreach_get('vector',buf)
    guide=buf.reshape(n,7,3)
    root=guide[:,0]
    rng=np.random.default_rng(g.seed+n)
    top=np.clip((root[:,2]-1.269)/.092,0,1)
    if n<42000:return
    # Neighbouring fibres belong to the same lock.
    t=np.linspace(0,1,23)[None,:]
    w=root-[.024,-.061,1.306]
    w/=np.maximum(.001,np.linalg.norm(w,axis=1,keepdims=True))
    u=np.cross(w,[0,1,0])
    u/=np.maximum(.001,np.linalg.norm(u,axis=1,keepdims=True))
    v=np.cross(w,u)
    phase=12*t+2*np.sin(root[:,0:1]*169)+1.8*np.sin(root[:,1:2]*192)
    phase+=2.7*np.cos(root[:,2:3]*170)
    a=.012*top[:,None]**1.4*np.sin(t*2.44)
    lift=a*(1.13+.56*np.cos(phase))
    path=root[:,None]+(guide[:,6]-root)[:,None]*t[:,:,None]+w[:,None]*lift[:,:,None]
    path+=(u[:,None]*np.sin(phase)[:,:,None]+v[:,None]*np.cos(phase)[:,:,None])*a[:,:,None]
    p=strands('Soft pin curls',path,np.linspace(.000099,.000022,23),mat)
    p.parent=o.parent
    p.parent_type='BONE'
    p.parent_bone=o.parent_bone
    p.matrix_parent_inverse=o.matrix_parent_inverse.copy()
    p.matrix_basis=o.matrix_basis.copy()

def forelock(name,head,rig,centre,height,width,deep,lockmat,silvermat,rng):
    """Rake staggered locks back over the side comb, starting at the hairline."""
    cx,cy,cz,s,lip=head
    n=11900
    t=np.linspace(0,1,28)[None,:]
    x0=rng.uniform(-.81,.78,(n,1))
    grey=name in ('grey51','moustache51')
    # A receding widow's peak on the older guests, a high ironed wave
    # on the young men. Sink both ends of each guide into the hair.
    w=np.sin(18*x0)+.32*np.sin(49*x0)
    theta=(1.067 if not grey else 1.006)-.242*x0*x0+.008*w+rng.normal(0,.046,x0.shape)
    theta=theta-t*rng.uniform(1.43,2.07,(n,1))
    crest=np.exp(-((t-.168)/.19)**2)
    fall=np.sin(pi*t)
    fullness=(.012 if grey else .021)*crest*(1-x0*x0)
    fullness+=(.0031*w+rng.normal(0,.0022,x0.shape))*np.sin(pi*t)**.26
    u=x0-(.102 if grey else .245)*fall*(1-x0*x0)
    x=width*u
    radius=np.sqrt(1-u*u)
    y=centre-(deep+.022*s+s*fullness)*radius*np.sin(theta)
    z=cz+(height+s*fullness)*radius*np.cos(theta)
    z+=s*(.014*fall-.009*(1-t)**11)
    # Emergence is inside the forehead. Along each shaft preserve
    # slope continuity across the line where the visible quiff starts.
    y+=s*.039*np.exp(-(t/.061)**2)
    x+=s*(.016 if not grey else .008)*np.exp(-(t/.097)**2)*(1-x0*x0)
    y+=s*.008*np.exp(-(t/.17)**2)*np.exp(-((x0-.35)/.22)**2)

    z-=s*.007*np.exp(-(t/.052)**2)

    q=np.stack((x,y,z),2)
    q+=rng.normal(0,.00028,q.shape)
    grey_rate={'grey51':.71,'moustache51':.38,'glass':.043,'left51':.142}[name]
    mask=rng.random(n)<grey_rate
    for test,m in ((mask,silvermat),(~mask,lockmat)):
        anchor(strands('Quiff',q[test],np.linspace(.000088,.000019,28),m),rig)

def ringlets(o):
    if len(o.data.curves)!=42500:return
    rng=np.random.default_rng(g.seed+9)
    buf=np.empty(42500*7*3,'f')
    o.data.attributes['position'].data.foreach_get('vector',buf)
    points=buf.reshape(-1,7,3)[:,0]
    # Keep the taper, take up the length over the crown. A core lock
    # contains finer hairs with slightly different pitch and radius.
    points=points[points[:,2]>1.272]
    n=420
    ids=rng.integers(0,len(points),n)
    bx=points[ids]
    w=bx-[.024,-.061,1.306]
    w/=np.maximum(.0001,np.linalg.norm(w,axis=1,keepdims=True))
    u=np.cross(w,[1,0,0])
    u/=np.maximum(.0001,np.linalg.norm(u,axis=1,keepdims=True))
    v=np.cross(w,u)
    t=np.linspace(0,1,28)[None,:]
    spread=np.clip((bx[:,2:3]-1.282)/.089,.16,1.)
    r=spread*rng.uniform(.009,.017,(n,1))
    phase=t*rng.uniform(5.,10.4,(n,1))+rng.uniform(0,2*pi,(n,1))
    tail=spread*rng.uniform(.019,.027,(n,1))
    for shade,count in [((.011,.005,.004),34),((.055,.022,.014),14),((.099,.057,.036),4)]:
        groups=[]
        m=fibre('Curl',shade,.284)
        for j in range(count):
            a=phase+rng.normal(0,.16,(n,1))
            radius=r*rng.uniform(.73,1.18,(n,1))
            lift=(tail*t**.72+.006*np.sin(4.4*t))*rng.uniform(.81,1.08,(n,1))
            path=bx[:,None]+w[:,None]*lift[:,:,None]
            path+=u[:,None]*(radius*np.sin(a))[:,:,None]+v[:,None]*(radius*np.cos(a))[:,:,None]
            groups.append(path)
        q=strands('Crown curls',np.concatenate(groups),np.linspace(.000129,.00004,28),m)
        q.parent=o.parent
        q.parent_type='BONE'
        q.parent_bone=o.parent_bone
        q.matrix_parent_inverse=o.matrix_parent_inverse.copy()
        q.matrix_basis=o.matrix_basis.copy()
