"""Local, opt-in portrait build on the series MPFB rigs. Distances in metres.
The facial landmarks use MPFB's hm08 base topology and morphed eye helpers.
"""
from functools import lru_cache
from math import pi, sin
import numpy as np
import bpy
from mathutils import Matrix
import gr_kit as g
import sr_kit as k

PACK=k.ROOT/'assets/mpfb/assets_pack'
P='mixamorig:'
def coords(data):
    a=np.empty(len(data)*3,'f')
    data.foreach_get('co',a)
    return a.reshape(-1,3)

def fitted(body):
    if not body.data.shape_keys:
        return coords(body.data.vertices)
    ref=body.shape_key_add(name='Fitting',from_mix=True)
    vertices=coords(ref.data)
    body.shape_key_remove(ref)
    return vertices

def anchor(o,rig,bone='Head'):
    """Fit in neutral body coordinates. Follow the bone even through instance transforms."""
    b=rig.data.bones[P+bone]
    o.parent=rig
    o.parent_type='BONE'
    o.parent_bone=b.name
    o.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
    return o

def field(o,name,values):
    a=o.data.attributes.get(name) or o.data.attributes.new(name,'FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',np.ascontiguousarray(values,dtype='f').ravel())

def shape(body,key,displacement):
    ref=body.shape_key_add(name=key,from_mix=False)
    base=coords(body.data.shape_keys.reference_key.data)
    ref.data.foreach_set('co',(base+displacement).astype('f').ravel())
    ref.value=1.
    return ref

class Finish:
    def __init__(self,name,rgb=None,rough=.46,coat=0,mat=None):
        if mat is not None:
            self.m=mat
            self.p=mat.node_tree.nodes.get('Principled BSDF')
        else:
            self.m,self.p=k._principled(name)
            i=self.p.inputs
            i['Base Color'].default_value=(*rgb,1)
            i['Roughness'].default_value=rough
            i['Coat Weight'].default_value=coat
        self.nt=self.m.node_tree
    def node(self,name):
        return self.nt.nodes.new('ShaderNode'+name)
    def put(self,v,target):
        if isinstance(v,bpy.types.NodeSocket):
            self.nt.links.new(v,target)
        else:
            target.default_value=v
    def attr(self,name,kind='Vector'):
        a=self.node('Attribute')
        a.attribute_name=name
        return a.outputs[kind]
    def mix(self,a,b,f=.5,mode='MIX'):
        m=self.node('MixRGB')
        m.blend_type=mode
        for j,v in enumerate((f,a,b)):
            self.put(v,m.inputs[j])
        return m.outputs[0]
    def math(self,op,a,b):
        n=self.node('Math')
        n.operation=op
        self.put(a,n.inputs[0])
        self.put(b,n.inputs[1])
        return n.outputs[0]
    def noise(self,xyz,scale,detail=3,distort=0):
        n=self.node('TexNoise')
        self.put(xyz,n.inputs['Vector'])
        for i,v in [('Scale',scale),('Detail',detail),('Distortion',distort)]:
            n.inputs[i].default_value=v
        return n.outputs[0]
    def bump(self,source,dist,amount,previous=None):
        n=self.node('Bump')
        n.inputs['Distance'].default_value=dist
        n.inputs['Strength'].default_value=amount
        self.put(source,n.inputs['Height'])
        if previous is not None:self.put(previous,n.inputs['Normal'])
        self.put(n.outputs[0],self.p.inputs['Normal'])
        return n.outputs[0]

