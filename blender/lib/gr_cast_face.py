"""Guest-specific hm08 rest-space sculpture, colour registration and expression.
The portrait plates supply skin colour only. No camera-space image or painted
facial feature is composited. Coordinates for sculpture below are millimetres.
"""
from math import pi
import json
import numpy as np
import bpy
import gr_kit as g
from gr_complexion import (Finish, fitted, field, shape, anchor, coords, anatomy,
                           complexion, mouth, P, k)
from gr_coiffure import strands, fibre

CHAIRS={18:'blue',17:'glass',16:'redstole',21:'left51',20:'moustache51',
        19:'shawl51',7:'grey51',6:'bob51',42:'owner'}
# vault breadth and lift, jaw, chin drop/projection, cheek width & relief,
# nasal bridge, tip, alar width, nose length, supraorbital rim and cant,
# lid closure in repose, lip breadth and fullness, pinna flare, skin age
MODELS={
'blue':       ( 2,-4, 5,-2, 0, 3, 5,-2, 0, 1, 2, 1, .9,.19, 2, .4, 2,.76),
'glass':      (-2, 4,-3, 3, 5, 1, 3, 1, 2,-1,-1, 3,1.4,.18,-1,-.4, 2,.12),
'redstole':   ( 1, 2,-1,-4, 0, 3, 3,-3,-5, 3, 0, 0,1.0,.03, 4,1.0,-1,.18),
'left51':     ( 4, 3, 8, 4, 4, 2, 1, 3, 3, 1, 1, 4,-.6,.10, 1,-.3, 3,.36),
'moustache51':( 5,-1, 9,-4, 2, 6, 5,-1, 1, 4,-1, 3,0.4,.08, 3, .4, 2,.68),
'shawl51':    (-3, 4,-2, 7, 2,-1, 3, 0, 2, 0, 2, 1, .7,.19, 0, .1,-2,.69),
'grey51':     (-2, 6, 2, 7, 5, 4, 0, 4, 1, 2, 3, 5,-1.2,.14, 3,-.8,5,1.0),
'bob51':      (-1, 4,-5, 1, 4, 0, 1, 3, 5,-1, 0, 2, .8,.02, 1,.7,-2,.46),
'owner':      ( 3, 1, 2, 2, 0, 1, 2, 1, 1,-1, 0, 1, .6,.11, 1, .1,3,.34)}
# Horizontal position of face centre, interocular half-distance, eye row,
# chin and mouth rows, yaw correction at the nose, skin linear tint,
# lip pigment. Coordinates refer to a 960x544 sampling of the whole sheet.
PLATES={
'blue':(446,40,194,347,289,-6,(.65,.336,.206),(.406,.139,.128)),
'glass':(123,36,161,300,250,-5,(.557,.252,.16),(.341,.103,.077)),
'redstole':(480,43,185,328,270,0,(.212,.071,.043),(.269,.021,.032)),
'left51':(478,34,168,295,248,0,(.61,.285,.188),(.41,.106,.091)),
'moustache51':(479,40,176,326,265,0,(.183,.069,.041),(.179,.038,.031)),
'shawl51':(461,34,177,300,256,-4,(.628,.33,.207),(.46,.159,.164)),
'grey51':(479,51,214,391,328,0,(.562,.262,.17),(.351,.099,.076)),
'bob51':(128,35,182,324,270,-5,(.701,.393,.29),(.514,.003,.013))}
PICKS=json.loads((k.ROOT/'config/picks.json').read_text())['stills']

def gauss(x,m,r):
    return np.exp(-((x-m)/r)**2)

def model(seat):
    if seat in CHAIRS:return MODELS[CHAIRS[seat]]
    # Even when the same library person is cast twice, each seat has a
    # different neutral skull, feature spacing, soft tissue and age.
    rand=np.random.default_rng(g.seed+seat*173)
    return rand.uniform((-4,-6,-6,-5,-3,-3,-1,-3,-4,-2,-4,-1,-1,.02,-2,-.8,-2,.12),
                        (5,5,7,5,3,5,5,4,5,3,5,4,1,.19,3,1,4,.90))

