"""Verify and publish shot 51 revision two. Run with project Python -B."""
import sys, json, shutil, hashlib, datetime, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import hybrid_review as hr
import hybrid_faces as hf
from club_plate_review import changes_in_second

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'scratch/restage'
M=ROOT/'assets/gen/blender/m4'
H=M/'hybrid'
S=M/'plates/51/sing'
REVIEW=ROOT/'review/m4'
SEQ=[('51a',1,77,'crowd'),('sing',78,200,'face'),('51f',201,325,'watch'),('51b',326,438,'crowd')]
load=hr.load
write=hr.write
def image(c,f):
    return S/f'motion/51_{f:03}.png' if c=='sing' else H/c/'beauty'/f'{c}_{f:03}.png'

def scan():
    small=[]
    big=[]
    jobs={}
    for c,a,b,_ in SEQ:
        suspect=[]
        delta=[]
        prev=None
        for f in range(a,b+1):
            with Image.open(image(c,f)) as im:
                assert im.size==(1920,1080) and im.mode=='RGB'
                y=np.asarray(im.convert('L'),dtype=np.float32)
                if prev is not None:delta.append(float(abs(y-prev).mean()))
                prev=y
                small.append(y.reshape(9,120,16,120).mean(axis=(1,3)))
                big.append(y.reshape(4,270,4,480).mean(axis=(1,3)))
                r,g,bl=np.asarray(im,dtype=np.int16).transpose(2,0,1)
                mask=(g>60)&(g>r+25)&(g>bl+15)
                if mask.any():
                    row,col=np.where(mask)
                    suspect.append((f,int(row.size),int(col.min()),int(row.min()),int(col.max()),int(row.max())))
        jobs[c]=dict(min_DY=min(delta),max_DY=max(delta),green=suspect)
        print(c,round(min(delta),3),round(max(delta),3),'green',len(suspect),flush=True)
    for name,cells in [('4x4',big),('16x9',small)]:
        peak,n=changes_in_second(cells)
        print(name,n,tuple(map(int,peak)))
        jobs[name]=[n,list(map(int,peak))]
    write(WORK/'scan.json',jobs)

def emitters():
    """Project the two light sources including perspective foreshortening.
    Allow for the DOF and the pixel filter at the outer boundary."""
    import math
    from math import sin,cos
    for job,c,span in [('sing2','sing',range(78,201)),('f2','51f',range(201,326))]:
        tracks=load(ROOT/f'scratch/hybrid/reprise_{job}/track.json')
        o=np.array((.84,3.27,1.376))
        peaks=[]
        for f in span:
            q=tracks[str(f)]
            cam=np.array(q['camera'])
            if c=='sing':
                yaw=-.62
                pitch=-.47
                focus=np.array((.46,3.327,1.661))
                lens=47
            else:
                yaw=math.atan2(-.304,.219)+q['follow']
                pitch=-.286-.025*sin(q['angle'])**2
                t=(f-201)/124
                u=.89*t*t*(3-2*t)+.11*t
                focus=(1-u)*np.array((.54,3.27,1.643))+u*np.array((.693,3.146,1.441))
                lens=42
            R=np.array([[cos(yaw),-sin(yaw),0],[sin(yaw),cos(yaw),0],[0,0,1.]]) @ np.array(
                [[1.,0,0],[0,cos(pitch),-sin(pitch)],[0,sin(pitch),cos(pitch)]])
            norm=lambda x:x/np.linalg.norm(x)
            ahead=norm(focus-cam)
            right=norm(np.cross(ahead,[0,0,1]))
            Q=np.stack([right,np.cross(right,ahead),ahead])
            def disk(pos,r):
                x,y,d=Q@(o+R@pos-cam)
                pix=lens*1920/36
                return (960+pix*x/d,540-pix*y/d,pix*r/(d-r)*np.sqrt(1+(x*x+y*y)/d**2)+8)
            iris=disk([0,-.2,.01],.032)
            dome=disk([0,-.02,.194],.026)
            assert np.linalg.norm(np.array(q['iris'])-iris[:2])<.2,(f,q['iris'],iris)
            files=[image(c,f)]
            if f==78:files.append(S/'51_078_standin.png')
            for file in files:
                r,g,b=np.asarray(Image.open(file),dtype=np.int16).transpose(2,0,1)
                y,x=np.where((g>60)&(g>r+25)&(g>b+15))
                unsafe=np.ones(len(y),bool)
                for cx,cy,radius in (iris,dome):
                    unsafe &= ((x-cx)**2+(y-cy)**2)>radius**2
                if unsafe.any():peaks.append([file.name,int(unsafe.sum()),int(x[unsafe][0]),int(y[unsafe][0])])
        print(c,'green beyond LEDs',len(peaks),peaks[:4])
        assert not peaks

