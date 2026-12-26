# OmniWall Home Gym Mounts

A **slot-only, zero-hardware, 3D-printable PETG storage system** built specifically for **18-gauge (`~1.20–1.70 mm` powder-coated) OmniWall** steel panels with `1.000"` (`25.4 mm`) vertical/horizontal slot spacing.

![Modular mounts installed on an OmniWall home gym panel](docs/photos/omniwall_home_gym_overview.jpg)

Every mount in this collection shares the same universal OmniWall interlocking interface:

- **Zero round-hole pins** — avoids the tight tolerance failures and snapping prongs of printed pegboard pins.
- **Zero metal fasteners** — no screws, bolts, nuts, or heat-set inserts.
- **Zero supports** on all 2-row mounts (and flat bed-facing tenon pockets on the heavy-duty 3-row Glute Roller cores).
- **Continuous-filament flat-printed strength** — every hook, tenon, pocket, and load-bearing arm prints flat on its side so continuous PETG perimeters run straight through the load path.
- **Self-locking `8.30°` horizontal cam-clamp wedge-bolt** — slides horizontally across the top OmniWall H-slot (`Y = +38.10 mm`) to pull the mount dead flush against `1.20–1.70 mm` coated steel with zero rock or rattle.
- **100% pure Python 3 stdlib CAD** — regenerate every `.3mf` plate, individual `.3mf`, and flat-on-bed binary `.stl` with zero `pip` installs or external CAD licenses.

---

## Wall-Mounted Photo Gallery

| 5-Carabiner Hook (DIN 5299C) | Dual-Bay D-Ring / Cable Attachment Hook |
| :---: | :---: |
| ![5-Carabiner Hook loaded with 5 snap hooks](docs/photos/carabiner_hook_loaded_5x.jpg) | ![Dual-Bay D-Ring Hook loaded with D-handles](docs/photos/d_ring_hook_loaded.jpg) |
| **Darko Shorty/Longy Bar Cradles (Left & Right)** | **Lat Pulldown Bar Cradles** |
| ![Darko Shorty/Longy bar seated in arched OmniWall cradles](docs/photos/darko_shorty_loaded.jpg) | ![Lat pulldown bar seated in OmniWall cradles](docs/photos/lat_bar_loaded.jpg) |
| **Bells of Steel Glute Roller (3-Row Heavy-Duty)** | **REP × Kleva Genesis Barbell Jack Pair** |
| ![Bells of Steel Glute Roller on 3-row OmniWall mounts](docs/photos/glute_roller_loaded.jpg) | ![REP x Kleva Genesis Barbell Jack on OmniWall shelves](docs/photos/rep_genesis_jack_loaded.jpg) |

---

## 3D CAD Renders (Assembled & Exploded Views)

Exact studio renders generated directly from the watertight pure-Python CAD geometry (`Dark Charcoal` = core arm, `Blue` = anchor cheeks, `Amber` = `2.60 mm` standard wedge, `Teal` = `2.40 mm` 1-dot tight-coat wedge):

| Model | Assembled / Overview View | Exploded / Rear View |
| :--- | :---: | :---: |
| **Universal Mounting Base & Wedge Fit Test** | ![Base kit 3D render](docs/renders/01_base_kit_3d.png) | ![Base kit rear hooks 3D render](docs/renders/01_base_hooks_rear_3d.png) |
| **Dual D-Ring & Cable Attachment Hook** | ![Dual D-ring assembled 3D render](docs/renders/02_d_ring_assembled_3d.png) | ![Dual D-ring exploded 3D render](docs/renders/02_d_ring_exploded_3d.png) |
| **5-Carabiner Hook (DIN 5299C)** | ![5-Carabiner hook assembled 3D render](docs/renders/03_carabiner_assembled_3d.png) | ![5-Carabiner hook exploded 3D render](docs/renders/03_carabiner_exploded_3d.png) |
| **Lat Pulldown Bar Holder Pair** | ![Lat bar holder pair assembled 3D render](docs/renders/04_lat_bar_assembled_3d.png) | ![Lat bar holder exploded 3D render](docs/renders/04_lat_bar_exploded_3d.png) |
| **Darko Shorty/Longy Bar Holder Pair** | ![Darko Shorty/Longy assembled 3D render](docs/renders/05_darko_shorty_longy_assembled_3d.png) | ![Darko Shorty/Longy exploded 3D render](docs/renders/05_darko_shorty_longy_exploded_3d.png) |
| **Bells of Steel Glute Roller Mount (3-Row)** | ![Glute Roller 3-row pair assembled 3D render](docs/renders/06_glute_roller_assembled_3d.png) | ![Glute Roller 3-row exploded 3D render](docs/renders/06_glute_roller_exploded_3d.png) |
| **REP × Kleva Genesis Barbell Jack Mount** | ![REP Genesis Jack pair assembled 3D render](docs/renders/07_rep_jack_assembled_3d.png) | ![REP Genesis Jack exploded 3D render](docs/renders/07_rep_jack_exploded_3d.png) |

