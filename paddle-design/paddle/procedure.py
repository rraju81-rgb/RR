"""PB-MA-001: the manufacturing and assembly procedure for both paddles (HTML -> PDF, page previews, Markdown).

The step pictures come from tools/render_steps.py (output/assembly/steps/<shot>.jpg, with the callout anchors
in <shot>.json); tools/build_procedure.py lays them out with numbered callouts, the instructions and the checks.

The text follows ASD-STE100 (Simplified Technical English): commands, at most 20 words in a procedure sentence
and 25 in a description, one instruction to a sentence, WARNING (injury) and CAUTION (damage) before the
instructions they apply to, NOTE for information only. `lint()` checks the sentence lengths.
"""
from __future__ import annotations

import base64
import html
import json
import math
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .geometry import CONSTRUCTION as C
from .geometry import ELONGATED, HANDLE, HYBRID
from .mould import PRINT as P
from .sheets import ISSUE, USAP_LEN, USAP_SUM

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "assembly"
STEPS = OUT / "steps"
DOC_NO = "PB-MA-001"
TITLE = "Manufacturing and assembly procedure"
STEM = f"{DOC_NO}_manufacturing_and_assembly"
INK, INK2, MUTED, RULE = "#0b0b0b", "#3d3c39", "#6b6a66", "#d9d7d0"
ARROW = "#1f6feb"
PHASES = {"A": ("Mould preparation", "#4a6d96"), "B": ("Rib support moulding", "#7b5a99"),
          "C": ("Blade lay-up", "#2f7d57"), "D": ("Handle printing", "#b8571c"), "E": ("Final assembly", "#a63772")}


@dataclass
class Step:
    id: str                                     # "A1"
    title: str
    shot: str                                   # picture in output/assembly/steps
    intro: str                                  # what the step does (descriptive, <= 25 words a sentence)
    key: list[tuple[str, str]]                  # (anchor in the picture, label) in callout order
    need: list[str]
    do: list[str]                               # the procedure (commands, <= 20 words a sentence)
    check: list[str]
    safety: list[tuple[str, str]] = field(default_factory=list)    # (WARNING | CAUTION | NOTE, text)
    wait: str = ""                              # "24 h"
    wait_for: str = ""                          # what cures in that time
    dims: dict[str, tuple[str, str]] = field(default_factory=dict)  # dim name -> (dim | ext | level, label)
    table: list[tuple[str, ...]] = field(default_factory=list)      # extra table: first row is the header
    table_title: str = ""


# ---------------------------------------------------------------- the content
def _mould_report() -> dict:
    p = ROOT / "output" / "mould" / "mould_report.json"
    return json.loads(p.read_text()) if p.exists() else {}


def prong_width() -> float:
    """Width of the handle's prongs in plan (mm), from the face silhouette of the printed handle: the bond area on
    each face of the throat is this wide (the throat flares out past it)."""
    from .grip import PADDLE_GRIP, handle_mesh, silhouettes
    sil = silhouettes(handle_mesh(PADDLE_GRIP["elongated"]))["face"]
    half = len(sil) // 2
    return float(2 * np.interp(HANDLE.length + HANDLE.prong_len / 2, sil[:half, 1], sil[:half, 0]))


def _cavities() -> dict:
    """Cavity checks of the printed moulds (PB-MO-006), from tools/export_mould.py."""
    rep = _mould_report()
    return (rep.get("printed") or {}).get("cavities") or rep.get("cavities") or {}


def charges() -> tuple[int, int]:
    """Forged-carbon charge of each rib support (g): the part plus 10 %, from tools/export_mould.py."""
    cav = _cavities()
    if cav:
        return int(cav["elongated"]["charge_g"]), int(cav["hybrid"]["charge_g"])
    return 264, 252


def open_over_part() -> float:
    """The open cavity (top plate off) over the part's volume, the mean of the 2 cavities."""
    cav = _cavities()
    return sum(c["open_over_part"] for c in cav.values()) / len(cav) if cav else 1.84


def pla_kg() -> float:
    """PLA for the 2 printed moulds (kg): the 4 plates, printed solid (an upper limit)."""
    pl = (_mould_report().get("printed") or {}).get("plates")
    if not pl:
        return 4.2
    return sum(v["mass_g"]["PLA"] for v in pl.values()) / 1000.0


def mould_dowels() -> int:
    """Dowel pins of one printed mould (the 2 moulds have the same number)."""
    from .geometry import build
    from .mould import layout
    counts = {len(layout((build(sp),), P).dowels) for sp in (ELONGATED, HYBRID)}
    if len(counts) != 1:
        raise ValueError(f"the 2 printed moulds have different dowel counts: {counts}")
    return counts.pop()


def bed_mm() -> str:
    """The smallest print bed for the largest plate (mm), from tools/export_mould.py."""
    pl = (_mould_report().get("printed") or {}).get("plates")
    if not pl:
        return "250 × 310"
    b = max((v["min_bed_mm"] for v in pl.values()), key=lambda q: q[0] * q[1])
    return f"{b[0]} × {b[1]}"


