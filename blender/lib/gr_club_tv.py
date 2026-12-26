"""Ringside closed circuit. Local coordinates are metres from the table pedestal."""
from math import sin, cos, tau
import json
import numpy as np
import bpy
from mathutils import Vector as V, Matrix
from mathutils.geometry import interpolate_bezier
import sr_kit as k
import gr_kit as g


SEGMENTS = 1664
LENGTH = 1.913
SEATED = .712  # 512 mm seat plus the radius of the shell


def set_back(chair):
    # Sit forward on the cushion so the dome and socket clear the tufting.
    chair.location += chair.rotation_euler.to_matrix() @ V((0,-.065,0))


def picture():
    face = next(o for o in bpy.data.collections["TV"].objects if o.name.startswith("Phosphor"))
    path = g.library.with_name("club_tv.png")
    if not path.exists():
        raise FileNotFoundError("Run blender/club_tv.py in Blender, then again in project Python")
    face.data = face.data.copy()
    uv = face.data.uv_layers.new(name="Raster")
    for loop in face.data.loops:
        x, _, z = face.data.vertices[loop.vertex_index].co
        # The viewer looks toward -Y. Project straight onto the curved tube.
        uv.data[loop.index].uv = (.5 - (x + .037) / .352, .5 + (z - .946) / .278)
    screen = g.material("ink", rough=.22)
    screen.name = "Closed circuit"
    shader = g.Shader(screen)
    glass = shader.tree.nodes["Principled BSDF"]
    raster = shader.node("TexImage", image=bpy.data.images.load(str(path)), extension="EXTEND")
    shader.set(glass.inputs["Emission Color"], raster.outputs[0])
    shader.set(glass.inputs["Emission Strength"], 3.3)
    shader.set(glass.inputs["Specular IOR Level"], .13)
    face.active_material = screen
    return face


SNOW_SEED = json.loads((k.ROOT / "config/seeds.json").read_text())["tv_static"]
COLS, ROWS = 768, 600


def connected(shot):
    number = str(shot)
    if number.isdecimal():
        return int(number) <= 6 or number == "35"
    return number in ("d_tv", "d_owner", "d_owner_side", "wide", "plan", "c_crowd", "c_wayout")