def face_coordinates(v,head):
    cx,cy,cz,s,lip=head
    x,y,z=((v-[0,cy,cz])*(1000/s)).T
    u=abs(x)
    gate=np.clip((48-y)/32,0,1)
    def patch(r,h,w,b):
        return gate*gauss(u,r,w)*gauss(z,h,b)
    return x,y,z,u,patch

def carve(v,head,seat):
    cx,cy,cz,s,lip=head
    x,y,z,u,p=face_coordinates(v,head)
    side=np.sign(x)
    width,crown,jaw,length,chin,cheek,bone,ridge,nose,wing,drop,brow,tilt,squint,lips,full,ear,age=model(seat)
    # Bind the brow, lashes and skin to the same deformation field. Protect
    # the back of the head and neck under the mandibular angle.
    row=(lip[2]-cz)*1000/s
    a=gauss(z,64,64)*np.clip((z+22)/45,0,1)
    pinna=gauss(u,75,17)*gauss(y,78,32)*gauss(z,-13,39)
    dx=x/69*width*a+side*(p(51,-74,24,34)*jaw+p(56,-24,24,21)*cheek+pinna*ear)
    dy=-bone*p(37,-21,24,15)-chin*p(0,row-27,26,16)+age*4*p(51,-47,17,19)
    dz=crown*a*np.clip(z/103,0,1)-length*p(0,row-30,46,23)-age*4*pinna
    # A defined columella, turned tip and separately flared wings.
    dy-=ridge*p(0,-10,10,24)+nose*p(0,-36,11,14)
    dx+=side*wing*p(15,-41,9,11)
    dz-=drop*p(2,-36,16,18)
    dy+=1.6*p(8,-46,4,3)-1.8*p(13,-39,5,6)
    dy-=brow*p(26,15,28,11)
    orbit=p(31,0,18,8)
    dz+=(tilt*(u-30)/12-squint*z)*orbit+.86*np.sin(.062*x+seat)*p(31,19,21,10)
    dy-=.86*p(31,-5,15,3.5)+.7*p(33,6,17,3)
    # Malar folds, glabella, tear trough, subtle asymmetry.
    crease=gauss(u,17-.43*(z+39),2.4)*p(27,-56,19,21)
    trough=gauss(z,-12+.012*(u-31)**2,2.3)*p(32,-10,20,7)
    dy+=(1+2.48*age)*(crease+trough*.45)+age*2.9*p(6,17,2.2,9)
    # The older faces carry weight below the zygoma, and a pair of
    # glabellar furrows. Let the jowls break the oval across the jaw.
    dy+=age*(3.8*p(41,-50,14,15)-2.8*p(35,-72,17,19)+.81*p(18,-87,4,9))
    dy+=age*1.33*gauss(u,5+.19*(z-18),1.91)*p(5,21,15,10)
    dx+=age*np.sign(x)*(4.6*p(39,-89,23,16)+1.5*p(42,-14,15,11))
    dz-=age*(3.8*p(38,-72,21,23)+.86*p(31,-10,14,8))
    if seat==7:
        dy+=4.3*p(36,-54,14,18)+3.7*p(0,-39,11,13)
        dy-=3.9*p(23,18,21,11)
        dz+=1.1*p(0,-42,5,9)
    if seat in (18,19):
        dy+=2.2*p(0,0,11,33)
        dx+=np.sign(x)*1.6*p(14,-38,8,13)
    if seat==16:
        dz+=.7*p(29,-2,14,4)
        dy+=1.6*p(0,-28,9,27)

    dy-=age*.94*p(33,-10,17,5)
    dx+=lips*side*p(23,row,13,13)+np.sin(seat)*p(0,-35,14,24)
    dy-=full*p(0,row,24,10)
    # Separate the tubercle, nasolabial pad and philtral pillars.
    dy+=1.21*p(0,row+13,2.8,7)-.79*p(5,row+11,2,6)
    dz+=1.27*p(0,row,6,5)-.66*p(10,row+3,6,5)
    dz+=np.sin(seat*4.1)*x*.072*p(17,row,11,12)

    dz+=full*.6*np.tanh((z-row)/2)*p(0,row,22,8)+.67*side*p(21,row,11,11)
    return np.column_stack([dx,dy,dz])*(s*.001)

