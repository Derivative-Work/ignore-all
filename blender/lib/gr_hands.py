"""Seekable finger and wrist poses for the club. Coordinates in the actor's
palm, independent of the roll and existing pose of each Mixamo phalanx."""
from math import sin, cos, radians, pi
from mathutils import Vector as V, Matrix
from gr_motion import T, Z, smooth, around

DIGITS=('Index','Middle','Ring','Pinky')
SIDES=('Left','Right')
Y=V((0,1,0))

# Accent, supporting hand, and variation in the performance. Seat numbers
# follow gr_house_call.cast, in pairs at booths, threes at the front.
GESTURES=(
    ('point','low'),('cup','gather'),
    ('cup','low'),('punch','fold'),
    ('lift','fold'),('call','low'),
    ('call','gather'),('signal','low'),
    ('fist','gather'),('cup','fold'),
    ('call','fold'),('lift','low'),
    ('stem','low'),('punch','gather'),
    ('cup','gather'),('signal','fold'),
    ('stem','gather'),('cup','low'),('point','fold'),
    ('lift','low'),('call','fold'),('fist','low'),
    ('cup','fold'),('signal','gather'),('stem','low'))
# Flexion at the knuckle, middle and end joint, extra flexion per digit,
# abduction step and thumb opposition. All in degrees.
POSE={
    'stem':(42,75,48,2.2,0.6,62),
    'lift': (8,15,6,2.6,.35,24),
    'signal':(14,19,9,3.9,2.4,27),
    'cup':(14,16,7,2.4,1.2,27),
    'call':(18,21,9,2.7,1.3,32),
    'punch':(60,82,48,2.1,0,61),
    'fist':(71,91,52,1.5,0,65),
    'point':(54,78,39,2.5,0,48),
    'low':(18,33,13,4.5,.7,24),
    'drape':(25,29,11,6.1,1.2,22),
    'fold':(32,50,24,5.1,1.2,36),
    'gather':(23,38,18,4.3,1.5,28),
    'clap':(7,11,5,1.8,1.8,19),
    'weight':(8,11,4,1.0,2.1,25),
    'saucer':(2,3,2,.37,1.4,18),
    'cloth':(6,12,6,1.6,1.7,27),
    'reach':(2,6,3,4.5,4.5,14),
    'pinch':(44,67,33,4,1.3,51),
}

def plane(forward,index):
    d=V(forward).normalized()
    up=d.cross(V(index)).normalized()
    return Matrix((d,up.cross(d),up)).transposed().to_4x4()

def basis(bones,side):
    key=side+'Hand'
    def root(s):return bones[key+s].bone.head_local
    f=(root('Middle1')-root('')).normalized()
    n=f.cross(root('Index1')-root('Pinky1')).normalized()
    return f,n.cross(f),n if side=='Left' else -n

