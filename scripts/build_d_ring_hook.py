#!/usr/bin/env python3
"""OmniSlot v2 Universal Base Parts & Dual-Bay D-Ring / Bar Cradle Hook.

Builds and exports:
  - Universal base parts (individual .3mf + .stl):
      * 01_anchor_cheek_2row_left / 02_anchor_cheek_2row_right
      * 03_anchor_cheek_3row_left / 04_anchor_cheek_3row_right
      * 05_wedge_bolt_260_standard / 06_wedge_bolt_240_tight_1dot
  - Universal wedge fit-test plate (models/plates/wedge_fit_test_pair.3mf)
  - Dual-Bay D-Ring / Cable Attachment & Ø32 mm Bar Cradle:
      * d_ring_dual_bay_core (.3mf + .stl)
      * models/plates/d_ring_dual_bay_hook.3mf
"""

from __future__ import annotations

import math
import os
import sys
from typing import Dict, List, Sequence, Tuple

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from omniwall_base import (  # noqa: E402
    CHEEK_MZ_HALF,
    CORE_HALF_W,
    CORE_Z_FRONT,
    INDIVIDUAL_DIR,
    PLATES_DIR,
    STL_DIR,
    WEDGE_BLADE_STD,
    WEDGE_BLADE_TIGHT,
    WEDGE_MZ_HALF,
    MeshBuilder,
    ObjectSpec,
    arc_ccw,
    build_a1_petg_project_settings,
    build_anchor_cheek_left,
    build_horizontal_wedge_bolt,
    build_modular_core,
    catmull_rom_chain,
    check_and_write_3mfs,
    cheek_left_to_wall,
    cheek_y_bot,
    core_to_wall,
    cubic_bezier,
    dedup_open,
    peg_meta,
    pin_meta,
    tenon_cy_list,
    v_slot_bots,
    verify_base_and_core,
    write_binary_stl,
)

ROWS = 2
BAY1_Z, BAY1_Y = 29.00, -6.00    # Ø32 mm bar clears Z=12.0 backblock by 1.0 mm
CREST_Z, CREST_Y = 47.00, -2.20  # +3.80 mm smooth center divider
BAY2_Z, BAY2_Y = 65.00, -5.50    # 36.0 mm pitch -> 4.0 mm air gap between Ø32 mm handles/bars
NOSE_R = 6.50
NOSE_CZ = 86.00                  # Front reach = 86.0 + 6.5 = 92.50 mm
NOSE_CY = 8.00                   # Top lip = 8.0 + 6.5 = +14.50 mm (+20.0 mm above Bay #2)


def build_d_ring_bar_core() -> Tuple[MeshBuilder, float, float]:
    """Build the protruding dual-bay contour and mount onto the OmniSlot v2 shank."""
    y_bot = cheek_y_bot(ROWS)
    nose_a0 = -0.68
    nose_a1 = 2.40
    nose_p0 = (round(NOSE_CY + NOSE_R * math.cos(nose_a0), 6), round(NOSE_CZ + NOSE_R * math.sin(nose_a0), 6))
    nose_p1 = (round(NOSE_CY + NOSE_R * math.cos(nose_a1), 6), round(NOSE_CZ + NOSE_R * math.sin(nose_a1), 6))

    nose_t0 = (-math.sin(nose_a0), math.cos(nose_a0))
    nose_ctrl_in = (round(nose_p0[0] - 5.5 * nose_t0[0], 6), round(nose_p0[1] - 5.5 * nose_t0[1], 6))

    saddle_top = dedup_open(
        cubic_bezier((4.0, CORE_Z_FRONT), (-1.5, 12.8), (-6.0, 21.0), (BAY1_Y, BAY1_Z), segs=12)
        + cubic_bezier((BAY1_Y, BAY1_Z), (-6.0, 35.8), (CREST_Y, 40.2), (CREST_Y, CREST_Z), segs=10)[1:]
        + cubic_bezier((CREST_Y, CREST_Z), (CREST_Y, 53.8), (BAY2_Y, 58.2), (BAY2_Y, BAY2_Z), segs=10)[1:]
        + cubic_bezier((BAY2_Y, BAY2_Z), (-5.5, 73.5), nose_ctrl_in, nose_p0, segs=12)[1:]
    )
    nose_arc = dedup_open(
        arc_ccw(NOSE_CY, NOSE_CZ, NOSE_R, nose_a0, 0.0, segs=8)
        + arc_ccw(NOSE_CY, NOSE_CZ, NOSE_R, 0.0, 0.5 * math.pi, segs=10)[1:]
        + arc_ccw(NOSE_CY, NOSE_CZ, NOSE_R, 0.5 * math.pi, nose_a1, segs=8)[1:]
    )
    gusset_ctrl = [
        nose_p1,
        (-6.0, 82.5),
        (-13.8, 74.5),
        (-18.5, 65.0),
        (-20.5, 47.0),
        (-23.0, 29.0),
        (y_bot, CORE_Z_FRONT),
    ]
    gusset_bot = dedup_open(catmull_rom_chain(gusset_ctrl, segs_per_span=6))
    protruding_ccw = dedup_open(saddle_top + nose_arc[1:] + gusset_bot[1:])
    return build_modular_core(protruding_ccw, rows=ROWS, chamfer=1.60, label="d_ring_dual_bay_core")


