#!/usr/bin/env python3
"""OmniWall Single-Seat Bar Cradles: Lat Pulldown Bar & Darko Shorty/Longy Bars.

Generates:
  - Individual .3mf + .stl:
      * lat_bar_cradle_core
      * darko_shorty_left_core
      * darko_shorty_right_core
  - Ready-to-print plates (models/plates/):
      * lat_bar_cradle_pair.3mf          (2x Lat Bar mounts, 8 parts)
      * darko_shorty_cradle_pair.3mf     (Left + Right arched Darko Shorty/Longy mounts, 8 parts)
      * lat_and_shorty_combo_plate.3mf   (all 4 mounts on one 256x256 mm plate, 16 parts)
"""

from __future__ import annotations

from math import cos, hypot, pi, sin
import os
import sys
from typing import List, Tuple

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import omniwall_base as base  # noqa: E402

TYPES = ("lat_bar", "darko_shorty")

# Subtle arch matched to Darko Shorty/Longy bar curvature (mm).
# X is positive to the right as viewed from the room.
HALF_SPAN = 152.4
CURVE = 0.16 / (2 * HALF_SPAN)


def cradle(kind: str, hand: int = -1) -> Tuple[base.MeshBuilder, float, float]:
    assert hand in (-1, 1)
    assert kind in TYPES
    lat = kind == TYPES[0]
    center, half, radius = (40, 19, 19) if lat else (33, 6.5, 1.5)
    rear, front = center - half, center + half
    floor = -6
    shoulder = 16 if lat else 14

    path = base.cubic_bezier((26, 12), (22, 12), (23, rear), (shoulder, rear), 16)
    for z, a in [(rear + radius, 1.5 * pi), (front - radius, pi)]:
        for i in range(33):
            theta = a - i * pi / 64
            path.append((floor + radius + radius * cos(theta), z + radius * sin(theta)))
    path += base.arc_ccw(shoulder, front + 6, 6, -pi / 2, pi / 2, 32)
    path += base.cubic_bezier((shoulder, front + 12), (-16, front + 12), (-19, center), (-26, 12), 28)[1:]
    path = base.dedup_open(path)

    # Check the entire vertical approach against the inner contour, including chords.
    for (y, z), (v, w) in zip(path, path[1:]):
        if z >= front + 11.99:
            break
        for i in range(101):
            h = y + (v - y) * i / 100
            d = abs(z + (w - z) * i / 100 - center)
            if lat:
                assert hypot(max(0, 10 - h), d) >= 15.995
            elif d <= 9.525 / 2:
                assert h <= floor + 0.001

    if lat:
        return base.build_modular_core(path, label="lat_bar_cradle_core")

    def offset(x: float, y: float, z: float) -> float:
        # Move only the bed and its fillets; keep both vertical guides upright.
        if 23 < z < 43 and -9 < y < -2:
            return CURVE * (HALF_SPAN**2 - (hand * HALF_SPAN + x) ** 2)
        return 0.0

    label = "darko_shorty_left_core" if hand == -1 else "darko_shorty_right_core"
    mesh, ym, zm = base.build_modular_core(path, label=label, section_offset=offset)
    contacts = [
        (x, y)
        for x, y, z in (base.core_to_wall(v, ym, zm) for v in mesh.verts)
        if abs(x) <= 6.401 and min(abs(z - 28), abs(z - 38)) < 0.001 and -8 < y < -4
    ]
    assert len(contacts) == 18
    for x, y in contacts:
        assert abs(y - floor - offset(x, floor, 33)) < 0.00001
    return mesh, ym, zm


