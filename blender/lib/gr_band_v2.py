"""Second, opt-in performance of the Glass Room arrangement.

Use v1's assignment of notes, keys, hands, pedals and valve combinations.
Only a hand or a tool is constrained by a strike. The rest of the actor
can move *through* that pose. Score envelopes are prepared once, so a
cut, a backwards seek and a sequential render all get the same follow-through.
"""
from math import sin, cos, tau, pi, exp
from random import Random
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
import gr_band as score
import gr_band_costume as costumes
from gr_motion import Body, filtered, follow, around, unit, smooth, T, Z

MUSIC = score.MUSIC
SIDES = score.SIDES
COUNT = MUSIC["n_frames"]
TIME = np.arange(COUNT)
# Keep mapped contacts on the short subdivisions just before 48,
# but count the four sixteenths as a single transfer of body weight.
beats = MUSIC["beat_frames"]
BEAT = np.interp(TIME, beats, np.r_[0.,np.cumsum(np.where(np.diff(beats)<=4,.25,1.))])
BACKBEAT = np.zeros(COUNT)
for i, f in enumerate(MUSIC["beat_frames"]):
    down = MUSIC["downbeat_frames"][max(0, score.bisect_right(MUSIC["downbeat_frames"],f)-1)]
    if (i-score.bisect_left(MUSIC["beat_frames"],down))%2:
        BACKBEAT[f] = 1.
BACKBEAT = filtered(BACKBEAT, 2.62)*6.5
HOUSE = filtered([float(f not in score.HOLDS) for f in TIME], 5.)


def impulses(events, weight=lambda h:h["strength"]):
    out = np.zeros(COUNT)
    for h in events:
        out[h["f"]] = weight(h)
    return out


def window(f, first, last, before, after):
    return smooth(1+(f-first)/before)*smooth(1+(last-f)/after)


class Stroke(score.Line):
    """Two asymmetric arcs between contact poses, shortened on doubles."""
    def __init__(self,line,rng):
        super().__init__([dict(h, height=rng.uniform(.86,1.15), speed=rng.uniform(.83,1.16),
                               sweep=rng.uniform(-1,1)) for h in line.events])

    def arc(self, f, rest, height, width=6):
        a,b = self.pair(f)
        since = f-a["f"] if a else 1e4
        until = b["f"]-f if b else 1e4
        if since==0:
            return 0.,0.,0.
        # A single impulse on a fast repetition, with an earlier peak
        # on the rebound than on the preparatory stroke.
        interval = since+until
        room = min(1.,(interval/7.)**1.3)
        lift, curve, snap = 0.,0.,0.
        for event,dt,direction in ((a,since,1),(b,until,-1)):
            if not event:
                continue
            strength = event["strength"]*event["height"]
            t = dt/(width*event["speed"]*(1.15 if direction>0 else 1))
            weight = (1-smooth(t)) * strength
            lift += weight*(.74 if direction>0 else 1.)
            curve += weight*event["sweep"]
            snap += direction*weight
        # A fast return at the bottom and a softer apex.
        path = sin(pi*.5*unit(min(since/1.7,until/2.45)))
        return (rest+height*lift)*room*path, curve*room*path, snap*room*path


