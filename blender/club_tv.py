"""Run in Blender to photograph the Volunteer, then in project Python to expose the CRT."""
import json
import os
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[1]
NEGATIVE = ROOT / "assets/gen/blender/lib/club_portrait.png"


def photograph():
    import bpy
    sys.path[:0] = [str(ROOT / "blender/lib"), str(ROOT / "blender")]
    import sr_kit as k
    import gr_kit as g
    import glass_room as room

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Portrait booth")
    scene.world.color = (0.17, 0.17, 0.17)
    scene.view_settings.view_transform = "Standard"
    scene.render.engine = "CYCLES"
    scene.cycles.seed = g.seed
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    scene.render.resolution_x, scene.render.resolution_y = 1536, 1024
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(NEGATIVE)
    g.materials()
    room.black, room.chrome = g.dark, g.chrome
    rig = k.probe(scale=.2 / k.PROBE_R, led_role="ivory")
    rig["arm_l"] = rig["arm_r"] = .44
    rig.rotation_euler.x = -.145
    room.club_joints()
    bpy.data.objects["probe.shoulder_l"].rotation_euler.y = -.14
    bpy.data.objects["probe.shoulder_r"].rotation_euler.y = .14
    for name, pos, watts, w, h in (
        ("Broad", (-.62, -.51, .58), 19, .31, .74),
        ("Edge", (.42, .21, .32), 29, .14, .63),
        ("Bounce", (.48, -.58, -.42), 7, .45, .14),
    ):
        k.area_light(name, pos, (0, 0, 0), watts, w, "ivory", size_y=h)
    k.camera("Portrait", (0, -1.45, .19), (0, 0, .002), 67)
    bpy.ops.render.render(write_still=True)


def expose():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    spec = json.loads((ROOT / "config/signs.json").read_text())["club_tv"]
    caption, = spec["lines"]
    face = ImageFont.truetype(ROOT / "remotion/public/fonts" / spec["font"], 126)
    # The full 352 x 278 mm face includes the margin concealed by the gasket.
    w, h = 2112, 1668
    y, x = np.ogrid[-1:1:complex(h), -1:1:complex(w)]
    glass = Image.fromarray((30 + 113*np.exp(-1.9*x*x-2.8*(y+.11)**2)).astype("uint8"))
    source = Image.open(NEGATIVE).convert("RGBA")
    source = source.resize((1770,1180),Image.Resampling.LANCZOS)
    glass.paste(source.convert("L").point(lambda x: (x/255)**1.17 * 192), ((w-source.width)//2, 111), source.getchannel("A"))
    # Tall terminal cells leave counters open at the oblique angle of shot 5.
    ink = Image.new("L", (round(face.getlength(caption))+16, 140))
    ImageDraw.Draw(ink).text((8, 99), caption, 255, font=face, anchor="ls", stroke_width=2)
    ink = ink.resize((1856, 161), Image.Resampling.LANCZOS)
    glass.paste(255, (128, 1270), ink)
    beam = np.asarray(glass, dtype=np.float32)
    beam += .23 * np.asarray(glass.filter(ImageFilter.GaussianBlur(8)))
    beam += .08 * np.asarray(glass.filter(ImageFilter.GaussianBlur(33)))
    beam *= 1 - .19*(x*x+y*y)**2/3
    beam *= .94 + .06*np.cos(np.pi*234*y)
    rgb = np.clip(beam[:,:,None]*[.875,.936,1.02],0,255)
    Image.fromarray(rgb.astype("uint8")).save(NEGATIVE.with_name("club_tv.png"))


if __name__ == "__main__":
    if "bpy" in sys.modules:
        try:
            photograph()
        except BaseException:
            traceback.print_exc()
            sys.stderr.flush()
            sys.stdout.flush()
            os._exit(1)
        sys.stdout.flush()
        os._exit(0)
    expose()
