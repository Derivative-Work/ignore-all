"""Build review/m4/hands_fixed.jpg, measure posed joints and check 51a files.
Use with the project Python after club_hybrid.py and hand_audit.py.
"""
from pathlib import Path
import json
from itertools import combinations
from PIL import Image, ImageFont, ImageDraw
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'review/m4/hands_now.jpg'
WORK=ROOT/'scratch/hands'
CUT=ROOT/'assets/gen/blender/m4/hybrid/51a'
LOG=ROOT/'scratch/hybrid/hands_51a/measure'
FRAMES=range(1,62)
BOOTHS=[(i,i+1) for i in range(0,16,2)]
TABLES=[(16,17,18),(19,20,21),(22,23,24)]
# Distinct seat groupings used by gr_club_inserts.house_party, bridge
# and the six guests visible at the start of the exit.
DINERS=[('Watch','Listen'),('Lean','Look'),('Call','Bid'),('Answer','Aside'),
        ('Listen','Call'),('Toast','Applaud'),('Look','Lean'),('Bid','Watch'),
        ('Listen','Toast','Call','Applaud'),('Look','Applaud','Answer'),
        ('Watch','Listen','Toast','Call'),('Call','Look'),('Listen','Bid'),('Applaud','Aside')]

def read(path):
    return json.loads(path.read_text())

def sheet():
    # Pixel windows of the supplied comparison. The bottom of two of the
    # original crops falls exactly at the bottom of the 1080p frame.
    boxes=[(1060,20,400,400),(980,700,400,380),(380,120,400,400),(860,320,400,400)]
    names=['Shawl  /  raised','Shawl  /  lower','Left  /  fist','Navy  /  call']
    inset=[('14',32,(60,480,560,560),'Ivory gloves'),
           ('15a',45,(250,350,900,730),'Cupped hand'),
           ('15b',50,(700,150,700,700),'The pass'),
           ('35',135,(1150,350,600,600),'Applause')]
    source=Image.open(OLD).convert('RGB')
    assert source.size==(1440,1800)
    width=360
    gap=6
    pair=width*2+gap
    step=414
    page=Image.new('RGB',(pair*2+54,step*6+16),'#100b10')
    pen=ImageDraw.Draw(page)
    title=ImageFont.truetype('DejaVuSans.ttf',19)
    label=ImageFont.truetype('DejaVuSansMono.ttf',16)
    for i,(cut,f,(x,y,w,h),name) in enumerate(
            [('51a',f,b,n) for f in (1,40) for b,n in zip(boxes,names)]+inset):
        row,col=divmod(i,4)
        left=18+(i%2)*(pair+18)
        top=10+i//2*step
        path=(CUT/'beauty'/f'51a_{f:03}.png' if cut=='51a' else
              WORK/'reach/hand.png' if cut=='15b' else
              WORK/'front'/cut/'beauty'/f'{cut}_{f:03}.png')
        before=source.crop((col*360,row*720,col*360+360,row*720+360))
        with Image.open(path) as src:
            assert src.size==(1920,1080)
            after=src.crop((x,y,x+w,y+h)).resize((width,width),Image.Resampling.LANCZOS)
        pen.text((left,top+6),f'{cut}  /  {f:03}     {name}',font=title,fill='#fff0dc')
        pen.text((left+width,top+10),'BEFORE',font=label,fill='#cdabb1',anchor='rt')
        pen.text((left+width+gap+12,top+10),'AFTER',font=label,fill='#ffc35f',anchor='lt')
        page.paste(before,(left,top+40))
        page.paste(after,(left+width+gap,top+40))
    page.save(ROOT/'review/m4/hands_fixed.jpg',quality=97,subsampling=0)

def measure(rows):
    worst=max(rows,key=lambda i:rows[i]['wrist'])
    w=[r['wrist'] for r in rows.values()]
    a=np.array([r['curls'] for r in rows.values()])
    thumb=np.array([r['thumb'] for r in rows.values()])
    return dict(hands=len(w),wrist_deg=[min(w),max(w)],worst=worst,
                flexion_deg=dict(zip(('MCP','PIP','DIP'),np.stack((a.min((0,1)),a.max((0,1))),1).tolist())),
                thumb_joint_angles_deg=np.stack((thumb.min(0),thumb.max(0)),1).tolist(),
                backwards=int((a<0).sum()))

def neighbors(data,groups):
    # Test finger shape alone, independent of wrist location, arm and camera.
    # Test equivalent sides as well as opposite hands. Ignore the thumb.
    pairs=sorted({tuple(sorted(pair)) for g in groups for pair in combinations(g,2)})
    total=same=both=0
    max_turn=0
    for frame,actors in data.items():
        shape={a:tuple(np.asarray(h['curls']).tobytes() for h in (v['Left'],v['Right']))
               for a,v in actors.items()}
        if frame-1 in data:
            last=data[frame-1]
            for a,person in actors.items():
                for side,h in person.items():
                    d=np.dot(h['roll_axis'],last[a][side]['roll_axis'])
                    max_turn=max(max_turn,np.degrees(np.arccos(np.clip(d,-1,1))))
        for i,j in pairs:
            total+=1
            same+=int(bool(set(shape[i])&set(shape[j])))
            both+=int(shape[i]==shape[j])
    return dict(neighbour_pairs=len(pairs),comparisons=total,shared_hand=same,shared_pair=both,
                largest_palm_turn_deg=round(float(max_turn),2))

