"""Cut the dinner clothes on the series figures. Measurements in metres."""
from math import cos, sin, pi, tau, exp
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
import gr_kit as g
from gr_people import joint
from figlib import P


def on_bone(obj, rig, name="Spine2"):
    bone = rig.pose.bones[P+name]
    bind = rig.matrix_world @ bone.matrix @ Matrix.Translation((0,bone.length,0))
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = P+name
    obj.matrix_parent_inverse = bind.inverted()


def plant_shoes(rig, collection):
    """Set each shin length for this seated build and this pair of heels."""
    shoes = next(o for o in collection.all_objects if "shoes" in o.name)
    for _ in range(2):
        bpy.context.view_layer.update()
        shoe = shoes.evaluated_get(bpy.context.evaluated_depsgraph_get())
        xyz = np.empty(len(shoe.data.vertices)*3, dtype=np.float32)
        shoe.data.vertices.foreach_get("co",xyz)
        world = np.array(shoe.matrix_world)
        world_xyz = xyz.reshape(-1,3) @ world[:3,:3].T + world[:3,3]
        for side,prefix in ((1,"Left"),(-1,"Right")):
            ankle = joint(rig, prefix+"Foot")
            fall = joint(rig,prefix+"Leg").z - ankle.z
            sole = world_xyz[side*world_xyz[:,0] > 0,2].min()
            rig.pose.bones[P+prefix+"Leg"].scale.y *= 1+float(sole)/fall


def cloth_relief(garment, rig, number):
    """Shape the unposed cloth, using the elbow and knee lines on this pattern."""
    verts = garment.data.vertices
    def field(key):
        a = np.empty(len(verts)*3,np.float32)
        verts.foreach_get(key,a)
        return a.reshape(-1,3)
    co, normals = field("co"), field("normal")
    x,y,z = co.T
    def at(bone):
        return np.asarray(rig.data.bones[P+bone].head_local)
    def ridge(distance,width):
        u = distance/width
        return np.exp(-u*u)-.66*np.exp(-((u-1.61)**2))
    waist = at("Spine")[2]
    chest = at("Neck")[2]
    delta = np.zeros_like(x)
    for side, prefix in ((1,"Left"),(-1,"Right")):
        arm, elbow, hand = [at(prefix+b) for b in ("Arm","ForeArm","Hand")]
        axis = (hand-arm)/np.linalg.norm(hand-arm)
        d = co-elbow
        along = d @ axis
        roll = d[:,1]
        sleeve = np.clip((side*x-abs(arm[0])+.023)*16,0,1)
        load = sleeve*np.exp(-((along/.162)**4))
        delta += .009*sleeve*np.clip((.29-abs(along))*17,0,1)
        for a, slope, width, depth in ((-.092,.24,.025,.007),(-.041,-.44,.016,.012),
                                      (.006,.62,.013,.014),(.058,.29,.023,.008)):
            delta += depth*load*ridge(along-a-slope*roll-3.4*roll**2+.007*side,width)
        # Two darts and unpressed breaks across the waist.
        underarm = .18-side*x
        body = (1-sleeve)*np.clip((.24-underarm)*8,0,1)
        delta += body*.006*np.exp(-((z-waist-.07)/.21)**2)
        for h, slope in ((.03,.21),(.076,-.24),(.14,.46)):
            h += .01*sin(number+h*72)
            delta += .011*body*ridge(z-waist-h-underarm*slope-.009*np.sin(41*x+h),.018)
        if number%2==0:
            knee = at(prefix+"Leg")
            leg = np.clip(13*side*x,0,1)*np.clip(11*(waist-z),0,1)
            line = x-knee[0]
            delta += leg*(.008+.009*np.exp(-(line/.017)**2))
            for a, slope, height in ((.068,.29,.009), (.01,-.34,.012),(-.048,.12,.007)):
                delta += leg*height*ridge(z-knee[2]-a-slope*line-.26*y,.018)
            delta += leg*.009*ridge(z-.143-.4*y,.017)
    # Pin collar and cuffs, and keep the crease at the instep clear of the shoe.
    delta *= np.clip((z-.071)*18,0,1)*np.clip((chest-z)*18,0,1)
    displacement = normals*delta[:,None]
    keys = garment.data.shape_keys
    if keys:
        for block in keys.key_blocks:
            a = np.empty(co.size,np.float32)
            block.data.foreach_get("co",a)
            block.data.foreach_set("co",(a+displacement.ravel()).astype(np.float32))
    verts.foreach_set("co",(co+displacement).astype(np.float32).ravel())
    garment.data.update()