def runtime():
    stamp=datetime.datetime.fromisoformat
    items=[]
    for line in (ROOT/'log/render_logs/codex_gpu.tsv').read_text().splitlines():
        if '\treprise_' not in line:continue
        a,b,status,job,*_=line.split('\t')
        if b=='-':continue
        log=(ROOT/f'scratch/codex_gpu/{job}.log').read_text()
        stats=list((ROOT/'scratch/hybrid'/job/'measure').glob('*.json'))
        peak=int(re.search('peak RSS (\\d+) MB',log)[1])
        vram=float(re.search('peak ([.0-9]+) MiB',log)[1])
        row=dict(job=job,status=status,wall=int((stamp(b)-stamp(a)).total_seconds()),rss_mib=peak,vram_mib=vram)
        for k,suffix in [('beauty',''),('passes','_guides')]:
            use=[x for x in stats if (not x.stem.startswith('contact_')) and x.stem.endswith('_guides')==bool(suffix)]
            row[k]=dict(frames=len(use),seconds=round(sum(load(x)['seconds'] for x in use),2))
        items.append(row)
    print('total wrapper time',sum(d['wall'] for d in items))
    for r in items:
        if r['job'] in {'reprise_a','reprise_b','reprise_f','reprise_f2','reprise_sing','reprise_sing2'}: print(r)
    write(WORK/'jobs.json',items)

def crowd_motion():
    # Publish the same 1080 renders under the shot-local naming convention.
    for c,a,b in [('51a',62,77),('51b',388,438)]:
        for f in range(a,b+1):
            src=image(c,f)
            target=M/f'51/motion/51_{f:03}.png'
            if not target.exists():
                tmp=target.with_suffix('.part')
                shutil.copyfile(src,tmp)
                tmp.replace(target)
            assert target.read_bytes()==src.read_bytes()
    for view in ['51a','51b']:
        before=WORK/'original.json'
        assert load(before)[str((H/view/'ids.json').relative_to(ROOT))]==hashlib.sha256((H/view/'ids.json').read_bytes()).hexdigest()
    exceptions={'assets/gen/blender/m4/hybrid/'+tag+'/guides.json' for tag in ['51a','51b']}
    original=load(WORK/'original.json')
    for name,digest in original.items():
        if name not in exceptions:assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    print('Retained and hash checked',len(original)-2)

def cut_lists():
    shot=hr.SHOTS['51']
    assert shot['frames']==438 and shot['start_frame']==7070
    cuts=[dict(first=a,last=b,edit=shot['start_frame']+a-1,subject=s,plate=c) for c,a,b,s in SEQ]
    doc=dict(fps=24,frames='local inclusive',cuts=cuts,relative_to='assets/gen/blender/m4',
             sources={'51a':'51/motion','sing':'plates/51/sing/motion','51f':'hybrid/51f/beauty','51b':'51/motion'},
             patterns={'51a':'51_{frame:03d}.png','51b':'51_{frame:03d}.png',
                       'sing':'51_{frame:03d}.png','51f':'51f_{frame:03d}.png'})
    frames=[]
    for cut in cuts:
        name=cut['plate']
        for f in range(cut['first'],cut['last']+1):
            path=M/doc['sources'][name]/doc['patterns'][name].format(frame=f)
            assert path.is_file(),path
            frames.append(f)
    assert frames==list(range(1,439))
    for folder in [M/'51',S.parent]:write(folder/'cuts_r2.json',doc)


