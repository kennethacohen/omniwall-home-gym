#!/usr/bin/env python3
"""OmniSlot v2 5-Carabiner Hook (REP Ares 2.0 / DIN 5299C snap hooks).

Built on the reusable OmniSlot v2 universal modular base (omniwall_base.py):
  - Twin 2-row anchor cheeks (4x 2.60 mm vertical-slot hooks, 1.000" tenon pitch)
  - Symmetric 2.38 mm pocket walls on a 16.0 x 12.0 mm universal core shank
  - Top horizontal-slot 8.30 deg cam-clamp wedge-bolt (2.60 mm / 2.40 mm 1-dot)
  - Single-hook protruding arm with 2.40 mm 45-deg bevels (11.2 mm top crown),
    R=8.0 quarter-round rear fillet, 5 subtle circular-arc divots (1.0 mm default),
    R=5.5 vertical-tangent nose, and single cubic Bezier underside.

Zero metal hardware, zero supports, continuous-filament PETG construction.
"""

from __future__ import annotations

import math
import os
import sys
from typing import Dict, List, Optional, Tuple

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from omniwall_base import (  # noqa: E402
    CHEEK_MZ_HALF,
    CHEEK_Y_TOP,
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
    Point2D,
    Point3D,
    arc_ccw,
    build_a1_petg_project_settings,
    build_anchor_cheek_left,
    build_horizontal_wedge_bolt,
    build_modular_core,
    check_and_write_3mfs,
    cheek_left_to_wall,
    cheek_right_to_wall,
    cheek_y_bot,
    core_to_wall,
    cubic_bezier,
    dedup_open,
    peg_meta,
    pin_meta,
    verify_base_and_core,
    wedge_to_wall,
    write_binary_stl,
)

ROWS = 2
CORE_LABEL = "carabiner_hook_core"
DEFAULT_SADDLE_LENGTH = 70.0
DEFAULT_TIP_RISE = 9.5
DEFAULT_SCALLOP_DEPTH = 1.0
DEFAULT_SLOPE_DEG = 2.0
DEFAULT_ARM_CHAMFER = 2.40      # 16.0 - 2*2.4 = 11.2 mm top resting crown

SADDLE_REAR_Z = 20.00           # Exact R=8.0 quarter-round fillet off Z=12.0 backblock
SADDLE_REAR_Y = 4.00
NOSE_R = 5.50
NOSE_OFFSET_Z = 7.00            # Nose center Z = Z_front + 7.0 -> front reach = Z_front + 12.5


def divot_profile_params(
    saddle_length_mm: float, divot_depth_mm: float, n_bays: int = 5
) -> Dict[str, float]:
    """Compute G1-tangent circular-arc carabiner cradle & divider crest parameters."""
    pitch = saddle_length_mm / n_bays
    r_p = max(5.0, min(6.2, 0.46 * pitch))
    r_c = max(2.8, min(3.2, 0.22 * pitch))
    r_sum = r_p + r_c
    sin_max = min(0.92, max(0.1, (pitch / 2.0 - 0.15) / r_sum))
    d_cap = r_sum * (1.0 - math.sqrt(max(0.0, 1.0 - sin_max * sin_max)))
    d_eff = max(0.0, min(divot_depth_mm, d_cap))
    cos_a = 1.0 - d_eff / r_sum
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    return {
        "pitch": pitch,
        "r_p": r_p,
        "r_c": r_c,
        "r_sum": r_sum,
        "d_cap": d_cap,
        "d_eff": d_eff,
        "cos_a": cos_a,
        "sin_a": sin_a,
    }