class Musician(Body):
    collection_name = staticmethod(costumes.name)
    # Beats per weight transfer, offset from the downbeat, seconds per breath
    rhythm = (4.,0.,4.)

    def __init__(self,part):
        super().__init__(part)
        self.rng = Random(score.SEED+117*list(score.NAMES).index(part))
        self.prepare_body()
        self.wardrobe = costumes.Wardrobe(self)
        self.arrange()
        self.body_score()

    def arrange(self):
        pass

    def body_score(self):
        cycle, phase, seconds = self.rhythm
        rng = self.rng
        strikes = score.hits("drums_accent" if self.part=="drums" else
                             "trumpet_notes" if self.part=="trumpet" else self.part)
        attack = impulses(strikes)
        self.active = filtered([float(bool(score.span(self.part,f))) for f in TIME],4)
        self.level = filtered(MUSIC["env"][self.part],3)
        self.focus = .12 + HOUSE*.23+self.active*.42+self.level*.23
        self.press = np.tanh(filtered(attack,2.45,1)*9)
        self.after = follow(self.press,2.05)
        self.prepare = np.tanh(filtered(attack,2.35,4)*8)
        start = rng.uniform(0,tau)
        theta = tau*(BEAT-phase) + .21*np.sin(TIME/33+start)
        self.pocket = .5-.5*np.cos(theta)
        self.swing = (.76*np.sin(theta/cycle+start)+.24*np.sin(TIME/26+start*.6))*self.focus
        self.rock = (.62*np.sin(theta/2+start*.5)+.38*np.sin(theta/5.7-start))*self.focus
        self.dip = self.focus*(.55*self.pocket+.25*self.press+.2*self.after)
        self.breathe = np.sin(TIME*tau/(24*seconds)+start+.29*np.sin(theta/18))
        self.bob = follow(self.dip,1.35,.81)
        self.delayed = follow(self.swing,2.7)
        self.glance = np.zeros(COUNT)
        # Look up across the stand on some entries, hold, then check the hands.
        for bar in MUSIC["downbeat_frames"]:
            if rng.random()<.29:
                a = bar-rng.randrange(8,15)
                end = a+rng.randrange(11,25)
                self.glance += rng.choice((-1,1))*np.clip((TIME-a)/7,0,1)*np.clip((end-TIME)/9,0,1)
        self.glance = filtered(self.glance,1.8)
        self.design()
        self.swing_lag = np.tanh((follow(self.travel[:,0],3.6)-self.travel[:,0])*19
                                 +(follow(self.travel[:,1],3.)-self.travel[:,1])*15)
        self.coat_lag = np.tanh((follow(self.bank,2.5)-self.bank)*8+
                                (follow(self.pitch,2.8)-self.pitch)*9+ .19*self.rock)
        self.hair_lag = np.tanh((follow(self.tip,1.6)-self.tip)*8+.6*self.swing_lag)

    def path(self,side,forward,vertical):
        self.travel = (np.outer(side,self.lateral)+np.outer(forward,self.forward)
                       +np.outer(vertical,Z))

    def pose(self,f):
        self.f = f
        self.energy = self.active[f]
        self.env = self.level[f]
        self.metrics = {}
        self.torso(self.travel[f],self.hip_turn[f],self.hip_roll[f],self.pitch[f],
                   self.bank[f],self.turn[f],self.breathe[f],self.look[f],self.tip[f],self.cock[f])
        self.feet(f)
        self.play(f)
        self.wardrobe.move(self.swing_lag[f],self.coat_lag[f],self.hair_lag[f])
        self.rig.update_tag()

    def feet(self,f):
        for side in SIDES:
            self.leg(side)

    def arm(self,side,grip):
        f = self.f
        s = 1 if side=="Left" else -1
        reach = grip @ self.at(side+"Hand") - self.chest @ self.at(side+"Arm")
        lift = .035*self.breathe[f]+.068*self.prepare[f]+.19*reach.z
        forward = .37*reach.dot(self.forward)+.042*self.press[f]
        elbow = .19*self.after[f]+.18*self.delayed[f]*s+.07*self.breathe[f]
        twist = s*(.17*self.press[f]-.19*self.after[f]+.12*self.rock[f])
        # Elbows have room behind the torso, never through the ribs.
        pole = s*.91*self.lateral - .42*self.forward - Z
        if self.part=="drums":
            angle = self.phase_at[f]
            lift += .092*sin(angle)*s*self.energy
            forward += .089*cos(angle)*s*self.energy
            # On the trip to the ride the wrist passes the shoulder.
            # Keep the elbow out rather than letting its plane flip.
            pole = s*1.24*self.lateral - .29*self.forward - .91*Z
        if self.part=="bass" and side=="Left":
            # Bring the scapula around the neck before the arm reaches
            # extension. High positions already put the shoulder nearer.
            forward += .255-.10*self.high[f]
            lift += .15-.11*self.high[f]
        if self.part=="bongos":
            pole = s*.68*self.lateral - .42*self.forward - Z
        if self.part=="vibes":
            forward += .15*self.lead[f]*s
            pole = s*.68*self.lateral - .61*self.forward - 1.07*Z
        self.reach(side,grip,lift,forward,elbow,twist,pole)

    def fingers(self,side,hand,tension,spread):
        """Close from the soft end of the grip. Keep thumb and index opposed."""
        sign = 1 if side=="Left" else -1
        wrist = side+"Hand"
        middle = (self.at(wrist+"Middle1")-self.at(wrist)).normalized()
        across = (self.at(wrist+"Index1")-self.at(wrist+"Pinky1")).normalized()
        normal = middle.cross(across).normalized()
        for i,digit in enumerate(("Middle","Ring","Pinky")):
            root = wrist+digit
            # Curl about the current finger's transverse axis, toward the palm.
            parent = hand
            for joint in (1,2):
                n = root+str(joint)
                a = self.at(n)
                child = self.at(root+str(joint+1))
                axis = (child-a).cross(self.at(wrist)-a)
                if axis.length < .00001:
                    axis = sign*across
                bend = around(a,axis,tension*(.5+i*.23))
                if joint==1:
                    bend = around(a,normal,-spread*(i+.25)) @ bend
                self.set(n,parent @ bend,parent)
                parent = parent @ bend


