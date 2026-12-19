"""Faction-specific fittings. Keep new geometry within each racer's body bounds."""


def detail(kart, box, oval, cylinder, rod, line):
    def disc(name, xyz, radius, colour, bone="Rider"):
        cylinder(name, xyz, radius, 0.019, colour, bone, (0, 1, 0), 12)

    for side, arm in ((-1, "LeftArm"), (1, "RightArm")):
        if kart in ("guard_scoutwalker", "sister_sidecar"):
            slim = kart == "guard_scoutwalker"
            forearm = "LeftForearm" if side < 0 else "RightForearm"
            for offset, colour in ((0, "gold"), (0.045, "red")):
                cylinder(
                    "Dress cuff",
                    (side * (0.32 + offset), 0.263 - offset * 0.67, 0.979 + offset * 0.7),
                    0.089 if slim else 0.14,
                    0.026,
                    colour,
                    forearm,
                    (side * 0.27, -0.18, 0.19),
                )
            cylinder(
                "Boot piping",
                (side * 0.43, 0.254, 0.55),
                0.09 if slim else 0.123,
                0.036,
                "gold",
                "Rider",
                (0, 0.07, 0.33),
            )
        if kart == "ork_scrapbuggy":
            # Rough steel jaw, mismatched goggles and a salvaged V8 intake.
            for i in range(3):
                box(
                    "Jaw tooth",
                    (side * (0.026 + 0.049 * i), 0.281, 1.687),
                    (0.033, 0.019, 0.036 + i * 0.008),
                    "bone",
                    "Head",
                    0.004,
                )
            disc("Helmet rivet", (side * 0.137, 0.055, 1.97), 0.024, "gold", "Head")
            disc("Bumper lamp bezel", (side * 0.173, 0.596, 0.41), 0.044, "steel", "Chassis")
            disc("Hot lamp", (side * 0.173, 0.611, 0.41), 0.031, "red_light", "Chassis")
            for i in range(3):
                box(
                    "Cooling fin",
                    (side * 0.104, -0.534, 0.38 + i * 0.069),
                    (0.145, 0.025, 0.031),
                    "steel",
                    "Chassis",
                    0.004,
                )
            line(
                "Harness return",
                [(side * 0.22, -0.27, 1.48), (side * 0.25, -0.36, 1.27), (side * 0.14, -0.335, 1.02)],
                0.043,
                "leather",
            )
            for i in range(3):
                disc(
                    "Harness stud", (side * (0.146 + 0.022 * i), 0.167, 1.125 + 0.079 * i), 0.018, "gold"
                )
            if side < 0:
                for j in range(5):
                    box(
                        "Hazard checks",
                        (-0.575 + 0.072 * j, 0.108, 1.52),
                        (0.069, 0.017, 0.077),
                        "bone" if j % 2 else "black",
                        arm,
                        0.004,
                    )
        elif kart == "eldar_gravbike":
            line(
                "Mask gold piping",
                [
                    (side * 0.025, 0.11, 1.61),
                    (side * 0.125, 0.083, 1.75),
                    (side * 0.105, 0.074, 1.91),
                    (0, 0.103, 1.985),
                ],
                0.012,
                "gold",
                "Head",
            )
            for j in range(3):
                line(
                    "Swept helm vanes",
                    [
                        (side * 0.152, -0.012, 1.74 + j * 0.063),
                        (side * 0.192, -0.09, 1.79 + j * 0.063),
                        (side * 0.182, -0.216, 1.88 + j * 0.063),
                    ],
                    0.018,
                    "purple_light",
                    "Head",
                )
            line(
                "Prow filigree",
                [(side * 0.154, 0.385, 0.546), (side * 0.108, 0.56, 0.56), (0, 0.784, 0.494)],
                0.012,
                "gold",
                "Chassis",
            )
            line(
                "Mantle edging",
                [
                    (side * 0.23, -0.305, 1.021),
                    (side * 0.296, -0.483, 0.552),
                    (side * 0.087, -0.53, 0.595),
                ],
                0.016,
                "gold",
            )
            oval("Mantle drop", (side * 0.181, -0.463, 0.685), (0.041, 0.022, 0.075), "jade")
            line(
                "Back rune",
                [(0, -0.313, 1.085), (side * 0.135, -0.278, 1.315), (0, -0.302, 1.466)],
                0.016,
                "gold",
            )
        elif kart == "necron_skimmer":
            for j in range(3):
                box(
                    "Gauss capacitor",
                    (side * (0.14 + 0.057 * j), 0.415 - 0.053 * j, 0.47),
                    (0.036, 0.046, 0.072),
                    "neon",
                    "Chassis",
                    0.005,
                )
            line(
                "Energy circuit",
                [
                    (side * 0.112, 0.05, 1.903),
                    (side * 0.145, 0.02, 1.87),
                    (side * 0.16, 0.002, 1.76),
                    (side * 0.098, 0.078, 1.701),
                ],
                0.011,
                "gold",
                "Head",
            )
            disc("Temple coupling", (side * 0.154, 0.008, 1.81), 0.035, "gold", "Head")
            line(
                "Throne wire",
                [
                    (side * 0.109, -0.327, 0.77),
                    (side * 0.175, -0.327, 0.635),
                    (side * 0.183, -0.29, 0.45),
                ],
                0.021,
                "gold",
                "Chassis",
            )
            for j in range(4):
                box(
                    "Vertebra",
                    (side * 0.045, -0.253, 1.105 + 0.082 * j),
                    (0.078, 0.043, 0.055),
                    "steel",
                    bevel=0.008,
                )
                box(
                    "Spinal inlay",
                    (side * 0.014, -0.28, 1.105 + 0.082 * j),
                    (0.028, 0.018, 0.042),
                    "neon",
                    bevel=0.004,
                )
        elif kart == "chaos_minidozer":
            for i in range(3):
                disc("Shoulder rivet", (side * (0.326 + i * 0.1), 0.11, 1.551), 0.02, "gold", arm)
                box(
                    "Vent slat",
                    (side * 0.106, -0.474, 1.25 + i * 0.081),
                    (0.138, 0.021, 0.031),
                    "red_light",
                    bevel=0.006,
                )
            for j in range(2):
                box(
                    "Breather slit",
                    (side * (0.025 + j * 0.041), 0.195, 1.70),
                    (0.021, 0.018, 0.097),
                    "gold",
                    "Head",
                    0.004,
                )
            line(
                "Helmet brass trim",
                [(side * 0.165, 0.083, 1.738), (side * 0.141, 0.124, 1.896), (0, 0.131, 1.871)],
                0.015,
                "gold",
                "Head",
            )
            line(
                "Horns of the blade",
                [(side * 0.32, 0.646, 0.415), (side * 0.28, 0.589, 0.265), (side * 0.046, 0.58, 0.216)],
                0.022,
                "gold",
                "Chassis",
            )
            for x in (0.09, 0.18, 0.27):
                disc("Blade bolt", (side * x, 0.605, 0.306), 0.018, "steel", "Chassis")
            cylinder("Stack coupling", (side * 0.18, -0.42, 0.767), 0.059, 0.052, "gold", "Chassis")
        elif kart == "tau_monowheel":
            box(
                "Ceramic intake",
                (side * 0.085, 0.164, 1.705),
                (0.052, 0.014, 0.061),
                "dark_steel",
                "Head",
                0.006,
            )
            for j in range(2):
                box(
                    "Targeting display",
                    (side * 0.085, 0.175, 1.692 + j * 0.024),
                    (0.043, 0.009, 0.009),
                    "jade",
                    "Head",
                    0.002,
                )
            cylinder(
                "Helmet comms",
                (side * 0.17, -0.07, 1.796),
                0.077,
                0.029,
                "dark_steel",
                "Head",
                (1, 0, 0),
            )
            cylinder(
                "Radio marker", (side * 0.19, -0.07, 1.796), 0.048, 0.014, "green", "Head", (1, 0, 0)
            )
            box("Bracer stripe", (side * 0.41, 0.114, 1.48), (0.043, 0.014, 0.142), "white", arm, 0.003)
            box(
                "Flight pack cooling strip",
                (side * 0.09, -0.466, 1.332),
                (0.042, 0.015, 0.211),
                "green",
                bevel=0.006,
            )
            disc("Thruster core", (side * 0.14, -0.516, 1.18), 0.041, "jade")
            for j in range(3):
                box(
                    "Chassis intake",
                    (side * 0.079, 0.309, 0.496 + 0.027 * j),
                    (0.091, 0.014, 0.013),
                    "dark_steel",
                    "Chassis",
                    0.003,
                )
            box(
                "Chest telemetry",
                (side * 0.133, 0.126, 1.372),
                (0.106, 0.015, 0.027),
                "jade",
                bevel=0.004,
            )
        elif kart == "guard_scoutwalker":
            line(
                "Officer's cap cord",
                [(side * 0.157, 0.032, 1.941), (side * 0.104, 0.112, 1.94), (0, 0.14, 1.947)],
                0.012,
                "gold",
                "Head",
            )
            line(
                "Greatcoat piping",
                [(side * 0.206, 0.099, 1.464), (side * 0.10, 0.135, 1.16), (side * 0.041, 0.124, 1.45)],
                0.011,
                "gold",
            )
            line(
                "Coat hem",
                [
                    (side * 0.23, -0.263, 1.061),
                    (side * 0.313, -0.461, 0.625),
                    (side * 0.063, -0.483, 0.595),
                ],
                0.014,
                "red",
            )
            for j in range(3):
                box(
                    "Walker radiator",
                    (side * 0.082, 0.288, 0.525 + 0.029 * j),
                    (0.136, 0.024, 0.012),
                    "steel",
                    "Chassis",
                    0.003,
                )
                box(
                    "Locker vents",
                    (side * 0.271, -0.274, 0.65 + 0.041 * j),
                    (0.078, 0.018, 0.016),
                    "dark_steel",
                    "Chassis",
                    0.003,
                )
            disc("Walker headlight", (side * 0.137, 0.297, 0.65), 0.032, "bone", "Chassis")
            if side < 0:
                for j in range(3):
                    x = -0.18 + 0.05 * j
                    box(
                        "Medal ribbon",
                        (x, 0.126, 1.415),
                        (0.041, 0.016, 0.065),
                        ("bone", "red", "steel")[j],
                        bevel=0.003,
                    )
                    disc("Medal", (x, 0.135, 1.37), 0.023, "gold")
        elif kart == "sister_sidecar":
            line(
                "Gilded tabard",
                [
                    (side * 0.177, -0.313, 1.04),
                    (side * 0.238, -0.446, 0.57),
                    (side * 0.052, -0.46, 0.58),
                ],
                0.014,
                "gold",
            )
            line(
                "Breastplate arch",
                [
                    (side * 0.21, 0.137, 1.21),
                    (side * 0.21, 0.137, 1.392),
                    (side * 0.124, 0.137, 1.456),
                    (side * 0.044, 0.137, 1.392),
                    (side * 0.044, 0.137, 1.21),
                ],
                0.012,
                "gold",
            )
            disc("Garnet seal", (side * 0.124, 0.141, 1.34), 0.043, "red")
            for i in range(3):
                disc("Pearl stud", (side * (0.33 + 0.061 * i), 0.091, 1.48), 0.017, "white", arm)
            line(
                "Scooter trim",
                [(side * 0.104, 0.482, 0.383), (side * 0.088, 0.516, 0.54), (side * 0.056, 0.462, 0.66)],
                0.015,
                "gold",
                "Chassis",
            )
            if side == 1:
                disc("Lamp housing", (0, 0.541, 0.551), 0.066, "gold", "Chassis")
                disc("Lamp lens", (0, 0.559, 0.551), 0.052, "jade", "Chassis")
                for y in (-0.29, -0.10):
                    box(
                        "Window tracery",
                        (0.632, y, 0.51),
                        (0.012, 0.012, 0.132),
                        "gold",
                        "Chassis",
                        0.002,
                    )
                    box(
                        "Window crossbar",
                        (0.632, y, 0.529),
                        (0.012, 0.09, 0.011),
                        "gold",
                        "Chassis",
                        0.002,
                    )
