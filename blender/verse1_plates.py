"""Locked verse 1 plates. Run through scripts/codex_gpu.sh render <name> with
blender/verse1_plates.py shot=8,12 mode=all out=assets/gen/blender/m4/plates
Other modes: proof, check, fit (check and proof), keys, motion, marks.
Frame numbers are local, starting at 1. fit includes a shoe detail on 12.
"""

import sys, os, traceback, time, json
from pathlib import Path
from math import sin, pi

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent / p) for p in ("lib", "ep", ".")]
import bpy
from mathutils import Vector as V, Matrix
import verse1 as v
import club_plates as cp
from club_plates import k, g, Z, T, Presenter, SIDES
from gr_motion import around
from gr_presenter import SOLE_LIFT
import gr_court
from verse1 import NAILS, FREE, CREAK, OPEN, ease

# Local frames from the edit map.
MAP = json.loads((k.ROOT / "timing/map.json").read_text())
SHOTS = {s["id"]: s for s in MAP["shots"]}


def cues(shot, line):
    return [
        w["frame"] - SHOTS[shot]["start_frame"] + 1
        for w in next(r for r in MAP["lines"] if r["key"] == "Verse 1|" + str(line))["words"]
    ]


IN, YEAR, PEOPLE, LITTLE, TRICK = [cues("8", 0)[i] for i in (0, 2, 6, 7, 8)]
NEVER = cues("12", 4)[-4]
LIFT, OVER, PLANT, FOLLOW, CLEAR, LAND = 53, 70, 84, 85, 99, 112
# In this wider view the small stencil crosses itself on the return swing.
# Keep the entire rise through 70, but absorb more of the rebound in the hinges.
REBOUND_FRAMES = 2.2
KEYS = {
    "8": [1, IN, YEAR, PEOPLE, LITTLE, TRICK, 108, v.LENGTH["8"]],
    "12": [
        1,
        NAILS,
        NEVER,
        FREE,
        CREAK,
        LIFT + 5,
        63,
        OVER,
        OPEN,
        PLANT,
        FOLLOW + 4,
        93,
        CLEAR,
        104,
        LAND,
        v.LENGTH["12"],
    ],
}
DECK = 0.45
WALK = 0.23
ROOTS = {"8": (-0.141, 3.535, DECK, 0.06), "12": (-1.758, 3.609, DECK, WALK)}
# The toes stay behind the free edge and the heels land downstage of the frame.
START = {"Right": (-1.835, 3.584), "Left": (-1.642, 3.617)}
END = {"Right": (-1.711, 2.944), "Left": (-1.458, 2.942)}


def swing(f, a, b, c):
    # Lift the toe before advancing it over the wood. Delay the heel drop.
    return ease(f, b - 7, b + 7), ease(f, a, b - 3) - ease(f, b + 4, c)


class Double(Presenter):
    def show(self, visible, insert=False, shadow=False):
        super().show(visible, insert, shadow)
        for obj in self.parts:
            if obj.type == "CURVE":
                obj.hide_render = not (visible or shadow)
                obj.visible_camera = obj.visible_glossy = not shadow