def complexion(body,rig,sex,atlas,aged,hand=False):
    """Layer blood colour, pigment, pores and sweat over the original UV layout."""
    a=Finish('Complexion · '+atlas,(.62,.32,.22))
    i=a.p.inputs
    uv=a.node('TexCoord').outputs['UV']
    pos=a.attr('Neutral')
    tex=a.node('TexImage')
    path=next((PACK/'skins'/('_'.join([aged,atlas,sex]))).glob('*diffuse*.png'))
    tex.image=bpy.data.images.load(str(path),check_existing=True)
    a.put(uv,tex.inputs['Vector'])
    pores=a.node('TexVoronoi')
    a.put(pos,pores.inputs['Vector'])
    pores.inputs['Scale'].default_value=1840
    mottle=a.noise(pos,127,4,.13)
    fine=a.noise(pos,932,2)
    colour=a.mix(tex.outputs['Color'],a.attr('Perfusion'),1,'MULTIPLY')
    colour=a.mix(colour,a.mix((.52,.27,.22,1),(1.46,1.54,1.64,1),mottle),.54,'MULTIPLY')
    colour=a.mix(colour,a.mix((.59,.44,.29,1),(1.32,1.28,1.21,1),fine),.36,'MULTIPLY')
    # Two broken, bowed folds over each moving joint, tied to the skinned
    # surface. The same neutral coordinates carry the pores across a bend.
    u=a.node('SeparateXYZ')
    a.put(a.attr('Flexion'),u.inputs[0])
    dist,_,weight=u.outputs
    grit=a.math('MULTIPLY',a.noise(pos,594,3),.00204)
    bend=a.math('ADD',dist,grit)
    lines=0
    for centre,width in ((-.00185,.00063),(.00068,.00068),(.00263,.00048)):
        d=a.math('ABSOLUTE',a.math('SUBTRACT',bend,centre),0)
        cut=a.math('MAXIMUM',0,a.math('SUBTRACT',1,a.math('DIVIDE',d,width)))
        lines=a.math('ADD',lines,cut)
    folds=a.math('MULTIPLY',weight,lines)
    folds=a.math('MULTIPLY',folds,a.noise(pos,151,2))
    colour=a.mix(colour,(.48,.34,.29,1),folds,'MULTIPLY')
    a.put(colour,i['Base Color'])
    i['IOR'].default_value=1.42
    i['Subsurface Weight'].default_value=.39 if not hand else .31
    i['Subsurface Radius'].default_value=(1,.42,.22)
    i['Subsurface Scale'].default_value=.00145 if atlas=='african' else .00235
    i['Specular IOR Level'].default_value=.38
    a.put(a.math('ADD',.25,a.math('MULTIPLY',a.noise(pos,285,3),.46)),i['Roughness'])
    normal=a.bump(tex.outputs['Color'],.00113,.53)
    normal=a.bump(a.attr('Relief'),.001,.73,normal)
    normal=a.bump(a.math('SUBTRACT',1,folds),.00054,.68,normal)
    normal=a.bump(fine,.00015,.51,normal)
    a.bump(pores.outputs['Distance'],.000083,.42,normal)
    enamel=Finish('Oxblood enamel' if hand else 'Polished keratin',
                  (.354,.004,.010) if hand else (.29,.014,.019) if sex=='female' else
                  (.49,.245,.17) if atlas!='african' else (.148,.058,.036),.22,.51)
    enamel.p.inputs['Coat Roughness'].default_value=.13
    lips=Finish('Vermilion',(.289,.018,.024) if sex=='female' else (.342,.085,.062),.325,.24)
    l=lips.p.inputs
    lip_tone=(.197,.008,.017,1) if sex=='female' and atlas=='african' else (
              (.301,.011,.017,1) if sex=='female' else (.367,.124,.081,1))
    if sex=='male' and atlas=='african':lip_tone=(.132,.031,.028,1)
    grain=lips.noise(lips.attr('Neutral'),675,2)
    # Feather the vermilion border into the complexion. Use the underlying
    # skin atlas on the outer rim, with less pigment on unmade-up lips.
    natural=lips.node('TexImage')
    natural.image=tex.image
    pigment=lips.math('MULTIPLY',lips.attr('Pomade'),.97 if sex=='female' else .33)
    if sex=='female':
        pigment=lips.math('MAXIMUM',pigment,.67)
    shade=lips.mix(natural.outputs[0],lip_tone,pigment)
    lips.put(lips.mix(shade,grain,.32,'MULTIPLY'),l['Base Color'])
    l['Coat Weight'].default_value=.19 if sex=='female' else .064
    lips.bump(grain,.00022,.55)
    l['Coat Roughness'].default_value=.231
    l['Subsurface Weight'].default_value=.11
    l['Subsurface Scale'].default_value=.00082
    for slot in body.material_slots:
        name=slot.name.lower()
        if 'nail' in name or 'lacquer' in name:slot.material=enamel.m
        elif 'lip' in name or 'carmine' in name:slot.material=lips.m
        elif any(t in name for t in ('.body','.ear','skin','porcelain')):slot.material=a.m
    return a.m

