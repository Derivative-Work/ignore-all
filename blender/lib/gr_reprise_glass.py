"""51f only. The macro insert resolves the probe's curved, silvered port."""
from math import cos, sin, tau, sqrt
import bpy
import gr_kit as g
import sr_kit as k


def crystal(take):
    # The kit puts the plastic bulge almost entirely inside the ball. Its
    # opaque iris has no optical surface at all. Fit the bezel with a shallow
    # protective window. The silvering continues the shell up to the clear
    # aperture, on the outside to avoid a second image through the glass.
    objects=bpy.data.objects
    for box in take.softboxes:
        box.visible_transmission=False
    glass,bs=k._principled('51f optical glass')
    bs.inputs['Base Color'].default_value=(1,1,1,1)
    bs.inputs['Roughness'].default_value=.014
    bs.inputs['Transmission Weight'].default_value=1
    bs.inputs['IOR'].default_value=1.52
    # A ground inner face immediately over the luminous disk diffuses
    # secondary images of the rectangular fixtures inside the crystal.
    ground=glass.copy()
    ground.name='51f inner ground glass'
    ground.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.38
    silver=objects['probe.shell'].active_material.copy()
    silver.name='51f polished surround'
    silver.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.05
    # Metres. Lens coordinates are radial, with +Z toward the watch.
    # Start and end on the axis so the refractive boundary is closed.
    radius=.373
    apex=.20315
    aperture=.032
    limit=.083
    thick=.0008
    clear_steps=20
    rs=[aperture*j/clear_steps for j in range(clear_steps)]
    rs.extend(aperture+(limit-aperture)*j/32 for j in range(33))
    front=[(r,apex-radius+sqrt(radius**2-r*r)) for r in rs]
    back=[(r,z-thick) for r,z in reversed(front)]
    scale=1/take.rig.scale.x
    n=192
    verts=[]
    faces=[]
    loops=[]
    for r,z in front+back:
        ring=[]
        for j in range(n if r else 1):
            ring.append(len(verts))
            a=tau*j/n
            verts.append((scale*r*cos(a),scale*r*sin(a),scale*z))
        loops.append(ring)
    for a,b in zip(loops,loops[1:]):
        for j in range(n):
            p=j-1
            if len(a)==1:faces.append((a[0],b[p],b[j]))
            elif len(b)==1:faces.append((a[p],b[0],a[j]))
            else:faces.append((a[p],b[p],b[j],a[j]))
    part=g.mesh('51f crystal',(0,0,.010*scale),glass,verts,faces,smooth=True)
    part.parent=objects['probe.body']
    part.rotation_euler.x=tau/4
    part.data.materials.append(silver)
    part.data.materials.append(ground)
    for poly in part.data.polygons:
        if clear_steps<=poly.index//n<len(front):
            poly.material_index=1
        elif poly.index//n>=len(front):
            poly.material_index=2
    # Let the existing warm stage bounce reach the gold. Flag that fixture
    # off the probe so the shell does not pick up the light itself.
    lamp=objects['Bounce']
    block=bpy.data.collections.new('Keep stage bounce off probe')
    for obj in take.rig.children_recursive:
        if obj.type=='MESH':
            block.objects.link(obj)
    for entry in block.collection_objects:
        entry.light_linking.link_state='EXCLUDE'
    lamp.light_linking.receiver_collection=block
    lamp.visible_glossy=True

