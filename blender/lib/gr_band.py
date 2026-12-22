"""Glass Room band. pose(edit_frame) accepts random seeks including the first call.
FK and pole solver adapted from all-systems-operational/blender/perf.py,
beat weighting from perf_band.py and local grips from perf_grips.py (MIT).
All matrices here are in player-collection space, in metres. The five
collections are appended, so no shared library action or data is changed.

Reference implementation
MIT License

Copyright (c) 2026 Albert Armea

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
from bisect import bisect_left, bisect_right
from math import pi, sin, cos, sqrt, tau
import json
import random
import bpy
from mathutils import Matrix, Vector as V
from sr_kit import ROOT

MUSIC = json.loads((ROOT / "timing/music_map.json").read_text())
SEED = json.loads((ROOT / "config/seeds.json").read_text())["band"]
CHORUS = 1878
SHOTS = json.loads((ROOT/"timing/map.json").read_text())["shots"]
START = {s["id"]:s["start_frame"] for s in SHOTS}
LENGTH = {s["id"]:s["frames"] for s in SHOTS}
NAMES = dict(vibes="Vibes", bongos="Bongos", bass="Bass", drums="Kit", trumpet="Horn")
SIDES = ("Right", "Left")
Z = V((0,0,1))
T = Matrix.Translation
I = Matrix.Identity(4)


def rotation(axis, angle, pivot=(0,0,0)):
    p = V(pivot)
    return T(p) @ Matrix.Rotation(angle,4,axis) @ T(-p)


def ease(x):
    x = min(1,max(0,x))
    return x*x*(3-2*x)


def beat(f):
    times = MUSIC["beat_frames"]
    i = min(len(times)-2,max(0,bisect_right(times,f)-1))
    return i+(f-times[i])/(times[i+1]-times[i])


def span(part,f):
    return next(((a,b) for a,b in MUSIC["playing"][part] if a<=f<=b),None)


def weight(part,f):
    bounds = span(part,f)
    if not bounds:
        return 0.
    a,b = bounds
    return ease((f-a+1)/6)*ease((b-f+1)/6)


def hits(part):
    # The broad-band onset finder still picks up quiet bleed in the rests.
    return [h for h in MUSIC["hits"][part] if span(part.split("_")[0],h["f"])]


def holds():
    """In a general rest even the idle shifts and preparations stop."""
    active = [False]*MUSIC["n_frames"]
    for ranges in MUSIC["playing"].values():
        for first,last in ranges:
            for f in range(first,last+1):
                active[f]=True
    result={}
    first=0
    for end,on in enumerate(active+[True]):
        if on:
            for frame in range(first,end):
                result[frame]=(first+end-1)//2
            first=end+1
    return result


HOLDS=holds()
# Count the eight preparatory frames on the moving part of the take.
# If a caesura interrupts a pickup, keep the horn at its last height
# through the pause. Silent frames never advance the player's hands.
def phrase_clock():
    clock=[]
    tick=0
    for frame in range(MUSIC["n_frames"]):
        if frame not in HOLDS:
            tick+=1
        clock.append(tick)
    return clock


CLOCK=phrase_clock()


class Line:
    """One limb. Interpolate destinations only between neighbouring notes."""
    def __init__(self, events):
        self.events = events
        self.times = [e["f"] for e in events]

    def pair(self, f):
        i = bisect_right(self.times,f)
        return self.events[i-1] if i else None, self.events[i] if i<len(self.times) else None

    def travel(self,f,home,target,duration=7,settle=0):
        p,n = self.pair(f)
        if p and n and n["f"]-p["f"] < 2*duration+5:
            arrive = max(p["f"]+1,n["f"]-settle)
            start = max(p["f"],arrive-duration)
            return target(p)+(target(n)-target(p))*ease((f-start)/(arrive-start))
        if n and n["f"]-f<=duration+settle:
            return home+(target(n)-home)*ease(1-(n["f"]-settle-f)/duration)
        if p:
            return home+(target(p)-home)*(1-ease((f-p["f"]-2)/duration))
        return home

    def height(self,f,hover,amount,anticipate=4):
        p,n = self.pair(f)
        if p and f==p["f"]:
            return 0.
        strength = 0.
        if p:
            dt=f-p["f"]
            strength = p["strength"]*.73*(1-ease((dt-1)/6))
        if n:
            dt=n["f"]-f
            strength=max(strength,n["strength"]*ease(1-(dt-2)/anticipate))
        h=hover+amount*strength
        if n and n["f"]-f==1:
            h *= .65
        if p and n:
            h *= .48+.52*ease((n["f"]-p["f"]-2)/4)
        return h


class Player:
    collection_name = staticmethod(NAMES.__getitem__)

    def __init__(self, part):
        self.part = part
        self.group = bpy.data.collections[self.collection_name(part)]
        self.objects = list(self.group.objects)
        self.rig = next(o for o in self.group.all_objects if o.type=="ARMATURE")
        self.bones = {b.name.split(":")[-1]: b for b in self.rig.pose.bones}
        self.origin = {n:self.rig.matrix_world @ b.matrix for n,b in self.bones.items()}
        self.base = {n:b.matrix_basis.copy() for n,b in self.bones.items()}
        self.start = {o:o.matrix_world.copy() for o in self.objects}
        self.phase = random.Random(SEED+list(NAMES).index(part)).uniform(-.3,.3)
        self.moved = {}
        self.held = {}
        self.metrics = {}

    def set(self, name, transform, parent=I):
        # Express a desired collection-space displacement as a local bone
        # basis. Parent and child rest matrices cancel out of this product.
        rest = self.origin[name]
        self.bones[name].matrix_basis = self.base[name] @ rest.inverted() @ parent.inverted() @ transform @ rest
        self.moved[name] = transform

    def at(self,name):
        return self.origin[name].translation

    def carry(self,o,transform):
        o.matrix_world = transform @ self.start[o]
        self.held[o] = transform

    def arm(self,side,grip):
        # Keep the hand orientation relative to the instrument. The elbow
        # plane follows the original pose rather than flipping near extension.
        upper, fore, hand = [side+b for b in ("Arm","ForeArm","Hand")]
        a,b,c = [self.at(n) for n in (upper,fore,hand)]
        shoulder = self.sway @ a
        goal = grip @ c
        u = goal-shoulder
        l1,l2 = (b-a).length,(c-b).length
        reach = min(l1+l2-.00015,u.length)
        u.normalize()
        extra = goal-shoulder-u*reach
        self.metrics[side+" extension"] = extra.length
        shoulder += extra
        pole = b-a
        pole -= (c-a).normalized()*pole.dot((c-a).normalized())
        if self.part=="vibes":
            pole = pole.normalized().lerp(V((.91 if side=="Left" else -.91,.51,-.63)),self.energy)
        if self.part=="drums":
            pole=V((.88 if side=="Left" else -.88,.23,-1.28))
        pole -= u*pole.dot(u)
        along = (l1*l1-l2*l2+reach*reach)/(2*reach)
        elbow = shoulder + u*along + pole.normalized()*sqrt(max(0,l1*l1-along**2))
        def align(x,y,p,q):
            return T(p) @ (y-x).rotation_difference(q-p).to_matrix().to_4x4() @ T(-x)
        shoulder_move=T(extra) @ self.sway
        self.set(side+"Shoulder",shoulder_move,self.sway)
        first = align(a,b,shoulder,elbow)
        second = align(b,c,elbow,goal)
        self.set(upper,first,shoulder_move)
        self.set(fore,second,first)
        self.set(hand,grip,second)

    def pose(self,f):
        f=HOLDS.get(f,f)
        self.metrics = {}
        self.f = f
        self.beat = beat(f)
        self.energy = weight(self.part,f)
        self.env = MUSIC["env"][self.part][f]
        room = max(weight(p,f) for p in NAMES)
        rhythm = tau*(self.beat-self.phase)
        self.pulse = (.24*room+.76*self.energy)*(.5+.5*cos(rhythm))
        self.shift = (.32*room+.68*self.energy)*sin(rhythm/6+self.phase)
        spine = self.at("Spine")
        self.sway = rotation("Y",.058*self.shift,spine) @ rotation("X",.067*self.pulse,spine)
        self.set("Spine", self.sway)
        self.nod = self.sway @ rotation("X",.074*self.pulse,self.at("Head"))
        self.set("Head",self.nod,self.sway)
        self.play(f)
        self.rig.update_tag()


class Vibes(Player):
    def __init__(self,part):
        super().__init__(part)
        # The two rows on this particular prop have 24 and 17 keys.
        # Lay out chromatic pitches with bass at the player's left (+X).
        keys=[o for o in self.objects if o.name.startswith("Key")]
        rows=sorted(keys,key=lambda o:-o.location.x)
        naturals=[o for o in rows if o.location.z<.91]
        sharps=[o for o in rows if o.location.z>.91]
        black={1,3,6,8,10}
        tracks=[[],[]]
        notes=hits(part)
        # The sounding pitches in this take use exactly 24 natural notes.
        # Assign distinct bars in order, omitting unused pitches in the
        # octave above the standard range. Match accidentals by position.
        white=sorted({h["midi"] for h in notes if h["midi"]%12 not in black})
        for h in notes:
            m=h["midi"]
            row=sharps if m%12 in black else naturals
            if row is naturals:
                key=naturals[white.index(m)]
            else:
                pos=bisect_left(white,m)
                x=(naturals[pos-1].location.x+naturals[pos].location.x)*.5
                key=min(sharps,key=lambda o:abs(o.location.x-x))
            tip = self.start[key].translation + V((0,.038 if row is sharps else 0,.0325))
            j=int(tip.x>0)
            tracks[j].append(dict(h,tip=tip))
        self.lines = list(map(Line,tracks))
        self.heads = sorted((o for o in self.objects if o.name.startswith("Yarn")),key=lambda o:o.location.x)
        self.shafts = [self.objects[self.objects.index(o)-1] for o in self.heads]
        self.tools = self.heads+self.shafts

    def play(self,f):
        for i,side in enumerate(SIDES):
            s = 2*i-1
            line,head,shaft = self.lines[i],self.heads[i],self.shafts[i]
            old = self.start[head].translation
            home = V((s*.348,-.43,.9175))
            dest=line.travel(f,home,lambda h:h["tip"])
            lift=line.height(f,.067,.109)
            goal=dest+Z*lift
            # Rotate wrist, shaft and yarn together about the hand. Keep
            # the two wrists on their own sides of middle C.
            # Use the centre of the original hold (22% handle behind it).
            pivot = old+(self.start[shaft].translation-old)/.61
            reach = ease((abs(dest.x)-.12)/.37)
            rear = ease((-.43-dest.y)/.19)
            direction = V((s*(-.148+.204*reach),-.113-.086*rear,
                           -.154 + .66*lift + .023*rear))
            swing = (old-pivot).rotation_difference(direction).to_matrix().to_4x4()
            grip = T(goal) @ swing @ T(-old)
            # Return to the library hold when this hand has a gap.
            prev,nxt = line.pair(f)
            gap = min(f-prev["f"] if prev else 99,nxt["f"]-f if nxt else 99)
            rest = ease((gap-6)/9)
            grip = grip.lerp(I,rest)
            self.arm(side,grip)
            self.carry(head,grip)
            self.carry(shaft,grip)
            self.metrics[side+" key"] = (grip @ old).z-dest.z


def hand_skin(player):
    """Skin points with hand weights, in instrument space at the library pose."""
    body = next(o for o in player.group.all_objects if o.name.startswith("Human.") and o.name.split(".")[1].isdigit())
    obj = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    groups = {g.index:g.name.split(":")[-1] for g in obj.vertex_groups}
    result = {side:[] for side in SIDES}
    for v in obj.data.vertices:
        for w in v.groups:
            name = groups.get(w.group,"")
            if "Hand" in name and w.weight>.21:
                side = name.split("Hand")[0]
                if side in result:
                    result[side].append((obj.matrix_world @ v.co,name))
                break
    return result


class Bongos(Player):
    def __init__(self,part):
        super().__init__(part)
        self.bun = self.objects[0]
        self.pads = hand_skin(self)
        self.contact = [min(self.pads[s],key=lambda p:p[0].z)[0] for s in SIDES]
        tracks=[[],[]]
        last,hand=-100,0
        for h in hits(part):
            drum = int(h["drum"]=="lo")
            # The near and far halves of each skin give the hands
            # independent lanes for alternating double strokes.
            hand = 1-hand if h["f"]-last<=4 else drum
            tracks[hand].append(dict(h,x=(2*drum-1)*.116-.012))
            last = h["f"]
        self.lines=list(map(Line,tracks))

    def play(self,f):
        self.carry(self.bun,self.nod)
        for i,side in enumerate(SIDES):
            s = i*2-1
            x = self.lines[i].travel(f,s*.116-.012,lambda h:h["x"],4)
            z = self.lines[i].height(f,.043,.092)
            if not self.energy:
                z=.002
            # At impact the loose fingertips reach the hide first.
            # Most of the recoil comes from the wrist.
            pad = self.contact[i]
            palm = V((x,-.485+s*.044,1.0214+z))
            turn = rotation("Y",-.54*ease(z/.128))
            grip = T(palm) @ turn @ T(-pad)
            self.arm(side,grip)
            self.metrics[side+" skin"] = (grip @ pad).z-1.021


class Bass(Player):
    """Pizzicato. Keep both grips relative to the bass as it rocks on the pin."""
    def __init__(self,part):
        super().__init__(part)
        self.line = Line(hits(part))
        self.pin = (.237,-.224,0)
        self.yaw = rotation("Z",-.165,self.pin)
        skin = hand_skin(self)
        # Tangency at the G-side edge of the outer gut. In the approved
        # pose the index already hooks around, so work from its fleshy pad.
        points=[self.yaw.inverted() @ v for v,n in skin["Right"] if "Index" in n]
        self.pad=max(points,key=lambda v:v.x)
        self.pluck=V((0,0,1.088))
        self.pluck.xy=self.string(1.088).xy
        self.pluck.x-=.0017

    @staticmethod
    def string(z):
        return V((.171,-.436,.629)).lerp(V((.237-.043*1.61-.0156,-.345,1.61)),(z-.629)/.981)

    def play(self,f):
        rock=rotation("Y",.023*self.shift-.021*self.pulse,self.pin)
        for o in self.objects:
            self.carry(o,rock)
        local=rock @ self.yaw
        inv=self.yaw.inverted()
        slide=self.line.travel(f,0.,lambda h:(38-h["midi"])*.009,5,1)
        # At the heel the back of the neck widens. Roll around the stopping
        # fingertip, making room for the thumb without lifting the pad.
        heel=ease((-slide-.064)/.069)
        roll=rotation("Z",-.32*heel,inv @ self.at("LeftHandPinky3"))
        stop=local @ T((.004-.043*slide,.093*slide-.003,slide)) @ roll @ inv
        self.arm("Left",stop)
        self.set("LeftHandThumb1",stop @ rotation("Z",-.89,self.at("LeftHandThumb1")),stop)
        # First joint unhooks after the pluck. Pull away from the board
        # before setting the fingertip back on the string.
        recoil=self.line.height(f,.014,.036,2) if self.energy else .011
        curl=rotation("Y",recoil*3,self.at("RightHandIndex1"))
        target=self.pluck+V((-recoil,-recoil*.51,recoil*.3))
        pad=inv @ curl @ self.yaw @ self.pad
        grip=local @ T(target-pad) @ inv
        self.arm("Right",grip)
        self.set("RightHandIndex1",grip @ curl,grip)
        self.metrics["pluck"]=(grip @ curl @ self.yaw @ self.pad-local @ self.pluck).length


class Drums(Player):
    SNARE = V((0,-.433,.7816))
    RIDE = V((-.451,-.455,1.232))
    AXLE = V((-.254,-.607,.133))

    def __init__(self,part):
        super().__init__(part)
        self.tools=self.objects[6:62]
        self.kick=Line(hits("drums_kick"))
        self.cymbal=Line(hits("drums_cymbal"))
        # A cymbal stroke and snare accent often coincide. Lead with the
        # other hand if there isn't time for a round trip to the ride.
        rolls=[[],[]]
        for hit in hits("drums_accent"):
            rolls[self.near_ride(hit["f"])<10].append(hit)
        self.accents=list(map(Line,rolls))
        downs=MUSIC["downbeat_frames"]
        times=MUSIC["beat_frames"]
        hats=[]
        for i,f in enumerate(times):
            bar=max(0,bisect_right(downs,f)-1)
            if (i-bisect_left(times,downs[bar]))%2==1 and span(part,f):
                hats.append(dict(f=f,strength=.58))
        self.hat=Line(hats)
        # A second linked treadle sits under the player's left shoe with
        # a short floor linkage to the hat stand.
        self.remote=self.objects[0].copy()
        self.remote.name="Remote treadle"
        self.remote.location.x=self.at("LeftFoot").x
        self.group.objects.link(self.remote)
        self.start[self.remote]=T((self.remote.location.x+.254,0,0)) @ self.start[self.objects[0]]
        self.objects.append(self.remote)
        link=self.objects[3].copy()
        link.name="Hat floor linkage"
        link.location=(.36,-.466,.013)
        link.scale.z*=1.9
        self.group.objects.link(link)
        self.anchor={}
        self.phase_at=[]
        phase=0
        for f,strength in enumerate(MUSIC["env"]["drums_brush"]):
            phase+=weight(part,f)*(.18+.37*strength)
            self.phase_at.append(phase)

    def near_ride(self,f):
        return min((abs(h["f"]-f) for h in self.cymbal.pair(f) if h),default=99)

    def pedal(self,side,lift):
        foot=side+"Foot"
        thigh,shin=side+"UpLeg",side+"Leg"
        a,b,c=[self.at(n) for n in (thigh,shin,foot)]
        toe=c+V((0,-.16,.018-c.z))
        self.anchor[side]=self.origin[foot].inverted() @ toe
        rock=rotation("X",lift,toe)
        end=rock @ c
        v=end-a
        pole=b-a
        mid=(v.length_squared+(a-b).length_squared-(b-c).length_squared)/(2*v.length)
        v.normalize()
        knee=a+v*mid+(pole-v*pole.dot(v)).normalized()*sqrt(max(0,pole.length_squared-mid*mid))
        first=T(a) @ (b-a).rotation_difference(knee-a).to_matrix().to_4x4() @ T(-a)
        second=T(knee) @ (c-b).rotation_difference(end-knee).to_matrix().to_4x4() @ T(-b)
        self.set(thigh,first)
        self.set(shin,second,first)
        self.set(foot,rock,second)
        treadle=self.objects[0] if side=="Right" else self.remote
        self.carry(treadle,rotation("X",lift*.68,(c.x,-.606,.018)))
        if side=="Right":
            hit=rotation("X",-1.83*lift,self.AXLE)
            for o in self.objects[4:6]:
                self.carry(o,hit)
            self.metrics["felt"]=(hit @ self.start[self.objects[5]].translation).y+.605

    def brush(self,i,side,reach):
        pieces=self.tools[i*28:(i+1)*28]
        tip=V((.406,-.514,1.13) if i else (-.079,-.45,.821))
        old=(tip-self.start[pieces[0]].translation).normalized()
        s=i*2-1
        w=MUSIC["env"]["drums_brush"][self.f]
        theta=self.phase_at[self.f]+i*pi
        radius=(.013+.033*w)*self.energy
        head=self.SNARE+V((s*.061+radius*cos(theta),.81*radius*sin(theta),0))
        accent=self.accents[i]
        flour=accent.height(self.f,0,.099)
        if not self.energy:
            flour=.025
        # Strike tangentially, wire tips following the sloped bronze.
        slope=rotation("X",.12)
        ride=self.RIDE+slope @ V((.0,.096,.00160))
        tap=self.cymbal.height(self.f,.034,.106)
        target=(head+Z*flour).lerp(ride+Z*tap,reach)
        direction=V((-s*.69,-.46,-.55+flour*1.45)).lerp(slope @ V((-.32,-.94,-.09+tap*3.85)),reach)
        direction.normalize()
        spread=old.cross(V((0,1,0))).normalized()
        new=Z.lerp(slope @ Z,reach).cross(direction).normalized()
        # The fan is symmetrical. Keep the wrist on the same side of the grip.
        def basis(axis,fan):
            return Matrix([axis,fan,axis.cross(fan)]).transposed().to_4x4()
        swing=basis(direction,new) @ basis(old,spread).transposed()
        grip=T(target) @ swing @ T(-tip)
        for o in pieces:
            self.carry(o,grip)
        self.arm(side,grip)
        self.metrics[side+" snare"]=(grip @ tip-head).length
        if not i:
            self.metrics["ride"]=(grip @ tip-ride).length

    def play(self,f):
        reach=ease((10-self.near_ride(f))/9)
        # A single trip to the ride for a run of taps. Stay there between them.
        prev,nxt=self.cymbal.pair(f)
        if prev and nxt and nxt["f"]-prev["f"]<14:
            reach=1.
        if any(abs(f-t)<2 for t in self.accents[0].times):
            reach=0.
        self.brush(0,"Right",reach)
        self.brush(1,"Left",0.)
        for side,line in zip(SIDES,(self.kick,self.hat)):
            lift=line.height(f,.088,.156) if self.energy else .078
            self.pedal(side,lift)
            self.metrics[side+" pedal"]=.16*sin(lift)


class Trumpet(Player):
    FINGERS = ("Index","Middle","Ring")
    # The brass track gives onsets but not valve numbers. Choose successive
    # fingerings from a scale (one, one and two, two, two and three, ...).
    VALVES = (1,3,2,6,1,5,2,3)
    LEAD_IN = 8

    def __init__(self,part):
        super().__init__(part)
        self.mouth=self.start[self.objects[0]].translation+V((0,.17,0))
        self.line=Line([dict(h, mask=self.VALVES[i%len(self.VALVES)])
                        for i,h in enumerate(hits("trumpet_notes"))])
        pads=hand_skin(self)["Right"]
        self.pads=[min((v for v,n in pads if n.endswith(d+"3")),key=lambda v:v.z)
                   for d in self.FINGERS]

    def play(self,f):
        tick=CLOCK[f]
        raised=max(ease(1+(tick-CLOCK[h["f0"]])/self.LEAD_IN)*ease(1+(CLOCK[h["f1"]]-tick)/9)
                   for h in MUSIC["trumpet_phrases"])
        down=1-raised
        horn=self.nod @ T((0,-.045*down,-.236*down)) @ rotation(
            "X",.364*down-raised*(.046+self.env*.23),self.mouth)
        self.articulate(f,horn)

    def articulate(self,f,horn):
        prev,upcoming=self.line.pair(f)
        fingering=prev["mask"] if prev and span(self.part,f) else 0
        for o in self.objects:
            self.carry(o,horn)
        left=horn @ T((.009,-.051,-.017))
        self.arm("Left",left)
        self.set("LeftHandThumb1",left @ rotation("Z",-.90,self.at("LeftHandThumb1")),left)
        hand=horn @ T((0,0,.012))
        self.arm("Right",hand)
        self.set("RightHandPinky1",hand @ rotation("Z",.48,self.at("RightHandPinky1")),hand)
        for j,digit in enumerate(self.FINGERS):
            pressed=bool(fingering & (1<<j))
            stroke=.011 if pressed else 0.
            if prev and f-prev["f"]>2:
                stroke*=1-ease((f-prev["f"]-2)/3)
            if upcoming and upcoming["f"]==f+1 and upcoming["mask"] & (1<<j):
                stroke=.003
            piston=horn @ T(-Z*stroke)
            stem,button=self.objects[7+3*j:9+3*j]
            self.carry(stem,piston)
            self.carry(button,piston)
            # Flex the first two joints together, retaining the fingertips
            # directly above the pistons as the whole instrument tilts.
            name="RightHand"+digit
            a,b,c=[self.at(name+str(n)) for n in (1,2,3)]
            cap=self.start[button].translation+Z*(.0029-stroke-.012)
            dest=c+cap-self.pads[j]
            u=(dest-a).normalized()
            pole=(b-a)-u.dot(b-a)*u
            r=max(.001,(dest-a).length)
            t=(r*r+(b-a).length_squared-(c-b).length_squared)/(2*r)
            bend=a+u*t+pole.normalized()*sqrt(max(0,(b-a).length_squared-t*t))
            first=hand @ T(a) @ (b-a).rotation_difference(bend-a).to_matrix().to_4x4() @ T(-a)
            last=hand @ T(bend) @ (c-b).rotation_difference(dest-bend).to_matrix().to_4x4() @ T(-b)
            self.set(name+"1",first,hand)
            self.set(name+"2",last,first)
            self.set(name+"3",hand @ T(dest-c),last)
            self.metrics[digit+" travel"]=stroke
        self.metrics["lips"]=(horn @ self.mouth-self.nod @ self.mouth).length


PLAYERS = {"bongos":Bongos, "bass":Bass, "drums":Drums, "trumpet":Trumpet, "vibes":Vibes}


class Band:
    def __init__(self,parts=None):
        bpy.context.view_layer.update()
        self.players = [PLAYERS[p](p) for p in (parts or NAMES)]

    def pose(self,f):
        for player in self.players:
            player.pose(f)
        return self.players


def edit_frame(view, frame):
    """Shot IDs include the lettered pickups. Detail views have no clock."""
    return START[view]+frame-1 if view in START else CHORUS


def ensemble(parts=None, version="v1"):
    if version == "v1":
        return Band(parts)
    if version == "v2":
        from gr_band_v2 import Performance
        return Performance(parts)
    raise ValueError("Select band=v1 or band=v2")


def from_stage(version="v1"):
    """Only the full-stage builds place band collections in the shot."""
    mounted = {o.instance_collection.name for o in bpy.context.scene.objects
               if o.instance_collection and not o.hide_render}
    parts = [part for part,name in NAMES.items() if name in mounted]
    return ensemble(parts, version) if parts else None


def perform(ensemble, view, frame):
    if ensemble:
        return ensemble.pose(edit_frame(view,frame))
    return []

