"""Seekable motion layers for Mixamo guests and musicians.

Rig coordinates are metres, +X to the actor's left, -Y forward. The host
provides at(bone) and set(bone, displacement, parent_displacement).
"""
from math import sqrt
import numpy as np
from mathutils import Vector as V, Matrix

T = Matrix.Translation
I = Matrix.Identity(4)
Z = V((0, 0, 1))


def around(p, axis, angle):
    p = V(p)
    return T(p) @ Matrix.Rotation(angle, 4, axis) @ T(-p)


def unit(x):
    return max(0., min(1., x))


def smooth(x):
    x = unit(x)
    return x*x*(3-2*x)


def filtered(values, width, offset=0):
    """Gaussian anticipation (+offset) or delay (-offset), clamped at cuts."""
    radius = max(1, int(3*width))
    kernel = np.exp(-.5 * (np.arange(-radius, radius+1)/width)**2)
    a = np.convolve(np.pad(values, radius, mode="edge"), kernel/kernel.sum(), mode="valid")
    return a[np.clip(np.arange(len(a))+offset, 0, len(a)-1)]


def follow(values, lag, damping=.68):
    """Closed-form step response sampled as a short causal convolution.

    All the previous motion needed for a seek lives in the score. No
    simulation state survives the seek. Lag is in frames.
    """
    t = np.arange(1, int(10*lag)+2) / lag
    w = sqrt(1-damping*damping)
    response = 1-np.exp(-damping*t)*(np.cos(w*t)+damping/w*np.sin(w*t))
    kernel = np.diff(np.r_[0, response])
    return np.convolve(np.pad(values, (len(kernel)-1, 0), mode="edge"),
                       kernel/kernel.sum(), mode="valid")


def limb(a, b, c, start, goal, pole, twist=0):
    """Solve both segments in one plane. Extra roll is about the distal shaft."""
    axis = goal-start
    distance = max(.001, axis.length)
    axis.normalize()
    pole = (pole - axis*pole.dot(axis)).normalized()
    l1, l2 = (b-a).length, (c-b).length
    along = (l1*l1-l2*l2+distance*distance)/(2*distance)
    joint = start + along*axis + sqrt(max(0, l1*l1-along*along))*pole

    def match(x, y, u, v):
        return T(u) @ (y-x).rotation_difference(v-u).to_matrix().to_4x4() @ T(-x)

    first = match(a, b, start, joint)
    last = match(b, c, joint, goal)
    if twist:
        last = around(joint, goal-joint, twist) @ last
    return first, last


class Body:
    def prepare_body(self):
        self.lateral, self.forward = [self.rig.matrix_world.to_3x3() @ v
                                      for v in (V((1,0,0)), V((0,-1,0)))]
        self.lateral.normalize()
        self.forward.normalize()
        self.anchor = {}
        self.foot_motion = {}

    def rotate(self, bone, pitch, bank, turn):
        p = self.at(bone)
        return (around(p, Z, turn) @ around(p, -self.forward, bank)
                @ around(p, self.lateral, pitch))

    def torso(self, travel, hip_turn, hip_roll, pitch, bank, turn, inhale, look, tip, cock):
        """Counter-rotate the thorax. The waist yields before the upper back."""
        pelvis = T(travel) @ self.rotate("Hips", -.13*pitch, hip_roll, hip_turn)
        self.set("Hips", pelvis)
        self.pelvis = pelvis
        lower = pelvis @ self.rotate("Spine", .36*pitch, .43*bank-hip_roll*.7, -.36*hip_turn)
        self.set("Spine", lower, pelvis)
        mid = lower @ self.rotate("Spine1", .41*pitch, .38*bank, .43*turn-.38*hip_turn)
        self.set("Spine1", mid, lower)
        chest = mid @ self.rotate(
            "Spine2", .36*pitch-.022*inhale, .19*bank-.3*hip_roll, .57*turn-.26*hip_turn)
        self.set("Spine2", chest, mid)
        self.chest = chest
        neck = chest @ self.rotate("Neck", .43*tip, .32*cock, .38*look)
        self.set("Neck", neck, chest)
        self.nod = neck @ self.rotate("Head", .57*tip, .68*cock, .62*look)
        self.set("Head", self.nod, neck)

    def leg(self, side, shoe=I, pivot=None, knee_out=.2):
        """Keep the sole fixed in set space, or rotate about the ball of the foot."""
        thigh, shin, foot = [side+n for n in ("UpLeg", "Leg", "Foot")]
        a, b, c = [self.at(n) for n in (thigh, shin, foot)]
        sign = 1 if side=="Left" else -1
        top = self.pelvis @ a
        pole = self.forward + self.lateral*float(sign*knee_out)
        first, last = limb(a, b, c, top, shoe @ c, pole)
        self.set(thigh, first, self.pelvis)
        self.set(shin, last, first)
        self.set(foot, shoe, last)
        self.anchor[side] = self.origin[foot].inverted() @ (pivot if pivot is not None else c)
        self.foot_motion[side] = shoe

    def reach(self, side, grip, lift, protract, elbow_out, twist, pole):
        """Clavicle swings at the sternum. Ease into the last 35 mm of reach."""
        collar, arm, fore, hand = [side+n for n in ("Shoulder","Arm","ForeArm","Hand")]
        a, b, c = [self.at(n) for n in (arm, fore, hand)]
        sign = 1 if side=="Left" else -1
        clavicle = self.chest @ self.rotate(collar, 0, -sign*lift, -sign*protract)
        shoulder, goal = clavicle @ a, grip @ c
        line = goal-shoulder
        limit = (b-a).length + (c-b).length
        extra = max(0, line.length-limit+.035)
        extension = extra**2/.070 if extra < .035 else extra-.0175
        clavicle = T(line.normalized()*extension) @ clavicle
        self.set(collar, clavicle, self.chest)
        self.metrics[side+" extension"] = extension
        plane = pole + self.lateral*(sign*elbow_out)
        first, last = limb(a, b, c, clavicle @ a, goal, plane, twist)
        self.set(arm, first, clavicle)
        self.set(fore, last, first)
        self.set(hand, grip, last)

