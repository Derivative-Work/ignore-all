"""Audit rendered hybrid clips and build the delivery manifest and sheet.
.venv/bin/python -B blender/hybrid_review.py [clip ...]  # subsets audit only
"""
from pathlib import Path
import sys,json
from collections import Counter
from hybrid_faces import REFERENCE,schedule,runs
from PIL import Image,ImageDraw,ImageFont
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/gen/blender/m4/hybrid'
TEMP=ROOT/'scratch/house_review'
TEMP.mkdir(exist_ok=True)
def load(p):return json.loads(p.read_text())
def write(p,v):
    temp=p.with_suffix('.part')
    temp.write_text(json.dumps(v,indent=2)+'\n')
    temp.replace(p)

SHOTS={r['id']:r for r in load(ROOT/'timing/map.json')['shots']}
CLIPS={s:(s,1,SHOTS[s]['frames']) for s in '3 5 6 7 14 15b 15a 22 25 32 33 35 54 55'.split()}
watch=iter(('51c','51d','51e'))
for cut in load(OUT.parent/'plates/51/cuts.json')['cuts']:
    if cut['subject'] in ('watch','crowd'):
        name=next(watch) if cut['subject']=='watch' else cut['plate']
        CLIPS[name]=('51',cut['first'],cut['last'])
ORDER=sorted(CLIPS,key=lambda c:SHOTS[CLIPS[c][0]]['start_frame']+CLIPS[c][1])
assert sum(b-a+1 for _,a,b in CLIPS.values())==2355

def inspect(clip):
    s,a,b=CLIPS[clip]
    start=SHOTS[s]['start_frame']
    folder=OUT/clip
    idx=load(folder/'ids.json')
    cuts=load(folder/'guides.json')
    frames=list(range(a,b+1))
    assert cuts['local_frames']==frames and cuts['frames']==len(frames)
    names=[f'{clip}_{f:03}.png' for f in frames]
    for sub in ['beauty','depth','people','ids']:
        assert sorted(p.name for p in (folder/sub).glob('*.png'))==names,(clip,sub)
    raw={int(k):n for k,n in idx.items()}
    assert len(set(idx.values()))==len(idx)
    coverage=Counter()
    hz={}
    sums=Counter()
    empty=[]
    green=[]
    peak=0
    frame_h={}
    measurements={}
    logs={}
    # A later partial pass supersedes just the frames it measured.
    for command in cuts['commands']:
        job=command.split()[2]
        for p in (ROOT/'scratch/hybrid'/job/'measure').glob(clip+'_*.json'):
            logs[p.name]=p
    if clip=='15a' and '15a_001.json' not in logs:
        for p in (ROOT/'scratch/hybrid/house15a33/measure').glob('15a_???.json'):
            logs[p.name]=p
    green_boxes={}
    landmarks=0
    for f,name in zip(frames,names):
        def read(sub,size,mode):
            with Image.open(folder/sub/name) as im:
                assert im.size==size and im.mode==mode,(name,sub,im.mode,im.size)
                return np.asarray(im)
        rgb=read('beauty',(1920,1080),'RGB')
        ids=read('ids',(1920,1080),'L')
        people=read('people',(1920,1080),'L')
        depth=read('depth',(1280,720),'L')
        assert depth.max()>0 and np.array_equal(people,(ids>0)*255),name
        # Screen for saturated green, including pixels outside the people.
        r,g,bv=rgb.transpose(2,0,1)
        excess=g.astype('int16')-np.maximum(r,bv)
        suspect=(excess>18)&(g>=64)
        if suspect.any():green.append((f,int(suspect.sum()),int(suspect[ids>0].sum())))
        if suspect.any():
            yy,xx=np.nonzero(suspect)
            green_boxes[f]=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)]
        count=np.bincount(ids.ravel())
        visible={raw[int(i)]:int(count[i]) for i in np.flatnonzero(count) if i}
        coverage.update(visible)
        if not visible:empty.append(f)
        beauty=load(logs[name[:-4]+'.json'])
        masks=load(logs[name[:-4]+'_guides.json'])
        assert masks['pixels']==visible and beauty['width']==1920 and beauty['spp']==128,name
        measurements[f]=masks
        landmarks+=sum(masks.get('portraits',{}).get('owner',{}).get('zones',[])[1:])
        for actor,h in masks['face_px'].items():
            if actor=='owner':continue
            if h>hz.get(actor,0):hz[actor]=h;frame_h[actor]=f
        peak=max(peak,beauty['rss_high_mib'],masks['rss_high_mib'])
        sums.update(beauty_s=beauty['seconds'],passes_s=masks['seconds'],clipped=masks['clipped'],
                    blocked=masks.get('blocked',0),qa_s=masks.get('qa_s',0))
    assert set(coverage)==set(idx.values()),(clip,idx,coverage)
    tallest=max(hz.values(),default=0)
    actors=list(idx.values())
    result=dict(shot=s,clip=clip,first=a,last=b,frames=len(frames),edit_first=start+a-1,edit_last=start+b-1,
                people=actors,guests=[p for p in actors if p not in ('owner','hypnotist_hand')],
                owner='owner' in actors,hand='hypnotist_hand' in actors,max_face_px=tallest,
                under_40_px=tallest<40,face_heights_px=hz,empty_local_frames=empty)
    faces={n:schedule(clip,n,measurements) for n in actors if n!='hypnotist_hand'}
    clear_h=max((measurements[f]['face_px'][n] for n,sc in faces.items()
                 for x,y in sc['clear'] for f in range(x,y+1)),default=0)
    result.update(named_guests=[n for n in REFERENCE if n in actors],
                  face_visibility=faces,visibility_units='Inclusive local frame ranges. One keyframe per clear range. Boxes in 1920x1080 pixels, top left origin, exclusive right and bottom.',
                  max_clear_face_px=clear_h,no_clear_faces=not clear_h,
                  small_or_hidden=clear_h<40,empty_ranges=runs(empty))
    details=dict(result,owner_feature_pixels=landmarks,green_boxes=green_boxes,**sums,peak_mib=peak,green=green,face_peak_frame=frame_h,coverage=coverage)
    write(TEMP/(clip+'.json'),details)
    print(clip,len(frames),tallest,clear_h,'empty',len(empty),'green',len(green),'peak',peak,'clipped',sums['clipped'],'owner',landmarks,flush=True)
    return result


