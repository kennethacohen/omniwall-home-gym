#!/usr/bin/env python3
"""OmniSlot v2 Heavy-Duty 3-Row Mount for Bells of Steel Glute Roller.

Orientation note:
  Both roller cores are exported rotated 180 deg around X (det=+1) so the flat
  pocketed shank sits dead flush on the build plate (Z=0) and all three tenon
  pockets print cleanly support-free. The 3.2 mm arm offset rises upward, so
  build-plate-only supports (normal(auto), 35 deg threshold) are enabled ONLY
  on the two roller cores. Anchor cheeks and wedges print with zero supports.
"""

from __future__ import annotations

import os
import sys
from typing import Dict, Tuple

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_low_hangers as shelf  # noqa: E402
import omniwall_base as base  # noqa: E402

CHANNEL, GAP, PLATE, WHEEL = 85, 23, 45, 63
SPAN = 2 * 25.4
RELIEF = CHANNEL / 2 + GAP / 2 - SPAN  # 3.2 mm outward offset


def offset_arm(core: base.MeshBuilder, zm: float) -> base.MeshBuilder:
    """Split facets at both ends of the 3.2 mm offset taper, leaving pockets untouched."""
    result = base.MeshBuilder()

    def clip(poly, d, sign):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if sign * (a[1] - d) >= 0:
                out.append(a)
            if (a[1] - d) * (b[1] - d) < 0:
                u, v = sorted((a, b))
                f = (d - u[1]) / (v[1] - u[1])
                out.append(tuple(x + f * (y - x) for x, y in zip(u, v)))
        return out

    def vertex(v):
        x, y, z = v
        f = max(0, min(1, (y + zm - 12.5) / 7))
        return result.v(x, y, z - RELIEF * f)

    for tri in core.tris:
        faces = [[core.verts[i] for i in tri]]
        for d in (12.5 - zm, 19.5 - zm):
            faces = [cut for face in faces for sign in (-1, 1) if len(cut := clip(face, d, sign)) >= 3]
        for face in faces:
            ids = list(map(vertex, face))
            for i in range(1, len(ids) - 1):
                result.tri(ids[0], ids[i], ids[i + 1])
    return result


def build_glute_roller() -> Tuple[base.MeshBuilder, base.MeshBuilder, base.MeshBuilder, base.MeshBuilder, Dict[str, float]]:
    raw, y, z = shelf.build("roller", PLATE + 3, 4, GAP, 22, rows=3)
    core = offset_arm(raw, z)
    cheek = base.build_anchor_cheek_left(3)
    wedge = base.build_horizontal_wedge_bolt(base.WEDGE_BLADE_STD)
    base.verify_base_and_core(
        raw, y, z, cheek, cheek.mirrored_x(), wedge,
        base.build_horizontal_wedge_bolt(base.WEDGE_BLADE_TIGHT, 1),
        rows=3, core_label="roller_shank",
    )
    core.validate("glute_roller_left_raw")
    # Confirm zero changes to the mating shank and all three tenon pockets.
    assert set(v for v in raw.verts if v[1] + z <= 12.00001) <= set(core.verts)
    right = core.mirrored_x()
    right.validate("glute_roller_right_raw")

    center = 25.5 + PLATE / 2
    assert center - WHEEL / 2 > 3
    margin = min(SPAN - 8 + RELIEF - CHANNEL / 2, CHANNEL / 2 + GAP - SPAN - 8 - RELIEF)
    assert margin >= 2
    for v in core.verts:
        x, h, d = base.core_to_wall(v, y, z)
        if d >= 19.49999:
            assert CHANNEL / 2 + margin - 1e-5 <= SPAN - x <= CHANNEL / 2 + GAP - margin + 1e-5
        if center - PLATE / 2 <= d <= center + PLATE / 2:
            assert h <= -5.999

    # Rotate 180 deg around X (det=+1) so the pocketed shank sits flat on Z=0
    # and the 3.2 mm stepped offset rises upward (eliminating unsupported pockets).
    left_print = core.rotated_x_180()
    right_print = right.rotated_x_180()
    left_print.validate("glute_roller_left_core")
    right_print.validate("glute_roller_right_core")
    for label, mesh in (("glute_roller_left_core", left_print), ("glute_roller_right_core", right_print)):
        z_min = min(v[2] for v in mesh.verts)
        z_max = max(v[2] for v in mesh.verts)
        assert abs(z_min + base.CORE_HALF_W) < 1e-4, f"{label}: z_min={z_min} != -8.0"
        assert abs(z_max - (base.CORE_HALF_W + RELIEF)) < 1e-4, f"{label}: z_max={z_max} != 11.2"

    meta = {
        "channel": CHANNEL,
        "gap": GAP,
        "plate": PLATE,
        "wheel": WHEEL,
        "rail": 25,
        "span": SPAN,
        "relief": round(RELIEF, 2),
        "center": center,
        "margin": round(margin, 2),
    }
    return left_print, right_print, cheek, wedge, meta


