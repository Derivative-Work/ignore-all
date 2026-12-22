"""Make v2-only review sheets and check both versions without changing v1 outputs.
Run with project Python. See band_motion.py for joint and stroke definitions.
"""
from pathlib import Path
import json
import sys
from PIL import Image, ImageDraw, ImageFont
import subprocess
import numpy as np
import band_report
import band_sheets

root = Path(__file__).resolve().parents[1]
ab = root/"scratch/band/ab"
check = root/"scratch/band/v2/check"
review = root/"review/m3"


def strip(part):
    music = band_sheets.music
    tags = {}
    for name, notes in music["hits"].items():
        if name.split("_")[0] != part:
            continue
        for h in notes:
            f = h["f"]
            if any(a<=f<=b for a,b in music["playing"][part]):
                tag = str(h.get("drum",h.get("midi",name.split("_")[-1])))
                tags.setdefault(f,[]).append(tag)
    # Densest complete bar in the chorus. The ruler includes onsets
    # between sampled frames too, including simultaneous kick and ride.
    beats = [f for f in music["downbeat_frames"] if 1710<=f<=1950]
    a,b = max(zip(beats,beats[1:]),key=lambda bar:
              sum(len(tags.get(f,[])) for f in range(*bar)))
    picks = []
    for j in range(12):
        segment = range(a+(b-a)*j//12,a+(b-a)*(j+1)//12)
        picks.append(next((f for f in segment if f in tags),segment[len(segment)//2]))
    w,h = 298,376
    sheet = Image.new("RGB",(6*w,2*h+108),"#11090d")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("DejaVuSans.ttf",16)
    centre = dict(vibes=148,bongos=298,bass=484,drums=640,trumpet=777)[part]
    labels = dict(accent="snare",cymbal="ride",notes="valves")
    for i,f in enumerate(picks):
        x,y = i%6*w,i//6*h
        with Image.open(ab/"v2"/f"chorus_{f}.png") as im:
            assert im.size==(960,540)
            cx = max(148,min(812,centre))
            sheet.paste(im.crop((cx-148,103,cx+148,443)),(x,y+32))
        draw.text((x+8,y+5),part+"   /   "+str(f),font=font,fill="#fff0d9")
        if f in tags:
            text = " · ".join(labels.get(name,name) for name in tags[f])
            draw.text((x+w-8,y+5),text,font=font,fill="#ffd088",anchor="ra")
            draw.line((x,y+30,x+w-3,y+30),fill="#ffb93d",width=3)
    tracks = [k for k in music["hits"] if k.split("_")[0]==part]
    if part=="bongos":
        tracks=["hi","lo"]
    def tick(f):
        return 162+round((f-a)*(6*w-210)/(b-a-1))
    for k,key in enumerate(tracks):
        y = 2*h+22*k+14+11*(3-len(tracks))
        label = key.replace("drums_","").replace("trumpet_notes","valves")
        draw.text((8,y),labels.get(label,label),font=font,anchor="lm",fill="#ffe7d1")
        draw.line((tick(a),y,tick(b-1),y),fill="#66493f")
        for f in range(a,b):
            x=tick(f)
            struck=f in tags and (len(tracks)==1 or label in tags[f])
            if f in picks:
                draw.rectangle((x-2,y-7,x+2,y+7),fill="#ffeed9")
            if struck:
                draw.ellipse((x-5,y-5,x+5,y+5),fill="#ffb93d")
    draw.text((8,2*h+78),"Gold marks every hit in the bar. Ivory ticks mark the twelve frames above.",
              font=font,fill="#d3b9a1")
    draw.text((6*w-30,2*h+78),f"Edit  {a} – {b-1}",font=font,fill="#d3b9a1",anchor="ra")
    sheet.save(review/f"band_{part}_v2.jpg",quality=96,subsampling=0)


def stills():
    sheet = Image.new("RGB",(2560,3*772),"#11090d")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("DejaVuSans.ttf",26)
    for row,view in enumerate(("d_band","d_bass","p_band")):
        for col,version in enumerate(("v1","v2")):
            x,y = col*1280,row*772
            with Image.open(ab/"stills"/version/(view+".png")) as image:
                assert image.size==(1280,720)
                sheet.paste(image,(x,y+52))
            draw.text((x+18,y+10),version+"     /     "+view,font=font,fill="#fff0d9")
            draw.text((x+1260,y+10),"Edit   1878",font=font,anchor="ra",fill="#ffd088")
    sheet.save(review/"club_band_v2.jpg",quality=96,subsampling=0)


def region_check(path):
    """Match the club review's 4 x 4 region test (scratch/m3rev/ce_check.py).
    Retain extrema across gradual changes. One flash needs two transitions.
    """
    levels = []
    green = []
    files = sorted(path.glob("*.png"))
    if not files:
        return
    for file in files:
        with Image.open(file) as im:
            r,g,b = np.asarray(im.convert("RGB"),dtype=np.int16).transpose(2,0,1)
            green.append(int(((g>r+25)&(g>b+15)&(g>60)).sum()))
            y = np.asarray(im.convert("L"),dtype=np.float32)
            levels.append(y.reshape(4,135,4,240).mean(axis=(1,3)))
    levels = np.asarray(levels)
    ref = levels[0].copy()
    direction = np.zeros_like(ref)
    transitions = []
    for sample in levels:
        delta = sample-ref
        rising = np.sign(delta)
        hit = (abs(delta)>=25)&(rising!=direction)
        direction[hit] = rising[hit]
        updating = (direction!=0)&(direction==rising)
        ref[updating] = sample[updating]
        transitions.append(hit)
    rolling = np.array([np.sum(transitions[i:i+24],axis=0) for i in range(len(files))])
    f,y,x = map(int,np.unravel_index(rolling.argmax(),rolling.shape))
    result = dict(frames=len(files),peak=int(rolling.max()),window_start=files[f].name,
                  row=y,column=x,peak_green=max(green),green_frames=int(np.count_nonzero(green)))
    (check/("regions_"+path.name+".json")).write_text(json.dumps(result,indent=2))
    print(path.name,result)


def playback():
    """Synchronised review copy. Frame 1710 of the edit starts at 71.25 s."""
    cmd = ["ffmpeg","-loglevel","error","-y"]
    for version in ("v1","v2"):
        cmd += ["-threads","2","-framerate","24","-start_number","1710","-i",
                str(ab/version/"chorus_%03d.png")]
    cmd += ["-ss",str(1710/24),"-t","10","-i",str(root/"edit/audio/ignore-all-edit-nofallback.wav"),
            "-filter_complex_threads","2","-filter_complex","[0:v][1:v]hstack=inputs=2[v]",
            "-map","[v]","-map","2:a","-pix_fmt","yuv420p","-threads","6",
            "-c:v","libx264","-crf","14","-c:a","aac","-b:a","192k","-t","10",
            "-movflags","+faststart",str(ab/"chorus_ab.mp4")]
    subprocess.run(cmd,check=True)
    shots = json.loads((root/"timing/map.json").read_text())["shots"]
    for shot in shots:
        n = shot["id"]
        if n not in ("3","48"):
            continue
        # Use the edit clock even if the head of the song has been recut.
        subprocess.run([
            "ffmpeg","-loglevel","error","-y","-threads","2","-framerate","24",
            "-start_number","1","-i",str(ab/("v2_"+n)/(n+"_%03d.png")),
            "-ss",str(shot["start_frame"]/24),"-i",str(root/"edit/audio/ignore-all-edit-nofallback.wav"),
            "-t",str(shot["frames"]/24),"-pix_fmt","yuv420p","-threads","6",
            "-c:v","libx264","-crf","14","-c:a","aac","-b:a","192k","-movflags","+faststart",
            str(ab/("v2_"+n+".mp4"))],check=True)


def validation():
    band_report.folder = check
    strikes = [s for part in band_report.music["players"] for s in band_report.report(part)]
    (check/"strikes.json").write_text(json.dumps(strikes,indent=1))
    print(len(strikes),"strikes")
    for path in check.glob("*.json"):
        if path.stem in band_report.music["players"]:
            data = json.loads(path.read_text())
            steps = sum(any(row.get(s+" step",[0,0,0])[2]>0 for s in ("Right","Left"))
                        for row in data.values())
            for key in ("Right wrist error","Left wrist error","Left extension","Right extension","stop"):
                if key in next(iter(data.values())):
                    print(path.stem,key,max((v[key],int(f)) for f,v in data.items()))
            if steps:
                planted = np.array([[row[s+" step"] for s in ("Left","Right")]
                                    for row in data.values()])
                air = planted[:,:,2]>1e-6
                grounded = ~(air[1:] | air[:-1])
                slip = np.abs(np.diff(planted[:,:,0],axis=0)[grounded]).max()
                print("stepping frames",steps,"both airborne",air.all(axis=1).sum(),
                      "planted target drift",slip)
                assert not air.all(axis=1).any() and slip<1e-6


def repeated_notes():
    """Compare back-to-back strokes, controlling for pitch and drum choice."""
    scores = band_report.music
    results = {}
    for part in scores["players"]:
        track = {"drums":"drums_accent","trumpet":"trumpet_notes"}.get(part,part)
        events = [h for h in scores["hits"][track] if
                  any(a<=h["f"]<=b for a,b in scores["playing"][part])]
        pairs = [(a["f"],b["f"]) for a,b in zip(events,events[1:])
                 if a.get("midi")==b.get("midi") and a.get("drum")==b.get("drum")
                 and a["f"]>=5 and b["f"]-a["f"]<=24]
        rows = [dict(first=a, second=b) for a,b in pairs]
        for v in ("v1","v2"):
            xyz = np.load(check/(v+"_"+part+".npy"))[:,:,:3]*1000
            for label,joints in (("body",(0,5,7,19,11,23)),("arms",(12,13,24,25))):
                positions = xyz[:,joints]
                for row in rows:
                    a,b = row["first"],row["second"]
                    delta = (positions[a-5:a]-positions[a])-(positions[b-5:b]-positions[b])
                    row[v+"_"+label] = float(np.sqrt(np.mean(np.sum(delta**2,axis=-1))))
        results[part] = rows
    (check/"repetitions.json").write_text(json.dumps(results,indent=1))
    return results


def write_summary(data):
    """Include every measured joint, even the ones hidden in projection."""
    lines = [
        "# The Glass Room band",
        "",
        "The two performances use the same 8,895 edit frames. Travel is the diagonal "
        "of each joint's 5th to 95th percentile position box in stage space. "
        "Rotation is the largest local change from frame zero. A planted ankle "
        "can rotate as the knee bends. The toe is the anchor for a heel lift.",
        "",
        "The stroke comparison uses successive onsets of the same kind within "
        "one second. Each approach covers five frames before impact, relative "
        "to its own impact position. The figures are the median and 90th percentile "
        "of the RMS path difference at the elbows and wrists, or the right knee "
        "and ankle for kicks. Smaller differences can reflect a shorter reach.",
        "",
        "| Stroke | Pairs | Median v1 mm | Median v2 mm | P90 v1 mm | P90 v2 mm |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for part in data[0]:
        for track in data[0][part]["attacks"]:
            a,b = [d[part]["attacks"][track] for d in data]
            assert a["pairs"]==b["pairs"]
            lines.append(f"| {track} | {a['pairs']} | {a['median_mm']:.1f} | "
                         f"{b['median_mm']:.1f} | {a['p90_mm']:.1f} | {b['p90_mm']:.1f} |")
    lines += ["","## Repeated notes","",
        "Back-to-back strokes within a second, with the same pitch for the mallets "
        "and bass, the same bongo, snare accents for the drummer and all trumpet "
        "onsets. The body group measures the pelvis, head, knees and shoulder joints. "
        "The arms group measures both elbows and wrists. Each column reports the "
        "median difference between approaches in millimetres.","",
        "| Player | Pairs | Body v1 | Body v2 | Arms v1 | Arms v2 |",
        "|---|---:|---:|---:|---:|---:|"]
    for part, rows in repeated_notes().items():
        values = [np.median([r[v+"_"+group] for r in rows])
                  for group in ("body","arms") for v in ("v1","v2")]
        lines.append(f"| {part} | {len(rows)} | "+" | ".join(f"{v:.1f}" for v in values)+" |")
    for part in data[0]:
        lines += [
            "", "## "+part.capitalize(), "",
            "| Joint | v1 travel mm | v2 travel mm | v1 local ° | v2 local ° | v1 peak mm/frame | v2 peak mm/frame |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
        for n in data[0][part]["joints"]:
            values = [d[part]["joints"][n][k]
                      for k in ("excursion_mm","local_deg","peak_mm_per_frame") for d in data]
            lines.append("| "+n+" | "+" | ".join(f"{v:.1f}" for v in values)+" |")
    (check/"motion.md").write_text("\n".join(lines)+"\n")


def motion():
    data = [json.loads((check/("motion_"+version+".json")).read_text()) for version in ("v1","v2")]
    write_summary(data)
    for part in data[1]:
        print(part,"v1/v2 5th to 95th percentile excursion (mm), angle (deg), peak speed (mm/frame)")
        for name in data[1][part]["joints"]:
            line = [d[part]["joints"][name] for d in data]
            print(name,*("%4.1f/%4.1f"%tuple(x[key] for x in line)
                         for key in ("excursion_mm","local_deg","peak_mm_per_frame")))
        for track in data[1][part]["attacks"]:
            print(track,*(d[part]["attacks"][track] for d in data))


if __name__=="__main__":
    for action in sys.argv[1:] or ("sheets","validation","motion"):
        if action=="playback":
            playback()
        elif action=="brightness":
            band_report.folder = check
            folders = [ab/n for n in ("v1","v2","v2_3","v2_48")]
            band_report.luminance(folders,(960,540))
            for folder in folders:
                region_check(folder)
        elif action=="sheets":
            stills()
            for part in band_sheets.CENTRES:
                strip(part)
        elif action=="motion":
            motion()
        elif action=="validation":
            validation()

