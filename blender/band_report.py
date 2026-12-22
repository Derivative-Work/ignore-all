"""Project Python. Reduce the skinned geometry measurements to one row per hit."""
from collections import Counter
from bisect import bisect_left, bisect_right
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
folder=root/"scratch/band/check"
music=json.loads((root/"timing/music_map.json").read_text())


def contact(k,h,d):
    if k=="vibes":
        side=min(("Right","Left"),key=lambda s:abs(d[s+" key"]))
        return side,abs(d[side+" bar distance"])
    if k=="bongos":
        return min(((s,d[s+" "+h["drum"]]) for s in ("Right","Left")),key=lambda p:p[1])
    if k=="bass":
        return "Right",abs(d["Right gut"])
    if k=="drums_accent":
        side=min(("Right","Left"),key=lambda s:d[s+" snare"])
        return side,max(d[side+" snare"],d[side+" brush"])
    if k=="drums_cymbal":
        return "Right",max(d["ride"],d["Right brush"])
    if k=="drums_kick":
        return "Right",abs(d["felt"])
    if k=="trumpet_notes":
        fingers=[s for s in ("Index","Middle","Ring") if d[s+" travel"]>.009]
        return "+".join(fingers),max([d["lips"]]+[d[s+" pad"] for s in fingers] if fingers else [1.])


def report(part):
    path=folder/(part+".json")
    if not path.is_file():
        return []
    frames={int(f):row for f,row in json.loads(path.read_text()).items()}
    contacts=[(n,f,k) for f,d in frames.items() for k,n in d["overlaps"].items()]
    slide=max((d[s+" foot slide"]*1000,f,s) for f,d in frames.items() for s in ("Left","Right"))
    print(part,len(frames),"slide mm",slide,"overlap frames",len(set(f for n,f,k in contacts)),
          "worst pairs",max(contacts,default=None),Counter(k for n,f,k in contacts).most_common(4))
    rows=[]
    for track,notes in music["hits"].items():
        if track.split("_")[0]!=part:
            continue
        strikes=[]
        rests=0
        for h in notes:
            f=h["f"]
            if f not in frames:
                continue
            if not any(a<=f<=b for a,b in music["playing"][part]):
                rests+=1
                continue
            # Favour the requested frame if already within skin/wire tolerance.
            measured=[]
            for j in [f,f-1,f+1]:
                if j in frames:
                    limb,dist=contact(track,h,frames[j])
                    measured.append((dist,j,limb))
                    if dist<.002:
                        break
            d,j,limb=min(measured)
            strikes.append(dict(track=track,hit=f,contact=j if d<.002 else None,
                                delta=j-f,limb=limb,mm=round(1000*d,5)))
        rows+=strikes
        print(track,len(strikes),"gated",rests,"miss",sum(a['contact'] is None for a in strikes),
              "offsets",dict(Counter(a['delta'] for a in strikes)),max(strikes,key=lambda a:a["mm"],default=None))
    if part=="drums":
        pedal=[]
        beats=music["beat_frames"]
        bars=music["downbeat_frames"]
        for i,f in enumerate(beats):
            if f not in frames or not any(a<=f<=b for a,b in music["playing"]["drums"]):
                continue
            down=bars[max(0,bisect_right(bars,f)-1)]
            if (i-bisect_left(beats,down))%2==0:
                continue
            distance=frames[f]["Left pedal"]
            pedal.append(dict(beat=f,contact=f if abs(distance)<.0001 else None,mm=distance*1000))
        (folder/"hi_hat.json").write_text(json.dumps(pedal,indent=1))
        print("Hat",len(pedal),"miss",sum(row["contact"] is None for row in pedal))
    return rows


if __name__=="__main__":
    hits=[strike for part in music["players"] for strike in report(part)]
    (folder/"strikes.json").write_text(json.dumps(hits,indent=1))


def spans(numbers):
    result=[]
    for f in sorted(numbers):
        if not result or f!=result[-1][1]+1:
            result.append([f,f])
        else:
            result[-1][1]=f
    return result