class Vibes(Musician,score.Vibes):
    rhythm = (4.6,.17,3.75)

    def arrange(self):
        self.lines = [Stroke(line,self.rng) for line in self.lines]
        self.steps = {}
        notes = sorted([h for line in self.lines for h in line.events],key=lambda h:h["f"])
        # A short step towards a wide run. Transfer the weight to the other
        # shoe first, and keep the new mark planted until the run has passed.
        self.load = np.zeros(COUNT)
        for side,s in zip(SIDES,(-1,1)):
            foot = np.zeros(COUNT)
            rise = np.zeros(COUNT)
            last = -100
            for n,h in enumerate(notes):
                f = h["f"]
                if f < last+23 or s*h["tip"].x<.325:
                    continue
                run = [j for j in notes[n:n+7] if j["f"]<f+27]
                if len(run)<3 or min(j["tip"].x*s for j in run)> .078:
                    continue
                size = self.rng.uniform(.075,.112)
                last = run[-1]["f"]+4
                # At a change of direction, stay wide until the other
                # shoe takes his weight. Never hop across the instrument.
                if side == "Left":
                    other_lift = self.steps["Right"][1]
                    while np.any(other_lift[last+1:last+9] > 1e-6):
                        last += 1
                for j in range(max(f-10,0),min(last+9,COUNT)):
                    t = min((j-f+10)/8,(last+8-j)/8)
                    foot[j] = s*size*smooth(t)
                    rise[j] = .032*sin(pi*unit(t))**1.55
                    self.load[j] += s*(.45*smooth(t)-.56*sin(pi*unit(t)))
            self.steps[side] = foot,rise
        assert not np.any((self.steps["Left"][1] > 1e-6) & (self.steps["Right"][1] > 1e-6))
        # Low-pass the grip lane, never the impact. Consecutive wide
        # intervals fast enough to need a shared fulcrum stay on time.
        self.centre = []
        for s,line in zip((-1,1),self.lines):
            paths = np.array([line.travel(f,V((s*.346,-.425,.9175)),lambda h:h["tip"],9)
                              for f in range(COUNT)])
            self.centre.append(np.stack([filtered(a,2.15) for a in paths.T],axis=1))
        self.lead = np.tanh(24*filtered(impulses(notes,lambda h:h["tip"].x),5.,5))
        self.route = filtered(self.load,3.)

    def design(self):
        self.path(.046*self.swing+.033*self.lead+.048*self.route,
                  .009+.025*self.prepare+.01*self.rock,-.025-.023*self.dip-.010*self.press)
        self.hip_turn = -.09*self.swing-.044*self.lead
        self.hip_roll = -.028*self.rock
        self.pitch = .041+.054*self.press+.042*self.after-.021*self.breathe
        self.bank = .07+.078*self.lead+.052*self.delayed
        self.turn = .115*self.lead+.055*self.rock
        self.look = .23*self.lead+.34*self.glance
        self.tip = -.115+.126*self.bob-.16*abs(self.glance)+.038*self.breathe
        self.cock = .12*self.delayed-.044*self.press

    def feet(self,f):
        for side,(step,rise) in self.steps.items():
            shoe = T((step[f],0,rise[f]))
            self.leg(side,shoe,knee_out=.18+.14*self.rock[f])
            self.metrics[side+" step"] = [float(step[f]),0.,float(rise[f])]

    def play(self,f):
        for i,side in enumerate(SIDES):
            s = 2*i-1
            line,head,shaft = self.lines[i],self.heads[i],self.shafts[i]
            old = self.start[head].translation
            home = V((s*.346,-.425,.9175))
            dest = line.travel(f,home,lambda h:h["tip"],9)
            lift,bow,snap = line.arc(f,.058,.142,7)
            lift *= .84+.34*self.env
            a,b = line.pair(f)
            gap = min(f-a["f"] if a else 99,b["f"]-f if b else 99)
            rest = smooth((gap-5)/11)
            lift += rest*(.051+.037*self.breathe[f]+s*.027*self.delayed[f])
            goal = dest+V((.032*bow+s*.054*rest,.031*snap+.038*rest,lift))
            # Aim the entire beater from the wrist. The palm stays
            # near its lane while the yarn travels from row to row.
            centre = V(self.centre[i][f])
            rear = smooth((-.43-centre.y)/.19)
            lane = s*.158+.39*centre.x-s*.009*rest
            wrist = V((lane,-.278-.12*rear,
                       1.115+.046*rear+.22*lift-.033*snap))
            direction = goal-wrist
            swing = (old-self.at(side+"Hand")).rotation_difference(direction).to_matrix().to_4x4()
            grip = T(goal) @ Matrix.Rotation(s*.25*snap,4,direction) @ swing @ T(-old)
            self.arm(side,grip)
            self.fingers(side,grip,.08-.075*snap,.033+.026*rest)
            self.carry(head,grip)
            self.carry(shaft,grip)
            self.metrics[side+" key"] = (grip @ old).z-dest.z


