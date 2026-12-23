"""Verify delivery sizes and labels, sample wrapper logs and make both review sheets.
.venv/bin/python -B blender/hybrid_review.py
"""
import json, shutil
import re
from pathlib import Path
from datetime import datetime
from collections import Counter
from PIL import Image,ImageFont,ImageDraw
import numpy as np
from people_look_review import ROOT, samples, FONT, REVIEW

OUT=ROOT/'assets/gen/blender/m4/hybrid'
TEMP=ROOT/'scratch/hybrid'
ROWS=[
 ('14',32,'The first shout','m4/people_test2/14'),
 ('15a',45,'At the front table','m4/15a/15a_045'),
 ('33',43,'Across the aisle','m4/33/33_043'),
 ('51a',1,'From the stage','m4/people_test2/51'),
 ('51b',295,'Behind the rail','m4/people_test2/51b'),
 ('35',135,'The audience spot','m3/club_inserts/35_135')]
CHECK=(1,20,40,61)
PAPER='#100b10'
TYPE='#fff6e4'
GOLD='#fbb15c'

def title(draw,xy,text,size=27,fill=TYPE,anchor='lm'):
    draw.text(xy,text,fill,font=ImageFont.truetype(str(FONT),size),anchor=anchor)

def pixels(file,size,mode):
    with Image.open(file) as im:
        assert im.mode==mode and im.size==size,(file,im.size,im.mode)
        return np.array(im)

def light(rgb):
    return rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722

def summary(rgb):
    y=light(rgb)
    red,green,blue=rgb.astype('int16').transpose(2,0,1)
    excess=green-np.maximum(red,blue)
    spill=excess>5
    return dict(mean=round(y.mean(),3),black_pct=round(np.mean(y<=12)*100,3),
                green_pixels=int(spill.sum()),max_green_excess=int(excess.max()))

def stats(name):
    rows=sorted(TEMP.glob('hy_*/measure/'+name+'.json'),key=lambda x:x.stat().st_mtime)
    data=json.loads(rows[-1].read_text())
    mem=[m for t,m in samples(data['job']) if data['start']<=t<=data['end']]
    data['device_mib']=max(mem,default=None)
    return data

