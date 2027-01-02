"""PB-MO-006 (REV S): the 3-D printed rib support moulds, one two-part mould for each paddle, each plate 15 mm overall.

Plans of both bottom plates 1:3 (cavity, teeth, land, groove, vents, dowel holes, pry notches), section X-X through
the closed Elongated mould and its dowel pins 1:2, detail Y of its edge 2:1, its two plates as printed 1:3, the
hardware, the print settings and the moulding notes.  Geometry: paddle.mould.two_part (parting face z = 0).  No bolts:
the platens close the mould (PrintSpec).
"""
from __future__ import annotations

from dataclasses import replace

from shapely.affinity import scale as sh_scale
from shapely.affinity import translate
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from . import wave
from .geometry import CONSTRUCTION as C
from .geometry import Outline
from .mould import PRINT, layout, ring
from .sheets import GREY, cell, fill, hatches, notes_block, polygon_path, title_block
from .sheets_construction import break_line, view_label
from .sheets_mould import _flutes, _plan, _x_extent
from .svgkit import Doc, fmt, frame_iso

PRINT_NO = "PB-MO-006"
P = PRINT
BARS = "50 × 50 × 4"                    # steel box section: 3 pairs of steel bars along the mould stiffen the platens (note 4)
PLATEN = "12 × 300 × 340"               # aluminium platens, as for the blade press (PB-MA-001 C3)


def section_geometry(o: Outline, y: float) -> dict:
    """Shapely polygons (x, z) of the closed printed mould of paddle o and its rib support, cut at height y."""
    h = P.h
    x_plate = _x_extent(Polygon(ring(o, P.flange)), y)
    bottom = box(-x_plate, -P.bottom, x_plate, 0.0)
    top = box(-x_plate, 0.0, x_plate, P.top)
    aw, xi, tf, bf, part = _flutes(o, y)                 # paddle coordinates, rib z = -h .. h
    e = C.edge_chamfer
    corners = unary_union([Polygon([(sx * aw, -h), (sx * (aw - e), -h), (sx * aw, -h + e)]) for sx in (1, -1)]) \
        if e > 0 else Polygon()
    g0, g1 = aw + P.land, aw + P.land + P.groove_w
    cut = unary_union([box(-aw, -h, aw, h + 1)] +
                      [box(lo, h - P.groove_d, hi, h + 1) for lo, hi in ((g0, g1), (-g1, -g0))]).difference(corners)

    def at(g):
        return translate(g, 0, -h)
    bottom = bottom.difference(at(cut)).union(at(bf))
    top = top.union(at(tf))
    part = at(part.difference(corners))
    pins = [x for x, yd in layout((o,), P).dowels if abs(yd - y) < 0.5]
    steel = []
    for xd in pins:                     # dowel hole through both plates; the pin flush with the top plate's back face
        hole = box(xd - P.dowel_d / 2, -P.bottom - 1, xd + P.dowel_d / 2, P.top + 1)
        bottom, top = bottom.difference(hole), top.difference(hole)
        steel.append(box(xd - P.dowel_d / 2, P.top - P.pin_len, xd + P.dowel_d / 2, P.top))
    return dict(top=top, bottom=bottom, part=part, aw=aw, xi=xi, g0=g0, g1=g1, x_plate=x_plate, pins=pins,
                steel=unary_union(steel) if steel else None)


