"""Paired gestures for the supper club. Wrist targets, elbow directions and
clavicle action share a score in interpolated song beats. Metres, +X left.
No history dependence. Front and three-quarter studies in gesture_*.
"""
from math import sin, cos, tau, pi
from mathutils import Vector as V, Matrix
import numpy as np
import gr_hands as hand
from gr_motion import T, smooth
from gr_band import beat

# Booth pairs, then tables. The second 51 angle exchanges the two Applaud
# doubles, just as the hybrid character builder does.
CALLS=('point','clap','cup','fist','clap','both','both','rest',
       'fist','point','clap','cup','toast','clap','point','both',
       'toast','call','point','cup','clap','fist','clap','both','toast')
DELAY=(.13,.24,.36,.21,.04,.64,.05,0,.51,.33,.19,.08,.59,.33,.17,.41,
       .02,.25,.08,0,0,0,.49,.12,.22)

# Half the wrist spacing fitted to the skin at impact, before subdivision.
CONTACT={1:.04403,4:.04308,10:.05261,13:.04311,18:.04410,19:.04557,20:.04390,22:.04434}
def envelope(t,a,b,c,d):
    return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))

def score(p,f,start):
    i=p.number
    repeat=p.s=='51' and f>=295
    if repeat:i={13:20,20:13}.get(i,i)
    # In 51b keep the laughing pickup. In 33 wait for the weight transfer.
    anchor={'14':3,'15a':8,'33':10,'51':329 if repeat else 4}[p.s]
    b=beat(start+f-1)-beat(start+anchor-1)
    phase=DELAY[i]
    t=b-phase
    if p.s in ('14','33'):
        t-=1.45 if p.s=='14' else 2.02
    style=CALLS[i]
    rest='clasp' if p.skirt else 'rest'
    if style=='toast':rest='cradle'
    if style=='fist':rest='hip'
    if style=='rest':return b,{'pocket':1.}
    if repeat and i==20 and f>387:
        # After the point, pick up the last three back-row claps.
        keys=[(5.15,rest),(5.98,'clap'),(8.15,'clap'),(9.26,rest)]
    elif repeat and i==6 and f>387:
        # Match the falling V exactly, then answer the last syllable.
        keys=[(4.68,'both'),(5.89,rest),(6.18,rest),(7.20,'both'),(7.65,'both'),(9.09,rest)]
    elif i==19:
        keys=[(-1.1,rest),(-.22,'cup'),(.86,'cup'),(1.60,'clap'),(5.18,'clap'),(6.23,rest)]
    elif i==20:
        keys=[(-1.12,rest),(-.39,'clap'),(1.,'clap'),(2.,"point"),(2.68,'point'),
              (4.19,rest)]
    elif i==18:
        keys=[(-.96,rest),(-.04,'point'),(1.04,'point'),(1.98,'clap'),(5.04,'clap'),(6.16,rest)]
    elif style in ('call','cup'):
        keys=[(-1.05,rest),(-.24,style),(.73,style),(1.5,rest),(2.22,style),
              (3.34,style),(4.12,rest),(4.93,style),(5.37,style),(6.32,rest)]
    elif style=='fist':
        # The fist reaches the top exactly on the beat. Other diners
        # take the intervening beats or enter one bar later.
        pulse=b if i==21 else b-1
        h=max(envelope(pulse,n-.96,n,n+.09,n+.96) for n in (0,2,4))
        active=envelope(pulse,-1.78,-.97,4.98,5.92)
        return b,{'pump':active*h,'wind':active*(1-h),'hip':1-active}
    elif style=='toast':
        keys=[(.31,rest),(1.42,style),(2.25,style),(3.45,rest)]
    elif style in ('both','point'):
        keys=[(-1.2,rest),(.03,style),(1.21,style),(2.36,rest),(2.9,rest),
              (3.94,style),(4.68,style),(5.89,rest)]
    else:keys=[(-1.2,rest),(-.02,'clap'),(5.15,'clap'),(6.2,rest)]
    for (a,first),(z,last) in zip(keys,keys[1:]):
        if t<=z:
            if first==last:return b,{first:1.}
            u=smooth((t-a)/(z-a))
            return b,{first:1-u,last:u}
    return b,{rest:1.}

