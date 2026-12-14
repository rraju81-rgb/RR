"""Telescoping fender / number-plate extender v14 (v13 stiffened).

v14 vs v13: 36 mm deep (was 26), 4 mm faces and 5 mm x 5 mm lips (were 3 / 2.5 x 4), 8 mm walls at A's bottom end (were 4),
longer straight guided overlaps (40 / 37 mm at full, were 34.5 / 34), M6 bosses 22 mm
for 20 mm washers, no keyholes.


v12 plus a tapered outline (the user's green lines): each plate narrows toward the
bottom, so the whole part narrows as it slides open.
  * The sliding channels and rails stay straight inside (a tapered slide would jam).
    Each plate has a 40 mm straight section at its top, where it is guided; only the
    outside narrows below that.
  * Each plate has one insert per side. Plate A has two screw holes per side and
    plate B has two, so every position is locked by 4 identical M5 x 10 screws.
  * Top mounting holes: round 6.6 mm for M6.

Axes: X across, Y along the length (0 = top of A, + = down/rearward),
Z through the thickness (0 = bike side, + = the side you see).
"""
import cadquery as cq
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
C = 0.3                       # sliding clearance per side
SCREW_Z = 19.0
CLR_D, CB_D, ACCESS_D, INSERT_D, INSERT_DEPTH = 5.5, 10.0, 12.0, 6.4, 7.5
SEAT = 4.0                    # wall left under every screw head

# ---- plate A: bolted to the bike ----
A_L, A_D, A_FACE, A_LIP_T, LIP_IN = 148.0, 36.0, 4.0, 5.0, 5.0
A_TOP_HALF, A_BOT_HALF, A_STRAIGHT = 75.0, 70.0, 55.0
A_IN = 62.0                                    # half width of A's straight channel
MOUNT_X, MOUNT_Y, MOUNT_D, BOSS_D = 55.0, 13.0, 6.6, 22.0
STOP_Y0, STOP_Y1 = 21.5, 24.5

# ---- plate B ----
B_HALF = A_IN - C                               # 61.7 (straight part)
B_BOT_HALF, B_STRAIGHT = 58.0, 46.0
B_IN = 51.5                                     # half width of B's straight channel
B_Z0, B_Z1 = A_LIP_T + 0.4, A_D - A_FACE - 0.4
B_FACE, B_LIP_T, B_L, B_TOPWALL = 4.0, 5.0, 122.0, 3.5
B_CLOSED_Y, B_TRAVEL = 26.0, 82.0

# ---- plate C ----
C_HALF = B_IN - C                               # 51.2
C_BOT_HALF, C_STRAIGHT, C_RAIL, C_CHAMF = 32.0, 44.0, 9.0, 8.0
C_Z0, C_Z1 = B_Z0 + B_LIP_T + 0.4, B_Z1 - B_FACE - 0.4
C_FACE, C_IN_B, C_TRAVEL = 4.0, 4.0, 81.0
C_L = B_L - C_IN_B

# ---- lock positions ----
B_INS = 28.0                                    # B insert (B coords)
C_INS = 8.0                                     # C insert (C coords)
A_BHOLES = [B_CLOSED_Y + B_INS, B_CLOSED_Y + B_TRAVEL + B_INS]          # 59.5 closed / 141.5 out
B_CHOLES = [C_IN_B + C_INS, C_IN_B + C_TRAVEL + C_INS]                  # 12 closed+B out / 93 full
A_ACCESS = [B_CLOSED_Y + B_CHOLES[0], B_CLOSED_Y + B_TRAVEL + B_CHOLES[0]]  # 43.5 closed / 125.5 B out


def lerp(y, y0, y1, a, b):
    if y <= y0: return a
    return a + (b - a) * (min(y, y1) - y0) / (y1 - y0)

