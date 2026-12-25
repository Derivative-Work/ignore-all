"""Audit the 51f beauties against the archive, and assemble the full-resolution A/B.
Run with .venv/bin/python -B blender/reflection_review.py after the last frame.
"""
import sys, re, datetime, json, hashlib
from pathlib import Path
from math import cos, sin, atan2, sqrt
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from club_plate_review import changes_in_second

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'scratch/reflection51'
OLD=ROOT/'archive/m4/51f_beauty_no_reflection/beauty'
NEW=ROOT/'assets/gen/blender/m4/hybrid/51f/beauty'
TRACK=ROOT/'scratch/hybrid'
FRAMES=range(201,326)
PROOFS=(230,260,290,300,310,320)
O=np.array([.84,3.27,1.376])
JOBS=('glint_final','glint_finish')

def read(p):
    return json.loads(p.read_text())

def png(folder,frame):
    return folder/f'51f_{frame:03d}.png'

def optics(f,rec):
    yaw=atan2(-.304,.219)+rec['follow']
    pitch=-.286-.025*sin(rec['angle'])**2
    R=np.array([[cos(yaw),-sin(yaw),0],[sin(yaw),cos(yaw),0],[0,0,1.]]) @ np.array(
        [[1.,0,0],[0,cos(pitch),-sin(pitch)],[0,sin(pitch),cos(pitch)]])
    cam=np.array(rec['camera'])
    t=(f-201)/124
    u=.89*t*t*(3-2*t)+.11*t
    aim=(1-u)*np.array([.54,3.27,1.643])+u*np.array([.693,3.146,1.441])
    forward=aim-cam
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1])
    right/=np.linalg.norm(right)
    q=np.stack([right,np.cross(right,forward),forward])
    return cam,R,q

def centers(f,rec):
    # Analytic world-to-film projection for the two driven green emitters.
    # Radius includes perspective enlargement and filter/defocus tolerance.
    cam,R,q=optics(f,rec)
    def disc(pos,r):
        x,y,d=q@(O+R@pos-cam)
        pix=42*1920/36
        return (960+pix*x/d,540-pix*y/d,pix*r/(d-r)*sqrt(1+(x*x+y*y)/d**2)+8,pix/d)
    iris=disc([0,-.2,.01],.032)
    dome=disc([0,-.02,.194],.026)
    assert np.linalg.norm(np.array(rec['iris'])-iris[:2])<.2
    return iris,dome

def green(im,f,rec):
    r,g,b=np.asarray(im,dtype=np.int16).transpose(2,0,1)
    y,x=np.where((g>60)&(g>r+25)&(g>b+15))
    outside=np.ones(len(y),bool)
    for cx,cy,radius,_ in centers(f,rec):
        outside&=((x-cx)**2+(y-cy)**2)>radius**2
    if outside.any():
        x,y=x[outside],y[outside]
        bounced=watch_return(f,rec,y,x)
        # Check direct glints against a capsule from the bow to the hand
        # and the watch footprint. Inspect any flagged frame at full size.
        pin=np.asarray(rec['pin'])
        watch=np.asarray(rec['watch'])
        axis=pin-watch
        offset=np.column_stack((x,y))-watch
        t=np.clip(offset@axis/(axis@axis),0,1)
        direct=(np.linalg.norm(offset,axis=1)<.20*np.linalg.norm(axis))|(
            np.linalg.norm(offset-t[:,None]*axis,axis=1)<.052*np.linalg.norm(axis))
        return dict(bounds=list(map(int,(x.min(),y.min(),x.max(),y.max()))),
                    reflected_watch=int(bounced.sum()),direct_watch=int((direct&~bounced).sum()),
                    unexplained=int((~(bounced|direct)).sum()))