def anatomy(body,rig,i,*,insert=False):
    v=fitted(body)
    x,y,z=v.T
    colour=np.ones_like(v)
    relief=np.full(len(v),.5)
    sculpt=np.zeros_like(v)
    field(body,'Neutral',v)
    # Use the actual nail islands to orient the dorsal detail on each digit.
    nail_faces=[f.vertices[:3] for f in body.data.polygons if f.material_index==3]
    triangles=v[np.asarray(nail_faces,dtype=int).reshape(-1,3)]
    centres=triangles.mean(axis=1)
    lines=np.zeros_like(v)
    best=np.ones(len(v))
    # Tendons fan from the wrist. Each knuckle has two flexion creases.
    for side in ('Right','Left'):
        def joint(name):return np.array(rig.data.bones[P+side+'Hand'+name].head_local)
        wrist=joint('')
        ids=np.where(np.linalg.norm(v-wrist,axis=1)<.235)[0]
        if not len(ids):continue
        pts=v[ids]
        for n,finger in enumerate(('Index','Middle','Ring','Pinky','Thumb')):
            a,b,c=[joint(finger+str(k)) for k in (1,2,3)]
            d=a-wrist
            tangent=d/np.linalg.norm(d)
            group=triangles[np.linalg.norm(centres-c,axis=1)<.021]
            axis=np.cross(group[:,1]-group[:,0],group[:,2]-group[:,0]).sum(0)
            if np.linalg.norm(axis)<1e-10:
                axis=(.74 if side=="Left" else -.74,-.43,.43)  # gloves cover the nails
            across=np.cross(tangent,axis)
            across/=np.linalg.norm(across)
            back=np.cross(across,tangent)
            back/=np.linalg.norm(back)
            t=np.clip(((pts-wrist)@tangent)/np.linalg.norm(d),0,1)
            q=pts-wrist-t[:,None]*d
            lat=q@across+.00145*np.sin(7*t+n)
            band=np.exp(-(lat/.0032)**2)*np.maximum(0,np.sin(t*pi))**.53
            h=np.clip((q@back+.002)/.008,0,1)
            colour[ids]-=(band*h)[:,None]*[.118,.075,.033]
            sculpt[ids]+=((.0024*band*h)[:,None]*back)
            relief[ids]+=.27*band*h
            for j,p in enumerate((a,b,c)):
                r=np.linalg.norm(pts-p,axis=1)
                w=np.exp(-(r/(.016 if j==0 else .011))**2)
                bone=b-a if j==0 else c-a if j==1 else c-b
                direction=bone/np.linalg.norm(bone)
                # Local coordinates around each dorsal joint. A shader can
                # resolve creases much narrower than the base topology here.
                choose=(r<best[ids]) & (r<.025)
                selected=ids[choose]
                best[selected]=r[choose]
                part=pts[choose]-p
                along=part@direction
                lateral=part@across
                lines[selected,0]=along+.0018+(18+8*np.sin(n*5+j))*lateral**2
                lines[selected,0]+=.00055*np.sin(334*lateral+n+3*j)
                lines[selected,1]=lateral
                lines[selected,2]=np.clip((part@back+.0025)/.006,0,1)*np.exp(-(r[choose]/.010)**2)
                if j==0:lines[selected,2]*=.46
                u=(pts-p)@tangent
                bands=np.exp(-((u+.0048)/.0021)**2)+np.exp(-((u-.0027)/.0015)**2)
                colour[ids]-=w[:,None]*[.028,.211,.178]
                sculpt[ids]+=(w*(.0028-.0013*bands)*h)[:,None]*back
                relief[ids]-=w*bands*.35
    field(body,'Flexion',lines)
    if not insert:
        # MPFB's low-poly eye helper, before the ARMATURE and MASK modifiers.
        profile=v[14619:14667]
        half=(profile.max(0)-profile.min(0))/2
        cx,cy,cz=(profile.max(0)+profile.min(0))/2
        cy-=half[1]*.080
        scale=(half[0]+half[2])/.029
        lip=v[474]
        u=np.abs(x)/scale
        h=(z-cz)/scale
        d=(y-cy)/scale
        def spot(r,t,w,b):
            return np.exp(-((u-r)/w)**2-((h-t)/b)**2)*np.clip((.041-d)/.024,0,1)
        nose=spot(.009,-.032,.016,.018)
        malar=spot(.044,-.024,.029,.024)
        trough=spot(.033,-.009,.018,.006)
        socket=spot(.032,.006,.019,.009)
        ear=(u>.060)*np.exp(-((d-.083)/.036)**2-((h+.018)/.044)**2)
        whiskers=spot(.024,-.082,.033,.034)
        colour-=(nose+.78*malar+1.13*ear)[:,None]*[.003,.207,.142]
        colour-=(socket+.75*trough)[:,None]*[.36,.45,.35]
        if i%2==0:
            colour-=whiskers[:,None]*[.23,.213,.146]
        # Crease at the nose, orbital rim, crow's feet and labial folds.
        hollow=np.exp(-((u-.017-.48*(-h-.036))/.0038)**2)*spot(.028,-.054,.019,.024)
        bags=np.exp(-((h+.012-9*(u-.031)**2)/.0022)**2)*trough
        lines=hollow+bags
        for step in range(3):
            lines+=np.exp(-((h-.034-.007*step+.006*np.sin(x*32+step*.18))/.0019)**2)*spot(0,.046,.049,.022)
            lines+=np.exp(-((h+.002+(u-.045)*(.29*step-.24))/.0014)**2)*spot(.054,-.003,.011,.011)
        relief-=.3*lines
        colour-=lines[:,None]*[.119,.133,.129]
        # A subtly different cheek plane, chin length and brow line per casting.
        m=sin(i*3.47)
        sculpt[:,1]+=.0022*lines-.0035*malar+.00125*trough-.0031*m*nose
        sculpt[:,0]+=np.sign(x)*(.004*m*malar-.0031*whiskers)+.0012*m*nose
        sculpt[:,2]+=.0024*np.sin(i+x*62)*spot(.026,.021,.031,.010)
        sculpt[:,2]+=.0024*m*spot(0,-.102,.031,.018)
        corner=(.0067+.00155*np.sign(x)*m)*spot(.027,-.071,.008,.014)
        # At rest the lips meet over the outer incisors. Put the additional
        # lift on the vowel rather than baking a grimace into the neutral skin.
        if body.data.shape_keys and 'House vowel' in body.data.shape_keys.key_blocks:
            key=body.data.shape_keys.key_blocks['House vowel']
            opened=coords(key.data)
            opened[:,2]+=corner*.85
            key.data.foreach_set('co',opened.ravel())
        sculpt[:,2]+=.24*corner
        sculpt[:,2]+=.22*(z-cz)*spot(.031,0,.018,.008)

        # The MPFB lip material extends onto the chin. Keep lipstick inside
        # the visible lip, not the entire material group.
        edge=(z-lip[2])/scale
        paint=np.clip((.010-abs(edge))/.003,0,1)*np.clip((.027-u)/.005,0,1)
        field(body,'Pomade',np.tile(paint[:,None],(1,3)))
        origin=(cx,cy,cz,scale,lip)
    else:origin=None
    field(body,'Perfusion',colour.clip(.23,1.20))
    field(body,'Relief',np.tile(relief[:,None],(1,3)))
    assert np.isfinite(sculpt).all()
    shape(body,'Portrait details',sculpt)
    return origin