def shout(body,key,head,seat):
    base=coords(body.data.shape_keys.reference_key.data)
    delta=coords(key.data)-base
    v=fitted(body)
    x,y,z,u,p=face_coordinates(v,head)
    age=model(seat)[-1]
    s=head[3]
    # Press up under the orbit, gather the nasolabial fold and tense the
    # sternomastoid under the ear. All of this follows the existing vowel.
    malar=p(42,-25,24,19)
    edge=p(27,-62,12,17)
    rim=p(31,0,16,7)
    neck=gauss(u,46+.18*(z+98),5)*gauss(z,-131,41)*gauss(y,21,29)
    amp=.91+.12*np.cos(seat*5)
    delta[:,2]+=s*.001*(4.2*malar+amp*3.1*edge+(.27-z*.216)*rim+1.9*p(33,15,24,10))
    if seat==16:
        delta[:,2]+=s*.001*(.82-.41*z)*rim
    if seat in (19,6):delta[:,2]+=.0022*p(0,-86,25,17)
    if seat==17:delta[:,0]+=.003*np.sign(x)*p(19,-76,10,15)
    if seat==20:delta[:,2]-=.0016*p(22,-83,17,16)
    delta[:,0]+=s*.001*np.sign(x)*(2.3*edge+1.1*malar)
    delta[:,1]-=s*.001*(3.7*malar+3.6*neck-2.1*edge)
    # Keep the lower dentition on the mandible, extend the slack under the chin.
    delta[:,2]*=1+.112*p(0,-90,44,33)
    key.data.foreach_set('co',(base+delta).astype('f').ravel())

def geometry(body,rig,seat,num,jaw):
    head=anatomy(body,rig,num)
    v=fitted(body)
    delta=carve(v,head,seat)
    shape(body,'Casting '+CHAIRS.get(seat,str(seat)),delta)
    cx,cy,cz,s,lip=head
    # The opening has changed, while the actual globe retains its radius.
    final=(cx,cy-.00041*s,cz,s,v[474]+delta[474])
    if jaw:
        shout(body,jaw,final,seat)
        before=set(g.current.objects)
        mouth(rig,body,final,jaw,num)
        # A lifted tongue visible behind the lower incisors. Give the
        # dental arches a little asymmetry and a softer value at the back.
        for o in set(g.current.objects)-before:
            if o.name.startswith('Tongue'):
                o.location.y-=.0045*s
                o.location.z+=.00265*s
                a=Finish('',mat=o.active_material)
                a.p.inputs['Emission Strength'].default_value=.36
                a.p.inputs['Emission Color'].default_value=(.573,.084,.069,1)
                a.p.inputs['Coat Weight'].default_value=.35
                a.bump(a.noise(a.node('TexCoord').outputs['Generated'],115,3),.00024,.51)
                for key in o.data.shape_keys.key_blocks:
                    for pt in key.data:
                        r=abs(pt.co.x)/s
                        pt.co.z+=s*(.0021*np.exp(-((r-.007)/.011)**2)-.00058*np.exp(-(r/.0024)**2))
            if o.name.startswith(('Upper','Lower')):
                a=Finish('',mat=o.active_material)
                a.p.inputs['Base Color'].default_value=(.615,.507,.381,1)
                a.p.inputs['Emission Strength'].default_value=.077
                o.location.z+=(-.0012 if seat==20 else .00024)*s
                for pt in o.data.vertices:
                    pt.co.z+=.00056*np.sin(pt.co.x*400+num*.25)

    return final

