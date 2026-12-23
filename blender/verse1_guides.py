"""Unfiltered depth and visible stand-in mattes from the M4 verse cameras.

Use scripts/codex_gpu.sh render NAME blender/verse1_guides.py job=NAME
shot=8,12 out=assets/gen/blender/m4/plates. For range and occlusion tests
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
from verse1_plates import Verse, k

WIDTH, HEIGHT = 1280, 720
# Enclose the visible set and the entire walk. The curtain is over 12 m
# away at screen right in 12. Inverse Z keeps detail on the moving figure.
RANGES = {"8": (2.56, 5.57), "12": (4.72, 12.10)}
PILOT = {"8": [1, 60, 108], "12": [1, 70, 79, 84, 99, 112]}
BODY, LEFT, RIGHT, BOARD = 1, 2, 3, 4


def setup(take, temp):
    scene = take.scene
    render = scene.render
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
        if ob.parent == take.shoes["Left"]:
            ob.pass_index = LEFT
        if ob.parent == take.shoes["Right"]:
            ob.pass_index = RIGHT
    if take.s == "12":
        for ob in bpy.data.collections["Plank"].objects:
            ob.pass_index = BOARD
        bpy.data.objects["Pine"].pass_index = BOARD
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
    assert np.isin(ids, [0, BODY, LEFT, RIGHT, BOARD]).all(), np.unique(ids)[:20]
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


def visible(ids):
    return (ids >= BODY) & (ids <= RIGHT)


def proof(take, f, temp, z, ids, directory):
    def span(a):
        return np.round(np.percentile(a, [0, 1, 5, 50, 95, 99, 100]), 3).tolist() if a.size else []

    print(
        "Probe",
        take.s,
        f,
        "z",
        span(z[z > 0]),
        "person",
        span(z[visible(ids)]),
        "missing",
        int((z == 0).sum()),
        "id counts",
        np.bincount(ids.astype(int).ravel()).tolist(),
        flush=True,
    )
    if take.s == "12" and 60 <= f <= 105:
        # Render a counterfactual only in scratch. Confirm that the pixels
        # which switch to a shoe were nearer plank hits in the real scene.
        bpy.data.objects["Pine"].hide_render = True
        bpy.context.view_layer.update()
        behind, unseen = capture(temp)
        hidden = (ids == BOARD) & visible(unseen)
        print(
            "Occluded",
            f,
            "left",
            int((hidden & (unseen == LEFT)).sum()),
            "right",
            int((hidden & (unseen == RIGHT)).sum()),
            "total",
            int(hidden.sum()),
            "depth difference",
            span((behind - z)[hidden]),
            flush=True,
        )
        assert np.all(behind[hidden] > z[hidden])
        grey(directory / f"hidden_{f:03}.png", hidden * 255)
        grey(directory / f"board_{f:03}.png", (ids == BOARD) * 255)


def run(shot, opts, command):
    start = monotonic()
    take = Verse(shot, opts)
    out = Path(opts["out"]).resolve() / shot
    trial = opts.get("proof") == "1"
    if trial:
        assert out.is_relative_to(k.ROOT / "scratch")
    near, far = RANGES[shot]
    temp = k.ROOT / "scratch/m4vg" / (opts["job"] + ".exr")
    temp.parent.mkdir(parents=True, exist_ok=True)
    for folder in ("depth", "standin_mask"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    setup(take, temp)
    marks = json.loads((k.ROOT / "assets/gen/blender/m4/plates" / shot / "marks.json").read_text())
    assert take.keys == [int(n) for n in marks["frames"]]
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
            standin_mask="Visible stand-in 255, all other pixels 0.",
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
        mask = visible(ids)
        assert mask.any() and np.all(z[mask] > 0)
        if trial:
            proof(take, f, temp, z, ids, out)
        inv = np.divide(1.0, z, out=np.zeros_like(z), where=z > 0)
        tone = np.clip((inv - 1 / far) / (1 / near - 1 / far), 0, 1)
        assert np.all((tone[mask] > 0) & (tone[mask] < 1))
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
                "blender/verse1_guides.py",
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
