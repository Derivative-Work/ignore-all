"""Physical insert props and the three converging pools of light."""
import json
from math import sin,cos,tau,pi,atan2,asin
import bpy
from mathutils import Vector as V, Matrix
import sr_kit as k
import gr_kit as g
import glass_room as club
from gr_motion import Z, T, smooth

PIN=V((.84,2.921,1.699))
CHAIN=.263
CONTACT=31
TOGETHER=55


def aim(rig, target):
    # Iris centre is 10 mm above the shell's equator in body coordinates.
    p=V(target)-rig.location
    rig.rotation_euler=(asin(.010/p.length)-atan2(p.z,p.xy.length),0,atan2(p.x,-p.y))


def tent():
    card=json.loads((k.ROOT/'config/signs.json').read_text())['reserved_card']
    font=bpy.data.fonts.load(str(k.ROOT/'remotion/public/fonts'/card['font']))
    paper=g.pressed_linen()
    root=k.empty('Reservation')
    alpha=.36
    height=.136
    for s in (-1,1):
        panel=g.box('Bristol board',(0,s*height*sin(alpha)/2,height*cos(alpha)/2),
                    (.314,.0017,height),paper,.00068)
        panel.parent=root
        panel.rotation_euler=(alpha,0,pi if s>0 else 0)
        typeface=bpy.data.curves.new('Ink','FONT')
        typeface.body=card['text']
        typeface.font=font
        typeface.align_x=typeface.align_y='CENTER'
        typeface.materials.append(g.dark)
        face=k.link(bpy.data.objects.new('Seat card',typeface))
        face.parent=panel
        face.location=(0,-.001,0)
        face.rotation_euler.x=pi/2
        bpy.context.view_layer.update()
        face.scale=(.273/face.dimensions.x,)*3
    return root


class Watch:
    """Open face watch. Chain and bow rotate on the actual suspension point."""
    def __init__(self):
        self.root=k.empty('Pendulum')
        self.case=k.empty('Watch', (0,0,-CHAIN),self.root)
        originals=set(bpy.context.scene.objects)
        dark=g.material('ink',.44,.21)
        gold=g.finish('gold',124,.215,.85)
        def bead(r,z,b,m=gold):
            return g.ring((0,0,z),r,b,m)
        g.lathe('Hinged case',(0,0,0),[(0,-.009),(.029,-.009),(.035,-.007),(.038,-.004),
                (.038,.003),(.036,.007),(.034,.008),(.031,.006),(.031,.004),(0,.004)],gold,144)
        bead(.0379,-.001,.00045,dark)
        bead(.0358,.006,.00089)
        bead(.0311,.0062,.00076)
        g.roundel('Porcelain',(0,0,.0043),.031,.0018,g.material('ivory',rough=.25))
        for r in (.025,.027,.010):
            bead(r,.00522,.00014,dark)
        for i in range(60):
            a=i*tau/60
            g.box('Hour baton',(.028*sin(a),.028*cos(a),.00543),
                  (.0014 if i%5==0 else .00039,.0043 if i%5==0 else .0016,.00032),
                  dark,.00009,-a)
        for i in range(108):
            a=i*tau/108
            g.ball('Milled bezel',(.033*cos(a),.033*sin(a),.0075),(.00072,)*3,gold)
        for length,angle in ((.019,.98),(.026,-1.16)):
            g.solid('Blued steel',(0,0,.0059),[(0,-.006),(.0014,-.002),(.00085,.004),
                    (.0015,length*.67),(0,length),(-.0015,length*.67),(-.00085,.004),
                    (-.0014,-.002)],.0004,dark,.0001).rotation_euler.z=angle
        g.roundel('Pivot',(0,0,.0068),.00165,.0016,gold,.0003)
        crystal=g.ball('Crystal',(0,0,.0059),(.031,.031,.003),g.glass)
        crystal.visible_shadow=False
        g.rod((0,.036,0),(0,.043,0),.003,gold)
        g.rod((0,.04,0),(0,.044,0),.0056,gold)
        for i in range(26):
            x,z=.0055*cos(i*tau/26),.0055*sin(i*tau/26)
            g.rod((x,.0403,z),(x,.0437,z),.00042,gold)
        g.ring((0,.046,0),.008,.0013,gold)
        for obj in set(bpy.context.scene.objects)-originals:
            obj.parent=self.case
        self.case.rotation_euler.x=pi/2
        for i in range(33):
            o=g.ring((0,0,-(i+.5)*(CHAIN-.054)/33),.00246,.00068,gold)
            o.rotation_euler=(pi/2,0,i*pi/2+.42)
            o.scale.y=1.92
            o.parent=self.root
        self.root.location=PIN

    def pose(self,phase):
        angle=.543*cos(pi*phase)
        self.root.rotation_euler.y=-angle
        self.case.rotation_euler=(pi/2,.11*sin(pi*phase),-.25*angle)
        return PIN+V((CHAIN*sin(angle),0,-CHAIN*cos(angle)))


class Beams:
    def __init__(self):
        self.units=[]
        for i in (-1,0,1):
            light=club.light((0,0,4.9),'key',550,.069,(0,0,.45),24)
            light.visible_glossy=False
            # Low density, forward-scattering theatrical haze confined to
            # the cone. Keep the normalised total flux during convergence.
            mat=bpy.data.materials.new('Stage haze')
            mat.use_nodes=True
            n=mat.node_tree.nodes
            output=n['Material Output']
            mat.node_tree.links.remove(output.inputs['Surface'].links[0])
            mist=n.new('ShaderNodeVolumePrincipled')
            mist.inputs['Density'].default_value=.046
            mist.inputs['Color'].default_value=(1,.798,.59,1)
            mist.inputs['Emission Color'].default_value=(1,.684,.371,1)
            mat.node_tree.links.new(mist.outputs[0],output.inputs['Volume'])
            cone=g.lathe('Beam',(0,0,0),[(0,0),(.21,0),(.022,1),(0,1)],mat,80)
            self.units.append((i,light,cone,mist))

    def pose(self,f):
        m=smooth((f-CONTACT)/(TOGETHER-CONTACT))
        for i,light,cone,mist in self.units:
            source=V((-.25+2.42*i*(1-m),1.89,4.92))
            foot=V((-.25+1.84*i*(1-m),3.34,.449))
            light.location=source
            light.rotation_euler=(source-foot).to_track_quat('Z','Y').to_euler()
            light.data.energy=740*(1-m*.7) if i else 740
            # Coincident boundaries make Cycles choose the empty outer volume.
            cone.hide_render=bool(i and f>=TOGETHER)
            cone.location=foot
            cone.rotation_euler=light.rotation_euler
            cone.scale=((source-foot).length,)*3
            mist.inputs['Emission Strength'].default_value=.179*(1-m if i else 1)
            mist.inputs['Density'].default_value=.046*(1-m if i else 1)

