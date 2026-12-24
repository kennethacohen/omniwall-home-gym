#!/usr/bin/env python3
"""Universal modular base standard for the slot-only OmniWall home gym system.

Zero round-hole pins, zero supports, continuous-filament PETG construction.
Shared anchor interface across all OmniWall home gym attachments (D-rings, carabiner
hooks, lat bar cradles, Darko Shorty/Longy cradles, and heavy-duty 3-row mounts):
  - Twin left/right anchor cheeks with 2*rows integral 2.60 mm vertical-slot hooks
    on exact 1.000" (25.400 mm) pitch (X = +-12.70 mm, rows at 0, +25.4, ...).
  - Matching 1.000"-pitch inner tenons (14.00 x 7.00 mm, R=1.50, 0.12 mm/side)
    mating into symmetric 2.38 mm-walled pockets in any 16.0 x 12.0 mm core shank.
  - Universal top horizontal-slot 8.30 deg self-locking cam-clamp wedge-bolt at
    Y = +38.10 mm (clamps 1.20-1.70 mm coated 18-gauge steel dead flush).
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from mesh_io import (
    INCH,
    MeshBuilder,
    ObjectSpec,
    Point2D,
    Point3D,
    _line_intersect,
    _offset_seg_ccw,
    build_a1_petg_project_settings,
    peg_meta,
    pin_meta,
    poly_area_2d,
    rounded_rect_loop,
    write_3mf,
    write_binary_stl,
)

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
MODELS_DIR = REPO_ROOT / "models"
PLATES_DIR = MODELS_DIR / "plates"
INDIVIDUAL_DIR = MODELS_DIR / "individual"
STL_DIR = MODELS_DIR / "stl"

# ---------------------------------------------------------------------------
# OmniWall 18-gauge slot datum (shared wall frame: X=right, Y=up, Z=out)
# ---------------------------------------------------------------------------
SLOT_W = 3.00
SLOT_LEN = 15.50
SLOT_HALF_L = SLOT_LEN / 2.0          # 7.75 mm
V_COL_X = INCH / 2.0                  # +-12.70 mm
H_SLOT_Y = 1.5 * INCH                 # +38.10 mm
H_SLOT_Y_BOT = H_SLOT_Y - SLOT_W / 2.0  # +36.60 mm
H_SLOT_Y_TOP = H_SLOT_Y + SLOT_W / 2.0  # +39.60 mm

# ---------------------------------------------------------------------------
# Universal anchor cheek & tenon/pocket constants (mm)
# ---------------------------------------------------------------------------
HOOK_THICK = 2.60       # Exact 13 layers @ 0.20 mm (or 25 layers @ 0.10 mm after 0.20 mm L1)
V_NECK_H = 6.20
V_BARB_DROP = 5.40      # Total hook height = 11.60 mm < 15.50 mm slot
V_REAR_DEPTH = 6.20
V_GAP_TIP = 1.70        # Gentle self-wedging gap for full drop onto slot_bot
V_GAP_ROOT = 1.45

CHEEK_X_OUTER = 14.00
CHEEK_X_INNER = 8.00    # 6.00 mm outer cheek plate
CHEEK_ISLAND_TIP_X = 0.25  # 0.50 mm gap between left/right tenon tips & tunnel caps
CHEEK_MZ_TOTAL = CHEEK_X_OUTER - CHEEK_ISLAND_TIP_X  # 13.75 mm
CHEEK_MZ_HALF = CHEEK_MZ_TOTAL / 2.0                 # 6.875 mm
CHEEK_PLATE_MZ = CHEEK_X_OUTER - CHEEK_X_INNER       # 6.00 mm
CHEEK_CHAMFER = 0.40
CHEEK_Y_TOP = 47.50
CHEEK_Z_FRONT = 12.00
CHANNEL_Y_BOT = 36.68
CHANNEL_Y_TOP = 45.00
CHANNEL_Z_BACK = 7.50
TUNNEL_CAP_Y_BOT = 39.55
TUNNEL_CAP_Y_TOP = 47.20
TUNNEL_CAP_Z_BACK = 0.30
TUNNEL_CAP_Z_FRONT = 7.20

CORE_HALF_W = 8.00      # 16.00 mm core width (X in [-8.0, +8.0])
CORE_Y_TOP = 36.68
CORE_Z_FRONT = 12.00
CORE_CHAMFER = 1.60     # Symmetric 45 deg bevel on protruding arm (Z > 12.0)

# Strengthened symmetric pocket/tenon standard (2.38 mm front & rear walls)
TENON_CZ = 6.00
TENON_H = 14.00
TENON_D = 7.00
TENON_R = 1.50
POCKET_CLEAR = 0.12
POCKET_H = TENON_H + 2.0 * POCKET_CLEAR   # 14.24 mm
POCKET_D = TENON_D + 2.0 * POCKET_CLEAR   # 7.24 mm (Z in [2.38, 9.62])
POCKET_R = 1.60

# Top horizontal-slot wedge-bolt constants (universal across all row counts)
WEDGE_Y_BOT = 36.80
WEDGE_BAR_H = 8.00      # Y_wall in [36.80, 44.80] inside channel [36.68, 45.00]
WEDGE_MZ_HALF = WEDGE_BAR_H / 2.0  # 4.00 mm
WEDGE_BLADE_STD = 2.60  # 13 layers @ 0.20 mm
WEDGE_BLADE_TIGHT = 2.40  # 12 layers @ 0.20 mm (tight powder-coat alternate)
# The visible face spans the mount at nominal travel. Keep the cam in wall coordinates.
WEDGE_FLUSH_TRAVEL = 6.55
WEDGE_X_BAR_L = -CHEEK_X_OUTER - WEDGE_FLUSH_TRAVEL
WEDGE_X_BAR_R = CHEEK_X_OUTER - WEDGE_FLUSH_TRAVEL
WEDGE_Z_BAR_BACK = 7.55
WEDGE_Z_BAR_FRONT = CHEEK_Z_FRONT
WEDGE_NECK_XL = -4.50
WEDGE_NECK_XR = 0.90
WEDGE_BARB_TIP_X = 6.60
WEDGE_RAMP_START_X = 5.70
WEDGE_RAMP_Z_START = -1.85
WEDGE_RAMP_Z_END = -1.15
WEDGE_REAR_Z = -6.20

_WEDGE_X_MID = 0.5 * (WEDGE_X_BAR_L + WEDGE_X_BAR_R)
_WEDGE_MY_MID = 0.5 * (-WEDGE_Z_BAR_FRONT + (-WEDGE_REAR_Z))


# ---------------------------------------------------------------------------
# Row-count helpers (top row always stays at +25.40 mm under +38.10 H-slot)
# ---------------------------------------------------------------------------

def v_row_ys(rows: int = 2) -> List[float]:
    if rows < 2:
        raise ValueError(f"rows must be >= 2, got {rows}")
    return [round((i - (rows - 2)) * INCH, 6) for i in range(rows)]


def v_slot_bots(rows: int = 2) -> List[float]:
    return [round(y - SLOT_HALF_L, 6) for y in v_row_ys(rows)]


def tenon_cy_list(rows: int = 2) -> List[float]:
    return v_row_ys(rows)


def cheek_y_bot(rows: int = 2) -> float:
    return round(v_row_ys(rows)[0] - 26.00, 6)


def cheek_y_mid(rows: int = 2) -> float:
    return 0.5 * (cheek_y_bot(rows) + CHEEK_Y_TOP)


def cheek_z_mid() -> float:
    return 0.5 * (-V_REAR_DEPTH + CHEEK_Z_FRONT)


# ---------------------------------------------------------------------------
# Curve & polygon helpers
# ---------------------------------------------------------------------------

def catmull_rom_chain(pts: Sequence[Point2D], segs_per_span: int = 8) -> List[Point2D]:
    n = len(pts)
    if n < 2:
        return list(pts)
    out: List[Point2D] = []
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        for k in range(segs_per_span):
            t = k / segs_per_span
            t2, t3 = t * t, t * t * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            out.append((round(x, 6), round(y, 6)))
    out.append((round(pts[-1][0], 6), round(pts[-1][1], 6)))
    return out


def cubic_bezier(p0: Point2D, p1: Point2D, p2: Point2D, p3: Point2D, segs: int = 16) -> List[Point2D]:
    out: List[Point2D] = []
    for k in range(segs + 1):
        t = k / segs
        u = 1.0 - t
        x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
        y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
        out.append((round(x, 6), round(y, 6)))
    return out


def dedup_open(pts: Sequence[Point2D], eps: float = 1e-6) -> List[Point2D]:
    out: List[Point2D] = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > eps:
            out.append((round(p[0], 6), round(p[1], 6)))
    return out


def dedup_loop(pts: Sequence[Point2D], eps: float = 1e-6) -> List[Point2D]:
    out = dedup_open(pts, eps=eps)
    while len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def assert_simple_polygon(pts: Sequence[Point2D], label: str) -> None:
    area = poly_area_2d(pts)
    assert area > 1.0, f"{label}: expected positive CCW area, got {area:.4f}"
    n = len(pts)

    def seg_cross(a: Point2D, b: Point2D, c: Point2D, d: Point2D) -> bool:
        def orient(p: Point2D, q: Point2D, r: Point2D) -> float:
            return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        o1, o2 = orient(a, b, c), orient(a, b, d)
        o3, o4 = orient(c, d, a), orient(c, d, b)
        return (o1 * o2 < -1e-8) and (o3 * o4 < -1e-8)

    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = pts[j], pts[(j + 1) % n]
            if seg_cross(a, b, c, d):
                raise AssertionError(
                    f"{label}: self-intersection between edge {i} {a}->{b} and edge {j} {c}->{d}"
                )


def arc_ccw(cx: float, cy: float, r: float, a0: float, a1: float, segs: int) -> List[Point2D]:
    return [
        (round(cx + r * math.cos(a0 + (a1 - a0) * k / segs), 6),
         round(cy + r * math.sin(a0 + (a1 - a0) * k / segs), 6))
        for k in range(segs + 1)
    ]


# ---------------------------------------------------------------------------
# Modular Core Builder (universal 16.0 x 12.0 mm shank + 1.000"-pitch pockets)
# ---------------------------------------------------------------------------

def build_modular_core(
    protruding_ccw: Sequence[Point2D],
    rows: int = 2,
    chamfer: float = CORE_CHAMFER,
    label: str = "core",
    section_offset=None,
) -> Tuple[MeshBuilder, float, float]:
    """Attach any 2D protruding profile (starting/ending on Z=12.0) to the universal shank.

    protruding_ccw: CCW open chain in (Y_wall, Z_wall) starting at (y_top_root, 12.0)
                    with y_top_root <= 34.0 and ending at (cheek_y_bot(rows), 12.0).
    Returns: (mesh, y_mid, z_mid) for core_to_wall().
    """
    y_bot = cheek_y_bot(rows)
    if not protruding_ccw:
        raise ValueError(f"{label}: protruding_ccw cannot be empty")
    if abs(protruding_ccw[0][1] - CORE_Z_FRONT) > 1e-4 or protruding_ccw[0][0] > 34.0:
        raise ValueError(f"{label}: start point {protruding_ccw[0]} must lie on Z=12.0 with Y<=34.0")
    if abs(protruding_ccw[-1][0] - y_bot) > 1e-4 or abs(protruding_ccw[-1][1] - CORE_Z_FRONT) > 1e-4:
        raise ValueError(f"{label}: end point {protruding_ccw[-1]} must equal ({y_bot}, {CORE_Z_FRONT})")

    backblock_ccw: List[Point2D] = [
        (y_bot, 0.0),
        (CORE_Y_TOP, 0.0),
        (CORE_Y_TOP, CORE_Z_FRONT),
    ]
    raw_full_ccw = dedup_loop(backblock_ccw + list(protruding_ccw))
    assert_simple_polygon(raw_full_ccw, f"{label} (full)")

    if chamfer > 0.0:
        chain_pts = [(CORE_Y_TOP, CORE_Z_FRONT)] + list(protruding_ccw) + [(y_bot, 0.0)]
        seg_count = len(chain_pts) - 1
        offset_segs = [
            _offset_seg_ccw(
                chain_pts[i],
                chain_pts[i + 1],
                0.0 if (i == 0 or i == seg_count - 1) else chamfer,
            )
            for i in range(seg_count)
        ]
        chamf_inner: List[Point2D] = []
        for i in range(len(offset_segs) - 1):
            (a0, a1), (b0, b1) = offset_segs[i], offset_segs[i + 1]
            dx1, dy1 = a1[0] - a0[0], a1[1] - a0[1]
            dx2, dy2 = b1[0] - b0[0], b1[1] - b0[1]
            denom = dx1 * dy2 - dy1 * dx2
            l1, l2 = math.hypot(dx1, dy1), math.hypot(dx2, dy2)
            if abs(denom) < 1e-6 * l1 * l2:
                p = (0.5 * (a1[0] + b0[0]), 0.5 * (a1[1] + b0[1]))
            else:
                p = _line_intersect(a0, a1, b0, b1)
                if math.hypot(p[0] - chain_pts[i + 1][0], p[1] - chain_pts[i + 1][1]) > 3.5 * chamfer:
                    p = (0.5 * (a1[0] + b0[0]), 0.5 * (a1[1] + b0[1]))
            if i == 0:
                p = (p[0], CORE_Z_FRONT)
            elif i == len(offset_segs) - 2:
                p = (y_bot, max(p[1], CORE_Z_FRONT))
            else:
                p = (p[0], max(p[1], CORE_Z_FRONT))
            chamf_inner.append((round(p[0], 6), round(p[1], 6)))
        raw_chamf_ccw = backblock_ccw + chamf_inner
        assert len(raw_chamf_ccw) == len(raw_full_ccw)
        assert_simple_polygon(raw_chamf_ccw, f"{label} (chamfer)")
    else:
        raw_chamf_ccw = raw_full_ccw

    all_y = [p[0] for p in raw_full_ccw]
    all_z = [p[1] for p in raw_full_ccw]
    y_mid = 0.5 * (min(all_y) + max(all_y))
    z_mid = 0.5 * (min(all_z) + max(all_z))

    def shift(pts: Sequence[Point2D]) -> List[Point2D]:
        return [(round(y - y_mid, 6), round(z - z_mid, 6)) for y, z in pts]

    full_ccw = shift(raw_full_ccw)
    chamf_ccw = shift(raw_chamf_ccw)
    pockets_cw = [
        shift(rounded_rect_loop(cy, TENON_CZ, POCKET_H, POCKET_D, POCKET_R, segs_per_corner=10, ccw=False))
        for cy in tenon_cy_list(rows)
    ]

    mb = MeshBuilder()
    z0 = -CORE_HALF_W
    z3 = CORE_HALF_W
    if chamfer > 0.0:
        z1 = -CORE_HALF_W + chamfer
        z2 = CORE_HALF_W - chamfer

        def section(loop, x):
            if section_offset is None:
                return loop
            points = [(round(y + section_offset(x, y + y_mid, z + z_mid), 6), z) for y, z in loop]
            assert_simple_polygon(points, label)
            return points

        levels = [(z0, chamf_ccw), (z1, full_ccw), (z2, full_ccw), (z3, chamf_ccw)]
        if section_offset:
            levels[2:2] = [(i * 1.6, full_ccw) for i in range(-3, 4)]
        rings = [(x, section(loop, x)) for x, loop in levels]
        mb.cap_z_with_holes(rings[0][1], pockets_cw, z0, normal_up=False)
        for (a, lower), (b, upper) in zip(rings, rings[1:]):
            mb.wall_strip(lower, a, upper, b)
        mb.cap_z_with_holes(rings[-1][1], pockets_cw, z3, normal_up=True)
    else:
        mb.cap_z_with_holes(full_ccw, pockets_cw, z0, normal_up=False)
        mb.wall_strip(full_ccw, z0, full_ccw, z3)
        mb.cap_z_with_holes(full_ccw, pockets_cw, z3, normal_up=True)

    for hole_cw in pockets_cw:
        mb.wall_strip(hole_cw, z0, hole_cw, z3)

    return mb, y_mid, z_mid


# ---------------------------------------------------------------------------
# Universal Anchor Cheeks (left built directly; right = left.mirrored_x())
# ---------------------------------------------------------------------------

def _v_hook_loop_ccw(y_slot_bot: float) -> List[Point2D]:
    return [
        (round(y_slot_bot + V_NECK_H, 6), 0.0),
        (round(y_slot_bot, 6), 0.0),
        (round(y_slot_bot, 6), round(-V_GAP_ROOT, 6)),
        (round(y_slot_bot - V_BARB_DROP, 6), round(-V_GAP_TIP, 6)),
        (round(y_slot_bot - V_BARB_DROP, 6), round(-V_REAR_DEPTH + 1.0, 6)),
        (round(y_slot_bot - V_BARB_DROP + 1.0, 6), round(-V_REAR_DEPTH, 6)),
        (round(y_slot_bot + V_NECK_H - 1.8, 6), round(-V_REAR_DEPTH, 6)),
        (round(y_slot_bot + V_NECK_H, 6), round(-V_REAR_DEPTH + 1.8, 6)),
    ]


def build_anchor_cheek_left(rows: int = 2) -> MeshBuilder:
    """Build Left Anchor Cheek with 2*rows hooks and rows tenons on exact 1.000\" pitch."""
    y_bot = cheek_y_bot(rows)
    y_mid = cheek_y_mid(rows)
    z_mid = cheek_z_mid()
    r_c = 2.00
    segs_c = 10

    hooks_raw = [_v_hook_loop_ccw(yb) for yb in v_slot_bots(rows)]
    for idx, h in enumerate(hooks_raw):
        assert poly_area_2d(h) > 0, f"hook {idx} not CCW"

    back_edge: List[Point2D] = [(y_bot, 0.0)]
    for h in hooks_raw:
        back_edge.append(h[1])  # slot_bot
        back_edge.append(h[0])  # slot_bot + V_NECK_H
    back_edge.append((CHEEK_Y_TOP, 0.0))

    top_brow = arc_ccw(CHEEK_Y_TOP - r_c, CHEEK_Z_FRONT - r_c, r_c, 0.0, 0.5 * math.pi, segs_c)
    channel_and_front: List[Point2D] = [
        (CHANNEL_Y_TOP, CHEEK_Z_FRONT),
        (CHANNEL_Y_TOP, CHANNEL_Z_BACK),
        (CHANNEL_Y_BOT, CHANNEL_Z_BACK),
        (CHANNEL_Y_BOT, CHEEK_Z_FRONT),
    ]
    bot_front = arc_ccw(y_bot + r_c, CHEEK_Z_FRONT - r_c, r_c, 0.5 * math.pi, math.pi, segs_c)

    raw_body_ccw = dedup_loop(back_edge + top_brow + channel_and_front + bot_front)
    assert_simple_polygon(raw_body_ccw, f"anchor_cheek_left_r{rows} (body)")

    def shift(pts: Sequence[Point2D]) -> List[Point2D]:
        return [(round(y - y_mid, 6), round(z - z_mid, 6)) for y, z in pts]

    body_ccw = shift(raw_body_ccw)
    hooks_ccw = [shift(h) for h in hooks_raw]

    seam_end_idx = 1 + 2 * len(hooks_ccw)
    bot_merged_ccw: List[Point2D] = [body_ccw[0]]
    for h in hooks_ccw:
        bot_merged_ccw.extend(h[1:] + [h[0]])
    bot_merged_ccw.extend(body_ccw[seam_end_idx:])
    assert_simple_polygon(bot_merged_ccw, f"anchor_cheek_left_r{rows} (bot_merged)")

    island_specs = [
        (cy, TENON_CZ, TENON_H, TENON_D, TENON_R) for cy in tenon_cy_list(rows)
    ] + [
        (
            0.5 * (TUNNEL_CAP_Y_BOT + TUNNEL_CAP_Y_TOP),
            0.5 * (TUNNEL_CAP_Z_BACK + TUNNEL_CAP_Z_FRONT),
            TUNNEL_CAP_Y_TOP - TUNNEL_CAP_Y_BOT,
            TUNNEL_CAP_Z_FRONT - TUNNEL_CAP_Z_BACK,
            1.00,
        )
    ]
    islands_base_cw: List[List[Point2D]] = []
    islands_base_ccw: List[List[Point2D]] = []
    islands_tip_ccw: List[List[Point2D]] = []
    for cy, cz, h, d, r in island_specs:
        base_ccw = shift(rounded_rect_loop(cy, cz, h, d, r, segs_per_corner=10, ccw=True))
        tip_ccw = shift(
            rounded_rect_loop(
                cy, cz, h - 2.0 * CHEEK_CHAMFER, d - 2.0 * CHEEK_CHAMFER, r - CHEEK_CHAMFER,
                segs_per_corner=10, ccw=True,
            )
        )
        assert len(base_ccw) == len(tip_ccw)
        islands_base_ccw.append(base_ccw)
        islands_base_cw.append(list(reversed(base_ccw)))
        islands_tip_ccw.append(tip_ccw)

    mz0 = -CHEEK_MZ_HALF
    mz_hook = round(mz0 + HOOK_THICK, 6)
    mz_plate = round(mz0 + CHEEK_PLATE_MZ, 6)
    mz_ch_start = round(mz0 + CHEEK_MZ_TOTAL - CHEEK_CHAMFER, 6)
    mz_tip = round(mz0 + CHEEK_MZ_TOTAL, 6)

    mb = MeshBuilder()
    mb.cap_z_simple(bot_merged_ccw, mz0, normal_up=False)
    mb.wall_strip(bot_merged_ccw, mz0, bot_merged_ccw, mz_hook)
    for h in hooks_ccw:
        mb.cap_z_simple(h, mz_hook, normal_up=True)
    mb.wall_strip(body_ccw, mz_hook, body_ccw, mz_plate)
    mb.cap_z_with_holes(body_ccw, islands_base_cw, mz_plate, normal_up=True)
    for base_ccw, tip_ccw in zip(islands_base_ccw, islands_tip_ccw):
        mb.wall_strip(base_ccw, mz_plate, base_ccw, mz_ch_start)
        mb.wall_strip(base_ccw, mz_ch_start, tip_ccw, mz_tip)
        mb.cap_z_simple(tip_ccw, mz_tip, normal_up=True)
    return mb