def dinner_jacket(rig, suit, number, featured):
    # Lay the contrasting silk facings on the actual jacket front, taking
    # measurements after fitting and before the shout animation.
    fitted = suit.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = fitted.to_mesh()
    points = [fitted.matrix_world @ v.co for v in mesh.vertices]
    # A raised forearm can cross the breast. Only cast onto jacket
    # fronts, so a pocket corner can't be pulled out onto the sleeve.
    sleeves = {group.index for group in suit.vertex_groups
               if any(name in group.name for name in ("Arm","Hand"))}
    excluded = {v.index for v in mesh.vertices
                if any(w.group in sleeves and w.weight>.17 for w in v.groups)}
    tree = BVHTree.FromPolygons(points,[p.vertices[:] for p in mesh.polygons
                                        if not excluded.intersection(p.vertices)])
    fitted.to_mesh_clear()
    silk = g.finish("black" if number in (8,18) else "midnight",305,.36,.08)
    cloth = g.material("ivory",rough=.74)
    neck = joint(rig,"Neck")
    def front(x,z):
        hit = tree.ray_cast((x,neck.y-.171,z),(0,1,0),.23)[0]
        return (hit.y if hit else neck.y-.092)-.005
    for s in (-1,1):
        def facing(u,v):
            # Short fish-mouth notch just below the gorge.
            z = neck.z-.029-v*.247
            width = (.024+.055*sin(pi*v)**.55)*(1-v**5)
            notch = .028*exp(-((v-.23)/.029)**2)
            x = s*(.049*(1-v)+.006+u*(width-notch))
            return x,front(x,z)-.003*sin(pi*u),z
        panel = g.surface("Silk facing",silk,10,36,facing,thickness=.0015)
        on_bone(panel,rig)
        on_bone(g.cord("Lapel stitch",[facing(.94,i/46) for i in range(47)],.0006,g.wood),rig)
    x, z = .098,neck.z-.15
    def linen(u,v):
        a = x+.068*(u-.5)
        b = z+.009*u+v*(.014+.009*sin(pi*u*3)**2)
        return a,front(a,b)-.007,b
    on_bone(g.surface("Linen points",cloth,24,4,linen,thickness=.001),rig)
    on_bone(g.cord("Breast welt",[linen(i/16,0) for i in range(17)],.004,silk),rig)
    if number in (8,18,44) and not featured:
        z = neck.z-.058
        for s in (-1,1):
            def bow(u,v):
                return s*(.007+.044*u),front(0,z)-.018+.005*sin(pi*v*3),z+(.021+.02*u)*(v-.5)
            on_bone(g.surface("Bow",silk,9,12,bow,thickness=.004),rig)
        on_bone(g.box("Knot",(0,front(0,z)-.019,z),(.024,.022,.027),silk,.006),rig)


def evening_skirt(rig, cloth, number, featured):
    """Pleated front running from the waist over the lap and down over both knees."""
    waist = joint(rig,"Spine")
    knee = joint(rig,"LeftLeg")
    width = max(.242,knee.x+.092)
    # Front panel reaches over the knee, sides fall beside the cushion.
    def fold(u,v):
        a = (u-.5)*pi
        s = sin(a)
        edge = abs(s)
        # Broad over the knees, then turn the pleats down the sides.
        centre = max(0,1-edge**8)**.28
        wave = .016*sin(a*15+1.4*v+number)+.009*sin(25*a-v*1.9+.52*number)
        if featured:
            # The pleats are pressed shut at the waist, opening over the knees.
            wave *= .5-.5*cos(pi*min(1,v/.46))
        b = min(1,v/.58)
        fall = max(0,(v-.58)/.42)
        r = .147 + b*(width-.132) + wave*(.27+.59*v)
        x = r*s
        y = waist.y*(1-b) + b*.043 - centre*((.155*(1-b)+(.128-knee.y)*b)+.007*fall+wave)
        z = (waist.z+.066)*(1-b) + (knee.z+.120)*b
        z += .019*sin(pi*b) - .132*b*edge**12 + .48*wave*b
        z -= fall*(.262+.056*centre+.012*sin(a*8))
        # The cushion holds up the fabric at each hip.
        edge_support = max(0,min(1,(.434+y)/.108))
        z += max(0,.514-z)*edge_support
        return x,y,z
    skirt = g.surface("Knife pleats",cloth,112,30,fold,thickness=.0012)
    skirt.modifiers.new("Ease pleats","SUBSURF").render_levels = 1
    g.cord("Blind hem",[fold(i/128,.991) for i in range(129)],.0017,cloth)


