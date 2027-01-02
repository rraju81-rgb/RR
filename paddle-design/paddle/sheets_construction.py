"""Construction drawings: the moulded rib support (core) of each paddle and the shared printed handle (REV N).

  core_sheet(o)  - PB-xx-001 sheet 3: rib support (the 26 cm blade) plan view 1:2, section C-C across the ribs,
                   section D-D along a land through the flute run-out 2:1, notes.
  grip_sheet()   - PB-GR-002: the printed handle on the blade's throat 1:1, sections E-E across the handle, G-G across
                   the socket and F-F along it through the M4 bolts 2:1, slot fit-test coupon, bill of materials, notes.
"""
from __future__ import annotations

import math

import numpy as np
from shapely.geometry import LineString, Polygon, box

from . import wave
from .geometry import CONSTRUCTION as C
from .geometry import HANDLE, Outline, PaddleSpec
from .sheets import (GREY, SHEETS, cell, core_inner, fill, grip_front, hatches, notes_block, polygon_path,
                     title_block)
from .svgkit import Doc, View, f, fmt, frame_iso


def _segments(geom):
    """Line segments (lists of points) of a shapely intersection result."""
    if geom.is_empty:
        return []
    if geom.geom_type == "LineString":
        return [list(geom.coords)]
    if geom.geom_type in ("MultiLineString", "GeometryCollection"):
        return [list(g.coords) for g in geom.geoms if g.geom_type == "LineString"]
    return []


def break_line(d: Doc, p: tuple, q: tuple, amp: float = 1.6) -> None:
    """Freehand-style break line (ISO 128 type 01.1 zig-zag) from p to q."""
    n = 4
    pts = []
    for i in range(2 * n + 1):
        t = i / (2 * n)
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if 0 < i < 2 * n:
            dx, dy = q[0] - p[0], q[1] - p[1]
            L = math.hypot(dx, dy)
            s = amp if i % 2 else -amp
            x, y = x - dy / L * s, y + dx / L * s
        pts.append((x, y))
    d.poly(pts, "thin")


def phantom_rect(d: Doc, p: tuple, q: tuple) -> None:
    d.poly([p, (q[0], p[1]), q, (p[0], q[1])], "phan", closed=True)


def view_label(d: Doc, x: float, y: float, title: str, sub: str = "") -> None:
    d.text((x, y), title, 3.5, weight="bold")
    if sub:
        d.text((x, y + 4.3), sub, 2.6)


# --------------------------------------------------------------------------- sheet 3: rib core
def core_notes(o: Outline, mass: dict | None) -> list[str]:
    sp = o.spec
    m = f"MASS {mass['parts']['rib_core']['mass_g']:.0f} g. " if mass else ""
    a_in = wave.inner_half(sp)
    if wave.frame_in():
        rib = (f"{wave.layout_note(sp)} (WEB CENTRE LINES\nAT THE MID-PLANE, C–C), SYMMETRIC ABOUT THE "
               f"CENTRE LINE; WEBS {fmt(C.rib_t)} ({C.rib_draft:g}° DRAFT); LANDS {wave.land_width():.2f}, MIDDLE "
               f"{wave.middle_land_width(a_in):.2f} AT THE FACES")
    else:
        rib = (f"{wave.rib_name()} λ{fmt(C.rib_pitch)}, {len(wave.crests(C.frame_w - sp.width / 2, sp.width / 2 - C.frame_w))} "
               f"WAVES SYMMETRIC ABOUT THE CENTRE LINE, " +
               (f"WEBS {fmt(C.rib_t)} ({C.rib_draft:g}° DRAFT)" if wave.is_square() else
                f"WALL {fmt(C.rib_t)}, AMPLITUDE {fmt(C.rib_amp)}") + f"; LANDS {wave.land_width():.2f} BOTH FACES")
    return [
        "MATERIAL: CARBON FIBRE / EPOXY, MOULDED IN ONE PIECE IN THE PRINTED MOULD PB-MO-006 OR THE MACHINED STACK "
        "MOULD PB-MO-003\n(CHOPPED FIBRE 10–25 LONG, ≈ 40 % BY VOLUME, ρ ≈ 1.5 g/cm³). THE PRINTED STL (NOTE 8) IS A "
        "TRIAL PIECE / PRINTED ALTERNATIVE.",
        f"THICKNESS {fmt(C.core_t)}, SET BY THE MOULD: THE TOP PLATE SEATS FLAT ON THE CAVITY PLATE. BOTH FACES ARE "
        f"BOND SURFACES.",
        rib +
        (f";\nBENDS CHAMFERED {fmt(C.rib_chamfer)} × 45° INSIDE AND OUT (THE MOULD TEETH'S TIP / ROOT CHAMFERS); "
         f"BOTTOM PERIMETER EDGE {fmt(C.edge_chamfer)} × 45°." if wave.is_square() and C.rib_chamfer > 0 else "."),
        f"FRAME {fmt(C.frame_w)}, CLOSED. SOLID TO y = {fmt(C.solid_to)}; EACH FLUTE ENDS IN A 45° RAMP, "
        f"{fmt(C.runout_len)} LONG, LONGEST AT\nITS OPEN FACE (D–D), SO THE MOULD TEETH PULL STRAIGHT OUT.",
        f"THE PRINTED HANDLE'S PRONGS GRIP THE SOLID THROAT UP TO y = {fmt(HANDLE.top)}; DRILL 2 × Ø{fmt(HANDLE.bolt_hole)} "
        f"THROUGH (y = {' AND '.join(fmt(y) for y in HANDLE.bolt_y)},\nCENTRE LINE) THROUGH THE HANDLE'S PRINTED HOLES "
        "AFTER THE SKINS ARE ON – SEE PB-GR-002.",
        "BONDING THE SKINS: ABRADE (P120) AND DEGREASE BOTH FACES, EPOXY, PRESS FLAT BETWEEN PLATENS OR IN A "
        "VACUUM BAG.",
        f"PRINT FILE output/rib_support/{sp.key}_rib_support.stl (TRIAL PIECE: CHECKS THE MOULD CLOSES): FLAT, BED ≥ "
        f"{fmt(sp.length - sp.body_from + 6)} × {fmt(sp.width + 6)}.",
        f"{m}y FROM THE HANDLE BUTT FACE (y = 0); THE RIB SUPPORT STARTS AT THE SPLIT LINE y = {fmt(sp.body_from)}.",
    ]