def fingers(bones,side,style,beat=0,life=0,load=0,release=0,actor=None,brace=0):
    """Solve absolute tangents. The rest skeleton is already curved and
    splayed. The second joint follows the first, the tip follows both.
    Return cumulative displacements as well when tracking a prop fingertip.
    """
    f,radial,palm=basis(bones,side)
    key=side+'Hand'
    params=POSE[style]
    a,b,c,step,open_angle,opp=[x+(y-x)*load for x,y in zip(params,POSE['weight'])]
    def place(name,tangent,parent):
        bone=bones[name]
        rest=bone.bone.matrix_local.to_3x3()
        rot=(rest@Y).rotation_difference(tangent).to_matrix()
        mat=(rest.transposed()@parent.transposed()@rot@rest).to_4x4()
        # The stock webbing follows the wide neutral spread. Close the
        # metacarpal arch a few mm, most of it on the ulnar side, to bring
        # adjacent proximal joints together in the closed grip.
        digit=name[len(key):-1]
        if name.endswith('1') and digit in DIGITS and style not in ('stem','reach','cloth','saucer','pinch'):
            j=DIGITS.index(digit)
            gather=(.0034 if style in ('punch','fist','point') else .0022)*(1-load)
            shift=radial*((j-1.36)*gather)
            mat.translation=rest.transposed()@shift
        bone.matrix_basis=mat
        if actor:
            old=actor.moved[bone.parent.name.split(':')[-1]]
            ref=actor.origin[name]
            actor.moved[name]=old@ref@mat@ref.inverted()
        return rot
    # While the hand bears weight the pads stay still, with a slightly
    # different knuckle arch for each person.
    mod=(1-load)*(life+beat)+load*brace
    for j,digit in enumerate(DIGITS):
        q=j*step
        angles=(a+q*.78+mod*3, b+q+mod*5, c+q*.46+mod*2)
        if style=='point' and j==0:
            angles=(3.5+life,5+life,2.5)
        if style=='reach':
            angles=tuple(v+release*(20,34,14)[k] for k,v in enumerate(angles))
        # Keep the middle and ring fingers close, index leading.
        yaw=radians((1.33-j)*open_angle+(.38-j*.23)*life)
        if style=='reach':
            # Lead with the index. The ring follows the middle finger,
            # then the little finger gathers in under it.
            yaw=radians((12,3.8,2,-2.8)[j]*(1-.87*release)+life)
        t=f*cos(yaw)+radial*sin(yaw)
        total=0
        parent=Matrix.Identity(3)
        for k,value in enumerate(angles,1):
            total+=radians(max(1.0,value))
            parent=place(key+digit+str(k),t*cos(total)+palm*sin(total),parent)
    # Opposition across the palm, followed by the two shorter thumb joints.
    amt=(opp+1.5*mod+release*12)/65
    parent=Matrix.Identity(3)
    for j,(angle,inside) in enumerate(((46-18*amt,.58+.99*amt),
                                      (28-65*amt,.45+.58*amt),
                                      (16-87*amt,.32-.40*amt)),1):
        if style=='reach':
            angle+=(11,16,17)[j-1]*(1-release)
            inside*=.67+.33*release
        t=f*cos(radians(angle))+radial*sin(radians(angle))+palm*inside
        parent=place(key+'Thumb'+str(j),t.normalized(),parent)

def limit(line,direction,degrees):
    line=line.normalized()
    d=V(direction).normalized()
    return line.slerp(d,min(1.,radians(degrees)/max(.001,line.angle(d))))

def wrist(p,side,want,thumb,cap=24,load=0.):
    """Keep the wrist centre and elbow solved by IK. Constrain the angle
    of wrist to third metacarpal against the actual distal forearm."""
    hand=side+'Hand'
    fore=side+'ForeArm'
    centre=p.at(hand)
    pos=p.moved[hand]@centre
    line=pos-p.moved[fore]@p.at(fore)
    d=limit(line,want,cap)
    if getattr(p,'palm',None)==side and p.up_now<1:
        # Bring the heel of the hand to the linen. Blend the two anatomical
        # directions independently so the shortest quaternion branch cannot
        # change under a moving elbow.
        a=p.table.xy.to_3d().normalized()
        sign=1 if side=='Left' else -1
        d=limit(line,d.slerp(a,load),48)
        # As the elbow comes in, a thumb axis can line up with the
        # forearm. Roll from palm-down to palm-in using the palm normal.
        fold=smooth((p.up_now-.24)/.76)
        down=V((-.43*sign,-.06,-1)).normalized().slerp(-Z,load)
        rest=d.cross(V(thumb))*sign
        normal=down.slerp(V((-.93*sign,.14,-.24)).normalized(),fold)
        if fold>.74:
            normal=normal.slerp(rest.normalized(),smooth((fold-.74)/.26))
        thumb=normal.cross(d)*sign
    ref=plane(p.at(hand+'Middle1')-centre,p.at(hand+'Index1')-p.at(hand+'Pinky1'))
    turn=plane(d,thumb)@ref.inverted()
    target=T(pos)@turn@T(-centre)
    p.set(hand,target,p.moved[fore])
    # Carry pronation down the radius. Applying all roll at the wrist
    # collapses the skin there, especially in the raised right hand.
    roll=p.bones[hand].matrix_basis.to_quaternion().to_swing_twist('Y')[1]
    angle=.78*roll*smooth((pi-abs(roll))/.86)
    p.set(fore,around(pos,line,angle)@p.moved[fore],p.moved[side+'Arm'])
    p.set(hand,target,p.moved[fore])