def manifest():
    # Use all source frames for verification. Restrict live entries to the
    # edit because m4_composite.hybrid_frame resolves picks before cuts.
    hr.TEMP=WORK
    hf.REVIEWED.update({
        '51a':dict(left51=[(1,77)],shawl51=[(1,77)],moustache51=[(1,20),(35,77)],
                   grey51=[(1,38),(47,77)]),
        '51b':dict(moustache51=[(295,438)],grey51=[(295,438)],bob51=[(295,438)])})
    hr.CLIPS.update({'51a':('51',1,77),'51b':('51',295,438),'51f':('51',201,325)})
    # The second beauty used the identical camera and animation. Retain both
    # wrapper calls in the capture record, with the last exposure taking priority.
    path=H/'51f/guides.json'
    guides=load(path)
    cmd='scripts/codex_gpu.sh render reprise_f2 blender/restage_51.py job=reprise_f2 views=51f mode=beauty out=assets/gen/blender/m4/hybrid/51f'
    if cmd not in guides['commands']:guides['commands'].append(cmd)
    write(path,guides)
    first=hr.inspect('51a')
    raw=hr.inspect('51b')
    watch=hr.inspect('51f')
    assert watch['empty_ranges']==[[289,325]]
    watch.update(guests=[],hand=True,face_visibility={},standin=True,
                 mask_note='ID 44 covers the visible double. Chain and dial remain in Blender. Last person pixels at 288.')
    for c in ('51a','51b'):
        v=load(WORK/(c+'.json'))
        assert not v['green'] and not v['clipped']
    # Keep the complete source range of the second reverse with its handle.
    # Face keys for the live edit must be in the edit, never before the cut.
    second=dict(raw,first=326,edit_first=7395,frames=113,
                source_first=295,source_last=438,source_frames=144,source_edit_first=7364,
                head_handle=[295,325])
    info={f:load(ROOT/'scratch/hybrid'/('reprise_b' if f>=388 else 'house51b')/'measure'/f'51b_{f:03}_guides.json') for f in range(326,439)}
    hf.REVIEWED['51b']={n:[(326,438)] for n in second['named_guests']}
    hf.PICKS['51b','bob51']=[376]
    second['face_visibility']={n:hf.schedule('51b',n,info) for n in second['people']}
    second['face_heights_px']={n:max(q['face_px'].get(n,0) for q in info.values()) for n in second['people']}
    second['max_face_px']=max(second['face_heights_px'].values())
    second['max_clear_face_px']=max(info[f]['face_px'][n] for n,t in second['face_visibility'].items()
        for a,b in t['clear'] for f in range(a,b+1))
    write(WORK/'full_51b.json',raw)
    live=H/'manifest.json'
    original=H/'manifest_r1.json'
    if not original.exists():
        assert load(live)==load(WORK/'manifest_before.json')
        shutil.copyfile(live,original)
    active={}
    for k,v in load(live).items():
        if k=='51a':active.update({'51a':first,'51f':watch,'51b':second})
        elif v['shot']!='51':active[k]=v
    for f in range(1,439):
        hits=[k for k,v in active.items() if v['shot']=='51' and v['first']<=f<=v['last']]
        expected=[c for c,a,b,s in SEQ if a<=f<=b and s!='face']
        assert hits==expected
    for tag,clip in active.items():
        if clip['shot']!='51':continue
        for face,d in clip['face_visibility'].items():
            assert sorted(f for a,b in d['clear']+d['hidden'] for f in range(a,b+1))==list(range(clip['first'],clip['last']+1))
    write(live,active)
    print('Active',list(active))


