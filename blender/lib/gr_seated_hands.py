"""Arm and hand work for the inserts, exit and the seated owner."""
from math import sin,cos,tau
from mathutils import Vector as V, Matrix, Quaternion
from gr_motion import I,T,Z,Body
from gr_band import Player
from gr_hands import fingers,wrist,SIDES,stem,basis

# left, right. No two members of a booth or table have the same pair.
SCORE={
    'Toast':('stem','gather'), 'Listen':('low','cup'),
    'Call':('fold','signal'), 'Bid':('fist','drape'),
    'Aside':('gather','call'), 'Applaud':('clap','clap'),
    'Look':('fold','lift'), 'Watch':('clap','clap'),
    'Answer':('signal','gather'), 'Lean':('low','point')}
# Frame of contact, period and the half-distance between the two wrists
# at contact. Fit the latter on the two skinned meshes in hand_audit.
CLAPS={'Watch':(142,15,.03790),'Applaud':(138,13,.04118)}


def bones(rig):
    return {b.name.split(':')[-1]:b for b in rig.pose.bones}

class Seated(Body):
    at=Player.at
    set=Player.set

    def __init__(self,rig,code,collection=None):
        self.rig=rig
        self.code=code
        self.index=list(SCORE).index(code)
        self.bones=bones(rig)
        self.origin={n:rig.matrix_world@b.matrix for n,b in self.bones.items()}
        self.base={n:b.matrix_basis.copy() for n,b in self.bones.items()}
        self.moved={}
        self.metrics={}
        self.prepare_body()
        self.chest=I
        if code=='Toast':
            pieces=[o for o in collection.objects if not o.parent and o.type=='MESH'
                    and not o.name.startswith('Pearl')]
            foot=next(o.location.copy() for o in pieces if o.name.startswith('Champagne coupe'))
            self.drink=[(o,o.location-foot) for o in pieces if (o.location-foot).length<.17]

    def pose(self,f,emphasis=0):
        phase=2.4*self.index
        beat=sin(.172*f+phase)
        lag=sin(.172*(f-2)+phase)
        for side,style in zip(SIDES,SCORE[self.code]):
            sign=1 if side=='Left' else -1
            n=side+'Hand'
            w=self.at(n)
            if style=='stem':
                shift=V((.006*sin(f*.119+phase),.009*beat,.019*lag))
                self.reach(side,T(shift),.012*lag,.043,.45,0,-.22*Z+.71*V((0,1,0)))
                stem(self)
                continue
            head=self.at('Head')
            life=.61*sin(f*.119+phase+sign)
            if style=='clap':
                # The gloved guest claps high with a shorter stroke.
                high=self.code=='Watch'
                hit,period,contact=CLAPS[self.code]
                gap=.5-.5*cos(tau*(f-hit)/period)
                # Arrive at a constant contact geometry. Variation in the
                # lift and in the two elbow paths grows with the separation.
                life*=gap
                h=head.z-(.19 if high else .23)
                goal=V((sign*(contact+gap*(.044 if high else .067)),
                        -.358+gap*.014*beat,h+.018*sign+gap*.014*lag))
                direction=(sign*.016,-.76,.89+gap*.065*beat)
                thumb=(0,1,.77)
            elif style in ('point','lift','signal','fist'):
                goal=V((sign*.269,-.271+.021*beat,
                        head.z-.047+.064*lag+.053*emphasis))
                direction=(.05*sign,-.91 if style=='point' else -.22,1)
                thumb=(-sign*.64,-.78,.17)
            elif style in ('call','cup'):
                goal=head+V((sign*.138,-.190-.015*lag,-.134+.017*beat))
                direction=(-sign*.37,-.28,.98)
                thumb=(.07*sign,1,.12)
            else:
                goal=V((sign*(.179+.016*life),-.24-.02*beat,
                        (.854 if style=='fold' else .808)+.014*lag))
                direction=(-sign*.29,-.84,-.54)
                thumb=(-sign*.81,-.4,.085)
            grip=T(goal-w)
            if style=='clap':
                self.reach(side,grip,.012*gap*lag,.043,.29+.08*gap,0,-Z+V((0,.24,0)))
                fingers(self.bones,side,style,.28*gap*lag,life)
            else:
                self.reach(side,grip,.012*lag,.043,.45,0,-Z+V((0,.24,0)))
                fingers(self.bones,side,style,.28*lag+.2*emphasis,life)
            wrist(self,side,direction,thumb,27 if style=='clap' else 23)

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

