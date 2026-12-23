"""The two window cards. Project Python, using only the approved title cards and kit exposure."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/gen/blender/lib'
SIGNS=json.loads((ROOT/'config/signs.json').read_text())
SEED=json.loads((ROOT/'config/seeds.json').read_text())['main']
PAPER='#ffe3a8'
INK='#1e1831'
RED='#a61e22'

def title(sheet,entry,line,x,y,width,height,colour,shadow=False):
    face=ImageFont.truetype(ROOT/'remotion/public/fonts'/entry['font'],202)
    l,t,r,b=face.getbbox(line)
    mask=Image.new('L',(r-l+12,b-t+12))
    ImageDraw.Draw(mask).text((6-l,6-t),line,255,font=face)
    mask=mask.resize((width,height),Image.Resampling.LANCZOS)
    at=(x-width//2,y-height//2)
    if shadow:
        sheet.paste(INK,(at[0]+6,at[1]+9),mask)
    sheet.paste(colour,at,mask)

def stock(im,name):
    grain=np.random.default_rng(SEED).normal(0,4,(im.height,im.width,1)).astype('float32')
    Image.fromarray((np.asarray(im)+grain).clip(0,255).astype('uint8')).save(OUT/(name+'.png'))

def bill():
    spec=SIGNS['rival_poster']
    im=Image.new('RGB',(2400,1600),PAPER)
    d=ImageDraw.Draw(im)
    for inset,w,tone in [(29,24,INK),(68,8,RED)]:
        d.rectangle((inset,inset,2399-inset,1599-inset),outline=tone,width=w)
    d.rounded_rectangle((107,106,2293,416),32,fill=RED)
    title(im,spec,spec['head'],1200,252,2000,178,PAPER,True)
    for i,line in enumerate(spec['lines']):
        y=543+i*214
        title(im,spec,line,1200,y,[1840,1510,1640,1160,2070][i],127 if i!=4 else 105,INK if i%2==0 else RED)
        if i<4:
            d.line((237,y+110,2163,y+110),INK,6)
    stock(im,'m4_bill')

def lobby():
    spec=SIGNS['volunteer_poster']
    im=Image.new('RGB',(1600,2400),INK)
    d=ImageDraw.Draw(im)
    for inset,width,colour in [(0,53,PAPER),(66,6,PAPER),(90,10,RED)]:
        d.rectangle((inset,inset,1599-inset,2399-inset),outline=colour,width=width)
    for r,colour in [(659,PAPER),(638,INK),(624,RED)]:
        d.ellipse((800-r,804-r,800+r,804+r),colour)
    # Two-colour halftone separation of the club's own front-on studio exposure.
    portrait=Image.open(OUT/'club_portrait.png').convert('RGBA').resize((1452,968),Image.Resampling.LANCZOS)
    y,x=np.indices((968,1452))
    tone=(np.asarray(portrait.convert('L'))/255)**.62
    threshold=(np.cos((x+y)*.55)+np.cos((x-y)*.55))*.25+.5
    plate=np.where(tone>threshold,.78,.14)+.2*tone
    grey=np.array([24,21,36])+plate[:,:,None]*[223,205,174]
    im.paste(Image.fromarray(grey.astype('uint8')),(74,296),portrait.getchannel('A'))
    first,middle,*rest=spec['lines'][0].split()
    last=' '.join(rest)
    title(im,spec,first,800,1660,1255,260,PAPER)
    title(im,spec,middle,800,1917,540,126,PAPER)
    for x in [173,1109]:
        for y in [1907,1928]:
            d.line((x,y,x+318,y),RED,9)
    title(im,spec,last,800,2140,1280,209,PAPER)
    stock(im,'m4_lobby')

if __name__=='__main__':
    bill()
    lobby()
