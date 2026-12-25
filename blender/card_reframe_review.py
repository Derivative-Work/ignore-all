"""Validate the M5 camera changes and make the card overlays.
Run card_projection.py with out=scratch/m5/reframe_qa/after first.
The before directory holds the corresponding original-camera measurements.
Pass shot numbers as arguments to review only those shots.
"""
from pathlib import Path
import argparse
import datetime
import json
import re
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'scratch/m5/reframe'
QA = OUT.with_name('reframe_qa')
NUM = {17:118, 18:120, 37:84, 45:145, 46:63}
FRONT = {**NUM, 18:72}
TITLES = {17:"The approach",18:"The door opens",37:"Tonight in Town",45:"The pneumatic tube",46:"The reply"}
EXTRA = {17:(59,85,95),18:(4,9,20),37:(51,),45:(52,104),46:()}
CUES = {17:{55:"Stop",78:"Tilt",95:"Read"},18:{20:"Open",48:"Fill"},
        37:{51:"ACT"},
        45:{25:"Carrier in",36:"Lever",43:"Whoosh",52:"Flight",58:"Gone"},
        46:{30:"Dim",52:"One third"}}
BORDER = (18,15,21)
TEXT = (244,230,214)
YELLOW = (255,226,51)
PINK = (250,69,195)
MUTED = (194,172,166)
cv2.setNumThreads(3)


def read_frames(shot, phase):
    file = QA/phase/f"{shot}.json"
    return {int(k):v for k,v in json.loads(file.read_text()).items()}


def measure_green(im, row):
    # Same 8-bit threshold as the M3 motion review, before drawing the guides.
    b,g,r = im.astype(np.int16).transpose(2,0,1)
    y,x = np.where((g>60)&(g>r+25)&(g>b+15))
    x, y = 3*x+1.5, 3*y+1.5
    outside = np.ones(len(x),bool)
    for kind in ('led','halo','iris','probe'):
        for name,(l,t,ri,bo) in row['bounds'].get(kind,{}).items():
            if kind=='probe' and name!='probe.shell':continue
            outside &= (x<l-6)|(x>ri+6)|(y<t-6)|(y>bo+6)
    extra = np.column_stack((x[outside],y[outside])).tolist()
    return len(x),extra


def check_board(im, frame, letter_count):
    # Every changeable letter is a separate object. Confirm both framing
    # and a bright stroke in the render, even for the narrowest letters.
    bounds = frame['bounds']
    letters = list(bounds['letter'].values())
    assert len(letters) == letter_count
    assert sum(name.startswith('Mitre plate') for name in bounds['board']) == 4
    for l,t,r,b in letters + list(bounds['board'].values()):
        assert 0 < l < r < 1920 and 0 < t < b < 1080
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    peaks = [int(gray[int(t/3):int(b/3)+1, int(l/3):int(r/3)+1].max()) for l,t,r,b in letters]
    assert min(peaks) > 110, min(peaks)
    return dict(letter_gap=frame['gaps']['letter'][0],
                min_height_360=min(b-t for l,t,r,b in letters)/3,
                faintest_peak=min(peaks))


def audit(shot):
    new = OUT/str(shot)
    old = ROOT/{37:'scratch/ht/motion',45:'scratch/cp/motion_fix/45'}.get(shot,'scratch/m3motion_r5')
    expected = set()
    original, revised = (read_frames(shot, v) for v in ('before','after'))
    if shot==37:
        board = json.loads((ROOT/'config/signs.json').read_text())['booking_board']
        lines = [board['heading'], *board['venues']] + [board['act']] * len(board['venues'])
        letter_count = sum(len(line.replace(' ', '')) for line in lines)
    rows, masks, gaps, changes = {}, [], [], []
    for f in range(1, NUM[shot]+1):
        name = f'{shot}_{f:03}'
        r = revised[f]
        row = {}
        for path,mode,record in [(new,'new',r),(old,'old',original[f])]:
            file = path/(name+'.png')
            im = cv2.imread(str(file),cv2.IMREAD_UNCHANGED)
            assert im.shape==(360,640,3) and im.dtype==np.uint8, file
            row[mode],row[mode+'_extras'] = measure_green(im, record)
            if mode=='new':
                expected.add(file)
                if shot==37:
                    row.update(check_board(im, r, letter_count))
            if shot==18:
                mask = path/(name+'_mask.png')
                a = cv2.imread(str(mask),cv2.IMREAD_UNCHANGED)
                assert a.shape==(360,640) and a.dtype==np.uint8, mask
                if mode=='new':
                    expected.add(mask)
                    masks.append(float(a.mean()/255))
                    final_mask = a
                else:
                    changes.append(int(cv2.absdiff(final_mask,a).max()))
        if f<=FRONT[shot] and r['gaps']:
            d,k,obj = min((dist,k,obj) for k,(dist,obj) in r['gaps'].items())
            row.update(px=d,kind=k,part=obj)
            gaps.append((d,f,obj))
        if shot!=45:
            for key in ('location','rotation'):
                assert original[f][key] == r[key]
        rows[f] = row
    assert set(new.iterdir())==expected
    worst = min(gaps)
    summary = dict(frames=len(rows),minimum=worst,
                   tied=[f for d,f,o in gaps if d==worst[0]],
                   intrusions=[f for d,f,o in gaps if d<=0])
    for mode in ('old','new'):
        summary[mode]=dict(peak=max(v[mode] for v in rows.values()),
                           outside_probe=sum(len(v[mode+'_extras']) for v in rows.values()),
                           frames=sum(v[mode]>0 for v in rows.values()))
    if masks:
        assert min(np.diff(masks))>=-1e-4 and max(changes[35:])==0
        summary.update(mask_count=len(masks),fully_open=masks.index(1)+1,
                       last_changed_mask=max(f for f,d in enumerate(changes,1) if d))
    if shot==37:
        summary.update(min_letter_gap=min(r['letter_gap'] for r in rows.values()),
                       min_height_360=min(r['min_height_360'] for r in rows.values()))
    print(shot,summary)
    (QA/f'{shot}_frames.json').write_text(json.dumps(dict(summary=summary,frames=rows),indent=2))
    return rows,summary


