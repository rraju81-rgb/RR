#!/usr/bin/env python3
"""Writes README.md, pulling every number from fitment_report.json / print_report.json / the 3MF files."""
import json
import re
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
fit = {r["name"]: r for r in json.loads((ROOT / "fitment_report.json").read_text())}
prt = {r["name"]: r for r in json.loads((ROOT / "print_report.json").read_text())}
P = json.loads((ROOT / "data" / "reference_profile.json").read_text())

DESC = {
    "01_vortex_grip": ("VORTEX GRIP", "8 + 8 counter-wound straps (36 deg helix) braided over/under; dark valleys between straps give multi-point contact."),
    "02_cellular_mod": ("CELLULAR MOD", "10 rows x 8 staggered cells, 1.4 mm gaps; cells on 3 heights, ~22% recessed as insert pockets (red in the preview)."),
    "03_tessel_block": ("TESSEL-BLOCK", "11 rows x 24 triangles (12 up + 12 down per row, 10.2 mm base), each a faceted pyramid; up-triangles stand taller than down-triangles."),
    "04_logic_grip": ("LOGIC-GRIP", "8 x 7 interlocking jigsaw pieces with mushroom knobs (2.9 mm neck, 4.2 mm head), 0.84 mm grooves, shallow dome tops."),
    "05_topo_flow": ("TOPO-FLOW", "Contour ridges of a terrain / wood-knot height field - continuous undulating lines flowing around four knots."),
    "06_ergo_contour": ("ERGO-CONTOUR", "Smooth hour-glass swell, palm pad on the back (about 1 mm proud; peak about 2.8 mm above the base line), four finger flutes and a thumb dish on the front face."),
    "07_hexa_mod": ("HEXA-MOD", "12-column hex pads (10.2 mm across flats), 1.7 mm gaps, four height levels (red = tallest, full 3.5 mm)."),
}


def pal3mf(n):
    with zipfile.ZipFile(ROOT / "3mf" / f"{n}.3mf") as z:
        return re.findall(r'<m:color color="#([0-9A-F]{6})FF"/>', z.read("3D/3dmodel.model").decode())


rows, wrows, prow, vrows, c3 = [], [], [], [], []
for n, (lab, txt) in DESC.items():
    f, p = fit[n], prt[n]
    w = p["weight_g"]
    rows.append(f"| {n[:2]} | **{lab}** | `stl/{n}.stl` | {txt} | {f['peak_texture_height_above_bore_mm']:.2f} |")
    wrows.append(f"| {lab} | {p['volume_cm3']:.1f} | **{w['PLA']:.1f}** | {w['PETG']:.1f} | {w['TPU']:.1f} | {w['ABS']:.1f} |")
    prow.append(f"| {lab} | {'PASS' if p['pass'] else 'FAIL'} | {p['bodies']} | {p['genus']} | {p['sealed_cavities']} x {p['cavity_volume_cm3']:.1f} cm3 | "
                f"{p['cavity_wall_min_mm']:.2f} / {p['cavity_wall_median_mm']:.2f} | {p['cavity_bottom_z_mm']:.1f} / {p['cavity_top_z_mm']:.1f} | "
                f"{p['islands']} | {p['thin_lt_0.4mm_pct_of_volume']:.3f}% | {p['max_bridge_span_mm']:.1f} mm |")
    vrows.append(f"| {lab} | {'PASS' if f['pass'] else 'FAIL'} | {f['z_max']:.3f} | {f['max_over_reference_envelope_mm']:+.3f} | "
                 f"{f['foot_profile_err_mm']:.3f} | {f['min_relief_floor_mm']:.2f} | {f['side_wall_min_mm']:.2f} | "
                 f"{'yes' if f['bottom_cap_solid'] else 'NO'} / {'yes' if f['top_cap_solid'] else 'NO'} | {f['top_face_w_mm']:.2f} x {f['top_face_d_mm']:.2f} | "
                 f"{f['pilot_hole_dia_mm']:.2f}, {'blind' if f['pilot_holes_blind'] else 'THROUGH'} |")
    pl = pal3mf(n)
    c3.append(f"| {lab} | `3mf/{n}.3mf` | {(ROOT / '3mf' / f'{n}.3mf').stat().st_size / 1e6:.1f} MB | {len(pl)} | " + " ".join(f"`#{h}`" for h in pl) + " |")

