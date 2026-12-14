# Fender extender v12: side screw locks, round M6 mounting holes

This model was rebuilt from the v11 picture, because the v11 source files weren't available.
The overall lengths are the same: **148 mm closed, 230 mm with B out, 311 mm fully open**.
Plate widths follow the picture: A is 150 mm, B is 141.4 mm and C is 122.8 mm.

## What changed from v11
* **Twist pins and R-clips are gone.**
* **Screw locks on the sides (the blue marks).** Each side has one M5 screw where A meets B and one where B meets C.
  Each screw passes through a clearance hole in the outer plate into a brass heat-set insert in the inner plate's side rail.
  The screw shank stops the plates sliding. It doesn't rely on friction.
* **Round mounting holes (the red marks).** There are two plain 6.6 mm holes for **M6** bolts, 110 mm apart, 15 mm from the top edge.
  Each sits in a 16 mm solid boss that runs the full 26 mm depth, so the bolt clamps solid plastic, not the thin face.

## Hardware (the same 4 screws in every position)
| Qty | Part | Use |
|---|---|---|
| 2 | M6 bolt + large washer + nylock nut | plate A to the bike (length = 26 mm + your bracket) |
| 2 | M5 x 10 socket head cap screw + thread-locker (blue/medium) | A to B lock |
| 2 | M5 x 16 socket head cap screw + thread-locker | B to C lock |
| 8 | M5 short heat-set insert, 5.8 mm long, for a 6.4 mm hole | 4 in B (2 per side), 4 in C (2 per side) |

Don't use longer M5 screws. The insert holes are 7.5 mm deep. An M5x10 reaches 5.7 mm into B and an M5x16 reaches 6.7 mm into C.
A longer screw would hit the bottom of the hole before it tightens.

## How it locks in each position (both sides)
| Position | A to B screw (M5x10) | B to C screw (M5x16) |
|---|---|---|
| Closed 148 | through A, into B's lower insert | through the 12 mm access hole in A and B's clearance hole, into C's lower insert |
| B out 230 | through A, into B's upper insert | through B, into C's lower insert |
| Full 311 | through A, into B's upper insert | through B, into C's upper insert |

The screws stay in the same holes in A. To change length: remove the 4 screws, slide the plates and refit the screws.
**With the screws out, B and C slide freely and can drop out of the bottom, so hold them.**
Plates overlap by 34.5 mm (A over B) and 34 mm (B over C) at the longest setting.

## Checks run (`build.py`, `check_screws.py`)
* All three parts are valid solids.
* In all 3 positions, no plate overlaps another (0 mm³).
* In all 3 positions, no screw touches plastic except in its own holes (0 mm³).
* Each screw passes through the right plates (a 7 mm tube around each shank meets only the intended plates).
  In the closed position, the M5x16 passes through A's access hole without touching A.
* There is 0.3 mm sliding clearance per side and 0.4 mm front-to-back.

Not checked this time: there's no vibration or strength analysis of this rebuilt shape. The v11 figures (52 Hz, safety factor 4.2)
were for the old model and don't carry over.

## Printing
Each STL is already turned face-down on the bed. You don't need supports. The return lips that hold the plates in overhang
4 mm, which prints fine as a short overhang. Use ASA, PETG or ABS, with 4 walls and 40% infill.
Push the heat-set inserts in from the outside face of B's and C's side rails with a soldering iron. Keep them square and flush.

## Files
* `out/v12_plate_A.stl`, `v12_plate_B.stl`, `v12_plate_C.stl`: print files. The matching `.step` files are for editing.
* `out/v12_overview.png`, `v12_side_lock_detail.png`, `v12_mount_holes.png`: renders.
* `out/check.json`: the check results.
* `build.py` (model and checks), `check_screws.py` (screw paths), `render.py` (pictures).
