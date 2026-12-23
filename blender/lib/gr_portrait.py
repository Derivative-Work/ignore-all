"""Opt-in finishing pass on the living club rigs. No library data is saved.
Call on the local instance collections, once before the first pose.
"""
from math import pi,sin
import bpy
import numpy as np
from mathutils import Vector as V
import gr_kit as g
import glass_room as room
from gr_complexion import Finish,anatomy,complexion,eyes,mouth,anchor,coords
from gr_coiffure import strands,groom,fuzz,fibre,lashes

def textile(m,kind='worsted'):
    if 'portrait' in m:return
    m['portrait']=kind
    a=Finish('',mat=m)
    if not a.p:return
    bs=a.p.inputs
    wool=kind=='worsted'
    bs['Sheen Weight'].default_value=.146 if wool else .334
    bs['Sheen Roughness'].default_value=.58 if wool else .42
    bs['Specular IOR Level'].default_value=.27 if wool else .44
    bs['Roughness'].default_value=.62 if wool else .43
    xyz=a.node('TexCoord').outputs['Generated']
    n=a.noise(xyz,516 if wool else 260,2)
    threads=[]
    for d in ((.56,.07,1.1),(-.71,.48,.95)):
        v=a.node('VectorMath')
        v.operation='DOT_PRODUCT'
        a.put(xyz,v.inputs[0])
        v.inputs[1].default_value=tuple(u*(9700 if wool else 4400) for u in d)
        threads.append(a.math('SINE',v.outputs[1],0))
    cross=a.math('MULTIPLY',*threads)
    b=a.bump(cross,.000032,.42)
    a.bump(n,.000215,.41,b)
    # The faint value changes in brushed wool should survive downsampling.
    if bs['Base Color'].is_linked:
        original=bs['Base Color'].links[0].from_socket
        weave=a.mix((.52,.48,.51,1),(1.50,1.58,1.58,1),n)
        dye=a.mix(original,weave,.74,'MULTIPLY')
        a.put(dye,bs['Base Color'])
    bs['Anisotropic'].default_value=.13 if wool else .29

def nap(o,rig,hero,seat,m):
    rng=np.random.default_rng(g.seed+seat)
    pts=coords(o.data.vertices).reshape((33,80,3))
    x,y,z=pts.transpose(2,0,1)
    v,u=np.meshgrid(np.linspace(0,1,33),np.linspace(0,2*pi,80),indexing='ij')
    # Bunch along the bias around a clasp instead of a repeated scallop.
    gather=.0052*np.cos(25*v+4*np.sin(3*u+seat)+2.3*np.sin(4*u-2*v))
    gather+=.007*np.sin(14*u-7*v+seat)*np.exp(-((u-.53)/.71)**2)
    y+=gather*np.cos(u)
    z+=gather+.006*np.sin(4*u+seat+5*v)
    o.data.vertices.foreach_set('co',pts.ravel())
    o.data.update()
    o.modifiers.new('Bias','SUBSURF').render_levels=2
    textile(o.active_material,'satin')
    if not hero:return
    # The evening wrap has a soft, brushed pile with a direction.
    count=90000 if m==45 else 37000
    col=rng.uniform(0,80,count)
    row=rng.uniform(0,32,count)
    ix,iy=col.astype(int),row.astype(int)
    u,v=(col-ix)[:,None],(row-iy)[:,None]
    left=pts[iy,ix]*(1-v)+pts[iy+1,ix]*v
    right=pts[iy,(ix+1)%80]*(1-v)+pts[iy+1,(ix+1)%80]*v
    root=(1-u)*left+u*right
    horiz=right-left
    down=pts[iy+1,ix]-pts[iy,ix]
    def unit(v):return v/np.maximum(.00001,np.linalg.norm(v,axis=1,keepdims=True))
    normal=unit(np.cross(horiz,down))
    centre=root-pts[0].mean(0)
    normal*=np.sign((normal*centre).sum(1,keepdims=True))
    length=rng.uniform(.003,.015,(count,1))*(1 if m==45 else .32)
    comb=unit(down)+rng.normal(0,.23,root.shape)
    path=np.stack([root+length*(comb*t+normal*(.014+.38*np.sin(pi*t)+.17*t)) for t in np.linspace(0,1,6)],axis=1)
    pile=strands('Brushed nap',path,np.linspace(.000092,.000014,6),o.active_material)
    pile.parent=rig
    pile.parent_type='BONE'
    pile.parent_bone=o.parent_bone
    pile.matrix_parent_inverse=o.matrix_parent_inverse.copy()
    pile.matrix_basis=o.matrix_basis.copy()