def adapt(o,head,seat):
    v=fitted(o)
    if not o.data.shape_keys:o.shape_key_add(name='Basis')
    shape(o,'Contour',carve(v,head,seat))

def attribute(a,name):
    d=a.node('SeparateXYZ')
    a.put(a.attr(name),d.inputs[0])
    return d.outputs

def pigment(a,body,head,seat,base):
    # Calibrated frontal colour lookup on the neutral mesh. Disable the
    # projection on all feature boundaries, hair, jaw edge and neck. It
    # moves with the skin. Teeth, eyelids and lip colour are separate.
    v=fitted(body)
    x,y,z,u,p=face_coordinates(v,head)
    name=CHAIRS.get(seat)
    age=model(seat)[-1]
    if name in PLATES:
        col,hx,row,chin,mouth_row,parallax,tone,_=PLATES[name]
        cx,cy,cz,s,lip=head
        factor=hx*s/(cx*1000)
        height=(cz-lip[2])*1000/s
        xp=col+factor*x+parallax*p(0,-33,18,28)
        yp=row-z*(mouth_row-row)/height
        yp+=np.maximum(0,-z-height)*((chin-mouth_row)/(34+model(seat)[3])-(mouth_row-row)/height)
        mask=np.clip((60-u)/16,0,1)*np.clip((19-y)/15,0,1)*np.clip((z+height+31)/14,0,1)
        maxrow={'blue':17,'moustache51':50,'left51':43,'glass':48,'grey51':49}.get(name,45)
        mask*=np.clip((maxrow-z)/12,0,1)
        mask*=1-np.clip(3.4*p(31,5,24,16),0,1)
        if seat==16:
            mask*=1-np.clip(1.8*p(41,-29,8,17),0,1)
        mask*=1-np.clip(3*p(0,-height,28,12),0,1)
        mask*=1-np.clip(1.7*p(1,-44,18,9),0,1)
        if name in ('blue','bob51','glass','shawl51'):
            mask*=np.clip((x+53)/17,0,1)
        field(body,'Print',np.column_stack([xp/960,1-yp/544,mask]))
        ref=a.node('TexImage')
        key='guest_'+name+'_sheet'
        ref.image=bpy.data.images.load(str(k.ROOT/'assets/gen/stills'/key/(PICKS[key]+'.png')),check_existing=True)
        a.put(a.attr('Print'),ref.inputs['Vector'])
        weight=attribute(a,'Print')[2]
        t=(*tone,1)
        base=a.mix(base,a.mix(t,a.attr('Perfusion'),.68,'MULTIPLY'),.41)
        base=a.mix(base,ref.outputs['Color'],a.math('MULTIPLY',weight,.67))
    else:
        base=a.mix(base,(1.23,1.12,1.10,1),.24,'MULTIPLY')
    # Fine relief follows rest position and stretches with each vowel.
    field(body,'Head local',np.column_stack([u,z,y]))
    X,Z,Y=attribute(a,'Head local')
    add=lambda x,y:a.math('ADD',x,y)
    mul=lambda x,y:a.math('MULTIPLY',x,y)
    def cut(d,width):
        return a.math('MAXIMUM',0,add(1,mul(-1/width,a.math('ABSOLUTE',d,0))))
    def sin(x):return a.math('SINE',x,0)
    wiggle=add(mul(a.noise(a.attr('Neutral'),285,2),.86),-.43)
    lines=0
    for j in range(3):
        brow=add(add(Z,-27-j*6.4),add(wiggle,mul(2.5,sin(mul(X,.078+j*.01)))))
        crows=add(add(Z,mul(add(X,-45),-.19+j*.34)),wiggle)
        lines=add(lines,add(mul(cut(brow,.84),cut(X,50)),mul(cut(crows,.78),cut(add(X,-53),11))))
    fold=add(add(X,-17),add(mul(add(Z,41),.43),wiggle))
    lines=add(mul(lines,age),mul(cut(fold,1.4),mul(cut(add(Z,56),22),age+.28)))
    lines=mul(lines,cut(add(Y,14),38))
    # Break up the creases and vary the fold spacing on the two cheeks.
    lines=mul(lines,add(.09,a.noise(a.attr('Neutral'),181,2)))
    bags=add(Z,add(11,add(mul(-.014,mul(add(X,-31),add(X,-31))),wiggle)))
    lines=add(lines,mul(mul(cut(bags,1.05),cut(add(X,-31),17)),age*.71))
    lines=mul(lines,cut(add(Y,14),46))
    if name=='redstole':
        X0=a.node('SeparateXYZ')
        a.put(a.attr('Neutral'),X0.inputs[0])
        for r,h in [(39,-21),(44,-40)]:
            dot=mul(cut(add(mul(X0.outputs[0],1000/head[3]),-r),1.6),cut(add(Z,-h),1.5))
            base=a.mix(base,(.021,.004,.002,1),a.math('MINIMUM',1,mul(dot,2.9)))
    # Thin pigment on the lower orbital pad, broken crow's feet,
    # forehead and cheek lines, with no continuous ink across them.
    pad=mul(mul(cut(add(X,-32),17),cut(add(Z,10),7)),cut(add(Y,11),24))
    base=a.mix(base,(.77,.625,.531,1),mul(pad,age+.08),'MULTIPLY')
    pleat=add(X,add(-6,mul(-.17,add(Z,-18))))
    fret=mul(mul(cut(pleat,1.2),cut(add(Z,-20),13)),cut(add(Y,21),17))
    lines=add(lines,mul(fret,age*.52))
    previous=a.p.inputs['Normal'].links[0].from_socket
    a.bump(add(1,mul(-1,lines)),.00059,.73,previous)
    return a.mix(base,(.48,.31,.26,1),lines,'MULTIPLY')


