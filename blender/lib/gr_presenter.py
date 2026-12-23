"""The Glass Room's blocking double. All marks and IK targets are in set metres."""
from math import sin, cos, pi, tau, exp
import bmesh
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
import sr_kit as k
import gr_kit as g
from gr_band import Player
from gr_motion import Body, around, T, I, Z, smooth

X, Y = V((1,0,0)), V((0,1,0))
SIDES = ('Right','Left')
SOLE_LIFT = .00592
DIGITS = ('Index','Middle','Ring','Pinky')


def finish(name, color, rough, silk=0, coat=0):
    mat, p = k._principled(name)
    for channel, value in [('Base Color', (*color,1)), ('Roughness', rough),
                           ('Sheen Weight', silk), ('Coat Weight', coat)]:
        p.inputs[channel].default_value = value
    return mat


def complexion(insert):
    mat = finish('Warm porcelain', (.68,.354,.236), .46)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    p = nodes['Principled BSDF']
    p.inputs['Subsurface Weight'].default_value = .17
    p.inputs['Subsurface Scale'].default_value = .0021
    pores = nodes.new('ShaderNodeTexNoise')
    pores.inputs['Scale'].default_value = 1100
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = .00009
    bump.inputs['Strength'].default_value = .29
    links.new(pores.outputs['Fac'], bump.inputs['Height'])
    if insert:
        # The MPFB CC0 middle-age skin uses the figure's original UV set.
        # Retain the age and knuckle colour under the warm front light.
        atlas=k.ROOT/'assets/mpfb/assets_pack/skins/middleage_caucasian_female'
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(atlas/'middleage_lightskinned_female_diffuse.png'))
        tint=nodes.new('ShaderNodeMixRGB')
        tint.inputs[0].default_value=.82
        tint.inputs[1].default_value=(.66,.353,.225,1)
        links.new(tex.outputs['Color'],tint.inputs[2])
        links.new(tint.outputs[0],p.inputs['Base Color'])
        fine=nodes.new('ShaderNodeBump')
        fine.inputs['Distance'].default_value=.00083
        fine.inputs['Strength'].default_value=.48
        links.new(tex.outputs['Color'],fine.inputs['Height'])
        links.new(fine.outputs['Normal'],bump.inputs['Normal'])
        bump.inputs['Strength'].default_value=.54
    links.new(bump.outputs[0], p.inputs['Normal'])
    return mat


def bind(garment, rig, influences):
    garment.parent = rig
    groups = {}
    for v in garment.data.vertices:
        for bone,w in influences(v.co).items():
            if w <= 0:
                continue
            if bone not in groups:
                groups[bone] = garment.vertex_groups.new(name='mixamorig:'+bone)
            groups[bone].add([v.index],w,'REPLACE')
    garment.modifiers.new('Cut to the figure','ARMATURE').object = rig


def costume(rig, suit):
    ivory = g.finish('ivory',255,.57,0,(1,1,2),.055)
    g.weave(ivory,.00056,.000021)
    silk = finish('Satin facings',(.009,.006,.012),.28,.22)
    wool = finish('Evening broadcloth',(.011,.009,.016),.64,.13)
    # The two pieces share an atlas. Retain the fitted top and its sleeve weights.
    bm = bmesh.new()
    bm.from_mesh(suit.data)
    uv = bm.loops.layers.uv.active
    skirt = [p for p in bm.faces if p.calc_center_median().z < .93 and
             all(l[uv].uv.y>.444 and l[uv].uv.x<.80 for l in p.loops)]
    bmesh.ops.delete(bm,geom=skirt,context='FACES')
    bm.to_mesh(suit.data)
    bm.free()
    suit.data.materials.clear()
    suit.data.materials.append(ivory)
    suit.data.materials.append(silk)
    for p in suit.data.polygons:
        x,y,z = p.center
        if y < -.05 and abs(x)<.016+.19*max(0,z-1.00):
            p.material_index=1
    suit.modifiers.new('Pressed shoulders','SUBSURF').render_levels=2
    tree=BVHTree.FromPolygons([v.co for v in suit.data.vertices],
                              [p.vertices[:] for p in suit.data.polygons])
    for side, sign in zip(SIDES,(-1,1)):
        def facing(u,v):
            z=1.268-.295*v
            x=sign*(.053*(1-v)+.003 + (.027+.043*sin(pi*v)**.74)*(u-.13)*(1-v**5))
            hit=tree.ray_cast((x,-.3,z),Y,.31)[0]
            return x,(hit.y if hit else -.10)-.006-.004*sin(pi*u),z
        def chest(p):
            w=smooth((p.z-1.03)/.12)
            return {'Spine2':w,'Spine1':1-w}
        bind(g.surface('Shawl roll',silk,16,62,facing,thickness=.002),rig,chest)
        def cut(u,v):
            a=tau*u
            z=.071+.778*v
            flare=.014*exp(-((v-.12)/.18)**2)
            crease=.003*sin(29*v+3*a)+.005*sin(49*v-2*a)*exp(-((v-.45)/.13)**2)
            rx=.081+.021*v-.043*v**8+flare+crease
            ry=.084+.027*v-.023*v**8+flare+crease
            return (sign*(.167-.106*v)+rx*cos(a),-.023+ry*sin(a),z)
        def legs(p):
            w=smooth((p.z-.36)/.18)
            q=smooth((p.z-.75)/.12)
            return {side+'Leg':1-w,side+'UpLeg':w-q,'Hips':q}
        bind(g.surface('Double pleat',wool,48,52,cut,True,.0016),rig,legs)
    return ivory,silk


