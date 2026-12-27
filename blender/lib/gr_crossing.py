"""Shadow double for the crossing, shot 12 only.

The matte constrains the pose, never the illumination. Fit the full
double before the plank occludes the supporting shoe.
"""
import subprocess
import bpy
import numpy as np
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "scratch/codex/m6_08/crossing"


def displacement(grid, xy):
    ij = np.clip((xy - (480,0))/6 - .5, (0,0), (158.999,178.999))
    x,y = ij.astype(int).T
    u,v = (ij - np.stack((x,y),axis=1)).T[:,:,None]
    return ((1-v)*((1-u)*grid[y,x] + u*grid[y,x+1])
            + v*((1-u)*grid[y+1,x] + u*grid[y+1,x+1]))


def project(rays, rot, focal):
    xyz = rays @ rot
    return (960,540) + xyz[:,:2] * (-focal,focal) / xyz[:,2:3]


def pose(world, grid, camera, soles):
    eye = np.array(camera.matrix_world.translation)
    rot = np.array(camera.matrix_world.to_3x3())
    focal = camera.data.lens*1920/camera.data.sensor_width
    rays = world-eye
    uv = project(rays,rot,focal)
    step = displacement(grid,uv)
    delta = (step * (1,-1)) @ rot[:,:2].T
    moved = rays - delta * ((rays @ rot[:,2:3]) / focal)
    # Fit the foot along the new camera rays while keeping the original
    # clearance above the hinged floor or the flat deck. Blend out at calf.
    for sole,normal,strength in soles:
        weight = np.clip((.32-np.linalg.norm(world-sole,axis=1))/.13,0,1)
        if not np.any(weight):
            continue
        ratio = (rays @ normal) / (moved @ normal)
        moved *= (1 + strength*weight*(ratio-1))[:,None]
    return moved + eye, project(moved,rot,focal)


def trace(counts, mesh, pixels):
    # Project the actual shadow mesh for a registration check. Use winding
    # on individual triangles so two overlapping body parts never cancel.
    tri = np.empty(3*len(mesh.loop_triangles),dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices",tri)
    points = pixels[tri].reshape(-1,3,2)
    a,b = (points[:,1:]-points[:,:1]).transpose(1,0,2)
    sign = np.sign(a[:,0]*b[:,1]-a[:,1]*b[:,0]).astype(int)
    for i in range(3):
        x,y = points[:,i].T
        dx,dy = (points[:,(i+1)%3]-points[:,i]).T
        y0,y1 = (np.ceil(t-.5).astype(int) for t in (y,y+dy))
        start = np.minimum(y0,y1)
        n = np.abs(y1-y0)
        idx = np.repeat(np.arange(len(n)),n)
        row = np.arange(len(idx)) + (start-n.cumsum()+n)[idx]
        col = x[idx] + (row+.5-y[idx])*dx[idx]/dy[idx]
        np.add.at(counts,(row,np.ceil(col-.5).astype(int)), (sign*np.sign(y0-y1))[idx])


def render(take, path, width, samples):
    f = take.scene.frame_current
    DATA.mkdir(parents=True,exist_ok=True)
    root = Path(__file__).resolve().parents[2]
    deps = bpy.context.evaluated_depsgraph_get()
    # Feet that are in flight retain their free vertical motion.
    slope = bpy.data.objects["Hatch"].matrix_world.to_3x3().col[2]
    soles = []
    for side,start,end in (("Left",53,84),("Right",85,112)):
        distance = max(0,min(f-start,end-f))
        if distance < 6:
            normal = np.array(slope if f < start+6 else (0,0,1))
            soles.append((np.array(take.soles[side]),normal,1-distance/6))
    parts, bodies = [], []
    counts = np.zeros((1080,1920),np.int32)
    try:
        for obj in sorted(take.actor.parts,key=lambda o:o.name):
            if obj.type not in ('MESH','CURVE') or obj.hide_render:
                continue
            src = obj.evaluated_get(deps)
            matrix = np.array(src.matrix_world)
            mesh = bpy.data.meshes.new_from_object(src)
            parts.append(mesh)
            pts = np.empty(len(mesh.vertices)*3,'f')
            mesh.vertices.foreach_get("co",pts)
            world = pts.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3]
            bodies.append(world)
            cam = take.camera
            trace(counts,mesh,project(world-np.array(cam.location),np.array(cam.matrix_world.to_3x3()),
                                      cam.data.lens*1920/cam.data.sensor_width))
        np.save(DATA/f'raw{f:03}.npy',counts.cumsum(axis=1)!=0)
        subprocess.run([str(root/'.venv/bin/python'),'-B',str(root/'blender/fit_crossing.py'),str(f)],
                       check=True)
        grid = np.load(DATA/f'{f:03}.npy')
        counts.fill(0)
        for mesh,world in zip(parts,bodies):
            world,xy = pose(world,grid,take.camera,soles)
            mesh.vertices.foreach_set('co',world.astype('f').ravel())
            mesh.update()
            trace(counts,mesh,xy)
        np.save(DATA/f'shape{f:03}.npy',counts.cumsum(axis=1)!=0)
        # Link only after all original deformed meshes have been evaluated.
        for mesh in parts:
            proxy = bpy.data.objects.new('Shadow double',mesh)
            proxy.visible_camera = proxy.visible_glossy = False
            proxy.visible_transmission = proxy.visible_diffuse = False
            proxy.visible_volume_scatter = False
            proxy.visible_shadow = True
            take.scene.collection.objects.link(proxy)
        take.render(path,width,samples)
    finally:
        for mesh in parts:
            bpy.data.meshes.remove(mesh,do_unlink=True)

