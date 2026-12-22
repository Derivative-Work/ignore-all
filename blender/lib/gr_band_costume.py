"""Local stage doubles. Keep the fitted MPFB meshes, cut them for movement.

The wardrobe and extra hair live in the v2 collections only. The two coat
keys follow the pelvis with different delays. All measurements in metres.
"""
from math import tau, sin, cos, exp, atan2
import bpy
from mathutils import Vector as V
from gr_motion import smooth, around
from gr_band import NAMES


def name(part):
    return NAMES[part]+" performance"


def duplicate(part):
    source = bpy.data.collections[NAMES[part]]
    group = bpy.data.collections.new(name(part))
    # The prop mesh is immutable. Each moving object needs its own transform.
    for prop in source.objects:
        local = prop.copy()
        if prop.name.startswith("Pinned bun"):
            local.data = prop.data.copy()
        group.objects.link(local)
    figure = bpy.data.collections.new(name(part)+" wardrobe")
    group.children.link(figure)
    copies = {}
    for obj in source.all_objects:
        if obj.name in source.objects:
            continue
        copy = obj.copy()
        if obj.data:
            copy.data = obj.data.copy()
        figure.objects.link(copy)
        copies[obj] = copy
    for obj, copy in copies.items():
        if obj.parent in copies:
            copy.parent = copies[obj.parent]
        for mod in copy.modifiers:
            if mod.type == "ARMATURE":
                mod.object = copies[mod.object]
    for instance in bpy.context.scene.objects:
        if instance.instance_collection == source:
            instance.instance_collection = group


def fabric(obj, rig):
    """Cut a fuller sleeve and trouser leg around the bind-pose skeleton."""
    groups = [g.name.split(":")[-1] for g in obj.vertex_groups]
    bones = {b.name.split(":")[-1]: b for b in rig.data.bones}
    scale = rig.scale.x
    hip = bones["Hips"].head_local
    skirts = []
    for v in obj.data.vertices:
        bone = groups[max(v.groups,key=lambda w:w.weight).group] if v.groups else ""
        side = "Left" if v.co.x > 0 else "Right"
        rel = (v.co-hip)*scale
        height = rel.z
        if bone.endswith(("Arm","Leg","Foot")):
            b = bones[bone]
            axis = (b.tail_local-b.head_local).normalized()
            radial = v.co-b.head_local
            radial -= axis*radial.dot(axis)
            theta = atan2(radial.y, radial.x)
            if bone.endswith("Arm"):
                # Sleeve head, excess cloth above the cuff and three soft
                # ridges which bunch on the inside of the elbow.
                elbow = bones[side+"ForeArm"].head_local
                dz = (v.co-elbow).dot(axis)*scale
                cuff = smooth((.24-dz)/.07)
                ease = (.010+.009*cos(108*dz+1.2*sin(theta)+.6)
                        *exp(-((dz-.022)/.111)**2))*cuff
            else:
                hem = (v.co.z-bones[side+"Foot"].head_local.z)*scale
                knee = (v.co.z-bones[side+"Leg"].head_local.z)*scale
                ease = (.012+.012*exp(-((hem-.038)/.095)**2)*(1+cos(81*hem+1.6*sin(theta)))
                        +.009*exp(-(knee/.12)**2)*sin(72*knee+theta))
                ease *= smooth((-.11-height)/.21)
            v.co += radial.normalized()*ease/scale
        elif bone in ("Hips","Spine","Spine1","Spine2"):
            theta = atan2(rel.y,rel.x)
            tail = smooth((.11-height)/.27)
            extra = .007 + tail*(.022+.012*sin(5*theta+height*4))
            v.co += V((cos(theta),sin(theta),-.6*tail))*extra/scale
            if tail:
                skirts.append((v.index,tail,theta))
    obj.data.update()
    obj.shape_key_add(name="Cut")
    swing = obj.shape_key_add(name="Vents")
    fold = obj.shape_key_add(name="Coattails")
    for key in (swing,fold):
        key.slider_min = -1.
    for index,t,a in skirts:
        swing.data[index].co += V((.032,.008*sin(a),.014*cos(a)))*(t*t/scale)
        fold.data[index].co += V((.012*sin(3*a),.029,.016*sin(2*a)))*(t/scale)
    return swing,fold


def contour(collection, mat, label, levels, ring, steps=72):
    pts = [ring(t, tau*i/steps) for t in levels for i in range(steps)]
    faces = [(j*steps+i,j*steps+(i+1)%steps,(j+1)*steps+(i+1)%steps,(j+1)*steps+i)
             for j in range(len(levels)-1) for i in range(steps)]
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(pts, [], faces)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(label, mesh)
    collection.objects.link(obj)
    sub = obj.modifiers.new("Round edges","SUBSURF")
    sub.levels = sub.render_levels = 1
    return obj