class Verse(cp.Take):
    def __init__(self, s, opts):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        g.current = None
        g.rng.seed(g.seed)
        v.OBJ = bpy.data.objects
        v.suit = v.trace = None
        self.s = self.angle = s
        self.fit_take = s == "12" and opts.get("shadow") == "take"
        self.scene = bpy.context.scene
        self.start = SHOTS[s]["start_frame"]
        self.length = SHOTS[s]["frames"]
        assert self.length == v.LENGTH[s]
        self.keys = KEYS[s]
        self.scene.frame_end = self.length
        cp.prepare(self.scene, opts["device"])
        self.scene.world.color = (0.29, 0.237, 0.243)
        cy = self.scene.cycles
        cy.adaptive_threshold = 0.048
        cy.max_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 12, 10, 12
        cy.diffuse_bounces, cy.glossy_bounces, cy.sample_clamp_indirect = 2, 5, 3
        v.stage(s)
        self.key = v.OBJ["Single special"]
        if s == "8":
            self.camera = v.camera(s, 1)
            # Leave a narrow gutter for the inpaint around the microphone.
            v.OBJ["Mic"].location += V((-0.074, -0.04, 0))
            # On the appended deck only, sweep the cable round the foot of
            # the stand, then tape it down across the front of the stage.
            lead = next(
                o for o in bpy.data.collections["Mic"].objects if o.name.startswith("Braided lead")
            )
            for spline in lead.data.splines:
                for knot in spline.points:
                    if knot.co.z < 0.01:
                        knot.co.y -= 0.244
                        knot.co.x += 0.099 * (1 - ease(knot.co.x, 0.08, 0.36))
            for tape in bpy.data.collections["Deck"].objects:
                if tape.name.startswith("Gaffer"):
                    tape.location += V((-0.074, -0.284, 0))
            self.key.data.energy = 1130
            cp.club.light(
                (0.18, 2.65, 2.013), "ivory", 23, 0.69, (-0.123, 3.422, 1.985)
            ).visible_glossy = False
        else:
            with bpy.data.libraries.load(str(g.library)) as (_, data):
                data.collections = ["Wings"]
            g.place("Wings", (0, 0, 0))
            cp.club.black = g.dark
            cp.club.parquet()
            g.box("Rear wall", (0, 6, 2.25), (14, 0.12, 4.5), g.dark)
            self.camera = k.camera(
                "Locked 12", (-4.90, -1.42, 2.65), (-1.616, 3.265, 1.27), 54, 7.1
            )
            # Open the same special to include her face throughout the crossing.
            self.key.location = (-2.96, 0.72, 4.26)
            self.key.rotation_euler = (
                (V((-1.62, 3.25, 1.17)) - self.key.location).to_track_quat("-Z", "Y").to_euler()
            )
            self.key.data.energy = 3910
            self.key.data.spot_size = 0.81
            self.key.data.shadow_soft_size = 0.41
            cp.club.light(
                (-0.73, 1.48, 2.08), "ivory", 61, 1.25, (-1.64, 3.3, 1.9)
            ).visible_glossy = False
        bpy.context.view_layer.update()
        cam = self.camera
        aim = cam.location - cam.matrix_world.to_3x3() @ Z * cam.data.dof.focus_distance
        cp.CAMERAS[s] = (list(cam.location), list(aim))
        self.cameras = {s: cam}
        self.rig = None
        self.insert = False
        self.marks = {}
        *mark, yaw = ROOTS[s]
        self.actor = Double(mark, yaw)
        self.shoes = gr_court.dress(self.actor)

    def sing(self, f):
        a = self.actor
        turn = ease(f, LITTLE - 5, TRICK + 6)
        glance = ease(f, LITTLE - 7, TRICK + 1)
        dip = ease(f, LITTLE, TRICK + 9)
        breath = 0.5 + 0.46 * sin(0.107 * f)
        travel = V(
            (-0.012 + 0.006 * turn + 0.005 * sin(f * 0.068), -0.025 * turn, -0.009 - 0.004 * dip)
        )
        a.torso(
            travel,
            0.092 * turn,
            0.01,
            0.03 + 0.062 * dip,
            -0.02 * turn,
            0.49 * turn,
            breath,
            -0.052 + 0.791 * glance,
            -0.016 + 0.435 * dip,
            0.038,
        )
        for side, sign in zip(SIDES, (-1, 1)):
            foot = a.at(side + "Foot")
            self.shoes[side].matrix_world = T((foot.x, foot.y, DECK + 0.00022)) @ Matrix.Rotation(
                ROOTS["8"][3], 4, "Z"
            )
            a.leg(side, T(Z * SOLE_LIFT))
            open_up = ease(f, YEAR, PEOPLE) * (1 - ease(f, LITTLE, TRICK + 22))
            goal = a.mark + travel + sign * a.lateral * 0.221 + 0.119 * a.forward + 0.92 * Z
            if sign > 0:
                goal += open_up * (0.164 * a.forward + 0.238 * Z - 0.067 * a.lateral) + turn * (
                    0.041 * Z + 0.035 * a.forward - 0.014 * a.lateral
                )
            else:
                goal += (
                    turn * (0.056 * a.forward + 0.043 * Z + 0.076 * a.lateral) + 0.043 * a.lateral
                )
            a.pose_hand(
                side,
                goal,
                0.51 * a.forward + (0.99 * open_up * (sign > 0) - 0.89) * Z,
                a.forward + 0.48 * Z - 0.39 * sign * a.lateral,
                0.195,
                0.07,
            )

    def cross(self, f):
        a = self.actor
        hatch = v.OBJ["Hatch"]
        pivot = hatch.location
        door = around(pivot, V((1, 0, 0)), hatch.rotation_euler.x)
        step = (
            0.10 * ease(f, LIFT, OVER)
            + 0.80 * ease(f, OVER - 2, CLEAR + 1)
            + 0.1 * ease(f, CLEAR, LAND)
        )
        weight = (
            ease(f, FREE, OVER - 3) - 2 * ease(f, OVER - 2, FOLLOW + 6) + ease(f, CLEAR, LAND + 4)
        )
        down = ease(f, FREE, LIFT) - ease(f, LAND - 8, LAND + 4)
        travel = V(
            (
                0.174 * step - 0.063 * weight,
                -0.65 * step,
                -0.012 - 0.009 * down - 0.087 * sin(pi * step) ** 3,
            )
        )
        see = ease(f, NAILS, CREAK) - ease(f, CLEAR, LAND)
        a.torso(
            travel,
            0.054 * weight,
            -0.028 * weight,
            0.038 + 0.072 * see,
            0.042 * weight,
            -0.15 - 0.121 * weight,
            0.5 + 0.46 * sin(0.11 * f),
            -0.63 + 0.22 * see,
            0.03 + 0.39 * see,
            0.03,
        )
        self.soles = {}
        for side, sign in zip(SIDES, (-1, 1)):
            lead = side == "Left"
            t, h = swing(f, *((LIFT, OVER, PLANT) if lead else (FOLLOW, CLEAR, LAND)))
            start = V((*START[side], DECK))
            end = V((*END[side], DECK))
            base = (door @ start).lerp(end, t) + Z * (0.00022 + h * (0.493 if lead else 0.401))
            if not lead:
                base.x -= 0.063 * h
            foot = a.at(side + "Foot")
            origin = V((foot.x, foot.y, DECK))
            incline = (1 - t) * hatch.rotation_euler.x
            rotation = Matrix.Rotation(incline, 4, "X") @ Matrix.Rotation(WALK, 4, "Z")
            pitch = (0.52 * (1 - ease(f, OVER - 7, OVER)) - 0.048 if lead else 1.18) * h
            if self.fit_take and not lead:
                # The take turns the supporting toe towards camera. Keep the
                # heel on the hatch as it rocks, then unwind at lift-off.
                plant = 1 - ease(f, FOLLOW, FOLLOW+6)
                base += Matrix.Rotation(incline, 3, "X") @ V((.026,.041,0)) * plant
                rotation = rotation @ Matrix.Rotation(-.848 * plant, 4, "Z")
            self.shoes[side].matrix_world = (
                T(base) @ rotation @ around(0.099 * Z, V((1, 0, 0)), pitch)
            )
            self.soles[side] = self.shoes[side].matrix_world.translation
            motion = self.shoes[side].matrix_world @ Matrix.Rotation(-WALK, 4, "Z") @ T(-origin)
            a.leg(side, motion @ T(Z * SOLE_LIFT), knee_out=0.18)
            palm = (
                a.mark
                + travel
                + sign * a.lateral * (0.258 + 0.166 * down)
                + a.forward * (0.12 - 0.083 * weight * sign)
                + Z * (0.934 + 0.097 * down)
            )
            if lead:
                palm += Z * 0.125 * ease(f, LIFT, OVER - 4) * (1 - ease(f, OVER, PLANT))
            a.pose_hand(
                side,
                palm,
                0.44 * a.forward - 0.85 * Z + sign * a.lateral * 0.83 * down,
                a.forward + 0.36 * Z,
                0.21,
                0.075,
            )

    def pose(self, f):
        self.scene.frame_set(f)
        self.actor.show(True)
        if self.s == "8":
            v.pose("8", f)
            self.sing(f)
        else:
            v.hammer("12", f, rebound_frames=REBOUND_FRAMES)
            self.cross(f)
        bpy.context.view_layer.update()

    def record(self, f):
        super().record(f)
        if self.s == "12":
            for side, pt in self.soles.items():
                name = side.lower() + "_foot"
                self.marks[f]["pixels"][name] = self.pixel(pt)
                self.marks[f]["metres"][name] = list(pt)

    def save(self, out):
        super().save(out)
        if self.s == "12":
            path = out / "marks.json"
            data = json.loads(path.read_text())
            data["projection"] = (
                "Signed perspective. Ignore behind_camera entries for placement. "
                "Feet mark the sole under each ankle, including while airborne."
            )
            path.write_text(json.dumps(data, indent=2) + "\n")