def prepare(p):
    # A mouth anchor on the actual morphed lip, not a uniform head offset.
    temp=p.skin.shape_key_add(name='Lip fitting',from_mix=True)
    head=p.origin['Head']@p.bones['Head'].bone.matrix_local.inverted()
    p.face_axes=head.to_3x3().normalized()
    p.lip=head@((temp.data[474].co+temp.data[493].co)*.5)
    p.skin.shape_key_remove(temp)
    p.centre=(p.at('LeftArm')+p.at('RightArm'))*.5
    keys=p.suit.data.shape_keys
    if keys and 'Bend Left' in keys.key_blocks:
        p.folds={s:keys.key_blocks['Bend '+s] for s in hand.SIDES}
    else:
        p.folds=sleeves(p.suit,p.rig)

def sleeves(suit,rig):
    """Bias folds concertina on the bend and release on the upswing."""
    from gr_complexion import coords,shape,P
    v=coords(suit.data.vertices)
    n=np.empty_like(v)
    suit.data.vertices.foreach_get('normal',n.ravel())
    if not suit.data.shape_keys:suit.shape_key_add(name='Basis')
    for m in suit.modifiers:
        if m.type=='ARMATURE':m.use_deform_preserve_volume=True
    keys={}
    for side in hand.SIDES:
        elbow=rig.data.bones[P+side+'ForeArm']
        axis=np.array((elbow.tail_local-elbow.head_local).normalized())
        rel=v-np.array(elbow.head_local)
        along=rel@axis
        radius=np.linalg.norm(rel-along[:,None]*axis,axis=1)
        gate=np.clip((.115-radius)/.04,0,1)
        r=rel[:,1]
        load=np.zeros(len(v))
        for centre,slope,width,amount in ((-.052,.28,.014,.012),(-.013,-.44,.012,.016),
                                          (.030,.31,.012,.014),(.067,.16,.014,.009)):
            q=(along-centre-r*slope)/width
            load+=amount*(np.exp(-q*q)-.68*np.exp(-(q-1.37)**2))
        load+=.008*np.exp(-((along+.002)/.034)**2)*np.clip(r*24,0,1)
        keys[side]=shape(suit,'Bend '+side,n*(load*gate)[:,None])
    return keys

def drive(p,f,start,up):
    b,weights=score(p,f,start)
    p.action=weights
    p.beat=b
    lift=sum(weights.get(s,0.) for s in ('pump','toast','both','point'))
    p.navy=p.number==(13 if p.s=='51' and f>=295 else 20)
    laugh=p.number==7 or (p.navy and b>3)
    energy=up*(lift+.25*weights.get('clap',0)*cos(tau*b))
    body=sin(tau*.5*b+p.phase)
    if laugh:
        p.smile.value=.95
        p.vowel.value=max(p.vowel.value,.26+.22*sin(2.05*pi*b))
    return energy,body,(.055*body if laugh else 0.)