def _steps(mass: dict) -> list[Step]:
    el, hy = mass.get("elongated", {}), mass.get("hybrid", {})
    ce, ch = charges()
    me, mh = (el.get("mass_g", 821.1), hy.get("mass_g", 780.9))
    be, bh = (el.get("balance_mm", 227.9), hy.get("balance_mm", 222.8))
    solid, walls, infill = HANDLE.solid_from, HANDLE.walls, HANDLE.infill
    y0, y1 = HANDLE.length, HANDLE.length + HANDLE.prong_len         # split line, prong tips (paddle y)
    tip_mark = y1 - y0               # prong tips to the blade end with the blade slot_gap off the slot floor
    pw = prong_width()               # the bond area on each face of the throat: as wide as the prongs
    nd = mould_dowels()              # dowel pins of one printed mould
    return [
        Step("A1", "Make the moulds", "A1_plates",
             "Each paddle has its own two-part mould. The bottom plate has the cavity. The top plate has the teeth "
             "that close the cavity. The picture shows the Elongated plates as printed and the Hybrid plates turned "
             "over.",
             [("top", f"Top plate, {P.top_part:g} mm, teeth up"), ("bottom", f"Bottom plate, {P.bottom:g} mm, cavity up"),
              ("label", "Name, cut into the back face"), ("dowel", f"Dowel hole, Ø{P.dowel_d:g} H7 ({nd})"),
              ("vent", "Vent (6)"), ("notch", "Pry notch (2 on each plate)"),
              ("hardware", f"Dowel pins, Ø{P.dowel_d:g} × {P.pin_len:g}, {nd} for each mould")],
             ["Mould files: output/mould/*_bottom.stl and *_top.stl",
              f"PLA filament, {math.ceil(pla_kg() * 10) / 10:.1f} kg or less",
              f"3-D printer, bed {bed_mm()} mm or larger", f"Reamer, Ø{P.dowel_d:g} H7",
              f"{2 * nd} dowel pins, Ø{P.dowel_d:g} h8 × {P.pin_len:g} (ISO 2338)", "Cyanoacrylate adhesive"],
             ["Print the 4 plates with the back face on the bed. Do not use supports.",
              "Use 5 walls or more, 40 % infill or more and layers of 0.12 to 0.16 mm.",
              "Remove all strings and loose material from the teeth and the cavities.",
              f"Ream the 2 dowel holes in each plate to Ø{P.dowel_d:g} H7.",
              "Put a drop of cyanoacrylate adhesive into each dowel hole of the 2 top plates.",
              "Push a dowel pin into each of these holes from the back face. Make the pins flush with the back face.",
              "Remove the unwanted adhesive from the pins and the parting faces."],
             [f"Each bottom plate is {P.bottom:.1f} ± 0.2 mm thick.",
              f"Each top plate is {P.top:.1f} ± 0.2 mm thick at the edge, without the teeth.",
              f"The pins stand {P.pin_out:.1f} mm out of the parting face of each top plate.",
              "The pins slide into the dowel holes of the bottom plate by hand."],
             [("WARNING", "Cyanoacrylate adhesive bonds skin in seconds. Wear nitrile gloves and safety glasses."),
              ("NOTE", f"The top plate is {P.top_part:g} mm high as printed: {P.top:g} mm of plate and "
                       f"{P.teeth:g} mm of teeth."),
              ("NOTE", "You can also machine a stack mould for the 2 paddles from aluminium (PB-MO-003, PB-MO-004 "
                       "and PB-MO-005). You can use a warm cure with the aluminium mould.")]),
        Step("A2", "Dry fit the moulds", "A2_trial",
             "Do a dry fit with a PLA trial part before you mould carbon. The dry fit shows that the top plate "
             "closes fully.",
             [("trial", "Trial rib support, PLA"), ("top", "Top plate with its dowel pins, teeth down"),
              ("bottom", f"Bottom plate, {P.bottom:g} mm"), ("holes", "Dowel hole (2)"), ("parting", "Parting face")],
             ["2 trial rib supports: output/rib_support/*.stl", "The 2 moulds with their dowel pins (A1)",
              "Vernier caliper"],
             ["Print the 2 trial rib supports in PLA: 100 % infill, 0.2 mm layers, no supports.",
              "Put the Elongated trial part into the cavity of the Elongated bottom plate.",
              "Hold the top plate above the bottom plate with the teeth down.",
              "Put the 2 pins into the dowel holes. Keep the top plate parallel to the bottom plate.",
              "Push the top plate down by hand until the top plate touches the parting face.",
              "Measure the thickness of the mould at the 4 corners.",
              "Lift the top plate off. Remove the trial part.",
              "Do steps 2 to 7 again with the Hybrid mould and its trial part."],
             ["The top plate touches the bottom plate at all points.",
              f"Each closed mould is {P.height:.1f} ± 0.2 mm thick.",
              "The trial parts have no marks from the teeth."],
             [("CAUTION", "If a plate does not close, do not use force. Find the tooth that touches and "
                          "remove material with a file.")]),
        Step("A3", "Prepare the cavities", "A3_prepare",
             "Prepare the faces of the 4 plates that touch the resin: the cavity floors and walls, the teeth and "
             "the parting faces.",
             [("floor", "Cavity floor"), ("teeth", "Teeth"), ("wall", "Cavity wall"),
              ("groove", "Overflow groove"), ("parting", "Parting face")],
             ["Abrasive paper, P400 and P800", "Laminating epoxy, approximately 30 g", "Release wax",
              "PVA release agent", "Soft brush, lint-free cloths, vacuum cleaner"],
             ["Sand all faces that touch the resin with P400. Then sand them with P800.",
              "Remove the dust with a vacuum cleaner and a clean cloth.",
              "Apply a thin coat of epoxy to the same faces with a soft brush.",
              "Let the epoxy cure for 24 h at 20 to 25 °C.",
              "Sand the cured coat lightly with P800. Remove the dust.",
              "Apply a coat of release wax. Let the wax dry for 15 minutes.",
              "Polish the wax with a clean cloth.",
              "Apply 2 more coats of wax with the same procedure.",
              "Apply 1 thin coat of PVA release agent. Let the PVA dry for the time on its data sheet."],
             ["All faces are smooth and glossy.", "The vents and the overflow grooves are clear.",
              "There is no wax or PVA in the corners between the teeth."],
             [("WARNING", "Wear nitrile gloves and safety glasses when you apply epoxy. Epoxy can cause "
                          "skin sensitisation."),
              ("CAUTION", "Apply thin coats only. A thick coat in the corners makes the 1.6 mm walls of the "
                          "rib support thinner."),
              ("NOTE", "Apply the wax and the PVA again before each moulding.")],
             wait="24 h", wait_for="seal coat cure"),
        Step("B1", "Mix the charge", "B1_mix",
             "The charge is chopped carbon tow and epoxy, half of each by mass. Each charge is the mass of "
             "the part plus 10 %.",
             [("cup", "Mixing cup"), ("tow", "Chopped carbon tow, 10 to 25 mm"), ("resin", "Epoxy resin"),
              ("hardener", "Hardener"), ("display", "Digital scale, 0.1 g")],
             ["Laminating epoxy, room-temperature cure", "Chopped carbon tow, 10 to 25 mm",
              "2 mixing cups and stir sticks", "Digital scale, 0.1 g", "Nitrile gloves, safety glasses"],
             ["Put a cup on the scale and set the scale to zero.",
              "Weigh the resin and the hardener into the cup. Use the mix ratio on the data sheet.",
              "Stir slowly for 2 minutes. Scrape the wall and the bottom of the cup.",
              "Add the chopped tow in 4 or 5 portions.",
              "Stir each portion until the epoxy wets all the fibres.",
              "Make one charge for each mould. Mix each charge immediately before you fill its mould."],
             ["The charge has no dry fibre bundles.", "The mass of each charge is correct within 2 g."],
             [("WARNING", "Wear nitrile gloves and safety glasses when you mix epoxy. Epoxy can cause skin "
                          "sensitisation."),
              ("WARNING", "Do not leave a large quantity of mixed epoxy in a deep cup. The epoxy can get hot "
                          "and release fumes."),
              ("CAUTION", "Fill the cavity before the end of the pot life. Epoxy that starts to cure does not "
                          "fill the mould."),
              ("NOTE", "This charge gives approximately 40 % fibre by volume.")],
             table=[("", "Elongated", "Hybrid"), ("Chopped carbon tow", f"{ce / 2:.0f} g", f"{ch / 2:.0f} g"),
                    ("Epoxy, resin and hardener", f"{ce / 2:.0f} g", f"{ch / 2:.0f} g"),
                    ("Charge", f"{ce} g", f"{ch} g")],
             table_title="Charge for one rib support"),
        Step("B2", "Fill the cavity", "B2_pack",
             "Fill the cavity of the bottom plate. The picture shows the Elongated mould. Fill the Hybrid mould "
             "with the same procedure.",
             [("gaps", "Gaps between the teeth: fill first"), ("teeth", "Teeth"),
              ("frame", f"Frame, {C.frame_w:g} mm: fill next"), ("throat", "Throat zone, solid: fill last"),
              ("cup", "Charge")],
             [f"Charge, {ce} g (Elongated) or {ch} g (Hybrid) (B1)", "Wooden stick or spatula", "Nitrile gloves"],
             ["Put the bottom plate on the bench with the cavity up.",
              "Push the charge into the gaps between the teeth first. Use a wooden stick.",
              "Fill the frame around the teeth.",
              "Fill the solid throat zone last.",
              "Push the charge down firmly to remove the air.",
              "Make the top of the charge level. Keep the charge below the parting face."],
             ["The charge fills the gaps, the frame and the throat zone.",
              "There are no dry fibres and no air pockets.",
              "The parting face and the dowel holes are clean."],
             [("CAUTION", "Keep the charge off the parting face. Material on the parting face stops the "
                          "top plate from closing."),
              ("NOTE", f"The open cavity is approximately {open_over_part():.1f} times the volume of the part. "
                       "The teeth decrease it to the volume of the part when the mould closes.")]),
        Step("B3", "Close the mould", "B3_close",
             "Put the top plate on the bottom plate. The dowel pins go into their holes before the teeth touch "
             "the charge.",
             [("holes", "Dowel hole: a pin goes in here"), ("top", "Top plate with its dowel pins, teeth down"),
              ("bottom", f"Bottom plate, {P.bottom:g} mm"), ("charge", "Charge")],
             ["Top plate with its 2 dowel pins (A1)", "Nitrile gloves"],
             ["Make sure that the 2 pins are flush with the back face of the top plate.",
              "Hold the top plate above the bottom plate with the teeth down.",
              "Put the 2 pins into the dowel holes of the bottom plate.",
              "Lower the top plate slowly. Keep the top plate parallel to the bottom plate.",
              "Push the top plate down by hand. Let the teeth go into the charge."],
             ["The 2 pins are in the dowel holes.", "The top plate is parallel to the bottom plate."],
             [("CAUTION", "Do not close the mould without the dowel pins. The teeth of the 2 plates can hit each "
                          "other.")]),
        Step("B4", "Press and cure", "B4_press",
             "The platens push the top plate down onto the bottom plate. The unwanted resin flows out through the "
             "overflow groove and the vents.",
             [("mould", f"Closed mould, {P.height:g} mm"), ("vent", "Vent: resin comes out here"),
              ("notch", "Pry notch"), ("platen", "Platen (2)"), ("bars", "Steel bar (6)"),
              ("clamp", "F-clamp (6)"), ("battens", "Battens")],
             ["2 flat platens, larger than the mould", "6 steel bars, box section 50 × 50 × 4, 400 mm long",
              "6 F-clamps, opening 200 mm or more", "2 wooden battens", "Cloths"],
             ["Put 2 battens on the bench. Put 3 steel bars across the battens.",
              "Put a platen on the bars. Put the mould on the centre of the platen.",
              "Put the second platen on the mould. Put 3 steel bars on it, above the lower bars.",
              "Install an F-clamp on each end of each pair of bars.",
              "Tighten each clamp a small quantity. Tighten the clamps in a cross pattern.",
              "Wait 1 minute after each round. Let the resin flow out.",
              "Continue until the top plate touches the bottom plate at all points. Do not tighten more.",
              "Remove the resin that comes out of the vents with a cloth.",
              "Let the epoxy cure for 24 h at 20 to 25 °C."],
             ["There is no gap at the parting line.", "Resin comes out at all vents.", "The platens are parallel."],
             [("CAUTION", "Do not heat the PLA mould. PLA starts to become soft at approximately 55 °C."),
              ("CAUTION", "Tighten the clamps equally. Unequal pressure tilts the top plate on the dowel pins."),
              ("NOTE", "You can use a press in place of the bars and the clamps. Keep the pressure on for the "
                       "full cure."),
              ("NOTE", "If no resin comes out at a vent, the cavity can have a void near that vent. "
                       "Examine that area at B6.")],
             wait="24 h", wait_for="charge cure"),
        Step("B5", "Demould the part", "B5_demould",
             "Open the mould after the cure. Remove the rib support from its throat end.",
             [("el", "Rib support"), ("top", "Top plate, dowel pins in it"), ("bottom", "Bottom plate"),
              ("wedge", "Plastic wedge at the throat end"), ("notch", "Pry notch")],
             ["Plastic wedge (nylon)"],
             ["Remove the clamps, the steel bars and the platens.",
              "Put the plastic wedge into a pry notch. Push the wedge in slowly to open the parting line.",
              "Lift the top plate straight up. The dowel pins stay in the top plate.",
              "Push the wedge under the throat end of the rib support.",
              "Lift the part a small distance at a time. Lift from the throat end only."],
             ["The rib support has no cracks and no delamination.", "The teeth of the mould have no damage."],
             [("CAUTION", "Do not use metal tools on the mould. Metal tools cut the PLA faces."),
              ("CAUTION", f"Do not pull on the frame or on one web. The {C.rib_t:g} mm webs can break.")]),
        Step("B6", "Remove the flash", "B6_trim",
             "Remove the flash from each rib support. Then prepare the bond faces for the lay-up at C2.",
             [("el", "Elongated rib support"), ("hy", "Hybrid rib support"), ("flash", "Flash on the 2 mm land"),
              ("edge", "Outer edge: sand flush"), ("block", "Sanding block, P120")],
             ["Sharp knife", "Sanding block, abrasive paper P120", "Vernier caliper",
              "Template: sheet 2 of PB-EL-001 or PB-HY-001", "Dust extraction"],
             ["Cut the thin flash along the outer edge with a sharp knife.",
              "Sand the edge flush with the sanding block and P120. Keep the block square to the face.",
              "Sand the bond faces of the frame, the lands and the throat lightly with P120.",
              "Remove the dust with a vacuum cleaner.",
              "Measure the thickness of the frame at 6 points.",
              "Put the part on the 1:1 template and compare the outlines."],
             [f"The rib support is {C.core_t:.1f} ± 0.1 mm thick.", "The outline agrees with the template within 0.5 mm.",
              "The webs have no voids and no dry areas."],
             [("WARNING", "Wear a P2 dust mask and safety glasses when you sand carbon. Use dust extraction."),
              ("NOTE", "Do not drill the bolt holes now. You drill them through the handle at E2.")]),
        Step("C1", "Cut the skins", "C1_cut",
             "Cut 2 skins from a cured carbon plate. The 2 skins are the same, so each skin can go on "
             "each face.",
             [("plate", "Cured carbon plate, 3 mm"), ("outline", "Cut line: the blade profile"),
              ("skin", "Skin (2)"), ("edge", "Sharp edge: round at C4")],
             ["Cured carbon plate, 3 mm, 430 × 280 mm or larger",
              "Profile: output/elongated/PB-EL-001_profile.dxf (Hybrid: PB-HY-001)",
              "CNC router or waterjet", "Abrasive paper P120, isopropyl alcohol (IPA)", "Dust extraction"],
             ["Load the profile DXF file into the software of the router or the waterjet.",
              "Cut the blade part of the profile only. Cut straight across on the throat line, y = 130 mm.",
              "Cut 2 skins from the plate.",
              "Remove the burrs from the edges. Do not round the edges now.",
              "Abrade one face of each skin with P120. This face is the bond face.",
              "Clean the bond faces with IPA and a lint-free cloth."],
             ["The skin outline agrees with the template (sheet 2) within 0.3 mm.", "The 2 skins are the same."],
             [("WARNING", "Wear a P2 dust mask and safety glasses when you cut or sand carbon. "
                          "Use dust extraction."),
              ("NOTE", "The DXF file has the full outline of the paddle. The throat line, y = 130 mm, is on "
                       "the REFERENCE layer.")]),
        Step("C2", "Lay up the blade", "C2_layup",
             "Bond the 2 skins to the rib support with epoxy. Do C2 and C3 in one session, in the pot life of "
             "the epoxy.",
             [("skin_top", "Top skin, bond face down"), ("epoxy", "Thin coat of epoxy on the bond faces"),
              ("core", "Rib support"), ("skin_bottom", "Bottom skin, bond face up"),
              ("split", "Split line, y = 130 mm: align the 3 parts")],
             ["Laminating epoxy, approximately 20 g", "Small foam roller or spatula", "IPA, lint-free cloths",
              "Release film", "Nitrile gloves, safety glasses"],
             ["Clean the rib support and the 2 skins with IPA. Let them dry.",
              "Mix approximately 20 g of epoxy.",
              "Apply a thin, equal coat to the bond faces on one side of the rib support.",
              "Apply a very thin coat to the bond face of each skin.",
              "Put the bottom skin on a release film with its bond face up.",
              "Put the rib support on the bottom skin with the coated side down. Align the outlines.",
              "Apply a thin, equal coat to the bond faces on the top of the rib support.",
              "Put the top skin on the rib support with its bond face down.",
              "Align the 3 outlines and the split lines."],
             ["The 3 outlines agree within 0.5 mm at all points.", "The 3 parts end at the same split line."],
             [("WARNING", "Wear nitrile gloves and safety glasses when you use epoxy."),
              ("CAUTION", "Do not fill the flutes with epoxy. Epoxy in the flutes adds mass and gives no "
                          "strength."),
              ("NOTE", "The bond faces are the frame, the lands and the throat. A 0.15 mm wet coat on them is "
                       "approximately 10 g of epoxy.")]),
        Step("C3", "Press the blade", "C3_press",
             "Press the blade flat while the epoxy cures. Use 2 flat platens and 6 clamps, or a vacuum bag.",
             [("platen", "Aluminium platen, 12 mm"), ("film", "Release film"), ("clamp", "F-clamp (6)"),
              ("battens", "Battens")],
             ["2 aluminium platens, 12 × 300 × 340 mm", "2 sheets of release film", "6 F-clamps",
              "2 wooden battens"],
             ["Put the lower platen on 2 battens. Put a release film on the platen.",
              "Put the blade on the film. Put the second release film on the blade.",
              "Put the upper platen on the film. Align it with the lower platen.",
              "Install the 6 F-clamps around the platens.",
              "Tighten the clamps a small quantity at a time, in a cross pattern.",
              "Remove the epoxy that comes out at the edges.",
              "Let the epoxy cure for 24 h at 20 to 25 °C."],
             ["A small bead of epoxy comes out along all edges.", "The platens are parallel."],
             [("CAUTION", "Tighten the clamps equally. Unequal pressure can twist the blade."),
              ("NOTE", "You can use a vacuum bag in place of the platens and the clamps.")],
             wait="24 h", wait_for="bond cure"),
        Step("C4", "Finish the edges", "C4_edges",
             "Sand the edges after the cure. The skins and the rib support then have one smooth edge.",
             [("face", "Top skin"), ("skin", "Skin edge: sand flush"), ("core", "Rib support"),
              ("round", "Outer edge: round to R0.8"), ("skin_b", "Bottom skin")],
             ["Sanding block, abrasive paper P120 and P240", "Vernier caliper", "Dust extraction"],
             ["Remove the clamps, the platens and the films.",
              "Sand the edges of the skins flush with the rib support. Use the sanding block and P120.",
              "Round the outer edges of both skins to R0.8 mm.",
              "Finish the edges with P240.",
              "Measure the thickness at 6 points around the head."],
             ["The blade is 16.0 ± 0.2 mm thick.", "The bond lines have no gaps and no voids.",
              "The edges have no delamination."],
             [("WARNING", "Wear a P2 dust mask and safety glasses when you sand carbon. Use dust extraction.")],
             dims={"thick": ("dim", "16")}),
        Step("D1", "Test the slot fit", "D1_coupon",
             "Print the fit-test coupon and try it on the finished blade. The result sets the slot clearance "
             "of the handle.",
             [("coupon", "Fit-test coupon"), ("slot", "Middle slot: 16 mm + 0.2 mm each face"),
              ("dimples", "2 dimples: the +0.2 mm slot"), ("throat", "Throat of the finished blade")],
             ["Coupon file: output/handle/fit_test_slot.stl", "PETG filament, approximately 7 g",
              "Finished blade (C4)"],
             ["Print the coupon in PETG with the settings you use for the handle.",
              "Push the middle slot (2 dimples) onto the throat of the finished blade.",
              "Try the other slots. The +0.1 mm slot has 1 dimple and the +0.3 mm slot has 3.",
              "Find the slot that slides on by hand with a light drag.",
              "If the +0.2 mm slot is too tight or too loose, change prong_clear in HandleSpec.",
              "Make the handle files again with python tools/export_cad.py."],
             ["The selected slot slides on by hand.", "The coupon does not move across the throat."],
             [("NOTE", "Use the same printer, filament and slicer settings for the coupon and the handle."),
              ("NOTE", "HandleSpec is in paddle/geometry.py.")]),
        Step("D2", "Print the handle", "D2_print",
             f"Print the handle in PETG with the butt down. The handle is solid from y = {solid:g} mm to the "
             "top.",
             [("prongs", "Prongs"), ("solid", f"100 % infill, y = {solid:g} to {y1:g} mm"),
              ("infill", f"{walls:g} mm walls and {infill:.0%} gyroid, y = 0 to {solid:g} mm"),
              ("nozzle", "Nozzle"), ("bed", "Textured PEI sheet")],
             ["Handle file: output/handle/06_carbon_matrix_handle.stl", "PETG filament, approximately 160 g",
              "3-D printer with a textured PEI sheet"],
             ["Load the handle file into the slicer.",
              "Put the handle on the bed with the butt down. Do not add supports.",
              f"Set {walls:g} mm walls and {infill:.0%} gyroid infill.",
              f"Add a height range modifier from {solid:g} mm to the top. Set 100 % infill in the modifier.",
              "Print the handle in PETG.",
              "Let the handle cool on the bed. Then remove the handle.",
              "Remove the strings from the slot and the holes."],
             ["The handle is approximately 151 g.", "The slot and the 2 bolt holes are clear.",
              "The layers have no gaps and no cracks."],
             [("WARNING", "Do not touch the nozzle or the bed during the print. They are hot."),
              ("CAUTION", f"Do not use less infill above {solid:g} mm. With walls only, the handle is not "
                          "strong enough: reserve factor 0.34."),
              ("NOTE", "All 10 rev-8 grip surfaces fit the blade. output/handle/ has CARBON MATRIX, the default, "
                       "and VORTEX GRIP."),
              ("NOTE", "To get one of the other 8 surfaces, use the --grip option of python tools/export_cad.py.")],
             dims={"level45": ("level", f"y = {solid:g} mm")}),
        Step("E1", "Dry fit the handle", "E1_fit",
             "Fit the handle on the throat without adhesive. You drill the bolt holes in this position at E2.",
             [("slot", f"Slot, {16 + 2 * HANDLE.prong_clear:g} mm"), ("prong", "Prong (2)"),
              ("throat", f"Throat, y = {y0:g} to {y1:g} mm"), ("split", f"Split line, y = {y0:g} mm"),
              ("blade", "Finished blade")],
             ["Finished blade (C4)", "Printed handle (D2)", "Square, steel rule, fine marker"],
             [f"Draw a line across both faces of the throat, {tip_mark:.1f} mm from the end of the blade.",
              "Slide the handle onto the throat.",
              "Push the handle on until the prong tips align with the 2 lines.",
              "Make sure that the handle is square to the face of the blade. Use a square.",
              "Make sure that the handle is on the centre line of the blade."],
             [f"The end of the blade does not touch the slot floor. The gap is {HANDLE.slot_gap:g} mm.",
              "The handle does not move across the throat."],
             [("NOTE", f"The {tip_mark:.1f} mm line gives the {HANDLE.slot_gap:g} mm gap between the end of "
                       "the blade and the slot floor.")]),
        Step("E2", "Drill the bolt holes", "E2_drill",
             "Drill the blade through the 2 printed holes of the handle. The handle is the drill guide.",
             [("bit", f"Drill, Ø{HANDLE.bolt_hole:g} mm"), ("hole2", "Second printed hole"),
              ("handle", "Handle in the dry-fit position"), ("block", "Scrap wood block")],
             ["Pillar drill or hand drill", f"HSS drill, Ø{HANDLE.bolt_hole:g} mm", "Scrap wood block",
              "2 clamps", "Vacuum cleaner"],
             ["Put a scrap wood block under the throat.",
              "Clamp the blade and the handle in the dry-fit position.",
              f"Drill Ø{HANDLE.bolt_hole:g} mm through the first printed hole and through the blade.",
              "Drill the second hole with the same procedure.",
              "Use a low feed. Let the drill cut without force.",
              "Remove the handle. Remove the dust from the holes, the throat and the slot."],
             ["The holes are square to the face of the blade.", "The carbon around the holes has no delamination."],
             [("WARNING", "Wear safety glasses and a P2 dust mask. Clamp the work before you drill. "
                          "Do not hold it by hand."),
              ("CAUTION", "Do not let the handle move while you drill. A small movement puts the holes in the "
                          "wrong position.")]),
        Step("E3", "Bond the handle", "E3_glue",
             "Bond the handle to the throat with a structural methacrylate adhesive for plastics.",
             [("zone", f"Bond zone: {pw:.0f} mm wide, y = {y0:g} to {y1:g} mm, both faces"),
              ("beads", "Adhesive beads"),
              ("hole", "Bolt hole: keep it clear"), ("slot", "Slot faces")],
             ["Structural methacrylate adhesive for plastics", "Abrasive paper P120",
              "IPA, lint-free cloths", "1 M4 screw to align the handle", "Nitrile gloves, safety glasses"],
             [f"Abrade the prong area on both faces of the throat with P120. The area is {pw:.0f} mm wide, "
              f"y = {y0:g} to {y1:g} mm.",
              "Abrade the 2 inner faces of the slot with P120.",
              "Clean all bond faces with IPA. Let them dry.",
              "Apply 4 beads of adhesive across the prong area on each face.",
              "Keep the adhesive out of the bolt holes.",
              "Slide the handle onto the throat to the dry-fit position.",
              "Put an M4 screw through a hole to align the handle.",
              "Do step E4 immediately."],
             ["Adhesive comes out along the prong tips.", "The prong tips align with the 2 lines."],
             [("WARNING", "Use the adhesive in an area with a good flow of air, away from flames and sparks. "
                          "The vapour is flammable."),
              ("WARNING", "Wear nitrile gloves and safety glasses when you use the adhesive."),
              ("CAUTION", "Install the screws before the end of the working time of the adhesive.")]),
        Step("E4", "Install the screws", "E4_bolts",
             "The 2 screws clamp the joint while the adhesive cures. The screws also hold the handle if the "
             "bond fails.",
             [("screw", "Cap screw DIN 912 M4 × 25 (2)"), ("thread", "Medium-strength threadlocker"),
              ("cbore", f"Counterbore, Ø{HANDLE.cbore_d:g} × {HANDLE.cbore_depth:g} mm"),
              ("nut", "Hex nut DIN 934 M4 (2), in its hex pocket")],
             ["2 cap screws, DIN 912 M4 × 25", "2 hex nuts, DIN 934 M4", "Medium-strength threadlocker",
              "Hex key 3 mm, spanner 7 mm", "Torque screwdriver"],
             ["Put an M4 nut into each hex pocket on the back face.",
              "Apply medium-strength threadlocker to the thread of each screw.",
              "Install the 2 screws from the front face, through the handle and the blade.",
              "Tighten the screws to 0.6 N·m.",
              "Remove the adhesive that comes out with a clean cloth.",
              "Let the adhesive cure for 24 h at 20 to 25 °C. Do not use the paddle during this time."],
             ["The screw heads are fully in the counterbores.", "The nuts are fully in their pockets."],
             [("CAUTION", "Do not tighten the screws more than 0.6 N·m. Too much torque crushes the printed "
                          "prongs.")],
             wait="24 h", wait_for="adhesive cure"),
        Step("E5", "Inspect the paddle", "E5_final",
             "Do the final inspection after the adhesive cures. Write the results in the inspection record.",
             [("handle", "Handle"), ("screws", "Screws: flush or below the surface"),
              ("balance", "Balance point"), ("edge", "Edge: R0.8, no delamination")],
             ["Steel rule, vernier caliper", "Scale, 1 g", "Thin rod"],
             ["Measure the overall length and the width.",
              "Measure the thickness at 6 points on the head.",
              "Weigh the paddle.",
              "Balance the paddle on a thin rod across the blade. Measure from the butt to the rod.",
              "Hold the blade. Try to turn and pull the handle by hand.",
              "Examine the edges, the bond lines and the handle joint."],
             [],
             [("NOTE", "The face graphics in the product renders are cosmetic. If you want graphics, apply a "
                       "decal after the inspection.")],
             dims={"length": ("dim", f"{ELONGATED.length:g}"), "width": ("dim", f"{ELONGATED.width:g}"),
                   "len_a": ("ext", ""), "len_b": ("ext", ""), "wid_a": ("ext", ""), "wid_b": ("ext", "")},
             table=[("Item", "Elongated", "Hybrid", "Measured"),
                    ("Length", f"{ELONGATED.length:g} ± 0.5 mm, limit {USAP_LEN:g}",
                     f"{HYBRID.length:g} ± 0.5 mm, limit {USAP_LEN:g}", ""),
                    ("Width", f"{ELONGATED.width:g} ± 0.5 mm", f"{HYBRID.width:g} ± 0.5 mm", ""),
                    ("Length + width", f"{ELONGATED.length + ELONGATED.width:g} mm, limit {USAP_SUM:g}",
                     f"{HYBRID.length + HYBRID.width:g} mm, limit {USAP_SUM:g}", ""),
                    ("Thickness", "16.0 ± 0.2 mm", "16.0 ± 0.2 mm", ""),
                    ("Mass", f"{me:.0f} g + bond lines", f"{mh:.0f} g + bond lines", ""),
                    ("Balance point from the butt", f"{be:.0f} mm", f"{bh:.0f} mm", ""),
                    ("Handle", "no movement by hand", "no movement by hand", ""),
                    ("Edges and bond lines", "no voids, no delamination", "no voids, no delamination", "")],
             table_title="Inspection record"),
    ]