def print_notes(outlines: dict, rep: dict | None) -> list[str]:
    el, hy = outlines["elongated"], outlines["hybrid"]
    pr = (rep or {}).get("printed") or {}
    mass, charge, beds = "", "", "250 × 310"
    if pr.get("plates"):
        p = pr["plates"]
        mass = (f" PLA AT 100 %: {el.spec.name} BOTTOM {p['elongated_bottom']['mass_g']['PLA'] / 1000:.2f}, TOP "
                f"{p['elongated_top']['mass_g']['PLA'] / 1000:.2f} kg; {hy.spec.name} BOTTOM "
                f"{p['hybrid_bottom']['mass_g']['PLA'] / 1000:.2f}, TOP {p['hybrid_top']['mass_g']['PLA'] / 1000:.2f} kg.")
        bed = max((v["min_bed_mm"] for v in p.values()), key=lambda s: s[0] * s[1])
        beds = f"{bed[0]} × {bed[1]}"
    if pr.get("cavities"):
        cv = pr["cavities"]
        charge = f" ≈ {cv['elongated']['charge_g']:.0f} g ({el.spec.name}) OR {cv['hybrid']['charge_g']:.0f} g ({hy.spec.name}),"
    return [
        "FILES: output/mould/mould_elongated_bottom / _top AND mould_hybrid_bottom / _top (.stl IN PRINT ORIENTATION, "
        ".step).\nONE MOULD FOR EACH PADDLE: BOTTOM PLATE (1) WITH THE CAVITY, TOP PLATE (2) WITH THE TOP-FLUTE TEETH.",
        f"EACH PLATE {fmt(P.bottom)} OVERALL. (1): THE CAVITY IS THE {fmt(C.core_t)} RIB SUPPORT (SHEET 3 OF PB-EL-001 / "
        f"PB-HY-001) ON A {fmt(P.floor)} FLOOR, WITH\nTHE BOTTOM-FLUTE TEETH. (2): A {fmt(P.top)} PLATE ABOVE THE PARTING "
        f"FACE, ITS TEETH {fmt(P.teeth)} BELOW IT. (2) SEATS FLAT: CLOSED MOULD {fmt(P.height)}.",
        (f"ALL TEETH {fmt(C.rib_chamfer)} × 45° AT TIP AND ROOT, CAVITY FLOOR-TO-WALL {fmt(C.edge_chamfer)} × 45°. "
         if C.rib_chamfer > 0 else "") +
        f"{'WEBS' if wave.is_square() else 'WALLS'} {fmt(C.rib_t)}, LEAN 1.5°: THE TEETH PULL\nSTRAIGHT OUT. LAND "
        f"{fmt(P.land)}, OVERFLOW GROOVE {fmt(P.groove_w)} × {fmt(P.groove_d)}, 6 VENTS {fmt(P.vent_w)} × {fmt(P.vent_d)}, "
        f"2 PRY NOTCHES AT THE PARTING FACE OF EACH PLATE.",
        f"NO BOLTS: THE {fmt(P.top)} PLATE OF (2) WOULD BOW BETWEEN BOLTS. 2 FLAT PLATENS (4) BETWEEN 3 PAIRS OF STEEL "
        "BARS (5) AND\n6 F-CLAMPS, OR A PRESS, PUSH ON THE WHOLE BACK FACES UNTIL (2) SEATS, AND HOLD THE MOULD FOR THE "
        "CURE.",
        f"PRINT EACH PLATE BACK FACE DOWN, NO SUPPORTS: BOTTOM PLATE CAVITY UP, TOP PLATE TEETH UP. BED ≥ {beds}. THE "
        f"NAME IS CUT\n{fmt(P.label_d)} DEEP INTO EACH BACK FACE.{mass}",
        "PLA SOFTENS NEAR 55 °C: ROOM-TEMPERATURE-CURE EPOXY ONLY. WARM CURE: PRINT IN PETG / ASA / PA-CF, OR MACHINE "
        "THE STACK MOULD\n(PB-MO-003, PB-MO-004, PB-MO-005).",
        f"REAM THE 2 DOWEL HOLES Ø{fmt(P.dowel_d)} H7. BOND THE 2 PINS (3) FLUSH INTO THE BACK FACE OF (2) "
        f"(CYANOACRYLATE): THEY STAND {fmt(P.pin_out)} OUT\nAND SLIDE INTO (1) {fmt(P.pin_out - P.interleave)} BEFORE "
        f"THE TEETH MEET. DRY FIT ON THE PLA TRIAL RIB SUPPORT: MOULD {P.height:.1f} ± 0.2. SAND THE CAVITY FACES\n"
        "(P400 → P800), SEAL (EPOXY COAT), WAX ×3 + PVA.",
        f"FILL (FORGED CARBON){charge} HALF CHOPPED CARBON TOW (10–25 mm), HALF EPOXY BY MASS: THE GAPS BETWEEN THE "
        "TEETH\nFIRST, THEN THE FRAME, THEN THE THROAT ZONE. KEEP THE PARTING FACE CLEAN.",
        "CLOSE: (2) ON, ITS PINS INTO (1). STACK: 2 BATTENS, 3 BARS, PLATEN, MOULD, PLATEN, 3 BARS; A CLAMP AT EACH BAR "
        "END. TIGHTEN\nTHE CLAMPS A LITTLE AT A TIME, CROSS PATTERN, UNTIL (2) SEATS. EXCESS RESIN LEAVES BY THE GROOVE "
        "AND THE VENTS.",
        f"CURE 24 h AT ROOM TEMPERATURE UNDER THE CLAMPS (THE PLATENS ALSO CARRY THE {fmt(P.floor)} FLOOR). SPLIT AT THE "
        "PRY NOTCHES, EASE\nTHE PART OUT FROM THE THROAT END WITH A PLASTIC WEDGE. THE PINS STAY IN (2). TRIM THE FLASH.",
    ]


