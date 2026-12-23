"""Make the blocking sheets and scan the moving plates with project Python."""
from pathlib import Path
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
PLATES=ROOT/'assets/gen/blender/m4/plates'
REVIEW=ROOT/'review/m4'
AUDIT=ROOT/'scratch/m4p'
SHOTS=['4','5','7','15','15b','23','36','47','51']
TIMING={s['id']:s for s in json.loads((ROOT/'timing/map.json').read_text())['shots']}


def changes_in_second(cells):
    # Compare successive extrema. One complete excursion needs two transitions.
    ref=cells[0].copy()
    slope=np.zeros_like(ref)
    changes=[]
    for level in cells:
        delta=level-ref
        sign=np.sign(delta)
        reversal=(np.abs(delta)>=25)&(sign!=slope)
        slope[reversal]=sign[reversal]
        new=(slope!=0)&(slope==sign)
        ref[new]=level[new]
        changes.append(reversal)
    count=np.array([np.sum(changes[j:j+24],axis=0) for j in range(len(cells))])
    return np.unravel_index(count.argmax(),count.shape),int(count.max())


def scan(take):
    folder=PLATES/take
    files=sorted((folder/'motion').glob('*.png'))
    assert len(files)==TIMING[take]['frames'],(take,len(files))
    greens=[]
    cells=[]
    details=[]
    for f,path in enumerate(files,1):
        assert path.stem==f'{take}_{f:03}'
        with Image.open(path) as im:
            assert im.size==(960,540)
            r,g,b=np.array(im.convert('RGB'),dtype=np.int16).transpose(2,0,1)
            green=(g>60)&(g>r+25)&(g>b+15)
            y,x=np.where(green)
            greens.append([int(x.size),*[int(v) for v in (x.min(),y.min(),x.max(),y.max())]]
                          if x.size else [0])
            grey=np.asarray(im.convert('L'),dtype=np.float32)
            cells.append(grey.reshape(4,135,4,240).mean(axis=(1,3)))
            details.append(grey.reshape(9,60,16,60).mean(axis=(1,3)))
    peak,value=changes_in_second(cells)
    small_peak,small_value=changes_in_second(details)
    metrics=dict(frames=len(files),transitions=value,small_transitions=small_value,small_frame=int(small_peak[0])+1,frame=int(peak[0])+1,
                 tile=[int(i) for i in peak[1:]],green_max=max(g[0] for g in greens))
    print(take,metrics)
    metrics['green_boxes']=greens
    return metrics


def keys(shot):
    folder=PLATES/shot
    entries=[]
    for n,row in json.loads((folder/'marks.json').read_text())['frames'].items():
        stem=f'{shot}_{int(n):03}'
        for suffix in ('','_standin'):
            with Image.open(folder/(stem+suffix+'.png')) as im:
                assert im.size==(1920,1080)
                im.verify()
        angle=row['camera']
        if angle==shot:
            angle='hand' if shot=='15b' else 'blocking'
        entries.append((shot,int(n),angle,row['edit'],folder/(stem+'_standin.png')))
    return entries


def sheet(entries,width,cols,name):
    h=width*9//16
    bar=math.ceil(width*.052)
    font=ImageFont.truetype(str(ROOT/'remotion/public/fonts/Jost-VF.ttf'),round(bar*.66))
    page=Image.new('RGB',(width*cols,(bar+h)*math.ceil(len(entries)/cols)),(21,13,17))
    d=ImageDraw.Draw(page)
    for i,(shot,f,angle,edit,path) in enumerate(entries):
        x=i%cols*width
        y=i//cols*(bar+h)
        with Image.open(path) as im:
            page.paste(im.resize((width,h),Image.Resampling.LANCZOS),(x,y+bar))
        d.text((x+10,y+bar//2),f'{shot}    /    {f:03}      {angle}',font=font,
               fill='#fff1df',anchor='lm')
        d.text((x+width-10,y+bar//2),f'Edit    {edit:04}',font=font,
               fill='#e9b76d',anchor='rm')
    page.save(REVIEW/name,quality=94,subsampling=0)


if __name__=='__main__':
    REVIEW.mkdir(exist_ok=True,parents=True)
    AUDIT.mkdir(exist_ok=True,parents=True)
    combined=[]
    stats={}
    for s in SHOTS:
        entries=keys(s)
        sheet(entries,800,3 if len(entries)>4 else 2,'plates_'+s+'.jpg')
        combined.extend(entries)
        stats[s]=scan(s)
    sheet(combined,528,5,'plates_club.jpg')
    (AUDIT/'picture.json').write_text(json.dumps(stats))

