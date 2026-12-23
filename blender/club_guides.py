"""Unfiltered depth and visible stand-in mattes from the club and pavement cameras.
Adapted from blender/verse1_guides.py.

Use scripts/codex_gpu.sh render NAME blender/club_guides.py job=NAME
shot=7,29,50 out=assets/gen/blender/m4/plates. For range and occlusion tests
add proof=1 and direct output to scratch. The RGB plates are never written.
"""

import sys
import os
import json
import struct
import traceback
import zlib
from pathlib import Path
from time import monotonic

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
import OpenImageIO as oiio
from club_plates import Take, k
from street_plates import Pavement

WIDTH, HEIGHT = 1280, 720
RANGES = {"7": (4.38, 10.4), "29": (1.82, 27.6), "50": (1.76, 3.20)}
PILOT = {"7": [1, 41, 64, 109], "29": [1, 20, 40, 51, 101], "50": [1, 17, 46, 106]}
BODY, GLASSES = 1, 2


def setup(take, temp):
    scene = take.scene
    render = scene.render
    scene.compositing_node_group = None
    render.use_compositing = False
    render.resolution_x, render.resolution_y = WIDTH, HEIGHT
    render.use_motion_blur = False
    take.camera.data.dof.use_dof = False
    assert scene.camera == take.camera
    render.film_transparent = True
    render.image_settings.file_format = "OPEN_EXR"
    render.image_settings.color_depth = "32"
    render.image_settings.exr_codec = "NONE"
    render.filepath = str(temp)
    cy = scene.cycles
    cy.samples = 1
    cy.use_denoising = cy.use_adaptive_sampling = cy.use_animated_seed = False
    cy.max_bounces = 0
    cy.sample_clamp_direct = 0
    cy.pixel_filter_type = "BLACKMAN_HARRIS"
    cy.filter_width = 0.01
    layer = scene.view_layers[0]
    # Metric camera-axis depth in the float image. The object pass is taken at
    # the very same first hit, with every visible set surface still occluding.
    mat = bpy.data.materials.new("Camera depth")
    if mat.node_tree is None:
        mat.use_nodes = True
    mat.cycles.emission_sampling = "NONE"
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    camera = nodes.new("ShaderNodeCameraData")
    emit = nodes.new("ShaderNodeEmission")
    output = nodes.new("ShaderNodeOutputMaterial")
    index = nodes.new("ShaderNodeObjectInfo")
    pack = nodes.new("ShaderNodeCombineXYZ")
    links.new(camera.outputs["View Z Depth"], pack.inputs["X"])
    links.new(index.outputs["Object Index"], pack.inputs["Z"])
    links.new(pack.outputs[0], emit.inputs["Color"])
    links.new(emit.outputs[0], output.inputs["Surface"])
    layer.material_override = mat
    for ob in bpy.data.objects:
        ob.pass_index = 0
    for ob in take.actor.parts:
        ob.pass_index = BODY
    if take.s == "29":
        for ob in take.glasses.children_recursive:
            ob.hide_render = False
            ob.pass_index = GLASSES
    take.actor.show(True)
    bpy.context.view_layer.update()
    print("OptiX", cy.device, "prepare", take.s, "parts", len(take.actor.parts), flush=True)


def capture(temp):
    bpy.ops.render.render(write_still=True)
    src = oiio.ImageInput.open(str(temp))
    if src is None:
        raise RuntimeError(oiio.geterror())
    try:
        names = src.spec().channelnames
        im = src.read_image(format=oiio.FLOAT)
    finally:
        src.close()
    z = im[:, :, names.index("R")]
    ids = im[:, :, names.index("B")]
    assert ids.shape == (HEIGHT, WIDTH)
    assert np.isin(ids, [0, BODY, GLASSES]).all(), np.unique(ids)[:20]
    return z, ids


def grey(path, image):
    """PNG type 0, 8 bits. No transfer curve, text, stamp or dither."""

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    rows = np.zeros((HEIGHT, WIDTH + 1), dtype=np.uint8)
    rows[:, 1:] = image
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 0, 0, 0, 0)
    data = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(rows.tobytes(), 3))
        + chunk(b"IEND", b"")
    )
    part = path.with_suffix(".part")
    part.write_bytes(data)
    part.replace(path)