def verify_saddle_and_bar_clearance(
    core: MeshBuilder, core_y_mid: float, core_z_mid: float
) -> Dict[str, float]:
    """Assert dual-bay D-ring geometry and Ø32 mm seated bar clearance in Bay #1."""
    core_w = [core_to_wall(v, core_y_mid, core_z_mid) for v in core.verts]

    def top_y_at_z(z_target: float, z_tol: float = 0.9) -> float:
        cand = [
            v[1] for v in core_w
            if abs(v[2] - z_target) <= z_tol
            and v[1] > -15.0
            and abs(v[0]) <= (CORE_HALF_W - 1.60 + 0.05)
        ]
        assert cand, f"No top saddle vertices near Z={z_target}"
        return max(cand)

    bay1_y = top_y_at_z(BAY1_Z)
    crest_y = top_y_at_z(CREST_Z)
    bay2_y = top_y_at_z(BAY2_Z)
    nose_y_max = max(v[1] for v in core_w if v[2] > 74.0)
    nose_z_max = max(v[2] for v in core_w)

    assert abs(bay1_y - BAY1_Y) < 0.6, f"Bay #1 Y={bay1_y:.2f} != {BAY1_Y}"
    assert crest_y - bay1_y >= 3.5, f"Crest rise {crest_y - bay1_y:.2f} < 3.5 mm"
    assert abs(bay2_y - BAY2_Y) < 0.6, f"Bay #2 Y={bay2_y:.2f} != {BAY2_Y}"
    assert nose_y_max >= 14.0, f"Nose tip Y={nose_y_max:.2f} < 14.0 mm"
    assert abs(nose_z_max - 92.50) < 0.1, f"Nose reach Z={nose_z_max:.2f} != 92.50 mm"

    bar_r = 16.0
    bar_rear_z = BAY1_Z - bar_r
    assert bar_rear_z >= CORE_Z_FRONT + 1.0, (
        f"Ø32 mm bar rear Z={bar_rear_z:.2f} fails >=1.0 mm backblock clearance ({CORE_Z_FRONT:.1f})"
    )
    bar_cz, bar_cy = BAY1_Z, bay1_y + bar_r
    min_dist = min(
        math.hypot(v[2] - bar_cz, v[1] - bar_cy)
        for v in core_w
        if v[2] >= CORE_Z_FRONT - 0.1 and v[1] >= bay1_y - 0.1 and v[2] <= CREST_Z
    )
    assert min_dist >= bar_r - 0.35, f"Seated Ø32 mm bar interferes with saddle/fillet (min_dist={min_dist:.2f} mm)"

    print(
        f"  OK  Saddle bays: Bay1=({BAY1_Z:.1f}, {bay1_y:.2f}) | Crest=({CREST_Z:.1f}, {crest_y:.2f}) "
        f"(+{crest_y - bay1_y:.2f} mm) | Bay2=({BAY2_Z:.1f}, {bay2_y:.2f}) | Nose Y={nose_y_max:.2f}, Z={nose_z_max:.2f} mm"
    )
    print(
        f"  OK  Bar clearance (Ø32 mm in Bay 1): wall={bar_rear_z:.1f} mm, backblock={bar_rear_z - CORE_Z_FRONT:.1f} mm, "
        f"min_radial={min_dist:.2f} mm"
    )
    return {
        "bay1_y": bay1_y,
        "crest_y": crest_y,
        "bay2_y": bay2_y,
        "nose_y": nose_y_max,
        "nose_z": nose_z_max,
        "bar_backblock_gap": bar_rear_z - CORE_Z_FRONT,
    }


def verify_heavy_duty_3row_extensibility() -> Tuple[MeshBuilder, MeshBuilder]:
    """Verify and return the 3-row (6-hook) heavy-duty anchor cheeks."""
    cheek_3l = build_anchor_cheek_left(rows=3)
    cheek_3r = cheek_3l.mirrored_x()
    info_l = cheek_3l.validate("03_anchor_cheek_3row_left")
    cheek_3r.validate("04_anchor_cheek_3row_right")
    pts_w = [cheek_left_to_wall(v, rows=3) for v in cheek_3l.verts]
    hooks = [v for v in pts_w if v[2] < -0.05]
    slot_bots = sorted({round(v[1], 3) for v in hooks if abs(v[2] + 1.45) < 0.02})
    assert slot_bots == sorted(round(b, 3) for b in v_slot_bots(3))
    print(
        f"  OK  3-row cheeks: verts={info_l['verts']}, vol={info_l['volume_cm3']:.2f} cm^3, "
        f"6 hooks @ slot_bot={slot_bots}, tenons={tenon_cy_list(3)}"
    )
    return cheek_3l, cheek_3r