class Performance(score.Band):
    def __init__(self,parts=None):
        names = parts or score.NAMES
        for part in names:
            costumes.duplicate(part)
        bpy.context.view_layer.update()
        self.players = [PLAYERS[p](p) for p in names]
        bpy.context.view_layer.update()


PLAYERS = {"vibes":Vibes}


class Bongos(Musician,score.Bongos):
    rhythm = (3.2,.47,3.45)

    def arrange(self):
        self.lines = [Stroke(line,self.rng) for line in self.lines]
        self.far = np.tanh(filtered(impulses(score.hits(self.part),
                             lambda h:(1. if h["drum"]=="lo" else -.54)),4.,3)*5.)

    def design(self):
        # In profile the shift along the line of the drums matters as
        # much as the transfer between the heels.
        self.path(.068*self.swing+.026*self.rock,
                  .01+.028*self.far+.035*self.rock,-.035-.024*self.dip)
        self.hip_roll = -.085*self.swing
        self.hip_turn = .135*self.rock
        self.bank = -.048-.073*self.swing+.036*self.rock
        self.pitch = .052+.057*self.press+.038*self.far-.035*self.rock
        self.turn = -.09-.135*self.delayed+.13*self.far
        self.tip = -.052+.18*self.bob-.23*abs(self.glance)+.033*self.breathe
        self.cock = .13*self.rock
        self.look = -.075+.33*self.glance+.107*self.delayed

    def play(self,f):
        for i,side in enumerate(SIDES):
            s = 2*i-1
            line = self.lines[i]
            x = line.travel(f,s*.116-.012,lambda h:h["x"],5)
            lift,bow,snap = line.arc(f,.022,.156,5)
            a,b = line.pair(f)
            since = f-a["f"] if a else 99
            until = b["f"]-f if b else 99
            # Let the wrists stay at the rims during rests. The fingers
            # relax as each palm leaves the hide, then fan before a slap.
            airborne = smooth(min(since,until)/2)
            lift *= 1.04+.26*self.env
            lift += .013*airborne*(1+self.breathe[f])
            if min(since,until)>0:
                lift = max(.005,lift*(.19+.81*smooth((7-min(since,until))/4)))
            pad = self.contact[i]
            palm = V((x+.021*bow,-.485+s*.044+.009*snap,1.0214+lift))
            release = smooth(lift/.089)
            pitch = -.34*release+.19*snap
            turn = (Matrix.Rotation(pitch,4,"Y") @ Matrix.Rotation(.28*bow,4,"Z")
                    @ Matrix.Rotation(.19*s*release,4,"X"))
            grip = T(palm) @ turn @ T(-pad)
            self.arm(side,grip)
            # Axes here are in the player's local stage, with fingertips
            # along X. A softer conga-style touch cups the outer fingers.
            cup = (.18+.16*sin(.63*f+s))*release
            for j,digit in enumerate(("Index","Middle","Ring","Pinky")):
                knuckle = side+"Hand"+digit+"1"
                bend = around(self.at(knuckle),"Y",cup*(.3+.2*j))
                spread = around(self.at(knuckle),"Z",s*(1.5-j)*(.078*release))
                self.set(knuckle,grip @ bend @ spread,grip)
            self.metrics[side+" skin"] = (grip @ pad).z-1.021


