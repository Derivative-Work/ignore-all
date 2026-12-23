"""Review only. Match archived and current crops exactly, with separate
gesture studies to show action beyond the editorial frame.
Run .venv/bin/python -B blender/arm_review.py after the GPU jobs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from hybrid_review import inspect,load

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'archive/m4/hybrid_passes_m4_07_08/51a'
B=ROOT/'assets/gen/blender/m4/hybrid/51a'
OLD=ROOT/'archive/m4/hybrid_rollout_r1/15a'
STUDY=ROOT/'scratch/arms'
NEW=STUDY/'arms_15a/15a'
STILLS=ROOT/'assets/gen/stills'
W=2544
edge=36
usable=W-2*edge
ink='#110d12'
cream='#fff2dc'
rose='#d9b8b4'
gold='#ffc66b'
fonts=Path('/usr/share/fonts/truetype/ubuntu')
def font(size,face='Ubuntu-R'):
    return ImageFont.truetype(str(fonts/(face+'.ttf')),size)
mini=font(24,'UbuntuMono-R')
head=font(40,'Ubuntu-M')
medium=font(29,'Ubuntu-M')
body=font(26)

def print_sheet():
    canvas=Image.new('RGB',(W,7500),ink)
    d=ImageDraw.Draw(canvas)
    def word(x,y,what,style=body,color=cream):
        d.text((x,y),what,font=style,fill=color,anchor='lt')
    def rule(y):
        d.line((edge,y,W-edge,y),fill='#7c5653',width=2)
    def section(y,no,title,what):
        rule(y)
        word(edge,y+22,no,head,gold)
        word(edge+102,y+22,title,head)
        word(edge+770,y+32,what,body,rose)
        return y+90
    def tile(im,x,y,w,h):
        t=im.resize((w,h),Image.Resampling.LANCZOS)
        canvas.paste(t,(x,y))
    def frame(path,f):
        return Image.open(path/'beauty'/f'{path.name}_{f:03}.png').convert('RGB')

    y=section(23,'01','51a    /    The first shout','Local frames     •     Same camera and crop in each pair     •     Before at left, revised at right')
    # One common rectangle per person, including the full arm swing.
    comparisons=(
        ('shawl51','The call opens into applause.',(1012,0,1724,1080)),
        ('left51','His left fist rises three times. His right hand stays on his hip.',(0,90,680,1080)),
        ('moustache51','He claps, points toward the stage and drops his arms as he laughs.',(495,272,1155,1066)),
        ('grey51','He laughs with his left hand tucked away. The right edge is the camera edge.',(1585,410,1920,963)))
    for name,caption,box in comparisons:
        h=round(298*(box[3]-box[1])/(box[2]-box[0]))
        word(edge,y+4,name,medium)
        word(edge+284,y+5,caption,body,rose)
        y+=50
        for j,f in enumerate((1,20,40,61)):
            x=edge+j*624
            for offset,path,label,color in ((0,A,'BEFORE',rose),(302,B,'REVISED',gold)):
                word(x+offset,y,f'{f:03}    {label}',mini,color)
                tile(frame(path,f).crop(box),x+offset,y+32,298,h)
        y+=h+62

    y=section(y,'02','51a    /    On the beat','The three peaks of the fist pump in the full frame')
    for j,(f,text) in enumerate(((4,'First punch   /   clap'),(27,'Second punch   /   point'),(51,'Third punch   /   release'))):
        x=edge+832*j
        word(x,y,f'{f:03}    {text}',body,gold)
        tile(frame(B,f),x,y+39,808,455)
    y+=527

    y=section(y,'03','Gesture studies','Photographic reference at left     •     Isolated Blender pose at right     •     Study cameras show both arms')
    # Front half for every reference, especially the point and the toast.
    poses=(
        ('cup','Call with both hands','shawl51    /    007',.50),
        ('fist','Fist and hip','left51    /    027',.50),
        ('clap','Chest-height clap','shawl51    /    039',.49),
        ('point','Point and hand on heart','blue    /    014',.402),
        ('toast','Raise the glass','redstole    /    030',.50),
        ('both','Open V','bob51    /    005',.50),
        ('rest_m','Hand in pocket','grey51    /    040',.50),
        ('rest_w','Clasp at waist','blue    /    088',.50),
        ('seated','Call from the table','glass    /    study',.45))
    for j,(name,title,actor,mid) in enumerate(poses):
        x=edge+j%3*832
        top=y+j//3*517
        word(x,top,title,medium)
        word(x+407,top+4,actor,mini,gold)
        seed=101 if name=='seated' else 100
        ref=Image.open(STILLS/f'gesture_{name}'/f'gesture_{name}_s{seed}.png').convert('RGB')
        ref=ref.crop((0,0,ref.width//2,ref.height))
        # Preserve the original frame proportions, including the extremities.
        tile(ref,x,top+43,400,450)
        job='arms_rest' if name in ('rest_m','seated') else 'arms_15a'
        im=Image.open(STUDY/job/'poses'/f'{name}.png').convert('RGB')
        left=round(im.width*(mid-.25))
        tile(im.crop((left,0,left+im.width//2,im.height)),x+406,top+43,400,450)
    y+=1560
    y=section(y,'04','15a    /    Toast and release','The same two frames as the stopped rollout     •     Original lens and house light')
    for f in (30,88):
        for j,(src,label) in enumerate(((OLD,'BEFORE'),(NEW,'REVISED'))):
            x=edge+j*1248
            word(x,y,f'15a   /   {f:03}     {label}',mini,gold if j else rose)
            tile(frame(src,f),x,y+33,1224,689)
        y+=751
    y=section(y,'05','Variations on the call','The same guest braces on the table when seated and puts his free hand on his hip when standing.')
    for j,(key,label) in enumerate((('reference','Seated reference'),('seated','Table support    /    study'),('call','Standing    /    15a at 045'))):
        x=edge+j*832
        word(x,y,label,body,gold)
        if key=='reference':im=Image.open(STILLS/'gesture_seated/gesture_seated_s101.png')
        else:im=Image.open(STUDY/('arms_rest' if key=='seated' else 'arms_15a')/'poses'/(key+'.png'))
        tile(im,x,y+39,808,455)
    y+=528
    assert y<=canvas.height
    canvas.crop((0,0,W,y)).save(ROOT/'review/m4/arms_fixed.jpg',quality=95,subsampling=0)
    print('Sheet',W,y)

if __name__=='__main__':
    assert load(A/'ids.json')==load(B/'ids.json')
    inspect('51a','arms_51a')
    print_sheet()