def target(p,side,name):
    """Return wrist, elbow guide, finger axis, thumb axis, two clavicle
    angles, and finger shape. Pair poses use the moving chest centre."""
    s=1 if side=='Left' else -1
    b,i=p.beat,p.number
    rot=p.chest.to_3x3()
    a=p.at(side+'Arm')
    centre=p.chest@p.centre
    hip=p.pelvis@p.at('Hips')
    shoulder=p.chest@a
    phase=p.phase
    sway=sin(phase+.93*b)
    drift=sin(phase+pi*b)
    def frame(pos,pole,d,thumb,h,r,style):
        return (pos,rot@V(pole),rot@V(d).normalized(),rot@V(thumb).normalized(),h,r,style)
    def chest(x,y,z):return centre+rot@V((x*s,y,z))
    def waist(x,y,z):return hip+rot@V((x*s,y,z))
    hero=side==p.accent
    if getattr(p,'seated_pose',False):
        if p.at_table and not hero:
            # The two near tables have different diameters of clear reach.
            y=-.594 if p.s=='35' else -.359
            h=0.811 if p.s=='35' else 0.816
            pitch=-0.129 if p.s=='35' else -0.177
            return (V((.101,y,h)),V((0.33 if p.s=='35' else 0.19,.06,-1)),V((-.23,-1,pitch)),
                    V((-1,.2,.33)),-.04,.165,'cloth')
        if name=='lap' or (name in ('call','pump','cradle','toast') and not hero):
            knee=p.at(side+'Leg')
            thigh=p.at(side+'UpLeg')
            # A full skirt rises above the thighs. Support the heel of
            # the glove on the pleats, with the elbow outside the skirt.
            if p.skirt:
                return frame(thigh.lerp(knee,.66)+V((.023*s,0,.267)),
                             (.71*s,.21,-1),(-.41*s,-1,-.50),(-s,.36,.31),-.03,.09,'cloth')
            return frame(thigh.lerp(knee,.63)+V((.005*s,0,.124)),
                         (.3*s,.2,-1),(-.16*s,-1,-.13),(-s,.2,.29),-.03,.075,'cloth')
    if name=='clap':
        # At impact both wrists use the same plane. Different trajectories
        # on recoil, with the dominant hand moving a little further.
        gap=sin(pi*b)**2
        span=.103+.022*sin(phase+1.63*b)+.012*s
        centre+=gap*(rot@V((.018*sway,.012*drift,.024*sin(b*2.2+phase))))
        if i==19:
            centre+=rot@V((.034,.042,-.039))
            rot=rot@Matrix.Rotation(.18,3,'Z')
        x=getattr(p,'clap_gap',CONTACT.get(i,.044 if p.skirt else .047))+gap*span
        y=-.321-.025*(i in (18,19))+.056*gap
        z=-.082+.013*s+.027*s*gap+.016*sin(phase)
        return frame(chest(x,y,z),(.32*s,.18,-1),(s*(.036+.055*gap),-.57,1),
                     (0,1,.57),.03+.037*gap,.157,'clap')
    if name in ('cup','call') and (name=='cup' or hero):
        gaze=p.nod.to_3x3()@p.face_axes
        lip=p.nod@p.lip
        pos=lip+gaze@V((s*(.09+.003*drift),-.015,-.123+.005*sway))
        if i==11:
            # Short reach on the outside seat of the back booth.
            pos+=gaze@V((.013*s,-.019,0))
        return (pos,rot@V((.46*s,-.28,-1)),gaze@V((.10*s,-.51,1)),
                gaze@V((.16*s,1,.51)),.09,.17,'cup')
    if name in ('pump','wind') and hero:
        if name=='pump':
            return frame(shoulder+rot@V((s*(.114+.021*drift),-.136,.426+.015*sway)),
                         (s,.44,-.38),(-s*.11,-.05,1),(-s,-.41,0),.32,.125,'fist')
        return frame(chest(.236,-.236,-.011+.029*drift),(.65*s,.42,-1),
                     (-.2*s,-.19,1),(-s,-.41,0),.026,.075,'fist')
    if name=='both':
        return frame(shoulder+rot@V((s*(.21+.036*sway),-.103+.037*s,.421+.028*drift*s)),
                     (.89*s,.79,-.42),(.24*s,-.13,1),(-s,-.62,.1),.34,.09,'lift')
    if name in ('toast','cradle') and side=='Left':
        if name=='toast':
            return frame(chest(.144+.025*drift,-.397,.146+.019*sway),
                         (.54,.19,-1),(-.38,-1,.5),(0,0,1),.22,.24,'stem')
        return frame(chest(.119,-.263,-.161+.014*sway),
                     (.15,.58,-1),(-.67,-1,.14),(0,0,1),.01,.064,'stem')
    if name=='point':
        if (side=='Right' if getattr(p,'navy',False) else hero):
            # Look through the extended index toward the microphone.
            yaw=max(-.88,min(.88,p.look*.70))
            if getattr(p,'navy',False):yaw-=.125
            d=V((sin(yaw)+.12*s,-cos(yaw),.20+.05*drift)).normalized()
            return frame(shoulder+rot@(d*.503),(.37*s,.04,-1),d,
                         (-s,.13,.6),.14,.31,'point')
        return frame(chest(.081,-(.248 if p.skirt else .191),-.117),(.26*s,.26,-1),
                     (-.85*s,.14,.69),(.65*s,.06,1),.02,.14,'cloth')
    if name=='clasp':
        # Lay the right hand over the left wrist at the waist.
        return frame(waist(.063 if s==1 else .050,-.195 if s==1 else -.237,.088 if s==1 else .125),
                     (.27*s,.46,-1),(-s,-.05,-.82 if s==1 else -.29),
                     (-.28*s,-1,.4),0,.06,'gather' if s==1 else 'fold')
    if name in ('pump','wind','hip','call') and not hero:
        # The inside elbow would otherwise brush the next sleeve as
        # the fist comes down in the extended first reverse.
        pole=(.16*s,1.,-.33) if p.s=='51' and i==8 and b>=5 else (.92*s,.74,-.3)
        return frame(waist(.202,-.148,.044+.008*sway),pole,
                     (-s,-.41,-.51),(-.2*s,.49,1),-.01,-.06,'cloth')
    if name=='pocket' and side=='Left':
        return frame(waist(.132,-.058,-.026),(.55*s,.91,-.34),
                     (-.72,.11,-1),(-.3,-1,.17),0,-.068,'low')
    # Gravity, not a position in front of the table. The small back swing
    # of the upper arm gives the hand room to hang alongside the thigh.
    length=sum((p.at(side+x)-p.at(side+y)).length for x,y in [('Arm','ForeArm'),('ForeArm','Hand')])
    return frame(shoulder+rot@V(((.058+.008*sway)*s,-.033-.039*drift,-length+.025)),
                 (.15*s,.93,-.31),(-.07*s,-.18,-1),(-.4*s,-1,.18),-.028,-.02,'low')

