"""Telescoping fender / number-plate extender v15: ONE print-in-place piece.

* A, B and C are printed together, nested and closed, standing upright on their bottom end.
  Every sliding gap is vertical in the printer, so nothing has to bridge a gap. 0.45 mm gap all round.
* Nested rectangular tubes: A is a tube, B is a tube inside A, C is a channel inside B.
  Only 19.8 mm deep (v14 was 36 mm).
* Captive: a printed tab on B runs in a groove inside A's side walls (and C in B), so the plates
  can't come apart, and they stop at closed / B out / full.
* Lock: 4 x M5x12, 2 per side, cutting their own thread into 4.2 mm pilot holes (inserts can't be fitted
  once the plates are printed nested).
* Bike: 2 x M6 round holes in A. Number plate: 2 x M6 slots in C (spacing 20 to 40 mm).
Axes (model): X across, Y along the length (0 = top of A, + = down), Z thickness (0 = bike side).
"""
import cadquery as cq
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
GAP = 0.45                       # print-in-place gap, all round
T = 2.5                          # front / back walls
CLR_D, CB_D, ACCESS_D, PILOT_D = 5.5, 10.0, 12.0, 4.2
SEAT = 4.0
SCREW_L = 12.0

# ---- thickness stack (Z) ----
A_Z0, A_Z1 = 0.0, 19.8
B_Z0, B_Z1 = A_Z0 + T + GAP, A_Z1 - T - GAP              # 2.95 .. 16.85
C_Z0, C_Z1 = B_Z0 + T + GAP, B_Z1 - T - GAP              # 5.9 .. 13.9
SCREW_Z = (C_Z0 + C_Z1) / 2                              # 9.9
D = A_Z1

# ---- lengths ----
A_L = 148.0
B_CLOSED_Y, B_TRAVEL, B_L = 26.0, 82.0, 122.0
C_IN_B, C_TRAVEL = 4.0, 81.0
C_L = B_L - C_IN_B                                        # 118

# ---- widths (half widths) ----
C_HALF, C_STRAIGHT, C_BOT_HALF, C_RAIL, C_CHAMF, C_END = 44.0, 44.0, 35.0, 9.0, 6.0, 4.0
B_IN = C_HALF + GAP                                       # 44.45 B's straight channel
B_HALF, B_STRAIGHT, B_BOT_HALF = B_IN + 10.0, 46.0, B_IN + 8.0
A_IN = B_HALF + GAP                                       # 54.9
A_TOP_HALF, A_STRAIGHT, A_BOT_HALF = 75.0, 55.0, 64.0
MOUNT_X, MOUNT_Y, MOUNT_D, BOSS_D = 55.0, 13.0, 6.6, 22.0

# ---- locks ----
B_PILOT, C_PILOT = 28.0, 8.0
A_BHOLES = [B_CLOSED_Y + B_PILOT, B_CLOSED_Y + B_TRAVEL + B_PILOT]                 # 54 / 136
B_CHOLES = [C_IN_B + C_PILOT, C_IN_B + C_TRAVEL + C_PILOT]                         # 12 / 93
A_ACCESS = [B_CLOSED_Y + B_CHOLES[0], B_CLOSED_Y + B_TRAVEL + B_CHOLES[0]]         # 38 / 120

# ---- captive tab / groove ----
TAB_Y0, TAB_Y1, TAB_OUT, TAB_H = 0.5, 5.5, 1.05, 3.0     # on the inner part, its local Y
GROOVE_DEPTH, GROOVE_H, OVER = 1.5, 4.0, 1.0

# ---- number plate ----
PLATE_Y, SLOT_X0, SLOT_X1, PLATE_D = 100.0, 10.0, 20.0, 6.5


def lerp(y, y0, y1, a, b):
    if y <= y0: return a
    return a + (b - a) * (min(y, y1) - y0) / (y1 - y0)

def a_half(y): return lerp(y, A_STRAIGHT, A_L, A_TOP_HALF, A_BOT_HALF)
def b_half(y): return lerp(y, B_STRAIGHT, B_L, B_HALF, B_BOT_HALF)
def c_half(y): return lerp(y, C_STRAIGHT, C_L, C_HALF, C_BOT_HALF)

def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1)
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def xcyl(d, xa, xb, y, z):
    x0, x1 = min(xa, xb), max(xa, xb)
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)

def zcyl(d, x, y, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

def prism(pts, z0, z1):
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))

def sym(right):
    return [(x, y) for x, y in right] + [(-x, y) for x, y in reversed(right)]

def tab(side, x_face, y0, y1, z):
    """printed stop tab sticking out of a side wall: 45-degree ends so it prints and rides over holes"""
    s = side
    pts = [(y0, 0), (y1, 0), (y1 - TAB_OUT, TAB_OUT), (y0 + TAB_OUT, TAB_OUT)]       # (y, outward)
    prof = cq.Workplane("XY").polyline([(s * (x_face + o - (0.01 if o == 0 else 0)), y) for y, o in pts]).close()
    return prof.extrude(TAB_H).translate((0, 0, z - TAB_H / 2))