def a_half(y): return lerp(y, A_STRAIGHT, A_L, A_TOP_HALF, A_BOT_HALF)
def b_half(y): return lerp(y, B_STRAIGHT, B_L, B_HALF, B_BOT_HALF)
def c_half(y): return lerp(y, C_STRAIGHT, C_L, C_HALF, C_BOT_HALF)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def xcyl(d, xa, xb, y, z):
    x0, x1 = min(xa, xb), max(xa, xb)
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)

def zcyl(d, x, y, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

def prism(pts, z0, z1):
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))

def sym(right):            # right-hand outline points (top to bottom) -> closed symmetric polygon
    return [(x, y) for x, y in right] + [(-x, y) for x, y in reversed(right)]

def keyhole(x, y, z0, z1):
    return zcyl(10, x, y, z0, z1).union(zcyl(5.2, x, y - 8, z0, z1)).union(box(x - 2.6, x + 2.6, y - 8, y, z0, z1))

def screw_hole(part, side, y, x_out, x_in):
    """5.5 clearance through the wall, 10 mm counterbore from outside leaving SEAT mm"""
    s = side
    part = part.cut(xcyl(CLR_D, s * (x_in - 1), s * (x_out + 1), y, SCREW_Z))
    if x_out - x_in > SEAT + 0.05:
        part = part.cut(xcyl(CB_D, s * (x_in + SEAT), s * (x_out + 1), y, SCREW_Z))
    return part


def plate_a():
    pts = sym([(A_TOP_HALF, 0), (A_TOP_HALF, A_STRAIGHT), (A_BOT_HALF, A_L)])
    a = prism(pts, 0, A_D)
    a = a.cut(box(-A_IN, A_IN, 4, A_L + 1, -1, A_D - A_FACE))                    # straight channel
    for s in (-1, 1):
        a = a.union(box(min(s * A_IN, s * (A_IN - LIP_IN)), max(s * A_IN, s * (A_IN - LIP_IN)), 0, A_L, 0, A_LIP_T))
        a = a.union(zcyl(BOSS_D, s * MOUNT_X, MOUNT_Y, 0, A_D))
    a = a.union(box(-A_IN, A_IN, STOP_Y0, STOP_Y1, 0, A_D))
    for s in (-1, 1):
        a = a.cut(zcyl(MOUNT_D, s * MOUNT_X, MOUNT_Y, -1, A_D + 1))               # round M6 hole
        a = a.cut(zcyl(MOUNT_D + 1.2, s * MOUNT_X, MOUNT_Y, A_D - 0.6, A_D + 1))
        for y in A_BHOLES:
            a = screw_hole(a, s, y, a_half(y), A_IN)
        for y in A_ACCESS:
            a = a.cut(xcyl(ACCESS_D, s * (A_IN - 1), s * (A_TOP_HALF + 1), y, SCREW_Z))
    return a


def plate_b():
    pts = sym([(B_HALF, 0), (B_HALF, B_STRAIGHT), (B_BOT_HALF, B_L)])
    b = prism(pts, B_Z0, B_Z1)
    b = b.cut(box(-B_IN, B_IN, B_TOPWALL, B_L + 1, B_Z0 - 1, B_Z1 - B_FACE))
    for s in (-1, 1):
        b = b.union(box(min(s * B_IN, s * (B_IN - LIP_IN)), max(s * B_IN, s * (B_IN - LIP_IN)), 0, B_L, B_Z0, B_Z0 + B_LIP_T))
    for s in (-1, 1):
        b = b.cut(xcyl(INSERT_D, s * (B_HALF - INSERT_DEPTH), s * (B_HALF + 1), B_INS, SCREW_Z))
        for y in B_CHOLES:
            b = screw_hole(b, s, y, b_half(y), B_IN)
    return b


