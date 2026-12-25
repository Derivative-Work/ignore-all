"""Finish and check 51f after the clear51_a and clear51_b beauty jobs.

With project Python, run -B blender/standin_review.py --finish to pin the
camera foreground. Without --finish, only inspect and assemble the review.
No new control passes. The Cycles originals stay in scratch for A/B checks.
"""
import sys, json, shutil, struct
import numpy as np
from PIL import Image, ImageDraw, PngImagePlugin
import reflection_review as rr

ROOT=rr.ROOT
WORK=ROOT/'scratch/51f_clear'
RAW=WORK/'traced'
OLD=ROOT/'archive/m4/51f_beauty_standin_in_glass/beauty'
NEW=rr.NEW
MASK=NEW.parent/'people'
JOBS=('clear51_a','clear51_b')
PROOFS=(265,280,300,310,320,325)
BEFORE=rr.read(rr.TRACK/'glint_finish/track.json')
png=rr.png


def keep_camera(f):
    """Only the pixels owned by ID 44 can differ from the new render.

    Removing an actor's glossy visibility also changes self-reflections in
    buttons, hair and cloth. The approved camera exposure already exists.
    The binary control mask does not own the probe, the watch or its chain.
    """
    RAW.mkdir(exist_ok=True,parents=True)
    target=png(NEW,f)
    raw=png(RAW,f)
    if not raw.exists():
        tmp=raw.with_suffix('.copy')
        shutil.copyfile(target,tmp)
        tmp.replace(raw)
    with Image.open(png(MASK,f)) as mask, Image.open(png(OLD,f)) as old, Image.open(raw) as new:
        assert mask.size==old.size==new.size==(1920,1080)
        assert mask.mode=='L' and old.mode==new.mode=='RGB'
        if not mask.getbbox():
            assert raw.read_bytes()==target.read_bytes()
            return
        assert sum(mask.histogram()[1:255])==0
        joined=Image.composite(old,new,mask)
        # Keep Cycles' colour and resolution chunks across the lossless join.
        info=PngImagePlugin.PngInfo()
        data=raw.read_bytes()
        pos=8
        while pos<len(data):
            n,kind=struct.unpack_from('>I4s',data,pos)
            if kind in (b'sRGB',b'gAMA',b'cHRM'):
                info.add(kind,data[pos+8:pos+8+n])
            pos+=n+12
        tmp=WORK/'camera.png'
        joined.save(tmp,pnginfo=info,dpi=new.info['dpi'],compress_level=3)
        tmp.replace(target)


def region_stats(img):
    return dict(pixels=len(img),absolute_sum=int(img.sum()),peak=int(img.max(initial=0)),
                changed_pixels=int(np.any(img,axis=1).sum()))


def compare(f,track):
    # Partition direct pixels first. Conservative bounds include the rods
    # and space around the moving chain. Compare the remaining set separately.
    mask=np.asarray(Image.open(png(MASK,f)))==255
    assert np.array_equal(mask.astype('uint8')*44,np.asarray(Image.open(png(NEW.parent/'ids',f))))
    a=np.asarray(Image.open(png(OLD,f)),np.int16)
    b=np.asarray(Image.open(png(NEW,f)),np.int16)
    raw=np.asarray(Image.open(png(RAW,f)),np.int16)
    assert a.shape==b.shape==raw.shape==(1080,1920,3)
    direct=np.abs(a[mask]-raw[mask])
    assert not np.any((a!=b)&mask[:,:,None]),f
    assert not np.any((raw!=b)&~mask[:,:,None]),f
    delta=np.abs(a-b)
    yy,xx=np.ogrid[:1080,:1920]
    iris=rr.centers(f,track)[0]
    lens=(xx-iris[0])**2+(yy-iris[1])**2 < (.083*iris[3])**2
    assert not np.any(lens&mask)
    cam,_,rot=rr.optics(f,track)
    x,y,z=rot@(rr.O-cam)
    u,v=960+2240*x/z,540-2240*y/z
    reach=2240*.265/(z-.205)
    probe=(abs(xx-u)<reach)&(abs(yy-v)<1.3*reach)
    wx,wy=track['watch']
    px,py=track['pin']
    # Bounds on the case and chain including shutter travel and the coils.
    w=max(26,.32*np.hypot(wx-px,wy-py))
    clock=(xx>=min(wx,px)-w)&(xx<=max(wx,px)+w)&(yy>=min(wy,py)-w)&(yy<=max(wy,py)+w)
    rest=~(probe|clock|mask|lens)
    return dict(raw_direct=region_stats(direct),final_direct=region_stats(delta[mask]),
                lens=region_stats(delta[lens]),room=region_stats(delta[rest]),
                all_pixels=region_stats(delta.reshape(-1,3)))


