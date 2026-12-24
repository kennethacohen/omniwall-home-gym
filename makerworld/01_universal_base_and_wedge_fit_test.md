# Listing 01 — OmniWall Modular Mounting Base & Wedge Fit Test

- **Title:** `OmniWall Modular Mounting Base & Wedge Fit Test`
- **Subtitle:** `Tool-free, screw-free, pin-free modular anchor system for 18-ga OmniWall panels — test your powder-coat fit first!`
- **Category:** `Sport & Outdoor` → `Fitness`
- **License:** `CC BY-SA 4.0`
- **Tags:** `omniwall`, `home gym`, `gym storage`, `pegboard`, `petg`, `modular`, `zero hardware`, `no supports`, `wedge lock`, `fit test`

## Photos to Upload (`docs/photos/`)
1. `docs/photos/omniwall_home_gym_overview.jpg` *(cover)*
2. `docs/photos/d_ring_hook_unloaded.jpg`
3. `docs/photos/darko_shorty_unloaded.jpg`

## 3D Model Images (`docs/renders/`)
1. `docs/renders/01_base_kit_3d.png`
2. `docs/renders/01_base_hooks_rear_3d.png`

## Files to Upload
- **Primary Print Profile (`.gcode.3mf`):** `makerworld/sliced_profiles/wedge_fit_test_pair.gcode.3mf` (source: `models/plates/wedge_fit_test_pair.3mf`)
- **Raw Model Files (`.stl` / `.3mf`):**
  - `models/stl/01_anchor_cheek_2row_left.stl` / `models/individual/01_anchor_cheek_2row_left.3mf`
  - `models/stl/02_anchor_cheek_2row_right.stl` / `models/individual/02_anchor_cheek_2row_right.3mf`
  - `models/stl/03_anchor_cheek_3row_left.stl` / `models/individual/03_anchor_cheek_3row_left.3mf`
  - `models/stl/04_anchor_cheek_3row_right.stl` / `models/individual/04_anchor_cheek_3row_right.3mf`
  - `models/stl/05_wedge_bolt_260_standard.stl` / `models/individual/05_wedge_bolt_260_standard.3mf`
  - `models/stl/06_wedge_bolt_240_tight_1dot.stl` / `models/individual/06_wedge_bolt_240_tight_1dot.3mf`

## Print Profile Settings
- **Material:** Generic PETG (`GFG99`) — avoid PLA for loaded gym mounts
- **Layer height:** `0.10 mm` (`0.20 mm` first layer) — both `2.60 mm` and `2.40 mm` wedge blades land on exact whole layers
- **Walls / Infill:** Cheeks: `6` walls, `40%` gyroid · Wedge-bolts: `4` walls, `100%` aligned rectilinear
- **Supports:** None (`0`)

## Ready-to-Paste Description

Part of the **OmniWall Home Gym Mounts** Collection! Every attachment in the collection uses these exact same universal anchor cheeks and horizontal cam-clamp wedge-bolts.

This is a **zero-pin, zero-screw, zero-support** modular mounting system designed for **18-gauge (`1.20–1.70 mm` powder-coated) OmniWall** steel panels with `1.000"` (`25.4 mm`) slot spacing.

Instead of fragile round-hole pegboard pins or screws, every mount in the collection uses:
- **Twin flat-printed anchor cheeks** (`2-row` = 4 V-hooks, `3-row` = 6 V-hooks) with continuous PETG perimeters along the load path
- **An `8.30°` horizontal cam-clamp wedge-bolt** that slides through the top horizontal OmniWall slot (`Y = +38.10 mm`) to pull the mount dead flush with zero wobble

Use this **Wedge Fit Test** to check whether your panel's powder coat prefers the standard **`2.60 mm`** wedge (no dot) or the tight-coat **`2.40 mm`** wedge (`1` recessed tactile dot on the face).

The 2-row and 3-row cheeks + wedges are also provided individually for building custom attachments — full pure-Python stdlib CAD source is available on GitHub: https://github.com/kennethacohen/omniwall-home-gym

## Assembly Steps
1. Snap one Left and one Right anchor cheek into any attachment core's `1.000"`-pitch pockets.
2. Hook all vertical V-hooks into adjacent OmniWall vertical slot columns and drop fully onto the slot bottoms.
3. Insert the wedge-bolt from the left through the top H-slot and slide right until firm and flush.