def finish(body,rig,num,seat,head=None):
    name=CHAIRS.get(seat)
    sex='female' if num%2 else 'male'
    atlas={31:'african',6:'african',45:'asian',36:'asian',43:'asian',8:'asian'}.get(num,'caucasian')
    age=model(seat)[-1]
    age='old' if age>=.78 else 'middleage' if age>=.3 else 'young'
    mat=complexion(body,rig,sex,atlas,age)
    retouch(body,mat,seat,head)

def retouch(body,mat,seat,head=None):
    a=Finish('',mat=mat)
    hand=head is None
    for n in a.nt.nodes:
        if n.type=='MIX_RGB' and not n.inputs[0].is_linked:
            v=n.inputs[0]
            if abs(v.default_value-.54)<.001:v.default_value=.096
            if abs(v.default_value-.36)<.001:v.default_value=.17
        if n.type=='BUMP':
            d=n.inputs['Distance']
            if abs(d.default_value-.00113)<.00001:d.default_value=.00025
            if abs(d.default_value-.001)<.00001:d.default_value=.00083
    i=a.p.inputs
    i['Specular IOR Level'].default_value=.34
    i['Subsurface Weight'].default_value=.43
    color=i['Base Color'].links[0].from_socket
    if hand:
        color=a.mix(color,(.687,.309,.214,1),.32)
    else:
        color=pigment(a,body,head,seat,color)
        for slot in body.material_slots:
            if not slot.name.startswith('Vermilion'):continue
            w=Finish('',mat=slot.material)
            key=CHAIRS.get(seat)
            if key in PLATES:
                t=PLATES[key][-1]
                p=w.p.inputs
                weight=.78 if key in ('redstole','bob51') else .67
                w.put(w.mix(p['Base Color'].links[0].from_socket,(*t,1),weight),p['Base Color'])
                p['Coat Weight'].default_value=.29 if key in ('redstole','bob51') else .081
                u=w.node('VectorMath')
                u.operation='MULTIPLY'
                w.put(w.attr('Neutral'),u.inputs[0])
                u.inputs[1].default_value=(3.2,1,.74)
                flutes=w.noise(u.outputs[0],360,3,.27)
                w.bump(flutes,.00037,.64)
                # Fade at the contour of the vermilion and keep a sharp
                # reflected highlight along the moist edge.
                strength=w.math('MULTIPLY',w.math('SUBTRACT',1,w.attr('Pomade')),.084 if key in ('redstole','bob51') else .24)
                original=p['Base Color'].links[0].from_socket
                w.put(w.mix(original,(*PLATES[key][-2],1),strength),p['Base Color'])
        X,Z,Y=attribute(a,'Head local')
        oil=a.math('MAXIMUM',0,a.math('SUBTRACT',1,a.math('DIVIDE',X,34)))
        oil=a.math('MULTIPLY',oil,a.math('LESS_THAN',Y,-12))
        a.put(a.math('SUBTRACT',i['Roughness'].links[0].from_socket,a.math('MULTIPLY',oil,.089)),i['Roughness'])
    # Sub-millimetre texture in the highlights and the colour itself.
    # No low-frequency pigment noise over the cheek or forehead.
    n=a.noise(a.attr('Neutral'),1240,2)
    grain=a.mix((.62,.53,.48,1),(1.40,1.46,1.48,1),n)
    a.put(a.mix(color,grain,.45,'MULTIPLY'),i['Base Color'])

