"""Per-set adapters for the hybrid renderer. Keep the original direction,
camera functions, lights on the stage and armature animation in each set."""
import bpy
from math import radians
import gr_kit as g
import gr_band
import gr_hybrid as look
import gr_show_skin as skin
import gr_seated_hands as hands
import club_plates as cp
from club_plates import club,k,voice

def vacant(opts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.current=None
    g.rng.seed(g.seed)
    g.materials()
    sc=bpy.context.scene
    cp.prepare(sc,opts['device'])
    return sc

def diner(ids,role,instance,jaw=None):
    import gr_club_inserts as dining
    code=instance['audience']
    number=dining.GUESTS[code][0]
    c=instance.instance_collection
    look.tailor(c,number,role,jaw)
    skin.fit(c,number)
    if role not in look.face.CHAIRS:
        for o in c.all_objects:
            for mod in o.modifiers:
                if mod.type=='SUBSURF':mod.render_levels=min(1,mod.render_levels)
    assert role+1 not in ids
    ids[role+1]=(look.face.CHAIRS.get(role,f'{code.lower()}_{role:02}'),c,instance)

def seating(s):
    # Insert layout, left to right, front tier then back tier. The stock
    # casting sometimes occupies more than one chair. Give each a local rig.
    rows=[(11,10),(9,1),(0,8),(27,5),(2,26),(12,13),(14,28),(3,29)]
    tote=s in ('54','55')
    if tote:del rows[2]
    seats=[n for row in rows for n in row]+[30,24,31]+([32] if tote else [])+[19,20,21]
    if s=='35':seats.extend((16,17,18,6))
    if s=='25':seats.extend((4,15,6))
    return seats

def inserts(opts,s):
    import club_inserts as ci
    sc=vacant(opts)
    # gr_people binds the current scene's cloth and shadow on import.
    import gr_club_inserts as dining
    from gr_club_exit import open_jaw
    ci.sets=dining
    if s=='35':
        for name,tone in [('Call','royal'),('Toast','midnight'),('Listen','ink')]:
            num,_,*rest=dining.GUESTS[name]
            dining.GUESTS[name]=(num,tone,*rest)
    ci.setup(s,sc)
    ids={}
    seats=seating(s)
    crowd=[o for o in sc.objects if o.get('audience')]
    assert len(seats)==len(crowd),(seats,[o.name for o in crowd])
    # In the bridge the last four seats have the original featured outfits.
    # Keep those masters there, and make the other instances independent.
    used=set()
    for role,person in reversed(list(zip(seats,crowd))):
        code=person['audience']
        if code in used:
            local='Supper %02d'%role
            dining.guest(code,alias=local)
            c=person.instance_collection=bpy.data.collections[local]
            bpy.context.view_layer.update()
            rig=next(o for o in c.all_objects if o.type=='ARMATURE')
            ci.diners.append(hands.Seated(rig,code,c))
        used.add(code)
        # The fitted lids, mouth and moustache follow this same shape key
        # in the reverse. Bind it even in 25, where it stays closed.
        jaw=open_jaw(person.instance_collection)
        jaw.value=0.
        guest=next(x for x in ci.diners if x.collection==person.instance_collection)
        guest.vowel=jaw
        diner(ids,role,person,jaw)
    if s=='35':
        look.show(sc,True)
        for o in sc.objects:
            if o.type=='LIGHT' and o.name.startswith(('Audience','Exit spill')):
                o.data.color=(1,.758,.555)
        # The snap has its original timing and cone. Warm its gel and
        # reduce the intensity on the near faces and satin in the pool.
        spots=ci.stage_lights[3]
        light,power=spots[1]
        spots[1]=(light,.78*power)
    elif s=='25':
        for o in sc.objects:
            if o.type=='LIGHT' and o.name.startswith(('House low','Bar','Pool on chairs')):
                o.data.color=(1,.63,.36)
                o.data.energy*=.50 if o.name.startswith('Pool') else .24
        for x in (-1.92,0,1.92):
            look.amber((x-.55,1.82,1.28),4.6,.16)
    # The two tote inserts already play against lowered practicals.
    # Preserve the separately lit board and the legibility of its leaves.
    def pose(view,f):
        sc.frame_set(f)
        sc.camera=ci.camera(view,f)
        bpy.context.view_layer.update()
    return sc,ids,pose


def ringside(sc,s):
    # House units only. Keep the stage keys, rim on the backcloth, and the
    # receiver's screen and LED independent of these practicals.
    look.practicals()
    for o in list(sc.objects):
        if o.type!='LIGHT':continue
        d=o.data
        x,y,z=o.location
        if d.type=='AREA':
            if d.energy in (350,120,420,260,195,380,160,164,117,170,88,82,48) and (s!='7' or d.energy in (164,117)):
                if s=='3' and d.energy in (420,260):continue
                d.energy*=.24 if y>0 else .095
                d.color=(1,.62,.37)
        elif d.type=='POINT' and abs(x)>6:
            d.energy*=.16
            d.color=(1,.51,.24)
        elif d.type=='POINT' and d.energy==2:
            gain=1 if y>0 else .63 if y>-2 else .36
            d.energy=2.85*gain
            d.color=(1,.55,.3)
            look.amber((x,y,z+.23),8.5*gain,.135)
    look.amber((-1.42,1.48,1.50),6.9,.24)
    if s in ('22','32'):
        look.amber((-2.,.7,2.6),37,.79,(-1.38,1.46,1.03),65)
        if s=='32':
            for x,y in ((-2.36,-1.29),(-5.31,-1.29),(-2.36,-3.82)):
                look.amber((x,y+.39,1.32),7 if y>-2 else 3.8,.145)
    else:
        look.amber((-.19,2.64,2.52),85,.8,(-1.14,1.36,1.04),74)
        look.amber((-1.63,.47,2.41),33,.57,(-.67,1.32,1.03),61)

def seated(sc,s):
    ringside(sc,s)
    c=bpy.data.collections['Owner' if s=='3' else 'Owner reverse']
    instance=next(o for o in sc.objects if o.instance_collection==c)
    look.cast.person(c,44,42,owner=True)
    skin.fit(c,44)
    return {43:('owner',c,instance)}

def crane(opts):
    sc=vacant(opts)
    club.shot,club.sing,club.led='3',0.,1.
    club.wine=g.material('oxblood',rough=.75)
    club.navy,club.black=g.material('midnight'),g.material('ink')
    club.chrome=k.mat_chrome('Polished')
    club.load_library()
    club.wood=g.finish('walnut',7,.29,0,(1,11,3))
    club.gold=g.finish('gold',94,.26,.76)
    cards=club.audience()
    for card in cards:card.hide_render=True
    probe=bpy.data.objects['probe']
    club.house()
    club.stage()
    band=gr_band.from_stage('v2')
    beam=club.lighting()
    ids=seated(sc,'3')
    c=ids[43][1]
    head=next(o for o in c.all_objects if o.type=='ARMATURE').pose.bones['mixamorig:Head']
    def pose(s,f):
        sc.frame_set(f)
        # A volume boundary must not become a solid in the Z pass.
        beam.hide_render=sc.view_layers[0].material_override is not None
        probe['led']=voice.VOICE['led'][voice.SHOTS[s]['start_frame']+f-1]
        probe.update_tag()
        club.tv.tune(s,f,club.signal)
        club.street.animate(s,f,'dark')
        hands.owner(c,f)
        head.rotation_mode='XYZ'
        head.rotation_euler.y=radians(-51)
        gr_band.perform(band,s,f)
        sc.camera=club.camera(f)
        bpy.context.view_layer.update()
    return sc,ids,pose

def reverse(opts,s):
    sc=vacant(opts)
    if s=='32':
        import club_exit as renderer
        import gr_club_exit as stage
    else:
        renderer=voice
        import gr_club_probe as stage
    renderer.stage=stage
    renderer.setup(s,sc)
    band=gr_band.from_stage('v2')
    if s=='32':
        ringside(sc,s)
        c=bpy.data.collections['Owner reverse']
        look.cast.person(c,44,42,owner=True)
        skin.fit(c,44)
        parts=set(c.all_objects)|{o for o,_,_ in stage.tailor.seams}
        parts.add(next(o for o in sc.objects if o.data==stage.tailor.mesh))
        for shoe in stage.owner.pair.values():parts.update([shoe,*shoe.children_recursive])
        ids={43:('owner',None,parts)}
        for role,guest in enumerate(stage.guests):
            name=('Call','Look','Listen','Bid','Applaud','Aside')[role]
            obj=next(o for o in sc.objects if o.get('audience')==name)
            diner(ids,role,obj,guest.vowel)
    else:ids=seated(sc,s)
    def pose(view,f):
        sc.frame_set(f)
        gr_band.perform(band,view,f)
        if s=='22' and 'screen' in opts:
            sc.camera=renderer.camera(view,f,opening=opts.get('camera')=='open',screen=opts['screen'])
        else:
            sc.camera=renderer.camera(view,f)
        if s=='32' and sc.view_layers[0].material_override:
            for obj in stage.dishes.children_recursive:obj.pass_index=43 if f>=stage.GRIP else 0
        bpy.context.view_layer.update()
    return sc,ids,pose

def performance(opts,s):
    take=cp.Take(s,opts)
    sc=take.scene
    ids=seated(sc,s) if s in ('5','7') else {}
    if s!='7':
        actor=take.players['watch' if s=='51' else s]
        if s=='15b':
            look.cast.build(take,'15b')
            look.cast.focus(take,'hand')
        else:look.cast.arm(actor)
        skin.warm(actor.skin,False)
        if s=='5':
            # Rotate the elbow behind the pointing hand on the low reverse.
            # Preserve the wrist path, finger curl, marks and timing.
            actor.point_pole=cp.V((-.20,.55,.17))
            for obj in (actor.skin,actor.suit):
                left=obj.vertex_groups.new(name='Pointing arm')
                left.add([v.index for v in obj.data.vertices if v.co.x>.144 and v.co.z>.80
                          and (v.co.x>.205 or v.co.z>1.036)],1,'REPLACE')
                cut=obj.modifiers.new('Pointing insert','MASK')
                cut.vertex_group=left.name
        ids[44]=('hypnotist_hand',None,actor.parts|getattr(take,'timepiece',set()))
    def pose(view,f):
        take.pose(f)
        if s=='7':take.actor.show(False)
        elif s=='5':
            # Her pointing hand is the LEFT one. Only the other arm has
            # the close-insert mask, so isolate this forearm in rest space.
            for obj in actor.parts:
                if obj.type=='MESH':
                    obj.hide_render=not (obj in (actor.skin,actor.suit) or actor.cuffs.get(obj)=='Left')
        bpy.context.view_layer.update()
    return sc,ids,pose

def prepare(opts,views):
    s=views[0]
    if s in ('25','35','54','55'):return inserts(opts,s)
    if s=='3':return crane(opts)
    if s in ('6','22','32'):return reverse(opts,s)
    return performance(opts,'51' if s.startswith('51') else s)

