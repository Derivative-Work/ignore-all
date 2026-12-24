"""Contact checks at the actual shutter times of the reprise."""
import bpy, json
import numpy as np
from mathutils import Vector as V

def xyz(o,graph,base=None):
    obj=o.evaluated_get(graph)
    p=np.empty(len(obj.data.vertices)*3,'f')
    obj.data.vertices.foreach_get('co',p)
    mat=np.asarray(base @ obj.matrix_world if base is not None else obj.matrix_world)
    return p.reshape(-1,3) @ mat[:3,:3].T + mat[:3,3]

def crowd(take,f,folder):
    from bpy_extras.object_utils import world_to_camera_view
    def pixel(point):
        x,y,z=world_to_camera_view(take.scene,take.scene.camera,V(point))
        return [round(x*1920),round((1-y)*1080),round(z,3)]
    graph=bpy.context.evaluated_depsgraph_get()
    hits=[]
    bodies=[]
    for p in take.people:
        if p.instance.hide_render:continue
        skin=xyz(p.skin,graph,p.world)
        coat=xyz(p.suit,graph,p.world)
        table=np.array(p.world@p.table)
        pts=np.vstack((skin,coat))
        near=np.linalg.norm(pts[:,:2]-table[:2],axis=1)
        for j,where in [('top',(near<p.radius-.003)&(pts[:,2]>.69)&(pts[:,2]<.745)),
                        ('lamp',(near<.106)&(pts[:,2]>.76)&(pts[:,2]<1.18))]:
            if where.any(): hits.append([p.number,j,int(where.sum()),pixel(pts[where].mean(0))])
        if p.glass:
            cup=next(o for o,_ in p.glass if o.name.startswith('Champagne coupe'))
            d=skin-np.array(p.world@cup.location)
            z=d[:,2]
            bowl=(z>.09)&(z<.135)&(np.linalg.norm(d[:,:2],axis=1)<np.interp(z,[.09,.096,.108,.122,.135],[.008,.026,.043,.052,.054]))
            if bowl.any():hits.append([p.number,'bowl',int(bowl.sum())])
        # Broad phase then vertex neighbourhoods of overlapping figures.
        lo,hi=pts.min(0),pts.max(0)
        for n,l,h,other in bodies:
            a,b=np.maximum(l,lo),np.minimum(h,hi)
            if (b<a).any():continue
            both=[q[((q>=a-.004)&(q<=b+.004)).all(1)] for q in (other,pts)]
            if not all(len(block) for block in both):continue
            from mathutils.kdtree import KDTree
            tree=KDTree(len(both[0]))
            for i,v in enumerate(both[0]):tree.insert(v,i)
            tree.balance()
            gap=min(tree.find(v)[2] for v in both[1])
            if gap<.004:hits.append([p.number,n,round(gap*1000,2),pixel(both[1].mean(0))])
        bodies.append((p.number,lo,hi,pts))
    (folder/f'contact_{f:03}.json').write_text(json.dumps(hits))
    print('CHECK',take.angle,f,hits,flush=True)