def eyes(rig,landmarks,number,hero):
    """Limbus, radial iris fibres, pupil and a second specular lobe over the cornea."""
    x,y,z,s,lip=landmarks
    n,m=(136,76) if hero else (48,32)
    sclera=Finish('Wet sclera',(.76,.671,.548),.24,.7)
    sclera.put(sclera.attr('Iris fibres'),sclera.p.inputs['Base Color'])
    sclera.p.inputs['Coat Roughness'].default_value=.082
    sclera.p.inputs['Coat IOR'].default_value=1.38
    sclera.p.inputs['Specular IOR Level'].default_value=.28
    sclera.p.inputs['Subsurface Weight'].default_value=.089
    sclera.p.inputs['Subsurface Scale'].default_value=.00037
    a,b=np.meshgrid(np.arange(n)*(2*pi/n),np.linspace(.00001,np.pi-.00001,m+1)**1.27/(pi**.27))
    faces=[(j*n+h,j*n+(h+1)%n,(j+1)*n+(h+1)%n,(j+1)*n+h) for j in range(m) for h in range(n)]
    a,b=a.ravel(),b.ravel()
    radius=.0144*s
    r=np.sin(b)*radius
    iris=r/(.00575*s)
    intensity=.74+.19*np.sin(61*a+2*iris)+.23*np.sin(36*a-iris)*np.cos(27*a)
    tint={45:(.087,.126,.16),8:(.15,.066,.026),44:(.089,.145,.202),
          43:(.15,.084,.049)}.get(number,(.069,.026,.011))
    radial=intensity[:,None]*tint
    radial*=np.clip(1-(iris[:,None]-.82)*3.9,.23,1)
    radial[iris<.47]=(.003,.0017,.001)
    white=np.array([.57,.478,.432])*np.clip((1.18-.38*iris)[:,None],.19,.82)
    c=np.where((iris[:,None]<1)&(b[:,None]<1),radial,white)
    for side in (-1,1):
        arc=radius*np.cos(b)+.00095*s*np.maximum(1-iris**2,0)
        pts=np.stack((side*x+r*np.cos(a)-side*.032*arc,y-arc,z+r*np.sin(a)-.024*arc),axis=1)
        o=g.mesh('Cornea',(0,0,0),sclera.m,pts,[(a,d,c,b) for a,b,c,d in faces],smooth=True)
        field(o,'Iris fibres',c)
        anchor(o,rig)