def main() -> None:
    base.INDIVIDUAL_DIR.mkdir(parents=True, exist_ok=True)
    base.PLATES_DIR.mkdir(parents=True, exist_ok=True)
    base.STL_DIR.mkdir(parents=True, exist_ok=True)

    print("\n=== OmniSlot v2 Bells of Steel Glute Roller (3-Row) Validation ===")
    left_print, right_print, cheek, wedge, meta = build_glute_roller()
    print(f"  OK  Bed-facing pocket orientation verified (relief={meta['relief']:.1f} mm upward, margin={meta['margin']:.2f} mm)")

    def arm_meta() -> dict:
        return dict(base.peg_meta(), enable_support="1", wall_loops="8", sparse_infill_density="60%")

    cfg = base.build_a1_petg_project_settings()
    cfg.update(
        enable_support="1",
        support_type="normal(auto)",
        support_on_build_plate_only="1",
        support_threshold_angle="35",
        support_interface_top_layers="3",
        filament_ids=["GFG99"],
        filament_colour=["#000000"],
    )

    indiv_outputs = []
    for stem, title, mesh in [
        ("glute_roller_left_core", "OmniSlot v2 - Glute Roller 3-Row Left Core (Bed-Facing Pockets)", left_print),
        ("glute_roller_right_core", "OmniSlot v2 - Glute Roller 3-Row Right Core (Bed-Facing Pockets)", right_print),
    ]:
        base.write_binary_stl(base.STL_DIR / f"{stem}.stl", mesh, stem, z_shift=base.CORE_HALF_W)
        print(f"  WROTE models/stl/{stem}.stl")
        indiv_outputs.append((
            str(base.INDIVIDUAL_DIR / f"{stem}.3mf"),
            title,
            [base.ObjectSpec(stem, mesh, arm_meta(), [(128.0, 128.0, base.CORE_HALF_W)])],
            arm_meta(),
        ))

    plate_parts = []
    for side, x, arm in [("left", 68.0, left_print), ("right", 188.0, right_print)]:
        for label, mesh, pos, h, meta_fn in [
            ("core", arm, 186.0, base.CORE_HALF_W, arm_meta),
            ("cheek_3row_L", cheek, 105.0, base.CHEEK_MZ_HALF, base.peg_meta),
            ("cheek_3row_R", cheek.mirrored_x(), 70.0, base.CHEEK_MZ_HALF, base.peg_meta),
            ("wedge_260", wedge, 35.0, base.WEDGE_MZ_HALF, base.pin_meta),
        ]:
            plate_parts.append(base.ObjectSpec(f"roller_{side}_{label}", mesh, meta_fn(), [(x, pos, h)]))

    plate_default = dict(base.peg_meta(), enable_support="1")
    base.check_and_write_3mfs(
        indiv_outputs + [(
            str(base.PLATES_DIR / "glute_roller_3row_pair.3mf"),
            "OmniSlot v2 - Bells of Steel Glute Roller 3-Row Mount Pair (Bed-Facing Pockets)",
            plate_parts,
            plate_default,
        )],
        cfg,
        min_gap_mm=12.0,
    )


if __name__ == "__main__":
    main()