---

## Model Catalog

All plates are laid out for a **256 × 256 mm** build plate (Bambu Lab A1 / P1S / X1C / A1-compatible) with embedded **Generic PETG (`GFG99`)** per-object strength overrides. Flat-on-bed binary `.stl` files are provided for PrusaSlicer, OrcaSlicer, Cura, or custom layouts.

| Attachment | Ready `.3mf` Plate(s) | Individual `.3mf` / `.stl` Parts | Specs & Notes |
| :--- | :--- | :--- | :--- |
| **Universal Base & Wedge Fit Test** | [wedge_fit_test_pair.3mf](models/plates/wedge_fit_test_pair.3mf) (2 parts) | Cheeks (2-row): [01 L](models/stl/01_anchor_cheek_2row_left.stl) · [02 R](models/stl/02_anchor_cheek_2row_right.stl) ([3mf L](models/individual/01_anchor_cheek_2row_left.3mf) / [R](models/individual/02_anchor_cheek_2row_right.3mf))<br>Cheeks (3-row): [03 L](models/stl/03_anchor_cheek_3row_left.stl) · [04 R](models/stl/04_anchor_cheek_3row_right.stl) ([3mf L](models/individual/03_anchor_cheek_3row_left.3mf) / [R](models/individual/04_anchor_cheek_3row_right.3mf))<br>Wedges: [05 2.60 mm](models/stl/05_wedge_bolt_260_standard.stl) · [06 2.40 mm 1-dot](models/stl/06_wedge_bolt_240_tight_1dot.stl) ([3mf 2.60](models/individual/05_wedge_bolt_260_standard.3mf) / [2.40](models/individual/06_wedge_bolt_240_tight_1dot.3mf)) | Shared across every attachment. `2-row` = 4× `2.60 mm` V-hooks (`7.26 cm³`/cheek); `3-row` = 6× V-hooks (`9.99 cm³`/cheek). Print the wedge fit test first to confirm `2.60 mm` vs `2.40 mm` (1 tactile dot) for your panel's powder coat. |
| **Dual-Bay D-Ring / Cable Attachment & Bar Hook** | [d_ring_dual_bay_hook.3mf](models/plates/d_ring_dual_bay_hook.3mf) (4 parts) | [d_ring_dual_bay_core.3mf](models/individual/d_ring_dual_bay_core.3mf) · [d_ring_dual_bay_core.stl](models/stl/d_ring_dual_bay_core.stl) | `92.5 mm` forward reach (`30.21 cm³` core). Bay 1 (`Z=29 mm`) holds a `Ø32 mm` Lat/Longy bar with `1.0 mm` backblock clearance (`13.0 mm` wall clearance), or hangs two `Ø32 mm` D-handles with a `4.0 mm` air gap (`Z=29` / `Z=65 mm`). Zero supports. |
| **5-Carabiner Hook (DIN 5299C)** | [carabiner_hook_single.3mf](models/plates/carabiner_hook_single.3mf) (5 parts incl. `2.40 mm` alt)<br>[carabiner_hook_pair.3mf](models/plates/carabiner_hook_pair.3mf) (9 parts = 2 mounts + spare `2.40 mm`) | [carabiner_hook_core.3mf](models/individual/carabiner_hook_core.3mf) · [carabiner_hook_core.stl](models/stl/carabiner_hook_core.stl) | `102.5 mm` reach (`41.37 cm³` core, `57.14 cm³` per 4-part mount). `16.0 mm` shank beveled down to an `11.2 mm` top crown (`2.40 mm` 45° chamfers) with 5 subtle `1.0 mm` circular-arc carabiner divots and `R=5.5 mm` nose. Zero supports. |
| **Lat Pulldown Bar Cradle Pair** | [lat_bar_cradle_pair.3mf](models/plates/lat_bar_cradle_pair.3mf) (8 parts)<br>[lat_and_shorty_combo_plate.3mf](models/plates/lat_and_shorty_combo_plate.3mf) (16-part combo) | [lat_bar_cradle_core.3mf](models/individual/lat_bar_cradle_core.3mf) · [lat_bar_cradle_core.stl](models/stl/lat_bar_cradle_core.stl) | Single-seat drop-in cradle (`71.0 mm` reach, `29.60 cm³`, `Ø38 mm` radius clearing `Ø32 mm` lat bars). Zero supports. |
| **Darko Shorty/Longy Bar Cradle Pair** | [darko_shorty_cradle_pair.3mf](models/plates/darko_shorty_cradle_pair.3mf) (8 parts)<br>[lat_and_shorty_combo_plate.3mf](models/plates/lat_and_shorty_combo_plate.3mf) (16-part combo) | [left.3mf](models/individual/darko_shorty_left_core.3mf) / [left.stl](models/stl/darko_shorty_left_core.stl) · [right.3mf](models/individual/darko_shorty_right_core.3mf) / [right.stl](models/stl/darko_shorty_right_core.stl) | Handed arched beds (`51.5 mm` reach, `26.43 cm³` each) matched to the Darko Shorty/Longy bar curvature. Install `left` on the left side and `right` on the right (facing the OmniWall). Zero supports. |
| **Bells of Steel Glute Roller (3-Row Heavy-Duty)** | [glute_roller_3row_pair.3mf](models/plates/glute_roller_3row_pair.3mf) (8 parts) | [left.3mf](models/individual/glute_roller_left_core.3mf) / [left.stl](models/stl/glute_roller_left_core.stl) · [right.3mf](models/individual/glute_roller_right_core.3mf) / [right.stl](models/stl/glute_roller_right_core.stl) | Heavy-duty **3-row** mount (`6` hooks per side = `12` total, `101.6 mm` / `4"` C-C spacing, `59.45 cm³`/core, `3.2 mm` outward offset). **Bed-facing pocket orientation:** pockets sit flat on `Z=0` support-free; build-plate-only supports (`normal(auto)`, `35°`) are enabled **only** under the `3.2 mm` stepped offset on the two roller cores. |
| **REP × Kleva Genesis Barbell Jack Pair** | [rep_barbell_jack_pair.3mf](models/plates/rep_barbell_jack_pair.3mf) (8 parts) | [rep_barbell_jack_core.3mf](models/individual/rep_barbell_jack_core.3mf) · [rep_barbell_jack_core.stl](models/stl/rep_barbell_jack_core.stl) | Paired drop-in shelves (`104.5 mm` reach, `38.11 cm³`/core, `152.4 mm` / `6"` C-C pitch, `10.08 mm` minimum seat thickness). Sized for `2.5"` landing depth, `7.5"` width, `13 cm` flare — pass custom dimensions via `scripts/build_rep_jack.py` for other jacks. Zero supports. |

