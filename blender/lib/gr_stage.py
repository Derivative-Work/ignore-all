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
        # The seven swags are dressed by hand between fixed heading points.
        drop, folds, skew = (
            (0.49, 7, 0.07),
            (0.55, 8, -0.06),
            (0.454, 6, 0.038),
            (0.514, 7, 0.025),
            (0.57, 9, -0.08),
            (0.468, 6, 0.089),
            (0.525, 8, -0.072),
        )[i]

        def swag(u, v):
            span = 2 * u - 1
            bias = span + skew * (1 - span**2)
            sag = (cosh(1.53) - cosh(1.53 * bias)) / (cosh(1.53) - 1)
            a = tau * (folds * v + 0.16 * sin(v * 8 + u * 2 + i))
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
        tassel(x, 3.098, 4.097, (0.052, -0.024, 0.071, -0.047, 0.078, -0.035, 0.043, -0.068)[i])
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
    patina = finish("ink", 505, 0.51, 0.55)
    patina.node_tree.nodes["Bump"].inputs["Strength"].default_value = 0.72
    rod((0, 3.012, 3.66), (0, 2.997, 3.66), 0.112, patina)
    # Coin relief. Compress the lathed casting into the face of the boss.
    casting = lathe(
        "Gilt coupe",
        (0, 2.994, 3.594),
        [
            (0, 0),
            (0.035, 0),
            (0.04, 0.003),
            (0.039, 0.006),
            (0.032, 0.008),
            (0.016, 0.011),
            (0.009, 0.016),
            (0.006, 0.025),
            (0.005, 0.052),
            (0.008, 0.06),
            (0.014, 0.064),
            (0.019, 0.066),
            (0.033, 0.071),
            (0.048, 0.079),
            (0.059, 0.09),
            (0.066, 0.103),
            (0.069, 0.114),
            (0.069, 0.119),
            (0.066, 0.122),
            (0, 0.122),
        ],
        brass,
        112,
    )
    casting.scale.y = 0.23
    lip = ring((0, 2.993, 3.713), 0.069, 0.0037, brass)
    lip.scale.y = 0.27
    for z, r in ((3.611, 0.009), (3.651, 0.008)):
        ring((0, 2.993, z), r, 0.002, brass).scale.y = 0.45
    for r in (0.113, 0.166, 0.19):
        ring((0, 3.001 if r < 0.12 else 3.025, 3.66), r, 0.009, brass).rotation_euler.x = pi / 2
    for i in range(24):
        pearl = ball(
            "Pearl",
            (0.14 * cos(i * pi / 12), 3.013, 3.66 + 0.14 * sin(i * pi / 12)),
            (0.012,) * 3,
            brass,
        )
        pearl.modifiers.new("Burnish", "SUBSURF").render_levels = 1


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
    globe = lathe(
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
        80,
    )
    polish = globe.modifiers.new("Blown globe", "SUBSURF")
    polish.levels = polish.render_levels = 1
    globe.modifiers.new("Blown wall", "SOLIDIFY").thickness = 0.0006
    for s in (-1, 1):
        rod((x + s * 0.003, y, 0.484), (x + s * 0.014, y, 0.534), 0.0008, dark)
    cord(
        "Tungsten",
        [(x + 0.014 * cos(pi * i / 112), y, 0.534 + 0.007 * sin(pi * i / 112)) for i in range(113)],
        0.00053,
        material("key", glow=58),
    )

    # Half a spun bowl. Tilt the open rim toward the acting area.
    def shell(u, v):
        a = 2 * pi * u
        angle = 0.0001 + 1.57 * v
        radius = 0.059 * sin(angle)
        depth = -0.055 * cos(angle)
        return (
            x + radius * cos(a),
            y - 0.006 + 0.954 * depth - 0.3 * radius * sin(a),
            0.497 + 0.3 * depth + 0.954 * radius * sin(a),
        )

    dish = surface("Spun reflector", brass, 104, 38, shell, True, 0.0014)
    # Weld the pole so a pinhole cannot catch a highlight.
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(dish.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts)[:104], dist=0.00002)
    bm.to_mesh(dish.data)
    bm.free()
    cord("Rolled edge", [shell(i / 144, 1) for i in range(144)], 0.0026, brass, True)
    for side in (-1, 1):
        # Two short feet riveted to the socket plate, hidden under the dish.
        rod((x + 0.026 * side, y + 0.009, 0.436), (x + 0.024 * side, y - 0.019, 0.446), 0.004, brass)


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
    box("Closed folio", (-2.68, 4.057, 0.502), (0.245, 0.196, 0.014), dark, 0.004)
    rod((-2.802, 3.966, 0.502), (-2.802, 4.148, 0.502), 0.007, dark)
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
    import gr_gaffer
    tape = gr_gaffer.cloth()
    for x in (-0.15, 0.34, 0.72):
        box(
            "Gaffer",
            (x, 3.33 + 0.102 * sin((x + 0.24) / 0.011 * 0.13), gr_gaffer.CENTRE),
            (0.043, 0.124, gr_gaffer.THICKNESS),
            tape,
            gr_gaffer.BEVEL,
        )