@lru_cache(None)
def asset(path):
    v=[]
    faces=[]
    for line in (PACK/path).read_text().splitlines():
        if line.startswith('v '):
            v.append([float(x) for x in line.split()[1:4]])
        if line.startswith('f '):
            faces.append(tuple(int(x.split('/')[0])-1 for x in line.split()[1:]))
    return np.array(v),faces

def mouth(rig,body,landmarks,jaw,num):
    # Fit both MPFB incisor rows to the neutral lip line. Follow the
    # actual lower lip displacement of the vowel key, including retraction.
    cx,cy,cz,s,lip=landmarks
    x0,y0,z0=lip
    enamel=Finish('Enamel',(.694,.602,.458),.31,.14)
    enamel.p.inputs['Subsurface Weight'].default_value=.18
    enamel.p.inputs['Subsurface Scale'].default_value=.00083
    enamel.p.inputs['Emission Color'].default_value=(.9,.725,.56,1)
    enamel.p.inputs['Emission Strength'].default_value=.049
    inside=Finish('Mucosa',(.275,.047,.042),.37,.14)
    inside.p.inputs['Emission Color'].default_value=(.35,.047,.036,1)
    inside.p.inputs['Emission Strength'].default_value=.095
    base=body.data.shape_keys.reference_key
    # A corrective on the same vowel. Open the sides of the arch, ease
    # the centre out of the sharp V and lift the upper lip over the teeth.
    co=coords(jaw.data)
    neutral=fitted(body)
    x,y,z=((neutral-lip)/s).T
    gate=np.exp(-((y-.004)/.019)**2-((z+.0008)/.011)**2)
    drop=np.clip((coords(base.data)[:,2]-co[:,2])/.020,0,1)
    sides=np.exp(-((abs(x)-.013)/.008)**2)
    co[:,2]+=s*gate*((.0032+.002*sides)*(1-drop)-.0072*sides*drop)
    co[:,0]+=s*gate*np.sign(x)*sides*.0038
    # The nearest Euclidean lip at the centre of a closed mouth can be
    # on the opposite side. Measure along MPFB's edge rings instead.
    graph={}
    for face in body.data.polygons:
        if face.material_index!=2:continue
        for a,b in face.edge_keys:
            graph.setdefault(a,set()).add(b)
            graph.setdefault(b,set()).add(a)
    def steps(seed):
        q=[seed]
        dist={seed:0}
        for i in q:
            for j in graph[i]:
                if j not in dist:
                    dist[j]=dist[i]+1
                    q.append(j)
        return dist
    lower,upper=steps(523),steps(520)
    baseco=coords(base.data)
    delta=co[493]-baseco[493]
    for i in graph:
        weight=np.clip((upper[i]-lower[i])/8.,-1,1)
        w=abs(weight)*np.clip((.025-abs(x[i]))/.009,0,1)
        if weight>0:
            goal=delta*(.97-.095*(x[i]/.018)**2)
            goal[1]-=.0016
            goal[2]-=.0014
        else:
            goal=np.array([0,0,.00215])
        goal[0]=.003*np.tanh(x[i]/.010)
        co[i]+=w*(baseco[i]+goal-co[i])
    jaw.data.foreach_set('co',co.ravel())
    displacement=np.array(jaw.data[493].co-base.data[493].co)
    def add(name,v,f,mat,load=0):
        o=anchor(g.mesh(name,(0,0,0),mat,v,f,smooth=True),rig)
        if load:
            o.shape_key_add(name='Basis')
            target=shape(o,'Mandible',load*displacement)
            driver=target.driver_add('value').driver
            driver.type='AVERAGE'
            var=driver.variables.new()
            var.type='SINGLE_PROP'
            binding=var.targets[0]
            binding.id_type='KEY'
            binding.id=body.data.shape_keys
            binding.data_path=jaw.path_from_id('value')
        o.modifiers.new('Polished edges','SUBSURF').render_levels=1
        return o
    v,f=asset('teeth/teeth_base/teeth_base.obj')
    for a,b,z,front,load in [(2860,3868,6.209,1.319,0),(1852,2860,6.232,1.298,.874)]:
        x,h,d=v[a:b].T
        vs=np.stack([.123*x,.0063+(front-d)*.122+(.0007 if load else 0),
                        .103*(h-z)+(-.002 if load else -.0040)],1)
        vs[:,2]+=.00048*np.sin(141*vs[:,0]+num)
        faces=[tuple(i-a for i in p) for p in f if min(p)>=a and max(p)<b]
        add('Lower' if load else 'Upper',vs*s+lip,faces,enamel.m,load)
    v,f=asset('tongue/tongue01/tongue01.obj')
    x,h,d=v.T
    vs=np.stack([.087*x,.013+(1.394-d)*.094,(h-6.586)*.049-.008],1)
    add('Tongue',vs*s+lip,f,inside.m,.62)