def saddle_y_at(
    z: float,
    saddle_length_mm: float,
    divot_depth_mm: float,
    slope_deg: float,
    n_bays: int = 5,
) -> float:
    """Return saddle top Y at wall coordinate Z with optional circular-arc divots."""
    u_total = (z - SADDLE_REAR_Z) / saddle_length_mm
    y_base = SADDLE_REAR_Y + (z - SADDLE_REAR_Z) * math.tan(math.radians(slope_deg))
    if divot_depth_mm <= 0.0:
        return y_base
    dp = divot_profile_params(saddle_length_mm, divot_depth_mm, n_bays=n_bays)
    if dp["d_eff"] <= 0.0:
        return y_base
    pitch = dp["pitch"]
    z_rel = max(0.0, min(saddle_length_mm, z - SADDLE_REAR_Z))
    if z_rel >= saddle_length_mm - 1e-9 or u_total <= 1e-9:
        return y_base
    bay_pos = z_rel % pitch
    dx = abs(bay_pos - pitch / 2.0)
    r_p, r_c, r_sum, d_eff, sin_a = dp["r_p"], dp["r_c"], dp["r_sum"], dp["d_eff"], dp["sin_a"]
    if dx <= r_p * sin_a:
        dip = d_eff - (r_p - math.sqrt(max(0.0, r_p * r_p - dx * dx)))
    elif dx <= r_sum * sin_a:
        u = r_sum * sin_a - dx
        dip = r_c - math.sqrt(max(0.0, r_c * r_c - u * u))
    else:
        dip = 0.0
    return y_base - dip


def build_carabiner_hook_core(
    saddle_length_mm: float = DEFAULT_SADDLE_LENGTH,
    tip_rise_mm: float = DEFAULT_TIP_RISE,
    scallop_depth_mm: float = DEFAULT_SCALLOP_DEPTH,
    slope_deg: float = DEFAULT_SLOPE_DEG,
    chamfer: float = DEFAULT_ARM_CHAMFER,
) -> Tuple[MeshBuilder, float, float]:
    """Build the protruding single-hook carabiner arm on the universal v2 shank."""
    if not (50.0 <= saddle_length_mm <= 95.0):
        raise ValueError(f"saddle_length_mm out of range: {saddle_length_mm}")
    if not (7.0 <= tip_rise_mm <= 16.0):
        raise ValueError(f"tip_rise_mm out of range: {tip_rise_mm}")
    if not (0.0 <= scallop_depth_mm <= 2.5):
        raise ValueError(f"scallop_depth_mm out of range: {scallop_depth_mm}")
    if not (0.0 <= chamfer <= 3.0):
        raise ValueError(f"chamfer out of range: {chamfer}")

    y_bot = cheek_y_bot(ROWS)
    z_rear = SADDLE_REAR_Z
    y_rear = SADDLE_REAR_Y
    slope = math.tan(math.radians(slope_deg))
    z_front = round(z_rear + saddle_length_mm, 6)
    y_front = round(y_rear + saddle_length_mm * slope, 6)

    fillet_r = z_rear - CORE_Z_FRONT
    fillet = arc_ccw(y_rear + fillet_r, z_rear, fillet_r, 1.5 * math.pi, math.pi, segs=12)

    n_bays = 5
    segs_per_bay = 16
    total_segs = n_bays * segs_per_bay
    saddle_pts: List[Point2D] = []
    for k in range(1, total_segs + 1):
        u = k / total_segs
        z = z_rear + saddle_length_mm * u
        y = saddle_y_at(z, saddle_length_mm, scallop_depth_mm, slope_deg, n_bays=n_bays)
        saddle_pts.append((round(y, 6), round(z, 6)))

    nose_cy = round(y_front + tip_rise_mm - NOSE_R, 6)
    nose_cz = round(z_front + NOSE_OFFSET_Z, 6)
    nose_a0 = -1.25
    nose_a1 = 0.5 * math.pi
    nose_p0 = (round(nose_cy + NOSE_R * math.cos(nose_a0), 6), round(nose_cz + NOSE_R * math.sin(nose_a0), 6))
    nose_t0 = (-math.sin(nose_a0), math.cos(nose_a0))
    nose_ctrl_in = (round(nose_p0[0] - 3.2 * nose_t0[0], 6), round(nose_p0[1] - 3.2 * nose_t0[1], 6))

    sweep_up = cubic_bezier(
        (y_front, z_front),
        (y_front, z_front + 3.0),
        nose_ctrl_in,
        nose_p0,
        segs=10,
    )[1:]
    nose_arc = dedup_open(
        arc_ccw(nose_cy, nose_cz, NOSE_R, nose_a0, 0.0, segs=8)
        + arc_ccw(nose_cy, nose_cz, NOSE_R, 0.0, nose_a1, segs=10)[1:]
    )
    nose_p1 = nose_arc[-1]

    z_tip = nose_p1[1]
    under_drop = y_front - scallop_depth_mm - 21.5 - 0.8 * max(0.0, tip_rise_mm - 9.5)
    mid_y = min(y_bot + 6.0, y_front - scallop_depth_mm - 16.5)
    gusset = cubic_bezier(
        nose_p1,
        (under_drop, z_tip),
        (mid_y, z_rear + 0.48 * saddle_length_mm),
        (y_bot, CORE_Z_FRONT),
        segs=24,
    )

    protruding_ccw = dedup_open(fillet + saddle_pts + sweep_up + nose_arc[1:] + gusset[1:])
    return build_modular_core(protruding_ccw, rows=ROWS, chamfer=chamfer, label=CORE_LABEL)


