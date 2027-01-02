#!/usr/bin/env python3
"""The rib support moulds: the 3-D printed two-part moulds (PB-MO-006) and the machined stack mould (PB-MO-003).

    python tools/export_mould.py

It writes to output/mould/:
  mould_elongated_bottom.stl / .step   printed mould for the Elongated (PB-MO-006): the 15 mm bottom plate with the
  mould_elongated_top.stl / .step        cavity, and the 15 mm top part (6.6 mm plate + the top-flute teeth)
  mould_hybrid_bottom.stl / .step      the same for the Hybrid
  mould_hybrid_top.stl / .step
  mould_main_plate.stl / .step         machined stack mould (PB-MO-003, CNC: PB-MO-004 / PB-MO-005): the main plate,
                                       Elongated cavity in the top face, Hybrid cavity in the bottom face
  mould_top_plate.stl / .step          its top clamp plate with the Elongated top-flute teeth
  mould_bottom_plate.stl / .step       its bottom clamp plate with the Hybrid top-flute teeth
The printed plates are in print orientation, back face on the bed (z = 0), cavity or teeth up.  The stack plates are
in the same orientation; their STEP files are for machining (aluminium) and tools/verify_cnc.py checks the G-code
against their STL files.  output/mould/mould_report.json holds the sizes, volumes, masses, the charges, hardware,
bed fit, the closed-mesh checks and the cavity checks of both.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build123d import Pos, export_step, extrude  # noqa: E402

from paddle import cad, mould, wave  # noqa: E402
from paddle.geometry import CONSTRUCTION as C  # noqa: E402
from paddle.geometry import DESIGNS, build  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
from export_rib_support import write  # noqa: E402

OUT = ROOT / "output" / "mould"
DENSITY = {"PLA": 1.24, "PETG": 1.27, "PA-CF": 1.18, "AL": 2.70}   # g/cm3 at 100 % infill; AL: 6061
CARBON = 1.50                                                 # g/cm3, moulded chopped carbon/epoxy
OVERFILL = 1.10                                               # charge = part + 10 % that leaves as flash
M = mould.MOULD
P = mould.PRINT
BED_MARGIN = 3.0                                                # each side, as in fits()


def cavity_check(o, part, slab, bottom, top) -> dict:
    """The closed cavity against the part: symmetric difference, clashes, and the open cavity (top plate off)."""
    cavity = slab - bottom - top
    open_cm3 = (slab - bottom).volume / 1000
    v = part.volume / 1000
    return dict(part_volume_cm3=round(v, 1), part_mass_g=round(v * CARBON, 1), charge_g=round(v * CARBON * OVERFILL),
                open_volume_cm3=round(open_cm3, 1), open_over_part=round(open_cm3 / v, 2),
                cavity_vs_part_mm3=round((cavity - part).volume + (part - cavity).volume, 3),
                clash_mm3=dict(bottom=round((part & bottom).volume, 3), top=round((part & top).volume, 3),
                               plates=round((top & bottom).volume, 3)))


def printed_moulds(outlines: dict) -> dict:
    """The printed two-part moulds (PB-MO-006), one for each paddle: STL + STEP in print orientation, and checks."""
    P.check()
    rep = dict(note=f"one two-part mould for each paddle, printed, each part {P.bottom:g} mm overall: the bottom plate "
                    f"with the {C.core_t:g} mm cavity ({P.floor:g} mm floor) and the bottom-flute teeth, and the top "
                    f"part: a {P.top:g} mm plate whose top-flute teeth reach {P.teeth:g} mm into the cavity. Closed "
                    f"mould {P.height:g} mm. No bolts: 2 flat platens between 3 pairs of stiff steel bars, with "
                    f"an F-clamp at each bar end (or a press), close the mould and hold it for the cure. Fill: "
                    f"chopped carbon fibre + epoxy.",
               bottom_mm=P.bottom, top_part_mm=P.top_part, top_plate_mm=round(P.top, 3), floor_mm=P.floor,
               teeth_mm=P.teeth, closed_mm=round(P.height, 3),
               closing="no bolts: 2 flat platens (12 mm aluminium) between 3 pairs of 50 x 50 x 4 steel box bars, "
                       "6 F-clamps at the bar ends, or a press",
               dowel=f"ISO 2338 parallel pin {P.dowel_d:g} h8 x {P.pin_len:g}, 2 per mould, bonded flush into the top "
                     f"plate's back face: they stand {P.pin_out:.1f} mm out of its parting face and enter the bottom "
                     f"plate before the teeth meet ({P.interleave:.1f} mm lift)",
               plates={}, cavities={}, hardware={})
    for key, o in outlines.items():
        top, bottom, lay = mould.two_part(o)
        for part, shape in (("bottom", bottom), ("top", top)):
            printed = mould.print_pose_two_part(shape, part)
            export_step(printed, str(OUT / f"mould_{key}_{part}.step"))
            r = write(printed, OUT / f"mould_{key}_{part}.stl", DENSITY)
            r["min_bed_mm"] = [round(v + 2 * BED_MARGIN) for v in sorted(r["size_mm"][:2])]
            rep["plates"][f"{key}_{part}"] = r
        at = Pos(0, 0, -P.h)
        rep["cavities"][key] = cavity_check(o, at * cad.rib_core(o, with_hole=False),
                                            at * extrude(cad.outline_face(o, -P.h), amount=2 * P.h), bottom, top)
        rep["hardware"][key] = dict(dowels=len(lay.dowels), vents=len(lay.vents), pry_notches_per_face=len(lay.notches))
    return rep


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*"):                      # old plates (REV G trays, the REV H-Q printed halves) must not
        if old.suffix in (".stl", ".step", ".json"):  # linger; the drawings written by build.py stay
            old.unlink()
    outlines = {sp.key: build(sp) for sp in DESIGNS}
    o_top, o_bot = outlines[mould.TOP], outlines[mould.BOTTOM]
    report = dict(printed=printed_moulds(outlines))
    top, main_plate, bottom = mould.mould_stack(o_top, o_bot)
    lay = mould.layout((o_top, o_bot))
    if wave.frame_in():
        rib = (f"square-profile rib, {C.n_side_ribs} ribs each side of a wide middle rib, ribs and grooves "
               f"{C.rib_pitch / 2:g} mm, webs and lands {C.rib_t:g} mm")
    else:
        rib = (f"square-wave rib, webs and lands {C.rib_t:g} mm" if wave.is_square() else f"wave walls {C.rib_t:g} mm")
    report.update(note=f"machined stack mould for both paddles: main plate {M.main:g} mm ({mould.TOP} cavity in the top face, "
                       f"{M.web:g} mm web, {mould.BOTTOM} cavity in the bottom face) between two {M.clamp:g} mm clamp "
                       f"plates that carry the top-flute teeth. Each cavity is the {C.core_t:g} mm rib support ({rib}, "
                       f"frame {C.frame_w:g} mm, solid to y = {C.solid_to:g}); the clamp plates "
                       f"seat flat on the main plate. Fill: chopped carbon fibre + epoxy.",
                  top_cavity=mould.TOP, bottom_cavity=mould.BOTTOM, main_mm=M.main, web_mm=M.web, clamp_mm=M.clamp,
                  stack_mm=M.height, core_height_mm=C.core_t, bolts_M6=len(lay.bolts), dowels=len(lay.dowels),
                  pry_notches=len(lay.notches),
                  vents_per_face=len(lay.vents), plates={}, cavities={})
    for name, shape, pose in (("main_plate", main_plate, "main"), ("top_plate", top, "top"),
                              ("bottom_plate", bottom, "bottom")):
        printed = mould.print_pose(shape, pose)
        export_step(printed, str(OUT / f"mould_{name}.step"))
        report["plates"][name] = write(printed, OUT / f"mould_{name}.stl", DENSITY)
    for key, up, clamp in ((mould.TOP, True, top), (mould.BOTTOM, False, bottom)):
        o = outlines[key]
        c = cavity_check(o, mould.place(cad.rib_core(o, with_hole=False), up),
                         mould.place(extrude(cad.outline_face(o, -M.h), amount=2 * M.h), up), main_plate, clamp)
        c["clash_mm3"] = dict(main=c["clash_mm3"]["bottom"], clamp=c["clash_mm3"]["top"])
        report["cavities"][key] = dict(face="top" if up else "bottom", **c)
    report["clash_mm3"] = dict(top_main=round((top & main_plate).volume, 3),
                               bottom_main=round((bottom & main_plate).volume, 3))
    for name, v in report["printed"]["plates"].items():
        print(f"printed {name:16s} {v['size_mm']} mm  {v['volume_cm3']} cm3 ({v['mass_g']['PLA']} g PLA solid)  "
              f"closed={v['watertight']} bodies={v['bodies']}  min bed {v['min_bed_mm']} mm")
    for key, r in report["printed"]["cavities"].items():
        print(f"printed {key:9s}: cavity vs part {r['cavity_vs_part_mm3']} mm3; clashes {r['clash_mm3']}; "
              f"open cavity {r['open_over_part']}x the part")
    for name, v in report["plates"].items():
        print(f"{name:16s} {v['size_mm']} mm  {v['volume_cm3']} cm3 ({v['mass_g']['PLA']} g PLA solid)  "
              f"closed={v['watertight']} bodies={v['bodies']}  fits: {', '.join(v['fits_bed']) or 'none listed'}")
    for key, r in report["cavities"].items():
        print(f"{key:9s} ({r['face']} face): part {r['part_volume_cm3']} cm3 = {r['part_mass_g']} g carbon, charge "
              f"{r['charge_g']} g; open cavity {r['open_over_part']}x the part; cavity vs part {r['cavity_vs_part_mm3']} mm3; "
              f"clashes {r['clash_mm3']}")
    print("plates clash", report["clash_mm3"])
    (OUT / "mould_report.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
