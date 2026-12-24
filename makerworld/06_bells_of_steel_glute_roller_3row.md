# Listing 06 — OmniWall Bells of Steel Glute Roller Mount

- **Title:** `OmniWall Bells of Steel Glute Roller Mount`
- **Subtitle:** `12-hook heavy-duty pair with bed-facing pockets, 8-wall PETG cores, and zero metal hardware`
- **Category:** `Sport & Outdoor` → `Fitness`
- **License:** `CC BY-SA 4.0`
- **Tags:** `omniwall`, `bells of steel`, `glute roller`, `nordic`, `home gym`, `heavy duty`, `petg`, `3-row`, `no hardware`, `modular`

## Photos to Upload (`docs/photos/`)
1. `docs/photos/glute_roller_loaded.jpg` *(cover)*
2. `docs/photos/omniwall_home_gym_overview.jpg`
3. `docs/photos/lat_bar_unloaded.jpg`

## 3D Model Images (`docs/renders/`)
1. `docs/renders/06_glute_roller_assembled_3d.png`
2. `docs/renders/06_glute_roller_exploded_3d.png`

## Files to Upload
- **Primary Print Profile (`.gcode.3mf`, 8 parts):** `makerworld/sliced_profiles/glute_roller_3row_pair.gcode.3mf` (source: `models/plates/glute_roller_3row_pair.3mf`)
- **Raw Model Files:**
  - `models/stl/glute_roller_left_core.stl` · `models/individual/glute_roller_left_core.3mf`
  - `models/stl/glute_roller_right_core.stl` · `models/individual/glute_roller_right_core.3mf`
  - (Pairs with 3-row cheeks `03`/`04` and `2.60 mm` wedge `05` from Listing 01)

## Print Profile Settings
- **Material:** Generic PETG (`GFG99`, dried before printing)
- **Layer height:** `0.10 mm` (`0.20 mm` first layer)
- **Walls / Infill:**
  - **Roller cores (L & R):** **`8` wall loops, `60%` gyroid infill** (`59.45 cm³` each)
  - **3-row anchor cheeks:** `6` wall loops, `40%` gyroid infill (`9.99 cm³` each)
  - **Wedge-bolts:** `4` wall loops, `100%` aligned rectilinear infill
- **Supports:** **Build-plate-only supports ON (`normal(auto)`, `35°` threshold, `3` top interface layers) for the two roller cores ONLY.** Both cores are oriented with the flat pocketed shank directly on `Z=0` so all three tenon pockets print cleanly support-free while only the `3.2 mm` stepped outward offset is supported. Anchor cheeks and wedges print with **zero supports**.

## Ready-to-Paste Description

Part of the **OmniWall Home Gym Mounts** Collection! Uses the heavy-duty **3-row** variant of the same universal anchor cheeks and `8.30°` horizontal cam-clamp wedge-bolt.

Wall-mounted and verified for the **Bells of Steel Glute Roller** (`85 mm` channel, `23 mm` gap, `45 mm` upper plate, `63 mm` wheel clearance, `101.6 mm` / `4"` mount spacing, `3.2 mm` outward offset):
- **12 OmniWall hooks total (`6` per side)** spread cantilever load across 3 vertical slot rows per cheek.
- **Bed-facing pocket orientation:** each roller core prints flat on its pocketed shank (`Z=0`) so all three `1.000"`-pitch tenon pockets stay crisp and support-free for reliable cheek seating.
- **Reinforced `8`-wall / `60%` gyroid cores** with zero screws or round-hole pins.

Full pure-Python CAD source: https://github.com/kennethacohen/omniwall-home-gym

## Assembly Steps
1. Remove the thin build-plate-only support under the `3.2 mm` arm offset on both roller cores and inspect the flat pocketed faces.
2. Snap one Left and one Right **3-row** anchor cheek into each core (`3` tenons per cheek).
3. Mount Left and Right assemblies **`4"` (`101.6 mm`) center-to-center** on the OmniWall panel and drive a `2.60 mm` wedge-bolt right through each top horizontal slot until flush.

*Safety note: Always test-load low over padding before mounting heavy gym attachments.*