def perform(p,side,f,lag,echo,sway,load):
    accent=side==p.accent
    sign=1 if side=='Left' else -1
    i=p.number
    style=GESTURES[i][0 if accent else 1]
    if style=='stem':
        stem(p)
        return
    life=.49*sin(.106*f+p.phase+sign)+.24*cos(.048*f+i)+.22*sin(.12*f+2*i)
    u=.37*lag+.63*echo
    if not accent:
        target=(.16*sign,-.41-.12*sway,-1)
        thumb=(-.30*sign,-1,.25)
        if style=='fold': thumb=(-.83*sign,-.62,.2)
        if style=='gather':thumb=(-.63*sign,-1,.36)
        wrist(p,side,target,thumb,14+3*life,load)
        fingers(p.bones,side,style,.48*(echo-lag),life,load,brace=.27*sin(p.phase))
    else:
        if style in ('cup','call'):
            target=(-.33*sign,-.22-.09*life,1)
            thumb=(.21*sign,.92,.17)
        elif style=='point':
            target=(.23*sign,-.63,1.11+.48*u)
            thumb=(-.38*sign,.10,1)
        else:
            target=(-sign*(.17+.13*sway),-.19-.14*life+.20*(lag-echo),1)
            thumb=(-sign*(.79+.14*sway),-.55+.16*life,.11)
            if style=='lift':
                thumb=(-sign*.94,-.245+.23*life,.11)
            if i==21:
                thumb=(-1,-.34+.12*life,.18)
        wrist(p,side,target,thumb,(31 if style=='point' else 18)+3*life)
        fingers(p.bones,side,style,(u-.48)*(.57 if style in ('punch','fist') else 1.17),life)


def solo(actor,side,goal,direction,thumb,style,life,close=0,offset=None):
    """Cuff follows forearm, rather than bending with the fingers. A chain
    constraint translates the whole solve, keeping the pin at its mark."""
    key=side+'Hand'
    a=actor.at(key)
    relative=plane(actor.at(key+'Middle1')-a,actor.at(key+'Index1')-actor.at(key+'Pinky1'))
    pos=V(goal)
    for j in range(3 if offset is not None else 1):
        grip=T(pos)@plane(direction,thumb)@relative.inverted()@T(-a)
        actor.reach(side,grip,.067,.15,.18 if style=='reach' else .42,.035,-Z-.14*actor.forward)
        wrist(actor,side,direction,thumb,40 if style=='reach' else 26)
        fingers(actor.bones,side,style,0,life,release=close,actor=actor)
        if offset is not None:
            pos+=V(offset)-actor.finger(side,'Index')
    centre=actor.moved[key]@a
    elbow=actor.moved[side+'ForeArm']@actor.at(side+'ForeArm')
    actor.roots[side].matrix_world=T(centre)@(elbow-centre).to_track_quat('Z','Y').to_matrix().to_4x4()


def stem(p):
    # Keep the bowl upright. Turn the hand and glass together about Z.
    hand='LeftHand'
    w=p.at(hand)
    centre=p.moved[hand]@w
    fore=centre-p.moved['LeftForeArm']@p.at('LeftForeArm')
    d=V((-.48,-.86,.08)).normalized()
    target=limit(fore,d,28)
    axis=V((target.x,target.y,0)).normalized()
    wrist(p,'Left',axis+.08*Z,Z,32)
    fingers(p.bones,'Left','stem')
    # A stem is vertical even as the supporting fingers rise.
    grip=p.moved[hand]
    forward=(grip.to_3x3()@(p.at(hand+'Middle1')-w)).normalized()
    radial=forward.cross(Z).normalized()
    foot=centre+.0821*forward+.0224*radial-.049*Z
    for obj,delta in p.drink:
        obj.location=foot+delta
