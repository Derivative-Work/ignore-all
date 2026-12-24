"""Single-sample camera guides adapted from club_guides.py.
Both resolutions use the same pinhole camera, original foreground geometry
and the same nearest-surface shader. No scaled, blurred or keyed ID edges.
"""
from pathlib import Path
import json, time, resource, struct, zlib
import bpy
import numpy as np
import OpenImageIO as oiio

def grey(path,image):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    h,w=image.shape
    rows=np.zeros((h,w+1),dtype=np.uint8)
    rows[:,1:]=image
    header=struct.pack('>IIBBBBB',w,h,8,0,0,0,0)
    temp=path.with_suffix('.part')
    temp.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(rows.tobytes(),3))+chunk(b'IEND',b''))
    temp.replace(path)

LAMP=250
DRINK=100

class Mattes:
    def __init__(self,scene,cast,tmp):
        self.scene=scene
        self.tmp=tmp
        self.names={n:name for n,(name,c,instance) in cast.items()}
        self.seen={}
        self.exr=tmp/'camera.exr'
        r=scene.render
        scene.compositing_node_group=None
        r.use_compositing=r.use_motion_blur=False
        r.film_transparent=True
        r.image_settings.file_format='OPEN_EXR'
        r.image_settings.color_depth='32'
        r.image_settings.exr_codec='NONE'
        r.filepath=str(self.exr)
        cy=scene.cycles
        cy.samples=1
        cy.use_denoising=cy.use_adaptive_sampling=cy.use_animated_seed=False
        cy.max_bounces=0
        cy.sample_clamp_direct=0
        cy.pixel_filter_type='BLACKMAN_HARRIS'
        cy.filter_width=.01
        mat=bpy.data.materials.new('First visible surface')
        if mat.node_tree is None:mat.use_nodes=True
        mat.cycles.emission_sampling='NONE'
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        nodes.clear()
        pack=nodes.new('ShaderNodeCombineXYZ')
        emit=nodes.new('ShaderNodeEmission')
        links.new(nodes.new('ShaderNodeCameraData').outputs['View Z Depth'],pack.inputs['X'])
        face=nodes.new('ShaderNodeAttribute')
        face.attribute_name='VisiblePortrait'
        links.new(face.outputs['Fac'],pack.inputs['Y'])
        links.new(nodes.new('ShaderNodeObjectInfo').outputs['Object Index'],pack.inputs['Z'])
        links.new(pack.outputs[0],emit.inputs['Color'])
        links.new(emit.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
        scene.view_layers[0].material_override=mat
        for obj in bpy.data.objects:obj.pass_index=0
        for n,(name,c,instance) in cast.items():
            if c is not None:instance.pass_index=n
            for o in (c.all_objects if c is not None else instance):
                assert o.pass_index==0,(o.name,name)
                # Tag the bowl separately during QA. The liquid, stem,
                # foot and bowl all resolve to the drinker's final ID.
                o.pass_index=n+(DRINK if o.name.startswith('Champagne coupe') else 0)
        self.lamps=[o for o in bpy.data.objects if o.name.split('.')[0]=='Silk'
                    and o.type=='MESH' and len(o.data.vertices)>500 and not o.hide_render]
        for o in self.lamps:o.pass_index=LAMP
        print('Shades',[o.name for o in self.lamps],flush=True)

    def capture(self,w):
        sc=self.scene
        sc.camera.data.dof.use_dof=False
        sc.render.resolution_x,sc.render.resolution_y=w,w*9//16
        bpy.ops.render.render(write_still=True)
        src=oiio.ImageInput.open(str(self.exr))
        if not src:raise RuntimeError(oiio.geterror())
        try:
            names=src.spec().channelnames
            im=src.read_image(format=oiio.FLOAT)
        finally:src.close()
        z=im[:,:,names.index('R')]
        labels=im[:,:,names.index('B')]
        assert np.isfinite(labels).all() and np.array_equal(labels,np.rint(labels))
        assert z.shape==(w*9//16,w)
        self.faces=np.rint(im[:,:,names.index('G')]).astype('uint8')
        return z,labels.astype('uint8')

    def frame(self,folder,view,f,span,opts):
        near,far=span
        path=f'{view}_{f:03}'
        for channel in ('people','depth','ids'):
            (folder/channel).mkdir(exist_ok=True,parents=True)
        start=time.time()
        z,small=self.capture(1280)
        inv=np.divide(1,z,out=np.zeros_like(z),where=z>0)
        depth=np.rint(np.clip((inv-1/far)/(1/near-1/far),0,1)*255)
        grey(folder/'depth'/(path+'.png'),depth)
        assert np.isfinite(z).all()
        person=(small>0)&(small!=LAMP)
        distribution=lambda x:np.percentile(x,[0,1,10,50,95,99,100]).round(4).tolist()
        info=dict(job=opts['job'],start=start,frame=f,view=view,world=distribution(z[z>0]),
                  person=distribution(z[person]) if person.any() else [],clipped=int((person&((z<near)|(z>far))).sum()))
        mid=time.time()
        _,raw=self.capture(1920)
        labels=np.where(raw==LAMP,0,raw%DRINK).astype('uint8')
        hist=np.bincount(labels.ravel())
        codes=[int(i) for i in np.flatnonzero(hist) if i]
        assert set(codes)<=set(self.names),codes
        self.seen.setdefault(view,set()).update(codes)
        rows,cols=np.nonzero(self.faces)
        faceids=labels[rows,cols]
        info['face_px']={self.names[i]:int(np.ptp(rows[faceids==i])+1) for i in codes if (faceids==i).any()}
        info['portraits']={}
        for i in np.unique(faceids):
            if not i:continue
            yy,xx=rows[faceids==i],cols[faceids==i]
            info['portraits'][self.names[i]]=dict(
                box=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)],
                zones=np.bincount(self.faces[yy,xx],minlength=6)[1:].tolist())
        info.update(pixels={self.names[i]:int(hist[i]) for i in codes},shades=int((raw==LAMP).sum()),
                    coupe=int(((raw>=DRINK)&(raw<LAMP)).sum()))
        grey(folder/'ids'/(path+'.png'),labels)
        grey(folder/'people'/(path+'.png'),(labels!=0)*255)
        end=time.time()
        info.update(end=end,seconds=round(end-start,3),depth_s=round(mid-start,3),mask_s=round(end-mid,3),
                    rss_high_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))
        if f in (1,20,32,40,61,295) and self.lamps:
            # A second ray with only shades hidden counts occluded costume pixels.
            for o in self.lamps:o.hide_render=True
            _,behind=self.capture(1920)
            for o in self.lamps:o.hide_render=False
            hidden=(raw==LAMP)&(behind>0)
            assert not labels[hidden].any()
            info.update(blocked=int(hidden.sum()),qa_s=round(time.time()-end,3))
        print('MATTES',info,flush=True)
        dest=self.tmp/'measure'/(path+'_guides.json')
        dest.with_suffix('.part').write_text(json.dumps(info,indent=2)+'\n')
        dest.with_suffix('.part').replace(dest)

    def save(self,folder,view,span,opts):
        # Combine partial ranges when a cut has been split between jobs.
        names={str(i):self.names[i] for i in sorted(self.seen[view])}
        meta=folder/'guides.json'
        commands=[]
        frames=sorted(int(p.stem.split('_')[-1]) for p in (folder/'depth').glob(view+'_*.png'))
        partial=False
        if 'frames' in opts:
            first,last=map(int,opts['frames'].split(':'))
            partial=any(f<first or f>last for f in frames)
        elif len(frames)>1:
            partial=True
        if partial and meta.is_file():
            previous=json.loads(meta.read_text())
            assert [previous['near_m'],previous['far_m']]==list(span)
            names.update(json.loads((folder/'ids.json').read_text()))
            commands=previous['commands']
        script='restage_51' if view=='51f' else 'club_hybrid'
        command='scripts/codex_gpu.sh render '+opts['job']+' blender/'+script+'.py '+ ' '.join(
            key+'='+v for key,v in opts.items() if key!='device')
        if command not in commands:commands.append(command)
        data=dict(shot='51' if view.startswith('51') else view,cut=view,frames=len(frames),
                  local_frames=frames,fps=24,resolution=[1280,720],near_m=span[0],far_m=span[1],
                  depth='Camera-axis Z in metres. Round 255 * (1/Z - 1/far) / (1/near - 1/far), clipped to 0..255. Misses 0.',
                  people='1920x1080, visible people including props in hand 255, else 0.',
                  ids='1920x1080, visible people by ids.json, background 0.',command=command,commands=commands)
        if view=='51f':
            data['people']='1920x1080, visible stand-in 255. Blender watch and chain occlude her and stay at 0.'
        meta.write_text(json.dumps(data,indent=2)+'\n')
        (folder/'ids.json').write_text(json.dumps(names,indent=2)+'\n')