# ---------------------------------------------------------------------------
# Universal Top Horizontal-Slot Sliding Wedge-Bolt
# ---------------------------------------------------------------------------

def build_wedge_bar_ccw() -> List[Point2D]:
    radius = 1.40
    y = -WEDGE_Z_BAR_FRONT + radius
    out = dedup_loop(
        arc_ccw(WEDGE_X_BAR_L + radius, y, radius, math.pi, 1.5 * math.pi, 16)
        + arc_ccw(WEDGE_X_BAR_R - radius, y, radius, 1.5 * math.pi, 2 * math.pi, 16)
        + [
            (WEDGE_X_BAR_R, -WEDGE_Z_BAR_BACK),
            (WEDGE_NECK_XR, -WEDGE_Z_BAR_BACK),
            (WEDGE_NECK_XL, -WEDGE_Z_BAR_BACK),
            (WEDGE_X_BAR_L, -WEDGE_Z_BAR_BACK),
        ]
    )
    assert_simple_polygon(out, "wedge_front_bar")
    return out


def build_wedge_blade_ccw() -> List[Point2D]:
    pts = [
        (WEDGE_NECK_XL, -WEDGE_Z_BAR_BACK),
        (WEDGE_NECK_XR, -WEDGE_Z_BAR_BACK),
        (WEDGE_NECK_XR, -WEDGE_RAMP_Z_END),
        (WEDGE_RAMP_START_X, -WEDGE_RAMP_Z_START),
        (WEDGE_BARB_TIP_X, 2.40),
        (WEDGE_BARB_TIP_X, -WEDGE_REAR_Z - 1.00),
        (WEDGE_BARB_TIP_X - 1.00, -WEDGE_REAR_Z),
        (WEDGE_NECK_XL + 1.00, -WEDGE_REAR_Z),
        (WEDGE_NECK_XL, -WEDGE_REAR_Z - 1.00),
    ]
    assert_simple_polygon(pts, "wedge_rear_blade")
    return pts