def snow(frame):
    # Two sizes of grain. Limit the beam current to the same integrated
    # luminance on each field, independent of the random sample or seek order.
    rng = np.random.default_rng([SNOW_SEED, frame])
    grain = rng.random((ROWS//2, COLS//2), dtype=np.float32)
    grain = grain.repeat(2,0).repeat(2,1)
    fine = rng.random((ROWS//6,COLS//6), dtype=np.float32)
    grain = .72*grain + .28*fine.repeat(6,0).repeat(6,1)
    y, x = np.ogrid[-1:1:complex(ROWS), -1:1:complex(COLS)]
    corners = 1 - .19*(x*x + y*y)**2/3
    beam = .94 + .06*np.cos(np.pi*234*y)
    # Soft scatter into neighbouring grains on the inside of the glass.
    field = .86*grain**3 + .035
    field += sum(np.roll(field, n, axis=a) for n in (-3,3) for a in (0,1))*.045
    field *= corners*beam
    field *= .080 / field.mean()
    return field


def tune(shot, frame, link=None, *, variant=None):
    """One selector for the club and plates. Call after posing, before rendering."""
    if variant is not None and (shot != "22" or variant not in ("white", "black", "uv")):
        raise ValueError("Screen plates belong to shot 22")
    if "TV" not in bpy.data.collections:
        return
    live = connected(shot)
    if link:
        link.visible(live)
    if live:
        return
    face = next(o for o in bpy.data.collections["TV"].objects if o.name.startswith("Phosphor"))
    name = "Grey snow" if variant is None else "TV 22 " + variant
    screen = bpy.data.materials.get(name)
    if screen is None:
        screen = picture().active_material
        screen.name = name
        if variant:
            # Keep the same shader as snow, including glass, specular and
            # beam strength. Only replace the signal feeding the glass.
            sh = g.Shader(screen)
            glass = sh.tree.nodes["Principled BSDF"]
            if variant == "uv":
                raster = sh.node("UVMap", uv_map="Raster")
                signal = sh.node("VectorMath", operation="ADD")
                sh.set(signal.inputs[0], raster.outputs[0])
                sh.set(signal.inputs[1], (0, 0, 1))
                emit = sh.node("Emission")
                sh.set(emit.inputs[0], signal.outputs[0])
                sh.set(sh.tree.nodes["Material Output"].inputs[0], emit.outputs[0])
            else:
                colour = glass.inputs["Emission Color"]
                sh.tree.links.remove(colour.links[0])
                colour.default_value = (1, 1, 1, 1)
                if variant == "black":
                    glass.inputs["Emission Strength"].default_value = 0
    face.active_material = screen
    if variant:
        return
    texture = next(n for n in screen.node_tree.nodes if n.type == "TEX_IMAGE")
    # Cycles with persistent data reuses the previous buffer if we only
    # update pixels in place. Swap the source before recycling its storage.
    old = texture.image
    image = bpy.data.images.new(f"Detuned raster {frame}", COLS, ROWS, float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.ones((ROWS, COLS, 4), np.float32)
    pixels[:, :, :3] = snow(frame)[:, :, None]
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    texture.image = image
    screen.update_tag()
    if old and old.name.startswith("Detuned raster") and not old.users:
        bpy.data.images.remove(old)


def connector(name, metal, bakelite):
    root = k.empty(name, (0, 0, 0))
    for a, b, r, top, finish in (
        (-.002, .006, .024, .024, metal),
        (.006, .013, .018, .018, bakelite),
        (.013, .016, .018, .018, metal),
        (.016, .039, .016, .014, bakelite),
        (.039, .043, .014, .014, metal),
        (.043, .062, .011, .007, bakelite),
    ):
        g.roundel(name+" ferrule", (0, 0, (a+b)/2), r, b-a, finish, .001, top).parent = root
    for i in range(4):
        g.ring((0,0,.044+i*.004), .0105-i*.0008, .001, bakelite).parent = root
    return root


class Link:
    """Swivel socket on the rear casing. Only the free span follows the singer."""
    def __init__(self, probe, table, yaw=0):
        self.root = k.empty("Signal lead", table)
        self.root.rotation_euler.z = yaw
        self.probe = probe
        self.yaw = yaw
        self.screen = next(o for o in bpy.data.collections["TV"].objects if o.name.startswith("Phosphor"))
        self.blank = self.screen.active_material
        self.live = picture().active_material
        metal = g.finish("brass", 122, .29, .84)
        rubber = g.material("ink", rough=.31)
        self.plug = connector("Swivel", metal, rubber)
        self.jack = connector("Video input", metal, rubber)
        self.plug.parent = self.jack.parent = self.root
        cabinet = Matrix.Rotation(-.52,3,"Z")
        self.jack.location = cabinet @ V((-.173,-.138,.948))
        self.normal = cabinet @ V((0,-1,0))
        self.jack.rotation_euler = self.normal.to_track_quat("Z","Y").to_euler()
        self.cores = []
        for i, role in enumerate(("ink","walnut")):
            cotton = g.finish(role, 1620, .64, 0, (1,1,1), .1)
            cotton.node_tree.nodes["Bump"].inputs["Distance"].default_value = .00009
            core = g.cord("Twist", [(0,0,0)] * (SEGMENTS+1), .00356, cotton)
            core.parent = self.root
            self.cores.append(core)
        self.pose(0,0)

    def visible(self, on):
        self.screen.active_material = self.live if on else self.blank
        for obj in self.root.children_recursive:
            obj.hide_render = not on

    def pose(self, sing, turn):
        # Tuck the near elbow as the lens turns towards the owner.
        bpy.data.objects["probe.shoulder_l"].rotation_euler.y = -.14 - .13 * turn
        bpy.data.objects["probe.shoulder_r"].rotation_euler.y = .14
        body = self.probe.rotation_euler.to_matrix()
        lift = Matrix.Rotation(-self.yaw,3,"Z") @ body @ V((0,0,.06*sing))
        centre = V((-.89,.25,SEATED)) + lift
        # Fixed to the same patch of the rear hemisphere through the turn.
        outlet = Matrix.Rotation(-.16 * sing, 3, "X") @ V((-.131,.027,.149))
        normal = (Matrix.Rotation(-self.yaw, 3, "Z") @ body @ outlet).normalized()
        self.plug.location = centre + normal*.2
        self.plug.rotation_euler = normal.to_track_quat("Z","Y").to_euler()
        start = self.plug.location + normal*.061
        end = self.jack.location + self.normal*.061
        # The last four bends are on the table and fixed. Let the free span
        # take up the slack as the socket moves. Solve for one cord length.
        def drape(sag):
            mid = V((-.69, -.057, .733 + .10*turn - sag))
            direction = V((.064, .029, -.153 - .13*turn))
            points = [
                start, start + normal*.061, mid - direction, mid,
                mid + direction, (-.50, .148, .541 - .80*sag), (-.431, .208, .662),
                (-.4, .247, .743), (-.385, .255, .756), (-.317, .235, .756),
                (-.254, .216, .756), (-.279, .134, .756), (-.302, .075, .756),
                (-.325, .016, .756), (-.332, -.098, .756), (-.34, -.13, .782),
                (-.366, -.234, .866), end + self.normal*.116, end,
            ]
            curve = []
            for i in range(0, len(points)-1, 3):
                curve.extend(interpolate_bezier(*map(V, points[i:i+4]), 97)[:-1])
            curve.append(end)
            return curve

        lo, hi = -.15, .51
        for _ in range(15):
            sag = (lo+hi) / 2
            curve = drape(sag)
            if sum((b-a).length for a,b in zip(curve, curve[1:])) < LENGTH:
                lo = sag
            else:
                hi = sag

        # Work from the fixed socket. Equal arc-length spacing keeps both
        # strands round the bends without cutting through one another.
        curve.reverse()
        path = [end]
        span = 0
        for a,b in zip(curve, curve[1:]):
            length = (b-a).length
            while len(path) < SEGMENTS and LENGTH*len(path)/SEGMENTS <= span+length:
                path.append(a.lerp(b, (LENGTH*len(path)/SEGMENTS - span) / length))
            span += length
        path.append(start)
        assert len(path) == SEGMENTS+1 and abs(span - LENGTH) < .0002
        # Parallel transport the cotton pair to avoid a twist discontinuity
        # at the vertical section. One lay per 32 mm of flex.
        axis = V((1,0,0))
        distance = 0
        splines = [o.data.splines[0].points for o in self.cores]
        for i,p in enumerate(path):
            d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            axis = (axis-axis.dot(d)*d).normalized()
            if i:
                distance += (p-path[i-1]).length
            angle = tau*distance/.032
            offset = .00375*(axis*cos(angle)+d.cross(axis)*sin(angle))
            for spline, side in zip(splines, (-1,1)):
                spline[i].co = (*(p+side*offset),1)