def report():
    results={}
    for shot in ('14','15a','32','33','51'):
        rows=read(WORK/f'crowd{shot}.json')
        data={}
        for key,v in rows.items():
            f,n,s=key.split(':')
            data.setdefault(int(f),{}).setdefault(int(n),{})[s]=v
        results[shot]={**measure(rows),**neighbors(data,BOOTHS[:3] if shot=='32' else BOOTHS+TABLES)}
        if shot!='32':
            results[shot].update(cheeks=sum(1 for v in rows.values() if v.get('cheek')),
                                 table=sum(v.get('table_mm',0)<-1.5 for v in rows.values()),
                                 bowl=sum(v.get('in_bowl',0)>0 for v in rows.values()))
    live={f:{int(k):v for k,v in read(LOG/f'hands_{f:03}.json').items()} for f in FRAMES}
    rendered={f'{f}:{i}:{s}':v for f,frame in live.items() for i,p in frame.items() for s,v in p.items()}
    assert all(rows[key][k]==v[k] for key,v in rendered.items() for k in ('wrist','curls','thumb'))
    results['51a_render']={**measure(rendered),**neighbors(live,BOOTHS+TABLES)}
    stools={}
    for name in sorted({n for g in DINERS for n in g}):
        rows=read(WORK/(name+'.json'))
        for f in range(1,301):
            stools.setdefault(f,{})[name]={s:rows[str(f)+s] for s in ('Left','Right')}
        if name in ('Watch','Applaud'):
            results[name]=dict(clap_intersections=sum(r.get('hits',0) for r in rows.values()),
                               closest_mm=min(r['gap_mm'] for r in rows.values() if 'gap_mm' in r))
    rows={f'{f}:{i}:{s}':v for f,frame in stools.items() for i,p in frame.items() for s,v in p.items()}
    results['inserts']={**measure(rows),**neighbors(stools,DINERS)}
    for name in ('actor5','actor15b','actor51','exit','Owner','Owner reverse'):
        results[name]=measure(read(WORK/(name+'.json')))
    results['actor51']['max_pin_mm']=max(v.get('pin_mm',0) for v in read(WORK/'actor51.json').values())
    service=read(WORK/'exit.json')
    gaps=[service[f'{f}Right']['saucer_mm'] for f in range(17,87)]
    results['exit'].update(saucer_hits=sum(row.get('saucer_hits',0) for row in service.values()),
                           carry_gap_mm=[min(gaps),max(gaps)])
    return results


def validate():
    guide=read(CUT/'guides.json')
    assert guide['local_frames']==list(FRAMES) and guide['frames']==len(FRAMES)
    assert (guide['near_m'],guide['far_m'])==(.81,8.65)
    names={int(k):v for k,v in read(CUT/'ids.json').items()}
    expected={f'51a_{f:03}.png' for f in FRAMES}
    for channel in ('beauty','people','ids','depth'):
        assert {p.name for p in (CUT/channel).glob('*.png')}==expected
    def pixels(channel):
        with Image.open(CUT/channel/key) as im:
            assert im.size==((1280,720) if channel=='depth' else (1920,1080))
            assert im.mode==('RGB' if channel=='beauty' else 'L')
            return np.asarray(im)
    seen=set()
    blocked={}
    green=-255
    durations=[]
    clip=0
    high=0
    for f in FRAMES:
        key=f'51a_{f:03}.png'
        ids=pixels('ids')
        mask=pixels('people')
        assert np.array_equal(255*(ids>0),mask)
        depth=pixels('depth')
        assert depth.max()>depth.min()
        hist=np.bincount(ids.ravel())
        record=read(LOG/f'51a_{f:03}_guides.json')
        assert {names[i]:int(hist[i]) for i in np.flatnonzero(hist) if i}==record['pixels']
        seen.update(i for i in np.flatnonzero(hist) if i)
        if 'blocked' in record:blocked[f]=record['blocked']
        clip+=record['clipped']
        rgb=pixels('beauty')
        green=max(green,int((rgb[:,:,1].astype('int16')-np.maximum(rgb[:,:,0],rgb[:,:,2])).max()))
        beauty=read(LOG/f'51a_{f:03}.json')
        assert beauty['width']==1920 and beauty['spp']==128
        durations.append([beauty['seconds'],record['seconds']])
        high=max(high,record['rss_high_mib'],beauty['rss_high_mib'])
    assert seen==set(names)
    return dict(per_pass=len(FRAMES),names=names,mask_id_mismatches=0,occluded=blocked,
                clipped_people_pixels=clip,max_green_excess=green,peak_mib=high,
                seconds_mean_beauty_and_guides=np.mean(durations,axis=0).round(3).tolist())

if __name__=='__main__':
    sheet()
    checks=dict(poses=report(),passes=validate())
    (WORK/'results.json').write_text(json.dumps(checks,indent=2)+'\n')