def plate_c():
    yc = C_L - C_CHAMF
    out = sym([(C_HALF, 0), (C_HALF, C_STRAIGHT), (C_BOT_HALF, yc), (C_BOT_HALF - C_CHAMF, C_L)])
    c = prism(out, C_Z0, C_Z1)
    r = C_RAIL
    pocket = sym([(C_HALF - r, -1), (C_HALF - r, C_STRAIGHT), (C_BOT_HALF - r, C_L - 6)])
    c = c.cut(prism(pocket, C_Z0 - 1, C_Z1 - C_FACE))
    c = c.union(box(-2, 2, 0, C_L - 1, C_Z0, C_Z1).intersect(prism(out, C_Z0, C_Z1)))   # centre rib
    for s in (-1, 1):
        c = c.cut(xcyl(INSERT_D, s * (C_HALF - INSERT_DEPTH), s * (C_HALF + 1), C_INS, SCREW_Z))
    return c


STATES = {"closed": (0.0, 0.0), "b_out": (B_TRAVEL, 0.0), "full": (B_TRAVEL, C_TRAVEL)}


def screw(x_seat, side, y, length=10.0):
    s = side
    shank = xcyl(5.0, s * x_seat, s * (x_seat - length), y, SCREW_Z)
    head = xcyl(8.5, s * x_seat, s * (x_seat + 5), y, SCREW_Z)
    return shank.union(head)


def lock_screws(state):
    """(name, y, seat x, target) for the 4 screws used in a state"""
    db, dc = STATES[state]
    by = B_CLOSED_Y + db
    ay = A_BHOLES[0] if db == 0 else A_BHOLES[1]
    cy_b = B_CHOLES[0] if dc == 0 else B_CHOLES[1]
    out = []
    for s in (-1, 1):
        out.append(("A>B", s, ay, A_IN + SEAT))
        out.append(("B>C", s, by + cy_b, B_IN + SEAT))
    return out


def assembly(state, A, B, Cc):
    db, dc = STATES[state]
    by = B_CLOSED_Y + db
    cy = by + C_IN_B + dc
    parts = {"A": A, "B": B.translate((0, by, 0)), "C": Cc.translate((0, cy, 0))}
    screws = [(n, screw(x, s, y)) for n, s, y, x in lock_screws(state)]
    return parts, screws, max(A_L, by + B_L, cy + C_L)


def vol(w):
    return sum(s.Volume() for s in w.solids().vals())


if __name__ == "__main__":
    A, B, Cc = plate_a(), plate_b(), plate_c()
    report = {}
    for name, p, ztop in (("plate_A", A, A_D), ("plate_B", B, B_Z1), ("plate_C", Cc, C_Z1)):
        flipped = p.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, ztop))
        cq.exporters.export(flipped, os.path.join(OUT, f"v14_{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(p, os.path.join(OUT, f"v14_{name}.step"))
        bb = p.val().BoundingBox()
        report[name] = {"size_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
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
            tube = xcyl(7.0, s * xs, s * (xs - 10), y, SCREW_Z)
            through = {k: round(vol(tube.intersect(p)), 1) for k, p in parts.items() if vol(tube.intersect(p)) > 0.01}
            tgt_face = B_HALF if nm == "A>B" else C_HALF
            depth = tgt_face - (xs - 10)
            rows.append({"screw": nm, "side": s, "y": y, "hits_plastic_mm3": round(hit, 3), "tube_meets": through,
                         "into_insert_mm": round(depth, 2), "spare_hole_depth_mm": round(INSERT_DEPTH - depth, 2)})
        r["screws"] = rows
        report[st] = r
        for k, p in parts.items():
            cq.exporters.export(p, os.path.join(OUT, f"_{st}_{k}.stl"), tolerance=0.05)
        allsc = screws[0][1]
        for _, s in screws[1:]: allsc = allsc.union(s)
        cq.exporters.export(allsc, os.path.join(OUT, f"screws_{st}.stl"), tolerance=0.05)
    json.dump(report, open(os.path.join(OUT, "check.json"), "w"), indent=1)
    print(json.dumps(report, indent=1))
