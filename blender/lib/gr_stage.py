"""Stage cloth, fly hardware and deck."""

from math import cos, pi, sin, tau, exp, cosh
from mathutils import Vector
from gr_kit import (
    ball,
    pile,
    tassel,
    rope,
    glass,
    material,
    mesh,
    box,
    brass,
    carpet,
    cord,
    dark,
    finish,
    fringe,
    lathe,
    ring,
    rng,
    rod,
    roundel,
    screw,
    solid,
    surface,
    velvet,
    wood,
)


def drape(x, y, width, bottom, count, m):
    phase = rng.uniform(0, tau)

    def fold(u, v):
        a = tau * u * count
        t = 1 - v
        p = (
            a
            + 0.53 * sin(0.39 * a + phase)
            + 0.35 * cos(0.147 * a)
            + t * (1.19 * sin(0.19 * a + phase) + 0.32 * sin(7 * v + 0.34 * a))
        )
        d = 0.068 + 0.064 * t + 0.028 * cos(0.37 * a)
        pleat = sin(p) + 0.25 * sin(2 * p + 0.6) + 0.12 * sin(3 * p + phase) + v**7 * 0.33 * sin(4 * p)
        breakage = exp(-v * 27)
        # Cloth outside the riser continues to the house floor.
        hem = bottom + 0.111
        return (
            x + width * (u - 0.5) + 0.02 * sin(p) * v**5,
            y
            + d * pleat
            - 0.023 * breakage * (1 + 0.5 * sin(p))
            + 0.027 * exp(-v * 24) * sin(v * 107 + p),
            hem + (4.39 - hem) * v + 0.003 * breakage * sin(0.69 * a),
        )

    surface("Pinch pleats", m, count * 36, 92, fold, thickness=0.006)
    rod((x - width / 2, y, 4.435), (x + width / 2, y, 4.435), 0.024, brass)
    for i in range(count):
        p = fold((i + 0.5) / count, 1)
        ring((p[0], y, 4.43), 0.047, 0.007, brass).rotation_euler.y = pi / 2
        rod((p[0], y, 4.39), p, 0.009, brass)
    for height in (0.005, 0.018):
        line = [
            Vector(fold(i / (count * 24), height / (4.279 - bottom)))
            + Vector((0, -0.019 if height > 0.01 else -0.011, 0))
            for i in range(count * 24 + 1)
        ]
        if height > 0.01:
            fringe(line, 0.131)
        else:
            cord("Weighted seam", line, 0.009, m)


def wings():
    gilding = finish("brass", 42, 0.34, 0.68)
    stage_velvet = pile("oxblood", True)
    for s in (-1, 1):
        drape(4.89 * s, 3.64, 3.98, 0, 12, stage_velvet)
        # A continuous plinth and entablature carry three reeded shafts.
        for z, w, d, h, m in (
            (0.047, 0.495, 0.418, 0.094, gilding),
            (0.109, 0.461, 0.39, 0.03, brass),
            (0.143, 0.423, 0.354, 0.04, gilding),
            (3.721, 0.436, 0.368, 0.051, gilding),
            (3.775, 0.482, 0.402, 0.061, brass),
            (3.853, 0.51, 0.441, 0.098, gilding),
        ):
            box("Plinth" if z < 1 else "Abacus", (s * 3.072, 3.413, z), (w, d, h), m, 0.007)
        for j in range(3):
            x = s * (2.939 + j * 0.135)
            y = 3.397 - 0.025 * j
            roundel("Gilded shaft", (x, y, 2.027), 0.063, 3.823, gilding, 0.005)
            for k in range(16):
                a = tau * k / 16
                roundel(
                    "Reed", (x + 0.063 * cos(a), y + 0.063 * sin(a), 1.956), 0.008, 3.291, brass, 0.004
                )
            for z, d in ((0.159, 1), (3.7, -1)):
                lathe(
                    "Attic base" if d > 0 else "Capital",
                    (x, y, z),
                    [
                        (r, d * h)
                        for r, h in [
                            (0.08, 0),
                            (0.08, 0.018),
                            (0.066, 0.033),
                            (0.065, 0.055),
                            (0.08, 0.078),
                            (0.078, 0.09),
                            (0.062, 0.114),
                            (0.065, 0.162),
                        ]
                    ],
                    brass,
                )
                for h, r in ((0.024, 0.074), (0.087, 0.072), (0.14, 0.066)):
                    ring((x, y, z + d * h), r, 0.011, gilding)