def sheet(shot, rows, summary):
    left = shot in (17,18)
    card = (84,64,864,399) if left else (1056,64,1836,478)
    clear = (0,0,894,429) if left else (1026,0,1920,508)
    if shot==37:
        card = (1356,64,1836,399)
        clear = (1326,0,1920,429)
    picks = sorted({1,NUM[shot],*range(6,NUM[shot]+1,6),*EXTRA[shot]})
    cols = 4
    assert len(picks)%cols==0
    w,h = 640,360
    paper = Image.new('RGB',(4*(w+14)+42,158+(h+56)*(len(picks)//cols)),BORDER)
    draw = ImageDraw.Draw(paper)
    def write(x,y,t,sz,ink=TEXT,bold=False,anchor="lt"):
        font = 'DejaVuSans'+('-Bold' if bold else '')+'.ttf'
        face = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+font,sz)
        draw.text((x,y),t,font=face,fill=ink,anchor=anchor)
    def key(x,rect,ink,label):
        l,t,r,b=rect
        draw.rectangle([x,92,x+30,111],outline=ink,width=2)
        write(x+44,92,f'{label}     x {l}–{r}    y {t}–{b}',22)
    gap,frame,obj = summary['minimum']
    write(28,26,f'{shot}   /   {TITLES[shot]}',40,bold=True)
    write(paper.width-26,34,f'Minimum clearance    {gap:.1f} px    /    frame {frame:03}',28,YELLOW,True,"rt")
    key(28,card,YELLOW,'Card 11b' if shot==37 else 'Card 5' if left else 'Card 14')
    key(640,clear,PINK,'Keep clear')
    write(paper.width-26,93,'Local frames    •    Measurements at 1920 × 1080    •    '+('Card through 072' if shot==18 else 'Full shot'),22,MUTED,anchor='rt')
    for j,f in enumerate(picks):
        x = 28+(j%cols)*(w+14)
        y = 148+(j//cols)*(h+56)
        with Image.open(OUT/str(shot)/f'{shot}_{f:03}.png') as src:
            pic = src.convert('RGB')
        if f<=FRONT[shot]:
            box = ImageDraw.Draw(pic,'RGBA')
            for rect,ink,alpha,stroke in [(clear,PINK,0,1),(card,YELLOW,45,2)]:
                edges = tuple(min((w if i%2==0 else h)-1,round(v/3)) for i,v in enumerate(rect))
                box.rectangle(edges,outline=ink+(255,),width=stroke,fill=ink+(alpha,))
        paper.paste(pic,(x,y))
        write(x+1,y+h+12,f'{shot}   /   {f:03}      '+CUES[shot].get(f,''),21,TEXT,True)
        desc = 'After cut to photos' if f>FRONT[shot] else 'Clear of frame'
        if 'px' in rows[f]:
            desc = f"{rows[f]['px']:.1f} px"
        write(x+w-3,y+h+12,desc,21,YELLOW if f==frame else MUTED,anchor='rt')
    paper.save(OUT/f'{shot}_box.jpg',quality=96,subsampling=0)
    paper.thumbnail((1050,1250))
    paper.save(QA/f'{shot}_small.jpg',quality=92,subsampling=0)


def times():
    records=[]
    for line in (ROOT/'log/render_logs/codex_gpu.tsv').read_text().splitlines():
        if '\tm5rf_' not in line:continue
        a,b,status,job,*rest=line.split('\t')
        if b=='-':continue
        dt = datetime.datetime.fromisoformat
        log = (ROOT/'scratch/codex_gpu'/f'{job}.log').read_text()
        records.append(dict(job=job,elapsed=(dt(b)-dt(a)).total_seconds(),status=status,
                            peak_rss_mb=int(re.search(r'peak RSS (\d+) MB',log)[1]),
                            vram_mib=float(re.search(r'peak ([.0-9]+) MiB',log)[1]),
                            frames=len(re.findall(r'^Rendered ',log,flags=re.M))))
    (QA/'timing.json').write_text(json.dumps(records,indent=2))
    print(records)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shots', nargs='*', type=int, metavar='SHOT')
    for n in parser.parse_args().shots or NUM:
        sheet(n,*audit(n))
    times()
