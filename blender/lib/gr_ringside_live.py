"""Local deformation cage for the seated coat baked into the club library."""
from math import sin, pi
import bpy
from mathutils import Vector as V, Matrix
from gr_motion import smooth, T

class Listener:
    def __init__(self,signal,music):
        owner=bpy.data.collections['Owner reverse']
        self.rig=next(o for o in owner.all_objects if o.type=='ARMATURE')
        self.neck=self.rig.pose.bones['mixamorig:Neck']
        self.rest=self.neck.matrix.copy()
        self.world=self.rig.matrix_world.copy()
        data=bpy.data.lattices.new('Worsted and topstitching')
        data.points_u,data.points_v,data.points_w=5,9,13
        cage=bpy.data.objects.new('Rib cage',data)
        owner.objects.link(cage)
        cage.location=(0,-.14,.93)
        half=data.points[-1].co
        cage.scale=(.50/half.x,.56/half.y,.48/half.z)
        self.points=[]
        for o in list(owner.all_objects):
            if o.type in ('MESH','CURVE') and not o.parent and not o.hide_render:
                o.modifiers.new('Breath','LATTICE').object=cage
        bpy.context.view_layer.update()
        for p in data.points:
            x,y,z=cage.matrix_world@p.co
            # The sleeve dies away to a fixed wrist. Keep the hips seated.
            w=smooth((z-.66)/.44)*smooth((y+.38)/.28)
            self.points.append((p,p.co.copy(),w,x,y,cage.scale.copy()))
        self.music=music
        self.live=signal.live
        tree=self.live.node_tree
        self.gain=tree.nodes['Principled BSDF'].inputs['Emission Strength']
        # Small horizontal deflection at picture height. Leave the prompt pinned.
        uv=tree.nodes.new('ShaderNodeTexCoord').outputs['UV']
        tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        split=tree.nodes.new('ShaderNodeSeparateXYZ')
        tree.links.new(uv,split.inputs[0])
        mask=tree.nodes.new('ShaderNodeMapRange')
        mask.inputs[1].default_value=.24
        mask.inputs[2].default_value=.47
        tree.links.new(split.outputs['Y'],mask.inputs[0])
        vec=tree.nodes.new('ShaderNodeVectorMath')
        vec.operation='SCALE'
        tree.links.new(mask.outputs[0],vec.inputs['Scale'])
        self.offset=vec.inputs[0]
        mix=tree.nodes.new('ShaderNodeVectorMath')
        mix.operation='ADD'
        tree.links.new(uv,mix.inputs[0])
        tree.links.new(vec.outputs[0],mix.inputs[1])
        tree.links.new(mix.outputs[0],tex.inputs[0])

    def pose(self,f,edit,rig,led):
        breath=sin(f*.078-.63)
        shift=smooth((f-9)/35)-.83*smooth((f-62)/40)
        glance=smooth((f-17)/27)-smooth((f-83)/31)
        move=V((.019*shift+.004*sin(.052*f),-.026*shift-.005*breath,.006*breath-.003*shift))
        for p,base,w,x,y,scale in self.points:
            d=move+V((.022*x*breath,.039*y*breath+.043*x*shift,-.023*x*shift))
            p.co_deform=base+V(tuple(w*d[i]/scale[i] for i in range(3)))
        self.points[0][0].id_data.update_tag()
        m=self.world@self.rest
        self.neck.matrix=self.world.inverted()@T(m.translation+move)@Matrix.Rotation(
            -.104*glance+.019*sin(.099*f),4,'Z')@Matrix.Rotation(.041*shift+.013*breath,4,'X')@T(-m.translation)@m
        # The probe listens through the line. Use the band envelope for a
        # low, smoothed standby current under the voice, with no iris lift.
        env=self.music['env']['lead']
        level=sum((7-abs(j))*env[edit+j] for j in range(-6,7))/49
        rig['led']=min(1.,led+.19*level+.028*(1+sin(f*.18)))
        rig.update_tag()
        self.offset.default_value=(.007*sin(f*.085)+.005*shift,.0025*breath,0)
        self.gain.default_value=3.30+.12*sin(f*.135)+.11*level
        self.live.update_tag()
