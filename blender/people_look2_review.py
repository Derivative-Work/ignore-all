"""Run with the project Python interpreter after the look-only Cycles tests."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from people_look_review import ROOT, REVIEW, TEST, samples

OUT=TEST.with_name('people_test2')
PICKS=json.loads((ROOT/'config/picks.json').read_text())['stills']
STILLS=ROOT/'assets/gen/stills'
FONTS=ROOT/'remotion/public/fonts'
# First test labels, new labels and portrait frames are deliberately distinct.
ROW=[
 ('blue','14','032','Silver bob and ivory wrap'),
 ('glass','14','032','Calling to the stage'),
 ('redstole','14','032','Claret silk and coupe'),
 ('left51','51','006','Raised hand'),
 ('moustache51','51','008','Navy suit'),
 ('shawl51','51','006','Aubergine shawl'),
 ('grey51','51','326','Silver hair'),
 ('bob51','51','328','Black bob and scarlet wrap'),
 ('owner','05','023','Owner at the screen'),
 ('hand','15b','050','The pass'),
 ('14','14','032','First shout'),
 ('51','51','001','Final chorus, first angle'),
 ('51b','51','295','Final chorus, second angle')]
PREVIOUS={'glass':'listen','redstole':'toast','hand':'hand','owner':'owner',
          '14':'14','blue':'blue','51':'51'}
DARK='#160f12'
INK='#fff3df'
GOLD='#f6be70'
QUIET='#d5bcb0'

def read(path):
    m=json.loads(path.with_suffix('.json').read_text())
    assert (m['width'],m['spp'])==(1920,128)
    with Image.open(path.with_suffix('.png')) as im:
        assert im.size==(1920,1080)
        frame=im.convert('RGB')
    m['file']=str(path.with_suffix('.png').relative_to(ROOT))
    m['peak_gpu_mib']=max(v for t,v in samples(m['job']) if m['start']<=t<=m['end'])
    r,g,b=np.asarray(frame,np.int16).transpose(2,0,1)
    green=(g>60)&(g>r+25)&(g>b+15)
    m['green_pixels']=int(green.sum())
    if green.any():
        y,x=np.nonzero(green)
        m['green_bounds']=list(map(int,(x.min(),y.min(),x.max(),y.max())))
    return m,frame

def reference(stem):
    return Image.open(STILLS/stem/(PICKS[stem]+'.png')).convert('RGB')

def run():
    w=1024
    h=w*9//16
    padding,margin,head=10,32,66
    width=3*w+h+3*padding
    wide=(width-padding)//2
    high=wide*9//16
    page=Image.new('RGB',(width+margin*2,150+(head+h+10)*10+(head+high+10)*3+margin),DARK)
    draw=ImageDraw.Draw(page)
    large=ImageFont.truetype(str(FONTS/'OldStandard-Bold.ttf'),68)
    med=ImageFont.truetype(str(FONTS/'Jost-VF.ttf'),35)
    small=ImageFont.truetype(str(FONTS/'CourierPrime-Bold.ttf'),29)
    draw.text((margin,49),'The Glass Room    /    Faces in the house',anchor='lm',font=large,fill=INK)
    draw.text((margin+width,49),'M4    /    PEOPLE     02',anchor='rm',font=med,fill=GOLD)
    draw.text((margin,109),'Matched cameras    ·    1920 × 1080    ·    Cycles, 128 samples    ·    Original shout timing',font=med,anchor='lm',fill=QUIET)
    stats=[]
    def caption(t,x,y,color=INK,font=med):
        draw.text((x,y),t,anchor='lm',fill=color,font=font)
    def fit(img,x,y,bw,bh):
        result=ImageOps.contain(img,(bw,bh),Image.Resampling.LANCZOS)
        page.paste(result,(x+(bw-result.width)//2,y+(bh-result.height)//2))
    y=150
    for idx,(key,shot,frame,title) in enumerate(ROW):
        path=TEST/(PREVIOUS[key]+'_after') if key in PREVIOUS else OUT/(key+'_m405')
        prior,left=read(path)
        current,right=read(OUT/key)
        for name in ('camera','lens'):
            assert np.allclose(prior[name],current[name],atol=1e-6,rtol=0),(key,name)
        stats.append(dict(label=key,shot=shot,frame=int(frame),previous=prior,current=current))
        m=y+head//2
        draw.line((margin,y,margin+width,y),fill='#533833',width=2)
        caption(f'{shot}  /  {frame}',margin,m,GOLD,small)
        caption(title,margin+220,m)
        iswide=idx>=10
        bw,bh=(wide,high) if iswide else (w,h)
        caption('M4_05',margin+bw-136,m,QUIET,small)
        caption(f'02    /    {key}',margin+bw+padding,m,GOLD,small)
        y+=head
        fit(left,margin,y,bw,bh)
        fit(right,margin+bw+padding,y,bw,bh)
        if not iswide:
            x=margin+2*(w+padding)
            if key=='owner':
                # Respect the rear-only restriction in the review too.
                ref=reference('guest_owner_back')
                ref=ref.crop((0,0,ref.width//2,ref.height))
                caption('Reference    /    back only',x,m)
                fit(ref,x,y,h,h)
            elif key=='hand':
                caption('Reference    /    15b',x,m)
                img=Image.open(STILLS/'look_hand_15b/look_hand_15b_s100.png')
                fit(img,x,y,w,h)
                caption('Three cuff buttons retained',x+w+padding,y+h//2,QUIET)
            else:
                caption('Reference    /    neutral',x,m)
                caption('Shout',x+w+padding,m)
                fit(reference('guest_'+key+'_sheet'),x,y,w,h)
                fit(reference('guest_'+key+'_shout'),x+w+padding,y,h,h)
        y+=bh+10
    page.save(REVIEW/'people_look2.jpg',quality=96,subsampling=0)
    rollout={}
    for variant in ('previous','current'):
        data=[item[variant] for item in stats]
        avg=sum(m['seconds'] for m in data[-3:])/3
        rollout[variant]=dict(wide_seconds=avg,
            shout_hours=471*avg/3600,insert_hours=748*avg/3600,
            total_hours=(1219*avg+837*data[8]['seconds']+299*data[9]['seconds'])/3600)
    metrics=dict(measurement='Seconds including PNG output. Resident MiB sampled at 50 ms, device MiB from the wrapper, approximately 1 Hz. Both include retained data.',
                 pairs=stats,estimate=rollout)
    (OUT/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    for item in stats:
        print(item['label'],*( [p[k] for k in ('seconds','rss_mib','peak_gpu_mib','green_pixels', 'green_bounds') if k in p] for p in (item['previous'],item['current'])))
    print(rollout)

if __name__=='__main__':
    run()
