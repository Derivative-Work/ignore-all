"""Alternate viewpoints for pose review, in scratch only.
Nothing here changes the production camera or the animation."""
from math import cos,sin
from mathutils import Vector
import bpy

# name, local shot, frame, seat, yaw from sternum, height offset, field height
POSES=(
    ('cup','51a',7,19,-.12,-.08,1.12),
    ('fist','51a',27,21,-.08,-.055,1.39),
    ('clap','51a',39,19,.58,-.13,1.16),
    ('point','15a',14,18,.44,-.14,1.24),
    ('toast','15a',30,16,.49,-.09,1.27),
    ('both','51a',5,6,.12,-.02,1.4),
    ('rest_m','51a',40,7,.64,-.25,1.34),
    ('rest_w','15a',88,18,-.31,-.23,1.31),
    ('call','15a',45,17,.46,-.08,1.24),
    ('laugh','51a',61,20,.21,-.18,1.24),
)
def run(take,pose,opts,out,record,complete):
    import sr_kit as k
    out=out/'poses'
    assert out.is_relative_to(k.ROOT/'scratch')
    out.mkdir(parents=True,exist_ok=True)
    actors={p.number:p for p in take.people}
    for name,shot,f,seat,angle,height,span in POSES:
        if seat not in actors or complete(out/(name+'.png')):continue
        p=actors[seat]
        pose(shot,f)
        for guest in actors.values():guest.instance.hide_render=guest!=p
        centre=p.world@(p.chest@p.centre)+Vector((0,0,height))
        axis=p.world.to_3x3()@p.chest.to_3x3()@Vector((sin(angle),-cos(angle),0))
        axis.z=.06
        lens=28
        camera=centre+axis.normalized()*(span*lens/20.25)
        k.camera(name,camera,centre,lens,4)
        bpy.context.view_layer.update()
        print('STUDY',name,shot,f,seat,p.action,flush=True)
        record(take.scene,name,opts,out)
        for guest in actors.values():guest.instance.hide_render=False
    if 17 in actors and not complete(out/'seated.png'):
        # Put the same diner back on his seat to show the supporting
        # hand and table separately, away from the foreground shade.
        from gr_seated_hands import Seated
        p=actors[17]
        for guest in actors.values():guest.instance.hide_render=guest!=p
        p.chair.location=p.chair_base
        p.chair.rotation_euler.z=p.chair_yaw
        for n,m in p.base.items():p.bones[n].matrix_basis=m
        bpy.context.view_layer.update()
        guest=Seated(p.rig,p.code,p.collection)
        guest.pose(135,shot='35')
        p.vowel.value=.77
        centre=p.world@Vector((0,-.21,1.013))
        eye=p.world@Vector((.91,-1.25,1.17))
        k.camera('Seated',eye,centre,31,5)
        bpy.context.view_layer.update()
        record(take.scene,'seated',opts,out)