def build_assembly(params: Optional[Dict[str, object]] = None) -> Dict[str, object]:
    p = params or {}
    saddle_length_mm = float(p.get("saddle_length_mm", DEFAULT_SADDLE_LENGTH))
    tip_rise_mm = float(p.get("tip_rise_mm", DEFAULT_TIP_RISE))
    scallop_depth_mm = float(p.get("scallop_depth_mm", DEFAULT_SCALLOP_DEPTH))
    slope_deg = float(p.get("slope_deg", DEFAULT_SLOPE_DEG))
    wedge_blade_mm = float(p.get("wedge_blade_mm", WEDGE_BLADE_STD))
    chamfer = float(p.get("chamfer", DEFAULT_ARM_CHAMFER))

    core, core_y_mid, core_z_mid = build_carabiner_hook_core(
        saddle_length_mm=saddle_length_mm,
        tip_rise_mm=tip_rise_mm,
        scallop_depth_mm=scallop_depth_mm,
        slope_deg=slope_deg,
        chamfer=chamfer,
    )
    cheek_left = build_anchor_cheek_left(rows=ROWS)
    cheek_right = cheek_left.mirrored_x()
    wedge_260 = build_horizontal_wedge_bolt(WEDGE_BLADE_STD, tactile_dots=0)
    wedge_240 = build_horizontal_wedge_bolt(WEDGE_BLADE_TIGHT, tactile_dots=1)
    active_wedge = wedge_240 if abs(wedge_blade_mm - WEDGE_BLADE_TIGHT) < 0.05 else wedge_260

    slope = math.tan(math.radians(slope_deg))
    z_front = SADDLE_REAR_Z + saddle_length_mm
    y_front = SADDLE_REAR_Y + saddle_length_mm * slope
    total_reach_mm = z_front + NOSE_OFFSET_Z + NOSE_R
    top_crown_mm = 2.0 * (CORE_HALF_W - chamfer)
    wedge_slide_locked = 4.65
    dp = divot_profile_params(saddle_length_mm, scallop_depth_mm, n_bays=5)

    def to_wall_mesh(mb: MeshBuilder, xform) -> Tuple[List[Point3D], List[Tuple[int, int, int]]]:
        return [xform(v) for v in mb.verts], list(mb.tris)

    def to_print_mesh(mb: MeshBuilder, z_shift: float) -> Tuple[List[Point3D], List[Tuple[int, int, int]]]:
        return [(v[0], v[1], round(v[2] + z_shift, 6)) for v in mb.verts], list(mb.tris)

    meta = {
        "rows": ROWS,
        "saddle_length_mm": saddle_length_mm,
        "tip_rise_mm": tip_rise_mm,
        "scallop_depth_mm": scallop_depth_mm,
        "effective_divot_depth_mm": round(dp["d_eff"], 3),
        "divot_radius_mm": round(dp["r_p"], 3),
        "divot_crest_radius_mm": round(dp["r_c"], 3),
        "slope_deg": slope_deg,
        "chamfer_mm": chamfer,
        "core_width_mm": 2.0 * CORE_HALF_W,
        "top_crown_width_mm": round(top_crown_mm, 2),
        "base_width_mm": 28.0,
        "base_height_mm": CHEEK_Y_TOP - cheek_y_bot(ROWS),
        "base_depth_mm": CORE_Z_FRONT,
        "wedge_blade_mm": wedge_blade_mm,
        "saddle_rear_z": SADDLE_REAR_Z,
        "saddle_rear_y": SADDLE_REAR_Y,
        "saddle_front_z": z_front,
        "saddle_front_y": y_front,
        "nose_tip_z": total_reach_mm,
        "nose_tip_y": y_front + tip_rise_mm,
        "core_y_mid": core_y_mid,
        "core_z_mid": core_z_mid,
        "wedge_slide_locked": wedge_slide_locked,
        "m8_capacity": int(saddle_length_mm // 8.2),
        "m10_capacity": int(saddle_length_mm // 11.0),
    }

    return {
        "meshes": {
            "core": core,
            "cheek_left": cheek_left,
            "cheek_right": cheek_right,
            "wedge_260": wedge_260,
            "wedge_240": wedge_240,
            "active_wedge": active_wedge,
        },
        "wall": {
            "core": to_wall_mesh(core, lambda v: core_to_wall(v, core_y_mid, core_z_mid)),
            "cheek_left": to_wall_mesh(cheek_left, lambda v: cheek_left_to_wall(v, rows=ROWS)),
            "cheek_right": to_wall_mesh(cheek_right, lambda v: cheek_right_to_wall(v, rows=ROWS)),
            "wedge": to_wall_mesh(active_wedge, lambda v: wedge_to_wall(v, slide_x=wedge_slide_locked)),
        },
        "print": {
            "core": to_print_mesh(core, CORE_HALF_W),
            "cheek_left": to_print_mesh(cheek_left, CHEEK_MZ_HALF),
            "cheek_right": to_print_mesh(cheek_right, CHEEK_MZ_HALF),
            "wedge": to_print_mesh(active_wedge, WEDGE_MZ_HALF),
        },
        "meta": meta,
    }


def verify_carabiner_hook(asm: Dict[str, object]) -> Dict[str, object]:
    meshes = asm["meshes"]
    meta = asm["meta"]
    core_ym = float(meta["core_y_mid"])
    core_zm = float(meta["core_z_mid"])
    chamfer = float(meta["chamfer_mm"])

    report = verify_base_and_core(
        meshes["core"],
        core_ym,
        core_zm,
        meshes["cheek_left"],
        meshes["cheek_right"],
        meshes["wedge_260"],
        meshes["wedge_240"],
        rows=ROWS,
        core_label=CORE_LABEL,
    )

    core_w = [core_to_wall(v, core_ym, core_zm) for v in meshes["core"].verts]
    z_rear = float(meta["saddle_rear_z"])
    z_front = float(meta["saddle_front_z"])
    top_crown = float(meta["top_crown_width_mm"])
    assert z_rear >= 20.0, f"Saddle rear Z={z_rear:.2f} < 20.0 mm"
    assert top_crown <= 11.5, f"Top crown width {top_crown:.2f} > 11.5 mm"

    x_full = round(CORE_HALF_W - chamfer, 4)
    full_vids = {i for i, v in enumerate(core_w) if abs(v[0] - x_full) < 1e-3}
    profile_edges = []
    seen_e = set()
    for a, b, c in meshes["core"].tris:
        for u, v in ((a, b), (b, c), (c, a)):
            if u in full_vids and v in full_vids:
                key = (min(u, v), max(u, v))
                if key not in seen_e:
                    seen_e.add(key)
                    profile_edges.append((core_w[u], core_w[v]))

    min_thick = float("inf")
    for k in range(11):
        zt = z_rear + (z_front - z_rear) * (k / 10.0)
        ys_hit = []
        for p0, p1 in profile_edges:
            z0, z1 = p0[2], p1[2]
            if (z0 <= zt <= z1) or (z1 <= zt <= z0):
                if abs(z1 - z0) < 1e-9:
                    ys_hit.extend([p0[1], p1[1]])
                else:
                    t = (zt - z0) / (z1 - z0)
                    ys_hit.append(p0[1] + t * (p1[1] - p0[1]))
        assert ys_hit, f"Missing saddle cross-section near Z={zt:.2f}"
        min_thick = min(min_thick, max(ys_hit) - min(ys_hit))
    assert min_thick >= 12.0, f"Minimum saddle thickness {min_thick:.2f} < 12.0 mm"

    stats = report["stats"]
    active_vol = sum(
        stats[k]["volume_cm3"]
        for k in (CORE_LABEL, "02_anchor_cheek_left", "03_anchor_cheek_right", "04a_horizontal_wedge_bolt_260")
    )
    print(
        f"  OK  Single carabiner arm: 16.0 mm shank -> {top_crown:.1f} mm top crown ({chamfer:.2f} mm bevels), "
        f"saddle Z={z_rear:.1f}..{z_front:.1f} mm, nose Z={meta['nose_tip_z']:.1f} mm, "
        f"divots={meta['effective_divot_depth_mm']:.2f} mm, min_thick={min_thick:.2f} mm, 4-part vol={active_vol:.2f} cm^3"
    )
    return {
        "report": report,
        "min_thick": min_thick,
        "active_vol_cm3": active_vol,
    }


def main() -> None:
    INDIVIDUAL_DIR.mkdir(parents=True, exist_ok=True)
    PLATES_DIR.mkdir(parents=True, exist_ok=True)
    STL_DIR.mkdir(parents=True, exist_ok=True)

    print("\n=== OmniSlot v2 5-Carabiner Hook (REP Ares 2.0 / DIN 5299C) Validation ===")
    asm = build_assembly()
    verify_carabiner_hook(asm)

    m = asm["meshes"]
    write_binary_stl(STL_DIR / f"{CORE_LABEL}.stl", m["core"], CORE_LABEL, z_shift=CORE_HALF_W)
    print(f"  WROTE models/stl/{CORE_LABEL}.stl")

    proj_template = build_a1_petg_project_settings()

    single_specs = [
        ObjectSpec(CORE_LABEL, m["core"], peg_meta(), [(76.0, 160.0, CORE_HALF_W)]),
        ObjectSpec("01_anchor_cheek_2row_left", m["cheek_left"], peg_meta(), [(186.0, 186.0, CHEEK_MZ_HALF)]),
        ObjectSpec("02_anchor_cheek_2row_right", m["cheek_right"], peg_meta(), [(186.0, 146.0, CHEEK_MZ_HALF)]),
        ObjectSpec("05_wedge_bolt_260_standard", m["wedge_260"], pin_meta(), [(162.0, 104.0, WEDGE_MZ_HALF)]),
        ObjectSpec("06_wedge_bolt_240_tight_1dot", m["wedge_240"], pin_meta(), [(210.0, 104.0, WEDGE_MZ_HALF)]),
    ]

    pair_specs: List[ObjectSpec] = []
    for idx, cx in ((1, 68.0), (2, 188.0)):
        pair_specs.extend([
            ObjectSpec(f"{idx}_{CORE_LABEL}", m["core"], peg_meta(), [(cx, 186.0, CORE_HALF_W)]),
            ObjectSpec(f"{idx}_anchor_cheek_left", m["cheek_left"], peg_meta(), [(cx, 110.0, CHEEK_MZ_HALF)]),
            ObjectSpec(f"{idx}_anchor_cheek_right", m["cheek_right"], peg_meta(), [(cx, 76.0, CHEEK_MZ_HALF)]),
            ObjectSpec(f"{idx}_wedge_bolt_260", m["wedge_260"], pin_meta(), [(cx, 42.0, WEDGE_MZ_HALF)]),
        ])
    pair_specs.append(
        ObjectSpec("spare_wedge_bolt_240_1dot", m["wedge_240"], pin_meta(), [(128.0, 42.0, WEDGE_MZ_HALF)])
    )

    outputs = [
        (
            str(INDIVIDUAL_DIR / f"{CORE_LABEL}.3mf"),
            "OmniSlot v2 - Carabiner Hook Core (Single, 5x REP Ares 2.0 / DIN 5299C)",
            [ObjectSpec(CORE_LABEL, m["core"], peg_meta(), [(128.0, 128.0, CORE_HALF_W)])],
            peg_meta(),
        ),
        (
            str(PLATES_DIR / "carabiner_hook_single.3mf"),
            "OmniSlot v2 - 5-Carabiner Hook Single Mount (incl. 2.40mm alternate)",
            single_specs,
            peg_meta(),
        ),
        (
            str(PLATES_DIR / "carabiner_hook_pair.3mf"),
            "OmniSlot v2 - 5-Carabiner Hook Pair (2 Mounts / 10x Carabiners + spare 2.40mm)",
            pair_specs,
            peg_meta(),
        ),
    ]
    check_and_write_3mfs(outputs, proj_template, min_gap_mm=12.0)


if __name__ == "__main__":
    main()