def _parts_key() -> list[tuple[str, str]]:
    return [("skin_top", "Top skin"), ("core", "Rib support"), ("skin_bottom", "Bottom skin"),
            ("handle", "Printed handle"), ("screws", "Cap screw M4 × 25 (2)"), ("nuts", "Hex nut M4 (2)")]


SAFETY = [
    ("WARNING", "Wear nitrile gloves and safety glasses when you use epoxy or adhesive. Epoxy and adhesive can "
                "cause skin sensitisation and eye injury."),
    ("WARNING", "Wear a P2 (FFP2 or N95) dust mask when you cut, sand or drill carbon. Use dust extraction. "
                "Carbon dust irritates the skin, the eyes and the lungs."),
    ("WARNING", "Use the methacrylate adhesive in an area with a good flow of air, away from flames and "
                "sparks. The vapour is flammable."),
    ("WARNING", "Do not leave a large quantity of mixed epoxy in a deep cup. The epoxy can get hot and release "
                "fumes."),
    ("WARNING", "Do not touch the nozzle or the bed of the printer during a print. They are hot."),
    ("WARNING", "Clamp the work before you drill. Do not hold it by hand."),
    ("WARNING", "Keep your hands away from the platens, the press and the clamps when you apply pressure."),
]
HOW_TO = [
    "Do the phases in the sequence A to E. Each step has a picture, a key, the materials, the procedure "
    "and the checks.",
    "The numbers in each picture agree with the numbers in the key. The blue arrows show the direction of "
    "movement.",
    "Do the steps for both paddles. Most pictures show the Elongated. The procedure for the Hybrid is the same.",
]
WORK_AREA = [
    "Work in a clean, dry room at 20 to 25 °C.",
    "Keep the epoxy, the adhesive and the parts at room temperature for 24 h before you use them.",
    "Read the data sheets of the epoxy and the adhesive. Use their mix ratio, pot life and cure time.",
    "Keep a record of the batch numbers of the epoxy and the adhesive.",
]
PPE = ["Nitrile gloves", "Safety glasses", "P2 (FFP2 or N95) dust mask", "Overalls or an apron"]
DOCS = [("PB-EL-001, PB-HY-001", "Paddle drawings: sheet 1 general arrangement, sheet 2 1:1 template, "
                                 "sheet 3 rib support"),
        ("PB-MO-006", "Printed rib support moulds, one for each paddle"),
        ("PB-MO-003, PB-MO-004, PB-MO-005", "Machined aluminium stack mould (option)"),
        ("PB-GR-002", "Printed handle interface"),
        ("output/mould/", "Printed mould plates (STL, STEP), machined stack mould (STEP)"),
        ("output/rib_support/", "Trial rib supports, STL"),
        ("output/handle/", "Handle and fit-test coupon, STL"),
        ("output/<design>/*_profile.dxf", "Cut profile of the skins")]
