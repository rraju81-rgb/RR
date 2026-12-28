# Pickleball paddle grips - seven designs, one hollow body

Seven printable grips generated from the catalog image.  The outer envelope comes from `reference/PickleballGrip_1.3mf`; only the
outer surface differs between designs.  **Revision 9 - a new grip body:** every grip is a **closed, hollow body 130 mm long** with a
**flat top**.  There is no paddle slot any more: the paddle's short tab stands on the flat top and is held by **two M3 screws** driven down
into **two pilot holes in the top cap**.  Only the **top and bottom are solid, 5 mm thick**; the rest is hollow, with **2 mm side walls**.
NEURO-TREAD, CARBON MATRIX and VORONOI-CORE were dropped; the other seven are renumbered 01-07.

**The tab and its screws are placeholders** until the real tab is measured: the tab seat is drawn as 30 x 16 mm and the two pilot holes
(2.6 mm for M3 self-tapping screws, 4.5 mm deep) are 12 mm apart, side by side across the tab.  Change `TAB_W`, `TAB_T` and
`SCREW_SPACING` (and `PILOT_D`, `PILOT_DEPTH`) in `scripts/grip_core.py` and regenerate.

![catalog](renders/catalog.png)

## Weight (100 % infill, so mass = volume x density)

| Design | Volume cm3 | PLA 1.24 g | PETG 1.27 g | TPU 1.21 g | ABS 1.04 g |
|---|---|---|---|---|---|
| VORTEX GRIP | 50.4 | **62.5** | 64.0 | 61.0 | 52.4 |
| CELLULAR MOD | 50.1 | **62.1** | 63.6 | 60.6 | 52.1 |
| TESSEL-BLOCK | 49.9 | **61.9** | 63.4 | 60.4 | 51.9 |
| LOGIC-GRIP | 51.4 | **63.7** | 65.2 | 62.1 | 53.4 |
| TOPO-FLOW | 49.7 | **61.6** | 63.1 | 60.1 | 51.6 |
| ERGO-CONTOUR | 46.9 | **58.2** | 59.6 | 56.8 | 48.8 |
| HEXA-MOD | 50.5 | **62.6** | 64.1 | 61.1 | 52.5 |

All seven are **58-64 g in PLA** (up to 65 g in PETG; densities in g/cm3).  Slicers land within a few percent of
(outer volume - hollow interior) x density, so budget +-3 %.  The hollow interior is 81-85 cm3 of sealed air.  A good share of the
weight is the solid roof under the top cap: the inside of the top has to slope at 45 degrees (with at most a 4 mm flat strip) so the cap prints
without supports.  Generate a fully solid version with `python3 scripts/generate_grips.py --solid`.

## What is identical on all seven