def hands(body,rig):
    """Shape the extensor fan in neutral space and lift the proximal knuckles."""
    v=fitted(body)
    d=np.zeros_like(v)
    color=np.empty_like(v)
    body.data.attributes['Perfusion'].data.foreach_get('vector',color.ravel())
    for side in ('Left','Right'):
        def joint(f):return np.array(rig.data.bones[P+side+'Hand'+f].head_local)
        wrist=joint('')
        q=joint('Index1')-joint('Pinky1')
        across=q/np.linalg.norm(q)
        idx=np.where(np.linalg.norm(v-wrist,axis=1)<.20)[0]
        pts=v[idx]
        nail=np.unique([i for p in body.data.polygons if p.material_index==3 for i in p.vertices])
        if not len(nail):continue
        for j,name in enumerate(('Pinky','Ring','Middle','Index')):
            tip=joint(name+'3')
            a=joint(name+'1')
            start=wrist+(j-1.5)*.0045*across
            u=a-start
            t=(pts-start)@u/(u@u)
            normal=np.cross(across,u)
            normal/=np.linalg.norm(normal)
            end=rig.data.bones[P+side+'Hand'+name+'3']
            nails=v[nail[np.linalg.norm(v[nail]-tip,axis=1)<.017]]
            if len(nails)<2:continue
            if (nails.mean(0)-(tip+np.array(end.tail_local))*.5)@normal<0:normal*=-1
            w=pts-start-t[:,None]*u
            back=(w@normal)
            outer=np.clip((back-.001)*135,0,1)
            k=np.exp(-((t-.55)/.53)**4)*outer
            lat=w@across
            ridge=(gauss(lat,0,.0041)-.31*gauss(lat,.0067,.004))
            lift=gauss(t,1,.16)*gauss(lat,0,.008)*outer
            pull=gauss(t,.96,.12)*gauss(lat,.009,.003)*outer
            d[idx]+=(k*.0029*ridge+.0018*lift-.0017*pull)[:,None]*normal
            color[idx]-=(k*gauss(lat,-.003,.003))[:,None]*(.085,.049,.024)
            color[idx]-=lift[:,None]*(.032,.081,.045)
    shape(body,'Extensors',d)
    field(body,'Perfusion',color.clip(.33,1.1))

