"""Verify the delivery and make editorial sheets with project Python."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageChops,ImageStat
from club_plate_review import sheet,changes_in_second,keys,PLATES,ROOT,TIMING,SHOTS

HOUSE=PLATES.parent
AUDIT=ROOT/'scratch/m4x'
CROWD=('14','15a','33','51')

def green_box(rgb):
    r,g,b=np.asarray(rgb,dtype=np.int16).transpose(2,0,1)
    y,x=np.where((g>60)&(g>r+25)&(g>b+15))
    return int(x.size),([int(t) for t in (x.min(),y.min(),x.max(),y.max())] if x.size else None)


def scan(s,path,frames,sources=None):
    stats=[]
    last=prev=None
    tiles=[]
    peaks=[]
    for f in frames:
        file=(sources[f] if sources else path/'motion')/f'{s}_{f:03}.png'
        with Image.open(file) as im:
            assert im.size==(960,540)
            rgb=im.convert('RGB')
            y=np.asarray(rgb.convert('L'),dtype=np.float32)
            count,box=green_box(rgb)
            delta=None
            if last is not None and last==f-1:
                diff=ImageChops.difference(prev,rgb)
                delta=sum(ImageStat.Stat(diff).mean)/3
            elif tiles:
                peaks.append(changes_in_second(tiles)[1])
                tiles=[]
            tiles.append(y.reshape(9,60,16,60).mean((1,3)))
            last,prev=f,rgb
            stats.append(dict(f=f,delta=delta,green=count,box=box,mean=float(y.mean())))
    peaks.append(changes_in_second(tiles)[1])
    delta=[a['delta'] for a in stats if a['delta'] is not None]
    summary=dict(count=len(stats),delta_min=min(delta),delta_avg=sum(delta)/len(delta),
                 duplicates=delta.count(0),green=max(a['green'] for a in stats),transitions=max(peaks))
    print(path.name,summary,flush=True)
    return dict(summary=summary,frames=stats)


def run():
    checks={}
    house=[]
    street=[]
    for s in ('5','29','50',*CROWD):
        path=(HOUSE if s in CROWD else PLATES)/s
        frames=list(range(1,TIMING[s]['frames']+1))
        if s=='51':
            manifest=json.loads((path/'cuts.json').read_text())
            cuts=manifest['cuts']
            source={f:HOUSE/manifest['sources'][c['plate']] for c in cuts for f in range(c['first'],c['last']+1)}
            assert list(source)==frames and sum(c['last']-c['first']+1 for c in cuts)==len(frames)
            checks['51_cut']=scan('51',path,frames,source)
            frames=[f for c in cuts if c['subject']=='crowd' for f in range(c['first'],c['last']+1)]
        checks[s]=scan(s,path,frames)
        if s in CROWD:
            entries=[]
            for f in json.loads((path/'camera.json').read_text())['keys']:
                p=path/f'{s}_{f:03}.png'
                with Image.open(p) as im:
                    assert im.size==(1920,1080)
                    im.verify()
                entries.append((s,f,'house',TIMING[s]['start_frame']+f-1,p))
            house.extend(entries)
        else:
            entries=keys(s)
            if s=='29':
                checks['pov']=scan('29',path/'pov',frames)
                choices=json.loads((path/'cuts.json').read_text())['cuts']
                source={f:(path/'pov' if c['plate']=='pov' else path)/'motion'
                        for c in choices for f in range(c['first'],c['last']+1)}
                assert list(source)==frames
                checks['29_cut']=scan(s,path,frames,source)
                for f in (1,20,40,45,101):
                    p=path/'pov'/f'29_{f:03}.png'
                    with Image.open(p) as im:
                        assert im.size==(1920,1080)
                        im.verify()
                    entries.append((s,f,'glasses',TIMING[s]['start_frame']+f-1,p))
                entries.sort(key=lambda e:e[1])
            if s!='5':
                street.extend(entries)
        sheet(entries,768,3,s+'.jpg')
        if s=='5':
            sheet(entries,800,3,'plates_5.jpg')
        for root in ([path,path/'pov'] if s=='29' else [path]):
            for p in root.glob('*.png'):
                with Image.open(p) as im:
                    count,box=green_box(im.convert('RGB'))
                    if count:
                        checks.setdefault('key_green',{})[p.name]=[count,box]
    sheet(house,544,4,'crowd.jpg')
    sheet(street,592,4,'plates_street.jpg')
    edit=[]
    for c in manifest['cuts']:
        f=c['first']
        base=HOUSE/'51' if c['subject']=='crowd' else PLATES/'51'
        suffix='_standin' if c['subject']=='face' else ''
        edit.append(('51',f,c['plate'],c['edit'],base/f'51_{f:03}{suffix}.png'))
    sheet(edit,768,2,'51_cut.jpg')
    sheet([entry for s in SHOTS for entry in keys(s)],528,5,'plates_club.jpg')
    (AUDIT/'final.json').write_text(json.dumps(checks,indent=1))

if __name__=='__main__':
    run()