def main() -> None:
    base.INDIVIDUAL_DIR.mkdir(parents=True, exist_ok=True)
    base.PLATES_DIR.mkdir(parents=True, exist_ok=True)
    base.STL_DIR.mkdir(parents=True, exist_ok=True)

    print("\n=== OmniWall Lat Pulldown & Darko Shorty/Longy Bar Holders Validation ===")
    left = base.build_anchor_cheek_left()
    right = left.mirrored_x()
    wedge_260 = base.build_horizontal_wedge_bolt(base.WEDGE_BLADE_STD, tactile_dots=0)
    wedge_240 = base.build_horizontal_wedge_bolt(base.WEDGE_BLADE_TIGHT, tactile_dots=1)
    cfg = base.build_a1_petg_project_settings()

    outputs: List[Tuple[str, str, List[base.ObjectSpec], dict]] = []

    for kind in TYPES:
        pair_specs: List[base.ObjectSpec] = []
        for side, x in enumerate([66.0, 184.0], 1):
            hand = -1 if side == 1 else 1
            core, ym, zm = cradle(kind, hand)
            if kind == "lat_bar":
                stem = "lat_bar_cradle_core"
                title = "OmniWall - Lat Pulldown Bar Cradle Core"
            else:
                stem = "darko_shorty_left_core" if side == 1 else "darko_shorty_right_core"
                side_label = "Left" if side == 1 else "Right"
                title = f"OmniWall - Darko Shorty/Longy Bar Cradle Core ({side_label})"

            base.verify_base_and_core(core, ym, zm, left, right, wedge_260, wedge_240, core_label=stem)

            if side == 1 or kind == "darko_shorty":
                base.write_binary_stl(base.STL_DIR / f"{stem}.stl", core, stem, z_shift=base.CORE_HALF_W)
                print(f"  WROTE models/stl/{stem}.stl")
                outputs.append((
                    str(base.INDIVIDUAL_DIR / f"{stem}.3mf"),
                    title,
                    [base.ObjectSpec(stem, core, base.peg_meta(), [(128.0, 128.0, base.CORE_HALF_W)])],
                    base.peg_meta(),
                ))

            for name, mesh, py, height, meta in [
                (stem, core, 182.0, base.CORE_HALF_W, base.peg_meta),
                ("left_cheek", left, 120.0, base.CHEEK_MZ_HALF, base.peg_meta),
                ("right_cheek", right, 84.0, base.CHEEK_MZ_HALF, base.peg_meta),
                ("wedge_260", wedge_260, 47.0, base.WEDGE_MZ_HALF, base.pin_meta),
            ]:
                pair_specs.append(base.ObjectSpec(f"{side}_{name}", mesh, meta(), [(x, py, height)]))

        plate_name = "lat_bar_cradle_pair.3mf" if kind == "lat_bar" else "darko_shorty_cradle_pair.3mf"
        plate_title = (
            "OmniWall - Lat Pulldown Bar Cradle Pair (2 Mounts)"
            if kind == "lat_bar"
            else "OmniWall - Darko Shorty/Longy Bar Cradle Pair (Left + Right)"
        )
        outputs.append((str(base.PLATES_DIR / plate_name), plate_title, pair_specs, base.peg_meta()))

    # Combined 4-mount plate on a single 256x256 mm build plate
    combo_specs: List[base.ObjectSpec] = []

    def place_combo(name: str, mesh: base.MeshBuilder, x: float, y: float, height: float, meta=base.peg_meta) -> None:
        combo_specs.append(base.ObjectSpec(name, mesh, meta(), [(x, y - 17.0, height)]))

    for hand, side, x in [(-1, "left", 45.0), (1, "right", 128.0)]:
        for kind, row in [("lat_bar", 209.0), ("darko_shorty", 136.0)]:
            core, _, _ = cradle(kind, hand)
            place_combo(f"{kind}_{side}", core, x, row, base.CORE_HALF_W)

    for i, (x, y) in enumerate([(45.0, 89.0), (128.0, 89.0), (211.0, 89.0), (211.0, 153.0)], 1):
        place_combo(f"anchor_{i}_L", left, x, y, base.CHEEK_MZ_HALF)
        place_combo(f"anchor_{i}_R", right, x, y - 32.0, base.CHEEK_MZ_HALF)
    for i, (x, y) in enumerate([(191.0, 197.0), (231.0, 197.0), (191.0, 229.0), (231.0, 229.0)], 1):
        place_combo(f"wedge_{i}_260", wedge_260, x, y, base.WEDGE_MZ_HALF, base.pin_meta)

    assert len(combo_specs) == len({s.name for s in combo_specs}) == 16

    base.check_and_write_3mfs(outputs, cfg, min_gap_mm=12.0)
    base.check_and_write_3mfs(
        [(
            str(base.PLATES_DIR / "lat_and_shorty_combo_plate.3mf"),
            "OmniWall - Lat Pulldown & Darko Shorty/Longy Combo Plate (4 Mounts)",
            combo_specs,
            base.peg_meta(),
        )],
        cfg,
        min_gap_mm=9.0,
    )


if __name__ == "__main__":
    main()
