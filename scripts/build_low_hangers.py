#!/usr/bin/env python3
"""Paired drop-in shelves for OmniSlot v2. All dimensions in mm.

Jack: broad foot up, handle down. Frame: end plate up, one shelf per rail gap.
Both need flat steel landing strips. Verify strength and balance separately.
"""

from __future__ import annotations

import argparse
from math import cos, pi, sin
import os
from pathlib import Path
import sys
from typing import Tuple

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import omniwall_base as base  # noqa: E402


def build(kind: str, depth: float, pitch: int, strip: float, rear: float, rows: int = 2) -> Tuple[base.MeshBuilder, float, float]:
    # rear = required panel-to-bearing clearance including protrusions
    if not (5 <= depth <= 75 and 20 <= rear <= 55 and strip >= 20 and 2 <= pitch <= 30 and pitch == int(pitch)):
        raise ValueError("Check depth, rear clearance, strip width or slot pitch")
    front = rear + depth + 4
    path = base.cubic_bezier((26, 12), (20, 12), (20, rear), (12, rear), 20)
    path += [(-4, rear)]
    for z, start in [(rear + 2, 1.5 * pi), (front - 2, pi)]:
        for i in range(25):
            a = start - i * pi / 48
            path.append((-4 + 2 * cos(a), z + 2 * sin(a)))
    path += base.arc_ccw(6, front + 6, 6, -pi / 2, pi / 2, 32)
    control = rear + 0.70 * (front - rear) if kind in ("jack", "roller") else rear
    bottom = base.cheek_y_bot(rows)
    path += base.cubic_bezier(
        (6, front + 12),
        (-22 if rows == 2 else -30, front + 12),
        (bottom + 2, control),
        (bottom, 12),
        32,
    )[1:]
    core, y, z = base.build_modular_core(base.dedup_open(path), label=kind, rows=rows)
    left = base.build_anchor_cheek_left(rows)
    common = [
        left,
        left.mirrored_x(),
        base.build_horizontal_wedge_bolt(base.WEDGE_BLADE_STD),
        base.build_horizontal_wedge_bolt(base.WEDGE_BLADE_TIGHT, 1),
    ]
    base.verify_base_and_core(core, y, z, *common, core_label=kind, rows=rows)
    print(f"Mount centers {pitch * 25.4:.1f} mm apart. Verify both 20 mm clear strips at this spacing.")
    return core, y, z


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=["jack", "frame"])
    p.add_argument("depth", type=float, help="front-to-back landing depth including obstructions at lip height")
    p.add_argument("pitch", type=int, help="horizontal spacing in whole 1-inch intervals")
    p.add_argument("strip", type=float, help="narrowest centered clear strip width")
    p.add_argument("rear", type=float, help="panel to rear edge of landing, including clearance")
    p.add_argument("--output", type=Path, help="optional single core 3MF (print two per pair)")
    args = vars(p.parse_args())
    out = args.pop("output")
    core, _, _ = build(**args)
    if out:
        cfg = base.build_a1_petg_project_settings()
        name = args["kind"] + "_shelf"
        obj = base.ObjectSpec(name, core, base.peg_meta(), [(128.0, 128.0, base.CORE_HALF_W)])
        base.check_and_write_3mfs([(str(out), name, [obj], base.peg_meta())], cfg)
