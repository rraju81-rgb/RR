# Fender / number-plate extender v16: one-piece print-in-place, 15 mm thick

**Print this one file:** `out/v16_fender_print_in_place.stl`

It holds all three plates, nested and closed, already standing in print
orientation. There is a STEP copy for CAD: `out/v16_fender_print_in_place.step`.
How it slides and locks: `out/v16_sliding_mechanism.png`.

## What changed from v15

| | v15 | v16 |
|---|---|---|
| Thickness | 19.8 mm | **15 mm** (A 15, B 10.1, C 5.2 mm) |
| Front / back walls | 2.5 mm | 2.0 mm |
| Plate B shape | almost square below A | **narrows below A, on the line of A's taper** (109 mm wide at the top, 93 mm at the bottom) |
| B's visible part | spring-tongue slots + 4 face-clamp countersinks | **plain** (that tongue and the clamps are removed) |
| Lock screws | 4 x M5x12 | 2 x **M4x12** A-to-B, 2 x **M3x10** B-to-C (C is too thin for M5) |
| Anti-rattle bumps | 4 | **3** (2 on B's top end, 1 on C's top end, all hidden inside) |

The lengths are unchanged: 148 mm closed, 230 mm with B out, 311 mm fully
open. The width is 150 mm, as before.

## Printing

* **Orientation:** standing on its bottom end, closed, exactly as the STL comes
  (150 x 15 x 148 mm). Every sliding gap is then a vertical wall, so nothing
  has to bridge between parts. **No supports.**
* **Gap:** 0.45 mm all round between the parts (measured on the STL: A-B 0.45,
  B-C 0.45, A-C 1.75 mm). That suits a 0.4 mm nozzle with 0.2 mm layers on a
  calibrated printer. If your printer fuses 0.45 mm gaps, run a
  print-in-place test piece first.
* **First layer:** all three parts touch the bed side by side. Turn on
  elephant-foot compensation (about 0.15 to 0.2 mm).
* **Material:** ASA or PETG, 5 walls / 40 % infill (the 2 mm walls come out solid).
* **After printing:** hold A and work B and C back and forth to break them free.
  B slides 82 mm, then C slides 81 mm.

## Anti-rattle bumps

`out/v16_anti_rattle.png` shows them cut open. Each bump sits on a spring
tongue cut free by 1 mm slots at 45° with 2.4 mm round slot ends.

* A↔B joint: 2 cantilevers on B's top end, pressing on A's front wall. They
  are always inside A.
* B↔C joint: 1 bridge on C's top end, pressing on B's front wall. It is
  always inside B.
* Printed closed, each bump sits in a pocket with the full 0.45 mm gap.
  Slide a plate out and its bumps ride onto the opposite wall and push the
  inner plate onto the bike-side wall (B out: A↔B; full: all three).

## Hardware

* 2 x **M4x12** cap screws with washers, A-to-B, every position. Heads sit in
  7.6 mm counterbores in A's sides; each cuts its own thread in a 3.3 mm pilot
  in B (8.5 mm of thread).
* 2 x **M3x10** cap screws, B-to-C, full length only. Each cuts its own thread
  in a 2.5 mm pilot in C (7.5 mm of thread). B is narrow there, so the head
  stands about 0.2 mm proud of B's side; that point is outside A at full
  length.
* 2 x M6 bolts and washers to the bike (6.6 mm holes in A).
* 2 x M6 bolts, washers and nyloc nuts for the number plate (slots in C).
* **No thread-locker on ASA/ABS** (it cracks them); use nylon-insert washers.

## Using it

* To change length: take out the side screws, slide, line the holes up, refit.
  A has holes for "closed" and for "B out / full"; B has one hole per side,
  for "full".
* **C is screw-locked only at full length.** In the closed and B-out positions
  it is held only by its captive tabs and its bump, which sits in its pocket
  there with no preload, so it can slide and rattle.
* Fit the number plate with **C extended**.

## Checks run (`build.py`, `fea.py`)

* All three plates are single valid solids. The print STL has 3 watertight
  shells with 0.45 mm minimum gaps.
* Zero plate overlap in all 3 positions (bumps not counted). Bumps: all in
  their pockets closed; B's 2 engaged with B out; all 3 engaged at full.
* The screws pass only through their own holes and pilots.
* Vibration and strength, fully open (311 mm), bolted at the 2 M6 holes, with a
  0.3 kg plate on C. Printed upright, so bending runs **across the layers**:
  E = 1600 MPa, judged against 25 MPa.

  | | v15 (19.8 mm) | v16 bumps holding | v16 joint lifted | v16 hard bump, walls bearing |
  |---|---|---|---|---|
  | 1st resonance | 19-21.5 Hz | **11.5 Hz** | 6.2 Hz | 13.9 Hz |
  | 10 g tip bend | 6.8 mm | – | – | 16.4 mm + 0.9 mm play |
  | 10 g peak stress / safety factor | 11.7 MPa / 2.1 | – | – | 15.1 MPa / 1.7 |
  | 10 g at the M6 bosses | 7.6 MPa | – | – | 12.4 MPa |

  **What this means:** going from 19.8 mm to 15 mm makes the extender much
  softer. In normal riding (bumps holding the plates) the first resonance falls
  from 19 Hz to 11.5 Hz, which is right in the range of engine and
  road vibration, so expect the plate to shake visibly at some speeds. With the
  B-to-C spring bump and face clamps gone, that joint lifts more easily too
  (6.2 Hz when it does). A 10 g hard bump bends the tip about
  16 mm; peak stress is 15 MPa where C bears on the
  end of B (safety factor 1.7), and 12 MPa at the bike
  bolts. It holds, but with less margin than v15.

  Details: `out/v16_vibration_strength.png` and `out/fea_*.json`
  (`contact` = walls bearing, `seated` = bumps holding, `springs` = joint lifted).

## Files

* `build.py`: parametric CadQuery model, fit checks, and the print STL/STEP
* `fea.py`: static (10 g / 5 g / 5 g) and modal finite-element check, fully open
* `render.py`, `slide_diagram.py`, `anti_rattle.py`, `plot_fea.py`: pictures in `out/`
