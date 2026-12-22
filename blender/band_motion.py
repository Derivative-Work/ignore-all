"""CPU comparison, run once per band version with Blender -- band=v1|v2.

Use the actual evaluated pose on the five armatures. Hide the meshes only
for this joint pass. band_check.py does the skinned mesh tests separately.
"""
import os
import sys
import json
import time
import traceback
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent/p) for p in ("lib",".","ep")]
import bpy
import numpy as np
import gr_band as band
import gr_kit as kit

OUT = Path("scratch/band/v2/check")
JOINTS = ["Hips","Spine","Spine1","Spine2","Neck","Head"]+[
    s+n for s in band.SIDES for n in ("UpLeg","Leg","Foot","ToeBase","Shoulder","Arm",
        "ForeArm","Hand","HandIndex1","HandMiddle2","HandRing2","HandPinky2")]
TRACKS = {"vibes":["vibes"],"bongos":["bongos"],"bass":["bass"],
          "drums":["drums_accent","drums_cymbal","drums_kick"],"trumpet":["trumpet_notes"]}


def differences(part, xyz):
    """Compare the lead-in to consecutive attacks of the same kind.

    Subtract the impact position. This removes the effect of striking a
    different key. Keep the *same* scheduled hits in both measurements.
    """
    kinds = {}
    for track in TRACKS[part]:
        for h in band.hits(track):
            key = track
            if part=="bongos":
                key += "_"+h["drum"]
            kinds.setdefault(key,[]).append(h["f"])
    results = {}
    for key,times in kinds.items():
        pairs = [(a,b) for a,b in zip(times,times[1:]) if b-a<=24 and a>=5]
        names = (["RightFoot","RightLeg"] if key=="drums_kick" else
                 [s+n for s in band.SIDES for n in ("Hand","ForeArm")])
        path = xyz[:,[JOINTS.index(n) for n in names]]
        def approach(f):
            return path[f-5:f]-path[f]
        distances = np.array([np.sqrt(np.mean(np.sum((approach(a)-approach(b))**2,axis=-1)))
                              for a,b in pairs])
        results[key] = dict(pairs=len(pairs),median_mm=float(np.median(distances)),
                            p90_mm=float(np.percentile(distances,90)))
    return results


def summarise(player, data):
    xyz = data[:,:,:3]*1000
    rotation = data[:,:,3:]
    speeds = np.linalg.norm(np.diff(xyz,axis=0),axis=-1)
    rotations = np.abs((rotation*rotation[:1]).sum(axis=-1))
    change = np.abs((rotation[1:]*rotation[:-1]).sum(axis=-1))
    result = {}
    def degrees(x):
        return float(np.degrees(2*np.arccos(np.clip(x,0.,1.))))
    for j,n in enumerate(JOINTS):
        # Robust envelope to avoid describing a solo by one outlier.
        box = np.percentile(xyz[:,j,:], [5,95],axis=0)
        result[n] = dict(range_mm=(box[1]-box[0]).tolist(),
                         excursion_mm=float(np.linalg.norm(box[1]-box[0])),
                         local_deg=degrees(rotations[:,j].min()),
                         fastest_deg=degrees(change[:,j].min()),
                         fastest_frame=int(change[:,j].argmin()+1),
                         peak_mm_per_frame=float(speeds[:,j].max()),
                         peak_frame=int(speeds[:,j].argmax()+1))
    return dict(joints=result,attacks=differences(player.part,xyz))


def main():
    options = dict(a.split("=",1) for a in sys.argv[sys.argv.index("--")+1:])
    version = options["band"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    OUT.mkdir(exist_ok=True,parents=True)
    parts = options.get("parts",",".join(band.NAMES)).split(",")
    with bpy.data.libraries.load(str(kit.library)) as (_,library):
        library.collections = [band.NAMES[part] for part in parts]
    for part in parts:
        kit.place(band.NAMES[part],(0,0,0))
    ensemble = band.ensemble(parts,version)
    # Only sample the rig transforms. Retain the hidden mesh datablocks so
    # the same costume and prop evaluation code runs as during rendering.
    for o in list(scene.objects):
        if o.instance_collection:
            scene.collection.objects.unlink(o)
    for p in ensemble.players:
        scene.collection.objects.link(p.rig)
    bpy.context.view_layer.update()
    saved = OUT/("motion_"+version+".json")
    result = json.loads(saved.read_text()) if saved.is_file() and "parts" in options else {}
    count = band.MUSIC["n_frames"]
    t = time.monotonic()
    for p in ensemble.players:
        frames = np.zeros((count,len(JOINTS),7))
        for f in range(count):
            p.pose(f)
            if f==0:
                initial = {n:p.bones[n].matrix_basis.copy() for n in p.bones}
            graph = bpy.context.evaluated_depsgraph_get()
            rig = p.rig.evaluated_get(graph)
            for i,n in enumerate(JOINTS):
                bone = rig.pose.bones[p.bones[n].name]
                frames[f,i,:3] = rig.matrix_world @ bone.head
                frames[f,i,3:] = bone.matrix_basis.to_quaternion()
        # Include a backwards seek and a return to the initial pose.
        p.pose(0)
        delta = max(abs(v) for n,m in initial.items() for row in p.bones[n].matrix_basis-m for v in row)
        result[p.part] = summarise(p,frames)
        result[p.part]["seek_drift"] = delta
        np.save(OUT/(version+"_"+p.part+".npy"),frames)
        print(p.part,"completed",time.monotonic()-t,"seek",delta,flush=True)
    (OUT/("motion_"+version+".json")).write_text(json.dumps(result,indent=2))


try:
    main()
except BaseException:
    traceback.print_exc()
    sys.stderr.flush()
    sys.stdout.flush()
    os._exit(1)
sys.stdout.flush()
os._exit(0)

