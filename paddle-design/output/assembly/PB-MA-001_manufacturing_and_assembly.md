# PB-MA-001 – Manufacturing and assembly procedure

Carbon fibre pickleball paddles: Elongated PB-EL-001 and Hybrid PB-HY-001. Revision S, 2027-01-02, issued for review.

The PDF of this procedure is [`PB-MA-001_manufacturing_and_assembly.pdf`](PB-MA-001_manufacturing_and_assembly.pdf). This page has the same text and pictures.

![Both paddles](img/hero.jpg)

## Contents

- [Before you start](#before-you-start)
- [Parts list](#parts-list)
- [Tools and materials](#tools-and-materials)
- [Process flow](#process-flow)
- Phase A, Mould preparation: [A1 Make the moulds](#a1-make-the-moulds), [A2 Dry fit the moulds](#a2-dry-fit-the-moulds), [A3 Prepare the cavities](#a3-prepare-the-cavities)
- Phase B, Rib support moulding: [B1 Mix the charge](#b1-mix-the-charge), [B2 Fill the cavity](#b2-fill-the-cavity), [B3 Close the mould](#b3-close-the-mould), [B4 Press and cure](#b4-press-and-cure), [B5 Demould the part](#b5-demould-the-part), [B6 Remove the flash](#b6-remove-the-flash)
- Phase C, Blade lay-up: [C1 Cut the skins](#c1-cut-the-skins), [C2 Lay up the blade](#c2-lay-up-the-blade), [C3 Press the blade](#c3-press-the-blade), [C4 Finish the edges](#c4-finish-the-edges)
- Phase D, Handle printing: [D1 Test the slot fit](#d1-test-the-slot-fit), [D2 Print the handle](#d2-print-the-handle)
- Phase E, Final assembly: [E1 Dry fit the handle](#e1-dry-fit-the-handle), [E2 Drill the bolt holes](#e2-drill-the-bolt-holes), [E3 Bond the handle](#e3-bond-the-handle), [E4 Install the screws](#e4-install-the-screws), [E5 Inspect the paddle](#e5-inspect-the-paddle)

## Before you start

### How to use this procedure

- Do the phases in the sequence A to E. Each step has a picture, a key, the materials, the procedure and the checks.
- The numbers in each picture agree with the numbers in the key. The blue arrows show the direction of movement.
- Do the steps for both paddles. Most pictures show the Elongated. The procedure for the Hybrid is the same.

> **WARNING** tells you about a risk of injury. **CAUTION** tells you about a risk of damage to the equipment or the part. **NOTE** gives information that helps you to do the procedure.

### Work area

- Work in a clean, dry room at 20 to 25 °C.
- Keep the epoxy, the adhesive and the parts at room temperature for 24 h before you use them.
- Read the data sheets of the epoxy and the adhesive. Use their mix ratio, pot life and cure time.
- Keep a record of the batch numbers of the epoxy and the adhesive.

### Personal protective equipment

- Nitrile gloves
- Safety glasses
- P2 (FFP2 or N95) dust mask
- Overalls or an apron

### Safety

> **WARNING:** Wear nitrile gloves and safety glasses when you use epoxy or adhesive. Epoxy and adhesive can cause skin sensitisation and eye injury.

> **WARNING:** Wear a P2 (FFP2 or N95) dust mask when you cut, sand or drill carbon. Use dust extraction. Carbon dust irritates the skin, the eyes and the lungs.

> **WARNING:** Use the methacrylate adhesive in an area with a good flow of air, away from flames and sparks. The vapour is flammable.

> **WARNING:** Do not leave a large quantity of mixed epoxy in a deep cup. The epoxy can get hot and release fumes.

> **WARNING:** Do not touch the nozzle or the bed of the printer during a print. They are hot.

> **WARNING:** Clamp the work before you drill. Do not hold it by hand.

> **WARNING:** Keep your hands away from the platens, the press and the clamps when you apply pressure.

### Related documents and files

| Document or file | Contents |
|---|---|
| PB-EL-001, PB-HY-001 | Paddle drawings: sheet 1 general arrangement, sheet 2 1:1 template, sheet 3 rib support |
| PB-MO-006 | Printed rib support moulds, one for each paddle |
| PB-MO-003, PB-MO-004, PB-MO-005 | Machined aluminium stack mould (option) |
| PB-GR-002 | Printed handle interface |
| `output/mould/` | Printed mould plates (STL, STEP), machined stack mould (STEP) |
| `output/rib_support/` | Trial rib supports, STL |
| `output/handle/` | Handle and fit-test coupon, STL |
| `output/<design>/*_profile.dxf` | Cut profile of the skins |

## Parts list

![Parts](annotated/parts.jpg)

| Item | Part | Material | Qty | Elongated | Hybrid | Made in |
|---|---|---|---|---|---|---|
| 1 | Top skin | Woven carbon/epoxy, 3 mm | 1 | 210.4 g | 195.8 g | C1 |
| 2 | Rib support | Forged carbon/epoxy, 10 mm | 1 | 239.9 g | 229.1 g | B1 to B6 |
| 3 | Bottom skin | Woven carbon/epoxy, 3 mm | 1 | 210.4 g | 195.8 g | C1 |
| 4 | Printed handle | PETG | 1 | 151.4 g | 151.4 g | D2 |
| 5 | Cap screw, DIN 912 M4 × 25 | Steel | 2 | 7.1 g | 7.1 g | Bought |
| 6 | Hex nut, DIN 934 M4 | Steel | 2 | 1.7 g | 1.7 g | Bought |
|   | **Paddle** |   |   | **821.1 g** | **780.9 g** |   |

Balance point from the butt: Elongated 228 mm, Hybrid 223 mm.

> **NOTE:** The masses do not include the epoxy bond lines (approximately 10 g) and the adhesive (approximately 2 g).

## Tools and materials

### Tools and equipment

| Tool | Use | Steps |
|---|---|---|
| 3-D printer, bed 250 × 310 mm or larger, for PLA | Mould plates, trial parts | A1, A2 |
| 3-D printer with a textured PEI sheet, for PETG | Handle, fit-test coupon | D1, D2 |
| Reamer, Ø6 H7 | Dowel holes | A1 |
| Digital scale, 0.1 g | Epoxy and fibre | B1, C2 |
| 2 flat, stiff platens, 12 × 300 × 340 mm aluminium, or a press | Pressure | B4, C3 |
| 6 steel bars, box section 50 × 50 × 4, 400 mm | Platen support | B4 |
| 6 F-clamps, opening 200 mm or more, 2 wooden battens | Pressure, support | B4, C3 |
| Plastic wedge (nylon) | Demoulding | B5 |
| Sharp knife, sanding block | Flash, edges | B6, C4 |
| CNC router or waterjet | Skins | C1 |
| Pillar drill, HSS drill Ø4.3 mm, scrap wood block | Bolt holes | E2 |
| Hex key 3 mm, spanner 7 mm, torque screwdriver | M4 screws | E4 |
| Square, steel rule, vernier caliper, fine marker | Checks, marks | All |
| Vacuum cleaner and dust extraction | Dust | All |

### Materials and consumables

| Material | Quantity | Steps |
|---|---|---|
| PLA filament | 3.0 kg or less for the 2 moulds, 0.20 kg for each trial part | A1, A2 |
| PETG filament | Approximately 0.17 kg for each handle and coupon | D1, D2 |
| Laminating epoxy, room-temperature cure | 132 g (Elongated) or 126 g (Hybrid) in the charge, 20 g for the skins, 30 g for the seal coat of the 2 moulds | A3, B1, C2 |
| Chopped carbon tow, 10 to 25 mm | 132 g (Elongated) or 126 g (Hybrid) | B1 |
| Cured woven carbon plate, 3 mm | 430 × 280 mm or larger for 2 skins | C1 |
| Release wax and PVA release agent | 3 coats of wax, 1 coat of PVA | A3 |
| Abrasive paper P120, P240, P400, P800 |   | A3, B6, C1, C4, E3 |
| Isopropyl alcohol (IPA), lint-free cloths |   | C1, C2, E3 |
| Release film | 2 sheets, 320 × 360 mm | C3 |
| Cyanoacrylate adhesive, medium viscosity | 4 drops | A1 |
| Structural methacrylate adhesive for plastics | Approximately 5 g | E3 |
| Medium-strength threadlocker |   | E4 |
| Mixing cups, stir sticks, nitrile gloves |   | All |

> **NOTE:** The fibre, epoxy and PETG quantities are for one paddle. The PLA quantity is for the 2 moulds. Add 10 % for waste.

## Process flow

![Process flow](img/process_flow.svg)

> **NOTE:** You can cut the skins (C1) at any time before C2. The minimum time from A3 to the end of E4 is 4 days of cure, plus the print time.

## A1 Make the moulds

*Phase A, Mould preparation.*

Each paddle has its own two-part mould. The bottom plate has the cavity. The top plate has the teeth that close the cavity. The picture shows the Elongated plates as printed and the Hybrid plates turned over.

![A1 Make the moulds](annotated/A1_plates.jpg)

**Key**

1. Top plate, 15 mm, teeth up
2. Bottom plate, 15 mm, cavity up
3. Name, cut into the back face
4. Dowel hole, Ø6 H7 (2)
5. Vent (6)
6. Pry notch (2 on each plate)
7. Dowel pins, Ø6 × 20, 2 for each mould

**You need**

- Mould files: `output/mould/*_bottom.stl` and `*_top.stl`
- PLA filament, 3.0 kg or less
- 3-D printer, bed 250 × 310 mm or larger
- Reamer, Ø6 H7
- 4 dowel pins, Ø6 h8 × 20 (ISO 2338)
- Cyanoacrylate adhesive

> **WARNING:** Cyanoacrylate adhesive bonds skin in seconds. Wear nitrile gloves and safety glasses.

**Procedure**

1. Print the 4 plates with the back face on the bed. Do not use supports.
2. Use 5 walls or more, 40 % infill or more and layers of 0.12 to 0.16 mm.
3. Remove all strings and loose material from the teeth and the cavities.
4. Ream the 2 dowel holes in each plate to Ø6 H7.
5. Put a drop of cyanoacrylate adhesive into each dowel hole of the 2 top plates.
6. Push a dowel pin into each of these holes from the back face. Make the pins flush with the back face.
7. Remove the unwanted adhesive from the pins and the parting faces.

**Check**

- [ ] Each bottom plate is 15.0 ± 0.2 mm thick.
- [ ] Each top plate is 6.6 ± 0.2 mm thick at the edge, without the teeth.
- [ ] The pins stand 13.4 mm out of the parting face of each top plate.
- [ ] The pins slide into the dowel holes of the bottom plate by hand.

> **NOTE:** The top plate is 15 mm high as printed: 6.6 mm of plate and 8.4 mm of teeth.

> **NOTE:** You can also machine a stack mould for the 2 paddles from aluminium (PB-MO-003, PB-MO-004 and PB-MO-005). You can use a warm cure with the aluminium mould.

## A2 Dry fit the moulds

*Phase A, Mould preparation.*

Do a dry fit with a PLA trial part before you mould carbon. The dry fit shows that the top plate closes fully.

![A2 Dry fit the moulds](annotated/A2_trial.jpg)

**Key**

1. Trial rib support, PLA
2. Top plate with its dowel pins, teeth down
3. Bottom plate, 15 mm
4. Dowel hole (2)
5. Parting face

**You need**

- 2 trial rib supports: `output/rib_support/*.stl`
- The 2 moulds with their dowel pins (A1)
- Vernier caliper

> **CAUTION:** If a plate does not close, do not use force. Find the tooth that touches and remove material with a file.

**Procedure**

1. Print the 2 trial rib supports in PLA: 100 % infill, 0.2 mm layers, no supports.
2. Put the Elongated trial part into the cavity of the Elongated bottom plate.
3. Hold the top plate above the bottom plate with the teeth down.
4. Put the 2 pins into the dowel holes. Keep the top plate parallel to the bottom plate.
5. Push the top plate down by hand until the top plate touches the parting face.
6. Measure the thickness of the mould at the 4 corners.
7. Lift the top plate off. Remove the trial part.
8. Do steps 2 to 7 again with the Hybrid mould and its trial part.

**Check**

- [ ] The top plate touches the bottom plate at all points.
- [ ] Each closed mould is 21.6 ± 0.2 mm thick.
- [ ] The trial parts have no marks from the teeth.

## A3 Prepare the cavities

*Phase A, Mould preparation.* **Wait 24 h: seal coat cure.**

Prepare the faces of the 4 plates that touch the resin: the cavity floors and walls, the teeth and the parting faces.

![A3 Prepare the cavities](annotated/A3_prepare.jpg)

**Key**

1. Cavity floor
2. Teeth
3. Cavity wall
4. Overflow groove
5. Parting face

**You need**

- Abrasive paper, P400 and P800
- Laminating epoxy, approximately 30 g
- Release wax
- PVA release agent
- Soft brush, lint-free cloths, vacuum cleaner

> **WARNING:** Wear nitrile gloves and safety glasses when you apply epoxy. Epoxy can cause skin sensitisation.

> **CAUTION:** Apply thin coats only. A thick coat in the corners makes the 1.6 mm walls of the rib support thinner.

**Procedure**

1. Sand all faces that touch the resin with P400. Then sand them with P800.
2. Remove the dust with a vacuum cleaner and a clean cloth.
3. Apply a thin coat of epoxy to the same faces with a soft brush.
4. Let the epoxy cure for 24 h at 20 to 25 °C.
5. Sand the cured coat lightly with P800. Remove the dust.
6. Apply a coat of release wax. Let the wax dry for 15 minutes.
7. Polish the wax with a clean cloth.
8. Apply 2 more coats of wax with the same procedure.
9. Apply 1 thin coat of PVA release agent. Let the PVA dry for the time on its data sheet.

**Check**

- [ ] All faces are smooth and glossy.
- [ ] The vents and the overflow grooves are clear.
- [ ] There is no wax or PVA in the corners between the teeth.

> **NOTE:** Apply the wax and the PVA again before each moulding.

## B1 Mix the charge

*Phase B, Rib support moulding.*

The charge is chopped carbon tow and epoxy, half of each by mass. Each charge is the mass of the part plus 10 %.

![B1 Mix the charge](annotated/B1_mix.jpg)

**Key**

1. Mixing cup
2. Chopped carbon tow, 10 to 25 mm
3. Epoxy resin
4. Hardener
5. Digital scale, 0.1 g

**You need**

- Laminating epoxy, room-temperature cure
- Chopped carbon tow, 10 to 25 mm
- 2 mixing cups and stir sticks
- Digital scale, 0.1 g
- Nitrile gloves, safety glasses

> **WARNING:** Wear nitrile gloves and safety glasses when you mix epoxy. Epoxy can cause skin sensitisation.

> **WARNING:** Do not leave a large quantity of mixed epoxy in a deep cup. The epoxy can get hot and release fumes.

> **CAUTION:** Fill the cavity before the end of the pot life. Epoxy that starts to cure does not fill the mould.

**Procedure**

1. Put a cup on the scale and set the scale to zero.
2. Weigh the resin and the hardener into the cup. Use the mix ratio on the data sheet.
3. Stir slowly for 2 minutes. Scrape the wall and the bottom of the cup.
4. Add the chopped tow in 4 or 5 portions.
5. Stir each portion until the epoxy wets all the fibres.
6. Make one charge for each mould. Mix each charge immediately before you fill its mould.

**Charge for one rib support**

|   | Elongated | Hybrid |
|---|---|---|
| Chopped carbon tow | 132 g | 126 g |
| Epoxy, resin and hardener | 132 g | 126 g |
| Charge | 264 g | 252 g |

**Check**

- [ ] The charge has no dry fibre bundles.
- [ ] The mass of each charge is correct within 2 g.

> **NOTE:** This charge gives approximately 40 % fibre by volume.

## B2 Fill the cavity

*Phase B, Rib support moulding.*

Fill the cavity of the bottom plate. The picture shows the Elongated mould. Fill the Hybrid mould with the same procedure.

![B2 Fill the cavity](annotated/B2_pack.jpg)

**Key**

1. Gaps between the teeth: fill first
2. Teeth
3. Frame, 5 mm: fill next
4. Throat zone, solid: fill last
5. Charge

**You need**

- Charge, 264 g (Elongated) or 252 g (Hybrid) (B1)
- Wooden stick or spatula
- Nitrile gloves

> **CAUTION:** Keep the charge off the parting face. Material on the parting face stops the top plate from closing.

**Procedure**

1. Put the bottom plate on the bench with the cavity up.
2. Push the charge into the gaps between the teeth first. Use a wooden stick.
3. Fill the frame around the teeth.
4. Fill the solid throat zone last.
5. Push the charge down firmly to remove the air.
6. Make the top of the charge level. Keep the charge below the parting face.

**Check**

- [ ] The charge fills the gaps, the frame and the throat zone.
- [ ] There are no dry fibres and no air pockets.
- [ ] The parting face and the dowel holes are clean.

> **NOTE:** The open cavity is approximately 1.8 times the volume of the part. The teeth decrease it to the volume of the part when the mould closes.

## B3 Close the mould

*Phase B, Rib support moulding.*

Put the top plate on the bottom plate. The dowel pins go into their holes before the teeth touch the charge.

![B3 Close the mould](annotated/B3_close.jpg)

**Key**

1. Dowel hole: a pin goes in here
2. Top plate with its dowel pins, teeth down
3. Bottom plate, 15 mm
4. Charge

**You need**

- Top plate with its 2 dowel pins (A1)
- Nitrile gloves

> **CAUTION:** Do not close the mould without the dowel pins. The teeth of the 2 plates can hit each other.

**Procedure**

1. Make sure that the 2 pins are flush with the back face of the top plate.
2. Hold the top plate above the bottom plate with the teeth down.
3. Put the 2 pins into the dowel holes of the bottom plate.
4. Lower the top plate slowly. Keep the top plate parallel to the bottom plate.
5. Push the top plate down by hand. Let the teeth go into the charge.

**Check**

- [ ] The 2 pins are in the dowel holes.
- [ ] The top plate is parallel to the bottom plate.

## B4 Press and cure

*Phase B, Rib support moulding.* **Wait 24 h: charge cure.**

The platens push the top plate down onto the bottom plate. The unwanted resin flows out through the overflow groove and the vents.

![B4 Press and cure](annotated/B4_press.jpg)

**Key**

1. Closed mould, 21.6 mm
2. Vent: resin comes out here
3. Pry notch
4. Platen (2)
5. Steel bar (6)
6. F-clamp (6)
7. Battens

**You need**

- 2 flat platens, larger than the mould
- 6 steel bars, box section 50 × 50 × 4, 400 mm long
- 6 F-clamps, opening 200 mm or more
- 2 wooden battens
- Cloths

> **CAUTION:** Do not heat the PLA mould. PLA starts to become soft at approximately 55 °C.

> **CAUTION:** Tighten the clamps equally. Unequal pressure tilts the top plate on the dowel pins.

**Procedure**

1. Put 2 battens on the bench. Put 3 steel bars across the battens.
2. Put a platen on the bars. Put the mould on the centre of the platen.
3. Put the second platen on the mould. Put 3 steel bars on it, above the lower bars.
4. Install an F-clamp on each end of each pair of bars.
5. Tighten each clamp a small quantity. Tighten the clamps in a cross pattern.
6. Wait 1 minute after each round. Let the resin flow out.
7. Continue until the top plate touches the bottom plate at all points. Do not tighten more.
8. Remove the resin that comes out of the vents with a cloth.
9. Let the epoxy cure for 24 h at 20 to 25 °C.

**Check**

- [ ] There is no gap at the parting line.
- [ ] Resin comes out at all vents.
- [ ] The platens are parallel.

> **NOTE:** You can use a press in place of the bars and the clamps. Keep the pressure on for the full cure.

> **NOTE:** If no resin comes out at a vent, the cavity can have a void near that vent. Examine that area at B6.

## B5 Demould the part

*Phase B, Rib support moulding.*

Open the mould after the cure. Remove the rib support from its throat end.

![B5 Demould the part](annotated/B5_demould.jpg)

**Key**

1. Rib support
2. Top plate, dowel pins in it
3. Bottom plate
4. Plastic wedge at the throat end
5. Pry notch

**You need**

- Plastic wedge (nylon)

> **CAUTION:** Do not use metal tools on the mould. Metal tools cut the PLA faces.

> **CAUTION:** Do not pull on the frame or on one web. The 1.6 mm webs can break.

**Procedure**

1. Remove the clamps, the steel bars and the platens.
2. Put the plastic wedge into a pry notch. Push the wedge in slowly to open the parting line.
3. Lift the top plate straight up. The dowel pins stay in the top plate.
4. Push the wedge under the throat end of the rib support.
5. Lift the part a small distance at a time. Lift from the throat end only.

**Check**

- [ ] The rib support has no cracks and no delamination.
- [ ] The teeth of the mould have no damage.

## B6 Remove the flash

*Phase B, Rib support moulding.*

Remove the flash from each rib support. Then prepare the bond faces for the lay-up at C2.

![B6 Remove the flash](annotated/B6_trim.jpg)

**Key**

1. Elongated rib support
2. Hybrid rib support
3. Flash on the 2 mm land
4. Outer edge: sand flush
5. Sanding block, P120

**You need**

- Sharp knife
- Sanding block, abrasive paper P120
- Vernier caliper
- Template: sheet 2 of PB-EL-001 or PB-HY-001
- Dust extraction

> **WARNING:** Wear a P2 dust mask and safety glasses when you sand carbon. Use dust extraction.

**Procedure**

1. Cut the thin flash along the outer edge with a sharp knife.
2. Sand the edge flush with the sanding block and P120. Keep the block square to the face.
3. Sand the bond faces of the frame, the lands and the throat lightly with P120.
4. Remove the dust with a vacuum cleaner.
5. Measure the thickness of the frame at 6 points.
6. Put the part on the 1:1 template and compare the outlines.

**Check**

- [ ] The rib support is 10.0 ± 0.1 mm thick.
- [ ] The outline agrees with the template within 0.5 mm.
- [ ] The webs have no voids and no dry areas.

> **NOTE:** Do not drill the bolt holes now. You drill them through the handle at E2.

## C1 Cut the skins

*Phase C, Blade lay-up.*

Cut 2 skins from a cured carbon plate. The 2 skins are the same, so each skin can go on each face.

![C1 Cut the skins](annotated/C1_cut.jpg)

**Key**

1. Cured carbon plate, 3 mm
2. Cut line: the blade profile
3. Skin (2)
4. Sharp edge: round at C4

**You need**

- Cured carbon plate, 3 mm, 430 × 280 mm or larger
- Profile: `output/elongated/PB-EL-001_profile.dxf` (Hybrid: PB-HY-001)
- CNC router or waterjet
- Abrasive paper P120, isopropyl alcohol (IPA)
- Dust extraction

> **WARNING:** Wear a P2 dust mask and safety glasses when you cut or sand carbon. Use dust extraction.

**Procedure**

1. Load the profile DXF file into the software of the router or the waterjet.
2. Cut the blade part of the profile only. Cut straight across on the throat line, y = 130 mm.
3. Cut 2 skins from the plate.
4. Remove the burrs from the edges. Do not round the edges now.
5. Abrade one face of each skin with P120. This face is the bond face.
6. Clean the bond faces with IPA and a lint-free cloth.

**Check**

- [ ] The skin outline agrees with the template (sheet 2) within 0.3 mm.
- [ ] The 2 skins are the same.

> **NOTE:** The DXF file has the full outline of the paddle. The throat line, y = 130 mm, is on the REFERENCE layer.

## C2 Lay up the blade

*Phase C, Blade lay-up.*

Bond the 2 skins to the rib support with epoxy. Do C2 and C3 in one session, in the pot life of the epoxy.

![C2 Lay up the blade](annotated/C2_layup.jpg)

**Key**

1. Top skin, bond face down
2. Thin coat of epoxy on the bond faces
3. Rib support
4. Bottom skin, bond face up
5. Split line, y = 130 mm: align the 3 parts

**You need**

- Laminating epoxy, approximately 20 g
- Small foam roller or spatula
- IPA, lint-free cloths
- Release film
- Nitrile gloves, safety glasses

> **WARNING:** Wear nitrile gloves and safety glasses when you use epoxy.

> **CAUTION:** Do not fill the flutes with epoxy. Epoxy in the flutes adds mass and gives no strength.

**Procedure**

1. Clean the rib support and the 2 skins with IPA. Let them dry.
2. Mix approximately 20 g of epoxy.
3. Apply a thin, equal coat to the bond faces on one side of the rib support.
4. Apply a very thin coat to the bond face of each skin.
5. Put the bottom skin on a release film with its bond face up.
6. Put the rib support on the bottom skin with the coated side down. Align the outlines.
7. Apply a thin, equal coat to the bond faces on the top of the rib support.
8. Put the top skin on the rib support with its bond face down.
9. Align the 3 outlines and the split lines.

**Check**

- [ ] The 3 outlines agree within 0.5 mm at all points.
- [ ] The 3 parts end at the same split line.

> **NOTE:** The bond faces are the frame, the lands and the throat. A 0.15 mm wet coat on them is approximately 10 g of epoxy.

## C3 Press the blade

*Phase C, Blade lay-up.* **Wait 24 h: bond cure.**

Press the blade flat while the epoxy cures. Use 2 flat platens and 6 clamps, or a vacuum bag.

![C3 Press the blade](annotated/C3_press.jpg)

**Key**

1. Aluminium platen, 12 mm
2. Release film
3. F-clamp (6)
4. Battens

**You need**

- 2 aluminium platens, 12 × 300 × 340 mm
- 2 sheets of release film
- 6 F-clamps
- 2 wooden battens

> **CAUTION:** Tighten the clamps equally. Unequal pressure can twist the blade.

**Procedure**

1. Put the lower platen on 2 battens. Put a release film on the platen.
2. Put the blade on the film. Put the second release film on the blade.
3. Put the upper platen on the film. Align it with the lower platen.
4. Install the 6 F-clamps around the platens.
5. Tighten the clamps a small quantity at a time, in a cross pattern.
6. Remove the epoxy that comes out at the edges.
7. Let the epoxy cure for 24 h at 20 to 25 °C.

**Check**

- [ ] A small bead of epoxy comes out along all edges.
- [ ] The platens are parallel.

> **NOTE:** You can use a vacuum bag in place of the platens and the clamps.

## C4 Finish the edges

*Phase C, Blade lay-up.*

Sand the edges after the cure. The skins and the rib support then have one smooth edge.

![C4 Finish the edges](annotated/C4_edges.jpg)

**Key**

1. Top skin
2. Skin edge: sand flush
3. Rib support
4. Outer edge: round to R0.8
5. Bottom skin

**You need**

- Sanding block, abrasive paper P120 and P240
- Vernier caliper
- Dust extraction

> **WARNING:** Wear a P2 dust mask and safety glasses when you sand carbon. Use dust extraction.

**Procedure**

1. Remove the clamps, the platens and the films.
2. Sand the edges of the skins flush with the rib support. Use the sanding block and P120.
3. Round the outer edges of both skins to R0.8 mm.
4. Finish the edges with P240.
5. Measure the thickness at 6 points around the head.

**Check**

- [ ] The blade is 16.0 ± 0.2 mm thick.
- [ ] The bond lines have no gaps and no voids.
- [ ] The edges have no delamination.

## D1 Test the slot fit

*Phase D, Handle printing.*

Print the fit-test coupon and try it on the finished blade. The result sets the slot clearance of the handle.

![D1 Test the slot fit](annotated/D1_coupon.jpg)

**Key**

1. Fit-test coupon
2. Middle slot: 16 mm + 0.2 mm each face
3. 2 dimples: the +0.2 mm slot
4. Throat of the finished blade

**You need**

- Coupon file: `output/handle/fit_test_slot.stl`
- PETG filament, approximately 7 g
- Finished blade (C4)

**Procedure**

1. Print the coupon in PETG with the settings you use for the handle.
2. Push the middle slot (2 dimples) onto the throat of the finished blade.
3. Try the other slots. The +0.1 mm slot has 1 dimple and the +0.3 mm slot has 3.
4. Find the slot that slides on by hand with a light drag.
5. If the +0.2 mm slot is too tight or too loose, change `prong_clear` in `HandleSpec`.
6. Make the handle files again with `python tools/export_cad.py.`

**Check**

- [ ] The selected slot slides on by hand.
- [ ] The coupon does not move across the throat.

> **NOTE:** Use the same printer, filament and slicer settings for the coupon and the handle.

> **NOTE:** `HandleSpec` is in `paddle/geometry.py`.

## D2 Print the handle

*Phase D, Handle printing.*

Print the handle in PETG with the butt down. The handle is solid from y = 45 mm to the top.

![D2 Print the handle](annotated/D2_print.jpg)

![Infill zones of the handle](img/handle_infill.svg)

**Key**

1. Prongs
2. 100 % infill, y = 45 to 175 mm
3. 1.8 mm walls and 25% gyroid, y = 0 to 45 mm
4. Nozzle
5. Textured PEI sheet

**You need**

- Handle file: `output/handle/06_carbon_matrix_handle.stl`
- PETG filament, approximately 160 g
- 3-D printer with a textured PEI sheet

> **WARNING:** Do not touch the nozzle or the bed during the print. They are hot.

> **CAUTION:** Do not use less infill above 45 mm. With walls only, the handle is not strong enough: reserve factor 0.34.

**Procedure**

1. Load the handle file into the slicer.
2. Put the handle on the bed with the butt down. Do not add supports.
3. Set 1.8 mm walls and 25% gyroid infill.
4. Add a height range modifier from 45 mm to the top. Set 100 % infill in the modifier.
5. Print the handle in PETG.
6. Let the handle cool on the bed. Then remove the handle.
7. Remove the strings from the slot and the holes.

**Check**

- [ ] The handle is approximately 151 g.
- [ ] The slot and the 2 bolt holes are clear.
- [ ] The layers have no gaps and no cracks.

> **NOTE:** All 10 rev-8 grip surfaces fit the blade. `output/handle/` has CARBON MATRIX, the default, and VORTEX GRIP.

> **NOTE:** To get one of the other 8 surfaces, use the `--grip` option of `python tools/export_cad.py.`

## E1 Dry fit the handle

*Phase E, Final assembly.*

Fit the handle on the throat without adhesive. You drill the bolt holes in this position at E2.

![E1 Dry fit the handle](annotated/E1_fit.jpg)

**Key**

1. Slot, 16.4 mm
2. Prong (2)
3. Throat, y = 130 to 175 mm
4. Split line, y = 130 mm
5. Finished blade

**You need**

- Finished blade (C4)
- Printed handle (D2)
- Square, steel rule, fine marker

**Procedure**

1. Draw a line across both faces of the throat, 45.0 mm from the end of the blade.
2. Slide the handle onto the throat.
3. Push the handle on until the prong tips align with the 2 lines.
4. Make sure that the handle is square to the face of the blade. Use a square.
5. Make sure that the handle is on the centre line of the blade.

**Check**

- [ ] The end of the blade does not touch the slot floor. The gap is 0.5 mm.
- [ ] The handle does not move across the throat.

> **NOTE:** The 45.0 mm line gives the 0.5 mm gap between the end of the blade and the slot floor.

## E2 Drill the bolt holes

*Phase E, Final assembly.*

Drill the blade through the 2 printed holes of the handle. The handle is the drill guide.

![E2 Drill the bolt holes](annotated/E2_drill.jpg)

**Key**

1. Drill, Ø4.3 mm
2. Second printed hole
3. Handle in the dry-fit position
4. Scrap wood block

**You need**

- Pillar drill or hand drill
- HSS drill, Ø4.3 mm
- Scrap wood block
- 2 clamps
- Vacuum cleaner

> **WARNING:** Wear safety glasses and a P2 dust mask. Clamp the work before you drill. Do not hold it by hand.

> **CAUTION:** Do not let the handle move while you drill. A small movement puts the holes in the wrong position.

**Procedure**

1. Put a scrap wood block under the throat.
2. Clamp the blade and the handle in the dry-fit position.
3. Drill Ø4.3 mm through the first printed hole and through the blade.
4. Drill the second hole with the same procedure.
5. Use a low feed. Let the drill cut without force.
6. Remove the handle. Remove the dust from the holes, the throat and the slot.

**Check**

- [ ] The holes are square to the face of the blade.
- [ ] The carbon around the holes has no delamination.

## E3 Bond the handle

*Phase E, Final assembly.*

Bond the handle to the throat with a structural methacrylate adhesive for plastics.

![E3 Bond the handle](annotated/E3_glue.jpg)

**Key**

1. Bond zone: 35 mm wide, y = 130 to 175 mm, both faces
2. Adhesive beads
3. Bolt hole: keep it clear
4. Slot faces

**You need**

- Structural methacrylate adhesive for plastics
- Abrasive paper P120
- IPA, lint-free cloths
- 1 M4 screw to align the handle
- Nitrile gloves, safety glasses

> **WARNING:** Use the adhesive in an area with a good flow of air, away from flames and sparks. The vapour is flammable.

> **WARNING:** Wear nitrile gloves and safety glasses when you use the adhesive.

> **CAUTION:** Install the screws before the end of the working time of the adhesive.

**Procedure**

1. Abrade the prong area on both faces of the throat with P120. The area is 35 mm wide, y = 130 to 175 mm.
2. Abrade the 2 inner faces of the slot with P120.
3. Clean all bond faces with IPA. Let them dry.
4. Apply 4 beads of adhesive across the prong area on each face.
5. Keep the adhesive out of the bolt holes.
6. Slide the handle onto the throat to the dry-fit position.
7. Put an M4 screw through a hole to align the handle.
8. Do step E4 immediately.

**Check**

- [ ] Adhesive comes out along the prong tips.
- [ ] The prong tips align with the 2 lines.

## E4 Install the screws

*Phase E, Final assembly.* **Wait 24 h: adhesive cure.**

The 2 screws clamp the joint while the adhesive cures. The screws also hold the handle if the bond fails.

![E4 Install the screws](annotated/E4_bolts.jpg)

**Key**

1. Cap screw DIN 912 M4 × 25 (2)
2. Medium-strength threadlocker
3. Counterbore, Ø7.5 × 4.5 mm
4. Hex nut DIN 934 M4 (2), in its hex pocket

**You need**

- 2 cap screws, DIN 912 M4 × 25
- 2 hex nuts, DIN 934 M4
- Medium-strength threadlocker
- Hex key 3 mm, spanner 7 mm
- Torque screwdriver

> **CAUTION:** Do not tighten the screws more than 0.6 N·m. Too much torque crushes the printed prongs.

**Procedure**

1. Put an M4 nut into each hex pocket on the back face.
2. Apply medium-strength threadlocker to the thread of each screw.
3. Install the 2 screws from the front face, through the handle and the blade.
4. Tighten the screws to 0.6 N·m.
5. Remove the adhesive that comes out with a clean cloth.
6. Let the adhesive cure for 24 h at 20 to 25 °C. Do not use the paddle during this time.

**Check**

- [ ] The screw heads are fully in the counterbores.
- [ ] The nuts are fully in their pockets.

## E5 Inspect the paddle

*Phase E, Final assembly.*

Do the final inspection after the adhesive cures. Write the results in the inspection record.

![E5 Inspect the paddle](annotated/E5_final.jpg)

**Key**

1. Handle
2. Screws: flush or below the surface
3. Balance point
4. Edge: R0.8, no delamination

**You need**

- Steel rule, vernier caliper
- Scale, 1 g
- Thin rod

**Procedure**

1. Measure the overall length and the width.
2. Measure the thickness at 6 points on the head.
3. Weigh the paddle.
4. Balance the paddle on a thin rod across the blade. Measure from the butt to the rod.
5. Hold the blade. Try to turn and pull the handle by hand.
6. Examine the edges, the bond lines and the handle joint.

**Inspection record**

| Item | Elongated | Hybrid | Measured |
|---|---|---|---|
| Length | 390 ± 0.5 mm, limit 431.8 | 390 ± 0.5 mm, limit 431.8 |   |
| Width | 200 ± 0.5 mm | 190 ± 0.5 mm |   |
| Length + width | 590 mm, limit 609.6 | 580 mm, limit 609.6 |   |
| Thickness | 16.0 ± 0.2 mm | 16.0 ± 0.2 mm |   |
| Mass | 821 g + bond lines | 781 g + bond lines |   |
| Balance point from the butt | 228 mm | 223 mm |   |
| Handle | no movement by hand | no movement by hand |   |
| Edges and bond lines | no voids, no delamination | no voids, no delamination |   |

> **NOTE:** The face graphics in the product renders are cosmetic. If you want graphics, apply a decal after the inspection.