def core_sheet(o: Outline, mass: dict | None = None) -> Doc:
    sp = o.spec
    d = Doc(420, 297, f"{sp.drawing_no} {sp.name} paddle - rib core")
    H = hatches(d)
    frame_iso(d)
    a, L, hc = sp.width / 2, sp.length, C.core_t / 2
    y_open = C.solid_to                          # the flutes open at the face sheets from here
    inner = core_inner(o)
    a_in = wave.inner_half(sp)

    # ---- plan view (top face of the core), 1:2
    S = 0.5
    cx, tip_y = 117.0, 40.0
    butt_y = tip_y + L * S
    pv = View(d, (cx, butt_y), S)
    P = pv.P
    d.path(pv.outline_path(o), "vis")
    clip = box(-400, y_open, 400, 1000)
    for seg in _segments(inner.exterior.intersection(clip)):
        d.poly([P(q) for q in seg], "vis")
    lands = wave.land_intervals(a + C.rib_pitch, +1, a_in)
    edges = sorted(x for iv in lands for x in iv)
    for x in edges:                               # land edges, visible from y_open to the frame
        for seg in _segments(LineString([(x, y_open), (x, 1000)]).intersection(inner)):
            d.poly([P(q) for q in seg], "vis")
    gaps = [(-400, lands[0][0])] + [(lands[i][1], lands[i + 1][0]) for i in range(len(lands) - 1)] + \
           [(lands[-1][1], 400)]
    for x0, x1 in gaps:                           # top edge of each flute run-out
        for seg in _segments(LineString([(x0, y_open), (x1, y_open)]).intersection(inner)):
            d.poly([P(q) for q in seg], "vis")
    hc_ = C.core_t / 2                            # lower edge of each top-flute run-out (meets the flute floor)
    for floor in wave.flute_floors(a + C.rib_pitch, +1, a_in=a_in):
        pts = [(xs_, C.solid_to + C.runout_len * (hc_ - zs_) / (2 * hc_)) for xs_, zs_ in floor]
        for seg in _segments(LineString(pts).intersection(inner)):
            d.poly([P(q) for q in seg], "vis")
    y0 = sp.body_from                             # the blade's end; bolt holes drilled at assembly
    for yb in HANDLE.bolt_y:
        d.circle(P((0, yb)), HANDLE.bolt_hole / 2 * S, "thin")
    pv.line((0, -6), (0, L + 9), "ctr")
    # dimensions
    yside = o.pts["side_hi"][1]
    d.dim_linear(P((-a, yside)), P((a, yside)), "x", tip_y - 11, fmt(sp.width))
    xl = cx - a * S - 12
    xl2 = cx - a * S - 23
    hb = sp.handle_width / 2
    d.dim_linear(P((-hb, y0)), P((-o.half_width_at(C.solid_to), C.solid_to)), "y", xl, fmt(C.solid_to - y0))
    d.dim_linear(P((-hb, y0)), P((0, L)), "y", xl2, fmt(L - y0))
    d.leader_note(P((a - C.frame_w / 2, 300)), (P((a, 0))[0] + 10, P((0, 312))[1]), f"FRAME {fmt(C.frame_w)}", 3.0)
    xr_land = sum(next(iv for iv in lands if iv[0] > C.rib_pitch / 2)) / 2
    d.leader_note(P((xr_land, 262)), (P((a, 0))[0] + 10, P((0, 256))[1]),
                  f"LANDS {wave.land_width():.2f}" + (f", MIDDLE {wave.middle_land_width(a_in):.2f}" if wave.frame_in()
                                                      else f" @ {fmt(C.rib_pitch)}"), 3.0, dot=True, arrow=False)
    d.leader_note(P((-0.6, HANDLE.bolt_y[0])), P((-40.0, 150.0)), f"2 × Ø{fmt(HANDLE.bolt_hole)} (AT ASSEMBLY)", 2.8)
    d.leader_note(P((hb * 0.5, sp.handle_length)), (P((0, 0))[0] + 22, P((0, sp.handle_length - 9))[1]),
                  f"SPLIT LINE y = {fmt(sp.handle_length)}: THE BLADE'S END", 3.0, dot=True, arrow=False)
    # cutting planes: C-C across the blade, D-D along the land nearest the centre line
    pv.section_line(280.0, -a - 12, a + 12, "C")
    x_dd = min(wave.crests(-C.rib_pitch, C.rib_pitch, a_in), key=lambda x: (abs(x), -x))
    ya_d, yb_d = C.solid_to - 22.0, C.solid_to + 46.0
    pa, pb = P((x_dd, yb_d)), P((x_dd, ya_d))
    for p, s in ((pa, 1), (pb, -1)):
        d.line(p, (p[0], p[1] + s * 6), "cut")
        d.line((p[0], p[1] + s * 3), (p[0] - 6, p[1] + s * 3), "thin")
        d.arrow((p[0] - 7.5, p[1] + s * 3), (-1, 0), 3.0, 1.4)
        d.text((p[0] + 1.2, p[1] - (1.5 if s > 0 else -4.5)), "D", 5.0, anchor="start", weight="bold")
    view_label(d, cx, 259, "PLAN VIEW (TOP FACE)", "SCALE 1:2 · TOP LANDS (RIBS); THE BOTTOM LANDS LIE UNDER THE GROOVES"
               if wave.frame_in() else "SCALE 1:2 · BOTTOM LANDS OFFSET ½ PITCH")

    # ---- section C-C (partial, at y = 280, right-hand edge): frame_in from the middle rib to the frame
    aw = o.half_width_at(280.0)
    xi = aw - C.frame_w
    if wave.frame_in():
        xs = -(wave.webs(a_in)[0] + 3.0)                   # the whole middle rib
    else:
        span = 42.0
        while len(wave.crests(aw - span + 3, xi - 3)) < 2:
            span += 3.0
        xs = aw - span
    S2 = 2.0 if (aw - xs) * 2.0 <= 186.0 else 1.5
    xc, zc = 397.0 - aw * S2, 60.0

    def Cc(x: float, z: float):
        return (xc + x * S2, zc - z * S2)

    for z0 in (hc, -hc - C.face_t):
        phantom_rect(d, Cc(xs, z0 + C.face_t), Cc(aw, z0))
    p, q = Cc(xi, hc), Cc(aw, -hc)
    d.rect(p[0], p[1], q[0] - p[0], q[1] - p[1], "vis", extra=fill(H["core"]))
    d.poly([Cc(x, z) for x, z in wave.wall_polygon(xs, xi, a_in=a_in)], "vis", closed=True, extra=fill(H["core"]))
    break_line(d, Cc(xs, hc + C.face_t + 1), Cc(xs, -hc - C.face_t - 1))
    d.poly([Cc(x, z) for x, z in wave.centre_line_points(xs, xi, a_in)], "ctr")
    ztop = hc + C.face_t
    if xs < 0:                                         # the paddle's centre line
        d.line(Cc(0, ztop + 2.5), Cc(0, -ztop - 2.5), "ctr")
        d.text(Cc(0.8, ztop + 1.0), "℄", 3.0, anchor="start")
    # widths at the mid-plane, between web centre lines, then the frame
    xw = wave.crossings(xs, xi, a_in)
    chain = xw + [xi]
    y_ch = zc - ztop * S2 - 6
    for x0_, x1_ in zip(chain[:-1], chain[1:]):
        d.dim_linear(Cc(x0_, ztop), Cc(x1_, ztop), "x", y_ch, fmt(x1_ - x0_))
    d.dim_linear(Cc(xi, ztop), Cc(aw, ztop), "x", y_ch, fmt(C.frame_w))
    d.dim_linear(Cc(aw, hc), Cc(aw, -hc), "y", xc + aw * S2 + 6, fmt(C.core_t))
    lands_c = [iv for iv in wave.land_intervals(xi, +1, a_in) if iv[0] > xs and iv[1] < xi]
    la, lb = lands_c[-1]                               # the outermost top land, at the face
    d.dim_linear(Cc(la, hc), Cc(lb, hc), "x", y_ch - 7, f"{lb - la:.2f}", outside=True)
    if wave.frame_in():                                # name the elements
        for x0_, x1_ in zip(chain[:-1], chain[1:]):
            xm_ = (x0_ + x1_) / 2
            up = wave.centre_line(xm_, a_in) > 0
            mid = abs(xm_) < 1e-6
            d.text(Cc(x1_ / 2 if mid else xm_, -1.6 if up else 2.6),            # off the centre line
                   ("MIDDLE RIB" if mid else "RIB") if up else "GROOVE", 2.2, fill=GREY)
    crests = wave.crests(xs + 3, xi - 3, a_in)
    c1 = crests[-2] if len(crests) > 1 else crests[0]
    # wall thickness and profile callouts
    xm = xw[-2]                                        # a web crossing the mid-plane
    zb = zc + (hc + C.face_t) * S2                    # bottom of the phantom face sheet
    xa_ = (xw[-3] + xw[-2]) / 2 + 2.0
    xk = min(Cc(xm, 0)[0], Cc(c1, 0)[0], Cc(xa_, 0)[0]) - 4.0   # shoulders end left of the tips, under the section
    d.leader_note(Cc(xm, 0.0), (xk, zb + 6), f"WEB {fmt(C.rib_t)} (SQUARE TO THE FACES)" if wave.is_square()
                  else f"WALL {fmt(C.rib_t)} (NORMAL TO THE CENTRE LINE)", 2.6)
    d.leader_note(Cc(c1, hc - wave.under_land_wall() / 2), (xk, zb + 12),
                  f"{wave.under_land_wall():.1f} UNDER EACH LAND", 2.6)
    d.leader_note(Cc(xa_, wave.centre_line(xa_, a_in)), (xk, zb + 18), wave.profile_note(), 2.6, arrow=False,
                  dot=True)
    s2 = "1.5:1" if S2 == 1.5 else "2:1"
    view_label(d, xc + (xs + aw) / 2 * S2, zb + 25, "SECTION C–C (PART)",
               f"SCALE {s2} · FACE SHEETS SHOWN PHANTOM · WIDTHS AT THE MID-PLANE (WEB CENTRE LINES)")

    # ---- section D-D (along the centre land x = 0, through the flute run-out), 2:1
    yd0, yd1 = C.solid_to - 16.0, C.solid_to + C.runout_len + 24.0
    xd, zd = 252.0 - yd0 * S2, 140.0

    def D(y: float, z: float):
        return (xd + y * S2, zd - z * S2)

    for z0 in (hc, -hc - C.face_t):
        phantom_rect(d, D(yd0, z0 + C.face_t), D(yd1, z0))
    z_top = hc - wave.under_land_wall()               # lower surface of the wall under the land
    y_foot = C.solid_to                               # the bottom flute opens at the bottom face here
    y_head = C.solid_to + (hc + z_top) * C.runout_len / C.core_t     # ... and reaches the wall here
    solid = [D(yd0, -hc), D(y_foot, -hc), D(y_head, z_top), D(yd1, z_top), D(yd1, hc), D(yd0, hc)]
    d.poly(solid, "vis", closed=True, extra=fill(H["core"]))
    d.line(D(C.solid_to, hc), D(C.solid_to + (hc + z_top) * C.runout_len / C.core_t, -z_top), "hid")   # top flutes
    for yy in (yd0, yd1):
        break_line(d, D(yy, hc + C.face_t + 1), D(yy, -hc - C.face_t - 1))
    d.dim_linear(D(C.solid_to, -hc), D(C.solid_to + C.runout_len, -hc), "x", zd + (hc + C.face_t) * S2 + 7,
                 fmt(C.runout_len))
    d.line(D(C.solid_to, hc), D(C.solid_to, -hc - C.face_t - 1), "thin")
    fx, fy = D(y_foot, -hc)
    d.path(f"M{f(fx + 9)},{f(fy)} A9,9 0 0 0 {f(fx + 9 * math.cos(math.pi / 4))},{f(fy - 9 * math.sin(math.pi / 4))}",
           "thin")
    d.text((fx + 14.0, fy - 2.0), "45°", 3.0)
    d.dim_linear(D(yd1, z_top), D(yd1, hc), "y", D(yd1, 0)[0] + 7, f"{wave.under_land_wall():.1f}", outside=True)
    d.text(D((y_head + yd1) / 2, (z_top - hc) / 2 - 0.6), "BOTTOM FLUTE", 2.6, fill=GREY)
    d.text(D((yd0 + y_foot) / 2 - 1.0, -0.6), "SOLID CORE", 2.6, fill=GREY)
    view_label(d, (D(yd0, 0)[0] + D(yd1, 0)[0]) / 2, zd + (hc + C.face_t) * S2 + 15, "SECTION D–D (PART)",
               f"SCALE 2:1 · ON {('THE MIDDLE RIB' if wave.frame_in() else 'THE CENTRE LAND') if abs(x_dd) < 1e-9 else 'A LAND'}"
               f" (x = {x_dd:g}), RAMP FROM "
               f"y = {fmt(C.solid_to)}; TOP FLUTES MIRROR IT")

    # ---- notes + title block
    notes_block(d, 228.0, 183.0, core_notes(o, mass), size=2.3, lead=3.4)
    title_block(d, 225.0, 236.0, sp, f"RIB SUPPORT (CORE)  ·  MOULDED CARBON, ONE PIECE  ·  {fmt(L - sp.body_from)} × "
                f"{fmt(sp.width)} × {fmt(C.core_t)} mm", "1:2, 1.5:1, 2:1" if S2 == 1.5 else "1:2, 2:1", f"3 / {SHEETS}",
                "A3",
                title=f"RIB SUPPORT – {sp.name}", material="CARBON / EPOXY (NOTE 1)")
    return d


