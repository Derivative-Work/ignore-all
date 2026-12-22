"""Project Python. Make the contact strips from the actual 360p tests."""
from pathlib import Path
import sys, json
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1]
scratch=root/"scratch/band"
review=root/"review/m3"
music=json.loads((root/"timing/music_map.json").read_text())
CENTRES=dict(vibes=90,bongos=209,bass=321,drums=438,trumpet=520)


def strip(part):
    tags={}
    active=music["playing"][part]
    for name,notes in music["hits"].items():
        if name.split("_")[0]!=part:
            continue
        for n in notes:
            f=n["f"]
            if any(a<=f<=b for a,b in active):
                tag=str(n.get("drum",n.get("midi",name.split("_")[-1])))
                tags.setdefault(f,[]).append(tag)
    frames=sorted((scratch/("test_"+part)).glob(part+"_*.png"))
    assert len(frames)==96
    first=int(frames[0].stem.split("_")[1])
    available=range(first,first+96)
    # A full bar nearest the middle of the test, showing strikes and recovery.
    bars=music["downbeat_frames"]
    a,b=max(((a,b) for a,b in zip(bars,bars[1:]) if a in available and b-1 in available),
            key=lambda ab:sum(f in tags for f in range(*ab)))
    picks=[]
    for i in range(12):
        segment=range(a+(b-a)*i//12,a+(b-a)*(i+1)//12)
        picks.append(next((f for f in segment if f in tags),segment[len(segment)//2]))
    sheet=Image.new("RGB",(6*304,2*352),"#130d11")
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype("DejaVuSans.ttf",14)
    centre=CENTRES[part]
    for i,f in enumerate(picks):
        x,y=(i%6)*304,(i//6)*352
        with Image.open(frames[f-first]) as im:
            region=im.crop((centre-103,65,centre+103,287)).resize((300,319),Image.Resampling.LANCZOS)
            sheet.paste(region,(x,y+30))
        draw.text((x+6,y+3),part+"   /   "+str(f),font=font,fill="#ffeacd")
        if f in tags:
            draw.text((x+290,y+3)," ".join(tags[f]),font=font,fill="#ffb93d",anchor="ra")
            draw.line((x,y+28,x+299,y+28),fill="#ffb93d",width=3)
    sheet.save(review/f"band_{part}.jpg",quality=95,subsampling=0)





def club():
    """Use the visible 720p plates for the club index."""
    visibility=json.loads((scratch/"check/visibility.json").read_text())
    source=root/"assets/gen/blender/m3"
    cards=[]
    for folder in ("club","club_probe","club_inserts","club_exit"):
        for p in (source/folder).glob("*.png"):
            view,sep,num=p.stem.partition("_")
            frame=int(num) if sep and num.isdigit() else 1
            if not view.isdigit():
                view=p.stem
            if any(a<=frame<=b for a,b in visibility.get(view,{}).get("visible",[])):
                cards.append((int(view) if view.isdigit() else 100,view,frame,p))
    cards.sort()
    w,h=800,450
    font=ImageFont.truetype("DejaVuSans.ttf",22)
    sheet=Image.new("RGB",(w*3,(h+43)*((len(cards)+2)//3)),"#140b0e")
    draw=ImageDraw.Draw(sheet)
    for i,(number,view,f,p) in enumerate(cards):
        x,y=(i%3)*w,(i//3)*(h+43)
        with Image.open(p) as image:
            assert image.size==(1280,720)
            sheet.paste(image.resize((w,h),Image.Resampling.LANCZOS),(x,y+43))
        take=json.loads((scratch/"check/visibility"/(view+".json")).read_text())[str(f)]
        label=view if number==100 else "Shot "+view+f"    /    {f:03}"
        draw.text((x+14,y+8),label,font=font,fill="#fff3da")
        draw.text((x+w-16,y+8),f"Edit    {take['edit']:04}",anchor="ra",font=font,fill="#edb858")
    sheet.save(review/"club_band.jpg",quality=96,subsampling=0)


if __name__=="__main__":
    for part in sys.argv[1:] or CENTRES:
        if part=="club":
            club()
        else:
            strip(part)

