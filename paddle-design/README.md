# Pickleball paddle designs – Elongated & Hybrid (REV S)

Two 39 cm paddles traced from your hand-made templates and sketches, now split at the throat as you
marked: a **26 cm carbon blade** and a **13 cm 3-D printed handle**. The blade is a carbon-fibre /
rib sandwich, 16 mm thick: two 3 mm carbon skins bonded to a 10 mm rib support. The rib support has a
5 mm frame and 5 ribs: two narrow ribs on each side of one wide middle rib. It is moulded in carbon
fibre in one piece.
The carbon ends at the split line, so there is none in the handle. The printed handle is your rev-8
grip surface, filled solid. Its top is a socket: two prongs grip the blade's throat on both faces
for 45 mm above the split line, bonded on and held by two M4 bolts.

Each paddle's rib support is moulded in its own 3-D printed two-part mould, each part 15 mm
overall: a bottom plate with the 10 mm cavity on a 5 mm floor, and a top part that is a 6.6 mm plate
whose teeth reach 8.4 mm into the cavity. Closed, the mould is a flat 21.6 mm slab with no bolts:
2 dowel pins in the top plate align it, and stiffened platens and clamps (or a press) close it for the
cure. The plates carry the ribs as rows of square teeth that interlock, with chamfered edges so the
plates slide together. For a warm cure, one aluminium stack mould makes both rib supports at once.
The repo holds:

- the engineering drawings, full-size templates and DXF cut profiles;
- the printed handle: print files with your grip surfaces, a slot fit-test coupon and the interface
  drawing;
- the two printed rib-support moulds (STL + STEP, drawing PB-MO-006) and a trial-print rib
  support;
- the aluminium stack mould (PB-MO-003) and its CNC machining: a machining blueprint (PB-MO-004), a
  CNC machining diagram (PB-MO-005) and the G-code for a VMC and for a router, checked by
  simulation;