---

## How the Modular Mounting System Works

1. **Universal `16.0 × 12.0 mm` Core Shank** — Every attachment core shares the same rounded rectangular pockets (`14.24 × 7.24 mm`, `R=1.60`, `2.38 mm` symmetric front/rear walls) on exact `1.000"` (`25.4 mm`) vertical pitch.
2. **Twin Anchor Cheeks (`2-row` or `3-row`)** — Left and right outer cheek plates carry integral `2.60 mm`-thick vertical-slot hooks (`1.70 → 1.45 mm` self-wedging steel clamp) and `14.00 × 7.00 mm` inner tenons (`0.12 mm/side` clearance) that snap into the core pockets from either side.
3. **Top Horizontal Cam-Clamp Wedge-Bolt** — Slides right (`+3.08` to `+6.51 mm` travel across `1.70` to `1.20 mm` steel) through the upper cheek tunnel and OmniWall horizontal slot (`Y = +38.10 mm`). The `8.30°` rear ramp pulls the hooks tight against the back of the steel panel with zero wiggle.

### Assembly & Installation

1. Press one **Left Anchor Cheek** and one **Right Anchor Cheek** into the mating pockets of your attachment core until the cheek plates sit flush against the `16.0 mm` core shank.
2. Hook all vertical V-hooks (`4` hooks for 2-row, `6` hooks for 3-row) into adjacent `1.000"`-spaced vertical OmniWall slot columns and let the assembly drop firmly onto the bottom of each slot.
3. Insert the **`2.60 mm` standard wedge-bolt** into the left side of the top horizontal channel, passing the rear blade through the horizontal OmniWall slot (`Y = +38.10 mm`).
4. Push the wedge-bolt to the right until firm and flush against the panel face. *(If your OmniWall panel has extra-thick powder coat and the `2.60 mm` blade binds early, swap in the `2.40 mm` **1-dot** tight-coat alternate.)*