fz, fe = np.array(P["foot_table"]).T
sizes = [(ROOT / "stl" / f"{n}.stl").stat().st_size / 1e6 for n in DESC]
wmax = max(prt[n]["weight_g"]["PETG"] for n in DESC)
wmin = min(prt[n]["weight_g"]["PLA"] for n in DESC)
wpmax = max(prt[n]["weight_g"]["PLA"] for n in DESC)
cmin = min(prt[n]["cavity_volume_cm3"] for n in DESC)
cmax = max(prt[n]["cavity_volume_cm3"] for n in DESC)
walls = [prt[n]["cavity_wall_min_mm"] for n in DESC]
roof = max(prt[n]["cavity_top_z_mm"] for n in DESC)
f0 = fit[next(iter(DESC))]

txt = f"""# Pickleball paddle grips - seven designs, one hollow body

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
{chr(10).join(wrows)}

All seven are **{wmin:.0f}-{wpmax:.0f} g in PLA** (up to {wmax:.0f} g in PETG; densities in g/cm3).  Slicers land within a few percent of
(outer volume - hollow interior) x density, so budget +-3 %.  The hollow interior is {cmin:.0f}-{cmax:.0f} cm3 of sealed air.  A good share of the
weight is the solid roof under the top cap: the inside of the top has to slope at 45 degrees (with at most a 4 mm flat strip) so the cap prints
without supports.  Generate a fully solid version with `python3 scripts/generate_grips.py --solid`.

## What is identical on all seven

| Feature | Value |
|---|---|
| Overall length | **130.0 mm**, flat butt on the bed, flat top (the reference sleeve was {P['z_top']} mm; its last 2.8 mm of neck are left off) |
| Flat top | **{f0['top_face_w_mm']:.1f} x {f0['top_face_d_mm']:.1f} mm** (the reference bore line + the 0.8 mm minimum rim), where the paddle's tab stands |
| Pilot holes | **2 x 2.6 mm, 4.5 mm deep, blind**, 12 mm apart on the long axis of the top - for M3 self-tapping screws (or tap them M3, or melt in M3 heat-set inserts after opening them up to the insert's size) |
| Top cap | **5 mm solid** at the edges; under the pilot holes it keeps 2.5 mm more, and inside it sits on a 45 degree roof (cavity top at z {roof:.0f}) |
| Bottom cap | **5 mm solid**, no hole |
| Side walls | **2 mm** everywhere round the hollow (measured in 3D: min {min(walls):.2f} mm); under broad texture pads the wall is thicker |
| Foot / butt flare | z 0-20: outer skin {np.interp(2.0, fz, fe):.2f} (at z = 2) -> {fe[-1]:.2f} mm from the reference bore line (at z = 20), ~2 mm bottom fillet, max 42.6 x 36.6 mm - unchanged |
| Outer envelope | no grip exceeds the reference's own outer envelope (crest {P['crest_offset']} mm from the reference bore line); the neck keeps the 0.8 mm minimum rim |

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
{chr(10).join(rows)}

Close-ups: `renders/<id>_detail.png`; four-way turntable line-ups: `renders/<id>_lineup.png`;
hero shots: `renders/<id>_hero.png`.  Colours in the renders are **preview only** - the STLs are single-material.

## Specification sheets (`specs/`)

One 4-page A4 sheet per grip plus a {4 + 4 * len(DESC) + 1}-page book with a comparison, the grip body against the reference and the notes:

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
{chr(10).join(prow)}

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
{chr(10).join(c3)}

Checked with the official `lib3mf` reader (`scripts/verify_3mf.py`): parses with zero warnings, triangle and vertex counts equal the STL,
every sampled triangle has a colour property, volume matches the STL, closed manifold.  `renders/catalog_3mf.png` is rendered from the
3MF files themselves.  Not tested in any slicer.  The STLs stay single-material.

## Fitment verification (`scripts/verify_fitment.py`, full data in `fitment_report.json`)

Every STL is cross-sectioned at 30+ heights against the reference profile and the rev 9 spec.

| Design | Result | Height mm | Max outside ref. envelope mm | Foot profile err mm | Min relief floor mm | Min side wall (2D) mm | Caps solid: bottom / top | Flat top mm | Pilot holes mm |
|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(vrows)}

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
* Weights are volume x density; the STLs are {min(sizes):.0f}-{max(sizes):.0f} MB each ({sum(sizes):.0f} MB total).  `python3 scripts/generate_grips.py --res 0.35` makes lighter files.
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
"""
(ROOT / "README.md").write_text(txt)
print("README.md written,", len(txt), "chars")