TOOLS = [("3-D printer, bed 250 × 310 mm or larger, for PLA", "Mould plates, trial parts", "A1, A2"),
         ("3-D printer with a textured PEI sheet, for PETG", "Handle, fit-test coupon", "D1, D2"),
         ("Reamer, Ø6 H7", "Dowel holes", "A1"),
         ("Digital scale, 0.1 g", "Epoxy and fibre", "B1, C2"),
         ("2 flat, stiff platens, 12 × 300 × 340 mm aluminium, or a press", "Pressure", "B4, C3"),
         ("6 steel bars, box section 50 × 50 × 4, 400 mm", "Platen support", "B4"),
         ("6 F-clamps, opening 200 mm or more, 2 wooden battens", "Pressure, support", "B4, C3"),
         ("Plastic wedge (nylon)", "Demoulding", "B5"),
         ("Sharp knife, sanding block", "Flash, edges", "B6, C4"),
         ("CNC router or waterjet", "Skins", "C1"),
         ("Pillar drill, HSS drill Ø4.3 mm, scrap wood block", "Bolt holes", "E2"),
         ("Hex key 3 mm, spanner 7 mm, torque screwdriver", "M4 screws", "E4"),
         ("Square, steel rule, vernier caliper, fine marker", "Checks, marks", "All"),
         ("Vacuum cleaner and dust extraction", "Dust", "All")]


def _trial_pla_kg() -> float:
    """PLA for the heavier trial rib support (kg), from tools/export_rib_support.py."""
    p = ROOT / "output" / "rib_support" / "rib_support_report.json"
    if not p.exists():
        return 0.2
    return max(d["mass_g"]["PLA"] for d in json.loads(p.read_text())["designs"].values()) / 1000.0


def _consumables(mass: dict) -> list[tuple[str, str, str]]:
    ce, ch = charges()
    return [("PLA filament", f"{math.ceil(pla_kg() * 10) / 10:.1f} kg or less for the 2 moulds, "
             f"{math.ceil(_trial_pla_kg() * 20) / 20:.2f} kg for each trial part", "A1, A2"),
            ("PETG filament", "Approximately 0.17 kg for each handle and coupon", "D1, D2"),
            ("Laminating epoxy, room-temperature cure", f"{ce // 2} g (Elongated) or {ch // 2} g (Hybrid) "
             "in the charge, 20 g for the skins, 30 g for the seal coat of the 2 moulds", "A3, B1, C2"),
            ("Chopped carbon tow, 10 to 25 mm", f"{ce // 2} g (Elongated) or {ch // 2} g (Hybrid)", "B1"),
            ("Cured woven carbon plate, 3 mm", "430 × 280 mm or larger for 2 skins", "C1"),
            ("Release wax and PVA release agent", "3 coats of wax, 1 coat of PVA", "A3"),
            ("Abrasive paper P120, P240, P400, P800", "", "A3, B6, C1, C4, E3"),
            ("Isopropyl alcohol (IPA), lint-free cloths", "", "C1, C2, E3"),
            ("Release film", "2 sheets, 320 × 360 mm", "C3"),
            ("Cyanoacrylate adhesive, medium viscosity", "4 drops", "A1"),
            ("Structural methacrylate adhesive for plastics", "Approximately 5 g", "E3"),
            ("Medium-strength threadlocker", "", "E4"),
            ("Mixing cups, stir sticks, nitrile gloves", "", "All")]


# ---------------------------------------------------------------- STE check
WORDS = re.compile(r"[A-Za-z0-9Ø][\w./×±°·%+-]*")


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text.strip()) if s]


def lint(steps: list[Step]) -> list[str]:
    """Sentences over the STE limits (20 words in a procedure, 25 in a description) and banned punctuation."""
    out = []

    def chk(where, text, limit):
        if ";" in text:
            out.append(f"{where}: semicolon: {text}")
        for s in sentences(text):
            n = len(WORDS.findall(s))
            if n > limit:
                out.append(f"{where}: {n} words > {limit}: {s}")
    for s in steps:
        chk(f"{s.id} intro", s.intro, 25)
        for i, t in enumerate(s.do, 1):
            chk(f"{s.id}.{i}", t, 20)
        for t in s.check:
            chk(f"{s.id} check", t, 25)
        for k, t in s.safety:
            chk(f"{s.id} {k}", t, 20)
    for k, t in SAFETY:
        chk(f"safety {k}", t, 25)
    for t in HOW_TO + WORK_AREA:
        chk("front", t, 25)
    return out


# ---------------------------------------------------------------- callouts
def _px(ov: dict, key: str) -> np.ndarray:
    W, H = ov["size"]
    x, y = ov["anchors"][key]
    return np.array([x * W, y * H])


def _cross(p1, p2, p3, p4) -> bool:
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0


def _seg_point(a: np.ndarray, b: np.ndarray, q: np.ndarray) -> np.ndarray:
    """The point of segment a-b nearest to q."""
    d = b - a
    t = float(np.clip(np.dot(q - a, d) / max(float(np.dot(d, d)), 1e-9), 0.0, 1.0))
    return a + t * d


