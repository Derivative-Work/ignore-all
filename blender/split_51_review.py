"""Check the split 51f passes. Run with .venv/bin/python -B blender/split_51_review.py.
Use 'snapshot' before rendering to pin the exact reference frames for this run.
Use 'finish' once after rendering to carry over the approved camera foreground.
"""
from pathlib import Path
import sys
import shutil
import struct
import hashlib
import json
import cv2
import numpy as np
from PIL import Image, ImageFont, ImageDraw, PngImagePlugin
import reflection_review as review

ROOT=review.ROOT
BASE=review.NEW.parent
WORK=ROOT/'scratch/51f_split'
FRAMES=range(201,326)
PICKS=(209,241,251,263,281)
REF=review.read(review.TRACK/'clear51_b/track.json')
cv2.setNumThreads(3)


def snapshot():
    WORK.mkdir(parents=True,exist_ok=True)
    sources=[BASE/'guides.json',BASE/'ids.json']
    for channel in ('beauty','depth','ids','people'):
        sources.extend(review.png(BASE/channel,f) for f in FRAMES)
    data={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    with (WORK/'before.json').open('x') as out:
        json.dump(data,out,indent=1)


def img(channel,f):
    path=review.png(BASE/channel,f)
    a=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
    if channel.endswith('depth'):shape=(720,1280)
    elif channel=='people':shape=(1080,1920)
    else:shape=(1080,1920,4 if channel.startswith('screen') else 3)
    assert a is not None and a.shape==shape and a.dtype==np.uint8,path
    return a


def stats(hist):
    count=int(hist.sum())
    return dict(samples=count,mean=round(float(hist@np.arange(len(hist))/count),6),
                p99=int(np.searchsorted(hist.cumsum(),.99*count)),
                max=int(np.flatnonzero(hist)[-1]),above10=int(hist[11:].sum()))


def disk(radius):
    y,x=np.ogrid[-radius:radius+1,-radius:radius+1]
    return np.uint8(x*x+y*y<=radius**2)


def finish():
    """Match standin_review.keep_camera without importing the old room fringe."""
    folder=WORK/'raw_screen'
    folder.mkdir(exist_ok=True)
    counts={}
    for f in FRAMES:
        person=img('people',f)
        if not person.any():continue
        target=review.png(BASE/'screen/beauty',f)
        raw=folder/target.name
        if not raw.exists():
            shutil.copyfile(target,raw.with_suffix('.copy'))
            raw.with_suffix('.copy').replace(raw)
        with Image.open(raw) as src:
            a=np.array(src)
            dpi=src.info['dpi']
        alpha=a[:,:,3].copy()
        inside=(person==255)&(cv2.erode(alpha,disk(2))==255)
        ref=img('beauty',f)[:,:,::-1]
        a[inside,:3]=ref[inside]
        # At one contributing sample (alpha 2), unassociated RGB can
        # magnify noise. Limit this to isolated green specks on the
        # skin/ivory edge, well away from the probe and hanging watch.
        r,g,b=a[:,:,:3].astype(np.int16).transpose(2,0,1)
        fringe=(alpha==2)&(g>60)&(g>r+25)&(g>b+15)&(cv2.dilate(person,disk(4))>0)
        y,x=np.where(fringe)
        for row,col in zip(y,x):
            r0,c0=max(0,row-4),max(0,col-4)
            roi=np.s_[r0:row+5,c0:col+5]
            skin=(person[roi]>0)&(alpha[roi]==255)
            if skin.any():
                a[row,col,:3]=np.median(a[roi][skin,:3],axis=0)
        assert np.array_equal(alpha,a[:,:,3])
        counts[f]=dict(interior=int(inside.sum()),fringe=len(y))
        if not (inside.any() or len(y)):continue
        info=PngImagePlugin.PngInfo()
        data=raw.read_bytes()
        pos=8
        while pos<len(data):
            n,kind=struct.unpack_from('>I4s',data,pos)
            if kind in (b'sRGB',b'gAMA',b'cHRM'):
                info.add(kind,data[pos+8:pos+8+n])
            pos+=n+12
        tmp=target.with_suffix('.part')
        Image.fromarray(a).save(tmp,format='PNG',pnginfo=info,dpi=dpi,compress_level=3)
        tmp.replace(target)
    (WORK/'finish.json').write_text(json.dumps(counts,indent=1)+'\n')
    print('Interior',sum(v['interior'] for v in counts.values()),
          'Fringe',{k:v['fringe'] for k,v in counts.items() if v['fringe']})


def compare(frame,screen):
    old=img('beauty',frame)
    person=img('people',frame)
    rec=REF[str(frame)]
    extra={'person_px':int(cv2.countNonZero(person))}
    if screen:
        rgba=img('screen/beauty',frame)
        new=rgba[:,:,:3].copy()
        a=rgba[:,:,3]
        mask=cv2.erode(a,disk(3))==255
        raw=review.png(WORK/'raw_screen',frame)
        if raw.is_file():
            assert np.array_equal(cv2.imread(str(raw),cv2.IMREAD_UNCHANGED)[:,:,3],a)
            assert not np.any(cv2.absdiff(new,old)[mask&(person==255)])
        depth=img('screen/depth',frame)
        existing=img('depth',frame)
        # A miss behind a foreground object is fine in the old plate only
        # where a previously occluding room surface has been removed.
        nz=depth>0
        extra['depth_changes']=int(((depth!=existing)&nz).sum())
        # The beauty now includes the curved optical window, fitted after
        # the initial guides. Localise differences from the older Z pass.
        y,x=np.nonzero((depth!=existing)&nz)
        cx,cy,_,scale=review.centers(frame,rec)[0]
        extra['depth_changed_away_from_port']=int(
            (np.hypot(1.5*x+.75-cx,1.5*y+.75-cy)>.104*scale+4).sum())
        extra['depth_max_delta']=int(cv2.absdiff(depth,existing)[nz].max())
        extra['depth_new']=int(((existing==0)&nz).sum())
        extra['depth_removed']=int(((existing>0)&~nz).sum())
        extra['depth_equal']=int(((depth==existing)&nz).sum())
        large=cv2.resize(depth,(1920,1080),interpolation=cv2.INTER_NEAREST)
        extra['opaque_no_depth']=int((mask&(cv2.dilate(large,disk(6))==0)).sum())
        extra['depth_no_alpha']=int(((cv2.erode(large,disk(6))>0)&(a==0)).sum())
        extra['person_no_alpha']=int(((cv2.erode(person,disk(3))>0)&(a==0)).sum())
        extra['transparent_px']=int((a==0).sum())
        extra['opaque_px']=int((a==255).sum())
        extra['partial_px']=int(((a>0)&(a<255)).sum())
        assert extra['opaque_px']>0
    else:
        new=img('plate',frame)
        mask=cv2.dilate(person,disk(8))==0
    diff=cv2.absdiff(new,old)
    hist=np.bincount(diff[mask].ravel(),minlength=256)
    # Also count the maximum channel change at each pixel.
    maxdiff=np.maximum(np.maximum(diff[:,:,0],diff[:,:,1]),diff[:,:,2])
    peak=np.bincount(maxdiff[mask],minlength=256)
    extra.update(stats(hist))
    extra['max_channel']=stats(peak)
    if screen:
        new[a==0]=0
    extra['green']=review.green(new[:,:,::-1],frame,rec)
    return hist,peak,extra


def audit(screen,frames=FRAMES):
    h=np.zeros(256,np.int64)
    peak=np.zeros_like(h)
    reports={}
    for f in frames:
        a,b,report=compare(f,screen)
        h+=a
        peak+=b
        reports[f]=report
    summary=dict(absolute_channel=stats(h),peak_channel=stats(peak),
                 worst_frame=max(reports,key=lambda f:reports[f]['mean']),
                 highest_p99=max(r['p99'] for r in reports.values()),
                 green_outside={f:r['green'] for f,r in reports.items() if r['green']},
                 sums={k:sum(r[k] for r in reports.values()) for k in report
                       if k.startswith(('depth_','opaque_no','person_no')) and k!='depth_max_delta'})
    if screen:summary['max_depth_delta']=max(r['depth_max_delta'] for r in reports.values())
    name='screen' if screen else 'plate'
    print(name,summary['absolute_channel'],'max of channels',summary['peak_channel'],
          summary['sums'],'flags',len(summary['green_outside']),flush=True)
    if frames==FRAMES:
        (WORK/(name+'.json')).write_text(json.dumps(dict(summary=summary,frames=reports),indent=1)+'\n')
    return summary


def tracks(screen):
    prefix='s' if screen else 'p'
    shots={}
    minimum={}
    total=depth=0
    peak=0
    for p in sorted(review.TRACK.glob('split51_'+prefix+'*/track.json')):
        name=p.parent.name
        if name.endswith(('_pp','_sp')):continue
        for frame,rec in review.read(p).items():
            f=int(frame)
            meta=p.parent/'measure'/f'51f_{frame}.json'
            if not meta.exists():continue
            for k in ('camera','angle','follow','iris','pin','led','watch','clear_mm'):
                assert rec[k]==REF[frame][k],(f,k,rec[k],REF[frame][k])
            for k,v in rec['clear_mm'].items():
                assert v>0
                minimum[k]=min(minimum.get(k,v),v)
            vis=rec['visibility']
            assert vis['actor']==vis['diffuse']==vis['shadows']==21
            assert vis['camera']==(21 if screen else 0)
            assert vis['glossy']==vis['transmission']==0
            assert vis['props_camera']==vis['timepiece']==vis['reflected']==323
            info=review.read(meta)
            assert info['spp']==128 and info['width']==1920 and info['lens']==42
            shots[f]=info
    assert set(shots)==set(FRAMES)
    counts={}
    for f,info in shots.items():
        total+=info['seconds']
        peak=max(peak,info['rss_high_mib'])
        if screen:
            p=next(review.TRACK.glob(f'split51_s*/measure/51f_{f}_z.json'))
            z=review.read(p)
            depth+=z['seconds']
            for k,v in z['pixels'].items():
                if v:counts.setdefault(k,[]).append(f)
    spans={k:[min(v),max(v),len(v)] for k,v in counts.items()}
    result=dict(frames=len(shots),time=round(total,3),depth_s=round(depth,3),
                rss_high=peak,clearance_mm=minimum,visible=spans)
    print('Screen' if screen else 'Plate',result,flush=True)
    return result


def sheet():
    # The temporary blue backing is confined to this contact sheet.
    w,h=592,333
    margin,space=36,16
    paper=(18,15,23)
    ivory=(247,232,210)
    gold=(246,180,96)
    sheet=Image.new('RGB',(2*margin+w*4+space*3,2231+240+237+margin),paper)
    draw=ImageDraw.Draw(sheet)
    def label(x,y,words,size=23,colour=ivory,bold=False):
        family='DejaVuSans'+('-Bold' if bold else '')
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+family+'.ttf',size)
        draw.text((x,y),words,font=font,fill=colour)
    label(margin,21,'51f   /   The watch',36,ivory,True)
    label(margin+495,31,'Camera visibility     •     201–325     •     24 fps',23,gold)
    for i,text in enumerate(('Existing beauty','Clean plate','Transparent foreground on blue','Foreground depth')):
        label(margin+i*(w+space),92,text,24,ivory,True)
    for j,f in enumerate(PICKS):
        top=141+j*(h+54)
        draw.line((margin,top,sheet.width-margin,top),fill=(92,68,66),width=1)
        label(margin,top+6,f'{f:03}',22,gold,True)
        for i,channel in enumerate(('beauty','plate','screen/beauty','screen/depth')):
            with Image.open(review.png(BASE/channel,f)) as src:
                if i==2:
                    src=Image.alpha_composite(Image.new('RGBA',src.size,(27,51,153,255)),src)
                pic=src.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
            sheet.paste(pic,(margin+i*(w+space),top+38))
    label(margin,2080,'Blue appears in this preview only. The foreground PNGs carry alpha. Depth uses the original inverse Z scale, with the room at 0.',20)
    label(margin,2140,'Behind the sleeve',29,ivory,True)
    label(margin+395,2146,'Beauty above   /   Clean plate below',22,gold)
    for i,f in enumerate((245,251,257,263)):
        x=margin+i*(w+space)
        label(x,2195,str(f),22,gold,True)
        right=Image.open(review.png(BASE/'people',f)).getbbox()[2]
        for j,channel in enumerate(('beauty','plate')):
            with Image.open(review.png(BASE/channel,f)) as src:
                crop=src.crop((right-750,0,right+150,360))
                sheet.paste(crop.resize((w,237),Image.Resampling.LANCZOS),(x,2231+240*j))
    sheet.save(ROOT/'review/m4/51f_plate_screen.jpg',quality=96,subsampling=0)


def main():
    if sys.argv[1:]==['snapshot']:
        return snapshot()
    if sys.argv[1:]==['finish']:
        return finish()
    guide=review.read(BASE/'guides.json')
    assert (guide['near_m'],guide['far_m'])==(.195,6.4)
    results={}
    for mode in ['plate','screen']:
        if sys.argv[1:] and mode not in sys.argv[1:]:continue
        screen=mode=='screen'
        for folder in (('screen/depth','screen/beauty') if screen else ('plate',)):
            expected={review.png(BASE/folder,f) for f in FRAMES}
            assert set((BASE/folder).iterdir())==expected,folder
        results[mode]=dict(render=tracks(screen),metrics=audit(screen))
    if not sys.argv[1:]:
        results['protected']=review.unchanged(WORK)
        results['timing']=review.timing('split51_')
        sheet()
        (WORK/'report.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    main()