def stole(rig,number):
    neck = joint(rig,"Neck")
    shoulders = joint(rig,"LeftArm").x
    silk = g.finish({31:"oxblood",45:"cream",7:"midnight",43:"plum",1:"lipstick"}[number],
                    650,.61,0,(1,1,2),.26)
    silk.node_tree.nodes["Bump"].inputs["Distance"].default_value = .00009
    def gather(u,v):
        a = (u-.5)*tau
        fold = .005*sin(v*18+2*a) + .003*sin(v*39-3*a)
        width = .096 + (.104+shoulders-.096)*sin(v*1.78)**.73
        x = (width+fold)*sin(a)
        y = (.098+.076*v+fold)*cos(a) - .008*v
        z = -.009-.133*v-.048*max(0,-cos(a))**3 + .026*sin(2*a+.2*number)*v
        z += .06*sin(pi*v)**.71 * sin(a)**2
        z += .029*max(0,-sin(a))**4*v if number==45 else 0
        return neck+V((x,y,z))
    wrap = g.surface("Gathered stole",silk,80,32,gather,True,.004)
    on_bone(wrap,rig)
    on_bone(g.cord("Rolled selvedge",[gather(i/96,1) for i in range(96)],.0024,silk,True),rig)
    on_bone(g.ball("Clasp",gather(.061,.79),(.017,.008,.014),g.brass),rig)


def gloves(body, rig, number):
    glove = g.finish("cream" if number in (45,1) else "black",650,.51)
    body.data.materials.append(glove)
    # Extend the satin over the fingers, including their nail islands.
    hands = [rig.data.bones[P+s+"Hand"].head_local for s in ("Left","Right")]
    for f in body.data.polygons:
        if abs(f.center.x)>abs(hands[0].x)-.034:
            f.material_index = len(body.data.materials)-1
    for s in ("Left","Right"):
        wrist = joint(rig,s+"Hand")
        direction = joint(rig,s+"ForeArm")-wrist
        cuff = g.ring(wrist+.011*direction.normalized(),.032,.0031,glove)
        cuff.rotation_euler = direction.to_track_quat("Z","Y").to_euler()
        on_bone(cuff,rig,s+"ForeArm")


def arrange_braid(rig, collection):
    """Set the posed plait over the back of the wrap for the bridge close-up."""
    from math import tanh

    braid = next(o for o in collection.all_objects if "braid01" in o.name)
    neck = joint(rig, "Neck")
    graph = bpy.context.evaluated_depsgraph_get()
    fitted = braid.evaluated_get(graph)
    world = fitted.matrix_world.copy()
    local = world.inverted()
    hair = bpy.data.meshes.new_from_object(fitted, depsgraph=graph)
    for v in hair.vertices:
        x, y, z = world @ v.co - neck
        if z > .126 or y < 0:
            continue
        # Clear the roll at the nape, then follow the shoulder slope.
        back = .124*(1-tanh((z-.028)/.077))-.24*max(0,-z-.162)
        lift = max(0,back-.5*(y+.104))
        v.co = local @ (neck+V((x,y+lift,z)))
    hair.update()
    braid.modifiers.clear()
    braid.data = hair


def dress(rig, collection, number, featured):
    suit = next(o for o in collection.all_objects if "elegantsuit" in o.name)
    cloth_relief(suit,rig,number)
    bpy.context.view_layer.update()
    if number%2:
        evening_skirt(rig,suit.active_material,number,featured)
        if featured and number == 1:
            arrange_braid(rig, collection)
        stole(rig,number)
        if number in (1,7,31,45):
            body = next(o for o in collection.all_objects if o.type=="MESH" and len(o.data.vertices)==19158)
            gloves(body,rig,number)
    else:
        dinner_jacket(rig,suit,number,featured)