def build_horizontal_wedge_bolt(blade_h: float, tactile_dots: int = 0) -> MeshBuilder:
    raw_bar_ccw = build_wedge_bar_ccw()
    raw_blade_ccw = build_wedge_blade_ccw()
    all_x = [p[0] for p in raw_bar_ccw + raw_blade_ccw]
    all_my = [p[1] for p in raw_bar_ccw + raw_blade_ccw]
    x_mid = 0.5 * (min(all_x) + max(all_x))
    my_mid = 0.5 * (min(all_my) + max(all_my))
    assert abs(x_mid - _WEDGE_X_MID) < 1e-4
    assert abs(my_mid - _WEDGE_MY_MID) < 1e-4

    def shift(pts: Sequence[Point2D]) -> List[Point2D]:
        return [(round(x - x_mid, 6), round(y - my_mid, 6)) for x, y in pts]

    bar_ccw = shift(raw_bar_ccw)
    blade_ccw = shift(raw_blade_ccw)
    seam_r = (round(WEDGE_NECK_XR - x_mid, 6), round(-WEDGE_Z_BAR_BACK - my_mid, 6))
    seam_l = (round(WEDGE_NECK_XL - x_mid, 6), round(-WEDGE_Z_BAR_BACK - my_mid, 6))
    idx_r = bar_ccw.index(seam_r)
    assert bar_ccw[idx_r + 1] == seam_l
    merged_ccw = bar_ccw[: idx_r + 1] + blade_ccw[1:] + bar_ccw[idx_r + 1 :]
    assert_simple_polygon(merged_ccw, f"wedge_merged_{blade_h:.2f}")

    mz0 = -WEDGE_MZ_HALF
    mz_blade = round(mz0 + blade_h, 6)
    mz_top = +WEDGE_MZ_HALF

    mb = MeshBuilder()
    mb.cap_z_simple(merged_ccw, mz0, normal_up=False)
    mb.wall_strip(merged_ccw, mz0, merged_ccw, mz_blade)
    mb.cap_z_simple(blade_ccw, mz_blade, normal_up=True)
    mb.wall_strip(bar_ccw, mz_blade, bar_ccw, mz_top)

    top_holes_cw: List[List[Point2D]] = []
    if tactile_dots > 0:
        dot_size, dot_depth, dot_y_ctr, pitch = 1.80, 0.80, -(WEDGE_Z_BAR_FRONT + WEDGE_Z_BAR_BACK) / 2, 3.00
        for i in range(tactile_dots):
            dx_ctr = WEDGE_X_BAR_L + 2.75 + (i - (tactile_dots - 1) / 2.0) * pitch
            x0, x1 = round(dx_ctr - dot_size / 2.0 - x_mid, 6), round(dx_ctr + dot_size / 2.0 - x_mid, 6)
            y0, y1 = round(dot_y_ctr - dot_size / 2.0 - my_mid, 6), round(dot_y_ctr + dot_size / 2.0 - my_mid, 6)
            hole_cw = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
            mb.wall_strip(hole_cw, mz_top - dot_depth, hole_cw, mz_top)
            mb.cap_z_simple(list(reversed(hole_cw)), mz_top - dot_depth, normal_up=True)
            top_holes_cw.append(hole_cw)

    mb.cap_z_with_holes(bar_ccw, top_holes_cw, mz_top, normal_up=True)
    return mb