- the 3-D model (STEP / STL / 3MF) and photoreal renders;
- the strength checks;
- a manufacturing and assembly booklet (PB-MA-001): every step from making the mould to the
  finished paddle, with a 3-D picture for each step. See [Procedure booklet](#procedure-booklet).

![3D render](output/render/paddles_3d_hero.png)

> **Before you build: two open issues.**
> - **Weight.** The paddle comes to 821 g with the printed handle (Elongated; Hybrid 781 g).
>   Most paddles weigh 210–240 g. The two 3 mm carbon skins are 421 g of it, the moulded rib
>   support 240 g and the solid printed handle 151 g. The swing weight is nearly twice a normal
>   paddle's. See [Weight](#weight).
> - **Strength.** The carbon blade, the bond and the bolts pass the 500 N design hit, the carbon
>   by a wide margin: the skin over the widest gap, 41.6 mm under the middle rib, has a reserve
>   factor of 7.8 under the ball. The printed handle is the weak link: its prongs are 6.7 mm thick now that the
>   blade is 16 mm, and where they leave the collar they reach a reserve factor of 0.76 on a 500 N
>   tip hit (0.92 at the top of the hand). The handle passes a 500 N sweet-spot hit (1.24) and a
>   realistic 340 N tip hit (1.12). Printed in PA-CF it reaches 1.06 at 500 N. See
>   [Strength](#strength).
>
> Every file here is parametric, so a different lay-up, socket or handle surface is a quick
> rebuild.

## Specification

| | **Elongated** (PB-EL-001) | **Hybrid** (PB-HY-001) |
|---|---|---|
| Overall length | 390 mm | 390 mm |
| Blade, carbon (split line to tip) | 260 mm: skins and rib support, nothing else | same |
| Handle, 3-D printed (butt to split line) | 130 mm, 37 × 31 mm, PETG with your rev-8 CARBON MATRIX surface (any of the ten fits). Its two prongs grip the blade's throat up to y = 175 mm, bonded and held by 2 × DIN 912 M4 × 25 with nuts. See [Printed handle](#printed-handle) | same |
| Blade width | **200 mm** | **190 mm** |
| Thickness | **16 mm: 3 mm carbon + 10 mm rib core + 3 mm carbon**. The mould sets the core height | same |
| Head shape | Square head, **R48** tip corners | Domed head, **R150** crown + **R30** shoulders (dome rise 49.1 mm) |
| Blade → handle | R25 shoulder → 30° straight taper → R15 throat fillets, which end at the split line in the blade's 30 mm wide end | same |
| Straight sides | y = 202.2 … 342.0 mm from the butt | y = 199.3 … 340.9 mm from the butt |
| Carbon profile area | 453 cm² | 422 cm² |
| Mass (3D model) | 821 g, balance point 228 mm from the butt, swing weight 218 kg·cm² | 781 g, 223 mm, 196 kg·cm² |
| USA Pickleball L + W ≤ 609.6 mm (24 in) | 590 mm ✔ (19.6 mm margin) | 580 mm ✔ (29.6 mm margin) |
| USA Pickleball L ≤ 431.8 mm (17 in) | 390 mm ✔ | 390 mm ✔ |

Every profile is lines and tangent arcs, symmetric about the centre line. An edge guard counts
towards the USA Pickleball limits, so keep it within the margins above.

## Construction

| | |
|---|---|
| ![Cutaway](output/render/paddles_3d_cutaway.png) | ![Exploded view](output/render/paddles_3d_exploded_elongated.png) |
| ![Exploded view, hybrid](output/render/paddles_3d_exploded_hybrid.png) | ![Printed handle pulled off the blade: the prongs, the slot between them and the M4 bolts](output/render/paddles_3d_handle.png) |

- **Split line.** The carbon blade ends at y = 130 mm, where the R15 throat fillets begin; its end
  there is 30 mm wide. Below the split line the handle is all printed. The handle's socket grips the
  throat on both faces from the split line up to y = 175 mm, so the join sits on the throat, which
  widens fast, rather than on a narrow neck.
- **Skins.** Two identical 3 mm woven carbon/epoxy skins (cured plate), cut to the blade profile
  (`*_profile.dxf`, template sheet 2) by CNC router or waterjet. They are bonded to the moulded
  rib support:
  1. Abrade (P120) and degrease both faces.
  2. Bond with epoxy, pressing flat between platens or in a vacuum bag.
  3. Sand the edges flush with the core and round the outer edges R0.8.
- **Rib support (the core), 10 mm, carbon fibre / epoxy moulded in one piece** in its printed
  mould (sheet 3 of each drawing; moulds PB-MO-006, or the aluminium stack PB-MO-003):
  - A closed 5 mm perimeter frame covers the whole side.
  - Inside it the rib runs along the paddle in a square profile: flat bond lands lying against
    each skin, joined by 1.6 mm webs square to the faces. From the frame inward each side has a
    groove, a rib, a groove, a rib and a groove, each 14.8 mm wide, then the middle rib takes the
    rest: 42 mm on the Elongated, 32 mm on the Hybrid (widths between web centre lines at the
    mid-plane). The 5 ribs carry lands against the top skin; under each of the 6 grooves a land
    lies against the bottom skin. At the faces the ribs' lands are 15.2 mm wide and the middle
    one 42.4 mm (Hybrid 32.4 mm).
  - The webs lean 1.5° so that every flute (and every mould tooth) is slightly wider at its open
    face and releases. Every bend is chamfered 0.5 × 45° inside and out (the mould teeth's
    chamfers), so it keeps its wall thickness. The grooves are 14.4 mm wide where they open on the
    top face; on the bottom face the widest flute, under the middle rib, is 41.6 mm (Hybrid 31.6 mm).
    The layout is symmetric about the centre line.
  - REV B–J had a sine-wave rib and REV K–P a square wave with 8 narrow ribs at a 21.2 mm pitch.
  - The core is solid from the split line (y = 130 mm) to y = 175 mm: that is the throat the
    handle's prongs grip. Each flute starts with a 45° ramp, 10 mm long. The ramp is longest at the
    flute's open face, so the mould teeth pull straight out.
- **Printed handle.** The whole handle, y = 0 … 130 mm, is 3-D printed, and its two prongs carry on
  over the throat to y = 175 mm (see [Printed handle](#printed-handle)). The throat is bonded into
  the slot between the prongs with a structural methacrylate adhesive.
- **Bolts.** Two DIN 912 M4 × 25 cap screws go through the prongs and the throat at y = 144 and
  156 mm, into DIN 934 nuts in hex pockets on the back face. The holes in the blade are drilled at
  assembly, through the handle's printed holes. The bolts clamp the bond while it cures and keep the
  handle on if the bond ever lets go.

## Printed rib support moulds

| | |
|---|---|
| ![The two printed moulds as printed: top plates behind, bottom plates in front, each rib support floating between its two plates](output/render/paddles_3d_mould_print.png) | ![Printed moulds drawing PB-MO-006](output/mould/PB-MO-006_printed_rib_support_moulds.png) |

Each paddle has its own two-part mould, printed in PLA. `python tools/export_mould.py` writes the 4
plates to [`output/mould/`](output/mould), and drawing
[`PB-MO-006`](output/mould/PB-MO-006_printed_rib_support_moulds.pdf) covers them: the bottom plate's
face, the top plate's face, a section through the closed mould, a detail of the teeth and a dowel
pin, the hardware, the print settings and the moulding steps.

| Plate | File (`.stl` + `.step`) | Thickness | Size | PLA, solid |
|---|---|---|---|---|
| Elongated bottom | `mould_elongated_bottom` | 15 mm: 10 mm cavity on a 5 mm floor | 244 × 304 mm | 0.83 kg |
| Elongated top | `mould_elongated_top` | 15 mm: 6.6 mm plate + 8.4 mm teeth | 244 × 304 mm | 0.69 kg |
| Hybrid bottom | `mould_hybrid_bottom` | 15 mm: 10 mm cavity on a 5 mm floor | 234 × 304 mm | 0.77 kg |
| Hybrid top | `mould_hybrid_top` | 15 mm: 6.6 mm plate + 8.4 mm teeth | 234 × 304 mm | 0.65 kg |

- **How it works.** The bottom plate holds the cavity with the bottom-flute teeth standing in it.
  The top plate's teeth go into the gaps between them. The 1.6 mm gaps between neighbouring teeth
  form the webs, the 1.6 mm gap between each tooth's tip and the opposite floor forms a land, the
  5 mm band round the cavity forms the frame, and the toothless throat end forms the solid zone. The
  top plate seats flat on the parting face, so the cavity is exactly 10 mm deep, and the closed
  mould is 21.6 mm (15 + 6.6): the teeth sit inside the cavity. The CAD check finds zero overlap
  between the two plates and between each plate and the part, and each closed cavity matches its
  rib support exactly.
- **No bolts.** A 6.6 mm printed plate bends between screws at its edge, so screws alone cannot
  close the mould evenly. Two flat platens (12 × 300 × 340 mm aluminium) push on the whole of both
  back faces instead. The lower platen lies on 3 steel box bars, 50 × 50 × 4 × 400 mm, that run along
  the mould, and 3 more bars lie on the upper platen above them. An F-clamp at each end of each pair
  of bars pulls the pair together: 6 clamps. At 6 kN per pair of bars, each bar bends about 0.1 mm.
  A 12 mm platen clamped only at its edges would bow about 4.5 mm. A press does the same job.
- **Dowel pins.** 2 ISO 2338 Ø6 h8 × 20 steel pins are bonded flush into the top plate's back face
  with a drop of cyanoacrylate. An h8 pin slides in a reamed Ø6 H7 hole (0–0.03 mm clearance), and a
  press fit does not hold a pin in PLA, so the adhesive keeps the pins in the top plate. They stand
  13.4 mm out of its parting face and go into the bottom plate's holes 6.6 mm before the teeth meet:
  the teeth interleave only in the last 6.8 mm of the stroke. `PrintSpec.check()` fails the build if
  the pins would not lead the teeth by at least 3 mm, or would reach through the bottom plate.
- **Features:** a 2 mm land round the cavity, then a 2 × 1.5 mm resin overflow groove with 6 vents;
  0.5 × 45° chamfers on every tooth's tip and root edges and round the cavity floor; 2 pry notches
  at the parting face; the plate's name cut 0.6 mm into each back face.
- **Printing.** Print each plate back face down (cavity or teeth up), with no supports. The bed
  must be 250 × 310 mm or larger (the Elongated plates; the Hybrid plates need 240 × 310). Use a
  0.4 mm nozzle, 0.12–0.16 mm layers for the teeth, at least 5 walls, 6 top and bottom layers and
  40 % gyroid infill. Then ream the dowel holes to Ø6 H7 and bond the 2 dowel pins flush into
  each top plate's back face. The 4 plates are 2.95 kg of PLA printed solid, less with infill.
- **Moulding steps** (full list on PB-MO-006 and in the booklet):
  1. Dry fit. Print the trial rib supports (below) in PLA and close each mould on its own: the top
     plate must seat at all points, and the closed mould must be 21.6 ± 0.2 mm.
  2. Sand the faces that touch the resin (P400 → P800), seal them with an epoxy coat, then apply
     wax ×3 + PVA.
  3. Mix the forged carbon: about 264 g for the Elongated and 252 g for the Hybrid, each half
     chopped carbon tow (10–25 mm) and half epoxy by mass, which is about 40 % fibre by volume.
     That is the part plus 10 %. With the top plate off, the cavity holds about 1.8 times the
     part's volume, so pack the charge firmly.
  4. Pack the cavity: the gaps between the teeth first, then the frame, then the solid throat zone.
  5. Lower the top plate with its pins into the dowel holes and push it down by hand.
  6. Put the mould between the platens and the steel bars on 2 battens, fit the 6 F-clamps and
     tighten them a little at a time in a cross pattern until the top plate seats. Excess resin
     leaves through the groove and the vents. Cure for 24 h at room temperature under the clamps.
  7. Split the mould at the pry notches and ease the part out from the throat end with a plastic
     wedge. Trim the flash. The two bolt holes are drilled at assembly, through the handle
     (PB-GR-002).
- **Temperature.** PLA softens near 55 °C, so use a room-temperature-cure epoxy. For a warm cure,
  print the moulds in PETG, ASA or PA-CF, or machine the stack mould in aluminium (next sections).

## Machined stack mould

| | |
|---|---|
| ![Stack mould, opened up: top plate, main plate with the Elongated rib support lifted out, bottom plate with the Hybrid one](output/render/paddles_3d_mould.png) | ![Mould drawing](output/mould/PB-MO-003_rib_support_stack_mould.png) |

One aluminium stack mould makes both rib supports at once, and takes a warm cure. Drawing
[`PB-MO-003`](output/mould/PB-MO-003_rib_support_stack_mould.pdf) covers it, and
`python tools/export_mould.py` writes its plates to [`output/mould/`](output/mould):

- `mould_main_plate` (`.stl` + `.step`), the 30 mm main plate;
- `mould_top_plate` and `mould_bottom_plate` (`.stl` + `.step`), the two clamp plates.

The STEP files are for machining (next section). Two Ø6 H7 dowel holes through all three plates
(on the bolt line near the head, mirror images) take 2 ground Ø6 × 50 pins that align the closed
stack; they also locate the plates on the CNC fixture.

- **How it works.** The stack is three plates, 50 mm in all when closed (10 + 30 + 10):

  | Plate | Thickness | What it holds |
  |---|---|---|
  | Top clamp plate | 10 mm, plus 8.4 mm teeth | the Elongated's top-flute teeth, on its underside |
  | Main plate, top 10 mm | 30 mm in all | the Elongated cavity: a 10 mm pocket with the bottom-flute teeth standing in it |
  | Main plate, middle 10 mm | | a solid web between the two cavities |
  | Main plate, bottom 10 mm | | the Hybrid cavity, the same way up from the bottom face |
  | Bottom clamp plate | 10 mm, plus 8.4 mm teeth | the Hybrid's top-flute teeth |

  - Closing the stack slides each clamp plate's square teeth between the main plate's. The 1.6 mm
    gaps between neighbouring teeth form the webs, the 1.6 mm gap between each tooth's tip and the
    opposite floor forms a land, the 5 mm band around each pocket edge forms the frame, and the
    toothless throat end forms the solid zone.
  - Each clamp plate seats flat on the main plate, so each cavity is exactly 10 mm deep and each
    rib support is 1 cm thick.
  - The Hybrid outline fits inside the Elongated one, so both cavities share one 244 × 304 mm
    plate and one ring of bolts. The cavities end at the split line, 125 mm shorter than when the
    carbon ran down to the butt.
  - The 2 dowel pins locate the plates and the 14 through-bolts clamp them. There is no plug any
    more: with the pockets exactly 10 mm deep, the clamp plates close flat.
- **Smooth closing.** Both long edges of every tooth are chamfered 0.5 × 45°, at the tip and at the
  root, on all four toothed faces (both faces of the main plate and both clamp plates):
  - the tip chamfers are lead-ins: each tooth finds its gap as the stack closes, instead of square
    edges catching on each other;
  - across each bend of the rib, one plate's tip chamfer sits opposite the other plate's root
    chamfer and parallel to it, so the rib's wall keeps its thickness round the bend and the part
    has no sharp edges to tear out;
  - the cavity floor is also chamfered 0.5 × 45° where it meets the pocket wall, all round, which
    breaks the rib support's bottom edge.
- **Release.** The webs lean 1.5°, so every flute, and so every tooth, is 0.44 mm wider at its open
  face than at its floor, and the teeth pull straight out. The 45° ramps at the flute starts lean
  the same way. The CAD check finds zero overlap between the plates and the parts, and each closed
  cavity matches its rib support exactly.
- **Sizes.** All three plates are 244 × 304 mm: the main plate 30 mm, each clamp plate 10 mm plus
  8.4 mm teeth. The teeth sit inside the cavities when the stack is closed, so only the 10 mm
  plates add to the 50 mm.
- **Features:**
  - around each pocket: a 2 mm land, then a 2 × 1.5 mm resin overflow groove, with 6 vents;
  - 14 × M6 bolts through all three plates (60 mm long);
  - 2 × Ø6 H7 dowel holes through all three plates;
  - 0.5 × 45° chamfers on every tooth's tip and root edges, and round each cavity floor;
  - 2 pry notches at each parting face.

  There are no ejector holes.
- **Moulding.** The steps are those of the printed moulds, with both cavities filled before the
  stack closes: the Hybrid side first, with the main plate Hybrid face up and the bottom plate
  fitted over the pins with 4 bolts, then the Elongated side. Press the stack between two platens
  until both clamp plates seat, then tighten the 14 M6 × 60 bolts. The full list is on PB-MO-003.
- **Woven fabric option.** In either mould you can also drape woven carbon over the bottom teeth
  and let the top plate press it into the ribs; the frame and the throat zone still take chopped
  fill. The tooth gap is `rib_t`: 1.6 mm takes about 6–7 plies of 200 g/m² fabric.

## CNC-machined mould (aluminium)

| | |
|---|---|
| ![Machining blueprint PB-MO-004](output/cnc/PB-MO-004_machining_blueprint.png) | ![CNC machining diagram PB-MO-005](output/cnc/PB-MO-005_cnc_machining_diagram.png) |

The stack mould, machined from aluminium plate (6061-T651, or cast tooling plate such as
ALCA 5 / MIC-6). It is stiffer than the printed moulds, keeps its size and takes a warm cure (up to
120 °C), and its polished cavities release better.

- **Drawings.** [`PB-MO-004`](output/cnc/PB-MO-004_machining_blueprint.pdf) is the machining
  blueprint: the four machined faces in machine orientation with the G54 datum, sections across
  the teeth and along a tooth ramp, the hole table, the tooth table, tolerances, finish and
  material. [`PB-MO-005`](output/cnc/PB-MO-005_cnc_machining_diagram.pdf) is the CNC machining
  diagram: the order of the set-ups, the fixture set-up (pins, bolts, toe clamps, G54), the
  toolpaths of each face program coloured by tool, the tool list with cutting data, the program
  list and the simulation check.
- **Set-ups.** One 20 mm fixture plate carries the mould's own bolt pattern (tapped M6) and the 2
  dowel pins, so it locates all three plates and both faces of the main plate:

  | Program | Set-up | VMC | Router |
  |---|---|---|---|
  | O0100 | OP 00 fixture plate: tapped bolt pattern with drill reliefs, dowel holes, clamp studs, relief groove under the profile | 6 min | 0.5 h |
  | O0110 | OP 10 main plate blank (30 mm): spot, 14 bolt holes, 2 dowel holes reamed H7 | 4 min | 0.3 h |
  | O0210 | OP 10 clamp plate blanks (20 mm), run twice | 3 min | 0.2 h |
  | – | press the 2 dowel pins into the fixture | | |
  | O0120 | OP 20 main plate face A on the pins, 14 bolts: Elongated cavity, teeth and their chamfers, ramps, groove, vents, notches | 84 min | 3.0 h |
  | O0130 | OP 30 main plate turned over about X: Hybrid cavity (the same operations), then the outer profile | 95 min | 3.9 h |
  | O0220 / O0320 | OP 20 top / bottom clamp plate, teeth up, toe clamps on the waste: seat face, teeth and their chamfers, ramps, notches; M0 to fit the bolts, then the profile | 84 / 85 min | 4.1 / 4.1 h |

  That is about 6.1 h on a VMC and 16.4 h on a router, with O0210 run twice. The blanks are 320 × 260 mm
  (445 × 260 before the split). Two toe clamps a side hold the waste beside the throat end and one each tip corner,
  all clear of the profile cutter by 3.7 mm or more.
- **How the teeth are cut.** The cavity floor (and the clamp plates' seat face) sits at Z−10 and
  the teeth stand 8.4 mm tall on it. The floor finish (T3, Ø6) runs right up to the teeth. On the
  main plate the teeth stop at the frame line, 5 mm from the pocket wall, and neither the Ø8
  roughing cutter nor the Ø6 fits into that strip. A Ø4 end mill (T15) follows the strip down in
  steps of about 1 mm (0.5 mm on a router), then cuts its floor. It also finishes the tooth ends and the sides cut off by the
  frame line, which stay vertical as in the CAD. Then:
  1. A Ø4 end mill with a 0.5 × 45° corner chamfer (T16) finishes the pocket wall at full depth
     and leaves the floor chamfer all round. A Ø6 there would cut 1 mm into the tooth ends.
  2. A Ø6 end mill with a 0.5 × 45° corner chamfer (T14) runs along the foot of every tooth side
     and leaves the root chamfer. Where the frame line clips a tooth's corner, it feeds down from
     above the tooth tips.
  3. The tooth sides lean 1.5° (the web draft), so a 1.5°/side tapered end mill (T4) finishes each
     side in one pass, just above the root chamfer.
  4. A 90° chamfer mill (T13) breaks both tip edges of every tooth.
  5. The 45° ramps at the handle ends are finished with a Ø6 ball nose. Its path comes from a drop
     cutter on the exact tooth surface, chamfers included.

  Everything else is 2.5-D: zig-zag roughing with ramped entries, then climb-milled finishing
  passes.
- **Programs** in [`output/cnc/`](output/cnc):
  - `iso/O*.nc`: Fanuc / Haas style, one program per set-up, with tool changes, G43 tool lengths,
    canned drilling cycles and coolant.
  - `generic/<program>/NN_Tn_*.nc`: GRBL / LinuxCNC / Mach3 style, one file per tool, plain G0/G1
    with the drilling written out. Touch off each tool at Z0 before its file.

  G54 is X0 at the paddle butt reference (the printed handle's butt, off the plate: the cavity
  starts at the split line, X130; X runs along the plate, with the handle towards −X), Y0 on the
  centre line and Z0 on the top of the stock. Probe the two dowel pins: X0 Y0 lies 388.14 mm in −X
  from their mid-point. The tool list (16 tools, T1–T16 = H1–H16) is on PB-MO-005. All
  feeds and speeds are starting values, so prove them on scrap first.
- **Checked by simulation.** `python tools/verify_cnc.py` runs every program on a 0.25 mm stock
  model. It sweeps each real tool shape and checks for rapids into stock, cutting beyond the
  flutes, plunges and hits on the bolt heads and clamps. It then compares the finished faces with
  the mould STLs (`verify_report.json`, `verify_*.png`).
  - All programs pass these checks. The only exception is the fixture's relief bores, which plunge
    by design.
  - The finished faces, tooth chamfers included, match the CAD within ±0.03 mm, except where the
    design cannot be met exactly by a rotating tool:
    - R3 tool radius in the two cavity corners at the blade end and in the notch corners;
    - the 0.4 × 45° chamfers on the bolt holes.

## Trial rib support STL

`python tools/export_rib_support.py` writes one STL per paddle to
[`output/rib_support/`](output/rib_support). It is the whole rib support in one piece, as moulded (the bolt
holes are drilled at assembly), lying flat in its print orientation (z = 0 … 10 mm), centred on x = y = 0, in mm.
It is a single closed body.
Uses:
- print it in PLA to check that its mould closes (step A2 of the booklet);
- print it in PA-CF as a printed alternative to the moulded part. That hasn't been checked with
  the 3 mm skins or with REV Q's ribs; with 0.3 mm skins and the sine wave it was the REV D build,
  which failed the strength check.

| File | Size (mm) | Mass, PA-CF (PETG / PLA) | Printer bed |
|---|---|---|---|
| `elongated_rib_support.stl` | 200 × 260 × 10 | 189 g (203 / 199 g) | ≥ 266 × 206 mm (300 mm class) |
| `hybrid_rib_support.stl` | 190 × 260 × 10 | 181 g (194 / 190 g) | ≥ 266 × 196 mm (300 mm class) |

Print it at 100 % infill (the 1.6 mm webs and lands are 4 perimeters of a 0.4 mm nozzle), 0.2 mm
layers and no supports. The checks (closed mesh, bodies, volume, bed fit) are in
`rib_support_report.json`.

## Weight

| Elongated | Mass |
|---|---|
| Rib support, moulded carbon (1.5 g/cm³) | **240 g** |
| – solid throat zone, y = 130 … 175 | 55 g |
| – 5 mm frame | 45 g |
| – ribs and grooves: webs, lands and ramps | 140 g |
| Skins, 2 × 3 mm woven carbon/epoxy (1.55 g/cm³) | **421 g** |
| Printed handle (CARBON MATRIX surface, PETG, solid from y = 45; below that 1.8 mm walls + 25 % gyroid) | 151 g |
| 2 × M4 screws + 2 nuts | 9 g |
| **Paddle** | **821 g** (Hybrid 781 g) |

REV Q's 5 mm frame and 5 ribs take 61 g off REV P's rib support (301 g, 10 mm frame and 8 narrow
ribs), so the paddle is 61 g lighter (REV P 882 g). The balance point is 228 mm from the butt
(REV P 232 mm) and the swing weight about a pivot 100 mm from the butt is 218 kg·cm² (REV P 244;
Hybrid 196 against 218). A normal paddle is about 100–130 kg·cm².

Most paddles weigh 210–240 g; the two 3 mm skins alone weigh nearly twice that. Here is what each
change does (Elongated, same hand check; strength in the next section):

| Change | Thickness | Skins + rib support | Paddle | Strength at 500 N |
|---|---|---|---|---|
| **As built: 3 mm skins, webs 1.6** | 16 mm | 421 + 240 g | **821 g** | carbon passes by far (RF 7.8 under the ball); printed handle RF 0.76 on a tip hit |
| 3 mm skins, webs 1.0 | 16 mm | 421 + 193 g | 774 g | the same (RF 7.6 under the ball) |
| 2 mm skins | 14 mm | 281 + 240 g | 684 g | carbon passes (RF 3.4 under the ball); handle RF 0.82 |
| 1 mm skins | 12 mm | 140 + 240 g | 547 g | carbon at its limit (RF 1.00 under the ball); handle RF 0.87 |
| 0.6 mm skins | 11.2 mm | 84 + 240 g | 492 g | **fails**: RF 0.64 under the ball, buckling RF 0.83; handle RF 0.89 |
| 0.3 mm skins (REV N's skins) | 10.6 mm | 42 + 240 g | 452 g | **fails**: RF 0.45 under the ball, buckling RF 0.14; handle RF 0.90 |

The skins are the quickest saving, and they leave the mould as it is, but REV Q's wide middle rib
limits how thin they can go. Under it the bottom skin spans 41.6 mm between lands (Hybrid 31.6 mm),
against 10.2 mm with REV P's 8 narrow ribs, so a 2 mm skin is the thinnest with a margin. With
REV P's ribs a 1 mm skin had RF 14 there. A 1.0 mm web is hard to fill with chopped fibre; woven
fabric draped in the mould (4–5 plies) suits it better, and the mould's tooth gaps change with it.
Beyond the skins and the webs, the frame and the throat zone weigh 100 g and the handle 151 g.
Other options:
- a handle printed on its side, so its layers run along it (RF 1.37 solid at 500 N). That margin
  could pay for some infill, but this hasn't been checked;
- a stronger plastic for the handle (PA-CF).

The throat zone has to stay solid where the prongs grip it.

## Printed handle

![Printed handle interface drawing](output/grip/PB-GR-002_printed_grip_interface.png)

The whole 13 cm handle is 3-D printed. Its outside is your rev-8 printed grip (`pickleball_grips/` on
branch `claude/kind-volta-vs8ck6`, commit `c594433`); the default is CARBON MATRIX, and any of the ten
surfaces fits. `python tools/export_cad.py` builds it from the grip's STL and writes the print files
to [`output/handle/`](output/handle). Drawing
[`PB-GR-002`](output/grip/PB-GR-002_printed_grip_interface.pdf) shows how it fits.

How the handle is made from the grip:
- the grip's slot and its sealed hollow core are filled, so the handle is solid;
- its slit top is replaced by a smooth collar from y = 114 mm to the split line, y = 130 mm: the grip's
  section at y = 100 mm, slightly inset, carried straight up;
- above the split line the collar carries on as two prongs to y = 175 mm, one on each face of the
  blade. Each prong is 6.7 mm thick and tapers over its last 15 mm to 1.5 mm at the tip, with R8 corners;
- the slot between the prongs is 16.4 mm: the blade (16 mm) plus a 0.2 mm bond line each face. In
  plan it follows the blade outline plus 0.2 mm, so from y = 130 to 139 mm, where the collar is wider
  than the throat, the handle also wraps the throat's edges. The slot floor is at y = 129.5 mm, which
  leaves a 0.5 mm gap under the blade's end, with R1 fillets in its corners;
- two bolt holes at y = 144 and 156 mm: Ø4.3 through, with a Ø7.5 × 4.5 counterbore on the front face
  for the screw head and a 7.2 AF × 4.5 hex pocket on the back face for the nut. Each leaves 2.2 mm
  of prong under the head or the nut.

**Print it** butt down with no supports, in PETG, at 100 % infill from y = 45 mm up (a height-range
modifier in the slicer); below that, 1.8 mm walls and 25 % gyroid are enough. That is about 151 g
(188 g fully solid). The strength check needs the solid print: with walls only, the top of the hand
is RF 0.34. PETG is tougher than PLA under impact; PA-CF is stronger still.

| File | What it is |
|---|---|
| `output/handle/06_carbon_matrix_handle.stl` | the handle with the CARBON MATRIX surface, print orientation (the 3-D model uses this one) |
| `output/handle/01_vortex_grip_handle.stl` | the same with the VORTEX GRIP surface |
| `output/handle/fit_test_slot.stl` | three blocks on one base, each with a 12 mm deep slot through it: 16 mm + 0.1 / 0.2 / 0.3 mm each face (1, 2 and 3 dimples) |
| `python tools/export_cad.py --all-handles` | every one of the ten surfaces (the grip branch must be fetched) |

**Assembly**
1. Print the fit-test coupon first and try it on the finished blade's throat (skins on). If +0.2 is
   tight or loose, set `prong_clear` in `HandleSpec` (`paddle/geometry.py`) and rebuild.
2. Dry-fit the handle on the throat, square to the face, with the blade's end 0.5 mm off the slot
   floor. Drill the blade Ø4.3 through the two printed holes.
3. Abrade the throat where the prongs cover it (35 mm wide, y = 130 to 175 on both faces; the throat
   flares out past the prongs) and the slot faces (P120), and degrease them. Spread a structural
   methacrylate adhesive for plastics on that area and slide the handle back on to the same place.
4. Fit the two DIN 912 M4 × 25 screws, with the DIN 934 nuts in their hex pockets and a medium
   threadlocker, snug (about 0.6 N·m). Wipe off the squeeze-out and cure for 24 h.

The rev-8 grips' own slot (16.0 mm) plays no part: the handle is made from the grip's outside and
the slot is filled, so the grips don't need regenerating.

## Strength

The lay-ups since REV D are checked by hand (`python tools/hand_check.py` →
`analysis/hand_check.json`). The CalculiX model meshes the skins as solid tetrahedra, which doesn't
work for a 0.3 mm skin, and it models REV C's paddle, with carbon down to the butt and no printed
handle. The method has three parts:
1. The paddle is treated as a cantilever from the grip clamp, with skins and core section by section.
2. The skin between two bond lands is treated as a clamped strip under the ball's contact pressure,
   including membrane stretching.
3. The skin is checked for buckling between the lands.

The same method run on REV C (4 / 8 / 4) is compared with REV C's FEA results. Skin stress is scaled
by the FEA/beam ratio (×1.42) and deflection by ×1.66. Core stress is quoted as plain beam bending.
REV C is 16 mm thick too, with 4 mm skins, so the calibration case is close to REV Q.

The moulded core is taken as chopped carbon/epoxy with E = 25 GPa and a 120 MPa bending
allowable. That is conservative for a hand-packed part with some voids; pressed SMC-grade parts
reach 35–40 GPa and about 250 MPa.

| 500 N ball impact | REV C 4 / 8 / 4 (FEA) | REV N: 0.3 / 10 / 0.3 | **REV Q: 3 / 10 / 3** | Allowable |
|---|---|---|---|---|
| Skin stress in a carbon handle just above the hand, tip hit (REV M had one; REV N to Q have no carbon there) | 141 MPa (RF 3.6) | 556 MPa (RF 0.90) | **145 MPa (RF 3.44)** | 500 MPa (compression) |
| Same, sweet-spot hit | – | 359 MPa (RF 1.39) | **94 MPa (RF 5.34)** | 500 MPa |
| Core bending stress there, tip hit | 17.5 MPa (local peak) | 154 MPa (RF 0.78) | **27 MPa (RF 4.50)** | 120 MPa moulded |
| Same, sweet-spot hit | – | 99 MPa (RF 1.21) | **17 MPa (RF 6.98)** | 120 MPa |
| Unsupported skin between two lands (REV Q: the bottom skin under the middle rib) | 13.8 mm | 10.2 mm | **41.6 mm** (Hybrid 31.6) | – |
| Skin between two lands, under the ball | ≈ 4 MPa | 378 MPa (RF 1.32) | **64 MPa (RF 7.8)** | 500 MPa |
| Skin buckling between lands (over the flutes, y ≥ 185), tip hit | not critical | 69 MPa vs 170 MPa critical (RF 2.46) | **13 MPa vs 1 027 MPa critical (RF 82)** | – |
| Same, sweet-spot hit | – | 35 MPa (RF 4.92) | **6 MPa (RF 164)** | – |
| Tip deflection, tip hit (in brackets: with the printed handle) | 3.85 mm | ≈ 25 mm (≈ 18 mm) | **≈ 4 mm (≈ 9 mm)** | – |

The blade is the `REV_Q` entry of `analysis/hand_check.json`. `REV_P` is the same lay-up with
REV P's 8 narrow ribs, and `REV_K` is those 8 ribs with 0.3 mm skins, REV N's blade. All three are
computed as if the carbon ran down through the handle, as REV M's did; the printed handle is the
`printed_handle` entry. REV D (printed PA-CF core), REV E (11 waves),
REV F and REV G are there too, for reference: all 0.3 / 10 / 0.3, with the moulded core except REV C
and D. The buckling check covers the skin over the flutes, which start at y = 185 mm above the solid
throat. (REV N's README quoted RF 1.25 there, REV M's figure from before the throat ran to 175 mm.)

What this means:

1. **The blade.** The widest unsupported skin is the bottom skin under the middle rib: 41.6 mm on
   the Elongated and 31.6 mm on the Hybrid, against 10.2 mm between REV P's lands. A 3 mm skin over
   that span still has RF 7.8 under the ball and RF 82 against buckling, and the carbon is at RF 3.4
   or more everywhere. The skins give nearly all the bending stiffness, so the blade is as stiff
   as REV P's, about six times as stiff as REV N's.
2. **The handle zone.** REV M's 30 mm carbon handle failed a 500 N tip hit (skin RF 0.90, core
   RF 0.78). REV N to Q have no carbon there: the printed handle carries the hand's moment, and the
   carbon starts inside the socket, where the prongs share the moment with it (next section). With
   3 mm skins a carbon neck would be about four times as stiff as the printed handle (EI 5.3 against
   1.3–1.4 × 10⁸ N·mm²), so the real tip deflection is the bracketed figure, about 9 mm.
3. **At a realistic 340 N peak hit** (500 N includes a 1.5 safety factor) everything passes; the
   printed handle is the lowest, at RF 1.12.

### The printed handle

The hand is modelled as two reactions at the ends of the grip band (y = 14 and 112 mm, as in the
FEA). Inside the band the moment falls from the clamp moment at the top of the hand to zero at the
heel. Below the split line the printed handle carries it alone, as a solid section (walls only below
y = 45 mm). The handle prints butt down, so bending pulls the layers apart: the allowable is 25 MPa
across the layers. In the socket the prongs and the blade share the moment in proportion to their
stiffness, and the bond passes it from one to the other. The handle's outside is the grip's, so the
thicker the blade, the thinner the prongs: 6.7 mm each on the 16 mm blade (9.4 mm on REV N's 10.6 mm).

| 500 N ball impact | Tip hit (LC2) | Sweet spot (LC1) | Allowable |
|---|---|---|---|
| Handle, walls only, y = 44 (1.8 mm walls) | 23.3 MPa (RF 1.07) | 15.3 MPa (RF 1.64) | 25 MPa |
| Handle at the top of the hand, y = 112 | 27.3 MPa (RF 0.92) | 17.9 MPa (RF 1.39) | 25 MPa |
| Collar just below the split line, y = 129 | 27.2 MPa (RF 0.92) | 17.1 MPa (RF 1.46) | 25 MPa |
| Prongs where they leave the collar, y = 139, 6.7 mm each (they carry it all until the bond takes over) | **33.0 MPa (RF 0.76)** | 20.2 MPa (RF 1.24) | 25 MPa |
| Prongs at the bolt holes, y = 144 / 156 (8 % / 4 % of the moment: the 3 mm skins make the blade far stiffer) | RF 7.09 / 13.5 | RF 11.8 / 23.4 | 25 MPa |
| Carbon skin at the bolt holes, y = 144 / 156 (net section, Kt 3) | 172 MPa (RF 3.49) / 86 MPa (RF 6.94) | RF 5.79 / 12.0 | 600 MPa (tension) |
| Bond, 30.0 cm² on both faces of the throat, average shear | 4.48 MPa (RF 1.78) | 2.82 MPa (RF 2.84) | 8 MPa (methacrylate) |
| Carbon at the prong tips, y = 175, skin / core | RF 23.7 / 30.9 | RF 44.7 / 58.4 | 500 / 120 MPa |
| Carbon blade just beyond the socket, y = 183, skin (FEA factor ×1.42) | 18 MPa (RF 27) | 9 MPa (RF 54) | 500 MPa |

- **At 500 N** a tip hit takes the printed handle past its allowable: RF 0.76 where the thin prongs
  leave the collar, 0.92 at the top of the hand and at the collar. A sweet-spot hit passes (RF 1.24).
- **At 340 N** everything passes; the handle's lowest RF is 1.12.
- **The joint is stronger than the handle.** The bond (RF 1.78), the carbon at the bolt holes (3.49)
  and the prongs at the bolts (7.09) all pass at 500 N, better than on REV N: the 16 mm blade gives
  the bond a longer lever arm and takes most of the moment off the prongs. The bolts sit 14 and 26 mm
  above the split line, out of the first 10 mm, where the prongs still carry the whole moment.
- **The bolts on their own**, if the bond let go, hold up to about a 95 N tip hit (RF 0.19 at
  500 N; each bears on only 2.2 mm of prong below its counterbore or nut pocket): enough to keep
  the handle on while you notice it is loose, but the bond carries the design hit.
- **Material and print direction** (tip hit, the weakest section):

  | Handle | RF at 500 N | RF at 340 N |
  |---|---|---|
  | **PETG, butt down (as specified)** | 0.76 | 1.12 |
  | PLA, butt down | 0.76 | 1.12 |
  | PA-CF, butt down | 1.06 | 1.56 |
  | PETG, printed on its side | 1.37 | 2.01 |

  Printed on its side, the layers run along the handle and bending no longer pulls them apart, but
  the grip surface then needs supports. PLA has about the same layer strength as PETG, but it is
  brittle under impact.
- **Walls only won't do.** With 1.8 mm walls and sparse infill the top of the hand is RF 0.34, so the
  handle prints solid from y = 45 mm. Below that the moment is small enough for the walls (RF 1.07).

Lay-up options at 500 N, all from the same mould (10 mm rib support; Elongated, the same method).
The slot between the prongs follows the blade, so the printed handle changes with the lay-up too:

| Lay-up, web | Thickness | Skin-between-lands RF | Buckling RF (tip) | Printed handle RF (tip), prongs | Bond RF | Paddle |
|---|---|---|---|---|---|---|
| **3 / 10 / 3, web 1.6 (as built)** | 16 mm | 7.8 | 82 | **0.76**, 6.7 mm | 1.78 | **821 g** |
| 3 / 10 / 3, web 1.0 | 16 mm | 7.6 | 78 | 0.76, 6.7 mm | 1.78 | 774 g |
| 2 / 10 / 2, web 1.6 | 14 mm | 3.4 | 24 | 0.82, 7.7 mm | 1.59 | 684 g |
| 1 / 10 / 1, web 1.6 | 12 mm | 1.00 | 3.3 | 0.87, 8.7 mm | 1.37 | 547 g |
| 0.6 / 10 / 0.6, web 1.6 | 11.2 mm | **0.64** | **0.83** | 0.89, 9.1 mm | 1.28 | 492 g |
| 0.3 / 10 / 0.3, web 1.6 (REV N's skins) | 10.6 mm | **0.45** | **0.14** | 0.90, 9.4 mm | 1.22 | 452 g |

- **With REV Q's ribs the skins must be 2 mm or thicker.** The bottom skin spans 41.6 mm under the
  middle rib. A 2 mm skin has RF 3.4 there, a 1 mm skin is at its limit (1.00), and thinner skins
  fail in bending and in buckling. With REV P's 8 ribs (10.2 mm spans) every skin down to 0.3 mm
  passed: a 1 mm skin had RF 14 under the ball.
- **A thicker blade makes a weaker handle.** The handle's outside is fixed by the grip, so every
  millimetre of blade comes off the prongs: RF 0.90 at 10.6 mm, 0.76 at 16 mm. Its other sections
  (RF 0.92 at the top of the hand and at the collar) don't change. To get the handle past 1.0 at
  500 N, print it in PA-CF or on its side, or make the collar and prongs thicker than the grip
  (not checked).
- **What a change involves.** `face_t`, `core_t`, `frame_w`, `rib_profile`, `rib_layout`,
  `n_side_ribs`, `rib_pitch` and `rib_t` in `paddle/geometry.py` drive everything, including the
  mould pocket depth and the teeth. The
  socket (prong length, slot clearance, bolt positions) is in `HandleSpec`.

The full FEA report, [`output/fea/paddle_stress_report.pdf`](output/fea/paddle_stress_report.pdf),
covers the REV C 4 / 8 / 4 lay-up. It stays as the reference the hand check is calibrated against,
and it is close to REV Q: the same 16 mm, with 4 mm skins on an 8 mm core. The 3 mm skins would mesh
as solids again, but the model still has REV C's carbon handle and wave, so checking REV Q by FEA
means modelling the printed handle, its socket and REV Q's ribs first.

## Procedure booklet

| | |
|---|---|
| ![Booklet page: step B2, fill the cavity of the Elongated mould](output/assembly/pages/page-10.jpg) | ![Booklet page: step E3, bond the handle](output/assembly/pages/page-23.jpg) |

[`PB-MA-001`](output/assembly/PB-MA-001_manufacturing_and_assembly.pdf) takes one paddle pair from
the mould to the finished paddles in 20 steps, one step a page. Each page has a 3-D picture of the
step with numbered callouts, the parts and tools it needs, the procedure, the checks and the
warnings. The text is written in ASD-STE100 Simplified Technical English: commands, one action to a
sentence, with WARNING for a risk of injury, CAUTION for a risk of damage and NOTE for information.
[`PB-MA-001_manufacturing_and_assembly.md`](output/assembly/PB-MA-001_manufacturing_and_assembly.md)
has the same text and pictures.

| Phase | Steps |
|---|---|
| A. Mould preparation | A1 Make the moulds · A2 Dry fit the moulds · A3 Prepare the cavities |
| B. Rib support moulding | B1 Mix the charge · B2 Fill the cavity · B3 Close the mould · B4 Press and cure · B5 Demould the part · B6 Remove the flash |
| C. Blade lay-up | C1 Cut the skins · C2 Lay up the blade · C3 Press the blade · C4 Finish the edges |
| D. Handle printing | D1 Test the slot fit · D2 Print the handle |
| E. Final assembly | E1 Dry fit the handle · E2 Drill the bolt holes · E3 Bond the handle · E4 Install the screws · E5 Inspect the paddle |

Before the steps come a cover, the safety rules, the parts list on an exploded view, the tools and
materials, and a process flow. Four steps end with a 24 h cure (the mould's seal coat, the rib
support, the skin bond and the handle bond), so the build takes at least 4 days. The numbers in the
booklet (charges, masses, the handle's infill zones, slot and hole sizes) come from the same
parameters as the drawings.

## Output files

| File | What it is |
|---|---|
| [`output/paddle_drawing_set.pdf`](output/paddle_drawing_set.pdf) | All 11 drawing sheets in one PDF |
| `output/<design>/*_sheet1_general_arrangement.(pdf/svg/png)` | **General arrangement**, A3, 1:2, first angle: front view with the printed handle and the split line, side view with the 3/10/3 lay-up, section A–A through the rib core, section B–B through the socket (the prongs on the throat), isometric view of the carbon blade, notes |
| `output/<design>/*_sheet2_template_1to1.(pdf/svg/png)` | **Full-size skin template** (the blade), A3 portrait, 1:1: tangent points, arc centres, coordinate table, split line, bolt holes, core-frame and solid-zone reference lines, scale-check bars |
| `output/<design>/*_sheet3_rib_core.(pdf/svg/png)` | **Rib support**: plan view 1:2 with lands, flute ramps, the split line and the bolt holes, section C–C across the ribs 1.5:1, section D–D through the ramp 2:1, material and moulding notes |
| `output/grip/PB-GR-002_printed_grip_interface.(pdf/svg/png)` | **Printed handle – blade interface** (both paddles): the handle on the blade's throat, section E–E across the handle, G–G across the socket and F–F along it through the M4 bolts, the slot fit-test coupon, bill of materials, notes |
| `output/handle/<grip>_handle.stl`, `output/handle/fit_test_slot.stl` | **Printed handle** print files (butt down) and the slot fit-test coupon |
| `output/<design>/*_profile.dxf` | 1:1 cut profile of the skins (the blade, mm) for CNC / laser: closed polyline with true arcs |
| `output/mould/PB-MO-006_printed_rib_support_moulds.(pdf/svg/png)` | **Printed rib support moulds** (one per paddle): the bottom and top plate faces 1:3, section X–X through the closed mould, detail Y of the teeth and the flush bolting, the plates as printed, hardware, print settings, moulding steps |
| `output/mould/mould_elongated_bottom.stl` / `_top.stl`, `mould_hybrid_bottom.stl` / `_top.stl` (+ `.step`) | **Printed mould plates**, in print orientation (back face on the bed) |
| `output/mould/PB-MO-003_rib_support_stack_mould.(pdf/svg/png)` | **Rib support stack mould** (both paddles): main plate top and bottom faces 1:3, section X–X through the closed stack 1:2, detail Y 2:1, hardware, moulding steps |
| `output/mould/mould_main_plate.stl`, `mould_top_plate.stl` / `mould_bottom_plate.stl` (+ `.step`) | **Stack mould plates** (aluminium, machined), plus `mould_report.json` (sizes, charges, cavity checks for both kinds of mould) |
| `output/cnc/PB-MO-004_machining_blueprint.(pdf/svg/png)` | **Machining blueprint** (A2, blueprint colours): the four machined faces 1:3 with G54, sections A–A, B–B, C–C 2:1, hole table, tooth table, tolerances, finish |
| `output/cnc/PB-MO-005_cnc_machining_diagram.(pdf/svg/png)` | **CNC machining diagram** (A2): process, fixture set-up, toolpaths by tool, tool list, programs, simulation check |
| `output/cnc/iso/*.nc`, `output/cnc/generic/*/*.nc` | **G-code**: ISO programs (VMC) and generic per-tool files (router), plus `cnc_report.json` (operations, times), `toolpaths.json`, `verify_report.json` and `verify_*.png` (simulation) |
| `output/rib_support/<design>_rib_support.stl` | **Trial rib support**, one piece, plus `rib_support_report.json` |
| `output/assembly/PB-MA-001_manufacturing_and_assembly.(pdf/html/md)` | **Manufacturing and assembly booklet**, A4, 25 pages, plus `pages/page-NN.jpg` (page previews), `annotated/<step>.jpg` (the step pictures with their callouts) and `steps/<step>.jpg` (the plain renders) |
| `output/cad/<design>_assembly.step` | 3-D assembly: skins, rib support, 2 screws and 2 nuts (named solids) |
| `output/cad/<design>_assembly.3mf` | The same assembly with the printed handle (a mesh, so it is not in the STEP) |
| `output/cad/<design>_rib_core.step` / `.stl`, `output/cad/<design>_<part>.stl` | The rib support and every other part, in mm |
| `output/render/paddles_3d_*.png` | Photoreal renders: hero, cutaway, exploded with the printed handle and bolts (each design), the handle pulled off the blade, the opened stack mould with the moulded rib support, the two printed moulds as printed |
| `output/render/paddles_2d_render.(png/svg)` | 2-D presentation render (face and 3/4 views) |
| `analysis/hand_check.json`, `analysis/mass_properties.json` | Strength hand check (REV C calibration; REV D, E, F, G and K with 0.3 mm skins; REV P with 8 narrow ribs; REV Q = the current 3 / 10 / 3 blade; the printed handle) and masses |
| `output/fea/paddle_stress_report.pdf`, `output/fea/fea_*.png`, `analysis/fea/*.json` | REV C FEA report, figures and raw results (4 / 8 / 4 lay-up) |
| `reference/grips/*.stl` | Copies of the CARBON MATRIX and VORTEX GRIP STLs from the grip branch (the handle surfaces), and the old rev-8 slot coupon |
| [`reference/cad_outline_vs_your_templates.jpg`](reference/cad_outline_vs_your_templates.jpg) | The CAD outline overlaid on your template photos |

**Printing the template.** Print the sheet-2 PDF on A3 at **100 % / "Actual size"**, with no
fit-to-page. Check the 100 mm and 50 mm bars before cutting.

## How the shapes were derived

The specified dimensions (390 overall, 260 blade, 130 × 30 handle, 200 / 190 wide) are exact. The
radii and the taper angle were measured from your photos. The elongated values come from the white
template, segmented and scaled to 200 × 390. The hybrid values come from the pen sketch, rectified
to the 190 × 260 blade.

| Feature | Measured (left / right) | Used |
|---|---|---|
| Elongated tip corners | R47.6 / R47.8 | R48 |
| Hybrid crown | ≈R150 | R150 |
| Hybrid crown shoulders | R26.6 / R27.4 | R30 |
| Bottom shoulder radius | R21.7 / R26.0 (EL), R25.0 / R27.3 (HY) | R25 |
| Taper angle | 29.1° / 30.2° (EL), 28.2° / 30.6° (HY) | 30° |
| Throat | EL: hidden under tape, almost sharp; HY: ≈R15 | R15 |

The CAD outline matches your elongated template's corners and sides to within about 1 mm, and your
hybrid sketch to about 1 mm RMS everywhere. On the **elongated**, the bottom taper sits about 5 mm
higher than the paper template. That is because the CAD keeps the straight handle at exactly 130 mm
and adds the same R15 throat fillet as the hybrid. Your template's throat is almost a sharp corner,
which concentrates stress, and your pencil arcs show you were already considering R12–R25 there. If
you want the taper exactly where the template is, set `throat_r` to about 6 mm.

## Regenerating / changing the design

```bash
pip install -r requirements.txt
python -m playwright install chromium     # one-off, for PDF/PNG export
python tools/export_cad.py                # STEP / STL / 3MF, handle print files + analysis/mass_properties.json
python tools/export_rib_support.py        # trial rib support, one piece
python tools/export_mould.py              # printed moulds: 4 plates; stack mould: 3 plates (STL + STEP)
python tools/hand_check.py                # strength hand check -> analysis/hand_check.json
python tools/export_cnc.py                # G-code for the aluminium mould (output/cnc, VMC + router)
python tools/verify_cnc.py --generic      # stock-removal simulation of all the programs vs the mould STLs
python build.py                           # drawings (incl. PB-MO-003/004/005/006), templates, DXF, 2-D render
python tools/render_3d.py                 # photoreal renders (Blender 4.x with Cycles on PATH)
python tools/render_steps.py              # step pictures for the procedure booklet (Blender, about 1 h)
python tools/build_procedure.py           # booklet PB-MA-001: HTML, PDF, page previews, Markdown copy
python tools/export_cad.py --grip 03_tessel_block   # the handle with another of the ten grip surfaces
```

A grip STL that is not in `reference/grips/` is copied from the grip branch the first time it is
needed, so fetch that branch first (`git fetch origin claude/kind-volta-vs8ck6`).

The inputs live in `paddle/geometry.py` and `paddle/mould.py`:

- **Outlines** (`ELONGATED`, `HYBRID`): length, width, handle (the split line), where the carbon
  body starts (`body_from`, the split line), thickness, corner and dome radii, shoulder radius, taper
  angle and throat radius.
- **`Construction`**: skin and core thickness, frame width, rib layout (`frame_in`: from the frame
  inward, `n_side_ribs` narrow ribs on each side of one wide middle rib; `periodic`: the wave of
  REV B–P), rib profile (square or sine), pitch, phase, wall, draft (square) and amplitude (sine),
  solid zone and ramp length.
- **`HandleSpec`**: the printed handle's length and collar; the socket (prong length, slot clearance
  and gap, prong taper, tip and floor radii); the bolts, counterbores and nut pockets; material,
  print settings (solid from y = 45 mm) and the allowables across the layers, in bearing and for the
  bond.
  **`GripInterface`** holds the rev-8 grip's slot and slits, which the handle build fills.
- **`MouldSpec`**: main plate and clamp plate thickness (the plate, not counting its teeth), flange,
  land, groove, vents, bolts, dowels and notches. Machining (blanks, fixture, clamps, tools, cutting
  data) is in `paddle/cam_mould.py`. The pocket depth and the teeth follow the core height and
  the rib layout; the web is what the main plate leaves between its two pockets.
- **`PrintSpec`**: the printed moulds: the height of each part (15 mm bottom plate, 15 mm top part
  with its teeth, so a 6.6 mm top plate), the dowel pins (Ø6 × 20, flush in the top plate) and the
  name cut into each back face. `check()` fails the build if the top plate is thinner than 5 mm, or if
  the pins would not lead the teeth by at least 3 mm or would reach through the bottom plate.

Every drawing, the 3-D model, the print files, the mould and the renders are recomputed from those
inputs. `geometry.check()` asserts three things: each outline is closed, it is tangent-continuous
and exactly the specified size, and the specified thickness matches the lay-up.

## Revisions

- **A.** Outlines, general arrangement, full-size templates, DXF, 2-D render.
- **B.** Carbon / wave-rib sandwich construction, closed core frame, grip and screw-locked butt
  cap. Adds the rib-core and grip drawings, 3-D model, photoreal renders and the FEA stress
  analysis. The body now starts 4 mm above the butt-cap base, so the overall length stays 390 mm.
- **C.** Print-ready rib-support STLs. Your rev-8 printed grip replaces the REV B sleeve, wrap,
  collar and butt cap. The body now starts on the grip's 5 mm base, and a DIN 7984 M3 × 12 screw
  into an M3 insert locks the grip. Grip-interface drawing PB-GR-002.
- **D.** Lay-up 0.3 / 10 / 0.3 (10.6 mm thick). The rib support is a single piece again (the
  two-piece dovetail version is gone). Adds a two-half skin-lamination mould and the strength hand
  check, with alternative lay-ups. The rev-8 grip slot (16.0) is flagged for regeneration at 10.6.
- **E.** The rib support is moulded in carbon fibre. The REV D skin mould is replaced by a
  rib-support mould: tray + lid, whose halves carry the wave as interlocking teeth (STL + STEP,
  sheet 4 redrawn, render). The flute ramps are reversed so the teeth release, and the M3 insert is
  bonded into a drilled bore. The printed rib support stays as a trial piece. The hand check is
  extended to the moulded core, and a weight breakdown is added (379 / 362 g).
- **F.** The rib has 8 waves instead of 11 (pitch 18 → 23.5 mm, crests symmetric about the centre
  line), so the tray has 8 teeth. The mould gets a 2 mm plug on the lid that fits into the tray
  pocket, and the tray is 2 mm thicker (22 mm), so the rib support stays 10 mm. The dowel holes and
  the ejector holes are removed: the plug aligns the halves. The hand check covers the new wave
  (358 / 344 g).
- **G.** The rib's frame is 10 mm wide instead of 6 mm, so the mould teeth stop 1 cm from the
  pocket wall. The pitch goes to 22 mm so both paddles keep 8 full teeth in the tray. The tray floor
  is 5 mm instead of 10 mm (tray 22 → 17 mm thick, M6 × 40 bolts). 394 / 379 g.
- **H.** One stack mould for both paddles replaces the two tray-and-lid moulds: a 30 mm main plate
  (Elongated cavity in the top 10 mm, 10 mm web, Hybrid cavity in the bottom 10 mm) between two
  20 mm clamp plates that carry the top-flute teeth. The clamp plates close flat (no plug); M6 × 80
  bolts through the stack. New shared drawing PB-MO-003; each paddle drawing is now 3 sheets.
- **J.** The clamp plates are 10 mm plates (19.4 mm with their teeth), so the closed stack is
  50 mm instead of 70 mm; M6 × 60 bolts. (I is not used as a revision letter.)
- **K.** Square-wave rib: flat 11.9 mm lands against each skin joined by 1.6 mm webs square to the
  faces (1.5° draft), pitch 21.2 mm (8 waves, no sliver teeth beside the frame). The mould teeth
  become square, 8.4 mm deep. The unsupported skin drops from 17 to 9.3 mm, so the blade passes
  on 0.3 mm skins. 442 / 423 g.
- **L.** CNC machining of the stack mould in aluminium. Machining blueprint PB-MO-004, CNC machining
  diagram PB-MO-005, and G-code for a VMC (ISO) and for a router (generic), all checked by a
  stock-removal simulation against the mould. The mould gains 2 dowel holes for the fixture and the
  stack alignment.
- **M.** 0.5 × 45° chamfers along both long edges of every mould tooth, at the tip (a lead-in, so
  the plates slide together) and at the root. They are on both faces of the main plate and on both
  clamp plates, and there is a 0.5 × 45° chamfer round each cavity floor. The rib support's bends
  are chamfered inside and out to match, so they keep their wall thickness. Its lands are 11.0 mm
  wide, and the unsupported skin is 10.2 mm; the blade still passes. The CNC programs gain a 90°
  chamfer mill (T13) for the tip chamfers and a corner-chamfer end mill (T14) for the root chamfers
  and the cavity wall. The mass is unchanged (442 / 423 g).
- **N.** Split design: a 26 cm carbon blade and a 13 cm 3-D printed handle, split at the throat
  line (y = 130 mm). The rib support and skins are the blade only, from the split line to the tip,
  solid to y = 175 mm. The handle is made from your rev-8 grip surface (slot and hollow filled, smooth
  collar) and printed solid from y = 45 mm. Its top is a socket: two prongs grip the throat on both
  faces up to y = 175 mm, bonded with a structural methacrylate and held by 2 × DIN 912 M4 × 25 with
  nuts through the throat. There is a slot fit-test coupon. Drawing PB-GR-002 becomes the handle
  interface drawing. The mould plates shrink to 244 × 304 mm with 14 bolts and fit a 360 mm bed; the
  CNC programs (fixturing from the plate outline), the simulation and the hand check (the printed
  handle and its joint) are updated. (An interim version of REV N had a 90 mm carbon tang inside the
  handle instead of the socket.) 513 / 493 g. The renders now keep sharp edges sharp in Blender 4.1+
  (auto smooth was dropped there, so every face had been smoothed across its edges).
- **P.** Lay-up 3 / 10 / 3: 3 mm carbon skins instead of 0.3 mm, so the blade is 16 mm thick. The rib
  support, the mould and the CNC programs are unchanged. The skins are cut from cured plate, with
  their outer edges rounded R0.8. The slot between the handle's prongs follows the blade (16.4 mm),
  so the prongs are 6.7 mm thick instead of 9.4 mm, and the fit-test coupon's slots are 16 mm +
  0.1 / 0.2 / 0.3. The carbon passes by a wide margin; the printed handle is RF 0.76 on a 500 N tip
  hit (0.90 before) and passes at 340 N (1.12). The hand check gains the REV P case, and the README
  a comparison of skin thicknesses on the same mould. 882 / 837 g. (O is not used as a revision
  letter either.)
- **Q.** New rib layout, from the frame inward: the frame is 5 mm wide instead of 10 mm, and each
  side has a 14.8 mm groove, a 14.8 mm rib, a groove, a rib and a groove before one wide middle rib
  (42 mm on the Elongated, 32 mm on the Hybrid, at the mid-plane). That is 5 ribs against the top
  skin and 6 lands against the bottom skin, against 8 narrow ribs before. The main plate has 5 teeth
  per face and each clamp plate 6. The bottom skin spans 41.6 mm under the middle rib (Hybrid
  31.6 mm) and still has RF 7.8 under the ball, but skins thinner than 2 mm no longer have a margin
  there. The CNC programs gain two Ø4 tools: an end mill (T15) for the 5 mm strip between the tooth
  ends and the pocket wall, and a corner-chamfer end mill (T16) for the pocket wall and its floor
  chamfer, which a Ø6 cannot reach without cutting the teeth (16 tools, VMC 6.1 h). New
  manufacturing and assembly booklet PB-MA-001, with 3-D step pictures. 821 / 781 g.
- **R.** 3-D printed moulds: one two-part mould for each paddle (drawing PB-MO-006), both plates
  15 mm thick. The bottom plate has the 10 mm cavity on a 5 mm floor; the top plate's teeth reach
  8.4 mm into the cavity, so it prints 23.4 mm high and the closed mould is 30 mm. Flush bolting:
  14 M6 × 20 cap screws on washers in Ø13 × 8 counterbores, with the nuts pressed into 10.1 AF × 9
  hex pockets, so the closed mould lies flat between the curing platens. 2 Ø6 × 30 dowel pins, the
  stack mould's land, groove, vents and pry notches, and the plate's name cut into each back face.
  The 4 plates fit a 250 × 310 mm bed and are 4.2 kg of PLA printed solid. The stack mould stays as
  the machined aluminium mould (PB-MO-003, PB-MO-004, PB-MO-005), and its printed halves are gone.
  The booklet's phases A and B now use the printed moulds. The paddles are unchanged (821 / 781 g).
- **S.** Each printed mould part is 15 mm overall: the top part is now a 6.6 mm plate plus its
  8.4 mm teeth, and the closed mould is 21.6 mm. A 6.6 mm plate bends between edge screws, so the
  screws, nuts, counterbores and hex pockets are gone. Two flat platens on 3 + 3 steel box bars
  (50 × 50 × 4 × 400 mm), with 6 F-clamps at the bar ends, or a press, close the mould and hold it
  for the cure. The 2 dowel pins (now Ø6 h8 × 20) are bonded flush into the top plate and lead the
  teeth by 6.6 mm; `PrintSpec.check()` guards this. The 4 plates are 2.95 kg of PLA printed solid
  (4.2 kg before). Drawing PB-MO-006, the mould render and the booklet's steps A1 to B5 are updated.
  The paddles are unchanged (821 / 781 g).
