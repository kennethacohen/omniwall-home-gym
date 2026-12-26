# Listing 01 — OmniWall Modular Mounting Base & Wedge Fit Test

- **Title:** `OmniWall Modular Mounting Base & Wedge Fit Test`
- **Subtitle:** `Tool-free, screw-free, pin-free modular anchor system for 18-ga OmniWall panels — test your powder-coat fit first`
- **Category:** `Sport & Outdoor` → `Fitness`
- **License:** `CC BY-SA 4.0`
- **Tags:** `omniwall`, `home gym`, `gym storage`, `pegboard`, `petg`, `modular`, `zero hardware`, `no supports`, `wedge lock`, `fit test`

## Photos to Upload (`docs/photos/`)
- **Cover (4:3 & 3:4):** `docs/photos/d_ring_hook_unloaded.jpg`
- **Real life photos (3):**
  1. `docs/photos/base_wedge_closeup.jpg`
  2. `docs/photos/darko_shorty_unloaded.jpg`
  3. `docs/photos/lat_bar_unloaded.jpg`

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

If you're printing any of the mounts from the [OmniWall Home Gym Mounts](https://makerworld.com/en/collections/45473017-omniwall-home-gym-mounts) collection, start here. This is a quick 30-minute test print with both wedge sizes so you can see which one fits your panel's powder coat best before printing a full rack of hooks.

Everything in the collection mounts the same way: two side cheeks snap onto the hook body, hook into the OmniWall slots, and lock tight with a sliding top wedge. No screws, no fragile pegboard pins, and no supports.

The plate includes the standard 2.60 mm wedge and a slightly thinner 2.40 mm version (marked with a small dot on the front) in case your panel has thicker paint. I've also included the individual 2-row and 3-row cheeks and wedges as raw STLs if you want to design your own attachments. Print in PETG rather than PLA so the hooks hold up under weight.

Source files and code: [github.com/kennethacohen/omniwall-home-gym](https://github.com/kennethacohen/omniwall-home-gym)
