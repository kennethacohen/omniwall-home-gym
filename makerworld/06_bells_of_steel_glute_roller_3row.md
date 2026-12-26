# Listing 06 — OmniWall Bells of Steel Glute Roller Mount

- **Title:** `OmniWall Bells of Steel Glute Roller Mount`
- **Subtitle:** `12-hook heavy-duty pair with bed-facing pockets, 8-wall PETG cores, and zero metal hardware`
- **Category:** `Sport & Outdoor` → `Fitness`
- **License:** `CC BY-SA 4.0`
- **Tags:** `omniwall`, `bells of steel`, `glute roller`, `nordic`, `home gym`, `heavy duty`, `petg`, `3-row`, `no hardware`, `modular`

## Photos to Upload (`docs/photos/`)
- **Cover (4:3 & 3:4):** `docs/photos/glute_roller_front_clean.jpg`
- **Real life photos (3):**
  1. `docs/photos/glute_roller_side_angle.jpg`
  2. `docs/photos/glute_roller_mount_closeup.jpg`
  3. `docs/photos/glute_roller_loaded.jpg`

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

Heavy-duty wall hangers sized for the Bells of Steel Glute Roller. Because the roller is heavier than typical cable handles, these use taller 3-row cheeks (6 hooks per side) and thicker PETG walls so the weight spreads cleanly across the panel without needing screws.

Space the left and right mounts 4 inches apart center-to-center on your OmniWall, then lock both in with the top wedges.

Printing note: unlike the smaller hooks in the collection, the two main roller arms need build-plate-only supports under their stepped side offset (already set up in the print profile). The cheeks and wedges still print support-free. Use dry PETG and test-load low over padding before hanging it at full height.

See the rest of the [OmniWall Home Gym Mounts](https://makerworld.com/en/collections/45473017-omniwall-home-gym-mounts) collection or grab the CAD files on [GitHub](https://github.com/kennethacohen/omniwall-home-gym).
