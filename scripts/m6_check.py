"""Check M6 render recipes against the unscaled M5 sources.
Run .venv/bin/python -I scripts/m6_check.py after CHECK=1 scripts/m6_renders.sh all.
Optionally select shots or override the local frame with shot:frame, e.g. 18 39:68.
Use --test after TEST=1 for contact sheets, measurements and the time budget.
Use --plates (or --plates --test) for the separate moving plate group.
"""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / 'review/m6'
OLD = json.loads((ROOT/'timing/m5_animatic_sources.json').read_text())['shots']  # the approved previews (M5)
SCRATCH = ROOT / 'scratch'
BG, INK, DIM, GOLD = '#151215', '#fff2dc', '#c2afb1', '#ffca68'


def recipes():
    rows = subprocess.check_output([ROOT/'scripts/m6_renders.sh', '--list'], text=True)
    jobs = {}
    for row in rows.splitlines():
        s, n, script, size, preview, final, *flags = row.split()
        count = int(n)
        assert s not in jobs and count == (72 if s == '18' else OLD[s]['frames']), row
        jobs[s] = dict(shot=s, source=OLD[s]['source'], frames=range(1,count+1),
                       n=count, mid=(count+1)//2, script=script, size=tuple(map(int, size.split('x'))),
                       preview=int(preview), final=int(final), flags=flags)
    return jobs


def plate_recipes():
    rows = subprocess.check_output([ROOT/'scripts/m6_renders.sh','--list-plates'], text=True)
    jobs = {}
    plates = Path('assets/gen/blender/m4/plates')
    cuts = json.loads((ROOT/plates/'29/cuts.json').read_text())['cuts']
    for row in rows.splitlines():
        name, s, folder, ranges, script, final, *flags = row.split()
        frames = []
        for span in ranges.split(','):
            a,b = map(int,span.split(':'))
            frames.extend(range(a,b+1))
        if s == '29':
            camera = 'pov' if folder.startswith('pov/') else '29'
            expected = [f for cut in cuts if cut['plate']==camera
                        for f in range(cut['first'],cut['last']+1)]
        else:
            expected = list(range(1,OLD[s]['frames']+1))
        assert frames==expected and name not in jobs, row
        jobs[name] = dict(shot=s, source=str(plates/s/folder), frames=frames, n=len(frames),
                          mid=(frames[0]+frames[-1])//2, script=script, size=(960,540),
                          preview=32, final=int(final), flags=['mode=m6',*flags],
                          check_flags=[] if folder=='motion_r2' else ['warmup=128'])
    return jobs


def frame(folder, s, f):
    return folder/f'{s}_{f:03}.png'


def read(path, size, mode='RGB'):
    with Image.open(path) as im:
        if im.size != size or im.mode != mode:
            raise ValueError(f'{path}: expected {size} {mode}, got {im.size} {im.mode}')
        return im.copy()


def caption(page, x, y, text, pt=22, color=INK, bold=False):
    name = 'DejaVuSans-Bold' if bold else 'DejaVuSans'
    font = ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{name}.ttf', pt)
    ImageDraw.Draw(page).text((x, y), text, font=font, fill=color, anchor='lt')


def table(path, rows):
    with path.open('w', newline='') as file:
        out = csv.DictWriter(file, fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)


def plate_metadata(path, job, f, spp):
    # Blender stamps the local frame, camera and Cycles count on every PNG.
    ref = frame(ROOT/job['source'], job['shot'], f)
    with Image.open(ref) as old, Image.open(path) as new:
        for im,count in ((old,job['preview']), (new,spp)):
            if (int(im.text['Frame']) != f or im.text['Camera'] != old.text['Camera']
                    or int(im.text['cycles.ViewLayer.samples']) != count):
                raise ValueError(f'Frame, camera or sample count mismatch on {im.filename}')
        return new.text['Camera']


def compare(s, f, job, mask=False):
    old = frame(ROOT/job['source'], job['shot'], f)
    new = frame(SCRATCH/'m6check'/s, job['shot'], f)
    def pixels(path):
        if mask:
            return read(path.with_name(path.stem+'_mask.png'), job['size'], 'L').convert('RGB')
        return read(path, job['size'])
    a,b = pixels(old),pixels(new)
    d = np.abs(np.asarray(a, dtype=np.int16)-np.asarray(b, dtype=np.int16))
    peak = d.max(axis=2)
    stats = dict(shot=s, frame=f, mean=float(d.mean()), pct_over_24=float(100*(peak>24).mean()),
                 max_channel=int(peak.max()), source=job['source'], size='x'.join(map(str,job['size'])),
                 samples=job['preview'], script=job['script'], flags=' '.join(job['flags']))
    if 'check_flags' in job:
        stats['flags'] = ' '.join(job['flags']+job['check_flags'])
        stats['camera'] = plate_metadata(new, job, f, job['preview'])
    diff = Image.fromarray(np.minimum(d*4,255).astype(np.uint8))
    return stats, [im.resize((640,360), Image.Resampling.LANCZOS) for im in (a,b,diff)]


