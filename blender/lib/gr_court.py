"""Patent court shoes fitted to the figure library's 07 ankle marks, in metres."""

from math import sin, cos, tau, pi, exp
import bpy
from mathutils import Vector as V
import gr_kit as g
import sr_kit as k
from gr_presenter import finish, SIDES
from gr_motion import smooth


def dress(actor):
    stock = next(o for o in actor.parts if "shoes03" in o.name)
    stock.hide_render = True
    actor.parts.remove(stock)
    for trouser in (o for o in actor.parts if o.name.startswith("Double pleat")):
        # Take in the wide stage trousers at the ankle to show the topline.
        side = "Right" if trouser.data.vertices[0].co.x < 0 else "Left"
        foot = trouser.vertex_groups.new(name="mixamorig:" + side + "Foot")
        ankle = actor.rig.matrix_world.inverted() @ actor.at(side + "Foot")
        for v in trouser.data.vertices:
            p = v.co
            t = (p.z - 0.071) / 0.778
            centre = V(((1 if p.x > 0 else -1) * (0.167 - 0.106 * t), -0.023, p.z))
            v.co = centre + (p - centre) * (0.745 + 0.255 * smooth((t - 0.18) / 0.64))
            v.co.z += 0.012 * (1 - smooth(t / 0.32))
            if t < 0.32:
                # The break follows the moving ankle. Blend back to the shin
                # above the shoe so the fabric does not sweep through the vamp.
                w = 1 - smooth((t - 0.066) / 0.254)
                v.co.x += (ankle.x - centre.x) * w
                v.co.y += (ankle.y - centre.y) * w
                v.co.z += 0.011 * w
                trouser.vertex_groups["mixamorig:" + side + "Leg"].add([v.index], 1 - w, "REPLACE")
                foot.add([v.index], w, "REPLACE")
    patent = finish("Patent kid", (0.006, 0.004, 0.007), 0.214, coat=0.56)
    sole = finish("Leather outsole", (0.021, 0.012, 0.011), 0.47)
    trim = finish("Bound edge", (0.013, 0.008, 0.012), 0.28, coat=0.16)
    lining = finish("Stocking", (0.52, 0.239, 0.146), 0.58, silk=0.1)
    roots = {}
    for side, sign in zip(SIDES, (-1, 1)):
        before = set(bpy.context.scene.objects)
        roots[side] = root = k.empty(side + " last")

        def bed(u):
            a = tau * u
            t = 0.5 + 0.5 * cos(a)
            # Asymmetric almond toe, narrow waist and a curved shank.
            w = (
                0.0484
                + 0.003 * cos(a)
                - 0.014 * exp(-(((t - 0.42) / 0.19) ** 2))
                + 0.009 * exp(-(((t - 0.11) / 0.13) ** 2))
            )
            x = w * sin(a) - 0.01 * sign * t**4
            return V(
                (
                    x,
                    0.057 - 0.24 * t,
                    0.049 * (1 - smooth((t - 0.235) / 0.458)) + 0.006 * smooth((t - 0.865) / 0.135),
                )
            )

        def edge(u):
            a = tau * u
            t = 0.5 + 0.5 * cos(a)
            return V(
                (
                    0.036 * sin(a) - 0.004 * sign * t,
                    0.049 - 0.157 * t,
                    0.104 - 0.061 * t - 0.014 * sin(a) ** 2 + 0.012 * t**6,
                )
            )

        def bottom(u, v):
            x, y, z = bed(u)
            return (x * 1.011, y, z + 0.006 * v)

        def leather(u, v):
            p = bed(u)
            q = edge(u)
            t = 1 - cos(0.5 * pi * v)
            r = p.lerp(q, t)
            r.x += 0.0032 * sin(tau * u) * sin(pi * v)
            r.z = p.z + 0.005 + (q.z - p.z - 0.005) * sin(pi * 0.5 * v)
            return r

        def instep(u, v):
            a = tau * u
            q = edge(u)
            ankle = V((0.026 * sin(a), 0.004 - 0.029 * cos(a), 0.148))
            p = q.lerp(ankle, smooth(v * 1.15))
            p.z = q.z + v * (ankle.z - q.z)
            return p

        def heel(u, v):
            t = tau * u
            w = 0.009 + 0.018 * v**4
            return (w * sin(t), 0.025 - 0.009 * v - 0.89 * w * cos(t), 0.052 * v)

        g.surface("Court upper", patent, 96, 20, leather, True, 0.0012)
        g.surface("Court welt", sole, 96, 2, bottom, True)

        # Fan the curved sole across the last in transverse strips.
        def underside(u, v):
            p = bed(0.5 * u)
            q = bed(1 - 0.5 * u)
            r = p.lerp(q, v)
            r.z += 0.00025 * sin(pi * v)
            return r

        g.surface("Court sole", sole, 64, 10, underside)
        g.surface("Court heel", patent, 64, 18, lambda u, v: heel(u, 0.08 + 0.92 * v), True)
        g.surface("Heel lift", sole, 64, 4, lambda u, v: heel(u, 0.08 * v), True)
        g.surface(
            "Heel seat", sole, 64, 2, lambda u, v: V(heel(u, 0)).lerp(V((0, 0.025, 0)), v), True
        )
        g.surface("Instep", lining, 96, 22, instep, True)
        g.cord("Piped topline", [edge(i / 96) for i in range(96)], 0.0014, trim, True)
        g.cord("Backstay", [leather(0.5, i / 24) for i in range(25)], 0.0011, trim)
        for o in set(bpy.context.scene.objects) - before - {root}:
            o.parent = root
            # Presenter.show controls meshes. Curves must also vanish from the blank.
            actor.parts.add(o)
    return roots
