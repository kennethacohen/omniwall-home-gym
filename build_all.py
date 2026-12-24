#!/usr/bin/env python3
"""Rebuild all OmniWall Home Gym .3MF plates, individual .3MF parts, and binary .STLs.

Uses Python 3 standard library only. No pip packages or external slicers required.
"""

from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_bar_hooks  # noqa: E402
import build_carabiner_hook  # noqa: E402
import build_d_ring_hook  # noqa: E402
import build_glute_roller  # noqa: E402
import build_rep_jack  # noqa: E402


def main() -> None:
    build_d_ring_hook.main()
    build_carabiner_hook.main()
    build_bar_hooks.main()
    build_glute_roller.main()
    build_rep_jack.main()

    plates = sorted((REPO_ROOT / "models" / "plates").glob("*.3mf"))
    individuals = sorted((REPO_ROOT / "models" / "individual").glob("*.3mf"))
    stls = sorted((REPO_ROOT / "models" / "stl").glob("*.stl"))

    print("\n=== OmniWall Home Gym Build Manifest ===")
    print(f"  Plates (.3mf):      {len(plates)}")
    for p in plates:
        print(f"    - models/plates/{p.name}")
    print(f"  Individual (.3mf):  {len(individuals)}")
    for p in individuals:
        print(f"    - models/individual/{p.name}")
    print(f"  Flat STLs (.stl):   {len(stls)}")
    for p in stls:
        print(f"    - models/stl/{p.name}")


if __name__ == "__main__":
    main()