def eyes(rig,head,seat,hero):
    cx,cy,cz,s,lip=head
    n,m=(124,91) if hero else (44,32)
    sclera=Finish('Conjunctiva',(.65,.54,.47),.36,.16)
    sclera.put(sclera.attr('Iris fibres'),sclera.p.inputs['Base Color'])
    sclera.p.inputs['Specular IOR Level'].default_value=.14
    sclera.p.inputs['Subsurface Weight'].default_value=.075
    sclera.p.inputs['Subsurface Scale'].default_value=.00034
    a,b=np.meshgrid(np.arange(n)*(2*pi/n),np.linspace(.00001,np.pi-.00001,m+1)**1.42/(pi**.42))
    faces=[(j*n+h,(j+1)*n+h,(j+1)*n+(h+1)%n,j*n+(h+1)%n) for j in range(m) for h in range(n)]
    a,b=a.ravel(),b.ravel()
    r=.0144*s*np.sin(b)
    iris=r/(.00595*s)
    intensity=.87+.26*np.sin(68*a+3*iris)+.19*np.sin(32*a-iris)*np.cos(19*a)
    tint={7:(.125,.126,.156),21:(.172,.103,.055),6:(.128,.061,.032),
          19:(.102,.041,.02)}.get(seat,(.063,.023,.012))
    radial=intensity[:,None]*tint
    radial*=np.clip(1-(iris[:,None]-.72)*3,.11,1)
    radial[iris<.49]=(.003,.0017,.001)
    white=np.array([.619,.526,.467])*np.clip((1.36-.47*iris)[:,None],.20,.9)
    c=np.where((iris[:,None]<1)&(b[:,None]<1),radial,white)
    c*=np.clip(.83-54*(r*np.sin(a)),.39,1)[:,None]
    cornea=Finish('Tear film',(.016,.012,.011),.061)
    mix=cornea.node('MixShader')
    clear=cornea.node('BsdfTransparent')
    gloss=cornea.node('BsdfAnisotropic')
    gloss.inputs['Roughness'].default_value=.098
    cornea.put(.089,mix.inputs[0])
    cornea.put(clear.outputs[0],mix.inputs[1])
    cornea.put(gloss.outputs[0],mix.inputs[2])
    cornea.put(mix.outputs[0],cornea.nt.nodes['Material Output'].inputs['Surface'])
    for side in (-1,1):
        def globe(layer):
            # Recess the pigment behind a clear positive meniscus.
            h=(.0144*s*np.cos(b)+layer*s*np.maximum(1-iris**2,0))
            return np.stack([side*cx+r*np.cos(a)-side*.034*h,cy-h,cz+r*np.sin(a)+(.11 if seat==16 else .036)*h],axis=1)
        o=g.mesh('Iris',(0,0,0),sclera.m,globe(-.00054),faces,smooth=True)
        field(o,'Iris fibres',c)
        anchor(o,rig)
        if hero:
            cells=[f for f in faces if b[f[0]]<.46]
            anchor(g.mesh('Aqueous',(0,0,0),cornea.m,globe(.0013)+[0,-.00007,0],cells,smooth=True),rig)

def lids(lash,rig,head,jaw,seat):
    """Fit the tear margin to the actual lashes01 lower lid ring."""
    pts=fitted(lash)
    ring=pts[[21,8,17,16,15,14,13,12,11,10,9,7]]
    ring=ring[np.argsort(abs(ring[:,0]))]

    rim=Finish('Lid margin',(.351,.098,.069) if seat not in (20,16) else (.13,.039,.029),.27,.43)
    lac=Finish('Lacrimal lake',(.32,.079,.074),.23,.39)
    for side in (-1,1):
        p=ring.copy()
        p[:,0]=abs(p[:,0])*side
        p[:,1]-=.00062
        o=g.cord('Wet line',p,.00029,rim.m)
        anchor(o,rig)
        eye=g.ball('Caruncle',p[0],(.00121,.00075,.00076),lac.m)
        anchor(eye,rig)
        if jaw:
            driver=o.driver_add('location',2).driver
            var=driver.variables.new()
            var.type='SINGLE_PROP'
            var.targets[0].id_type='KEY'
            var.targets[0].id=jaw.id_data
            var.targets[0].data_path=jaw.path_from_id('value')
            driver.expression=var.name+'*0.0011'