PLAYERS["bongos"] = Bongos


class Bass(Musician,score.Bass):
    rhythm = (5.8,-.08,4.86)

    def arrange(self):
        self.line = Stroke(self.line,self.rng)
        self.slide = np.zeros(COUNT)
        for f in range(COUNT):
            h,k = self.line.pair(f)
            # Hold the last stop until it is time to travel. The top
            # position compresses the last few semitones at the heel.
            def position(note):
                if not note:
                    return 0.
                n = note["midi"]
                return (38-n)*.009+max(0,n-51)*.0035
            if h and k and k["f"]-h["f"]<60:
                end = max(h["f"]+1,k["f"]-1)
                duration = min(end-h["f"],5+int(3*k["speed"]))
                self.slide[f] = position(h)+(position(k)-position(h))*smooth(1+(f-end)/duration)
            else:
                self.slide[f] = self.line.travel(f,0.,position,13,1)
        self.high = np.clip(-filtered(self.slide,3,2)*9.,0,1)
        self.lean = filtered(self.slide,5.,4)

    def design(self):
        self.path(.037*self.swing+.021*self.rock,-.049+.028*self.after-.17*self.lean,
                  -.013-.019*self.dip-.013*self.high)
        self.hip_turn = -.1*self.swing
        self.hip_roll = .053*self.rock
        self.pitch = .052+.06*self.high+.046*self.after-.027*self.breathe
        self.bank = .026+.049*self.rock-.04*self.swing
        self.turn = -.054+.10*self.delayed+.077*self.high
        self.tip = -.047+.176*self.high+.075*self.bob-.23*abs(self.glance)
        self.look = -.09+.18*self.glance-.09*self.high
        self.cock = -.07-.135*self.high+.078*self.swing

    def feet(self,f):
        # The inside knee folds towards the bass's back, keeping a
        # crescent of lit curtain along the edge of the lower bout.
        self.leg("Left",knee_out=-.63+.11*self.rock[f])
        self.leg("Right",knee_out=.24)

    def play(self,f):
        # The pin doesn't travel. The instrument moves with the shoulder
        # and rolls towards him a fraction later as the note speaks.
        rock = (around(self.pin,"Y",.047*self.delayed[f]-.021*self.bob[f]-.008*self.high[f]+.009)
                @ around(self.pin,"X",.016*self.rock[f]-.011*self.after[f]))
        for o in self.objects:
            self.carry(o,rock)
        local = rock @ self.yaw
        inv = self.yaw.inverted()
        slide = self.slide[f]
        heel = smooth((-slide-.064)/.069)
        roll = around(inv @ self.at("LeftHandPinky3"),"Z",-.32*heel)
        hold = local @ T((.004-.043*slide,.093*slide-.003,slide)) @ roll @ inv
        self.arm("Left",hold)
        self.set("LeftHandThumb1",hold @ around(self.at("LeftHandThumb1"),"Z",-.89),hold)
        # Keep the stopping pad at the neck. Lift the free fingers in
        # succession during a change of position.
        speed = self.slide[f]-self.slide[max(f-1,0)]
        release = smooth(abs(speed)/.018)
        for j, digit in enumerate(("Index","Middle","Ring")):
            n = "LeftHand"+digit+"1"
            # The hand wraps from the far side. Positive yaw lifts a
            # finger away from the two treble strings, towards the house.
            bend = .052*release*(1-j*.3)
            self.set(n,hold @ around(self.at(n),"Z",bend),hold)
        lift,bow,snap = self.line.arc(f,.010,.049,4.5)
        curl = around(self.at("RightHandIndex1"),"Y",lift*3.8+.075*snap)
        target = self.pluck+V((-lift,-lift*.58,.43*lift+.014*bow))
        pad = inv @ curl @ self.yaw @ self.pad
        hand = local @ T(target) @ Matrix.Rotation(.20*snap,4,"X") @ T(-pad) @ inv
        self.arm("Right",hand)
        self.set("RightHandIndex1",hand @ curl,hand)
        self.fingers("Right",hand,.068*snap,.067*smooth(lift/.033))
        self.metrics["pluck"] = (hand @ curl @ self.yaw @ self.pad-local @ self.pluck).length