def place_balloons(anchors: np.ndarray, W: float, H: float, r: float, reach: float) -> np.ndarray:
    """Balloon centres: pushed out from the cluster of anchors, apart from each other, off the anchors and off
    the other leaders, inside the picture; then swapped in pairs while two leaders cross."""
    n = len(anchors)
    c = anchors.mean(axis=0) if n > 1 else np.array([W / 2, H / 2])
    pref = []
    for a in anchors:
        d = a - c
        if np.linalg.norm(d) < 2 * r:
            d = a - np.array([W / 2, H / 2])
        if np.linalg.norm(d) < 1:
            d = np.array([-1.0, -1.0])
        pref.append(a + d / np.linalg.norm(d) * reach)
    pref = np.array(pref)
    p = pref.copy()
    lo, hi = np.array([r * 1.4, r * 1.4]), np.array([W - r * 1.4, H - r * 1.4])
    gap, clear = 0.8 * r, 1.0 * r
    for _ in range(600):
        for i in range(n):
            for j in range(i + 1, n):
                v = p[i] - p[j]
                d = float(np.linalg.norm(v))
                if d < 2 * r + gap:
                    v = v / d if d > 1e-6 else np.array([1.0, 0.0])
                    p[i] += v * (2 * r + gap - d) / 2
                    p[j] -= v * (2 * r + gap - d) / 2
            for k in range(n):
                v = p[i] - anchors[k]
                d = float(np.linalg.norm(v))
                if d < r + clear:
                    v = v / d if d > 1e-6 else np.array([0.0, -1.0])
                    p[i] += v * (r + clear - d)
                if k != i:                           # keep balloon i off leader k
                    q = _seg_point(anchors[k], p[k], p[i])
                    v = p[i] - q
                    d = float(np.linalg.norm(v))
                    if d < r + 0.5 * clear:
                        v = v / d if d > 1e-6 else np.array([0.0, -1.0])
                        p[i] += v * (r + 0.5 * clear - d) * 0.6
        p += 0.03 * (pref - p)
        p = np.clip(p, lo, hi)
    for _ in range(3):
        for i in range(n):
            for j in range(i + 1, n):
                if _cross(anchors[i], p[i], anchors[j], p[j]):
                    p[[i, j]] = p[[j, i]]
    return p


def _arrow_head(p0, p1, size):
    d = (p1 - p0) / max(float(np.linalg.norm(p1 - p0)), 1e-6)
    n = np.array([-d[1], d[0]])
    return [p1, p1 - d * size + n * size * 0.55, p1 - d * size - n * size * 0.55]


def _pts(pts) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def overlay_svg(ov: dict, key: list[tuple[str, str]], dims: dict | None = None, embed: str | None = None,
                show_arrows: bool = True) -> str:
    """The callouts of one picture as an SVG the size of the picture (viewBox in its pixels). All sizes scale
    with the picture width, so a callout has the same size on the page at any render resolution."""
    W, H = ov["size"]
    k = W / 1000.0
    r = 22.0 * k
    keys = [n for n, _ in key if n in ov["anchors"]]
    a = np.array([_px(ov, n) for n in keys]) if keys else np.zeros((0, 2))
    p = place_balloons(a, W, H, r, reach=105.0 * k) if len(keys) else a
    font = 'font-family="Inter, DejaVu Sans, sans-serif" font-weight="700"'
    g = []
    if embed:
        g.append(f'<image href="{embed}" x="0" y="0" width="{W}" height="{H}"/>')
    for name, (x0, y0, x1, y1) in (ov.get("dims") or {}).items():
        kind, label = (dims or {}).get(name, ("dim", ""))
        q0, q1 = np.array([x0 * W, y0 * H]), np.array([x1 * W, y1 * H])
        dash = f' stroke-dasharray="{14 * k:.1f} {9 * k:.1f}"' if kind == "level" else ""
        sw = (2.0 if kind == "ext" else 2.8) * k
        g.append(f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="#fff" '
                 f'stroke-width="{sw + 4 * k:.1f}" stroke-linecap="round" opacity="0.85"/>'
                 f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" stroke="{INK}" '
                 f'stroke-width="{sw:.1f}"{dash}/>')
        if kind == "dim":
            g.append(f'<polygon points="{_pts(_arrow_head(q0, q1, 19 * k))}" fill="{INK}"/>'
                     f'<polygon points="{_pts(_arrow_head(q1, q0, 19 * k))}" fill="{INK}"/>')
        if label:
            fs = 25 * k
            w = (0.66 * fs) * len(label) + 22 * k
            m = (q0 + q1) / 2 if kind == "dim" else q1 + np.array([16 * k, 0.0])
            bx = m[0] - w / 2 if kind == "dim" else m[0]
            g.append(f'<rect x="{bx:.1f}" y="{m[1] - 18 * k:.1f}" width="{w:.1f}" height="{36 * k:.1f}" '
                     f'rx="{8 * k:.1f}" fill="#fff" stroke="{INK}" stroke-width="{2 * k:.1f}"/>'
                     f'<text x="{bx + w / 2:.1f}" y="{m[1] + 8.8 * k:.1f}" text-anchor="middle" {font} '
                     f'font-size="{fs:.1f}" fill="{INK}">{html.escape(label)}</text>')
    if show_arrows:
        for x0, y0, x1, y1 in ov.get("arrows") or []:
            q0, q1 = np.array([x0 * W, y0 * H]), np.array([x1 * W, y1 * H])
            L = float(np.linalg.norm(q1 - q0))
            if L < 45 * k:                          # seen end-on: no useful direction in the picture
                continue
            tip = _arrow_head(q0, q1, 32 * k)
            body_end = q1 - (q1 - q0) / L * 26 * k
            g.append(f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{body_end[0]:.1f}" y2="{body_end[1]:.1f}" '
                     f'stroke="#fff" stroke-width="{16 * k:.1f}" stroke-linecap="round" opacity="0.85"/>'
                     f'<polygon points="{_pts(tip)}" fill="#fff" stroke="#fff" stroke-width="{7 * k:.1f}" '
                     f'stroke-linejoin="round" opacity="0.85"/>'
                     f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{body_end[0]:.1f}" y2="{body_end[1]:.1f}" '
                     f'stroke="{ARROW}" stroke-width="{8.5 * k:.1f}" stroke-linecap="round"/>'
                     f'<polygon points="{_pts(tip)}" fill="{ARROW}"/>')
    for i in range(len(keys)):
        ai, pi = a[i], p[i]
        d = pi - ai
        L = float(np.linalg.norm(d))
        e = pi - d / L * r if L > r else pi
        g.append(f'<line x1="{ai[0]:.1f}" y1="{ai[1]:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="#fff" '
                 f'stroke-width="{6.5 * k:.1f}" stroke-linecap="round" opacity="0.9"/>'
                 f'<line x1="{ai[0]:.1f}" y1="{ai[1]:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="{INK}" '
                 f'stroke-width="{2.4 * k:.1f}"/>'
                 f'<circle cx="{ai[0]:.1f}" cy="{ai[1]:.1f}" r="{5.5 * k:.1f}" fill="{INK}" stroke="#fff" '
                 f'stroke-width="{2.3 * k:.1f}"/>')
    order = [n for n, _ in key]
    for i in range(len(keys)):
        num = order.index(keys[i]) + 1
        g.append(f'<circle cx="{p[i][0]:.1f}" cy="{p[i][1]:.1f}" r="{r:.1f}" fill="#fff" stroke="{INK}" '
                 f'stroke-width="{3.2 * k:.1f}"/><text x="{p[i][0]:.1f}" y="{p[i][1] + 9 * k:.1f}" '
                 f'text-anchor="middle" {font} font-size="{25 * k:.1f}" fill="{INK}">{num}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'preserveAspectRatio="xMidYMid meet">{"".join(g)}</svg>')


# ---------------------------------------------------------------- figures drawn here
def _wrap(text: str, n: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def flow_svg(steps: list[Step]) -> str:
    """The process flow: one row of step boxes for each phase, the cure waits under the boxes."""
    rows = {}
    for s in steps:
        rows.setdefault(s.id[0], []).append(s)
    bw, bh, gx, x0, row_h, tag = 210, 100, 26, 204, 205, 180
    W = x0 + 6 * bw + 5 * gx + 8
    H = len(rows) * row_h + 10
    font = 'font-family="Inter, DejaVu Sans, sans-serif"'
    g = [f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" '
         f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker></defs>']
    prev_end = None
    for ri, (ph, ss) in enumerate(rows.items()):
        name, col = PHASES[ph]
        y = 34 + ri * row_h
        g.append(f'<rect x="0" y="{y}" width="{tag}" height="{bh}" rx="12" fill="{col}"/>'
                 f'<text x="18" y="{y + 38}" {font} font-size="36" font-weight="800" fill="#fff">{ph}</text>')
        for li, t in enumerate(_wrap(name, 13)[:2]):
            g.append(f'<text x="18" y="{y + 66 + li * 24}" {font} font-size="21" font-weight="600" fill="#fff">'
                     f'{html.escape(t)}</text>')
        for i, s in enumerate(ss):
            x = x0 + i * (bw + gx)
            g.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="#fff" stroke="{col}" '
                     f'stroke-width="3"/><text x="{x + 14}" y="{y + 32}" {font} font-size="26" font-weight="800" '
                     f'fill="{col}">{s.id}</text>')
            for li, t in enumerate(_wrap(s.title, 14)[:2]):
                g.append(f'<text x="{x + 14}" y="{y + 62 + li * 27}" {font} font-size="24" fill="{INK}">'
                         f'{html.escape(t)}</text>')
            if s.wait:
                g.append(f'<rect x="{x + 18}" y="{y + bh + 10}" width="{bw - 36}" height="32" rx="16" '
                         f'fill="#f1efe9" stroke="{RULE}"/><text x="{x + bw / 2}" y="{y + bh + 33}" '
                         f'text-anchor="middle" {font} font-size="20" font-weight="700" fill="{INK2}">'
                         f'Wait {html.escape(s.wait)}</text>')
            if i:
                g.append(f'<line x1="{x - gx + 2}" y1="{y + bh / 2}" x2="{x - 3}" y2="{y + bh / 2}" '
                         f'stroke="{INK2}" stroke-width="2.6" marker-end="url(#ah)"/>')
        if prev_end is not None:
            px, py = prev_end
            yy = y - 22
            g.append(f'<polyline points="{px},{py} {px},{yy} {x0 + bw / 2},{yy} {x0 + bw / 2},{y - 3}" '
                     f'fill="none" stroke="{INK2}" stroke-width="2.6" marker-end="url(#ah)"/>')
        last = x0 + (len(ss) - 1) * (bw + gx) + bw / 2
        prev_end = (last, y + bh + (44 if ss[-1].wait else 2))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'{"".join(g)}</svg>')


def infill_svg() -> str:
    """Section of the handle on its centre line: the solid top and the walls + gyroid below y = solid_from."""
    from shapely.geometry import MultiPolygon, box

    from .grip import handle_mesh, long_section
    sec = long_section(handle_mesh(), 0.0)                  # (y, z)
    yb = HANDLE.solid_from
    low = sec.intersection(box(-5, -60, yb, 60))
    high = sec.intersection(box(yb, -60, 400, 60))
    core = low.buffer(-HANDLE.walls)
    ring = low.difference(core)
    y_top = sec.bounds[2]
    s, pad = 4.0, 28.0                                       # px per mm

    def path(geom):
        polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
        d = []
        for pg in polys:
            if pg.is_empty:
                continue
            for ring_ in [pg.exterior, *pg.interiors]:
                xy = np.asarray(ring_.coords)
                d.append("M" + " L".join(f"{pad + 70 + z * s:.1f},{pad + (y_top - y) * s:.1f}" for y, z in xy) + "Z")
        return " ".join(d)
    W = int(2 * pad + 140 + 40 * s)
    H = int(2 * pad + y_top * s + 40)
    font = 'font-family="Inter, DejaVu Sans, sans-serif"'
    yl = pad + (y_top - yb) * s
    zx = pad + 70
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs><pattern id="gy" width="9" height="9" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="9" stroke="#8a8780" '
            f'stroke-width="2.2"/></pattern></defs>'
            f'<path d="{path(high)}" fill="#3b3a37" fill-rule="evenodd"/>'
            f'<path d="{path(ring)}" fill="#3b3a37" fill-rule="evenodd"/>'
            f'<path d="{path(core)}" fill="url(#gy)" fill-rule="evenodd"/>'
            f'<line x1="{zx - 62}" y1="{yl:.1f}" x2="{zx + 70}" y2="{yl:.1f}" stroke="{PHASES["D"][1]}" '
            f'stroke-width="2.5" stroke-dasharray="9 6"/>'
            f'<text x="{zx - 64}" y="{yl - 10:.1f}" {font} font-size="17" font-weight="700" '
            f'fill="{PHASES["D"][1]}">y = {yb:g}</text>'
            f'<line x1="{zx - 70}" y1="{pad + y_top * s:.1f}" x2="{zx + 70}" y2="{pad + y_top * s:.1f}" '
            f'stroke="{INK}" stroke-width="3"/>'
            f'<text x="{zx}" y="{pad + y_top * s + 30:.1f}" text-anchor="middle" {font} font-size="17" '
            f'fill="{INK2}">bed</text>'
            f'<text x="{zx}" y="{pad - 8:.1f}" text-anchor="middle" {font} font-size="17" fill="{INK2}">'
            f'y = {y_top:.0f}</text></svg>')


