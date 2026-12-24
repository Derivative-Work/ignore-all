"""Arm and hand work for the inserts, exit and the seated owner."""
from math import sin,pi
from mathutils import Vector as V, Matrix, Quaternion
from gr_motion import I,Body
from gr_band import Player,beat,START
from gr_hands import fingers,SIDES,basis
import gr_crowd_arms as arms

# Casting and style at the table. These are pairs of arms, like the reverse.
SCORE={'Toast':(16,'toast'), 'Listen':(17,'call'), 'Call':(18,'point'),
       'Bid':(8,'pump'), 'Aside':(5,'cup'), 'Applaud':(20,'clap'),
       'Look':(19,'cup'), 'Watch':(6,'clap'), 'Answer':(21,'pump'),
       'Lean':(9,'point')}

def impact(f):
    b=beat(START['35']+f-1)
    return min(range(f-7,f+8),key=lambda j:abs(beat(START['35']+j-1)-round(b)))

# Retain the fitting interface used by hand_audit. Only the first hit and
# spacing are calibration inputs. Every subsequent contact uses the map.
CLAPS={'Watch':(impact(135),None,.04557),'Applaud':(impact(138),None,.04374)}


def bones(rig):
    return {b.name.split(':')[-1]:b for b in rig.pose.bones}

class Seated(Body):
    at=Player.at
    set=Player.set

    def __init__(self,rig,code,collection):
        self.rig=rig
        self.code=code
        self.index=list(SCORE).index(code)
        self.bones=bones(rig)
        self.origin={n:rig.matrix_world@b.matrix for n,b in self.bones.items()}
        self.base={n:b.matrix_basis.copy() for n,b in self.bones.items()}
        self.moved={}
        self.metrics={}
        self.prepare_body()
        self.collection=collection
        self.number,self.style=SCORE[code]
        self.phase=self.index*2.4
        # A second casting at a different table needs its own pickup and
        # weight shift, even with the same library costume and gesture.
        self.delay=.13*(self.index%5)
        if collection.name.startswith('Supper '):
            seat=int(collection.name.split()[1])
            self.phase+=2.39996*(seat+1)
            self.delay+=.07*((seat*3)%7)
        self.accent='Right' if code in ('Call','Listen','Lean') else 'Left'
        self.look=-.62 if code=='Call' else .14
        self.up_now=1
        self.palm=None
        self.pelvis=self.chest=self.nod=I
        self.seated_pose=True
        self.at_table=False
        if code=='Toast':
            pieces=[o for o in collection.objects if not o.parent and o.type=='MESH'
                    and not o.name.startswith('Pearl')]
            foot=next(o.location.copy() for o in pieces if o.name.startswith('Champagne coupe'))
            self.drink=[(o,o.location-foot) for o in pieces if (o.location-foot).length<.17]

    def pose(self,f,emphasis=0,shot='35'):
        if not hasattr(self,'lip'):
            c=self.collection
            self.skin=next(o for o in c.all_objects if o.type=='MESH' and len(o.data.vertices)==19158)
            self.suit=next(o for o in c.all_objects if 'elegantsuit' in o.name)
            self.skirt=next((o for o in c.all_objects if o.name.startswith('Knife pleats')),None)
            arms.prepare(self)
        self.s=shot
        start=START.get(shot,START['35'])
        self.beat=beat(start+f-1)
        # The insert tables and the six booth guests answering the exit
        # have different cues. Keep 32's original head and spine animation.
        # One reaction to the third-act spotlight. At the counter the
        # responses cluster on the backing vocals, with silence in between.
        pickup={'35':135,'25':73,'32':40,'54':26,'55':41}.get(shot,135)
        cue=beat(start+pickup-1)
        if shot in ('54','55'):
            # Shared clock across the cut. Choose the nearest response
            # after the seat offset, so the arms are down at a changeover.
            cues=(beat(START['54']+t-1) for t in (26,119,155,247,284,341,377,402))
            delay=0 if self.style=='pump' else self.delay
            cue=min(cues,key=lambda c:abs(self.beat-(round(c) if self.style=='pump' else c+delay)))
        clock=self.beat-cue
        phrase=clock-self.delay
        self.at_table=(shot in ('25','35') and self.code=='Listen'
                       and not self.collection.name.startswith('Supper '))
        if shot!='32':
            w=.026*sin(self.phase+pi*self.beat)
            lean=(.34 if shot=='35' else .16) if self.at_table else -.045
            self.torso(V((.008*sin(self.phase+self.beat),-.11*lean,0)),0,0,lean+w*.36,0,w,
                       .25+.15*sin(self.phase+.45*self.beat),-w*.71,-w*.5-.87*lean,.27*w)
        rest='cradle' if self.style=='toast' else 'lap'
        if shot=='25':
            # Empty seats in the verse. Listen keeps his forearm on the
            # linen. Others sit back or keep the glass close.
            u=0.
        elif self.style=='clap':
            self.clap_gap=CLAPS[self.code][2]
            u=arms.envelope(phrase,-.91,-.22,.43,.95) if shot in ('54','55') else arms.envelope(phrase,-2.92,-1.96,1.93,3.18)
        elif self.style=='pump':
            punch=self.beat-round(cue)-(self.code=='Answer')
            if shot in ('54','55'):
                punch=self.beat-round(cue)
            u=arms.envelope(punch,-.96,0,.07,.96) if shot in ('54','55') else arms.envelope(punch,-1.35,0,.07,1.36)
        else:
            u=arms.envelope(phrase,-.91,-.17,.31,.95) if shot in ('54','55') else arms.envelope(phrase,-1.78,-.37,.93,2.27)
        self.action={rest:1-u,self.style:u}
        if hasattr(self,'vowel'):
            if shot in ('54','55'):
                self.vowel.value=.83*arms.envelope(phrase,-.42,.05,.38,.90)
            elif shot=='35':
                self.vowel.value=(.86 if self.style in ('cup','call') else .45)*u
        arms.play(self,f,emphasis,sin(self.phase+.67*(clock if shot=='32' else self.beat)),0)

def owner(collection,f):
    rig=next(o for o in collection.all_objects if o.type=='ARMATURE')
    b=bones(rig)
    for side in SIDES:
        # Keep the cuff at its baked position. Tip the metacarpals back
        # just enough for the curled pads to touch the table. Cache the
        # original local rotation to allow arbitrary seeks.
        hand=b[side+'Hand']
        if 'cloth_rest' not in hand:
            hand['cloth_rest']=list(hand.matrix_basis.to_quaternion())
        forward,_,n=basis(b,side)
        axis=hand.bone.matrix_local.to_3x3().transposed()@n.cross(forward)
        tilt=.1624 if side=='Right' else .1843
        hand.matrix_basis=Quaternion(hand['cloth_rest']).to_matrix().to_4x4()@Matrix.Rotation(tilt,4,axis)
        fingers(b,side,'cloth',.095*sin(.105*f),.14*sin(.087*f+int(side=='Left')))