def run(s, opts):
    mode = opts.get("mode", "all")
    if mode == "m6":
        if s == "12" and opts.get("shadow") == "take":
            from functools import partial
            import gr_crossing
            take = Verse(s, opts)
            return cp.m6_motion(take, opts, render=partial(gr_crossing.render, take))
        return cp.m6_motion(Verse(s, opts), opts)
    start = time.monotonic()
    out = Path(opts["out"]).resolve() / s
    out.mkdir(parents=True, exist_ok=True)
    take = Verse(s, opts)
    picks = take.keys if "picks" not in opts else list(map(int, opts["picks"].split(",")))
    if mode in ("check", "fit"):
        from gr_verse_checks import check

        check(take, out, picks if "picks" in opts else range(1, take.length + 1))
    if mode in ("proof", "fit", "keys", "all", "marks"):
        for f in picks:
            take.pose(f)
            take.record(f)
            stem = f"{s}_{f:03}"
            stand = out / (stem + "_standin.png")
            if mode in ("proof", "fit"):
                take.render(stand, int(opts.get("width", 864)), int(opts.get("spp", 12)), True)
            elif mode != "marks":
                take.render(out / (stem + ".png"), 1920, 128)
                take.render(stand, 1920, 128, True)
                if s == "12":
                    take.render(out / "shadows" / (stem + ".png"), 1920, 128, shadow=True)
        take.save(out)
        if mode == "fit" and s == "12":
            # A separate fit study of the new shoes on the boards.
            take.pose(LAND)
            k.camera("Patents", (-2.344, 2.49, 0.66), (-1.575, 2.878, 0.539), 59, 14)
            take.render(out / "shoes.png", 1920, 128, True)
    if mode in ("motion", "all"):
        first, last = map(int, opts.get("frames", f"1:{take.length}").split(":"))
        for f in range(first, last + 1):
            path = out / "motion" / f"{s}_{f:03}.png"
            if not path.exists():
                take.pose(f)
                take.render(path, 960, 32)
    print("Finished", s, round(time.monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    try:
        args = dict(arg.split("=", 1) for arg in sys.argv[sys.argv.index("--") + 1 :])
        for shot in args["shot"].split(","):
            run(shot, args)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
