"""Review-only contact sheet and per-frame statistics for the people look test."""
from datetime import datetime
import json
from pathlib import Path
from functools import lru_cache
from zoneinfo import ZoneInfo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT/'assets/gen/blender/m4/people_test'
REVIEW = ROOT/'review/m4'
FONT = ROOT/'remotion/public/fonts/Jost-VF.ttf'
ROWS = [
    ('14','14   /   032      The house'),
    ('blue','14   /   032      Ivory wrap'),
    ('listen','14   /   032      At the ringside table'),
    ('toast','14   /   032      Red wrap and coupe'),
    ('51','51   /   001      The last chorus'),
    ('owner','05   /   023      The owner'),
    ('hand','15b   /   050      The pass'),
]

@lru_cache(None)
def samples(job):
    lines=(ROOT/'log/render_logs'/('codex_'+job+'_gpu.csv')).read_text().splitlines()
    result=[]
    for row in lines[1:]:
        stamp, _, memory, _ = row.split(',')
        t = datetime.strptime(stamp, '%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=ZoneInfo('America/New_York')).timestamp()
        result.append((t,int(memory.strip().split()[0])))
    return result


def run():
    w,h,header,gap=1152,648,55,6
    page=Image.new("RGB",(w*2+gap,(header+h)*len(ROWS)),'#180f12')
    title,small=(ImageFont.truetype(str(FONT),n) for n in (28,24))
    d=ImageDraw.Draw(page)
    stats=[]
    for row,(name,caption) in enumerate(ROWS):
        y=row*(header+h)
        pair=[]
        for side,variant in enumerate(("before","after")):
            x=side*(w+gap)
            stem=f"{name}_{variant}"
            meta=json.loads((TEST/(stem+'.json')).read_text())
            assert meta['width']==1920 and meta['spp']==128
            meta['peak_gpu_mib']=max(v for t,v in samples(meta['job']) if meta['start']<=t<=meta['end'])
            im=Image.open(TEST/(stem+'.png')).convert('RGB')
            assert im.size==(1920,1080)
            r,g,b=np.asarray(im,dtype=np.int16).transpose(2,0,1)
            green=(g>60)&(g>r+25)&(g>b+15)
            meta['green']=int(green.sum())
            if green.any():
                j,i=np.nonzero(green)
                meta['green_px']=list(map(int,(i.min(),j.min(),i.max(),j.max())))
            pair.append(meta)
            page.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y+header))
            d.text((x+18,y+header//2),caption,font=title,anchor='lm',fill='#fff6e6')
            d.text((x+w-18,y+header//2),('Plate build','Look test')[side],font=small,anchor='rm',fill='#f6c778')
        for key in ('camera','lens'):assert pair[0][key]==pair[1][key],(name,key)
        stats.extend(pair)
    page.save(REVIEW/'people_look.jpg',quality=97,subsampling=0)
    (TEST/'metrics.json').write_text(json.dumps(stats,indent=2)+'\n')
    for m in stats:
        print(m['name'],m['seconds'],m['peak_gpu_mib'],m['rss_mib'],m['green'],m.get('green_px'))

if __name__=='__main__':
    run()