def tiles(y,w,h):
    return y.reshape(1080//h,h,1920//w,w).mean(axis=(1,3))

def scan(folder,records):
    # M4 scan plus finer grids to look for glints smaller than 120 pixels.
    sizes=[(480,270),(120,120),(60,60),(30,30),(15,15)]
    levels={size:[] for size in sizes}
    outside={}
    prev=None
    delta=[]
    files=set(folder.glob('*.png'))
    assert files==set(png(folder,f) for f in FRAMES),len(files)
    for f in FRAMES:
        with Image.open(png(folder,f)) as im:
            assert im.size==(1920,1080) and im.mode=='RGB'
            if folder==NEW:
                suspect=green(im,f,records[str(f)])
                if suspect:outside[f]=suspect
            y=np.asarray(im.convert('L'),dtype=np.float32)
            for size,seq in levels.items():seq.append(tiles(y,*size))
            if prev is not None:delta.append(float(abs(y-prev).mean()))
            prev=y
    counts={}
    for (w,h),seq in levels.items():
        (i,r,c),n=changes_in_second(seq)
        key=f'{1920//w}x{1080//h}'
        counts[key]=dict(transitions=n,window_start=201+int(i),x=int(c)*w,y=int(r)*h)
    print(folder.name,folder.parent.name,counts,'green outside',len(outside),list(outside.items())[:3],flush=True)
    return dict(transitions=counts,green_outside=outside,frames=len(files),luma_motion=[min(delta),max(delta)])

def unchanged(work=WORK):
    paths=read(work/'before.json')
    for p,ref in paths.items():
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==ref,p
    print('Files matching pre-render hashes',len(paths),flush=True)
    return len(paths)

def timing(prefix='glint_'):
    dt=datetime.datetime.fromisoformat
    rows=[]
    for line in (ROOT/'log/render_logs/codex_gpu.tsv').read_text().splitlines():
        if '\t'+prefix not in line:continue
        a,b,status,job,*_=line.split('\t')
        if b=='-' or status=='killed':continue  # the interrupted job also logged 143
        log=(ROOT/'scratch/codex_gpu'/f'{job}.log').read_text()
        rss=re.search(r'peak RSS (\d+) MB',log)
        vram=re.search(r'peak ([.0-9]+) MiB',log)
        rows.append(dict(name=job,code=status,wall_seconds=(dt(b)-dt(a)).total_seconds(),
                         rss=int(rss[1]) if rss else None,vram=float(vram[1]) if vram else None))
    print('Jobs',len(rows),'seconds',sum(r['wall_seconds'] for r in rows),rows[-1])
    return rows

def verify():
    old=read(TRACK/'reprise_f2/track.json')
    recs=read(TRACK/JOBS[-1]/'track.json')
    stats=[]
    mm={}
    assert set(old)==set(recs)==set(map(str,FRAMES))
    for f in FRAMES:
        a,b=old[str(f)],recs[str(f)]
        for key in ('camera','angle','led','follow','iris','pin','watch'):
            assert a[key]==b[key],(key,f,a[key],b[key])
        for key,value in b['clear_mm'].items():
            assert value>0
            mm[key]=min(value,mm.get(key,value))
        files=[TRACK/job/'measure'/f'51f_{f}.json' for job in JOBS]
        stat=read(next(path for path in reversed(files) if path.is_file()))
        assert stat['spp']==128 and stat['width']==1920 and stat['lens']==42
        stats.append(stat)
    rows=timing()
    render=dict(seconds=sum(q['seconds'] for q in stats),
                peak_frame_rss=max(q['rss_high_mib'] for q in stats))
    print('Min clearance in mm',mm,'render',render,flush=True)
    result=dict(jobs=rows,render=render,clearances_mm=mm,matching_hashes=unchanged(),
                before=scan(OLD,old),after=scan(NEW,recs))
    (WORK/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def sheet(*, proofs=PROOFS, before=OLD, title='The watch in the probe', notes=None,
          dest=ROOT/'review/m4/51f_reflection.jpg', work=WORK, source='Archived beauty'):
    """Keep the 1920x1080 fields unscaled. Zoom each pair about the same iris."""
    tracks=read(TRACK/'reprise_f2/track.json')
    dark='#100e13'
    paper='#fff4df'
    honey='#f8ba60'
    muted='#c6babc'
    def font(size,face=''):
        return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{face}.ttf',size)
    edge=60
    crop_width=1344
    group=1920+14+crop_width
    gap=56
    row=1212
    header=208
    width=2*edge+2*group+gap
    canvas=Image.new('RGB',(width,header+row*len(proofs)+edge),dark)
    draw=ImageDraw.Draw(canvas)
    def label(x,y,txt,ft,color=paper,anchor='lm'):
        draw.text((x,y),txt,font=ft,fill=color,anchor=anchor)
    label(edge,104,'51F',font(104,'-Bold'),honey)
    label(edge+300,104,title,font(92,'-Bold'))
    label(width-edge,110,'BLENDER     /     42 mm     /     24 fps     /     1920 × 1080',font(52,'Mono'),muted,'rm')
    captions=notes or {
        230:'The foreground case covers its reflection.',
        260:'A small gold back hangs to the right of the LED.',
        290:'The chain slopes down from the upper right.',
        300:'The near rim overlaps the reflected case.',
        310:'A glint catches the gold back beside the LED.',
        320:'Only the upper chain reads clearly.'
    }
    for j,f in enumerate(proofs):
        y=header+j*row
        draw.line((edge,y,width-edge,y),fill='#564341',width=3)
        cx,cy,_,scale=centers(f,tracks[str(f)])[0]
        # The same ~18 cm field of view at the port for both images.
        half=round(.09*scale)
        hh=round(1080*half/crop_width)
        left=round(cx)-half
        top=max(0,min(1080-hh*2,round(cy)-hh))
        box=left,top,left+2*half,top+2*hh
        mag=crop_width/(2*half)
        for i,(folder,name,color) in enumerate([(before,'BEFORE',muted),(NEW,'AFTER',honey)]):
            x=edge+i*(group+gap)
            label(x,y+61,str(f),font(68,'Mono-Bold'),color)
            label(x+175,y+61,name,font(52,'-Bold'),color)
            label(x+500,y+61,captions[f] if i else source,font(45),paper if i else muted)
            label(x+group,y+61,f'PROBE    {mag:.2f}×',font(46,'Mono'),color,'rm')
            with Image.open(png(folder,f)) as image:
                assert image.size==(1920,1080)
                canvas.paste(image,(x,y+106))
                detail=image.crop(box).resize((crop_width,1080),Image.Resampling.LANCZOS)
                canvas.paste(detail,(x+1934,y+106))
    canvas.save(dest,quality=96,subsampling=0)
    print(dest,canvas.size)
    canvas.thumbnail((1440,1600),Image.Resampling.LANCZOS)
    canvas.save(work/'sheet_check.jpg',quality=94)


def watch_return(f,rec,y,x):
    """At a light excursion, could the glass be returning the watch?

    Trace the central specular ray at the actual pixel. Test an oversize
    sphere at the watch and a capsule around the suspended chain. Include
    the shutter sweep and a scattering margin. Count even occluded returns.
    """
    cam,R,q=optics(f,rec)
    ray=np.stack([x+.5-960,540-y-.5,np.full_like(x,2240)],axis=1)@q
    ray/=np.linalg.norm(ray,axis=1)[:,None]
    radius=.373
    centre=O+R@[0,radius-.20315,.010]
    along=ray@(centre-cam)
    rad=along**2+radius**2-np.sum((centre-cam)**2)
    hit=cam+ray*(along-np.sqrt(np.maximum(0,rad)))[:,None]
    normal=(hit-centre)/radius
    ray=ray-2*(ray*normal).sum(axis=1)[:,None]*normal
    inside=(rad>=0)&((normal@R[:,1])<-sqrt(1-(.085/radius)**2))
    pin=np.array([.536,3.012,1.7434])
    angle=rec['angle']
    bearing=atan2(-.304,.219)
    chain=.263*np.array([sin(angle)*cos(bearing),sin(angle)*sin(bearing),-cos(angle)])
    def perp(vec):
        return vec-(vec*ray).sum(axis=1)[:,None]*ray
    a,b=perp(pin-hit),perp(chain)
    s=np.clip(-(a*b).sum(axis=1)/np.maximum((b*b).sum(axis=1),1e-12),0,1)
    case=np.linalg.norm(a+b,axis=1)<.069
    links=np.linalg.norm(a+s[:,None]*b,axis=1)<.019
    return inside&(case|links)

def additions(frames=FRAMES,low=16,bright=80,*,before_dir=OLD):
    """Positive luma change from the archived exposure cancels the swinging
    foreground. Also measure high-contrast excursions at native resolution.
    A high event must be preceded by a low state and separated by another low.
    """
    sizes=(120,60,30,15,5)
    levels={s:[] for s in sizes}
    shape=(1080,1920)
    armed=np.zeros(shape,bool)
    high=np.zeros((24,*shape),bool)
    total=np.zeros(shape,np.uint8)
    peak=[0]
    candidates=np.zeros((24,*shape),bool)
    count=np.zeros_like(total)
    reflected_peak=[0]
    records=read(TRACK/'reprise_f2/track.json')
    for j,f in enumerate(frames):
        with Image.open(png(before_dir,f)) as before,Image.open(png(NEW,f)) as after:
            diff=np.asarray(after.convert('L'),np.int16)-np.asarray(before.convert('L'),np.int16)
        np.maximum(diff,0,out=diff)
        for w,series in levels.items():
            series.append(tiles(diff,w,w).astype('float32'))
        total-=high[j%24]
        high[j%24]=(diff>=bright)&armed
        armed[diff>=bright]=False
        armed[diff<=low]=True
        total+=high[j%24]
        m=int(total.max())
        if m>peak[0]:
            y,x=np.unravel_index(total.argmax(),shape)
            peak=[m,max(f-23,201),int(x),int(y)]
        y,x=np.where(high[j%24])
        count-=candidates[j%24]
        candidates[j%24].fill(False)
        candidates[j%24,y,x]=watch_return(f,records[str(f)],y,x)
        count+=candidates[j%24]
        m=int(count.max())
        if m>reflected_peak[0]:
            y,x=np.unravel_index(count.argmax(),shape)
            reflected_peak=[m,max(f-23,201),int(x),int(y)]
    cells={}
    for w,seq in levels.items():
        (i,row,col),n=changes_in_second(seq)
        cells[str(w)]=[n,201+int(i),int(col)*w,int(row)*w]
    print('Added luma, transitions by square size',cells,'individual pixel high events',peak,flush=True)
    print('Potential reflection peaks, first frame and xy',reflected_peak)
    return dict(low=low,bright=bright,positive_luma_transitions=cells,
                pixel_high_events=peak,watch_return=reflected_peak)

if __name__=='__main__':
    WORK.mkdir(exist_ok=True,parents=True)
    if '--sheet' not in sys.argv:
        result=verify()
        result['added']=additions()
        result['added_25']=additions(low=8,bright=33)
        (WORK/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    sheet()