# ---------------------------------------------------------------------------
# Rigid-body det=+1 transforms into shared OmniWall frame (X, Y, Z)
# ---------------------------------------------------------------------------

def core_to_wall(v: Point3D, y_mid: float, z_mid: float) -> Point3D:
    mx, my, mz = v
    return (mz, mx + y_mid, my + z_mid)


def cheek_left_to_wall(v: Point3D, rows: int = 2) -> Point3D:
    mx, my, mz = v
    return (-CHEEK_X_OUTER + (mz + CHEEK_MZ_HALF), mx + cheek_y_mid(rows), my + cheek_z_mid())


def cheek_right_to_wall(v: Point3D, rows: int = 2) -> Point3D:
    mx, my, mz = v
    return (CHEEK_X_OUTER - (mz + CHEEK_MZ_HALF), -mx + cheek_y_mid(rows), my + cheek_z_mid())


def wedge_to_wall(v: Point3D, slide_x: float = 0.0) -> Point3D:
    mx, my, mz = v
    return (mx + _WEDGE_X_MID + slide_x, mz + WEDGE_MZ_HALF + WEDGE_Y_BOT, -(my + _WEDGE_MY_MID))


# ---------------------------------------------------------------------------
# Verification & .3mf / .stl writer helpers
# ---------------------------------------------------------------------------