def play(p,f,lag,sway,load):
    for side in hand.SIDES:
        s=1 if side=='Left' else -1
        key=side+'Hand'
        w=p.at(key)
        items=[(weight,target(p,side,name)) for name,weight in p.action.items() if weight>0]
        assert 0<len(items)<=2
        t,pose=items[-1]
        pos,pole,d,thumb,lift,reach,style=pose
        other=style
        if len(items)>1:
            old=items[0][1]
            other=old[6]
            arc=t*(1-t)
            if getattr(p,"at_table",False) and side!=p.accent:arc=0.
            pos=old[0].lerp(pos,t)
            span=(pose[0]-old[0]).length
            pos+=p.chest.to_3x3()@V((s*.24*arc*span,-.68*arc*span,.02*arc))
            if "clasp" in p.action:
                # Cross at the wrist. The right hand passes in front on
                # the way to and from the relaxed hold.
                pos+=p.chest.to_3x3()@V((s*.051*arc, -.47*arc if s<0 else .023*arc,0))
                if p.number==11:
                    pos+=p.chest.to_3x3()@V((s*.32*arc,0,0))
            pole=old[1].lerp(pole,t)
            turn=hand.plane(old[2],old[3]).lerp(hand.plane(d,thumb),t)
            d,thumb=turn.col[0].xyz,turn.col[1].xyz
            lift=lift*t+(1-t)*old[4]
            reach=reach*t+(1-t)*old[5]
        brace=load if side==p.palm else 0.
        if p.up_now<1:
            # Preserve the linen brace and the outgoing pose of 32.
            u=smooth((p.up_now-.24)/.76)
            # Move the resting wrist with the hips as the head comes
            # forward. The kit's neutral wrist can be at cheek height.
            rest=p.pelvis@(p.at('Hips')+V((s*.178,-.27,.108)))
            if style=='stem':
                rest+=V((0,-.108,.087))
            pos=rest.lerp(pos,u).lerp(p.table_grip@w,brace)
            # Clear the loaded palm as the other arm comes away from
            # the lap, then close the hands once the shoulders are up.
            pos.x+=s*.33*u*(1-u)*(1-brace)
            pos.z+=.232*brace*(1-brace)
            pole=V((s*.33,.14,-1)).lerp(pole,u*(1-brace))
            lift*=u
            reach=reach*u+.224*brace
        life=.38*sin(f*.126+p.phase+s)+.16*sway
        free=1-p.action.get('clap',0)*cos(pi*p.beat)**2
        if getattr(p,'at_table',False) and side!=p.accent:free=0.
        life*=free
        lift+=.016*life+.035*lag*free
        # Bound the target with the *rotated* clavicle. Leave room to
        # bend the elbow even when the guest throws both arms up.
        a,e=[p.at(side+n) for n in ('Arm','ForeArm')]
        top=p.chest@p.rotate(side+'Shoulder',0,-s*lift,-s*reach)@a
        axis=pos-top
        length=(e-a).length+(w-e).length
        over=max(0,axis.length-length+.012)
        pos-=axis.normalized()*over*(1-brace)
        p.reach(side,T(pos-w),lift,reach,0,.05*life,pole)
        if style=='stem':
            hand.stem(p, p.chest.to_3x3()@V((-.87,-.44,.12)))
        else:
            cap=30 if style in ("clap","cup","cloth") else 23
            if getattr(p,"at_table",False) and side!=p.accent:cap=39
            hand.wrist(p,side,d,thumb,cap,brace)
            hand.fingers(p.bones,side,style,.36*lag*free,life,brace,brace=.27*sin(p.phase),source=other,mix=t)
        bend=(p.moved[side+'ForeArm']@e-top).angle(pos-p.moved[side+'ForeArm']@e,0.)
        p.folds[side].value=smooth((bend-.25)/1.61)