def compare():
    w,h=1280,720
    gap,bar=6,60
    page=Image.new('RGB',(w*2+gap,(h+bar)*len(ROWS)),PAPER)
    draw=ImageDraw.Draw(page)
    results={}
    before=OUT/'look/before'
    after=OUT/'look/after'
    for target in (before,after):target.mkdir(exist_ok=True,parents=True)
    for j,(view,f,caption,key) in enumerate(ROWS):
        name=f'{view}_{f:03}'
        source=ROOT/'assets/gen/blender'/(key+'.png')
        old=before/(name+'.png')
        new=after/old.name
        if view=='35':
            # The native HD insert predates the restaging. Keep it separately
            # and compare to the approved 720p frame from the same camera.
            image=Image.open(source)
            assert image.size==(1280,720)
            image.resize((1920,1080),Image.Resampling.LANCZOS).save(old)
            shutil.copyfile(source.parent.parent/'club_inserts_1080'/old.name,
                            before.parent/'35_135_earlier_staging_1080.png')
        else:
            shutil.copyfile(source,old)
        shutil.copyfile(OUT/view/'beauty'/old.name,new)
        y=j*(h+bar)
        data=stats(name)
        results[name]=data
        for i,path in enumerate((old,new)):
            x=i*(w+gap)
            rgb=pixels(path,(1920,1080),'RGB')
            data['before' if i==0 else 'after']=summary(rgb)
            page.paste(Image.fromarray(rgb).resize((w,h),Image.Resampling.LANCZOS),(x,y+bar))
            title(draw,(x+20,y+bar//2),f'{view}   /   {f:03}       {caption}')
            label=('M4_06' if 'people_test2' in key else 'Existing frame') if i==0 else 'House lights down'
            if view=='35' and i==0:label='Current staging   ·   720p enlarged'
            title(draw,(x+w-25,y+bar//2),label,26,GOLD,'rm')
        print(name,data['seconds'],data['before'],data['after'])
    page.save(REVIEW/'house_dark.jpg',quality=95,subsampling=0)
    return results

def contact():
    w,h,bar,gap=768,432,56,5
    page=Image.new('RGB',((w+gap)*4-gap,(h+bar)*len(CHECK)+68),PAPER)
    draw=ImageDraw.Draw(page)
    palette=np.zeros((256,3),'uint8')
    names=json.loads((OUT/'51a/ids.json').read_text())
    swatches=['edac55','b687da','e05854','78a4ed','ba6982','e9bca6',
              'd84c8d','8387cc','d96a34','dfce84','faf1e2','978cb5','d6a1a1','8564e0']
    for key,tone in zip(sorted(map(int,names)),swatches):
        palette[key]=list(bytes.fromhex(tone))
    for i,f in enumerate(CHECK):
        y=i*(h+bar)
        for j,channel in enumerate(('beauty','depth','people','ids')):
            x=j*(w+gap)
            title(draw,(x+14,y+bar//2),f'51a   /   {f:03}',25)
            title(draw,(x+w-19,y+bar//2),['Beauty','Inverse depth','People','Guest IDs    ·    review colours'][j],24,GOLD,'rm')
            frame=Image.open(OUT/'51a'/channel/f'51a_{f:03}.png')
            if j==3:frame=Image.fromarray(palette[np.asarray(frame)])
            page.paste(frame.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y+bar))
    y=page.height-34
    for j,key in enumerate(sorted(map(int,names))):
        x=18+j*min(342,page.width//len(names))
        draw.rounded_rectangle((x,y-12,x+24,y+12),5,fill=tuple(palette[key]))
        title(draw,(x+38,y),str(key)+'   '+names[str(key)],22)
    page.save(REVIEW/'hybrid_51a.jpg',quality=95,subsampling=0)


def audit(view,frames):
    folder=OUT/view
    guide=json.loads((folder/'guides.json').read_text())
    names={int(i):name for i,name in json.loads((folder/'ids.json').read_text()).items()}
    assert len(set(names.values()))==len(names)
    assert frames==guide['local_frames'] and len(frames)==guide['frames']
    assert guide['near_m']<guide['far_m']
    for kind in ('people','beauty','ids','depth'):
        expect={f'{view}_{f:03}.png' for f in frames}
        assert {x.name for x in (folder/kind).glob('*.png')}==expect
    totals=Counter()
    results=[]
    previous=None
    last_ids=None
    last_z=None
    for f in frames:
        name=f'{view}_{f:03}'
        def read(channel):
            return pixels(folder/channel/(name+'.png'),(1280,720) if channel=='depth' else (1920,1080),
                          'RGB' if channel=='beauty' else 'L')
        rgb=read('beauty')
        ids,mask,depth=read('ids'),read('people'),read('depth')
        assert np.array_equal(mask,255*(ids>0))
        assert np.max(depth)>np.min(depth)
        counts={names[i]:int(n) for i,n in enumerate(np.bincount(ids.ravel())) if i and n}
        totals.update(counts)
        data=stats(name)
        qa=stats(name+'_guides')
        assert counts==qa['pixels'] and not qa['clipped'],(name,counts,qa)
        if view=='51a':
            for key in ('left51','moustache51','shawl51'):assert counts[key]>30000
        if view=='14':
            assert qa['coupe']>0 and 'owner' in counts
        if view=='51b':
            assert all(n in counts for n in ('bob51','grey51','moustache51'))
        y=light(rgb)
        data.update(summary(rgb))
        data.update(guide=qa,depth_extrema=[int(depth.min()),int(depth.max())],
                    people_mean=round(y[mask>0].mean(),3),set_mean=round(y[mask==0].mean(),3))
        if previous is not None:
            data['frame_change']=round(abs(y-previous).mean(),4)
            data['label_changes']=int((ids!=last_ids).sum())
            data['depth_changes']=int((depth!=last_z).sum())
            assert data['frame_change']>0
            assert data['label_changes']>0 and data['depth_changes']>0
        previous=y
        last_ids,last_z=ids,depth
        results.append(data)
    assert set(totals)==set(names.values())
    print(view,len(results),len(totals),sum(d['green_pixels'] for d in results),
          sum(d['guide'].get('blocked',0) for d in results))
    return results

def cost(looks,motion):
    """Quote full runs from wall intervals including reposing the actors.
    Exclude diagnostic shade-off rerenders, not PNG/EXR IO."""
    sequence=motion['51a']
    guides=[r['guide'] for r in sequence]
    def rate(rows):
        if len(set(r['job'] for r in rows))==1:
            return (rows[-1]['end']-rows[0]['start']-
                    sum(r.get('qa_s',0) for r in rows[:-1]))/len(rows)
        return np.mean([r['seconds'] for r in rows])
    guide=rate(guides)
    beauty=rate(sequence)
    estimate={}
    def add(group,count,price):
        estimate[group]=dict(frames=count,beauty_s_per_frame=price,
                             beauty_h=count*price/3600,guide_h=count*guide/3600)
    add('crowd',471,beauty)
    add('inserts',748,looks['35_135']['seconds'])
    for group,count in [('owner',837),('hand',299)]:
        add(group,count,json.loads((OUT.parent/'people_test2'/(group+'.json')).read_text())['seconds'])
    return dict(beauty_s=beauty,guide_s=guide,rollout=estimate,
                beauty_h=sum(x['beauty_h'] for x in estimate.values()),
                guide_h=sum(x['guide_h'] for x in estimate.values()))

def main():
    looks=compare()
    motion={cut:audit(cut,frames) for cut,frames in [
        ('51a',list(range(1,62))),('14',[32]),('51b',[295])]}
    contact()
    jobs=[]
    for l in (ROOT/'log/render_logs/codex_gpu.tsv').read_text().splitlines():
        row=l.split('\t')
        if len(row)<6 or row[4]!='blender/club_hybrid.py' or not row[2].isdigit(): continue
        t1,t2=map(datetime.fromisoformat,row[:2])
        log=(ROOT/'scratch/codex_gpu'/(row[3]+'.log')).read_text()
        usage=re.search(r'peak RSS (\d+) MB',log)
        build=re.search(r'^BUILD ([\d.]+)',log,re.MULTILINE)
        jobs.append(dict(name=row[3],seconds=(t2-t1).total_seconds(),exit=int(row[2]),args=row[5],
                         build_s=float(build[1]) if build else None,
                         rss_mib=int(usage[1]) if usage else None,
                         device_mib=max(m for t,m in samples(row[3]))))
    rates=cost(looks,motion)
    print(rates)
    (OUT/'metrics.json').write_text(json.dumps(dict(looks=looks,motion=motion,jobs=jobs,rates=rates),indent=2)+'\n')
if __name__=='__main__':main()