def verify_base_and_core(
    core: MeshBuilder,
    core_y_mid: float,
    core_z_mid: float,
    left: MeshBuilder,
    right: MeshBuilder,
    wedge_260: MeshBuilder,
    wedge_240: MeshBuilder,
    rows: int = 2,
    core_label: str = "01_core",
) -> Dict[str, object]:
    stats: Dict[str, dict] = {}
    for label, mesh in [
        (core_label, core),
        ("02_anchor_cheek_left", left),
        ("03_anchor_cheek_right", right),
        ("04a_horizontal_wedge_bolt_260", wedge_260),
        ("04b_horizontal_wedge_bolt_240", wedge_240),
    ]:
        info = mesh.validate(label)
        stats[label] = info
        bx, by, bz = info["bbox"]
        print(
            f"  OK  {label:30s} | verts={info['verts']:4d} tris={info['tris']:4d} "
            f"vol={info['volume_cm3']:5.2f} cm^3 "
            f"size=({bx[1]-bx[0]:5.2f}, {by[1]-by[0]:5.2f}, {bz[1]-bz[0]:5.2f}) mm"
        )

    core_w = [core_to_wall(v, core_y_mid, core_z_mid) for v in core.verts]
    left_w = [cheek_left_to_wall(v, rows=rows) for v in left.verts]
    right_w = [cheek_right_to_wall(v, rows=rows) for v in right.verts]
    w260_w = [wedge_to_wall(v, slide_x=0.0) for v in wedge_260.verts]
    w240_w = [wedge_to_wall(v, slide_x=0.0) for v in wedge_240.verts]

    expected_bots = sorted(v_slot_bots(rows))
    for side, pts, expected_xc in [("left", left_w, -V_COL_X), ("right", right_w, +V_COL_X)]:
        hooks = [v for v in pts if v[2] < -0.05]
        x_ctr = 0.5 * (min(v[0] for v in hooks) + max(v[0] for v in hooks))
        thick = max(v[0] for v in hooks) - min(v[0] for v in hooks)
        assert abs(thick - HOOK_THICK) < 1e-4, f"{side}: hook thickness {thick:.4f} != {HOOK_THICK}"
        assert abs(x_ctr - expected_xc) < 1e-4, f"{side}: hook X center {x_ctr:.4f} != {expected_xc}"
        clamp_zs = sorted({round(-v[2], 3) for v in hooks if -2.0 < v[2] < -1.0})
        assert clamp_zs == [V_GAP_ROOT, V_GAP_TIP]
        slot_bots = sorted({round(v[1], 3) for v in hooks if abs(v[2] + V_GAP_ROOT) < 0.02})
        assert slot_bots == [round(b, 3) for b in expected_bots], f"{side}: {slot_bots} != {expected_bots}"
        tip_x = max(v[0] for v in pts) if side == "left" else min(v[0] for v in pts)
        assert abs(abs(tip_x) - CHEEK_ISLAND_TIP_X) < 1e-4

        islands = [v for v in pts if abs(v[0]) < CHEEK_X_INNER - 0.05]
        for cy in tenon_cy_list(rows):
            t_pts = [v for v in islands if abs(v[1] - cy) <= TENON_H / 2.0 + 0.05]
            assert t_pts, f"{side}: missing tenon at Y={cy}"
            ty0, ty1 = min(v[1] for v in t_pts), max(v[1] for v in t_pts)
            tz0, tz1 = min(v[2] for v in t_pts), max(v[2] for v in t_pts)
            assert abs(ty0 - (cy - TENON_H / 2.0)) < 1e-4 and abs(ty1 - (cy + TENON_H / 2.0)) < 1e-4
            assert abs(tz0 - (TENON_CZ - TENON_D / 2.0)) < 1e-4 and abs(tz1 - (TENON_CZ + TENON_D / 2.0)) < 1e-4

    assert abs(min(v[0] for v in core_w) + CORE_HALF_W) < 1e-4
    assert abs(max(v[0] for v in core_w) - CORE_HALF_W) < 1e-4
    assert abs((POCKET_H - TENON_H) / 2.0 - 0.12) < 1e-4
    assert abs((POCKET_D - TENON_D) / 2.0 - 0.12) < 1e-4
    front_wall = CORE_Z_FRONT - (TENON_CZ + POCKET_D / 2.0)
    rear_wall = TENON_CZ - POCKET_D / 2.0
    assert abs(front_wall - 2.38) < 1e-4 and abs(rear_wall - 2.38) < 1e-4

    slope = (abs(WEDGE_RAMP_Z_START) - abs(WEDGE_RAMP_Z_END)) / (WEDGE_RAMP_START_X - WEDGE_NECK_XR)
    wedge_deg = math.degrees(math.atan(slope))
    assert 7.0 <= wedge_deg <= 10.0

    for wlabel, wpts, expected_bh in [("04a_260", w260_w, WEDGE_BLADE_STD), ("04b_240", w240_w, WEDGE_BLADE_TIGHT)]:
        assert abs(max(v[2] for v in wpts) - CHEEK_Z_FRONT) < 1e-5
        ends = [v[0] + WEDGE_FLUSH_TRAVEL for v in wpts if v[2] >= WEDGE_Z_BAR_BACK - 1e-5]
        assert abs(min(ends) + CHEEK_X_OUTER) < 1e-5
        assert abs(max(ends) - CHEEK_X_OUTER) < 1e-5
        rear = [v for v in wpts if v[2] < 7.54]
        by_min, by_max = min(v[1] for v in rear), max(v[1] for v in rear)
        assert abs((by_max - by_min) - expected_bh) < 1e-4, f"{wlabel}: blade_h={by_max - by_min}"
        assert by_min > CHANNEL_Y_BOT + 0.05 and by_max < TUNNEL_CAP_Y_BOT - 0.05
        assert by_min > H_SLOT_Y_BOT + 0.05 and by_max < H_SLOT_Y_TOP - 0.05
        rx_min, rx_max = min(v[0] for v in rear), max(v[0] for v in rear)
        assert rx_min > -SLOT_HALF_L + 1.0 and rx_max < SLOT_HALF_L - 1.0

    clamp_rows = []
    for t_steel in (1.20, 1.30, 1.40, 1.50, 1.60, 1.70):
        x_loc = WEDGE_NECK_XR + (t_steel - abs(WEDGE_RAMP_Z_END)) / slope
        slide = SLOT_HALF_L - x_loc
        neck_r = WEDGE_NECK_XR + slide
        tip_x = WEDGE_BARB_TIP_X + slide
        assert neck_r < SLOT_HALF_L and neck_r < CHEEK_X_INNER and tip_x < 17.65
        edge = WEDGE_X_BAR_R + slide
        assert CHEEK_X_INNER < edge <= CHEEK_X_OUTER
        assert WEDGE_X_BAR_L + slide < -CHEEK_X_INNER
        clamp_rows.append({
            "right_inset": CHEEK_X_OUTER - edge,
            "steel": t_steel,
            "slide": slide,
            "overlap": tip_x - SLOT_HALF_L,
            "neck_clear": SLOT_HALF_L - neck_r,
            "tip_x": tip_x,
        })

    print(
        f"  OK  Base ({rows}-row, {2*rows}x {HOOK_THICK:.2f} mm V-hooks @ X=+-12.70, "
        f"tenons @ {tenon_cy_list(rows)} mm, 2.38 mm sym pocket walls, 0.12 mm/side)"
    )
    print(
        f"  OK  Top H-wedge ({wedge_deg:.2f} deg, tan={slope:.4f}): "
        f"slide={clamp_rows[-1]['slide']:.2f}..{clamp_rows[0]['slide']:.2f} mm across 1.70..1.20 mm steel"
    )
    return {
        "stats": stats,
        "wedge_deg": wedge_deg,
        "slope": slope,
        "clamp_rows": clamp_rows,
        "rows": rows,
        "pocket_wall": front_wall,
    }