| Feature | Value |
|---|---|
| Overall length | **130.0 mm**, flat butt on the bed, flat top (the reference sleeve was 132.823 mm; its last 2.8 mm of neck are left off) |
| Flat top | **33.7 x 27.6 mm** (the reference bore line + the 0.8 mm minimum rim), where the paddle's tab stands |
| Pilot holes | **2 x 2.6 mm, 4.5 mm deep, blind**, 12 mm apart on the long axis of the top - for M3 self-tapping screws (or tap them M3, or melt in M3 heat-set inserts after opening them up to the insert's size) |
| Top cap | **5 mm solid** at the edges; under the pilot holes it keeps 2.5 mm more, and inside it sits on a 45 degree roof (cavity top at z 123) |
| Bottom cap | **5 mm solid**, no hole |
| Side walls | **2 mm** everywhere round the hollow (measured in 3D: min 2.08 mm); under broad texture pads the wall is thicker |
| Foot / butt flare | z 0-20: outer skin 5.29 (at z = 2) -> 3.54 mm from the reference bore line (at z = 20), ~2 mm bottom fillet, max 42.6 x 36.6 mm - unchanged |
| Outer envelope | no grip exceeds the reference's own outer envelope (crest 3.5 mm from the reference bore line); the neck keeps the 0.8 mm minimum rim |

Reference bounding box 42.64 x 36.62 x 132.823 mm; all seven grips: 42.63 x 36.61 x 130.0 mm.  "Base line" below = the reference's 32.06 x 26.04 mm
octagonal bore outline, which is now inside the body and only serves as the datum the outer skin is measured from.

## What changed in revision 9

* **New grip body:** no paddle slot, no side slits, no counterbore in the butt.  The grip is closed at both ends; the paddle's tab is screwed onto the
  flat top instead of the paddle sliding into the grip.
* **Hollow:** everything at least 2 mm inside the outer skin is hollow between the two 5 mm caps.  The hollow is sealed, prints without supports
  (its ceiling is a 45 degree tent with a 4 mm flat strip on top) and has no floating islands.
* **Length:** 130 mm (rev 8 was 135 mm).  **Designs:** seven of the ten - NEURO-TREAD, CARBON MATRIX and VORONOI-CORE are gone.
* The slot fit-test coupon of rev 7-8 is removed (there is no slot to test).

Earlier revisions: rev 1 = ten designs + colour 3MFs; rev 2 = smooth finish, <= 50 g; rev 3-8 = a sleeve with a paddle slot (16 mm in rev 8),
a screw through the butt, a sealed core in the walls, a thickened head with slits for the paddle's throat.

## The seven grips

| # | Design | File | Concept | Peak height above base line, mm |
|---|---|---|---|---|
| 01 | **VORTEX GRIP** | `stl/01_vortex_grip.stl` | 8 + 8 counter-wound straps (36 deg helix) braided over/under; dark valleys between straps give multi-point contact. | 2.85 |
| 02 | **CELLULAR MOD** | `stl/02_cellular_mod.stl` | 10 rows x 8 staggered cells, 1.4 mm gaps; cells on 3 heights, ~22% recessed as insert pockets (red in the preview). | 3.04 |
| 03 | **TESSEL-BLOCK** | `stl/03_tessel_block.stl` | 11 rows x 24 triangles (12 up + 12 down per row, 10.2 mm base), each a faceted pyramid; up-triangles stand taller than down-triangles. | 3.44 |
| 04 | **LOGIC-GRIP** | `stl/04_logic_grip.stl` | 8 x 7 interlocking jigsaw pieces with mushroom knobs (2.9 mm neck, 4.2 mm head), 0.84 mm grooves, shallow dome tops. | 2.81 |
| 05 | **TOPO-FLOW** | `stl/05_topo_flow.stl` | Contour ridges of a terrain / wood-knot height field - continuous undulating lines flowing around four knots. | 3.11 |
| 06 | **ERGO-CONTOUR** | `stl/06_ergo_contour.stl` | Smooth hour-glass swell, palm pad on the back (about 1 mm proud; peak about 2.8 mm above the base line), four finger flutes and a thumb dish on the front face. | 2.76 |
| 07 | **HEXA-MOD** | `stl/07_hexa_mod.stl` | 12-column hex pads (10.2 mm across flats), 1.7 mm gaps, four height levels (red = tallest, full 3.5 mm). | 3.50 |

Close-ups: `renders/<id>_detail.png`; four-way turntable line-ups: `renders/<id>_lineup.png`;
hero shots: `renders/<id>_hero.png`.  Colours in the renders are **preview only** - the STLs are single-material.

## Specification sheets (`specs/`)

One 4-page A4 sheet per grip plus a 33-page book with a comparison, the grip body against the reference and the notes:

| Page | Content |
|---|---|
| 1 Overview | hero render, at-a-glance dimensions, weights (PLA/PETG/TPU/ABS), colourway, print profile, verification |
| 2 Technical drawing | third-angle top / front / side views at true 1:1 with dimensions, the hollow and the pilot holes as hidden lines, title block |
| 3 Sections & profiles | dimensioned sections at z 10 / 60 / 128 mm, offset and area against height, dimension tables |
| 4 Views & surface | four-way turntable, close-ups, unrolled height map, design parameters, print verification |

`specs/01_vortex_grip_spec.pdf` ... `specs/07_hexa_mod_spec.pdf` and `specs/PickleballGrips_SpecBook.pdf` (bookmarked, clickable contents).
Every number on the sheets is measured from the STL files (`scripts/spec_data.py`), not copied from design intent.  Page 2 of each sheet
is true size when printed at 100 % (do not "fit to page").  Regenerate with:

```
cd scripts
python3 render_spec_assets.py      # hero / line-up / ortho / close-up renders -> specs/assets/ (headless Chromium)
python3 spec_data.py               # measurements -> specs/assets/<id>/data.json, relief.png
python3 build_specs.py             # -> specs/*.pdf   (needs reportlab and the Liberation Sans fonts)
```

## Brochure (`brochure/PickleballGrips_Brochure.pdf`)

A 2-page A4 pitch brochure / poster for single-colour PLA printing: page 1 is a dark poster (the seven grips as a hero, a short note on
the grip body, ten PLA colour options), page 2 is a catalogue (two views, a surface close-up and a line of design inspiration for every
design, and a cutaway of the hollow body).  All renders are one colour each, so they show what a one-colour print looks like.

```
cd scripts
python3 render_brochure_assets.py   # tinted renders -> brochure/assets/   (headless Chromium)
python3 build_brochure.py           # artwork + layout -> brochure/PickleballGrips_Brochure.pdf
```

## Design brochures (`brochure/designs/`)

Seven 2-page A4 brochures, one per design - page 1 is a dark poster (hero, the design story, a close-up, the grip note, the whole grip in
ten PLA colours), page 2 is a light catalogue (two views, a half-section cutaway showing the hollow, the grip with an illustrative paddle
whose tab stands on the flat top, four surface images, the inspiration behind the design, and all seven designs).

```
cd scripts
python3 render_brochure_assets.py   # tinted hero / close-up renders
python3 render_design_assets.py     # cutaway, top view, unrolled relief, colour row, paddle mock-up, four turns
python3 build_design_brochures.py   # -> brochure/designs/<id>_brochure.pdf
```

## Print readiness (`scripts/verify_print.py`, data in `print_report.json`)

Each STL is sliced at the mid-plane of every 0.20 mm layer (650 layers).

| Design | Result | Outer bodies | Genus | Sealed hollow | Side wall, min / median mm | Hollow from / to z | Islands | Material < 0.4 mm wide | Widest flat bridge |
|---|---|---|---|---|---|---|---|---|---|
| VORTEX GRIP | PASS | 1 | 0 | 1 x 80.6 cm3 | 2.08 / 2.32 | 5.0 / 123.0 | 0 | 0.000% | 3.5 mm |
| CELLULAR MOD | PASS | 1 | 0 | 1 x 82.0 cm3 | 2.10 / 2.32 | 5.0 / 123.0 | 0 | 0.000% | 3.5 mm |
| TESSEL-BLOCK | PASS | 1 | 0 | 1 x 81.1 cm3 | 2.10 / 2.33 | 5.0 / 123.0 | 0 | 0.000% | 3.5 mm |
| LOGIC-GRIP | PASS | 1 | 0 | 1 x 81.0 cm3 | 2.09 / 2.31 | 5.0 / 123.0 | 0 | 0.000% | 3.5 mm |
| TOPO-FLOW | PASS | 1 | 0 | 1 x 82.5 cm3 | 2.10 / 2.33 | 5.0 / 123.0 | 0 | 0.000% | 3.5 mm |
| ERGO-CONTOUR | PASS | 1 | 0 | 1 x 84.6 cm3 | 2.10 / 2.31 | 5.0 / 123.0 | 0 | 0.000% | 3.5 mm |
| HEXA-MOD | PASS | 1 | 0 | 1 x 81.0 cm3 | 2.10 / 2.32 | 5.0 / 123.0 | 0 | 0.000% | 3.5 mm |

* *Outer bodies / genus* - one closed outer body each; genus 0 = no through-hole (the pilot holes are blind).  *Sealed hollow* = the interior, an inward-facing shell inside the part.
* *Side wall* - 3D distance from 60 000 points on the hollow's surface to the nearest outer surface (target 2 mm).
* *Islands* - material in a layer with nothing under it and nothing supported next to it (it would start in mid-air): must be 0.
* *Material < 0.4 mm wide* - share of volume that a 0.4 mm nozzle line cannot hold (opening test on every layer; corner tips under 0.02 mm2 ignored).
* *Widest flat bridge* - the diameter of the largest circle inside any patch of material that sits more than 0.35 mm past the layer below (the
  hollow's ceiling is limited to 45 degrees or a flat strip <= 4 mm).  The textured skins are limited to 45 degrees too, so nothing needs support.

## Colored 3MF (`3mf/`)

Each grip is also exported as a colored 3MF, `3mf/<id>.3mf`, using the 3MF Materials extension (`<m:colorgroup>` with a colour
on every triangle - the same mechanism your reference file uses).  Geometry is identical to the matching STL: same coordinates,
millimetres, z up, and the same triangle count.  Colours are a small print palette (not the shaded preview colours), and the
top, butt, pilot holes and the hidden hollow take the design's collar colour.  A thumbnail is embedded.

| Design | File | Size | Colours | Palette |
|---|---|---|---|---|
| VORTEX GRIP | `3mf/01_vortex_grip.3mf` | 5.3 MB | 2 | `#3A225C` `#9C6CDE` |
| CELLULAR MOD | `3mf/02_cellular_mod.3mf` | 2.8 MB | 3 | `#464648` `#969692` `#C81E22` |
| TESSEL-BLOCK | `3mf/03_tessel_block.3mf` | 5.6 MB | 3 | `#848482` `#E8742A` `#387AC4` |
| LOGIC-GRIP | `3mf/04_logic_grip.3mf` | 5.1 MB | 3 | `#323236` `#2A3C8A` `#9EA4AA` |
| TOPO-FLOW | `3mf/05_topo_flow.3mf` | 5.6 MB | 3 | `#D6AC80` `#A8744E` `#784828` |
| ERGO-CONTOUR | `3mf/06_ergo_contour.3mf` | 1.4 MB | 1 | `#424248` |
| HEXA-MOD | `3mf/07_hexa_mod.3mf` | 4.6 MB | 5 | `#1C1C1E` `#464A4E` `#74787E` `#B0B4BA` `#D63A28` |

Checked with the official `lib3mf` reader (`scripts/verify_3mf.py`): parses with zero warnings, triangle and vertex counts equal the STL,
every sampled triangle has a colour property, volume matches the STL, closed manifold.  `renders/catalog_3mf.png` is rendered from the
3MF files themselves.  Not tested in any slicer.  The STLs stay single-material.

## Fitment verification (`scripts/verify_fitment.py`, full data in `fitment_report.json`)

Every STL is cross-sectioned at 30+ heights against the reference profile and the rev 9 spec.

| Design | Result | Height mm | Max outside ref. envelope mm | Foot profile err mm | Min relief floor mm | Min side wall (2D) mm | Caps solid: bottom / top | Flat top mm | Pilot holes mm |
|---|---|---|---|---|---|---|---|---|---|
| VORTEX GRIP | PASS | 130.001 | +0.001 | 0.007 | 1.29 | 2.18 | yes / yes | 33.66 x 27.64 | 2.60, blind |
| CELLULAR MOD | PASS | 130.001 | +0.002 | 0.007 | 1.20 | 2.10 | yes / yes | 33.66 x 27.64 | 2.60, blind |
| TESSEL-BLOCK | PASS | 130.001 | +0.001 | 0.007 | 1.40 | 2.10 | yes / yes | 33.66 x 27.64 | 2.60, blind |
| LOGIC-GRIP | PASS | 130.001 | +0.002 | 0.007 | 1.21 | 2.11 | yes / yes | 33.66 x 27.64 | 2.60, blind |
| TOPO-FLOW | PASS | 130.001 | +0.001 | 0.007 | 1.65 | 2.16 | yes / yes | 33.66 x 27.64 | 2.60, blind |
| ERGO-CONTOUR | PASS | 130.001 | +0.001 | 0.007 | 1.29 | 2.11 | yes / yes | 33.66 x 27.64 | 2.60, blind |
| HEXA-MOD | PASS | 130.001 | +0.001 | 0.007 | 1.20 | 2.10 | yes / yes | 33.66 x 27.64 | 2.60, blind |

* *Max outside ref. envelope* - how far the outer skin ever exceeds the reference's own outer envelope (must be ~0; the neck's 0.8 mm minimum rim is reported separately).
* *Min side wall (2D)* - least distance from the hollow to the outer surface in horizontal sections between the caps (must be >= 2 mm less 0.15 mm tolerance).
* *Caps* - sections at z 0.3 - 4.7 have no hole at all; no hollow above the roof.  *Flat top* - the section 0.05 mm under the top.
* *Pilot holes* - exactly two, 2.6 mm, at the placeholder positions, present at z 125.7 - 129.9 and gone 0.3 mm under their bottom (blind).
* *Min relief floor* - lowest the textured skin ever gets above the reference bore line (design value 1.2 mm).

![fit overlay](renders/fit_overlay.png)

## Printing notes

* Print **upright, butt-end down**, 100 % infill, 0.20 mm layers.  Nothing needs supports.  The hollow is part of the model, so the slicer prints its
  2 mm walls as perimeters (5 lines of 0.4 mm) - no infill settings needed for it.
* The two pilot holes are for M3 self-tapping screws; for a joint you will open and close often, drill them to the size of an M3 heat-set insert
  and melt one in.  **Check the tab size and hole spacing before printing all seven** - they are placeholders.
* Weights are volume x density; the STLs are 6-24 MB each (129 MB total).  `python3 scripts/generate_grips.py --res 0.35` makes lighter files.
* These are geometry-verified but I have not run them through a slicer or printed them - do a preview slice before committing filament.

## Regenerating

```
pip install numpy scipy trimesh shapely manifold3d pillow mapbox_earcut matplotlib playwright lib3mf scikit-image reportlab pymupdf
cd scripts
python3 extract_reference_profile.py          # reference 3MF -> data/reference_profile.json
python3 generate_grips.py                     # -> stl/*.stl   (~1 min per grip: skin, pilot holes, hollow interior)
python3 verify_fitment.py                     # -> fitment_report.json
python3 verify_print.py                       # -> print_report.json (slices every 0.2 mm layer)
npm install && python3 render_grips.py --catalog   # -> renders/*.png (headless Chromium + three.js)
python3 export_3mf.py && python3 verify_3mf.py     # -> 3mf/*.3mf (colored), validated with lib3mf
python3 render_grips.py --source 3mf --catalog     # -> renders/catalog_3mf.png
python3 make_fit_overlay.py && python3 ../make_readme.py
```

`grip_core.py` wraps a height-field skin around the reference bore line (P = bore point + h * normal + z), closes it with a flat top and butt,
cuts the pilot holes (`TAB_W/T`, `SCREW_SPACING`, `PILOT_D/DEPTH`) and holds the print rules (`BASE_WALL`, `MIN_RIM`, `ZONE_LO/HI`, overhang
limit); `lighten.py` hollows the body (`WALL`, the two caps, the 45 degree roof); `designs.py` holds the seven texture functions - edit one and
re-run to iterate on a design.

## Interpretation notes

The catalog image is a concept render, and a few captions are garbled ("Seal baiking helical structures"), so each design is my
interpretation of the picture and caption rather than a copy.  CELLULAR MOD's red pockets are printable recesses sized for
inserts, but no separate insert parts are included.  The paddle tab's size and screw positions are placeholders until the real tab is measured.