PLAYERS["bass"] = Bass


class Drums(Musician,score.Drums):
    rhythm = (3.7,.09,3.54)

    def arrange(self):
        self.cymbal = Stroke(self.cymbal,self.rng)
        self.accents = [Stroke(line,self.rng) for line in self.accents]
        self.kick,self.hat = [Stroke(line,self.rng) for line in (self.kick,self.hat)]
        self.circle = np.array(self.phase_at)
        # Schedule trips as a continuous trajectory through the required
        # points. Avoid leaving the ride and returning between quick taps.
        targets = sorted([(h["f"],1) for h in self.cymbal.events]+
                         [(h["f"],0) for h in self.accents[0].events])
        self.transfer = np.zeros(COUNT)
        for (a,x),(b,y) in zip([(-50,0)]+targets,targets+[(COUNT+50,0)]):
            for j in range(max(a,0),min(b,COUNT)):
                if x==y==1 and b-a<=21:
                    self.transfer[j] = 1.
                else:
                    self.transfer[j] = max(x*smooth(1-(j-a)/11),y*smooth(1-(b-j)/11))
        self.over = filtered(self.transfer,3,3)

    def design(self):
        orbit = filtered(np.cos(self.circle),2)*self.active
        self.path(.023*self.swing-.022*self.over,.019*self.press+.013*self.rock,
                  .004*self.breathe-.005*self.dip)
        self.hip_turn = -.067*self.rock
        self.hip_roll = .025*self.swing
        self.pitch = .123+.095*self.press-.066*self.over+.031*self.bob
        self.bank = .063*self.swing-.036*self.over+.033*orbit
        self.turn = -.173*self.over+.08*orbit+.075*self.rock
        self.tip = -.145+.18*BACKBEAT*self.active+.096*self.after-.14*abs(self.glance)
        self.look = -.18*self.over+.43*self.glance+.071*self.rock
        self.cock = -.09*self.delayed+.069*orbit

    def pedal(self,side,lift):
        ankle = self.at(side+"Foot")
        toe = ankle+V((0,-.16,.018-ankle.z))
        self.leg(side,around(toe,"X",lift),toe,.44+.043*self.rock[self.f])
        treadle = self.objects[0] if side=="Right" else self.remote
        self.carry(treadle,around((ankle.x,-.606,.018),"X",lift*.68))
        if side=="Right":
            hit = around(self.AXLE,"X",-1.83*lift)
            for o in self.objects[4:6]:
                self.carry(o,hit)
            self.metrics["felt"] = (hit @ self.start[self.objects[5]].translation).y+.605

    def feet(self,f):
        for side,line in zip(SIDES,(self.kick,self.hat)):
            lift,_,_ = line.arc(f,.065,.196,5.4)
            self.pedal(side,lift)
            self.metrics[side+" pedal"] = .16*sin(lift)

    def brush(self,i,side,reach):
        f = self.f
        pieces = self.tools[i*28:(i+1)*28]
        tip = V((.406,-.514,1.13) if i else (-.079,-.45,.821))
        old = (tip-self.start[pieces[0]].translation).normalized()
        s = i*2-1
        theta = self.circle[f]+i*pi
        radius = (.015+.038*MUSIC["env"]["drums_brush"][f])*self.energy
        head = self.SNARE+V((s*.066+radius*cos(theta),.77*radius*sin(theta),0))
        flour,bow,snap = self.accents[i].arc(f,.003,.116,5.)
        # Approach the edge of the sloped bronze tangentially. Lift around
        # the rim on the way over, arc outwards on the way back.
        slope = around(V((0,0,0)),"X",.12)
        ride = self.RIDE+slope @ V((-.072,-.0635,.00160))
        tap,curve,whip = self.cymbal.arc(f,.036,.146,5.)
        arc = 4*reach*(1-reach)
        target = (head+Z*flour).lerp(ride+Z*tap,reach)
        # Lift the wire fan clear of the lip BEFORE crossing the bronze.
        # This extra bend vanishes at both playing positions.
        target += V((.171*arc,-.185*arc,.217*arc))
        # Turn the fan a little on each sweep. At impact its ends all
        # meet the same plane as the centre wire.
        direction = V((-s*.68+.15*cos(theta)*self.energy,-.33+.065*bow,
                       -.55+flour*1.28+.095*snap))
        direction = direction.lerp(slope @ V((-.562+.058*curve,-.819,-.257+tap*1.51+.083*whip)),reach-.227*reach*arc)
        direction.normalize()
        spread = old.cross(V((0,1,0))).normalized()
        new = Z.lerp(slope @ Z,reach).cross(direction).normalized()

        def basis(axis,fan):
            return Matrix([axis,fan,axis.cross(fan)]).transposed().to_4x4()

        swing = basis(direction,new) @ basis(old,spread).transposed()
        grip = T(target) @ swing @ T(-tip)
        for o in pieces:
            self.carry(o,grip)
        self.arm(side,grip)
        self.fingers(side,grip,.17-.042*snap,.036+.03*bow)
        self.metrics[side+" snare"] = (grip @ tip-head).length
        if not i:
            self.metrics["ride"] = (grip @ tip-ride).length

    def play(self,f):
        self.brush(0,"Right",self.transfer[f])
        self.brush(1,"Left",0.)