def export_individual_part(
    stem: str,
    title: str,
    mesh: MeshBuilder,
    meta: Dict[str, str],
    proj_template: dict,
    z_shift: float | None = None,
) -> None:
    """Export one part as both an individual Bambu Studio .3mf and a flat-on-bed binary .stl."""
    if z_shift is None:
        z_shift = -min(v[2] for v in mesh.verts)
    stl_path = STL_DIR / f"{stem}.stl"
    write_binary_stl(stl_path, mesh, stem, z_shift=z_shift)
    print(f"  WROTE {os.path.relpath(stl_path, REPO_ROOT)}")
    check_and_write_3mfs(
        [(str(INDIVIDUAL_DIR / f"{stem}.3mf"), title, [ObjectSpec(stem, mesh, meta, [(128.0, 128.0, z_shift)])], meta)],
        proj_template,
        min_gap_mm=12.0,
    )


def check_and_write_3mfs(
    outputs: Sequence[Tuple[str, str, Sequence[ObjectSpec], dict]],
    proj_template: dict,
    min_gap_mm: float = 12.0,
) -> None:
    # Keep the first layer at 0.20 so both 2.60 mm and 2.40 mm blades land on whole layers.
    proj_template = dict(
        proj_template,
        print_settings_id="OmniWall 0.10 Satin PETG @BBL A1",
        layer_height="0.10",
        initial_layer_print_height="0.20",
        outer_wall_speed=["45"],
        top_surface_speed=["35"],
        inner_wall_speed=["120"],
        default_acceleration=["4000"],
        outer_wall_acceleration=["1200"],
        top_surface_acceleration=["1000"],
        top_surface_pattern="monotonicline",
        reduce_crossing_wall="1",
    )
    print("\n=== Plate Layout Bounds & Clearance Check (256x256 mm bed) ===")
    for out_path, title, specs, default_meta in outputs:
        boxes: List[Tuple[str, Tuple[float, float, float, float, float, float]]] = []
        for spec in specs:
            xs = [v[0] for v in spec.mesh.verts]
            ys = [v[1] for v in spec.mesh.verts]
            zs = [v[2] for v in spec.mesh.verts]
            x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
            for px, py, pz in spec.placements:
                b = (px + x0, px + x1, py + y0, py + y1, pz + z0, pz + z1)
                assert b[0] >= 3.99 and b[1] <= 252.01, f"{out_path}: {spec.name} X out of bounds {b}"
                assert b[2] >= 3.99 and b[3] <= 252.01, f"{out_path}: {spec.name} Y out of bounds {b}"
                assert abs(b[4]) < 1e-4, f"{out_path}: {spec.name} Z_min != 0 ({b[4]})"
                boxes.append((spec.name, b))
        min_gap = float("inf")
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                n1, a = boxes[i]
                n2, b = boxes[j]
                dx = max(0.0, max(a[0] - b[1], b[0] - a[1]))
                dy = max(0.0, max(a[2] - b[3], b[2] - a[3]))
                gap = math.hypot(dx, dy)
                min_gap = min(min_gap, gap)
                assert gap >= min_gap_mm - 1e-3, f"{out_path}: {n1} and {n2} gap={gap:.2f} mm < {min_gap_mm}"
        write_3mf(out_path, title, specs, proj_template, default_meta)
        gap_msg = f", min_gap={min_gap:.1f} mm" if len(boxes) > 1 else ""
        print(f"  WROTE {os.path.relpath(out_path, REPO_ROOT)} ({len(boxes)} part(s){gap_msg})")