def screw_hole(part, side, y, x_out, x_in):
    s = side
    part = part.cut(xcyl(CLR_D, s * (x_in - 1), s * (x_out + 1), y, SCREW_Z))
    if x_out - x_in > SEAT + 0.05:
        part = part.cut(xcyl(CB_D, s * (x_in + SEAT), s * (x_out + 1), y, SCREW_Z))
    return part


def plate_a():
    outer = prism(sym([(A_TOP_HALF, 0), (A_TOP_HALF, A_STRAIGHT), (A_BOT_HALF, A_L)]), A_Z0, A_Z1)
    a = outer.cut(box(-A_IN, A_IN, -1, A_L + 1, A_Z0 + T, A_Z1 - T))                 # tube bore
    for s in (-1, 1):
        boss = zcyl(BOSS_D, s * MOUNT_X, MOUNT_Y, A_Z0, A_Z1).intersect(outer)
        a = a.union(boss)
    for s in (-1, 1):
        a = a.cut(zcyl(MOUNT_D, s * MOUNT_X, MOUNT_Y, -1, D + 1))
        a = a.cut(zcyl(MOUNT_D + 1.2, s * MOUNT_X, MOUNT_Y, D - 0.6, D + 1))
        for y in A_BHOLES:
            a = screw_hole(a, s, y, a_half(y), A_IN)
        for y in A_ACCESS:
            a = a.cut(xcyl(ACCESS_D, s * (A_IN - 1), s * (A_TOP_HALF + 1), y, SCREW_Z))
        g0 = B_CLOSED_Y + TAB_Y0 - OVER
        g1 = B_CLOSED_Y + B_TRAVEL + TAB_Y1 + OVER
        a = a.cut(box(s * (A_IN - 0.5), s * (A_IN + GROOVE_DEPTH), g0, g1, SCREW_Z - GROOVE_H / 2, SCREW_Z + GROOVE_H / 2))
    return a


def plate_b():
    outer = prism(sym([(B_HALF, 0), (B_HALF, B_STRAIGHT), (B_BOT_HALF, B_L)]), B_Z0, B_Z1)
    b = outer.cut(box(-B_IN, B_IN, -1, B_L + 1, B_Z0 + T, B_Z1 - T))
    for s in (-1, 1):
        b = b.union(tab(s, B_HALF, TAB_Y0, TAB_Y1, SCREW_Z))
        b = b.cut(xcyl(PILOT_D, s * (B_HALF - 9.0), s * (B_HALF + 2), B_PILOT, SCREW_Z))
        for y in B_CHOLES:
            b = screw_hole(b, s, y, b_half(y), B_IN)
        g0 = C_IN_B + TAB_Y0 - OVER
        g1 = C_IN_B + C_TRAVEL + TAB_Y1 + OVER
        b = b.cut(box(s * (B_IN - 0.5), s * (B_IN + GROOVE_DEPTH), g0, g1, SCREW_Z - GROOVE_H / 2, SCREW_Z + GROOVE_H / 2))
    return b


def plate_c():
    yc = C_L - C_CHAMF
    out = sym([(C_HALF, 0), (C_HALF, C_STRAIGHT), (C_BOT_HALF, yc), (C_BOT_HALF - C_CHAMF, C_L)])
    c = prism(out, C_Z0, C_Z1)
    r = C_RAIL
    pocket = sym([(C_HALF - r, -1), (C_HALF - r, C_STRAIGHT), (C_BOT_HALF - r, C_L - C_END)])
    c = c.cut(prism(pocket, C_Z0 - 1, C_Z1 - T))
    c = c.union(box(-1.25, 1.25, 0, C_L - 1, C_Z0, C_Z1).intersect(prism(out, C_Z0, C_Z1)))   # centre rib
    for s in (-1, 1):
        c = c.union(tab(s, C_HALF, TAB_Y0, TAB_Y1, SCREW_Z))
        c = c.cut(xcyl(PILOT_D, s * (C_HALF - 8.2), s * (C_HALF + 2), C_PILOT, SCREW_Z))
        # number-plate slot (M6), runs across
        x0, x1 = s * SLOT_X0, s * SLOT_X1
        slot = zcyl(PLATE_D, x0, PLATE_Y, C_Z0 - 1, C_Z1 + 1).union(zcyl(PLATE_D, x1, PLATE_Y, C_Z0 - 1, C_Z1 + 1)) \
            .union(box(x0, x1, PLATE_Y - PLATE_D / 2, PLATE_Y + PLATE_D / 2, C_Z0 - 1, C_Z1 + 1))
        c = c.cut(slot)
    return c


STATES = {"closed": (0.0, 0.0), "b_out": (B_TRAVEL, 0.0), "full": (B_TRAVEL, C_TRAVEL)}


def screw(x_seat, side, y, length=SCREW_L):
    s = side
    return xcyl(5.0, s * x_seat, s * (x_seat - length), y, SCREW_Z).union(xcyl(8.5, s * x_seat, s * (x_seat + 5), y, SCREW_Z))