def valance():
    cloth = pile("oxblood", True)
    box("Pelmet", (0, 3.464, 4.301), (6.68, 0.105, 0.363), cloth, 0.018)
    for i in range(7):
        x = (i - 3) * 0.935
        drop = 0.505 + 0.044 * cos(i * 2)

        def swag(u, v):
            span = 2 * u - 1
            sag = (cosh(1.53) - cosh(1.53 * span)) / (cosh(1.53) - 1)
            a = tau * ((6 + i % 3) * v + 0.16 * sin(v * 8 + u * 2 + i))
            gather = 0.19 + 0.81 * sag**0.62
            roll = 0.039 * (sin(a) + 0.25 * sin(2 * a - 0.91)) * gather
            return (
                x + 0.467 * span,
                3.353 - 0.108 * sag * (1 - 0.45 * v) + roll,
                4.289 + 0.154 * v - (0.074 + drop * (1 - v) ** 1.16) * sag + 0.014 * gather * cos(a),
            )

        surface("Swag", cloth, 112, 120, swag, thickness=0.004)
        path = [Vector(swag(j / 95, 0)) + Vector((0, -0.019, 0)) for j in range(96)]
        fringe(path, 0.087)
        rope("Festoon", [(p.x, p.y - 0.042, p.z + 0.048) for p in path], 0.013)
    for i in range(8):
        x = (i - 3.5) * 0.935

        def jabot(u, v):
            return (
                x + (0.125 - 0.049 * v) * (2 * u - 1),
                3.177 + 0.027 * cos(6 * pi * u) - 0.027 * v,
                3.848 + 0.592 * v + 0.19 * abs(2 * u - 1) * (1 - v),
            )

        surface("Jabot", cloth, 54, 24, jabot, thickness=0.004)
        cord("Braid", [jabot(j / 64, 0) for j in range(65)], 0.007, brass)
        rope("Tie", [(x - 0.134, 3.174, 4.133), (x, 3.102, 4.092), (x + 0.134, 3.174, 4.134)], 0.016)
        tassel(x, 3.098, 4.097)
    for j in range(-10, 11):
        a = j * 0.123
        length = 0.75 - 0.031 * abs(j) - 0.13 * (j % 2)
        ray = solid(
            "Ray",
            (0, 3.09, 3.66),
            [
                (-0.009, 0.112),
                (0.009, 0.112),
                (0.026, length * 0.85),
                (0, length),
                (-0.026, length * 0.85),
            ],
            0.039,
            brass,
            0.005,
        )
        ray.rotation_euler = (pi / 2, a, 0)
        ridge = mesh(
            "Chased ridge",
            (0, 3.069, 3.66),
            brass,
            [
                (-0.007, 0.119, 0),
                (0.007, 0.119, 0),
                (0.023, length * 0.85, 0),
                (0, length, 0),
                (-0.023, length * 0.85, 0),
                (0, length * 0.769, 0.019),
            ],
            [(i, (i + 1) % 5, 5) for i in range(5)],
        )
        ridge.rotation_euler = ray.rotation_euler
    ball("Boss", (0, 3.053, 3.66), (0.184, 0.053, 0.184), brass)
    patina = finish("walnut", 89, 0.4, 0.66)
    rod((0, 3.012, 3.66), (0, 2.999, 3.66), 0.112, patina)
    # A stemmed glass in low relief.
    for side in (-1, 1):
        cord(
            "Embossed coupe",
            [
                (0, 2.992, 3.663),
                (0.033 * side, 2.992, 3.677),
                (0.059 * side, 2.992, 3.716),
                (0, 2.992, 3.716),
            ],
            0.0052,
            brass,
        )
    rod((0, 2.992, 3.666), (0, 2.992, 3.603), 0.005, brass)
    rod((-0.034, 2.992, 3.603), (0.034, 2.992, 3.603), 0.005, brass)
    for r in (0.113, 0.166, 0.19):
        ring((0, 3.001 if r < 0.12 else 3.025, 3.66), r, 0.009, brass).rotation_euler.x = pi / 2
    for i in range(24):
        ball(
            "Pearl",
            (0.14 * cos(i * pi / 12), 3.013, 3.66 + 0.14 * sin(i * pi / 12)),
            (0.012,) * 3,
            brass,
        )