def print_mould_sheet(outlines: dict, report: dict | None = None) -> Doc:
    """PB-MO-006: outlines = {design key: Outline} for both paddles."""
    o_e, o_h = outlines["elongated"], outlines["hybrid"]
    d = Doc(420, 297, f"{PRINT_NO} printed rib support moulds")
    H_ = hatches(d)
    frame_iso(d)
    lay_e, lay_h = (replace(layout((o,), P), bolts=[]) for o in (o_e, o_h))      # no bolts: dowel holes only
    plate_e, plate_h = Polygon(ring(o_e, P.flange)), Polygon(ring(o_h, P.flange))
    ex0, ey0, ex1, ey1 = plate_e.bounds
    hx0, hy0, hx1, hy1 = plate_h.bounds

    # ---- plans of the two bottom plates, 1:3
    S = 1 / 3
    top_y = 32.0
    ev = _plan(d, o_e, plate_e, 72.0, top_y, S, lay_e, ey1, ey0 - 4.0)
    hv = _plan(d, o_h, plate_h, 172.0, top_y + (ey1 - hy1) * S, S, lay_h, hy1, hy0 - 4.0)
    d.dim_linear(ev.P((ex0, ey1 - 30)), ev.P((ex1, ey1 - 30)), "x", top_y - 7, fmt(ex1 - ex0, 1))
    d.dim_linear(hv.P((hx0, hy1 - 30)), hv.P((hx1, hy1 - 30)), "x", top_y - 7, fmt(hx1 - hx0, 1))
    d.dim_linear(hv.P((hx1 - 20, hy0)), hv.P((hx1 - 20, hy1)), "y", hv.P((hx1, 0))[0] + 7, fmt(hy1 - hy0, 1))
    ys = lay_e.dowels[0][1]                         # section through the 2 dowel pins (mirror images)
    ev.section_line(ys, ex0 - 4, ex1 + 4, "X")
    d.leader_note(ev.P(lay_e.dowels[0]), (ev.P((ex1, 0))[0] + 1.0, ev.P((0, ey1 - 62))[1]),
                  f"DOWEL HOLE Ø{fmt(P.dowel_d)} H7", 2.2, dot=True, arrow=False)
    view_label(d, 72.0, ev.P((0, ey0))[1] + 9, f"BOTTOM PLATE – {o_e.spec.name}",
               f"SCALE 1:3 · CAVITY {fmt(C.core_t)} DEEP · {len(lay_e.dowels)} DOWEL HOLES")
    view_label(d, 172.0, ev.P((0, ey0))[1] + 9, f"BOTTOM PLATE – {o_h.spec.name}",
               f"SCALE 1:3 · CAVITY {fmt(C.core_t)} DEEP · {len(lay_h.dowels)} DOWEL HOLES")

    # ---- section X-X through the closed Elongated mould, 1:2
    g = section_geometry(o_e, ys)
    S2 = 0.5
    xs_c, zs_c = 316.0, 48.0

    def X(x: float, z: float):
        return (xs_c + x * S2, zs_c - z * S2)
    d.path(polygon_path(g["bottom"], X), "vis", extra=fill(H_["cap"]) + ' fill-rule="evenodd"')
    d.path(polygon_path(g["top"], X), "vis", extra=fill(H_["grip"]) + ' fill-rule="evenodd"')
    d.path(polygon_path(g["part"], X), "thin", extra='style="fill:#000"')
    if g["steel"] is not None:
        d.path(polygon_path(g["steel"], X), "vis", extra=fill(H_["metal"]))
    xp = g["x_plate"]
    d.line((xs_c - xp * S2 - 4, zs_c), (xs_c + xp * S2 + 4, zs_c), "ctr")
    d.dim_linear(X(xp, -P.bottom), X(xp, P.top), "y", xs_c + xp * S2 + 16, fmt(P.height))
    for z0, z1, txt in ((0.0, P.top, P.top), (-P.bottom, 0.0, P.bottom)):
        short = (z1 - z0) * S2 < 6.0                # too short for its label: arrows outside, label beyond the end
        d.dim_linear(X(xp, z0), X(xp, z1), "y", xs_c + xp * S2 + 8, fmt(txt), outside=short,
                     shift=-((z1 - z0) * S2 / 2 + 4.5) if short else 0.0)
    d.text((xs_c - xp * S2 - 3, zs_c - P.top * S2 / 2 + 1), "2", 2.6, anchor="end", weight="bold")
    d.text((xs_c - xp * S2 - 3, zs_c + P.bottom * S2 / 2 + 1), "1", 2.6, anchor="end", weight="bold")
    view_label(d, xs_c, zs_c + P.bottom * S2 + 16, "SECTION X–X",
               f"SCALE 1:2 · CLOSED {o_e.spec.name} MOULD: TOP PLATE (2), BOTTOM PLATE (1), PART BLACK, DOWEL PINS (3) "
               "IN (2)")

    # ---- detail Y: right-hand edge of the closed mould, 2:1
    S3 = 2.0
    a_e = wave.inner_half(o_e.spec)
    x_web = max(wave.crossings(g["xi"] - 40.0, g["xi"] - 1.0, a_e))     # the web nearest the frame
    wx0, wx1 = min(g["xi"] - 14.0, x_web - 4.0), xp + 0.5
    wz0, wz1 = -P.bottom - 1.5, P.top + 1.5
    win = box(wx0, wz0, wx1, wz1)
    xd0, zd0 = 264.0 - wx0 * S3, 128.0

    def Y(x: float, z: float):
        return (xd0 + x * S3, zd0 - z * S3)
    for key, pat in (("bottom", "cap"), ("top", "grip")):
        geom = g[key].intersection(win)
        if not geom.is_empty:
            d.path(polygon_path(geom, Y), "vis", extra=fill(H_[pat]) + ' fill-rule="evenodd"')
    geom = g["part"].intersection(win)
    if not geom.is_empty:
        d.path(polygon_path(geom, Y), "vis", extra=fill(H_["cf"]) + ' fill-rule="evenodd"')
    if g["steel"] is not None:                  # the dowel pin, flush with the back face of (2) (note 7)
        geom = g["steel"].intersection(win)
        if not geom.is_empty:
            d.path(polygon_path(geom, Y), "vis", extra=fill(H_["metal"]))
    break_line(d, Y(wx0, wz0), Y(wx0, wz1), 1.0)
    xb_ = [x for x in g["pins"] if x > 0]
    for xb in xb_:
        d.line(Y(xb, wz0 - 1.0), Y(xb, wz1 + 1.0), "ctr")
    xr = xp
    for z0, z1, txt in ((-C.core_t, 0.0, C.core_t), (-P.bottom, -C.core_t, P.floor)):
        d.dim_linear(Y(xr, z0), Y(xr, z1), "y", Y(xr, 0)[0] + 5, fmt(txt))
    for z0, z1, txt in ((0.0, P.top, P.top), (-P.bottom, 0.0, P.bottom)):
        d.dim_linear(Y(xr, z0), Y(xr, z1), "y", Y(xr, 0)[0] + 12, fmt(txt))
    d.dim_linear(Y(g["aw"], 0), Y(xb_[0] if xb_ else g["aw"] + P.bolt_off, 0), "x", Y(0, wz0)[1] + 6, fmt(P.bolt_off))
    d.dim_linear(Y(g["aw"], 0), Y(xr, 0), "x", Y(0, wz0)[1] + 12, fmt(P.flange))
    d.dim_linear(Y(g["xi"], 0), Y(g["aw"], 0), "x", Y(0, wz1)[1] - 6, fmt(C.frame_w))
    tooth = [gg for gg in getattr(g["top"].intersection(box(wx0, -P.teeth - 0.1, g["xi"], 0)), "geoms",
                                  [g["top"].intersection(box(wx0, -P.teeth - 0.1, g["xi"], 0))])]
    if tooth and not tooth[0].is_empty:
        tx1 = max(t.bounds[2] for t in tooth)
        d.dim_linear(Y(tx1, -P.teeth), Y(tx1, 0.0), "y", Y(wx0, 0)[0] - 4, f"{P.teeth:.1f}")
    d.leader_note(Y((g["g0"] + g["g1"]) / 2, -P.groove_d / 2), (Y(g["g1"], 0)[0] + 6, Y(0, wz1)[1] - 4),
                  f"LAND {fmt(P.land)}, GROOVE {fmt(P.groove_w)} × {fmt(P.groove_d)}", 2.3)
    d.leader_note(Y(x_web, -P.h), (Y(wx0, 0)[0] - 3, Y(0, wz0)[1] + 9),
                  f"{'WEB' if wave.is_square() else 'WALL'} {fmt(C.rib_t)} (CARBON)", 2.3)
    d.text(Y((wx0 + g["xi"]) / 2, P.top / 2 - 0.6), "TOP PLATE (2)", 2.2, fill=GREY)
    d.text(Y((wx0 + g["aw"]) / 2, -(C.core_t + P.bottom) / 2 - 0.6), "BOTTOM PLATE (1)", 2.2, fill=GREY)
    view_label(d, (Y(wx0, 0)[0] + Y(xr, 0)[0]) / 2, Y(0, wz0)[1] + 21, "DETAIL Y",
               f"SCALE 2:1 · PARTING FACE AT THE RIB'S TOP FACE · TEETH OF (2) REACH {P.teeth:.1f} INTO THE CAVITY · "
               f"PIN (3) {fmt(P.pin_out)} INTO (1)")

    # ---- the two plates of the Elongated mould as printed, 1:3
    bed_y = 184.0

    def Q(cx: float):
        return lambda x, z: (cx + x * S, bed_y - z * S)
    printed = ((72.0, translate(g["bottom"], 0, P.bottom), "1", P.bottom),
               (172.0, translate(sh_scale(g["top"], 1, -1, origin=(0, 0)), 0, P.top), "2", P.top_part))
    for cx, geom, item, hgt in printed:
        T = Q(cx)
        d.path(polygon_path(geom, T), "vis", extra=fill(H_["cap" if item == "1" else "grip"]) + ' fill-rule="evenodd"')
        d.line((cx - xp * S - 6, bed_y), (cx + xp * S + 6, bed_y), "vis")
        for k in range(14):
            x0_ = cx - xp * S - 6 + k * (2 * xp * S + 12) / 14
            d.line((x0_, bed_y), (x0_ - 1.5, bed_y + 1.5), "thin")
        d.dim_linear(T(xp, 0.0), T(xp, hgt), "y", cx + xp * S + 6, fmt(hgt), outside=hgt * S < 6.0,
                     shift=-(hgt * S / 2 + 4.5) if hgt * S < 6.0 else 0.0)
        d.text((cx - xp * S - 4, bed_y - 2.0), item, 2.6, anchor="end", weight="bold")
    d.text((72.0, bed_y + 5.2), "BOTTOM PLATE (1): BACK FACE ON THE BED, CAVITY UP", 2.3)
    d.text((172.0, bed_y + 5.2), "TOP PLATE (2): BACK FACE ON THE BED, TEETH UP", 2.3)
    view_label(d, 122.0, bed_y - 21.0, "AS PRINTED", "SCALE 1:3 · SECTION X–X OF EACH PLATE · NO SUPPORTS")

    # ---- hardware and print settings
    tx, ty = 225.0, 198.0
    widths = (9.0, 76.0, 10.0)
    rows = [("ITEM", "PART (QUANTITIES FOR ONE MOULD)", "QTY"),
            ("1", "Bottom plate, mould_<paddle>_bottom.stl", "1"),
            ("2", "Top plate, mould_<paddle>_top.stl", "1"),
            ("3", f"Parallel pin Ø{fmt(P.dowel_d)} h8 × {fmt(P.pin_len)} (ISO 2338), bonded in (2)", str(len(lay_e.dowels))),
            ("4", f"Platen, aluminium, {PLATEN} (both moulds)", "2"),
            ("5", f"Steel box bar {BARS} × 400, with an F-clamp", "6")]
    yy = ty
    for i, row in enumerate(rows):
        xx = tx
        for w, val in zip(widths, row):
            cell(d, xx, yy, w, 5.0, "", val, size=2.1, weight="bold" if i == 0 else "normal",
                 anchor="middle" if w < 12 else "start")
            xx += w
        yy += 5.0
    d.text((tx, ty - 2.5), "MOULD HARDWARE", 3.0, anchor="start", weight="bold")
    bed = "250 × 310"
    pr = (report or {}).get("printed") or {}
    if pr.get("plates"):
        b = max((v["min_bed_mm"] for v in pr["plates"].values()), key=lambda s: s[0] * s[1])
        bed = f"{b[0]} × {b[1]}"
    sx, sw = tx + sum(widths) + 3.0, (30.0, 52.0)
    srows = [("SETTING", "VALUE"), ("Material", "PLA (warm cure: PETG, ASA, PA-CF)"), ("Nozzle, layer", "0.4 mm, 0.12–0.16 mm"),
             ("Walls, skins", "≥ 5 walls, ≥ 6 top / bottom layers"), ("Infill", "≥ 40 % gyroid"),
             ("Supports", f"None · bed ≥ {bed}")]
    yy = ty
    for i, row in enumerate(srows):
        xx = sx
        for w, val in zip(sw, row):
            cell(d, xx, yy, w, 5.0, "", val, size=2.1, weight="bold" if i == 0 else "normal", anchor="start")
            xx += w
        yy += 5.0
    d.text((sx, ty - 2.5), "PRINT SETTINGS", 3.0, anchor="start", weight="bold")

    # ---- notes + title block
    notes_block(d, 28.0, 198.0, print_notes(outlines, report), size=2.05, lead=2.95)
    title_block(d, 225.0, 236.0, o_e.spec, f"ONE TWO-PART MOULD FOR EACH PADDLE · EACH PLATE {fmt(P.bottom)} OVERALL "
                f"· CLOSED {fmt(P.height)} · {fmt(ex1 - ex0, 1)} / {fmt(hx1 - hx0, 1)} × {fmt(ey1 - ey0, 1)} mm",
                "1:3, 1:2, 2:1", "1 / 1", "A3",
                title="RIB SUPPORT MOULDS – 3-D PRINTED", drawing_no=PRINT_NO, material="PLA / PETG (NOTE 6)")
    return d
