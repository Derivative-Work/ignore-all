"""Measure the posed bones, including the figure's built-in abduction."""
from math import degrees, atan2
from gr_hands import SIDES,DIGITS
import json

def angles(bones,side):
    hand=side+'Hand'
    wrist=bones[hand].head
    fore=wrist-bones[side+'ForeArm'].head
    f=(bones[hand+'Middle1'].head-wrist).normalized()
    n=f.cross(bones[hand+'Index1'].head-bones[hand+'Pinky1'].head).normalized()
    if side=='Right':n.negate()
    def vector(digit,i):
        b=bones[hand+digit+str(i)]
        return (b.tail-b.head).normalized()
    def row(digit):
        dirs=[vector(digit,i) for i in (1,2,3)]
        flex=[0]+[degrees(atan2(t.dot(n),t.dot(f))) for t in dirs]
        return [round((v-u+180)%360-180,2) for u,v in zip(flex,flex[1:])]
    return dict(wrist=round(degrees(f.angle(fore)),2),
                roll_axis=[round(x,5) for x in n],
                curls=[row(digit) for digit in DIGITS],
                thumb=[round(degrees(vector('Thumb',i).angle(vector('Thumb',i+1))),2) for i in (1,2)])

def record(people,f,dest):
    out={i:{side:angles(p.bones,side) for side in SIDES} for i,p in enumerate(people)}
    (dest/f'hands_{f:03}.json').write_text(json.dumps(out))

