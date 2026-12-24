"""Redraw selection, in inclusive shot-local frames at 24 fps.

'Clear' means an unobstructed likeness including readable profiles. A hand
against a cheek counts as clear if the eyes, nose and mouth still read.
The reviewed intervals below belong to the current edit and these cameras.
Other seats use the first-hit facial zones. Every hidden interval is the
complement of clear over the FULL cut, including when a body leaves frame.
"""
REFERENCE=('blue','glass','redstole','left51','moustache51','shawl51','grey51','bob51')
# Overrides from the beauty and face crops, including the previously
# approved 51a which has height measurements but no per-zone data.
REVIEWED={
 '14':dict(blue=[(1,86)],redstole=[(1,86)],glass=[(1,86)],bob51=[(1,86)],
           grey51=[(19,37),(43,59),(63,79),(83,86)],shawl51=[],moustache51=[]),
 '15a':dict(blue=[(1,104)],redstole=[(1,104)],glass=[(1,20),(25,39),(43,68),(76,104)],
            grey51=[],bob51=[(1,24),(40,104)]),
 '25':dict(bob51=[(124,125)],applaud_04=[(1,64)],aside_15=[(68,83)]),
 '33':dict(blue=[(1,77)],redstole=[(1,127)],glass=[(1,33),(47,60),(74,127)],
           grey51=[(1,127)],bob51=[(1,127)]),
 '35':dict(blue=[(1,49),(125,159),(205,211)],glass=[(1,57),(116,169),(194,211)],
           redstole=[],bob51=[],shawl51=[]),
 '51a':dict(left51=[(1,61)],shawl51=[(1,61)],moustache51=[(1,20),(35,61)],
            grey51=[(1,38),(47,61)]),
 '51b':dict(moustache51=[(295,387)],grey51=[(295,387)],bob51=[(295,387)]),
 '54':dict(left51=[],moustache51=[],shawl51=[]),
 '55':dict(left51=[],moustache51=[]),
}
# Keep the key inside the interval and out of a fast camera move. Prefer a
# well lit three-quarter view where there is a choice.
PICKS={
 ('14','blue'):[32],('14','glass'):[32],('14','redstole'):[36],
 ('15a','glass'):[9,33,53,85],('15a','bob51'):[14,57],
 ('25','bob51'):[125],('25','aside_15'):[73],
 ('33','glass'):[12,54,84],('33','blue'):[51],
 ('35','glass'):[29,141,202],('35','blue'):[34,140,208],
 ('51a','grey51'):[15,55],('51a','left51'):[40],('51a','shawl51'):[39],
 ('51a','moustache51'):[9,53],('51b','grey51'):[378],
 ('51b','bob51'):[304],('51b','moustache51'):[349],
}
NOTES={
 ('14','moustache51'):'Foreground obstruction, then cropped at the edge.',
 ('14','grey51'):'Lamp shade and passing gloves. Small even at best.',
 ('15a','glass'):'Coupe and glove, then his own cupped hand.',
 ('15a','grey51'):'Behind blue and glass.',
 ('15a','bob51'):'The raised drink and sleeve cross the background.',
 ('25','bob51'):'Enters at the right edge. Last frame gives the most face.',
 ('33','glass'):'Blue passes in front. His cupped hand masks the mouth twice.',
 ('33','blue'):'Turns away to profile and then behind the bob.',
 ('35','redstole'):'Only a narrow, partly hidden profile. The best partial view is at 144.',
 ('35','bob51'):'Back of head, gloved hands in the foreground.',
 ('51a','shawl51'):'Cupped hands flank the face early. The centre stays visible.',
 ('51a','moustache51'):'The pointing hand crosses his lower face.',
 ('51a','grey51'):'Tight to the right edge during his lean.',
 ('54','moustache51'):'A partial profile at the bottom of the frame.',
 ('55','moustache51'):'Top of head only.',
}

def runs(values):
    spans=[]
    for f in values:
        if spans and f==spans[-1][1]+1:spans[-1][1]=f
        else:spans.append([f,f])
    return spans

def exposure(q):
    # Projected surface in 1080p. Do not mistake the back of a jaw or
    # one strip of forehead near the camera for a usable source face.
    x,y,r,b=q['box']
    other,l,t,n,m=q['zones']
    h=b-y
    if x==0 or y==0 or r==1920 or b==1080:return False
    return (h>=12 and r-x>.36*h and sum(q['zones'])>.185*h*h
            and max(l,t)>.009*h*h and n>.009*h*h and m>.007*h*h)

def rating(q):
    _,a,b,n,m=q['zones']
    return min(max(a,b),m,n)*3+min(a,b)*2+sum(q['zones'])*.12

def schedule(clip,actor,measure):
    frames=sorted(measure)
    spans=REVIEWED.get(clip,{}).get(actor)
    zones={f:info['portraits'][actor] for f,info in measure.items() if actor in info.get('portraits',{})}
    heights={f:info['face_px'].get(actor,0) for f,info in measure.items()}
    if actor=='owner':spans=[]
    if spans is None:
        assert actor not in REFERENCE,(clip,actor)
        if clip=='51a':
            peak=max(heights.values())
            good=[f for f,h in heights.items() if h>=max(12,peak*.80)]
        else:good=[f for f,q in zones.items() if exposure(q)]
        spans=runs(good)
    clear={f for a,b in spans for f in range(a,b+1)}
    hidden=runs(f for f in frames if f not in clear)
    assert clear.issubset(frames) and all(heights[f]>0 for f in clear),(clip,actor)
    def score(f):
        return rating(zones[f]) if f in zones else heights[f]
    keys=PICKS.get((clip,actor)) or [max(range(a,b+1),key=score) for a,b in spans]
    assert len(keys)==len(spans) and all(a<=f<=b for f,(a,b) in zip(keys,spans))
    result=dict(clear=spans,hidden=hidden,keyframes=keys)
    if keys:
        best=max(keys,key=score)
        result['preferred_frame']=best
        if best in zones:result['preferred_face_xyxy']=zones[best]['box']
    if actor=='owner':result['note']='Rear view only.'
    if (clip,actor) in NOTES:result['note']=NOTES[clip,actor]
    return result