def checks(jobs, requests, plates=False):
    results = []
    for req in requests or jobs:
        shot, _, number = req.removeprefix('s').partition(':')
        job = jobs[shot]
        f = int(number) if number else job['mid']
        if f not in job['frames']:
            raise ValueError(req)
        results.append(compare(shot, f, job))
        if shot == '18':
            print('Door matte', compare(shot, f, job, True)[0])
    results.sort(key=lambda x: (-x[0]['mean'], -x[0]['pct_over_24']))
    print('shot frame mean_8bit pct_over_24 max  source')
    for row,_ in results:
        print('{shot:>4}  {frame:03}   {mean:8.5f}  {pct_over_24:9.5f} {max_channel:3}  {source}'.format(**row))
    tag = 'check' if not requests else 'check_selected'
    if plates:
        tag = 'plates_'+tag
    table(REVIEW/f'{tag}.csv', [r for r,_ in results])
    # Keep preview detail on the pages. The overview is for finding outliers.
    pages = []
    step = len(results) if plates else 7
    for off in range(0,len(results),step):
        part = results[off:off+step]
        page = Image.new('RGB',(1984,124+len(part)*416),BG)
        title = 'Moving plate checks' if plates else 'Camera and scene checks'
        caption(page,20,16,'M6    /    '+title,32,INK,True)
        caption(page,1630,23,f'Sorted by mean    •    {off//7+1:02}',21,DIM)
        reference = 'Approved M4 plate' if plates else 'Approved M5 preview'
        for i,title in enumerate((reference,'M6 at preview settings','Absolute difference   ×4')):
            caption(page,20+i*652,71,title,23,GOLD,True)
        for i,(r,images) in enumerate(part):
            y = 112+i*416
            caption(page,20,y,'{shot}   /   {frame:03}       {size}   •   {samples} spp'.format(**r),21,INK,True)
            caption(page,1324,y,'Mean  {mean:.5f}       {pct_over_24:.5f}% over 24'.format(**r),21)
            for j,pic in enumerate(images):
                page.paste(pic,(20+652*j,y+33))
        if plates:
            page.save(REVIEW/f'{tag}.jpg',quality=95,subsampling=0)
            return
        page.save(REVIEW/f'{tag}_{off//7+1:02}.jpg',quality=94,subsampling=0)
        pages.append(page.resize((992,page.height//2),Image.Resampling.LANCZOS))
    overview = Image.new('RGB',(992,sum(p.height for p in pages)),BG)
    y = 0
    for p in pages:
        overview.paste(p,(0,y))
        y += p.height
    overview.save(REVIEW/f'{tag}.jpg',quality=92,subsampling=0)


# For street.py each discontinuous pick needs its own Blender load. PAIR=1
# captures a second sample inside the middle process to measure warm throughput.
def timings(jobs, plates=False):
    db = ROOT/'log/render_logs'
    runs = {}
    for line in (db/'codex_gpu.tsv').read_text().splitlines():
        fields = line.split('\t')
        if len(fields)<6 or fields[2]!='0' or not fields[3].startswith('m6test_p' if plates else 'm6test_s'):
            continue
        a,b,_,name,script,args = fields[:6]
        opts = dict(x.split('=',1) for x in args.split())
        shot = Path(opts['out']).name
        if shot not in jobs or opts.get('out')!=f'scratch/m6test/{shot}':
            continue
        job = jobs[shot]
        if (opts['shot']!=job['shot'] or opts['res']!='1920x1080' or int(opts['spp'])!=job['final']
                or script!=f"blender/{job['script']}.py" or not set(job['flags']) <= set(args.split())):
            continue
        runs[name] = (shot,(datetime.fromisoformat(b)-datetime.fromisoformat(a)).total_seconds())
    rows = []
    for s,job in jobs.items():
        n,mid = job['n'],job['mid']
        ram,video,times,wall,cold,steady = [],[],{},[],[],{}
        for name,(shot,duration) in runs.items():
            if shot!=s:
                continue
            log = (SCRATCH/f'codex_gpu/{name}.log').read_text()
            saved = re.findall(r'^Rendered .*/(\w+)_(\d{3})\.png ([\d.]+) s',log,re.M)
            if not saved:
                continue
            wall.append(duration)
            ram.append(int(re.search(r'peak RSS (\d+) MB',log)[1]))
            video.extend(int(float(v)) for v in re.findall(r'peak ([\d.]+) MiB',log))
            mem = (db/f'codex_{name}_mem.log').read_text().splitlines()[1:]
            video.extend(int(line.split()[3]) for line in mem if len(line.split())==4 and line.split()[3].isdigit())
            # Catch short peaks from the faster one-second power sampler too.
            gpu_log = db/f'codex_{name}_gpu.csv'
            if gpu_log.is_file():
                video.extend(map(int,re.findall(r',\s*(\d+) MiB,',gpu_log.read_text())))
            cold.append(duration - sum(float(sec) for _,_,sec in saved[1:]))
            for i,(stem,f,sec) in enumerate(saved):
                assert stem==job['shot']
                times[int(f)] = float(sec)
                if i:
                    steady[int(f)] = float(sec)
        first,last = job['frames'][0],job['frames'][-1]
        main = [first,mid,last]
        if set(main)-times.keys():
            raise ValueError(f'{s} needs completed TEST runs including {sorted(set(main)-times.keys())}')
        # Include the first-frame sync in the raw three-pick mean. Count
        # wrapper startup, scene load, first frame and shutdown once per shot.
        # For street all three picks are cold. Use the extra frame when available.
        per = np.mean([times[f] for f in main])
        warm = np.mean(list(steady.values())) if steady else per
        once = float(np.mean(cold))
        estimate = once + warm*(n-1)
        rows.append(dict(shot=s,frames=n,spp=job['final'],first_s=times[first],middle_s=times[mid],
                         last_s=times[last],mean_s=round(per,3),warm_s=round(warm,3),once_s=round(once,3),
                         estimate_s=round(estimate,1),rss_mib=max(ram),vram_mib=max(video),
                         test_wall_s=sum(wall),test_count=len(times)))
    table(REVIEW/('plates_timing.csv' if plates else 'timing.csv'),rows)
    for r in rows:
        print('{shot:>3} {frames:3} × {spp:3}    {mean_s:6.2f} avg  {warm_s:6.2f} warm   '
              '{rss_mib:5} RSS   {vram_mib:5} VRAM    {estimate_s:7.1f} s'.format(**r))
    print('Full set, hours',sum(r['estimate_s'] for r in rows)/3600)
    if not plates:
        print('Without 44',sum(r['estimate_s'] for r in rows if r['shot']!='44')/3600)
    return rows


# Upper left of each 1:1 crop in the 1920 x 1080 reference frame.
DETAIL = {'9a': (616,210,'Cuff, wood and citrus peel'),
          '31': (520,120,'Rabbit fur against velvet'),
          '49': (0,110,'Upholstery, cloth and carpet')}


def test_image(s, f):
    return read(frame(SCRATCH/'m6test'/s, s, f),(1920,1080))


def line_pairs(jobs):
    # Periodic vertical details can survive the flat-area filter below.
    # Compare the fine architectural and vent lines at their actual size.
    pairs = [('26',48,1290,306,'Theatre frontage'),('27',1,1400,380,'Monitor grille')]
    if not all(s in jobs and frame(SCRATCH/'m6test'/s,s,f+1).is_file() for s,f,*_ in pairs):
        return
    page = Image.new('RGB',(1090,1124),BG)
    caption(page,20,16,'M6    /    Repeated detail at 1:1',28,INK,True)
    for i,(s,f,x,y,name) in enumerate(pairs):
        for j in (0,1):
            left,top = 20+j*534,72+i*524
            caption(page,left,top,f'{s}    /    {f+j:03}      {name}',21,GOLD)
            page.paste(test_image(s,f+j).crop((x,y,x+516,y+468)),(left,top+34))
    page.save(REVIEW/'fine_lines.jpg',quality=98,subsampling=0)


def detail_energy(path):
    # A scale comparison with finished grain, not an estimate of random noise.
    # The residual can include real surface texture and subpixel edges.
    import cv2
    y = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE).astype('float32')
    assert y.shape == (1080,1920)
    broad = cv2.GaussianBlur(y,(0,0),3.5)
    kernel = np.ones((15,15),'uint8')
    valid = ((cv2.dilate(broad,kernel)-cv2.erode(broad,kernel))<6) & (broad>48) & (broad<208)
    pixels = int(valid.sum())
    residual = np.abs(y-cv2.GaussianBlur(y,(0,0),.9))[valid]
    return dict(file=str(path.relative_to(ROOT)),midtones=pixels,
                median_abs_luma=round(float(np.median(residual)),3) if pixels>=10000 else '',
                p95_abs_luma=round(float(np.percentile(residual,95)),3) if pixels>=10000 else '')


def finals(jobs):
    import cv2
    cv2.setNumThreads(1)
    full = SCRATCH/'m6test'
    w,h = 640,360
    y0 = 130
    grid = y0+((len(jobs)+3)//4)*424
    details = [s for s in DETAIL if s in jobs]
    page = Image.new('RGB',(4*664+32,grid+96+len(details)*622),BG)
    caption(page,28,24,'M6    /    Full-size lighting and texture tests',42,INK,True)
    caption(page,30,84,'Cycles     •     1920 × 1080 sampled at one third     •     Local frames     •     Before the film look',23,DIM)
    scans, energy = [], []
    for path in sorted((SCRATCH/'livetest_upload/test').glob('f*.png')):
        energy.append(dict(source='film',**detail_energy(path)))
    for i,(s,j) in enumerate(jobs.items()):
        folder = full/s
        frames = {1,j['mid'],j['n']}
        frames.update(int(p.stem.split('_')[1]) for p in folder.glob(f'{s}_???.png'))
        for f in sorted(frames):
            im = test_image(s,f)
            png = frame(folder,s,f)
            energy.append(dict(source='raw',**detail_energy(png)))
            if s=='18':
                read(folder/f'18_{f:03}_mask.png',im.size,'L')
            r,g,b = np.asarray(im,dtype=np.int16).transpose(2,0,1)
            yy,xx = np.nonzero((g>60)&(g>r+25)&(g>b+15))
            box = '' if not xx.size else f'{xx.min()} {yy.min()} {xx.max()} {yy.max()}'
            scans.append(dict(shot=s,frame=f,green_px=int(xx.size),green_xyxy=box,
                              png_bytes=png.stat().st_size))
        chosen = 1 if s=='18' else j['mid']
        x,y = 28+(i%4)*664,y0+(i//4)*424
        caption(page,x,y,f'{s}    /    {chosen:03}',23,GOLD,True)
        caption(page,x+445,y+2,f"{j['final']} samples",20,DIM)
        page.paste(test_image(s,chosen).resize((w,h),Image.Resampling.LANCZOS),(x,y+35))
    table(REVIEW/'test_frames.csv',scans)
    table(REVIEW/'grain.csv',energy)
    line_pairs(jobs)
    caption(page,28,grid+8,'Texture detail    /    Native pixels',34,INK,True)
    for i,s in enumerate(details):
        x0,top,title = DETAIL[s]
        y = grid+78+i*622
        mid=jobs[s]['mid']
        pair = [mid,mid+1] if frame(full/s,s,mid+1).exists() else [mid]
        for col,f in enumerate(pair):
            x=28+col*1328
            caption(page,x,y,f'{s}    /    {f:03}      {title}',24,GOLD,True)
            patch=test_image(s,f).crop((x0,top,x0+1304,top+546))
            page.paste(patch,(x,y+39))
    page.save(REVIEW/'test_finals.jpg',quality=97,subsampling=0)


def plate_tests(jobs):
    page = Image.new('RGB',(1984,100+len(jobs)*416),BG)
    caption(page,20,16,'M6    /    Moving plates at full quality',34,INK,True)
    caption(page,20,65,'1920 × 1080   /   shown at one third     •     First, middle and last local frames',22,DIM)
    scans = []
    for i,(name,job) in enumerate(jobs.items()):
        y = 112+i*416
        frames = job['frames']
        for j,f in enumerate([frames[0],job['mid'],frames[-1]]):
            path = frame(SCRATCH/'m6test'/name,job['shot'],f)
            im = read(path,(1920,1080))
            r,g,b = np.asarray(im,dtype=np.int16).transpose(2,0,1)
            yy,xx = np.nonzero((g>60)&(g>r+25)&(g>b+15))
            box = '' if not xx.size else f'{xx.min()} {yy.min()} {xx.max()} {yy.max()}'
            camera = plate_metadata(path, job, f, job['final'])
            scans.append(dict(job=name,frame=f,camera=camera,file=str(path.relative_to(ROOT)),
                              green_pixels=xx.size,bounds=box))
            x = 20+j*652
            caption(page,x,y,f'{name}    /    {f:03}',22,GOLD,True)
            caption(page,x+465,y+1,f"{job['final']} samples",20,DIM)
            page.paste(im.resize((640,360),Image.Resampling.LANCZOS),(x,y+34))
    page.save(REVIEW/'plates_test.jpg',quality=96,subsampling=0)
    table(REVIEW/'plates_test_frames.csv',scans)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shots',nargs='*')
    parser.add_argument('--test',action='store_true')
    parser.add_argument('--plates',action='store_true',help='use the ten moving plate jobs')
    args=parser.parse_args()
    jobs=plate_recipes() if args.plates else recipes()
    REVIEW.mkdir(exist_ok=True,parents=True)
    if args.test:
        if args.shots:
            parser.error('Use --test for the complete timing run')
        if args.plates:
            plate_tests(jobs)
        else:
            finals(jobs)
        timings(jobs,args.plates)
    else:
        checks(jobs,args.shots,args.plates)


if __name__ == '__main__':
    main()