def run(shot, opts, command):
    start = monotonic()
    take = (Take if shot == "7" else Pavement)(shot, opts)
    take.pose(1)
    out = Path(opts["out"]).resolve() / shot
    trial = opts.get("proof") == "1"
    if trial:
        assert out.is_relative_to(k.ROOT / "scratch")
    else:
        assert out.parent == k.ROOT / "assets/gen/blender/m4/plates"
    near, far = RANGES[shot]
    temp = k.ROOT / "scratch/m4pl/exr" / (opts["job"] + ".exr")
    temp.parent.mkdir(parents=True, exist_ok=True)
    for folder in ("depth", "standin_mask"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    setup(take, temp)
    marks = json.loads((k.ROOT / "assets/gen/blender/m4/plates" / shot / "marks.json").read_text())
    assert list(take.keys) == [int(n) for n in marks["frames"]]
    first, last = map(int, opts.get("frames", f"1:{take.length}").split(":"))
    assert 1 <= first <= last <= take.length
    frames = PILOT[shot] if trial else range(first, last + 1)
    info = out / "guides.json"
    if not trial:
        meta = dict(
            shot=shot,
            frames=take.length,
            fps=24,
            resolution=[WIDTH, HEIGHT],
            near_m=near,
            far_m=far,
            depth="Camera-axis Z in metres. Round 255 * (1/Z - 1/far) / (1/near - 1/far), clipped to 0..255. Misses 0.",
            standin_mask="Visible stand-in including anything held, 255, all other pixels 0.",
        )
        commands = []
        if info.exists():
            prev = json.loads(info.read_text())
            if any(prev[key] != value for key, value in meta.items()):
                raise ValueError("Existing guide settings do not match")
            commands = prev["commands"]

    for f in frames:
        name = f"{shot}_{f:03}.png"
        dest, matte = out / "depth" / name, out / "standin_mask" / name
        if not trial and dest.exists() and matte.exists():
            continue
        take.pose(f)
        if f in take.keys:
            take.record(f)
            assert take.marks[f]["pixels"] == marks["frames"][str(f)]["pixels"]
        z, ids = capture(temp)
        mask = ids > 0
        if shot == "29":
            print("Glasses", f, int((ids == GLASSES).sum()), flush=True)
            assert take.angle == "29" and (ids == GLASSES).any()
        assert mask.any() and np.all(z[mask] > 0)
        if trial:
            print("Ranges", shot, f, np.round(np.percentile(z[z>0], [0, 1, 5, 50, 90, 99, 100]),3), flush=True)
        inv = np.divide(1.0, z, out=np.zeros_like(z), where=z > 0)
        tone = np.clip((inv - 1 / far) / (1 / near - 1 / far), 0, 1)
        assert trial or np.all((tone[mask] > 0) & (tone[mask] < 1))
        grey(dest, np.rint(tone * 255))
        grey(matte, mask * 255)
        print(
            "Guide",
            shot,
            f,
            int(mask.sum()),
            float(z[mask].min()),
            float(z[mask].max()),
            "extent",
            float(z.min()),
            float(z.max()),
            round(monotonic() - start, 2),
            flush=True,
        )
    temp.unlink(missing_ok=True)
    if not trial:
        if command not in commands:
            commands.append(command)
        meta["command"] = " && ".join(commands)
        meta["commands"] = commands
        info.write_text(json.dumps(meta, indent=2) + "\n")
    print("Finished guides", shot, round(monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    try:
        args = sys.argv[sys.argv.index("--") + 1 :]
        options = dict(a.split("=", 1) for a in args)
        command = " ".join(
            [
                "scripts/codex_gpu.sh",
                "render",
                options["job"],
                "blender/club_guides.py",
                *(a for a in args if a != "device=gpu"),
            ]
        )
        for s in options["shot"].split(","):
            run(s, options, command)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