def visibility():
    summary={}
    for path in sorted((folder/"visibility").glob("*.json")):
        frames=json.loads(path.read_text())
        tracks={name for record in frames.values() for name in record["visible"]}
        summary[path.stem]=dict(count=len(frames),rays=sum(x["rays"] for x in frames.values()),
            present=not frames["1"].get("unmounted",False),
            visible=spans(int(f) for f,x in frames.items() if x["visible"]),
            parts={name:spans(int(f) for f,r in frames.items() if name in r["visible"]) for name in sorted(tracks)})
    (folder/"visibility.json").write_text(json.dumps(summary,indent=1))
    return summary


def luminance(directories=None, size=(640,360)):
    """Record abrupt luminance changes on the motions (linear Rec.709).
    Check both spatial extent and whole-frame change, without retiming hits.
    """
    import numpy as np
    from PIL import Image
    v=np.arange(256)/255
    lut=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4).astype(np.float32)
    if directories is None:
        directories = sorted((folder.parent/"motion").glob("*"))
    for directory in directories:
        prior=None
        rows=[]
        flashes=[]
        history=[]
        tiles=[]
        highest=None
        for path in sorted(directory.glob("*.png")):
            with Image.open(path) as image:
                assert image.size==size
                pixels=lut[np.asarray(image.convert("RGB"))]
            y=pixels[:,:,0]*.2126+pixels[:,:,1]*.7152+pixels[:,:,2]*.0722
            # Compare regions as well as edge pixels. An arm passing
            # across velvet moves many individual edges at the music rate.
            height,width=y.shape
            # Preserve the bottom edge in the new 540p comparison passes.
            if size==(640,360):
                y_blocks=y[:352]
            else:
                y_blocks=np.pad(y,((0,-height%16),(0,-width%16)),mode="edge")
            rows16,cols16=y_blocks.shape
            fields=y_blocks.reshape(rows16//16,16,cols16//16,16).mean(axis=(1,3))
            if prior is not None:
                delta=y-prior
                change=fields-previous_fields
                if not tiles:
                    state=np.zeros_like(fields,dtype=np.int8)
                    cycles=state.copy()
                transition=(abs(change)>=.10) & (np.sign(change)!=state)
                state[transition]=np.sign(change[transition])
                tiles.append(transition)
                cycles+=transition
                if len(tiles)>24:
                    cycles-=tiles.pop(0)
                blocks=np.argwhere(cycles>=8).tolist()
                # Count alternating changes of at least a tenth of white,
                # retaining sign across quiet frames. Four complete pairs
                # inside one second flag a pixel for closer inspection.
                sign=np.sign(delta).astype(np.int8)
                active=abs(delta)>=.10
                if not history:
                    direction=np.zeros_like(sign)
                    rolling=np.zeros_like(sign)
                edge=active & (sign!=direction)
                direction[active]=sign[active]
                history.append(edge)
                rolling+=edge
                if len(history)>24:
                    rolling-=history.pop(0)
                flashes.append(int((rolling>=8).sum()))
                rows.append(dict(file=path.name,mean=float(y.mean()),
                    delta=float(abs(delta.mean())),area=float(active.mean()),repeating=flashes[-1],tiles=blocks))
                if size==(960,540):
                    # Retain the worst second for each pixel, regardless
                    # of where that second starts in the shot.
                    highest=rolling.copy() if highest is None else np.maximum(highest,rolling)
                    rows[-1]["peak_pairs"]=int(rolling.max())//2
            prior=y
            previous_fields=fields
        if highest is not None:
            # White on black, one pixel per sample. This is a diagnostic
            # mask over the entire duration, not a new production plate.
            Image.fromarray(((highest>=8)*255).astype(np.uint8)).save(folder/("edges_"+directory.name+".png"))
        if rows:
            (folder/("light_"+directory.name+".json")).write_text(json.dumps(rows,indent=1))
            print(directory.name,len(rows)+1,max(r["delta"] for r in rows),max(r["area"] for r in rows),max(flashes))


if __name__=="__main__":
    print({name:v["visible"] for name,v in visibility().items() if v["visible"]})
    luminance()