def dress(player, mat):
    """Gored calf-length skirt, drawn in at the hip. Allow the heels to show."""
    base = player.objects[1]
    base.hide_render = True
    base.hide_viewport = True
    origin = player.at("Hips")
    def panel(t,a):
        drop = .783*t
        hem = smooth(t)
        radius = .131+.036*smooth(t*5)+.117*smooth(t*1.4)+.022*t*t
        radius += hem*(.018*sin(11*a+t)+.012*sin(7*a-3*t)+.008*cos(16*a))
        # Take the bell forward at knee height. The lower edge hangs
        # from there, clearing both bent knees even on the backbeat.
        x = .92*radius*cos(a)+.062*smooth(t*1.9)-.035*t**3
        y = 1.07*radius*sin(a)
        height = .087-drop+hem*(.018*cos(3*a+.32)+.009*sin(9*a))
        return origin+V((x,y,height))
    skirt = contour(player.group,mat,"Swing skirt",[i/24 for i in range(25)],panel,112)
    skirt.shape_key_add(name="Bias")
    movement = skirt.shape_key_add(name="Weight of the hem")
    movement.slider_min = -1.
    for v in movement.data:
        t = smooth((origin.z-v.co.z)/.77)
        a = atan2(v.co.y-origin.y,v.co.x-origin.x)
        v.co += V((.038+.014*cos(4*a), .049, -.018*cos(a)))*t
    return skirt,movement


def headpiece(player, mat):
    """A narrow asymmetric felt brim on the drummer, a waved crop on the horn."""
    centre = player.at("Head")
    if player.part == "drums":
        # Upturned brim, rolled edge, taper, centre dent.
        rings = [(.079,.096),(.147,.098),(.152,.102),(.148,.108),(.103,.105),
                 (.097,.114),(.092,.180),(.083,.192),(.065,.189),(.048,.167),(.0,.16)]
        slope = -.145
        label = "Turned brim"
    else:
        rings = [(.035,.025),(.087,.052),(.101,.106),(.099,.137),(.078,.17),
                 (.048,.185),(.0,.176)]
        slope = .02
        label = "Marcel wave"

    def ring(level,a):
        radius,z = level
        if player.part=="drums":
            z += .016*sin(a)*smooth((radius-.105)/.04)+.007*cos(2*a)
            return centre+V((radius*cos(a),radius*1.10*sin(a)-.065,z+slope*radius*cos(a)))
        z += .016*cos(a+.4)+smooth((z-.12)/.035)*(.009*sin(4*a)+.007*cos(6*a))
        return centre+V((radius*cos(a)-.008,1.1*radius*sin(a)-.048,z))
    return contour(player.group,mat,label,rings,ring)


class Wardrobe:
    def __init__(self,p):
        self.player = p
        clothes = next(o for o in p.group.all_objects if "elegantsuit" in o.name)
        mat = clothes.material_slots[0].material
        self.coat = fabric(clothes,p.rig)
        self.locks = []
        for o in p.group.all_objects:
            if not any(k in o.name for k in ("short02","afro01","braid01","Pinned bun")):
                continue
            top = max(v.co.z for v in o.data.vertices)
            depth = top-min(v.co.z for v in o.data.vertices)
            for v in o.data.vertices:
                t = (top-v.co.z)/depth
                a = atan2(v.co.y,v.co.x)
                v.co.x += .015*sin(4*t)*cos(a)
                v.co.z += (.009*cos(7*a+t)+.017*sin(2*a+1))*(1-t)
            o.shape_key_add(name="Rolled")
            key = o.shape_key_add(name="Follow")
            key.slider_min = -1.
            for v in key.data:
                v.co.x += .021*smooth((v.co.z-top+depth)/depth)
            self.locks.append(key)
        self.piece = headpiece(p,mat) if p.part in ("drums","trumpet") else None
        if p.part=="bongos":
            self.skirt,self.hem = dress(p,mat)

    def move(self,swing,fold,lag):
        p = self.player
        self.coat[0].value = swing
        self.coat[1].value = fold
        for key in self.locks:
            key.value = lag
        if self.piece:
            self.piece.matrix_world = p.nod
        if p.part=="bongos":
            self.hem.value = swing
            self.skirt.matrix_world = p.pelvis
            bun = p.objects[0]
            p.carry(bun,p.nod @ around(p.at("Head"),"Y",.14*lag))