---

## Recommended Print Settings

- **Material:** **PETG** strongly recommended (PLA creeps under sustained static load in a garage/home gym). ASA/ABS also work well.
- **Layer height:** **`0.10 mm` with a `0.20 mm` first layer** (embedded as `OmniWall 0.10 Satin PETG @BBL A1` in every `.3mf` plate) so both the **`2.60 mm`** and **`2.40 mm`** wedge blades land cleanly on exact whole layers with smooth satin wall finish. Standard `0.20 mm` layers also hit exact whole layers (`13` / `12` layers) for faster prints.
- **Wall generator:** `Arachne`, `25%` infill/wall overlap, `aligned` seam, `Textured PEI Plate` (`0.4 mm` nozzle).
- **Per-object strength overrides (embedded in every `.3mf`):**
  - **2-row cores & all anchor cheeks:** `6` wall loops, `40%` gyroid infill, `5` top/bottom layers (`1.0 mm`), **supports OFF**.
  - **Horizontal wedge-bolts (`2.60 mm` / `2.40 mm`):** `4` wall loops, `100%` aligned rectilinear infill, `4` top/bottom layers (`0.8 mm`), **supports OFF**.
  - **Glute Roller 3-row cores:** `8` wall loops, `60%` gyroid infill, **supports ON (`normal(auto)`, build-plate-only, `35°` threshold, `3` top interface layers)**. All other parts on that plate stay support-free.

---

## Parametric Regeneration & Custom Attachments

Requires **Python 3.9+ standard library only** (zero `pip` installs, no Bambu Studio installation required):

```bash
python3 -B build_all.py
```

This runs all manifold, clearance, tenon/pocket, wedge-angle, and `256 × 256 mm` plate-bounds assertions and regenerates all **9 `.3mf` plates**, **14 individual `.3mf` parts**, and **14 flat-on-bed `.stl` files**.

Custom measurement CLIs are also included:

```bash
# Generate a custom paired drop-in shelf (jack or frame)
python3 -B scripts/build_low_hangers.py jack 63.5 6 20 22 --output custom_shelf.3mf

# Generate a custom barbell jack pair from measured landing patches (mm)
python3 -B scripts/build_rep_jack.py --depth 63.5 --left 0 30.25 --right 160.25 190.5 --output custom_jack.3mf
```

To design your own OmniWall attachment, pass a 2D protruding CCW profile starting/ending at `Z = 12.0 mm` to `omniwall_base.build_modular_core(protruding_ccw, rows=2)`.

---

## MakerWorld

Print directly on MakerWorld from the **[OmniWall Home Gym Mounts](https://makerworld.com/en/collections/45473017-omniwall-home-gym-mounts)** collection:

- [OmniWall Modular Mounting Base & Wedge Fit Test](https://makerworld.com/en/models/3912613)
- [OmniWall Dual D-Ring & Cable Attachment Hook](https://makerworld.com/en/models/3912618)
- [OmniWall 5-Carabiner Hook](https://makerworld.com/en/models/3912619)
- [OmniWall Lat Pulldown Bar Holder Pair](https://makerworld.com/en/models/3916966)
- [OmniWall Darko Shorty/Longy Bar Holder Pair](https://makerworld.com/en/models/3912621)
- [OmniWall Bells of Steel Glute Roller Mount](https://makerworld.com/en/models/3912631)
- [OmniWall REP x Kleva Genesis Barbell Jack Mount](https://makerworld.com/en/models/3912629)

Listing copy and notes also live in [`makerworld/COLLECTION.md`](makerworld/COLLECTION.md).

---

## Safety Disclaimer

These designs are DIY 3D-printed storage mounts whose strength depends heavily on filament quality, drying, printer calibration, layer adhesion, and panel thickness. **Always test-load installed mounts low over padding before hanging heavy or expensive gym equipment**, inspect parts periodically for creep or cracking, and print in dry PETG (or stronger engineering filaments) — never hang overhead above head/walkway areas.

---

## Licenses

- **Code & CAD scripts** (`build_all.py`, `scripts/**`): **MIT License** — see [`LICENSE`](LICENSE).
- **3D model files** (`models/**/*.3mf`, `models/**/*.stl`): **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)** — see [`LICENSE-MODELS`](LICENSE-MODELS).