def neckwear(material, number):
    """Dye the woven tie in the original MPFB shirt atlas, preserving the stripes."""
    image_node=next(n for n in material.node_tree.nodes if n.type=='TEX_IMAGE')
    # Reuse one texture per colour across all seat instances.
    name='Evening tie '+str(number)
    if name not in bpy.data.images:
        tex=image_node.image.copy()
        tex.name=name
        w,h=tex.size
        px=np.empty(4*h*w,np.float32)
        tex.pixels.foreach_get(px)
        px=px.reshape((h,w,4))
        # Leave the unused upper-left margin completely blank.
        px[-h//50:,:w//8,:3]=.118
        tint={44:(1.48,.57,.44),36:(.74,.64,.60),8:(.84,.82,.81),
              18:(1.16,.72,.42),6:(.72,.91,1.10)}[number]
        tie=px[int(.815*h):int(.925*h),int(.35*w):int(.418*w),:3]
        chroma=np.clip(22*(tie[:,:,2]-tie[:,:,0])-.06,0,1)
        tie*=1+chroma[:,:,None]*(np.array(tint)-1)
        tex.pixels.foreach_set(px.ravel())
        tex.update()
    image_node.image=bpy.data.images[name]


def garments(c,rig,n,i,hero):
    for o in list(c.all_objects):
        if o.name.startswith(('Lapel stitch','Silk facing','Rolled selvedge')):
            # The underlying suit already has its own pressed lapels.
            o.hide_render=True
        if o.name.startswith('Gathered stole'):
            nap(o,rig,hero,i,n)
        if 'elegantsuit' in o.name and not o.hide_render:
            if n%2==0:neckwear(o.active_material,n)
            textile(o.active_material)
            if hero:
                o.modifiers['Pressed seams'].render_levels=2
                tex=bpy.data.textures.new('Waist tension','CLOUDS')
                tex.noise_scale=.052
                tex.noise_depth=1
                d=o.modifiers.new('Cloth give','DISPLACE')
                d.texture=tex
                d.texture_coords='LOCAL'
                d.strength=.0038
        if o.name.startswith('Linen points'):
            textile(o.active_material)
    if not n%2:return
    # Small pearl drops with a satin-gold bezel, registered to the lobes.
    face=next(o for o in c.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
    from gr_complexion import fitted
    pts=fitted(face)
    ear_ids=[p.vertices[0] for p in face.data.polygons if p.material_index==5]
    if not ear_ids:return
    pearl=Finish('Cultured pearl',(.83,.65,.52),.264,.63).m
    for side in (-1,1):
        lobe=pts[ear_ids]
        lobe=lobe[lobe[:,0]*side>.045]
        if not len(lobe):continue
        centre=lobe[lobe[:,2].argmin()]+np.array([0,-.004,.007])
        for r,z,mat in [(.006,.001,g.brass),(.005,.001,pearl),(.0065,-.010,pearl)]:
            o=g.ball('Drop',centre+[.002*side,-(.006 if mat==pearl else .002),z],(r,r,r),mat)
            anchor(o,rig)

def character(c,number,seat,jaw=None,hero=True,owner=False):
    old=g.current
    g.current=c
    rig=next(o for o in c.all_objects if o.type=='ARMATURE')
    body=next(o for o in c.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
    sex='female' if number%2 else 'male'
    atlas={31:'african',6:'african',45:'asian',36:'asian'}.get(number,'caucasian')
    age='middleage' if owner or number in (45,31,6,44) or seat%3==1 else 'young'
    if seat in (4,8,11,22):age='old'
    landmarks=anatomy(body,rig,number)
    complexion(body,rig,sex,atlas,age)
    for o in list(c.all_objects):
        if o.name.startswith(('Brilliantine','MPFB upper arch')) or any(
          s in o.name for s in ('low-poly','bob0','short0','long0','afro0','ponytail0','braid0')):
            o.hide_render=True
        if owner and 'short02' in o.name:
            o.hide_render=False
        if owner and o.name.startswith('Brilliantine'):
            # Preserve the owner's closely cropped silhouette and the original
            # 49,200 strand paths. Trade the metallic grey hairs for salt.
            shade={42500:(.032,.014,.009),4000:(.081,.035,.018),2700:(.218,.166,.115)}
            o.hide_render=False
            o.data.materials[0]=fibre('Side part',shade[len(o.data.curves)],.365)
        if 'eyelashes01' in o.name and hero:
            lashes(o,rig,number)
        if 'eyebrow' in o.name and hero:
            fuzz(o,rig,number)
    if hero:
        sub=next((m for m in body.modifiers if m.type=='SUBSURF'),None)
        if not sub:sub=body.modifiers.new('Fine skin','SUBSURF')
        sub.render_levels=2
    eyes(rig,landmarks,number,hero)
    if jaw:mouth(rig,body,landmarks,jaw,number)
    if not owner:
        groom(rig,landmarks,number,seat,hero)
        garments(c,rig,number,seat,hero)
    else:
        for o in c.all_objects:
            if o.name.startswith('Seated worsted'):
                textile(o.active_material)
    g.current=old

def arms(actor):
    anatomy(actor.skin,actor.rig,7,insert=True)
    complexion(actor.skin,actor.rig,'female','caucasian','middleage',True)
    actor.skin.modifiers['Smooth knuckles'].render_levels=3
    textile(actor.suit.active_material)
    for o in actor.cuffs:
        if o.name.startswith('Dinner sleeve'):
            o.modifiers.new('Round sleeve','SUBSURF').render_levels=2
            # The folds break across the inside of the elbow.
            o.modifiers.new('Sleeve pull','DISPLACE')
            pull=o.modifiers[-1]
            tex=bpy.data.textures.new('Soft drape','CLOUDS')
            tex.noise_scale=.038
            tex.noise_depth=0
            pull.texture=tex
            pull.strength=.0045
        if o.name.startswith('Silk covered button'):
            o.data.materials[0]=Finish('Black satin',(.006,.004,.006),.24,.42).m
        if 'Faille' in o.name or 'silk' in o.name.lower():
            textile(o.active_material,'satin')
            if o.name.startswith('Faille'):
                for vertex in o.data.vertices:
                    x,y,z=vertex.co
                    w=.0013*sin(102*x+135*y+440*z)*sin(pi*z/.05)
                    vertex.co+=V((w*x/.034,w*y/.034,.002*sin(92*x+35*y)))
                o.modifiers.new('Turned silk','SUBSURF').render_levels=2

def pool(scene):
    for o in scene.objects:
        if o.type!='LIGHT':continue
        if o.data.type=='AREA':
            o.data.energy*=.28 if o.location.y>0 else .25
        elif o.data.type=='POINT' and o.data.energy==4:
            o.data.energy=7.8
        else:o.data.energy*=.68
    room.light((.06,1.94,2.01),'ivory',17,.42,(1.16,1.34,1.63),42).data.spot_blend=.84
    for x in (-4.46,1.76,4.63):
        # A warm lamp bounce, a narrow rim and the soft key from the footlights.
        room.light((x,1.36,1.194),'key',6.4,.16)
        room.light((x-.84,.01,2.43),'key',93,.44,(x,1.12,1.48),72).data.spot_blend=.91
        room.light((x+.96,2.94,2.68),'ivory',144,.64,(x,.88,1.51))
        room.light((x-1.48,2.84,1.94),'ivory',21,.41,(x,1.06,1.57))
        room.light((x+.34,.17,3.44),'key',81,.21,(x,1.216,.735),41).data.spot_blend=.76

def build(take,kind):
    sc=take.scene
    sc.cycles.adaptive_threshold=.026
    if kind=='house':
        for p in take.people:
            num=take.house.dining.GUESTS[p.code][0]
            character(p.collection,num,p.number,p.vowel,p.number in range(16,22))
        character(bpy.data.collections["Owner reverse"],44,42,owner=True)
        pool(sc)
    elif kind=='5':
        character(bpy.data.collections['Owner reverse'],44,42,owner=True)
        room.light((-1.89,.76,2.53),'key',42,.65,(-.76,1.26,1.26))
        room.light((.48,.07,1.89),'ivory',36,.46,(-.76,1.26,1.26))
    elif kind=='15b':
        arms(take.players['15b'])
        take.key.data.energy*=.54
    bpy.context.view_layer.update()

def focus(take,label):
    c=take.scene.camera.data
    if label in ('14','51'):
        c.dof.aperture_fstop=1.74 if label=='14' else 3.9
        c.dof.focus_distance=2.2 if label=='14' else 1.60
    if label!="owner":
        take.scene.view_settings.view_transform='AgX'
        take.scene.view_settings.look='AgX - Medium High Contrast'
        take.scene.view_settings.exposure=-1.71 if label!="hand" else -1.44