def summary(rows):
    result={}
    for area in rows[201]:
        values=[q[area] for q in rows.values()]
        pixels=sum(v['pixels'] for v in values)
        result[area]=dict(pixels=pixels,frames=sum(v['pixels']!=0 for v in values),
            peak=max(v['peak'] for v in values),
            mean_absolute_rgb=sum(v['absolute_sum'] for v in values)/(3*pixels),
            changed_pixels=sum(v['changed_pixels'] for v in values))
    return result


def validate():
    tracks={}
    stats=[]
    # A resume walks and checks every pose before skipping finished PNGs.
    # An interrupted batch has frame measurements but no final track file.
    resumed=rr.read(rr.TRACK/JOBS[-1]/'track.json')
    for job in JOBS:
        jobdir=rr.TRACK/job
        record=rr.read(jobdir/'track.json') if (jobdir/'track.json').exists() else resumed
        for file in sorted((jobdir/'measure').glob('51f_*.json')):
            f=int(file.stem.split('_')[-1])
            stat=rr.read(file)
            assert stat['spp']==128 and stat['width']==1920 and stat['lens']==42
            assert png(NEW,f).is_file()
            take=record[str(f)]
            assert stat['camera']==take['camera']
            assert f not in tracks
            tracks[f]=take
            stats.append(stat)
    assert sorted(tracks)==list(rr.FRAMES)
    clearance={}
    visibility={}
    for f,take in tracks.items():
        prior=BEFORE[str(f)]
        assert all(take[k]==v for k,v in prior.items()),f
        for k,v in take['clear_mm'].items():
            assert v>0
            clearance[k]=min(v,clearance.get(k,v))
        flags=take['visibility']
        assert flags['actor']==flags['camera']==21
        assert flags['timepiece']==flags['reflected']==323
        assert flags['glossy']==flags['transmission']==0
        visibility[f]=flags
    return dict(visibility=visibility,clearance_mm=clearance,
                frame_seconds=sum(s['seconds'] for s in stats),
                rss_mib=max(s['rss_high_mib'] for s in stats),jobs=rr.timing('clear51_'))


def inspect_sequence(start):
    """Twenty-five views of the window, shell and watch per page."""
    out=Image.new('RGB',(5*282,5*198),'#100e13')
    for f in range(start,start+25):
        rec=BEFORE[str(f)]
        u,v,_,scale=rr.centers(f,rec)[0]
        cam,_,q=rr.optics(f,rec)
        x,y,z=q@(rr.O-cam)
        px,py=960+2240*x/z,540-2240*y/z
        wx,wy=rec['watch']
        span=.21*np.hypot(wx-rec['pin'][0],wy-rec['pin'][1])
        i,j=(f-start)%5,(f-start)//5
        with Image.open(png(NEW,f)) as im:
            def inset(cx,cy,half,w,dx,dy):
                crop=im.crop((cx-half,cy-half,cx+half,cy+half))
                out.paste(crop.resize((w,w),Image.Resampling.LANCZOS),(282*i+dx,198*j+dy))
            inset(u,v,.093*scale,182,0,0)
            inset(px,py,.24*2240/z,90,185,0)
            inset(wx,wy,span,90,185,92)
        ImageDraw.Draw(out).text((282*i+4,198*j+182),str(f),fill='#ffd97b')
    out.save(WORK/f'views_{start}.jpg',quality=96,subsampling=0)


def sheet():
    notes={265:'The sleeve stays in the camera view only.',
           280:'The curtain replaces the jacket on the left.',
           300:'The chain crosses the dark window.',
           310:'The gold back catches the stage light.',
           320:'The chain loops remain visible.',
           325:'The glass shows the room and the chain.'}
    rr.sheet(proofs=PROOFS,before=OLD,title='The watch and the cleared window',notes=notes,
             dest=ROOT/'review/m4/51f_no_standin.jpg',work=WORK,source='M4_19')


def run(finish):
    result=validate()
    result['protected']=rr.unchanged(WORK)
    comparisons={}
    for f in rr.FRAMES:
        if finish:keep_camera(f)
        comparisons[f]=compare(f,BEFORE[str(f)])
        if f%25==0:
            inspect_sequence(f-24)
            print('Verified through',f,flush=True)
    result['rgb']=summary(comparisons)
    print('RGB comparison',result['rgb'],flush=True)
    (WORK/'frames.json').write_text(json.dumps(comparisons,indent=2)+'\n')
    sheet()
    result['old']=rr.scan(OLD,BEFORE)
    result['new']=rr.scan(NEW,BEFORE)
    # Repeat m4_19's glint test with its original no-reflection baseline.
    # Separately isolate any glints new to this revision.
    result['glints']=rr.additions(low=8,bright=33)
    result['new_glints']=rr.additions(low=8,bright=33,before_dir=OLD)
    result['bright']=rr.additions()
    (WORK/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Unclassified green',sum(q['unexplained'] for q in result['new']['green_outside'].values()))
    print('Render',result['frame_seconds'],'peak RSS',result['rss_mib'],'clearance',result['clearance_mm'])


if __name__=='__main__':
    if '--sheet' in sys.argv:sheet()
    else:run('--finish' in sys.argv)