def sheet(manifest):
    width,height=800,450
    gap=12
    pitch=height+65
    edge=26
    canvas=Image.new('RGB',(3*width+gap*2+edge*2,edge*2+pitch*len(ORDER)+60),'#100b10')
    d=ImageDraw.Draw(canvas)
    font=lambda size,face='':ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+face+'.ttf',size)
    title,body,nums=font(32,'-Bold'),font(24),font(22,'Mono')
    cream,honey,rose='#f7e8d5','#ffbf64','#d7afb2'
    def label(x,y,t,col=cream,ft=body):
        d.text((x,y),t,col,font=ft,anchor='lm')
    def cell(i,y,p,title,crop=None,color=cream):
        x=edge+i*(width+gap)
        label(x,y+25,title,color)
        with Image.open(p) as im:
            if crop:im=im.crop(crop)
            canvas.paste(im.convert('RGB').resize((width,height),Image.Resampling.LANCZOS),(x,y+50))
    label(edge,edge+17,'THE GLASS ROOM     /     HYBRID',cream,title)
    label(edge+960,edge+17,'19 camera stretches     /     2,355 frames     /     local numbering     /     24 fps',honey)
    y=edge+60
    for clip in ORDER:
        m=manifest[clip]
        a,b=m['first'],m['last']
        for i,f in enumerate([a,(a+b)//2,b]):
            label_text=[f"{clip}     /     {a:03} – {b:03}",'MIDDLE','LAST'][i]
            cell(i,y,OUT/clip/'beauty'/f'{clip}_{f:03}.png',label_text,color=honey if not i else cream)
            label(edge+i*(width+gap)+width-56,y+25,f'{f:03}',honey,nums)
        y+=pitch
    canvas.save(ROOT/'review/m4/hybrid_all.jpg',quality=94,subsampling=0)

if __name__=='__main__':
    clips=sys.argv[1:] or ORDER
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=4) as pool:
        manifest=dict(zip(clips,pool.map(inspect,clips)))
    named={}
    inverse={}
    for c in clips:
        for i,n in load(OUT/c/'ids.json').items():
            assert named.setdefault(i,n)==n and inverse.setdefault(n,i)==i,(c,i,n,named[i])
    if not sys.argv[1:]:
        write(OUT/'manifest.json',manifest)
        sheet(manifest)