# --------------------------------------------------------------------------- PB-GR-002: printed handle interface
GRIP_NO = "PB-GR-002"


def _hand_check() -> dict | None:
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parent.parent / "analysis" / "hand_check.json"
    try:
        return json.loads(f.read_text()).get("printed_handle")
    except (OSError, ValueError):
        return None


def grip_notes(sp: PaddleSpec, g: dict, masses: dict | None) -> list[str]:
    tot = " / ".join(f"{masses[k]['mass_g']:.0f}" for k in ("elongated", "hybrid")) if masses else "–"
    Hd = HANDLE
    st, sf = Hd.slot(sp)
    hc = _hand_check()
    if hc:
        l2, l1 = hc["loads"]["LC2"], hc["loads"]["LC1"]
        keys = list(hc["sections"])
        w2, w1 = min(l2[k]["rf"] for k in keys), min(l1[k]["rf"] for k in keys)
        strength = (f"STRENGTH (HAND CHECK, 500 N): PRINTED SECTIONS RF {w2:.2f} TIP HIT / {w1:.2f} SWEET SPOT, RF "
                    f"{w2 * 500 / 340:.2f} AT A REALISTIC 340 N TIP HIT;\nBOND RF {l2['bond']['rf']:.2f}, CARBON AT THE "
                    f"BOLT HOLES RF {min(b['rf_carbon'] for b in l2['at_bolts']):.2f}. IN PA-CF THE HANDLE REACHES RF "
                    f"{hc['materials_LC2'][2]['rf_500N']:.2f} – SEE THE README.")
        bolts_alone = f"(ON THEIR OWN, UP TO A ≈{l2['bolts_alone_rf'] * 500:.0f} N TIP HIT)"
    else:
        strength, bolts_alone = "STRENGTH: SEE THE HAND CHECK (tools/hand_check.py) AND THE README.", ""
    hm = masses["elongated"]["parts"]["handle"]["mass_g"] if masses else g["mass_g"]
    return [
        f"HANDLE (2): {Hd.material}, PRINTED BUTT DOWN, NO SUPPORTS, 100 % INFILL FROM y = {fmt(Hd.solid_from)} UP "
        f"(HEIGHT-RANGE MODIFIER), BELOW IT\n{fmt(Hd.walls)} WALLS + {Hd.infill:.0%} GYROID ≈ {hm:.0f} g. "
        f"SURFACE: REV-8 {g['name']} GRIP (ANY OF THE TEN), SLOT AND HOLLOW FILLED.",
        f"SOCKET: TWO PRONGS GRIP THE BLADE'S THROAT FROM THE SPLIT LINE y = {fmt(Hd.length)} TO y = {fmt(Hd.top)}; "
        f"SLOT {fmt(st)} = BLADE {fmt(sp.thickness)}\n+ {fmt(Hd.prong_clear)} BOND LINE EACH FACE, ITS PLAN = THE BLADE "
        f"OUTLINE + {fmt(Hd.prong_clear)}; R{fmt(Hd.slot_r)} AT THE FLOOR (y = {fmt(sf)}). PRINT THE COUPON FIRST;\n"
        f"IF THE BLADE IS TIGHT OR LOOSE, SET HandleSpec.prong_clear AND REBUILD.",
        f"DRY-FIT THE HANDLE AND DRILL THE BLADE Ø{fmt(Hd.bolt_hole)} THROUGH THE PRINTED HOLES (y = "
        f"{' AND '.join(fmt(y) for y in Hd.bolt_y)}, ON THE CENTRE LINE).",
        f"BOND: ABRADE THE THROAT AND THE SLOT (P120), DEGREASE; STRUCTURAL METHACRYLATE ADHESIVE FOR PLASTICS ON BOTH "
        f"FACES;\nPUSH THE HANDLE ON UNTIL THE BLADE'S END SITS {fmt(Hd.slot_gap)} OFF THE SLOT FLOOR, SQUARE TO THE FACE; "
        f"FIT THE BOLTS; WIPE THE SQUEEZE-OUT, CURE 24 h.",
        f"BOLTS (3, 4): 2 × DIN 912 M4 × {fmt(Hd.screw_len)} IN THE Ø{fmt(Hd.cbore_d)} ↧{fmt(Hd.cbore_depth)} "
        f"COUNTERBORES, DIN 934 M4 NUTS IN THE {fmt(Hd.nut_af)} AF ↧{fmt(Hd.nut_depth)} HEX\nPOCKETS, MEDIUM "
        f"THREADLOCKER, SNUG (≈0.6 N·m). THEY CLAMP THE BOND AND HOLD THE HANDLE ON IF IT LETS GO\n{bolts_alone}.",
        strength,
        f"OVERALL {fmt(sp.length)} = HANDLE {fmt(sp.handle_length)} + BLADE {fmt(sp.blade_length)}; SAME HANDLE ON "
        f"PB-EL-001 AND PB-HY-001 ({tot} g). DIMENSIONS IN mm.",
    ]


