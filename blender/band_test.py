"""Rehearse one player at a time on the d_band set or play the full chorus.
-- part=vibes|bongos|bass|drums|trumpet|chorus [start=1860 count=96]
"""
import os, sys, time, traceback
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path(__file__).resolve().parent / p) for p in ("lib",".","ep")]


def main():
    import bpy
    import glass_room as room
    import gr_kit as g
    import gr_band as band
    start=time.monotonic()
    args=dict(a.split("=",1) for a in sys.argv[sys.argv.index("--")+1:])
    part=args["part"]
    chorus=part=="chorus"
    folder=Path(args.get("out","scratch/band/"+("rehearsal" if chorus else "test_"+part)))
    folder.mkdir(exist_ok=True,parents=True)
    first=int(args.get("start",1710 if chorus else 1852))
    length=int(args.get("count",240 if chorus else 96))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new("Blue hour")
    scene.world.color=room.k.col("midnight")[:3]
    scene.view_settings.view_transform="Standard"
    scene.view_settings.exposure=-1.65
    r=scene.render
    r.engine="CYCLES"
    r.threads_mode="FIXED"
    r.threads=16
    r.resolution_percentage=100
    r.resolution_x,r.resolution_y=640,360
    r.use_persistent_data=True
    r.image_settings.color_mode="RGB"
    cy=scene.cycles
    if args.get("device") == "gpu":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        if not any(d.use for d in prefs.devices):
            raise RuntimeError("OptiX unavailable")
        cy.device = "GPU"
    cy.samples=16
    cy.use_adaptive_sampling=True
    cy.adaptive_min_samples=4
    cy.adaptive_threshold=.05
    cy.seed=band.SEED
    cy.use_denoising=True
    cy.max_bounces=5
    cy.diffuse_bounces=1
    g.materials()
    with bpy.data.libraries.load(str(g.library)) as (_,data):
        data.collections=list(band.NAMES.values())+"Deck Drop Wings Valance Mic Stool Side".split()
    room.shot="d_band"
    _,front=room.stage()
    for o in front:
        o.hide_render=True
    # Only the riser, soft goods and backlights enter these timing tests.
    for name,keep in (("Deck",("Riser","Runner","Lip")),("Drop",("Pinch",))):
        c=bpy.data.collections[name]
        for o in list(c.objects):
            if not o.name.startswith(keep):
                c.objects.unlink(o)
    for o in list(scene.objects):
        if o.name.startswith(("Wings","Valance")) or o.type=="LIGHT":
            o.hide_render=True
    room.light((0,3.8,2.55),"key",220,.32,(0,5.74,1.83),78).data.spot_blend=1
    room.light((0,-.4,2.1),"rim",120,2,(0,3,.45))
    for group in band.NAMES.values():
        for obj in bpy.data.collections[group].all_objects:
            for m in obj.modifiers:
                if m.type=="SUBSURF":
                    m.render_levels=1
    room.camera(1)
    ensemble=band.ensemble(None if chorus else [part], args.get("band", "v1"))
    print("Built",time.monotonic()-start,flush=True)
    print(scene.statistics(bpy.context.view_layer))
    for f in range(first,first+length):
        p=folder/f"{part}_{f:04}.png"
        if p.exists():
            continue
        t=time.monotonic()
        scene.frame_set(f)
        members=ensemble.pose(f)
        r.filepath=str(p.resolve())
        bpy.ops.render.render(write_still=True)
        print("Frame",f,round(time.monotonic()-t,3),[o.metrics for o in members],flush=True)

try:
    main()
except BaseException:
    traceback.print_exc()
    sys.stderr.flush()
    sys.stdout.flush()
    os._exit(1)
sys.stdout.flush()
os._exit(0)

