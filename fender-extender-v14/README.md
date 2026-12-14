# Fender extender v14: tapered, stiffened, side screw locks, round M6 holes

The lengths are the same as before: **148 mm closed, 230 mm with B out, 311 mm fully open**.

## Changes from v12
* **Tapered outline (your green lines).** Each plate narrows toward the bottom. A goes from 150 to 140 mm wide, B from 123 to 116 mm, and C from 102 mm to 64 mm, with chamfered corners.
  The channels and rails stay straight inside, because a tapered slide would jam. Each plate has a straight section at the top where it's guided, and only the outside narrows below that.
* **Keyholes on B and C removed (your red marks).** C now has no plate-mounting holes. Tell me how you want to attach the number plate.
* **Stiffened after the vibration check.** It is now 36 mm deep, with 4 mm faces and 5 mm × 5 mm lips. A's walls are 8 mm at its bottom end.
  The straight guided overlaps at full extension are 40 mm (A over B) and 37 mm (B over C). The M6 bosses are 22 mm across, for 20 mm washers.
* **Locks: 4 identical M5×10 screws in every position**, 2 per side, into brass heat-set inserts. Each inner plate has one insert per side, and each outer plate has two holes per side.
  When a B-to-C screw hole is still inside A, you reach it through a 12 mm access hole in A's wall. See `out/v14_sliding_mechanism.png`.

## Hardware
| Qty | Part |
|---|---|
| 2 | M6 bolt, **20 mm washer**, nylock nut (A to the bike; bolt length = 36 mm + your bracket) |
| 4 | M5 × 10 socket head cap screw + medium thread-locker |
| 4 | M5 short heat-set insert, 5.8 mm long, 6.4 mm hole (2 in B, 2 in C) |

Use only M5×10 screws. Each one reaches 5.7 mm into its insert, and the hole is 7.5 mm deep.

| Position | A to B screw goes in | B to C screw goes in |
|---|---|---|
| Closed 148 | A's upper hole | through A's upper 12 mm access hole, B's upper hole |
| B out 230 | A's lower hole | through A's lower 12 mm access hole, B's upper hole |
| Full 311 | A's lower hole | B's lower hole (now outside A) |

## Vibration and strength (fully open, the worst case), `fea.py`
Setup: 3-D finite elements with second-order tetrahedra, about 46k elements.
- A is held only at the two M6 bolts (bore plus 20 mm washer area).
- A 0.30 kg plate and light are carried on C.
- The material is printed ASA, E = 1800 MPa, at solid density, which slightly underestimates the frequency.
- The plates are joined by the 4 screws and by contact at both ends of each overlap. This assumes no play once the screws are tight.

| | v13 | v14 |
|---|---|---|
| 1st resonance (up/down bending) | 27 Hz | **43 Hz** |
| 2nd resonance | 87 Hz | 118 Hz |
| Tip deflection, 10 g bump | 4.1 mm | 1.7 mm |
| Peak stress, 10 g bump | n/a | 4.8 MPa (at the bolt clamp: 7.4 MPa) |
| Safety factor, 25 MPa across layers / 40 MPa along layers | n/a | 5.2 / 8.4 (at the bolt bosses: 3.4 / 5.4) |
| Sideways 5 g, fore-aft 5 g | | safety factor > 20 |

What these numbers mean:
* **The 43 Hz first resonance is just above a single-cylinder engine at idle**, which shakes at about 20–30 Hz. It is still inside the engine's running range, so at some speed the plate will buzz a little. The tip moves 1.7 mm per 10 g.
  To push it higher, use a bike bracket that supports A's top band over its full width, not just at the two bolts. A full-width support takes away the rocking about the bolts, which makes up about 20% of the movement.
* The model glues the contact pads on, so it shows sharp spikes of up to 15.5 MPa where the plates bear on each other at the ends of the overlaps. These are reported separately.
  A real contact patch spreads that load, but print the lips with the layers running along the part (part flat, face down, as in the STLs). Don't over-tighten the screws.
* I didn't run the play-in-every-joint case or the closed and B-out positions. Fully open is the worst position.

## Files
* `out/v14_plate_A/B/C.stl`: print files, face down; no supports needed. The `.step` files are for editing.
* `out/v14_overview.png`, `v14_sliding_mechanism.png`, `v14_side_lock_detail.png`, `v14_mount_holes.png`, `v14_vibration_strength.png`
* `out/check.json` (fit checks) and `out/fea_contact_bolts.json` (analysis results)
* `build.py` (model and fit checks), `fea.py` (analysis), `plot_fea.py`, `render.py`, `slide_diagram.py`