def grip_sheet(sp: PaddleSpec, masses: dict | None = None) -> Doc:
    """PB-GR-002: the printed handle and its socket over the carbon blade's throat (shared by both paddles).

    masses: the mass_properties.json content (optional, for the BOM mass column)."""
    from shapely.geometry import box as sbox

    from .geometry import build
    from .grip import COUPON_CLEAR, SOCKET_Y, drawing_data, fit_test_section
    g = drawing_data()
    d = Doc(420, 297, f"{GRIP_NO} printed handle - blade interface")
    H = hatches(d)
    frame_iso(d)
    Hd = HANDLE
    T, hc, t = sp.thickness / 2, C.core_t / 2, sp.handle_length
    st, sf = Hd.slot(sp)
    o = build(sp)
    gw = float(g["face"][:, 0].max())
    gy = float(g["face"][int(np.argmax(g["face"][:, 0])), 1])
    z_out = g["z_out"]

    # ---- face view: the printed handle on the blade's throat, 1:1
    cx, butt_y = 72.0, 256.0
    fv = View(d, (cx, butt_y), 1.0)
    P = fv.P
    y_cut = 148.0
    for seg in _segments(Polygon(o.polyline(0.3)).exterior.intersection(sbox(-200, t + 0.2, 200, y_cut))):
        d.poly([P(q) for q in seg], "vis")
    hw = o.half_width_at(y_cut)
    for sx in (-1, 1):
        break_line(d, P((sx * (hw - 4), y_cut)), P((sx * (hw + 4), y_cut)), 1.2)
    grip_front(d, fv, o)
    for yb in Hd.bolt_y:
        d.circle(P((0, yb)), Hd.cbore_d / 2, "vis")
        d.circle(P((0, yb)), Hd.screw_head_d / 2, "thin")
        d.circle(P((0, yb)), 1.5, "thin")
    fv.line((0, -6), (0, Hd.top + 5), "ctr")
    xl = cx - gw - 10                                            # ordinates from the butt (the bolts: section F-F)
    d.dim_linear(P((-gw, 0)), P((-gw, t)), "y", xl, f"{fmt(t)} SPLIT LINE")
    d.dim_linear(P((-gw, 0)), P((-gw + 3.0, Hd.top)), "y", xl - 7, fmt(Hd.top))
    xr = cx + gw + 9
    d.dim_linear(P((-gw, gy)), P((gw, gy)), "x", butt_y + 13, f"{2 * gw:.1f}")
    d.dim_linear(P((gw - 1.0, Hd.collar_from)), P((gw - 1.0, t)), "y", xr, fmt(t - Hd.collar_from), outside=True)
    d.text((xr + 3.5, P((0, (Hd.collar_from + t) / 2))[1]), "COLLAR", 2.2, rot=-90, fill=GREY)
    ye = 70.0
    w_e = Polygon(g["face"]).intersection(sbox(-100, ye - 0.01, 100, ye + 0.01)).bounds
    w_e = max(-w_e[0], w_e[2])
    fv.section_line(ye, -w_e - 3, w_e + 3, "E")
    hs = o.half_width_at(SOCKET_Y)                               # letters clear of the blade's edge, arrows clear of 1
    fv.section_line(SOCKET_Y, -hs - 9, hs + 9, "G", up=True)
    for pp, sgn in ((P((0, Hd.top + 4)), 1), (P((0, -6.5)), -1)):   # plane x = 0, looking towards -x
        d.line(pp, (pp[0], pp[1] + sgn * 4), "cut")
        tail = (pp[0], pp[1] + sgn * 2)
        d.line(tail, (tail[0] - 6, tail[1]), "thin")
        d.arrow((tail[0] - 7.5, tail[1]), (-1, 0), 3.0, 1.4)
        d.text((tail[0] - 9.5, tail[1] + 1.8), "F", 5.0, anchor="end", weight="bold")
    _balloon(d, P((gw - 1.5, 92)), (P((gw, 92))[0] + 6, P((0, 96))[1]), 2)
    _balloon(d, P((21.0, 145.5)), P((25.0, 163.0)), 1)          # on the blade beside the prong, under the break
    view_label(d, cx, 277, "HANDLE ON THE BLADE (FACE VIEW)", f"SCALE 1:1 · SURFACE: {g['name']}")

    S2 = 2.0

    def blade(T_, w_half):                                       # skins + core of the blade, in a section transform
        for zb, zt, key in ((hc, T, "cf"), (-hc, hc, "core"), (-T, -hc, "cf")):
            pa, pb = T_(-w_half, zt), T_(w_half, zb)
            d.rect(pa[0], pa[1], pb[0] - pa[0], pb[1] - pa[1], "vis", extra=fill(H[key]))

    # ---- section E-E across the handle at y = 70, 2:1
    xe, ze = 162.0, 58.0

    def E(x: float, z: float):
        return (xe + x * S2, ze - z * S2)

    d.path(polygon_path(g["sec_e"], E), "vis", extra=f'style="fill:{H["grip"]}" fill-rule="evenodd"')
    ex0, ez0, ex1, ez1 = g["sec_e"].bounds
    d.dim_linear(E(ex0, ez1), E(ex1, ez1), "x", ze - ez1 * S2 - 5, f"{ex1 - ex0:.1f} MAX")
    d.dim_linear(E(ex1, ez1), E(ex1, ez0), "y", xe + ex1 * S2 + 5, f"{ez1 - ez0:.1f} MAX")
    d.line((xe + ex0 * S2 - 3, ze), (xe + ex1 * S2 + 2, ze), "ctr")
    d.line((xe, ze - ez1 * S2 - 2), (xe, ze - ez0 * S2 + 2), "ctr")
    view_label(d, xe, ze - ez0 * S2 + 9, "SECTION E–E", f"SCALE 2:1 · SOLID (100 % INFILL FROM y = {fmt(Hd.solid_from)})")

    # ---- section G-G through the socket, 2:1: prongs, slot, blade
    xg, zg = 162.0, 146.0

    def Gp(x: float, z: float):
        return (xg + x * S2, zg - z * S2)

    bw = o.half_width_at(SOCKET_Y)
    blade(Gp, bw)
    d.path(polygon_path(g["sec_s"], Gp), "vis", extra=f'style="fill:{H["grip"]}" fill-rule="evenodd"')
    gx0, gz0, gx1, gz1 = g["sec_s"].bounds
    d.dim_linear(Gp(gx0, gz1), Gp(gx1, gz1), "x", zg - gz1 * S2 - 5, f"{gx1 - gx0:.1f}")
    d.dim_linear(Gp(-bw, -T), Gp(bw, -T), "x", zg - gz0 * S2 + 6, f"{2 * bw:.1f} (BLADE AT y = {fmt(SOCKET_Y)})")
    d.dim_linear(Gp(gx1, gz1), Gp(gx1, gz0), "y", xg + max(gx1, bw) * S2 + 5, f"{gz1 - gz0:.1f}")
    d.dim_linear(Gp(bw, st / 2), Gp(bw, -st / 2), "y", xg + max(gx1, bw) * S2 + 13, f"SLOT {fmt(st)}")
    d.line((xg - max(-gx0, bw) * S2 - 3, zg), (xg + max(gx1, bw) * S2 + 2, zg), "ctr")
    view_label(d, xg, zg - gz0 * S2 + 16, "SECTION G–G", "SCALE 2:1 · THE PRONGS ON THE THROAT")

    # ---- fit-test coupon for the slot, section, 1:1
    cpn = fit_test_section()
    xc, yc = 162.0, 240.0

    def K(y: float, z: float):
        return (xc + y, yc - z)

    d.path(polygon_path(cpn, K), "vis", extra=f'style="fill:{H["grip"]}" fill-rule="evenodd"')
    from .grip import COUPON
    ts = [sp.thickness + 2 * c for c in COUPON_CLEAR]            # the coupon's blocks along y, centred
    w_all = sum(ts) + len(ts) * 2 * COUPON["wall"] + (len(ts) - 1) * COUPON["gap"]
    y_ = -w_all / 2
    for t_, c in zip(ts, COUPON_CLEAR):
        ym = y_ + COUPON["wall"] + t_ / 2
        d.text((xc + ym, yc - COUPON["base"] - COUPON["depth"] - 2.0), f"+{c:g}", 2.6, weight="bold")
        y_ += t_ + 2 * COUPON["wall"] + COUPON["gap"]
    view_label(d, xc, yc + 8, "SLOT FIT-TEST COUPON (fit_test_slot.stl)",
               f"SCALE 1:1 · SLOTS {fmt(sp.thickness)} + 0.1 / 0.2 / 0.3 EACH FACE, 12 DEEP, THROUGH")

    # ---- section F-F along the centre line through the socket (y = 118 .. 180), 2:1
    yf0, yf1 = 122.0, 181.0
    xf, zf = 224.0, 72.0

    def F(y: float, z: float):
        return (xf + (y - yf0) * S2, zf - z * S2)

    def box_(y_a, y_b, z_a, z_b, style, cls="vis"):
        pa, pb = F(y_a, max(z_a, z_b)), F(y_b, min(z_a, z_b))
        d.rect(pa[0], pa[1], pb[0] - pa[0], pb[1] - pa[1], cls, extra=style)

    longf = g["long"].intersection(sbox(yf0, -40, yf1, 40))
    d.path(polygon_path(longf, F), "vis", extra=f'style="fill:{H["grip"]}" fill-rule="evenodd"')
    for zb, zt in ((hc, T), (-T, -hc)):                         # the blade, broken off at yf1: no edge there
        box_(t, yf1, zb, zt, fill(H["cf"]), cls="fill")
    box_(t, yf1, -hc, hc, fill(H["core"]), cls="fill")
    for z in (T, hc, -hc, -T):
        d.line(F(t, z), F(yf1, z), "vis")
    d.line(F(t, T), F(t, -T), "vis")
    zh, zn = z_out - Hd.cbore_depth, -(z_out - Hd.nut_depth)
    for yb in Hd.bolt_y:
        hr = Hd.screw_head_d / 2
        box_(yb - hr, yb + hr, zh, zh + Hd.screw_head_h, fill(H["metal"]))
        box_(yb - 2.0, yb + 2.0, zh - Hd.screw_len, zh, 'style="fill:#fff"')
        for sgn in (1, -1):                                      # thread root lines
            d.line(F(yb + sgn * 1.65, zh - 1.0), F(yb + sgn * 1.65, zh - Hd.screw_len + 0.3), "thin")
        box_(yb - Hd.nut_af / 2, yb + Hd.nut_af / 2, zn - Hd.nut_h, zn, fill(H["metal"]))
    break_line(d, F(yf1, 19.0), F(yf1, -19.0))
    d.line(F(yf0 - 3, 0), F(yf1 + 3, 0), "ctr")
    d.line(F(t, -21), F(t, 21), "phan")
    lz1 = longf.bounds[3]
    yd = zf - lz1 * S2
    d.dim_linear(F(t, lz1), F(Hd.bolt_y[0], lz1), "x", yd - 6, fmt(Hd.bolt_y[0] - t))
    d.dim_linear(F(t, lz1), F(Hd.bolt_y[1], lz1), "x", yd - 12, fmt(Hd.bolt_y[1] - t))
    d.dim_linear(F(t, lz1), F(Hd.top, lz1), "x", yd - 18, fmt(Hd.prong_len))
    d.dim_linear(F(yf0 + 2, z_out), F(yf0 + 2, -z_out), "y", xf - 7, f"{2 * z_out:.1f}")
    d.dim_linear(F(Hd.top, -st / 2), F(Hd.top, -st / 2 - Hd.tip_t), "y", F(Hd.top, 0)[0] + 9, fmt(Hd.tip_t),
                 outside=True, shift=8.5)                        # lower prong (clear of the bond-line leader), text below
    d.text(F(t - 1.0, -21.5), "SPLIT LINE", 2.2, anchor="end", fill=GREY)
    xn = F(yf1, 0)[0] + 4                                        # labels right of the break line, level with targets
    d.leader_note(F(Hd.bolt_y[1] + Hd.screw_head_d / 2, zh + Hd.screw_head_h / 2), (xn, zf - 2 * (zh + 3.0)),
                  f"DIN 912 M4 × {fmt(Hd.screw_len)} (3), Ø{fmt(Hd.cbore_d)} ↧{fmt(Hd.cbore_depth)}", 2.3, dot=True,
                  arrow=False)
    d.leader_note(F(Hd.top - 4.0, T + 0.1), (xn, zf - 2 * (T + 2.2)), f"BOND LINE {fmt(Hd.prong_clear)}", 2.3,
                  dot=True, arrow=False)
    d.leader_note(F(Hd.top + 2.0, 0.0), (xn, zf + 1.0), f"BLADE (1), Ø{fmt(Hd.bolt_hole)} THROUGH", 2.3, dot=True,
                  arrow=False)
    d.leader_note(F(Hd.bolt_y[1] + Hd.nut_af / 2, zn - Hd.nut_h / 2), (xn, zf + 2 * (-zn + 4.0)),
                  f"DIN 934 M4 (4), {fmt(Hd.nut_af)} AF ↧{fmt(Hd.nut_depth)}", 2.3, dot=True, arrow=False)
    d.leader_note(F(t - Hd.slot_gap / 2, -2.0), (F(t, 0)[0] + 6, zf + 2 * z_out + 6),
                  f"EPOXY GAP {fmt(Hd.slot_gap)}, R{fmt(Hd.slot_r)} AT THE SLOT FLOOR", 2.3, dot=True, arrow=False)
    view_label(d, F((yf0 + yf1) / 2, 0)[0], zf + 19.5 * S2 + 11, "SECTION F–F (THE SOCKET)", "SCALE 2:1")

    # ---- bill of materials
    bx, by = 228.0, 138.0
    cols = (("ITEM", 11), ("PART", 34), ("MATERIAL / SPECIFICATION", 86), ("QTY", 10), ("MASS g EL / HY", 31))
    rh = 5.4
    xx = bx
    for cap, w in cols:
        cell(d, xx, by, w, rh + 0.6, "", cap, 2.4, weight="bold")
        xx += w

    def mass(part: str, n: int = 1) -> str:
        if not masses:
            return "–"
        v = [masses[k]["parts"][part]["mass_g"] / n for k in ("elongated", "hybrid")]
        if abs(v[0] - v[1]) < 0.05:
            return f"{v[0]:.1f}" if v[0] < 10 else f"{v[0]:.0f}"
        return " / ".join(f"{x:.0f}" for x in v)
    rows = [("1", "Carbon blade", "Woven carbon skins on the moulded rib support, PB-EL/HY-001", "1",
             " / ".join(f"{sum(masses[k]['parts'][q]['mass_g'] for q in ('face_sheet_top', 'face_sheet_bottom', 'rib_core')):.0f}"
                        for k in ("elongated", "hybrid")) if masses else "–"),
            ("2", "Printed handle", f"{Hd.material}, solid from y = {fmt(Hd.solid_from)}, {g['name']} surface", "1",
             mass("handle")),
            ("3", "Screw", f"DIN 912 M4 × {fmt(Hd.screw_len)} socket head cap screw, A2 stainless", "2",
             mass(f"screw_M4x{Hd.screw_len:g}_DIN912", 2)),
            ("4", "Nut", "DIN 934 M4 hexagon nut, A2 stainless", "2", mass("nut_M4_DIN934", 2)),
            ("5", "Adhesive", "Structural methacrylate for plastics: handle onto the throat", "a/r", "–")]
    for i, r in enumerate(rows):
        yy = by + rh + 0.6 + i * rh
        xx = bx
        for k, (cap, w) in enumerate(cols):
            cell(d, xx, yy, w, rh, "", r[k], 2.35, anchor="start" if k in (1, 2) else "middle")
            xx += w
    if masses:
        yy = by + rh + 0.6 + len(rows) * rh
        tot = " / ".join(f"{masses[k]['mass_g']:.0f}" for k in ("elongated", "hybrid"))
        cell(d, bx, yy, sum(w for _, w in cols[:4]), rh, "", "COMPLETE PADDLE WITH THE PRINTED HANDLE (3D MODEL)", 2.35,
             weight="bold", anchor="start")
        cell(d, bx + sum(w for _, w in cols[:4]), yy, cols[4][1], rh, "", tot, 2.35, weight="bold")

    # ---- notes + title block
    notes_block(d, 228.0, 180.5, grip_notes(sp, g, masses), size=2.1, lead=2.9)
    title_block(d, 225.0, 236.0, None, f"PRINTED HANDLE {fmt(Hd.length)} + PRONGS {fmt(Hd.prong_len)} OVER THE THROAT  ·  "
                f"BONDED + 2 × M4  ·  BOTH PADDLES", "1:1, 2:1", "1 / 1", "A3",
                title="PRINTED HANDLE – BLADE INTERFACE", drawing_no=GRIP_NO, material="SEE BOM")
    return d


def _balloon(d: Doc, tip: tuple, centre: tuple, n: int, r: float = 3.2) -> None:
    """Item balloon (ISO 6433) with a leader ending in a dot on the part."""
    dx, dy = tip[0] - centre[0], tip[1] - centre[1]
    L = math.hypot(dx, dy) or 1.0
    d.line(tip, (centre[0] + dx / L * r, centre[1] + dy / L * r))
    d.circle(tip, 0.55, "arrow")
    d.circle(centre, r, "thin", extra='style="fill:#fff"')
    d.text((centre[0], centre[1] + 1.1), str(n), 3.0)
