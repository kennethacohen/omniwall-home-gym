#!/usr/bin/env python3
"""OmniSlot v2 REP Barbell Jack (Genesis) Pair — Fit-Verification Build.

Default dimensions assume a centered flare with level shoulders:
  depth = 2.5 in (63.5 mm), width = 7.5 in (190.5 mm), flare = 13.0 cm (130 mm).
NOTE: Treat default geometry as fit-verification until confirmed against your
specific barbell jack. Pass custom measurements via CLI if yours differs.
"""

from __future__ import annotations

import argparse
from math import isfinite
import os
from pathlib import Path
import sys
from typing import Optional, Tuple

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import build_low_hangers as shelf  # noqa: E402
import omniwall_base as base  # noqa: E402

DEFAULT_DEPTH = 2.5 * 25.4
DEFAULT_WIDTH = 7.5 * 25.4
DEFAULT_FLARE = 13.0 * 10.0
DEFAULT_SHOULDER = (DEFAULT_WIDTH - DEFAULT_FLARE) / 2.0
DEFAULT_PATCHES = ((0.0, DEFAULT_SHOULDER), (DEFAULT_WIDTH - DEFAULT_SHOULDER, DEFAULT_WIDTH))


def spacing(left: Tuple[float, float], right: Tuple[float, float]) -> Tuple[int, float, float]:
    a, b = left
    c, d = right
    if not all(map(isfinite, [a, b, c, d])) or not 0 <= a < b < c < d:
        raise ValueError("Expected two ordered, separate patches from one datum")
    options = []
    for n in range(2, 31):
        lo = max(a, c - n * 25.4) + 10
        hi = min(b, d - n * 25.4) - 10
        if hi >= lo:
            options.append((hi - lo, n, (lo + hi) / 2))
    if not options:
        raise ValueError("No two full seats fit the slot grid. Use offset arms or a fork.")
    _, n, x = max(options)
    return n, x, x + n * 25.4


def build_pair(
    depth: float,
    left: Tuple[float, float],
    right: Tuple[float, float],
    plate_out: Optional[Path] = None,
    individual_out: Optional[Path] = None,
    stl_out: Optional[Path] = None,
    kind: str = "jack",
) -> Tuple[base.MeshBuilder, float, float]:
    n, x1, x2 = spacing(left, right)
    core, ym, zm = shelf.build(kind, depth + 3, n, 20, 22)
    for v in core.verts:
        _, h, z = base.core_to_wall(v, ym, zm)
        if h > -5.999 and 25.5 <= z <= 25.5 + depth:
            raise ValueError("Foot interferes during insertion")
    print(f"Centers from left end: {x1:.2f}, {x2:.2f} mm. Pitch: {n} intervals.")

    # Verify seat thickness at the front edge of the flat landing.
    station = 22 + depth + 3 + 2
    edge = sorted(
        (z, y)
        for x, y, z in (base.core_to_wall(v, ym, zm) for v in core.verts)
        if abs(x - (base.CORE_HALF_W - base.CORE_CHAMFER)) < 1e-5 and y < -6.001
    )
    bottom = next(
        y + (station - z) * (h - y) / (d - z)
        for (z, y), (d, h) in zip(edge, edge[1:])
        if z <= station < d
    )
    seat_thick = -6 - bottom
    print(f"  OK  Seat thickness at {station:.1f} mm: {seat_thick:.3f} mm")
    assert seat_thick >= 10.0

    if stl_out:
        base.write_binary_stl(stl_out, core, "rep_barbell_jack_core", z_shift=base.CORE_HALF_W)
        print(f"  WROTE models/stl/{stl_out.name}")

    if plate_out or individual_out:
        cfg = base.build_a1_petg_project_settings()
        cheek = base.build_anchor_cheek_left()
        wedge = base.build_horizontal_wedge_bolt(base.WEDGE_BLADE_STD)
        jobs = []
        if individual_out:
            jobs.append((
                str(individual_out),
                "OmniSlot v2 - REP Barbell Jack Core (Single Seat, Fit-Verification Build)",
                [base.ObjectSpec("rep_barbell_jack_core", core, base.peg_meta(), [(128.0, 128.0, base.CORE_HALF_W)])],
                base.peg_meta(),
            ))
        if plate_out:
            parts = []
            for i, x in enumerate((68.0, 188.0), 1):
                for label, mesh, y, h, meta_fn in [
                    ("seat", core, 186.0, base.CORE_HALF_W, base.peg_meta),
                    ("cheek_L", cheek, 105.0, base.CHEEK_MZ_HALF, base.peg_meta),
                    ("cheek_R", cheek.mirrored_x(), 70.0, base.CHEEK_MZ_HALF, base.peg_meta),
                    ("wedge_260", wedge, 35.0, base.WEDGE_MZ_HALF, base.pin_meta),
                ]:
                    parts.append(base.ObjectSpec(f"{kind}_{i}_{label}", mesh, meta_fn(), [(x, y, h)]))
            jobs.append((
                str(plate_out),
                "OmniSlot v2 - REP Barbell Jack (Genesis) Pair (Fit-Verification Build)",
                parts,
                base.peg_meta(),
            ))
        base.check_and_write_3mfs(jobs, cfg, min_gap_mm=12.0)
    return core, ym, zm


def main() -> None:
    base.INDIVIDUAL_DIR.mkdir(parents=True, exist_ok=True)
    base.PLATES_DIR.mkdir(parents=True, exist_ok=True)
    base.STL_DIR.mkdir(parents=True, exist_ok=True)

    print("\n=== OmniSlot v2 REP Barbell Jack (Genesis) Pair Validation ===")
    n, a, b = spacing(*DEFAULT_PATCHES)
    assert n == 6 and min(DEFAULT_SHOULDER - a, b - DEFAULT_WIDTH + DEFAULT_SHOULDER) - 8 >= 3
    build_pair(
        DEFAULT_DEPTH,
        DEFAULT_PATCHES[0],
        DEFAULT_PATCHES[1],
        plate_out=base.PLATES_DIR / "rep_barbell_jack_pair.3mf",
        individual_out=base.INDIVIDUAL_DIR / "rep_barbell_jack_core.3mf",
        stl_out=base.STL_DIR / "rep_barbell_jack_core.stl",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--depth", type=float, default=None, help="landing depth in mm (omit to regenerate default pair)")
    p.add_argument("--left", type=float, nargs=2, metavar=("START", "END"), default=None)
    p.add_argument("--right", type=float, nargs=2, metavar=("START", "END"), default=None)
    p.add_argument("--output", type=Path, default=None)
    args = p.parse_args()
    if args.depth is None and args.left is None and args.right is None and args.output is None:
        main()
    else:
        if args.depth is None or args.left is None or args.right is None:
            p.error("--depth, --left, and --right must all be provided together")
        build_pair(args.depth, tuple(args.left), tuple(args.right), plate_out=args.output)