def main() -> None:
    INDIVIDUAL_DIR.mkdir(parents=True, exist_ok=True)
    PLATES_DIR.mkdir(parents=True, exist_ok=True)
    STL_DIR.mkdir(parents=True, exist_ok=True)

    core, core_y_mid, core_z_mid = build_d_ring_bar_core()
    cheek_2l = build_anchor_cheek_left(rows=ROWS)
    cheek_2r = cheek_2l.mirrored_x()
    wedge_260 = build_horizontal_wedge_bolt(WEDGE_BLADE_STD, tactile_dots=0)
    wedge_240 = build_horizontal_wedge_bolt(WEDGE_BLADE_TIGHT, tactile_dots=1)

    print("=== OmniSlot v2 Core Base & Dual-Bay D-Ring Hook Validation ===")
    verify_base_and_core(
        core, core_y_mid, core_z_mid, cheek_2l, cheek_2r, wedge_260, wedge_240,
        rows=ROWS, core_label="d_ring_dual_bay_core",
    )
    verify_saddle_and_bar_clearance(core, core_y_mid, core_z_mid)
    cheek_3l, cheek_3r = verify_heavy_duty_3row_extensibility()

    proj_template = build_a1_petg_project_settings()

    individual_parts: Sequence[Tuple[str, str, MeshBuilder, dict, float]] = [
        ("01_anchor_cheek_2row_left", "OmniSlot v2 - Universal Anchor Cheek Left (2-Row, 2x 2.60mm V-Hooks)", cheek_2l, peg_meta(), CHEEK_MZ_HALF),
        ("02_anchor_cheek_2row_right", "OmniSlot v2 - Universal Anchor Cheek Right (2-Row, 2x 2.60mm V-Hooks)", cheek_2r, peg_meta(), CHEEK_MZ_HALF),
        ("03_anchor_cheek_3row_left", "OmniSlot v2 - Heavy-Duty Anchor Cheek Left (3-Row, 3x 2.60mm V-Hooks)", cheek_3l, peg_meta(), CHEEK_MZ_HALF),
        ("04_anchor_cheek_3row_right", "OmniSlot v2 - Heavy-Duty Anchor Cheek Right (3-Row, 3x 2.60mm V-Hooks)", cheek_3r, peg_meta(), CHEEK_MZ_HALF),
        ("05_wedge_bolt_260_standard", "OmniSlot v2 - Horizontal H-Slot Wedge-Bolt 2.60mm (Standard)", wedge_260, pin_meta(), WEDGE_MZ_HALF),
        ("06_wedge_bolt_240_tight_1dot", "OmniSlot v2 - Horizontal H-Slot Wedge-Bolt 2.40mm (Tight-Coat, 1 Dot)", wedge_240, pin_meta(), WEDGE_MZ_HALF),
        ("d_ring_dual_bay_core", "OmniSlot v2 - Dual-Bay Core (D-Ring Pair & Ø32mm Bar Cradle)", core, peg_meta(), CORE_HALF_W),
    ]

    for stem, _, mesh, _, z_shift in individual_parts:
        write_binary_stl(STL_DIR / f"{stem}.stl", mesh, stem, z_shift=z_shift)
        print(f"  WROTE models/stl/{stem}.stl")

    plate_specs = [
        ObjectSpec("d_ring_dual_bay_core", core, peg_meta(), [(84.0, 178.0, CORE_HALF_W)]),
        ObjectSpec("01_anchor_cheek_2row_left", cheek_2l, peg_meta(), [(186.0, 178.0, CHEEK_MZ_HALF)]),
        ObjectSpec("02_anchor_cheek_2row_right", cheek_2r, peg_meta(), [(186.0, 82.0, CHEEK_MZ_HALF)]),
        ObjectSpec("05_wedge_bolt_260_standard", wedge_260, pin_meta(), [(84.0, 86.0, WEDGE_MZ_HALF)]),
    ]

    outputs: List[Tuple[str, str, Sequence[ObjectSpec], dict]] = [
        (
            str(PLATES_DIR / "wedge_fit_test_pair.3mf"),
            "OmniSlot v2 - Horizontal Wedge Fit Test (2.60mm Standard & 2.40mm 1-Dot Tight)",
            [
                ObjectSpec("standard_260", wedge_260, pin_meta(), [(106.0, 128.0, WEDGE_MZ_HALF)]),
                ObjectSpec("dot_240", wedge_240, pin_meta(), [(150.0, 128.0, WEDGE_MZ_HALF)]),
            ],
            pin_meta(),
        ),
        (
            str(PLATES_DIR / "d_ring_dual_bay_hook.3mf"),
            "OmniSlot v2 - Dual-Bay D-Ring & Cable Attachment Hook",
            plate_specs,
            peg_meta(),
        ),
    ]
    for stem, title, mesh, meta, z_shift in individual_parts:
        outputs.append((
            str(INDIVIDUAL_DIR / f"{stem}.3mf"),
            title,
            [ObjectSpec(stem, mesh, meta, [(128.0, 128.0, z_shift)])],
            meta,
        ))
    check_and_write_3mfs(outputs, proj_template, min_gap_mm=12.0)


if __name__ == "__main__":
    main()