def sheet():
    # Full images only in the four edit rows. All annotation is in the gutters.
    W=864
    w,h=W,W*9//16
    pad,gap=40,16
    width=pad*2+3*w+gap*2
    header=132
    pitch=h+112
    lower=header+pitch*4
    bg='#110f14'
    paper='#fff1d8'
    accent='#f4bd62'
    dim='#d6bbc1'
    canvas=Image.new('RGB',(width,lower+838),bg)
    draw=ImageDraw.Draw(canvas)
    def label(x,y,txt,size,colour=paper,font='Sans',r=False):
        typeface=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+font+'.ttf',size)
        draw.text((x,y),txt,font=typeface,fill=colour,anchor='ra' if r else 'la')
    def place(src,x,y,w,h):
        with Image.open(src) as im:
            canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
    def rule(y):
        draw.line((pad,y,width-pad,y),fill='#71464d',width=2)
    label(pad,23,'51    /    The final chorus',55,paper,'Serif')
    label(width-pad,34,'THE GLASS ROOM      /      REVISION 02      /      24 FPS',25,accent,'SansMono',True)
    label(width-pad,76,'438 frames     •     Edit 7070–7507     •     Local frame numbers below',23,dim,'Sans',True)
    titles=['The first shout','She sings to the probe','The watch crosses the lens','The reply and release']
    lens=['26 mm    /    House left','47 mm    /    Locked clean plate','42 mm    /    Moving over her right shoulder','52 mm    /    Rear booths']
    for j,(c,a,b,_) in enumerate(SEQ):
        top=header+j*pitch
        rule(top)
        label(pad,top+13,c,32,accent,'SansMono-Bold')
        label(pad+135,top+12,titles[j],33,paper,'Serif')
        label(width-pad,top+17,f'{lens[j]}      •      {a:03}–{b:03}      /      {b-a+1} frames',24,dim,'Sans',True)
        for col,(name,f) in enumerate(zip(['FIRST','MIDDLE','LAST'],[a,(a+b)//2,b])):
            x=pad+col*(w+gap)
            label(x,top+63,f'{f:03}    {name}',21,accent,'SansMono')
            place(image(c,f),x,top+94,w,h)
    rule(lower)
    label(pad,lower+21,'sing    /    078',31,accent,'SansMono-Bold')
    label(pad+350,lower+19,'Stand-in and fixed marks',33,paper,'Serif')
    label(width-pad,lower+23,'1920 × 1080     /     Pixels from top left',24,dim,'Sans',True)
    x=pad
    y=lower+85
    standin=S/'51_078_standin.png'
    place(standin,x,y,1264,711)
    x+=1264+gap
    with Image.open(standin) as im:
        canvas.paste(im.crop((485,120,1070,831)),(x,y))
    x+=635
    label(x,y+43,'Placement at 078',32,paper,'Serif')
    q=load(S/'marks.json')['frames']['78']
    for k,(name,pair) in enumerate([('Head',q['pixels']['head']),('Right hand',q['pixels']['right_hand']),
                      ('Chain pivot',q['pin_px']),('Watch centre',q['watch_px']),('Probe iris',q['led_px'])]):
        label(x,y+135+k*66,name,24,dim)
        label(width-pad-26,y+135+k*66,f'{pair[0]:7.2f}    {pair[1]:7.2f}',25,paper,'SansMono',True)
    label(x,y+550,'The watch hangs still in her raised hand.',25,accent)
    label(x,y+600,'The camera holds while the band plays.',25,dim)
    label(x,y+645,'Her take goes over the clean plate.',25,dim)
    canvas.save(REVIEW/'restage_51.jpg',quality=95,subsampling=0)
    canvas.thumbnail((1296,1700))
    canvas.save(WORK/'sheet.jpg',quality=91)

if __name__=='__main__' and 'scan' in sys.argv:scan()
if __name__=='__main__' and 'publish' in sys.argv:
    scan()
    assert load(WORK/'scan.json')['16x9'][0]<=6 and load(WORK/'scan.json')['4x4'][0]<=6
    emitters()
    runtime()
    crowd_motion()
    cut_lists()
    manifest()
    sheet()