def footlight(x, y):
    # Hood backs face the stalls. The mouth and the filament open upstage.
    box("Angle iron", (x, y + 0.027, 0.413), (0.054, 0.069, 0.033), dark, 0.005)
    box("Socket plate", (x, y + 0.011, 0.431), (0.089, 0.07, 0.011), brass, 0.004)
    for s in (-1, 1):
        screw((x + s * 0.034, y - 0.005, 0.437), brass)
    lathe(
        "Porcelain socket",
        (x, y, 0.434),
        [(0.023, 0), (0.023, 0.011), (0.017, 0.014), (0.016, 0.032), (0.019, 0.034), (0.019, 0.041)],
        material("ivory", rough=0.25),
    )
    for j in range(3):
        ring((x, y, 0.476 + j * 0.004), 0.013, 0.0021, brass)
    bulb = glass.copy()
    bs = bulb.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Strength"].default_value = 0.372
    bs.inputs["Emission Color"].default_value = (1, 0.62, 0.237, 1)
    lathe(
        "Pear bulb",
        (x, y, 0.483),
        [
            (0.012, 0),
            (0.013, 0.012),
            (0.017, 0.02),
            (0.026, 0.031),
            (0.029, 0.042),
            (0.028, 0.051),
            (0.022, 0.062),
            (0.013, 0.069),
            (0, 0.072),
        ],
        bulb,
    ).modifiers.new("Blown wall", "SOLIDIFY").thickness = 0.0006
    for s in (-1, 1):
        rod((x + s * 0.003, y, 0.484), (x + s * 0.014, y, 0.534), 0.0008, dark)
    cord(
        "Tungsten",
        [
            (
                x + 0.014 * cos(j * pi / 40),
                y + 0.001 * sin(j * pi * 0.71),
                0.534 + 0.007 * sin(pi * j / 40),
            )
            for j in range(41)
        ],
        0.00091,
        material("key", glow=42),
    )

    def hood(u, v):
        a = (u - 0.5) * pi * 1.089
        radius = 0.052 - 0.013 * v**4
        return (
            x + radius * sin(a),
            y + 0.013 - 0.073 * cos(a) * (0.78 + 0.22 * sin(pi * v)),
            0.441 + 0.103 * v - 0.011 * abs(2 * u - 1) ** 4,
        )

    surface("Spun reflector", brass, 52, 21, hood, thickness=0.0028)
    for v in (0, 0.88, 1):
        cord("Rolled bead", [hood(j / 64, v) for j in range(65)], 0.0026, brass)
    for u in (0.31, 0.41, 0.5, 0.59, 0.69):
        cord("Stamped flute", [hood(u, 0.116 + 0.696 * i / 34) for i in range(35)], 0.00148, brass)
    for u in (0, 1):
        cord("Leaf return", [hood(u, i / 24) for i in range(25)], 0.0021, brass)
        a, b, z = hood(u, 0.25)
        rod((x + 0.017 * (2 * u - 1), y, 0.453), (a, b, z), 0.005, brass)
        ball("Pivot", (a, b, z), (0.007,) * 3, brass)


