"""Shot 22 TV passes. Uses the hybrid reverse, with no writable M4 destination.

shot=22 camera=open screen=white|black|uv frames=1:160 res=1920x1080 spp=128
Omit camera=open for an original-camera comparison in scratch.
"""
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from club_hybrid import complete, record, k, g
import gr_hybrid_scenes as hybrid
import club_probe as probe

ROOT = k.ROOT / "assets/gen/blender/m6/22_tv"
LAST = 160


def camera_data(camera):
    cd = camera.data
    return dict(matrix_world=[list(row) for row in camera.matrix_world],
                lens=cd.lens, sensor_width=cd.sensor_width, sensor_height=cd.sensor_height,
                sensor_fit=cd.sensor_fit, shift_x=cd.shift_x, shift_y=cd.shift_y,
                focus_distance=cd.dof.focus_distance, fstop=cd.dof.aperture_fstop)


def export_cameras(scene, folder):
    from gr_club_probe import shoulder_camera
    r = scene.render
    data = dict(resolution=[r.resolution_x, r.resolution_y],
                pixel_aspect=[r.pixel_aspect_x, r.pixel_aspect_y],
                convention="Blender camera to world, row-major, local -Z forward, +Y up. Lens and sensor in mm.",
                frames={})
    for f in range(1, 62):
        move = probe.shoulder_move(f)
        old = shoulder_camera(*move)
        new = shoulder_camera(*move, f)
        bpy.context.view_layer.update()
        if old.matrix_world.translation != new.matrix_world.translation:
            raise RuntimeError(f"Eye changed at frame {f}")
        pair = dict(old=camera_data(old), new=camera_data(new))
        if f == 61 and pair["old"] != pair["new"]:
            raise RuntimeError("Camera mismatch on return to the approved shot")
        data["frames"][str(f)] = pair
        for camera in (old, new):
            bpy.data.cameras.remove(camera.data, do_unlink=True)
    path = folder / "cameras.json"
    text = json.dumps(data, indent=2) + "\n"
    if not path.exists() or path.read_text() != text:
        temp = path.with_suffix(".tmp")
        temp.write_text(text)
        temp.replace(path)
    return data["frames"]


def uv_only(scene):
    # Keep the physical cabinet, owner, hair and every other occluder.
    # Include the objects in instanced collections outside scene.objects.
    r, cy = scene.render, scene.cycles
    r.use_compositing = r.use_motion_blur = False
    r.filter_size = .01
    r.dither_intensity = 0
    cy.use_denoising = cy.use_adaptive_sampling = False
    cy.max_bounces = 0
    scene.world.color = (0, 0, 0)
    # A few rays at the right end of the stage escape to the world. Its
    # node background is independent of the viewport's world.color.
    scene.world.use_nodes = True
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            node.inputs["Strength"].default_value = 0
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0
    fmt = r.image_settings
    fmt.color_depth = "16"
    # Like 20, store the linear numbers without Standard's display transfer.
    fmt.color_management = "OVERRIDE"
    fmt.view_settings.view_transform = "Raw"
    fmt.view_settings.exposure = 0
    matte = bpy.data.materials.new("UV occluder")
    matte.use_nodes = True
    sh = g.Shader(matte)
    emit = sh.node("Emission")
    emit.inputs["Strength"].default_value = 0
    sh.set(sh.tree.nodes["Material Output"].inputs[0], emit.outputs[0])
    face = next(o for o in bpy.data.collections["TV"].objects if o.name.startswith("Phosphor"))
    for ob in bpy.data.objects:
        if ob == face:
            continue
        if ob.type == "LIGHT":
            ob.hide_render = True
        elif ob.type in ("MESH", "CURVE", "CURVES", "FONT", "SURFACE"):
            if not ob.material_slots:
                ob.data.materials.append(matte)
            for slot in ob.material_slots:
                slot.material = matte


def run(opts):
    variant = opts["screen"]
    opening = opts.get("camera", "old") == "open"
    if (opts["shot"] != "22" or variant not in ("white", "black", "uv")
            or opts.get("camera", "old") not in ("open", "old") or opts["device"] != "gpu"):
        raise ValueError("Expected shot=22 camera=open|old screen=white|black|uv device=gpu")
    out = Path(opts["out"]).resolve()
    proof = out.is_relative_to(k.ROOT / "scratch")
    width, height = map(int, opts["res"].split("x"))
    if (width, height) not in ((640, 360), (1920, 1080)):
        raise ValueError("Expected 16:9 proof or final")
    if not proof and (out != ROOT / variant or not opening or width != 1920
                      or int(opts["spp"]) != (1 if variant == "uv" else 128)):
        raise ValueError("Only the new full-size shot 22 TV passes can leave scratch")
    if "picks" in opts:
        frames = list(map(int, opts["picks"].split(",")))
    else:
        first, last = map(int, opts.get("frames", "1:160").split(":"))
        frames = range(first, last + 1)
    if not frames or min(frames) < 1 or max(frames) > LAST:
        raise ValueError("Use shot 22 local frames 1 to 160")
    opts.update(width=width, job="tv22_" + variant + ("_proof" if proof else ""))
    out.mkdir(parents=True, exist_ok=True)
    logs = k.ROOT / "scratch/hybrid" / opts["job"] / "measure"
    logs.mkdir(parents=True, exist_ok=True)

    # Same build, pose, sampling and render function as club_hybrid.run.
    scene, _, pose = hybrid.prepare(opts, ["22"])
    scene.frame_end = probe.LENGTH["22"]
    scene.cycles.adaptive_threshold = .026
    scene.render.resolution_x, scene.render.resolution_y = width, height
    bpy.context.view_layer.update()
    if opening:
        cameras = export_cameras(scene, out if proof else ROOT)
    if variant == "uv":
        uv_only(scene)
    for f in frames:
        name = f"22_{f:03}"
        path = out / (name + ".png")
        if complete(path):
            continue
        pose("22", f)
        if opening and f <= 61 and camera_data(scene.camera) != cameras[str(f)]["new"]:
            raise RuntimeError(f"Camera export mismatch at {f}")
        if variant == "uv":
            scene.camera.data.dof.use_dof = False
        record(scene, name, opts, logs)
        # Only a closed, complete PNG becomes visible at its destination.
        tmp = path.with_name("." + path.name)
        shutil.move(logs / path.name, tmp)
        tmp.replace(path)


if __name__ == "__main__":
    try:
        run(dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:]))
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)

