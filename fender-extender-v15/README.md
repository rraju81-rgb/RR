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

## Hardware

* 4 x M5x12 screws with washers. Cap head fits the 10 mm counterbore in A's
  holes. Each screw cuts its own thread into a 4.2 mm pilot (about 7.5 mm of
  thread). The first time in, drive it slowly.
* 2 x M6 bolts and washers to the bike (6.6 mm holes in A).
* 2 x M6 bolts, washers and nyloc nuts for the number plate (slots in C).
* **Don't use thread-locker on ASA/ABS**, because it cracks them. If the screws
  work loose, use nylon-insert washers, or replace a worn pilot thread by
  drilling it out and fitting an M5 insert.

## Using it

* To change length, take out the 4 screws, slide, line the holes up, and refit.
  A has holes for "closed" and for "B out / full"; B has holes for "closed /
  B out" and for "full". In the closed position, you reach the B-to-C screw
  through the 12 mm access hole in A's side.
* Fit the number plate with **C extended**, because C's slots are inside B
  when it's closed.

## Checks run (`build.py`, `fea.py`)

* All three plates are single valid solids. The print STL has 3 watertight
  shells, with a minimum gap of 0.45 mm between A and B and between B and C.
* There is zero plate overlap in all 3 positions, and the overall lengths are
  148 / 230 / 311 mm.
* The screws pass only through their own holes and pilots, with 7.55 mm of
  thread in every position.
* Vibration and strength, fully open (311 mm), bolted at the 2 M6 holes, with a
  0.3 kg plate on C. Printed upright, so the bending runs **across the layer
  lines** (the weaker direction); the model therefore uses E = 1600 MPa and
  judges against 25 MPa.

  | | v14 (3 parts, 36 mm) | **v15 (19.8 mm)** | v15, joints loose |
  |---|---|---|---|
  | 1st resonance | 43 Hz | **22 Hz** | 12 Hz |
  | Tip deflection, 10 g | 1.7 mm | **6.5 mm** | 22.9 mm |
  | Peak stress, 10 g / safety factor | 4.8 MPa / 5.2 | **6.8 MPa / 3.7** | fails at the screws |
  | M6 bosses, 10 g | 7.4 MPa | 8.0 MPa | 8.0 MPa |
  | Mass incl. plate | 0.73 kg | **0.59 kg** | |

  **Read this before riding:** v15 is strong enough when the joints are tight,
  but it is about half as stiff as v14. Its first resonance, 22 Hz, falls
  inside the engine's vibration range (a single-cylinder engine at about
  2600 rpm gives 22 Hz). The 0.45 mm print gap also leaves some up/down play in
  each joint. The "joints loose" column shows that if that play isn't taken up,
  the screws alone can't carry a hard bump. Check for rattle after the first
  ride.

  Details are in `out/v15_vibration_strength.png`, `out/fea_contact_bolts.json`
  and `out/fea_screws_only_bolts.json`.

## Files

* `build.py`: parametric CadQuery model, fit checks, and the print STL/STEP
* `fea.py`: static (10 g / 5 g / 5 g) and modal finite-element check, fully open
* `render.py`, `slide_diagram.py`, `plot_fea.py`: pictures in `out/`