# ---------------------------------------------------------------- HTML
CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html { font-family: Inter, 'DejaVu Sans', sans-serif; color: #0b0b0b; font-size: 9pt; line-height: 1.36;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; background: #fff; }
.page { width: 210mm; height: 297mm; padding: 10mm 13mm 8mm; position: relative; overflow: hidden;
        break-after: page; display: flex; flex-direction: column; }
.page:last-child { break-after: auto; }
.run { display: flex; justify-content: space-between; font-size: 6.8pt; letter-spacing: .7pt;
       text-transform: uppercase; color: #6b6a66; border-bottom: .6pt solid #d9d7d0; padding-bottom: 1.4mm;
       margin-bottom: 3mm; }
.foot { margin-top: auto; display: flex; justify-content: space-between; font-size: 6.8pt; color: #6b6a66;
        border-top: .6pt solid #d9d7d0; padding-top: 1.4mm; }
.title { display: flex; align-items: center; gap: 3.2mm; margin-bottom: 1.6mm; }
.badge { min-width: 13.5mm; height: 11.5mm; border-radius: 2mm; color: #fff; font-weight: 800; font-size: 15pt;
         display: flex; align-items: center; justify-content: center; }
.title h1 { font-size: 17pt; margin: .4mm 0 0; line-height: 1.05; letter-spacing: -.25pt; }
.phase { font-size: 7pt; letter-spacing: 1.2pt; text-transform: uppercase; font-weight: 700; }
.wait { margin-left: auto; font-size: 8pt; font-weight: 700; padding: 1.2mm 3mm; border-radius: 10mm;
        background: #f1efe9; white-space: nowrap; color: #3d3c39; }
.intro { color: #3d3c39; margin: 0 0 2.6mm; font-size: 9.3pt; }
.fig { position: relative; width: 100%; aspect-ratio: 16 / 10; border-radius: 1.6mm; overflow: hidden;
       background: #9a9a9a; flex: none; }
.fig > img, .fig > svg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; display: block; }
.inset { position: absolute; left: 2.5%; top: 5%; height: 90%; background: rgba(255,255,255,.9);
         border-radius: 1.4mm; padding: 1.6mm 2mm; display: flex; flex-direction: column; align-items: center; }
.inset svg { height: 100%; width: auto; flex: 1 1 auto; min-height: 0; }
.inset div { font-size: 7.4pt; font-weight: 700; color: #3d3c39; text-align: center; line-height: 1.2;
             margin-bottom: .8mm; }
.cols { display: grid; grid-template-columns: 1fr 62mm; gap: 6mm; margin-top: 3.4mm; }
h2 { font-size: 7.4pt; letter-spacing: 1.1pt; text-transform: uppercase; margin: 0 0 1.4mm; color: #3d3c39; }
ol.do { margin: 0 0 2mm; padding-left: 5mm; font-size: 9.1pt; }
ol.do li { margin-bottom: 1.1mm; padding-left: .8mm; }
ol.do li::marker { font-weight: 700; }
.box { border-radius: 1.2mm; padding: 1.5mm 2.4mm 1.7mm; margin: 0 0 2mm; font-size: 8.4pt;
       break-inside: avoid; }
.box b.k { display: inline-block; font-size: 6.6pt; letter-spacing: 1pt; color: #fff; padding: .25mm 1.5mm;
           border-radius: .8mm; margin-right: 1.5mm; vertical-align: .2mm; }
.warning { background: #fbeeed; border-left: 1.1mm solid #c5372c; } .warning b.k { background: #c5372c; }
.caution { background: #fbf3e2; border-left: 1.1mm solid #ad7414; } .caution b.k { background: #ad7414; }
.note { background: #edf1f5; border-left: 1.1mm solid #50657d; } .note b.k { background: #50657d; }
.side { font-size: 8.2pt; }
.side section { margin-bottom: 2.6mm; }
ol.key { list-style: none; margin: 0; padding: 0; }
ol.key li { display: flex; gap: 1.8mm; margin-bottom: .7mm; align-items: flex-start; }
ol.key .n { flex: none; width: 4.4mm; height: 4.4mm; border: .45mm solid #0b0b0b; border-radius: 50%;
            display: inline-flex; align-items: center; justify-content: center; font-weight: 700;
            font-size: 6.6pt; margin-top: -.1mm; }
ul.need, ul.check { margin: 0; padding: 0; list-style: none; }
ul.need li { padding-left: 3.2mm; position: relative; margin-bottom: .6mm; }
ul.need li::before { content: "–"; position: absolute; left: 0; color: #7a7873; }
ul.check li { padding-left: 4.8mm; position: relative; margin-bottom: .8mm; }
ul.check li::before { content: ""; position: absolute; left: 0; top: .5mm; width: 2.7mm; height: 2.7mm;
                      border: .35mm solid #0b0b0b; border-radius: .5mm; }
table { border-collapse: collapse; width: 100%; font-size: 8.2pt; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: .9mm 1.6mm; border-bottom: .5pt solid #d9d7d0; vertical-align: top; }
th { font-weight: 700; color: #52514e; border-bottom: .9pt solid #52514e; }
td.n, th.n { text-align: right; white-space: nowrap; }
td.fill { min-width: 24mm; }
.tt { font-size: 7.4pt; letter-spacing: 1.1pt; text-transform: uppercase; font-weight: 700; color: #3d3c39;
      margin: 2.4mm 0 1mm; }
code, .mono { font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 92%; }
/* cover */
.cover { padding: 14mm 15mm 10mm; }
.cover .kick { font-size: 8pt; letter-spacing: 2pt; text-transform: uppercase; color: #6b6a66; font-weight: 700; }
.cover h1 { font-size: 30pt; line-height: 1.02; letter-spacing: -.8pt; margin: 3mm 0 2.5mm; }
.cover .subtitle { font-size: 12pt; color: #3d3c39; margin: 0 0 6mm; }
.cover .hero { width: 100%; height: 100mm; flex: none; border-radius: 2mm; overflow: hidden; }
.cover .hero img { width: 100%; height: 100%; object-fit: cover; object-position: 50% 45%; display: block; }
.cover .meta { display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; margin-top: 5mm; }
.toc { font-size: 8.8pt; }
.toc .row { display: flex; justify-content: space-between; padding: .9mm 0; border-bottom: .5pt dotted #c9c6bd; }
.toc .row.ph { font-weight: 700; margin-top: 1.4mm; border-bottom: none; padding-bottom: .2mm; }
.toc .row.ph b { display: inline-block; width: 4.2mm; }
.toc .sub { font-size: 7.6pt; color: #6b6a66; padding: 0 0 1mm 4.2mm; border-bottom: .5pt dotted #c9c6bd; }
table.kv { font-size: 8pt; }
table.kv th { width: 23mm; color: #52514e; font-weight: 600; border-bottom: .5pt solid #d9d7d0; }
.lead { font-size: 9.6pt; color: #3d3c39; margin: 0 0 3mm; }
h3 { font-size: 11pt; margin: 4.2mm 0 1.8mm; }
.pagehead { font-size: 19pt; letter-spacing: -.3pt; margin: 0 0 2mm; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }
ul.plain { margin: 0 0 2mm; padding-left: 4.4mm; } ul.plain li { margin-bottom: .8mm; }
.flow svg { width: 100%; height: auto; display: block; }
"""


CODE = re.compile(r"(output/[\w/<>.*-]+|python tools/[\w.]+|--grip|prong_clear|HandleSpec|paddle/geometry\.py|"
                  r"PB-[A-Z]{2}-\d{3}_profile\.dxf|\*_\w+\.stl)")


def _e(t: str) -> str:
    """Escape, with file names and code in monospace."""
    parts = CODE.split(t)                    # odd items are the matches
    return "".join(f'<span class="mono">{html.escape(x)}</span>' if i % 2 else html.escape(x)
                   for i, x in enumerate(parts))


def _box(kind: str, text: str) -> str:
    return f'<div class="box {kind.lower()}"><b class="k">{kind}</b>{_e(text)}</div>'


def _table(rows, num_cols=(), fill_last=False) -> str:
    head = "".join(f'<th{" class=n" if i in num_cols else ""}>{_e(c)}</th>' for i, c in enumerate(rows[0]))
    body = []
    for r in rows[1:]:
        cells = []
        for i, c in enumerate(r):
            cls = "n" if i in num_cols else ("fill" if fill_last and i == len(r) - 1 else "")
            cells.append(f'<td{f" class={cls}" if cls else ""}>{_e(c)}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def _kv(rows) -> str:
    body = "".join(f'<tr><th scope="row">{_e(k)}</th><td>{_e(v)}</td></tr>' for k, v in rows)
    return f'<table class="kv"><tbody>{body}</tbody></table>'


def _run(page: int, total: int) -> tuple[str, str]:
    top = (f'<div class="run"><span>{DOC_NO} · {TITLE}</span><span>REV {ISSUE["rev"]} · {ISSUE["date"]} · '
           f'{ISSUE["status"]}</span></div>')
    foot = (f'<div class="foot"><span>Elongated {ELONGATED.drawing_no} · Hybrid {HYBRID.drawing_no}</span>'
            f'<span>Page {page} of {total}</span></div>')
    return top, foot


def _fig(img: str, ov: dict, key, dims=None, extra: str = "") -> str:
    return f'<div class="fig"><img src="{img}" alt="">{overlay_svg(ov, key, dims)}{extra}</div>'


def step_page(s: Step, ov: dict, page: int, total: int, inset: str = "") -> str:
    name, col = PHASES[s.id[0]]
    top, foot = _run(page, total)
    before = "".join(_box(k, t) for k, t in s.safety if k != "NOTE")
    notes = "".join(_box(k, t) for k, t in s.safety if k == "NOTE")
    do = "".join(f"<li>{_e(t)}</li>" for t in s.do)
    table = ""
    if s.table:
        table = (f'<div class="tt">{_e(s.table_title)}</div>'
                 + _table(s.table, num_cols=tuple(range(1, len(s.table[0]))) if s.id != "E5" else (),
                          fill_last=s.id == "E5"))
    key = "".join(f'<li><span class="n">{i}</span><span>{_e(t)}</span></li>' for i, (_, t) in enumerate(s.key, 1))
    need = "".join(f"<li>{_e(t)}</li>" for t in s.need)
    check = "".join(f"<li>{_e(t)}</li>" for t in s.check)
    side = (f'<section><h2>Key</h2><ol class="key">{key}</ol></section>'
            f'<section><h2>You need</h2><ul class="need">{need}</ul></section>'
            + (f'<section><h2>Check</h2><ul class="check">{check}</ul></section>' if s.check else ""))
    wait = f'<div class="wait">Wait {_e(s.wait)}: {_e(s.wait_for)}</div>' if s.wait else ""
    full = s.id == "E5"
    main = f"{before}<h2>Procedure</h2><ol class=\"do\">{do}</ol>{'' if full else table}{notes}"
    return (f'<div class="page step">{top}<div class="title"><div class="badge" style="background:{col}">{s.id}'
            f'</div><div><div class="phase" style="color:{col}">Phase {s.id[0]} · {_e(name)}</div>'
            f'<h1>{_e(s.title)}</h1></div>{wait}</div><p class="intro">{_e(s.intro)}</p>'
            f'{_fig(f"steps/{s.shot}.jpg", ov, s.key, s.dims, inset)}'
            f'<div class="cols"><div class="main">{main}</div><div class="side">{side}</div></div>'
            f'{table if full else ""}{foot}</div>')


def cover_page(steps: list[Step], pages: dict, total: int, mass: dict) -> str:
    toc = [("Before you start", pages["safety"]), ("Parts list", pages["parts"]),
           ("Tools and materials", pages["tools"]), ("Process flow", pages["flow"])]
    rows = "".join(f'<div class="row"><span>{_e(t)}</span><span>{p}</span></div>' for t, p in toc)
    for ph, (name, col) in PHASES.items():
        ss = [s for s in steps if s.id[0] == ph]
        rows += (f'<div class="row ph"><span><b style="color:{col}">{ph}</b> {_e(name)}</span>'
                 f'<span>{pages[ss[0].id]}</span></div><div class="sub">'
                 + " · ".join(f"{s.id} {_e(s.title)}" for s in ss) + "</div>")
    el, hy = mass.get("elongated", {}), mass.get("hybrid", {})
    meta = _kv([("Document", f"{DOC_NO}"), ("Revision", f"{ISSUE['rev']}, {ISSUE['date']}"),
                ("Status", ISSUE["status"]),
                ("Applies to", f"Elongated {ELONGATED.drawing_no}, Hybrid {HYBRID.drawing_no}"),
                ("Blade", "16 mm: 3 mm carbon skin, 10 mm forged carbon rib support, 3 mm carbon skin"),
                ("Handle", "3-D printed PETG, bonded and bolted (2 × M4) to the throat"),
                ("Mass", f"Elongated {el.get('mass_g', 821.1):.0f} g, Hybrid {hy.get('mass_g', 780.9):.0f} g"),
                ("Related drawings", "PB-MO-006, PB-MO-003, PB-MO-004, PB-MO-005, PB-GR-002")])
    return (f'<div class="page cover"><div class="kick">{DOC_NO} · Revision {ISSUE["rev"]}</div>'
            f'<h1>{TITLE}</h1><p class="subtitle">Carbon fibre pickleball paddles: Elongated {ELONGATED.drawing_no} and '
            f'Hybrid {HYBRID.drawing_no}</p><div class="hero"><img src="img/hero.jpg" alt=""></div>'
            f'<div class="meta"><div><h3>Document</h3>{meta}<p class="lead" style="margin-top:3mm">This procedure '
            f'gives the steps to make the moulds, the rib support, the blade and the handle. It also gives the '
            f'steps to assemble and examine the paddle.</p></div><div class="toc"><h3>Contents</h3>{rows}</div></div>'
            f'<div class="foot"><span>Elongated {ELONGATED.drawing_no} · Hybrid {HYBRID.drawing_no}</span>'
            f'<span>Page 1 of {total}</span></div></div>')


def safety_page(page: int, total: int) -> str:
    top, foot = _run(page, total)
    docs = _table([("Document or file", "Contents")] + DOCS)
    defs = (_box("WARNING", "A WARNING tells you about a risk of injury.")
            + _box("CAUTION", "A CAUTION tells you about a risk of damage to the equipment or the part.")
            + _box("NOTE", "A NOTE gives information that helps you to do the procedure."))
    return (f'<div class="page">{top}<h1 class="pagehead">Before you start</h1>'
            f'<div class="two"><div><h3>How to use this procedure</h3><ul class="plain">'
            + "".join(f"<li>{_e(t)}</li>" for t in HOW_TO) + f'</ul>{defs}</div><div><h3>Work area</h3>'
            f'<ul class="plain">' + "".join(f"<li>{_e(t)}</li>" for t in WORK_AREA)
            + '</ul><h3>Personal protective equipment</h3><ul class="plain">'
            + "".join(f"<li>{_e(t)}</li>" for t in PPE) + '</ul></div></div><h3>Safety</h3>'
            + "".join(_box(k, t) for k, t in SAFETY) + f'<h3>Related documents and files</h3>{docs}{foot}</div>')


def parts_page(ov: dict, mass: dict, page: int, total: int) -> str:
    top, foot = _run(page, total)
    el, hy = mass.get("elongated", {}).get("parts", {}), mass.get("hybrid", {}).get("parts", {})

    def g(d, k):
        return f"{d[k]['mass_g']:.1f} g" if k in d else "–"
    rows = [("Item", "Part", "Material", "Qty", "Elongated", "Hybrid", "Made in"),
            ("1", "Top skin", "Woven carbon/epoxy, 3 mm", "1", g(el, "face_sheet_top"), g(hy, "face_sheet_top"), "C1"),
            ("2", "Rib support", "Forged carbon/epoxy, 10 mm", "1", g(el, "rib_core"), g(hy, "rib_core"), "B1 to B6"),
            ("3", "Bottom skin", "Woven carbon/epoxy, 3 mm", "1", g(el, "face_sheet_bottom"),
             g(hy, "face_sheet_bottom"), "C1"),
            ("4", "Printed handle", "PETG", "1", g(el, "handle"), g(hy, "handle"), "D2"),
            ("5", "Cap screw, DIN 912 M4 × 25", "Steel", "2", g(el, "screw_M4x25_DIN912"),
             g(hy, "screw_M4x25_DIN912"), "Bought"),
            ("6", "Hex nut, DIN 934 M4", "Steel", "2", g(el, "nut_M4_DIN934"), g(hy, "nut_M4_DIN934"), "Bought")]
    me, mh = mass.get("elongated", {}), mass.get("hybrid", {})
    rows.append(("", "Paddle", "", "", f"{me.get('mass_g', 0):.1f} g", f"{mh.get('mass_g', 0):.1f} g", ""))
    data = _table([("", "Elongated", "Hybrid"),
                   ("Length × width × thickness", f"{ELONGATED.length:g} × {ELONGATED.width:g} × 16 mm",
                    f"{HYBRID.length:g} × {HYBRID.width:g} × 16 mm"),
                   ("Mass", f"{me.get('mass_g', 0):.0f} g", f"{mh.get('mass_g', 0):.0f} g"),
                   ("Balance point from the butt", f"{me.get('balance_mm', 0):.0f} mm",
                    f"{mh.get('balance_mm', 0):.0f} mm")], num_cols=(1, 2))
    return (f'<div class="page">{top}<h1 class="pagehead">Parts list</h1><p class="lead">One paddle has 6 different parts. '
            f'The skins and the rib support make the blade. The printed handle is bonded and bolted to the throat '
            f'of the blade.</p>{_fig("steps/parts.jpg", ov, _parts_key())}'
            f'<div style="margin-top:4mm">{_table(rows, num_cols=(3, 4, 5))}</div>'
            f'<div class="two" style="margin-top:2mm"><div>{data}</div><div>'
            + _box("NOTE", "The masses do not include the epoxy bond lines (approximately 10 g) and the adhesive "
                           "(approximately 2 g).")
            + _box("NOTE", f"A usual pickleball paddle is 210 to 240 g. These paddles are {_times(me, mh)} "
                           "that mass. Refer to the Weight section of the README.")
            + f'</div></div>{foot}</div>')


def _times(me: dict, mh: dict) -> str:
    """How many times a usual paddle (210 to 240 g) these paddles weigh, as 'x to y times'."""
    ms = [m.get("mass_g", 0) for m in (me, mh) if m.get("mass_g")]
    if not ms:
        return "more than 3 times"
    return f"{min(ms) / 240:.1f} to {max(ms) / 210:.1f} times"


def tools_page(mass: dict, page: int, total: int) -> str:
    top, foot = _run(page, total)
    return (f'<div class="page">{top}<h1 class="pagehead">Tools and materials</h1>'
            f'<h3>Tools and equipment</h3>{_table([("Tool", "Use", "Steps")] + TOOLS)}'
            f'<h3>Materials and consumables</h3>{_table([("Material", "Quantity", "Steps")] + _consumables(mass))}'
            + _box("NOTE", "The fibre, epoxy and PETG quantities are for one paddle. The PLA quantity is for the 2 "
                           "moulds. Add 10 % for waste.") + f'{foot}</div>')


def flow_page(steps: list[Step], page: int, total: int) -> str:
    top, foot = _run(page, total)
    waits = _table([("Step", "Wait for", "Time")]
                   + [(f"{s.id} {s.title}", s.wait_for.capitalize(), s.wait) for s in steps if s.wait])
    return (f'<div class="page">{top}<h1 class="pagehead">Process flow</h1><p class="lead">Do the phases in this '
            f'sequence. Each step starts when the step before it is complete.</p>'
            f'<div class="flow">{flow_svg(steps)}</div><div class="two" style="margin-top:5mm"><div>'
            f'<h3>Waits</h3>{waits}</div><div><h3>Notes</h3>'
            + _box("NOTE", "You can cut the skins (C1) at any time before C2. C1 does not need the rib support.")
            + _box("NOTE", "The minimum time from A3 to the end of E4 is 4 days of cure. The print time of the "
                           "moulds, the trial parts and the handle adds to the 4 days.")
            + _box("NOTE", "Each paddle has its own mould. If you have 2 sets of platens, bars and clamps, you "
                           "can mould the 2 rib supports at the same time.")
            + f'</div></div>{foot}</div>')


def build_html(mass: dict, src: Path = STEPS) -> tuple[str, list[Step], dict]:
    steps = _steps(mass)
    pages = {"safety": 2, "parts": 3, "tools": 4, "flow": 5}
    for i, s in enumerate(steps):
        pages[s.id] = 6 + i
    total = 5 + len(steps)
    ovs = {s.shot: json.loads((src / f"{s.shot}.json").read_text()) for s in steps}
    parts_ov = json.loads((src / "parts.json").read_text())
    inset = (f'<div class="inset"><div>Infill<br>zones</div>{infill_svg()}</div>')
    body = [cover_page(steps, pages, total, mass), safety_page(2, total), parts_page(parts_ov, mass, 3, total),
            tools_page(mass, 4, total), flow_page(steps, 5, total)]
    body += [step_page(s, ovs[s.shot], pages[s.id], total, inset if s.id == "D2" else "") for s in steps]
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{DOC_NO} {TITLE}</title>'
           f'<style>{CSS}</style></head><body>{"".join(body)}</body></html>')
    return doc, steps, ovs


# ---------------------------------------------------------------- Markdown copy
def _md_e(t: str) -> str:
    return CODE.sub(r"`\1`", t)


def _md_table(rows) -> str:
    out = ["| " + " | ".join(_md_e(c) or " " for c in rows[0]) + " |", "|" + "---|" * len(rows[0])]
    out += ["| " + " | ".join(_md_e(c) or " " for c in r) + " |" for r in rows[1:]]
    return "\n".join(out)


def build_markdown(steps: list[Step], mass: dict) -> str:
    me, mh = mass.get("elongated", {}), mass.get("hybrid", {})
    L = [f"# {DOC_NO} – {TITLE}", "",
         f"Carbon fibre pickleball paddles: Elongated {ELONGATED.drawing_no} and Hybrid {HYBRID.drawing_no}. "
         f"Revision {ISSUE['rev']}, {ISSUE['date']}, {ISSUE['status'].lower()}.", "",
         f"The PDF of this procedure is [`{STEM}.pdf`]({STEM}.pdf). This page has the same text and pictures.", "",
         "![Both paddles](img/hero.jpg)", "", "## Contents", ""]
    L += ["- [Before you start](#before-you-start)", "- [Parts list](#parts-list)",
          "- [Tools and materials](#tools-and-materials)", "- [Process flow](#process-flow)"]
    for ph, (name, _) in PHASES.items():
        L.append(f"- Phase {ph}, {name}: " + ", ".join(
            f"[{s.id} {s.title}](#{(s.id + '-' + s.title).lower().replace(' ', '-')})" for s in steps if s.id[0] == ph))
    L += ["", "## Before you start", "", "### How to use this procedure", ""] + [f"- {t}" for t in HOW_TO]
    L += ["", "> **WARNING** tells you about a risk of injury. **CAUTION** tells you about a risk of damage to the "
              "equipment or the part. **NOTE** gives information that helps you to do the procedure.", "",
          "### Work area", ""] + [f"- {t}" for t in WORK_AREA]
    L += ["", "### Personal protective equipment", ""] + [f"- {t}" for t in PPE]
    L += ["", "### Safety", ""] + [f"> **{k}:** {t}\n" for k, t in SAFETY]
    L += ["### Related documents and files", "", _md_table([("Document or file", "Contents")] + DOCS), ""]
    el, hy = me.get("parts", {}), mh.get("parts", {})

    def g(d, k):
        return f"{d[k]['mass_g']:.1f} g" if k in d else "–"
    L += ["## Parts list", "", "![Parts](annotated/parts.jpg)", "",
          _md_table([("Item", "Part", "Material", "Qty", "Elongated", "Hybrid", "Made in"),
                     ("1", "Top skin", "Woven carbon/epoxy, 3 mm", "1", g(el, "face_sheet_top"),
                      g(hy, "face_sheet_top"), "C1"),
                     ("2", "Rib support", "Forged carbon/epoxy, 10 mm", "1", g(el, "rib_core"), g(hy, "rib_core"),
                      "B1 to B6"),
                     ("3", "Bottom skin", "Woven carbon/epoxy, 3 mm", "1", g(el, "face_sheet_bottom"),
                      g(hy, "face_sheet_bottom"), "C1"),
                     ("4", "Printed handle", "PETG", "1", g(el, "handle"), g(hy, "handle"), "D2"),
                     ("5", "Cap screw, DIN 912 M4 × 25", "Steel", "2", g(el, "screw_M4x25_DIN912"),
                      g(hy, "screw_M4x25_DIN912"), "Bought"),
                     ("6", "Hex nut, DIN 934 M4", "Steel", "2", g(el, "nut_M4_DIN934"), g(hy, "nut_M4_DIN934"),
                      "Bought"),
                     ("", "**Paddle**", "", "", f"**{me.get('mass_g', 0):.1f} g**", f"**{mh.get('mass_g', 0):.1f} g**",
                      "")]), "",
          f"Balance point from the butt: Elongated {me.get('balance_mm', 0):.0f} mm, Hybrid "
          f"{mh.get('balance_mm', 0):.0f} mm.", "",
          "> **NOTE:** The masses do not include the epoxy bond lines (approximately 10 g) and the adhesive "
          "(approximately 2 g).", "",
          "## Tools and materials", "", "### Tools and equipment", "", _md_table([("Tool", "Use", "Steps")] + TOOLS),
          "", "### Materials and consumables", "", _md_table([("Material", "Quantity", "Steps")] + _consumables(mass)),
          "", "> **NOTE:** The fibre, epoxy and PETG quantities are for one paddle. The PLA quantity is for the 2 "
          "moulds. Add 10 % for waste.", "",
          "## Process flow", "", "![Process flow](img/process_flow.svg)", "",
          "> **NOTE:** You can cut the skins (C1) at any time before C2. The minimum time from A3 to the end of E4 is "
          "4 days of cure, plus the print time.", ""]
    for s in steps:
        name, _ = PHASES[s.id[0]]
        L += [f"## {s.id} {s.title}", "", f"*Phase {s.id[0]}, {name}.*" + (f" **Wait {s.wait}: {s.wait_for}.**" if s.wait else ""),
              "", _md_e(s.intro), "", f"![{s.id} {s.title}](annotated/{s.shot}.jpg)", ""]
        if s.id == "D2":
            L += ["![Infill zones of the handle](img/handle_infill.svg)", ""]
        L += ["**Key**", ""] + [f"{i}. {_md_e(t)}" for i, (_, t) in enumerate(s.key, 1)]
        L += ["", "**You need**", ""] + [f"- {_md_e(t)}" for t in s.need] + [""]
        L += [f"> **{k}:** {_md_e(t)}\n" for k, t in s.safety if k != "NOTE"]
        L += ["**Procedure**", ""] + [f"{i}. {_md_e(t)}" for i, t in enumerate(s.do, 1)] + [""]
        if s.table:
            L += [f"**{s.table_title}**", "", _md_table(s.table), ""]
        if s.check:
            L += ["**Check**", ""] + [f"- [ ] {_md_e(t)}" for t in s.check] + [""]
        L += [f"> **{k}:** {_md_e(t)}\n" for k, t in s.safety if k == "NOTE"]
    return "\n".join(L).rstrip() + "\n"


# ---------------------------------------------------------------- build
def _data_uri(p: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()


def build(out: Path = OUT, pages_dpi: int = 110, log=print) -> Path:
    """Write the HTML, the PDF, page previews, annotated pictures and the Markdown copy of PB-MA-001
    (the step pictures and their overlays are read from out/steps)."""
    from PIL import Image

    from .export import Chromium
    mass_p = ROOT / "analysis" / "mass_properties.json"
    mass = json.loads(mass_p.read_text()) if mass_p.exists() else {}
    img = out / "img"
    img.mkdir(parents=True, exist_ok=True)
    hero = ROOT / "output" / "render" / "paddles_3d_hero.png"
    Image.open(hero).convert("RGB").save(img / "hero.jpg", quality=88, optimize=True)
    src = out / "steps"
    doc, steps, ovs = build_html(mass, src)
    problems = lint(steps)
    for p in problems:
        log(f"STE: {p}")
    (img / "process_flow.svg").write_text(flow_svg(steps), encoding="utf-8")
    (img / "handle_infill.svg").write_text(infill_svg(), encoding="utf-8")
    html_path = out / f"{STEM}.html"
    html_path.write_text(doc, encoding="utf-8")
    pdf = out / f"{STEM}.pdf"
    ann = out / "annotated"
    ann.mkdir(exist_ok=True)
    with Chromium() as c:
        c.html_pdf(html_path, pdf)
        over = c.html_overflow(html_path)
        for n in over:
            log(f"LAYOUT: page {n} is too full: its content runs past the footer")
        jobs = [(s.shot, s.key, s.dims) for s in steps] + [("parts", _parts_key(), {})]
        for shot, key, dims in jobs:
            ov = ovs.get(shot) or json.loads((src / f"{shot}.json").read_text())
            W, H = ov["size"]
            svg = overlay_svg(ov, key, dims, embed=_data_uri(src / f"{shot}.jpg"))
            c.html_shot(f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0}}'
                        f'svg{{display:block}}</style></head><body>{svg}</body></html>', W, H, ann / f"{shot}.jpg")
    pages = out / "pages"
    pages.mkdir(exist_ok=True)
    for old in pages.glob("page-*.jpg"):
        old.unlink()
    subprocess.run(["pdftoppm", "-r", str(pages_dpi), "-jpeg", "-jpegopt", "quality=86", str(pdf),
                    str(pages / "page")], check=True)
    (out / f"{STEM}.md").write_text(build_markdown(steps, mass), encoding="utf-8")
    log(f"{DOC_NO}: {pdf} ({len(steps) + 5} pages), {len(problems)} STE findings, {len(over)} pages too full")
    return pdf