def deck():
    def front(x):
        return 2.48 + 0.52 * (x / 2.85) ** 2

    edge = [(x, front(x)) for x in [2.85 * i / 60 for i in range(-60, 61)]] + [
        (2.85, 5.8),
        (-2.85, 5.8),
    ]
    solid("Apron", (0, 0, 0.208), edge, 0.416, velvet, 0.013)
    # Extrude one bullnose section around the entire curve.
    section = [
        (0.014, 0.367),
        (-0.014, 0.367),
        (-0.022, 0.373),
        (-0.023, 0.379),
        (-0.021, 0.387),
        (-0.012, 0.391),
        (-0.012, 0.409),
        (-0.027, 0.414),
        (-0.034, 0.424),
        (-0.034, 0.434),
        (-0.026, 0.445),
        (-0.018, 0.45),
        (0.016, 0.45),
        (0.019, 0.446),
        (0.019, 0.418),
        (0.014, 0.367),
    ]

    def bullnose(u, v):
        x = 5.7 * (u - 0.5)
        d, h = section[round(v * (len(section) - 1))]
        return x, front(x) + d, h

    surface("Bullnose", brass, 180, len(section) - 1, bullnose)
    cord("Apron rail", [(x, y, 0.059) for x, y in edge[:-2]], 0.016, brass)
    oak = finish("walnut", 8, 0.29, 0, (17, 0.68, 4))
    for i in range(38):
        x = -2.775 + i * 0.15
        begin = front(x)
        seam = begin + rng.uniform(1.2, 2.25)
        for a, b in ((begin, seam), (seam, 5.8)):
            path = [(d, front(x + d) + 0.019 if a == begin else a + 0.001) for d in (-0.074, 0.074)] + [
                (0.074, b - 0.001),
                (-0.074, b - 0.001),
            ]
            solid("Board", (x, 0, 0.433), path, 0.034, oak, 0.0015)
            for y in (a + 0.028, b - 0.028):
                for dx in (-0.043, 0.043):
                    screw((x + dx, y, 0.45), dark)
    box("Riser", (0, 4.92, 0.535), (5.52, 1.45, 0.17), wood, 0.02)
    box("Runner", (0, 4.92, 0.62), (5.52, 1.45, 0.02), carpet, 0.007)
    box("Lip", (0, 4.188, 0.603), (5.5, 0.03, 0.031), brass, 0.009)
    for i in range(-12, 13):
        x = i * 0.22
        footlight(x, front(x) - 0.047)
    worn = finish("walnut", 78, 0.64)
    for i in range(185):
        x, y = rng.uniform(-2.64, 2.64), rng.uniform(3.05, 4.23)
        size = rng.uniform(0.012, 0.087)
        cord(
            "Heel scuff",
            [
                (x + t * size, y + 0.009 * t + 0.007 * sin(3 * t + i), 0.4501)
                for t in (0, 0.33, 0.66, 1)
            ],
            rng.uniform(0.00018, 0.00068),
            worn,
        )
    for x in (-0.78, 1.47):
        for a in (-1, 1):
            cord(
                "Chalk spike",
                [(x, 0.0 + 3.697, 0.4506), (x + 0.043 * a, 3.657, 0.4506)],
                0.0016,
                material("cream"),
            )
    cord(
        "Spare cable",
        [
            (2.45 + 0.192 * cos(i * 0.18), 3.965 + 0.172 * sin(i * 0.18), 0.457 + 0.00029 * i)
            for i in range(181)
        ],
        0.005,
        dark,
    )
    # Folded beside the riser in the prompt wing.
    for side in (-1, 1):
        rod((-2.68 + 0.063 * side, 3.62, 0.466), (-2.68, 4.136, 0.466), 0.009, dark)
        rod((-2.68, 4.136, 0.479), (-2.68 + 0.146 * side, 3.923, 0.481), 0.006, dark)
    rod((-2.68, 3.576, 0.466), (-2.68, 4.142, 0.479), 0.012, dark)
    box("Music lip", (-2.68, 3.93, 0.49), (0.313, 0.019, 0.046), dark, 0.004)
    for i in range(3):
        box(
            "Blank score",
            (-2.68 + i * 0.003, 4.057, 0.494 + i * 0.002),
            (0.242, 0.195, 0.0018),
            material("cream"),
            0.0004,
            i * 0.02,
        )
    for s in (-1, 1):
        box("Frame", (-1.53 + s * 0.41, 3.43, 0.452), (0.019, 0.84, 0.004), brass, 0.001)
        box("Frame", (-1.53, 3.43 + s * 0.41, 0.452), (0.84, 0.019, 0.004), brass, 0.001)
        box("Hinge", (-1.53 + s * 0.274, 3.84, 0.455), (0.106, 0.067, 0.008), brass, 0.003)
        rod((-1.59 + s * 0.274, 3.84, 0.463), (-1.47 + s * 0.274, 3.84, 0.463), 0.007, brass)
        for dx in (-0.035, 0.035):
            for dy in (-0.021, 0.021):
                screw((-1.53 + s * 0.274 + dx, 3.84 + dy, 0.46), brass)
    box("Recess", (-1.53, 3.092, 0.451), (0.103, 0.102, 0.003), dark, 0.001)
    rod((-1.549, 3.133, 0.459), (-1.511, 3.133, 0.459), 0.009, brass)
    ring((-1.53, 3.092, 0.457), 0.041, 0.005, brass)
    for x in (-0.15, 0.34, 0.72):
        box(
            "Gaffer",
            (x, 3.33 + 0.102 * sin((x + 0.24) / 0.011 * 0.13), 0.459),
            (0.043, 0.124, 0.003),
            dark,
            0.001,
        )