def lock_screws(state):
    db, dc = STATES[state]
    by = B_CLOSED_Y + db
    ay = A_BHOLES[0] if db == 0 else A_BHOLES[1]
    cyb = B_CHOLES[0] if dc == 0 else B_CHOLES[1]
    out = []
    for s in (-1, 1):
        out.append(("A>B", s, ay, A_IN + SEAT))
        out.append(("B>C", s, by + cyb, B_IN + SEAT))
    return out


def offsets(state):
    db, dc = STATES[state]
    by = B_CLOSED_Y + db
    return by, by + C_IN_B + dc


def assembly(state, A, B, Cc):
    by, cy = offsets(state)
    parts = {"A": A, "B": B.translate((0, by, 0)), "C": Cc.translate((0, cy, 0))}
    screws = [(n, screw(x, s, y)) for n, s, y, x in lock_screws(state)]
    return parts, screws, max(A_L, by + B_L, cy + C_L)


def contact_pads(state):
    """where the plates bear on each other at the ends of each overlap (front and back), for the FE model"""
    by, cy = offsets(state)
    pads = []
    for (y0, y1) in ((by, by + 6), (min(A_L, by + B_L) - 6, min(A_L, by + B_L))):
        pads.append(box(-B_HALF + 1, B_HALF - 1, y0, y1, B_Z1, A_Z1 - T))
        pads.append(box(-B_HALF + 1, B_HALF - 1, y0, y1, A_Z0 + T, B_Z0))
    for (y0, y1) in ((cy, cy + 6), (by + B_L - 6, by + B_L)):
        pads.append(box(-C_HALF + 1, C_HALF - 1, y0, y1, C_Z1, B_Z1 - T))
        for s in (-1, 1):
            pads.append(box(s * (C_HALF - C_RAIL + 0.5), s * (C_HALF - 0.5), y0, y1, B_Z0 + T, C_Z0))
    return pads


def vol(w):
    return sum(s.Volume() for s in w.solids().vals())


def print_orient(w):
    """model -> printer: bottom end (y = A_L) on the bed, length up; model Z -> printer Y"""
    return w.rotate((0, 0, 0), (1, 0, 0), -90).translate((0, 0, A_L))      # printer z = A_L - y


if __name__ == "__main__":
    A, B, Cc = plate_a(), plate_b(), plate_c()
    report = {}
    for name, p in (("A", A), ("B", B), ("C", Cc)):
        bb = p.val().BoundingBox()
        report["plate_" + name] = {"size_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                                   "volume_cm3": round(p.val().Volume() / 1000, 1), "valid": p.val().isValid(),
                                   "solids": len(p.solids().vals())}
    for st in STATES:
        parts, screws, length = assembly(st, A, B, Cc)
        r = {"overall_length_mm": round(length, 1)}
        n = list(parts)
        r["plate_overlap_mm3"] = {f"{n[i]}-{n[j]}": round(vol(parts[n[i]].intersect(parts[n[j]])), 3)
                                  for i in range(3) for j in range(i + 1, 3)}
        rows = []
        for (nm, s, y, xs), (_, sc) in zip(lock_screws(st), screws):
            hit = sum(vol(sc.intersect(p)) for p in parts.values())
            tube = xcyl(7.0, s * xs, s * (xs - SCREW_L), y, SCREW_Z)
            through = {k: round(vol(tube.intersect(p)), 1) for k, p in parts.items() if vol(tube.intersect(p)) > 0.01}
            face = B_HALF if nm == "A>B" else C_HALF
            rows.append({"screw": nm, "side": s, "y": y, "hits_plastic_outside_pilot_mm3": round(hit, 2), "tube_meets": through,
                         "thread_length_mm": round(face - (xs - SCREW_L), 2)})
        r["screws"] = rows
        report[st] = r
        for k, p in parts.items():
            cq.exporters.export(p, os.path.join(OUT, f"_{st}_{k}.stl"), tolerance=0.05)
        allsc = screws[0][1]
        for _, s in screws[1:]: allsc = allsc.union(s)
        cq.exporters.export(allsc, os.path.join(OUT, f"screws_{st}.stl"), tolerance=0.05)
    # the single print file: closed, nested, upright
    parts, _, _ = assembly("closed", A, B, Cc)
    one = cq.Workplane("XY").add(parts["A"].vals() + parts["B"].vals() + parts["C"].vals())
    comp = cq.Compound.makeCompound([s for w in parts.values() for s in w.solids().vals()])
    po = cq.Workplane("XY").add(comp)
    po = print_orient(po)
    cq.exporters.export(po, os.path.join(OUT, "v15_fender_print_in_place.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(cq.Workplane("XY").add(comp), os.path.join(OUT, "v15_fender_print_in_place.step"))
    json.dump(report, open(os.path.join(OUT, "check.json"), "w"), indent=1)
    print(json.dumps(report, indent=1))