def frame(fingers,thumb):
    a=V(fingers).normalized()
    n=a.cross(V(thumb)).normalized()
    return Matrix((a,n.cross(a),n)).transposed().to_4x4()


class Presenter(Body):
    at=Player.at
    set=Player.set

    def __init__(self, mark, heading, insert=False):
        existing=set(bpy.context.scene.objects)
        with bpy.data.libraries.load(str(k.ROOT/'assets/figures/figures.blend')) as (_,data):
            data.collections=['fig_07_stand']
        coll=data.collections[0]
        bpy.context.scene.collection.children.link(coll)
        self.rig=rig=next(o for o in coll.all_objects if o.type=='ARMATURE')
        rig.animation_data_clear()
        self.bones={b.name.split(':')[-1]:b for b in rig.pose.bones}
        for b in self.bones.values():
            b.matrix_basis=I
        self.mark=V(mark)
        self.height=1.68
        scale=self.height/(1.526+.0169)
        rig.scale=(scale,)*3
        rig.location=self.mark+Z*.0169*scale
        rig.rotation_euler=(0,0,heading)
        for o in coll.all_objects:
            if 'female_elegantsuit' in o.name:
                self.suit=o
            if 'bob01' in o.name:
                # Keep the bob's alpha mask. Sweep the perimeter in shallow waves.
                mat=o.active_material
                p=next((p for p in mat.node_tree.nodes if p.type=='BSDF_PRINCIPLED'),None)
                if p:
                    socket=p.inputs['Base Color']
                    for link in list(socket.links):
                        mat.node_tree.links.remove(link)
                    socket.default_value=(.152,.031,.013,1)
                for v in o.data.vertices:
                    if v.co.y < -.095 and v.co.z < 1.469:
                        v.co.z += .038*smooth((-.095-v.co.y)/.048)*smooth((1.469-v.co.z)/.07)
                        v.co.x -= .034*smooth((-.095-v.co.y)/.035)*smooth((1.469-v.co.z)/.09)
                    v.co.x+=.003*sin(95*v.co.z+v.co.y*12)
                    v.co.y+=.004*sin(94*v.co.z+v.co.x*18)
            if o.type=='MESH' and any('fingernails' in s.name for s in o.material_slots):
                self.skin=o
                bm=bmesh.new()
                bm.from_mesh(o.data)
                bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<.81 and abs(v.co.x)<.27],context='VERTS')
                bm.to_mesh(o.data)
                bm.free()
                skin=complexion(insert)
                enamel=finish('Garnet lacquer',(.38,.009,.023),.235,coat=.48)
                lips=finish('Carmine',(.34,.016,.024),.38,coat=.1)
                for slot in o.material_slots:
                    slot.material=enamel if 'nails' in slot.name else lips if 'lips' in slot.name else skin
                mod=o.modifiers.new('Smooth knuckles','SUBSURF')
                mod.render_levels=2
                mod.levels=1
        ivory,silk=costume(rig,self.suit)
        bpy.context.view_layer.update()
        self.origin={n:rig.matrix_world@b.matrix for n,b in self.bones.items()}
        self.base={n:b.matrix_basis.copy() for n,b in self.bones.items()}
        self.moved={}
        self.metrics={}
        self.prepare_body()
        self.cuffs={}
        self.roots={}
        # Black turnback inside a lined, shaped sleeve. Rigid buttons ride the sleeve.
        for side in SIDES:
            root=k.empty('Turnback '+side)
            self.roots[side]=root
            def piece(name,m,rows):
                o=g.lathe(name,(0,0,0),rows,m,80)
                o.parent=root
                self.cuffs[o]=side
            piece('Faille cuff',silk,[(.026,-.008),(.031,-.008),(.033,-.006),
                  (.036,.008),(.036,.010),(.038,.012),(.041,.051),(.030,.051),(.026,-.008)])
            piece('Dinner sleeve',ivory,[(.035,.012),(.041,.012),(.042,.016),
                  (.043,.052),(.043,.083),(.041,.114),(.035,.152),(.030,.152),(.035,.012)])
            for j in range(3):
                o=g.ball('Silk covered button',(.042+j*.0005,0,.029+j*.016),(.005,.006,.006),silk)
                o.parent=root
                self.cuffs[o]=side
        self.parts=set(bpy.context.scene.objects)-existing
        self.cuts=[]
        for obj in (self.skin,self.suit):
            cut=obj.vertex_groups.new(name='Insert arm')
            cut.add([v.index for v in obj.data.vertices if v.co.x<-.144 and v.co.z>.80 and (v.co.x<-.205 or v.co.z>1.036)],1,'REPLACE')
            mod=obj.modifiers.new('Hand insert','MASK')
            mod.vertex_group=cut.name
            self.cuts.append(mod)
        self.show(True)

    def show(self, visible, insert=False, shadow=False):
        for mod in self.cuts:
            mod.show_viewport=mod.show_render=insert
        for obj in self.parts:
            if obj.type!='MESH':
                continue
            hand=obj in (self.skin,self.suit) or self.cuffs.get(obj)=='Right'
            obj.hide_render=not (visible or shadow) or (insert and not hand)
            obj.visible_camera=not shadow
            obj.visible_glossy=not shadow

    def finger(self,side,digit,phalanx=3):
        n=side+'Hand'+digit+str(phalanx)
        return self.moved[n] @ (self.origin[n] @ (Y*self.bones[n].length))

    def pose_hand(self,side,goal,direction,thumb,curl=.14,spread=.05,point=False,offset=None):
        wrist=side+'Hand'
        a=self.at(wrist)
        f=self.at(wrist+'Middle1')-a
        across=self.at(wrist+'Index1')-self.at(wrist+'Pinky1')
        orient=frame(direction,thumb) @ frame(f,across).inverted()
        grip=T(V(goal))@orient@T(-a)
        left=side=='Left'
        # In the figure rest pose the proximal phalanges fan outward already.
        palm=f.cross(across).normalized()*(1 if left else -1)
        for j,digit in enumerate((*DIGITS,'Thumb')):
            parent=grip
            flex=(curl if j!=4 else curl*.48)
            if point and j<4:
                flex=.012 if j==0 else 1.06
            for n in range(1,4):
                bone=wrist+digit+str(n)
                start=self.at(bone)
                axis=self.origin[bone].to_3x3()@Y
                # Neutralise splay before adding each finger's lead and follow.
                ang=flex*(.72,1.05,.7)[n-1]*(1+.095*j)
                turn=around(start,axis.cross(palm),ang)
                if n==1 and j<4:
                    turn=around(start,f.cross(across),(.17-spread)*(j-1.48))@turn
                self.set(bone,parent@turn,parent)
                parent=parent@turn
        if offset is not None:
            delta=V(offset)-self.finger(side,'Index')
            grip=T(delta)@grip
            for digit in (*DIGITS,'Thumb'):
                for i in range(1,4):
                    key=wrist+digit+str(i)
                    self.moved[key]=T(delta)@self.moved[key]
        self.reach(side,grip,.067,.15,.42,.035,-Z-.14*self.forward)
        q=self.moved[side+'ForeArm']@self.at(side+'ForeArm')
        self.roots[side].matrix_world=T(grip@a)@(q-grip@a).to_track_quat('Z','Y').to_matrix().to_4x4()

    def points(self):
        points={'head':self.nod@(self.at('Head')+Z*.091+self.forward*.051)}
        for s in SIDES:
            foot=self.moved[s+'Foot']@self.at(s+'Foot')
            foot.z=self.mark.z+self.foot_motion[s].translation.z-SOLE_LIFT
            points[s.lower()+'_foot']=foot
            points[s.lower()+'_hand']=self.moved[s+'Hand']@self.at(s+'Hand').lerp(self.at(s+'HandMiddle1'),.67)
            points[s.lower()+'_index']=self.finger(s,'Index')
        return points