PLAYERS["drums"] = Drums


class Trumpet(Musician,score.Trumpet):
    rhythm = (6.15,.29,4.15)

    def arrange(self):
        self.raised = np.zeros(COUNT)
        self.inhale = np.zeros(COUNT)
        self.recover = np.zeros(COUNT)
        for h in MUSIC["trumpet_phrases"]:
            start,end = h["f0"],h["f1"]
            for f in range(max(0,start-15),min(COUNT,end+58)):
                self.raised[f] = max(self.raised[f],window(f,start,end,9,12))
                self.inhale[f] = max(self.inhale[f],window(f,start-3,start,9,8))
                if f>end:
                    age = f-end
                    self.recover[f] += (smooth((end-start)/58)*sin(age*tau/29)
                                        *exp(-age/30)*smooth(age/4))

    def design(self):
        self.breathe = self.breathe*(1-.94*self.raised)+self.recover+1.75*self.inhale
        self.path(.052*self.swing-.021*(1-self.raised),
                  .012*self.rock-.027*self.level,-.018-.022*self.dip-.007*self.rock)
        self.hip_turn = -.076*self.delayed
        self.hip_roll = -.059*self.swing
        self.pitch = .082-.101*self.raised-.109*self.level+.046*self.rock
        self.bank = -.05+.061*self.delayed
        self.turn = .088*self.rock-.071*self.inhale
        self.look = (.22*self.glance-.16*self.swing)*(1-.66*self.raised)
        self.tip = .085-.103*self.raised-.039*self.level+.063*self.bob-.04*self.breathe
        self.cock = -.093*self.swing+.041*self.raised
        self.hang = follow(self.swing,3.1)

    def feet(self,f):
        self.leg("Left")
        toe = self.at("RightFoot")+V((0,-.166,0))
        toe.z = 0.
        lift = .145*(1-self.raised[f])*self.pocket[f]*HOUSE[f]
        self.leg("Right",around(toe,"X",lift),toe)

    def play(self,f):
        up = self.raised[f]
        down = 1-up
        # Lower to the outside of the thigh, supporting the horn with
        # both hands. Do not let a glance torque the horn at the hip.
        angle = (.97+.083*self.hang[f])*down-up*(.026+.232*self.env)
        arc = .09*sin(pi*up)
        rest = self.chest @ T((.117+.029*self.hang[f],-.027,-.257+.017*self.rock[f]))
        carry = rest.lerp(self.nod,up)
        horn = (carry @ T((0,-arc,0)) @ around(self.mouth,"X",angle)
                @ around(self.mouth,"Y",down*.25))
        self.articulate(f,horn)


PLAYERS["trumpet"] = Trumpet

