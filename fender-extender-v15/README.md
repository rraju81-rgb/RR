# Fender / number-plate extender v15: one-piece print-in-place

**Print this one file:** `out/v15_fender_print_in_place.stl`

It holds all three plates, nested and closed, already standing in print
orientation. There is a STEP copy for CAD: `out/v15_fender_print_in_place.step`.

## What changed from v14

| | v14 | v15 |
|---|---|---|
| Parts | 3 separate STLs | **1 STL**, printed nested |
| Depth | 36 mm | **19.8 mm** |
| Plate sections | open C-channels, 4-5 mm walls | closed rectangular tubes, 2.5 mm walls (stiffer per gram) |
| Lock screws | 4 x M5x10 into heat-set inserts | 4 x **M5x12** cutting their own thread into 4.2 mm pilots (inserts can't be fitted once the plates are nested) |
| Captive | lips | printed tab on B and C running in a groove in A and B, so the plates can't come apart |
| Bike mount | 2 x M6 round holes in A | same |
| Number plate | none | **2 x M6 slots in C** (hole spacing 20 to 40 mm) |
| Anti-rattle | – | **6 printed spring bumps** (see below) |
| Face clamps | – | **8 x M4 countersunk** screws from the bike side, 2 at each end of each overlap |

The lengths are the same as before: 148 mm closed, 230 mm with B out, 311 mm fully open.

## Printing

* **Orientation:** standing on its bottom end, closed, exactly as the STL comes
  (150 x 19.8 x 148 mm). Every sliding gap is then a vertical wall, so nothing
  has to bridge between parts. **No supports.**
* **Gap:** 0.45 mm all round between the parts. That suits a 0.4 mm nozzle with
  0.2 mm layers on a calibrated printer. If your printer fuses 0.45 mm gaps, run
  a print-in-place test piece first.
* **First layer:** all three parts touch the bed side by side. Turn on
  elephant-foot compensation (about 0.15 to 0.2 mm), or the bottom layers may
  join.
* **Material:** ASA or PETG. Use 4 walls / 40 % infill; the walls are
  2.5 mm, so they come out almost solid.
* **Overhangs:** only the tops of the round holes, the flat ceilings of the
  stop grooves (about 2 mm deep) and the underside of the M6 bosses (about a
  15 mm bridge). All of these print without supports.
* **After printing:** hold A and work B and C back and forth a few times to break
  them free. B slides 82 mm, then C slides 81 mm.

## Anti-rattle bumps

`out/v15_anti_rattle.png` shows them cut open.

* There are six bumps, each on a spring tongue cut free from the wall by
  1 mm slots angled at 45° (so they print without bridging):
  * A↔B joint: 2 on B's top end, pressing on A, and 2 on A's bottom end,
    pressing on B. These are cantilevers 16 mm long.
  * B↔C joint: 1 on C's top end, pressing on B, and 1 on B's bottom end,
    pressing on C. These are 44 mm bridges, fixed at both ends.
* Each bump stands 1.15 mm proud with 45° ramps. In the closed (as-printed)
  position, every bump sits in a pocket with the full 0.45 mm gap, so nothing
  fuses.
* Slide a plate out and its bumps ride up out of the pockets onto the
  opposite wall. Each tongue then bends 0.25 mm and pushes the inner plate
  against the bike-side wall, with about 5 N per A↔B tongue and about 16 N per
  B↔C bridge. The bumps are engaged in "B out" (A↔B only) and "full" (all).
  When closed, they drop back into their pockets, which gives a click at the
  closed position, but no preload there.
* Every slot ends in a 2.4 mm round hole (drilled along the 45° slot line,
  so it still prints without bridging). That spreads the stress at the slot
  ends instead of letting a sharp slot tip start a crack.
* Tongue stress is about 6 MPa at the working 0.25 mm. It reaches about
  27-28 MPa if a hard bump bends a tongue all the way (1.15 mm). That stress
  runs along the layers, against about 40 MPa strength.

## Hardware

* 4 x M5x12 screws with washers. Cap head fits the 10 mm counterbore in A's
  holes. Each screw cuts its own thread into a 4.2 mm pilot (about 7.5 mm of
  thread). The first time in, drive it slowly.
* Face clamps: 4 x **M4x12** countersunk (ISO 10642) for A-to-B and
  4 x **M4x10** countersunk for B-to-C. They go in from the bike side, heads
  flush in 8.4 mm countersinks, and cut their own thread into 3.3 mm pilots
  (about 9 mm of thread in B, 7.7 mm in C).
  * A-to-B: 2 rows at x ±49.5 mm. They line up only with B out or fully open
    (4 screws in both positions).
  * B-to-C: 2 rows at x ±39.5 mm, used only fully open (4 more screws).
  * You need to reach behind A to fit them, so do it before bolting A to the
    bike, or make sure the mount leaves room for a hex key.
* 2 x M6 bolts and washers to the bike (6.6 mm holes in A).
* 2 x M6 bolts, washers and nyloc nuts for the number plate (slots in C).
* **Don't use thread-locker on ASA/ABS**, because it cracks them. If the screws
  work loose, use nylon-insert washers, or replace a worn pilot thread by
  drilling it out and fitting an M5 insert.

## Using it

* To change length, take out the 4 side screws and any face clamps, slide,
  line the holes up, and refit. Do the face clamps up last and only snug:
  they pull the inner plate onto the bike-side wall; overtightening crushes
  the plate and strips the pilot.
  A has holes for "closed" and for "B out / full"; B has holes for "closed /
  B out" and for "full". In the closed position, you reach the B-to-C screw
  through the 12 mm access hole in A's side.
* Fit the number plate with **C extended**, because C's slots are inside B
  when it's closed.

## Checks run (`build.py`, `fea.py`)

* All three plates are single valid solids. The print STL has 3 watertight
  shells, with a minimum gap of 0.45 mm between A and B and between B and C.
* There is zero plate overlap in all 3 positions, not counting the bumps. The
  overall lengths are 148 / 230 / 311 mm. In the closed position all 6 bumps
  sit in their pockets; with B out, the 4 A↔B bumps are engaged; at full, all
  6 are.
* The side screws pass only through their own holes and pilots, with 7.55 mm of
  thread in every position. The face clamps hit only their own two parts
  (9.25 mm of thread in B, 7.7 mm in C), with heads seated flush.
* Vibration and strength, fully open (311 mm), bolted at the 2 M6 holes, with a
  0.3 kg plate on C. Printed upright, so the bending runs **across the layer
  lines** (the weaker direction); the model therefore uses E = 1600 MPa and
  judges against 25 MPa. v14 (3 parts, 36 mm deep) for comparison: 43 Hz,
  1.7 mm, safety factor 5.2. The bumps are left out of the model as load
  paths (they only press), but their tongues, slots and slot-end holes are in.

  | | bumps only, small vibration | bumps only, joint lifted | **8 face clamps tight** | hard bump, walls bearing |
  |---|---|---|---|---|
  | 1st resonance | 19 Hz | 13 Hz | **18 Hz** | 21.5 Hz |
  | Rattle / joint lift | none / above ~0.5 g | cushioned | **none at any g** | – |
  | 10 g tip bend | – | – | 9.4 mm | 6.8 mm + 0.9 mm play |
  | 10 g peak away from the screws / safety factor | – | – | 10.8 MPa / 2.3 | 11.7 MPa / 2.1 |
  | 10 g at the screws | – | – | 30 MPa (see below) | – |

  **What the face clamps do and don't do:** they hold each inner plate hard
  against the bike-side wall at both ends of each overlap, so the joint no
  longer lifts or knocks at any g level, unlike with the bumps alone. They
  do **not** make it stiffer: they grip through the 2.5 mm back walls at
  8 small spots, so the resonance stays at 18 Hz (about the same as the
  bumps-only 19 Hz, and a little below the 21.5 Hz you get when a hard bump
  presses the full width of the walls together). In the model the 10 g peak,
  30 MPa, sits where the screws are bonded into the plates. That is partly a
  sharp-corner artefact of modelling a screw as glued-in plastic, but load
  really does gather at the screws, so use the washers and don't
  overtighten. Away from the screws the peak is 10.8 MPa (safety factor 2.3),
  in the middle of the B-to-C overlap.

  **Slot-end holes:** the old peak at the sharp end of a tongue slot in B
  (11.4 MPa) dropped to about 8.6 MPa with the 2.4 mm holes; the highest
  stress is now in the middle of the B-to-C overlap instead.

  **Still the limit:** 18-22 Hz is inside single-cylinder engine vibration
  (about 2600 rpm). Screws and springs can't change that, because it comes
  from bending a 19.8 mm-deep section over 311 mm. The resonance scales
  about linearly with depth (19.8 mm: 21.5 Hz, v14 at 36 mm: 43 Hz), so
  24 mm would give about 26 Hz and 30 mm about 33 Hz.

  Details are in `out/v15_vibration_strength.png` and `out/fea_*.json`:
  * `clamped`: 8 face clamps tight (main result)
  * `contact`: walls bearing
  * `seated`: small vibration
  * `springs`: joint lifted
  * `screws_only`: no bumps (geometry before the bumps)
  * `nobumps_contact`: walls bearing, without bumps

## Files

* `build.py`: parametric CadQuery model, fit checks, and the print STL/STEP
* `fea.py`: static (10 g / 5 g / 5 g) and modal finite-element check, fully open
* `render.py`, `slide_diagram.py`, `anti_rattle.py`, `plot_fea.py`: pictures in `out/`
