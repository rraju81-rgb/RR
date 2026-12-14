"""Telescoping fender / number-plate extender v12, rebuilt from the v11 picture.

Changes asked for:
  * twist pins and R-clips removed
  * screw locks on the sides where the plates overlap (M5 screws into heat-set inserts)
  * top mounting holes: plain round M6 holes (6.6 mm) instead of keyholes

Axes: X across, Y along the length (0 = top of plate A, + = down/rearward),
Z through the thickness (0 = bike side, + = the side you see).
"""
import cadquery as cq
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

C = 0.3            # sliding clearance per side
# ---------------- plate A (bolted to the bike) ----------------
A_W, A_L, A_D = 150.0, 148.0, 26.0
A_WALL, A_FACE, A_LIP_T, LIP_IN = 4.0, 3.0, 2.5, 4.0
MOUNT_X, MOUNT_Y, MOUNT_D, BOSS_D = 55.0, 15.0, 6.6, 16.0   # M6 clearance
STOP_Y0, STOP_Y1 = 27.0, 30.0                               # cross rib = B top stop
SCREW_Z = 12.5                                               # all lock screws on this line
A_SCREW_Y, A_ACCESS_Y = 140.0, 127.5
CLR_D, ACCESS_D, INSERT_D, INSERT_DEPTH = 5.5, 12.0, 6.4, 7.5

# ---------------- plate B (middle) ----------------
B_W = A_W - 2 * A_WALL - 2 * C
B_Z0, B_Z1 = A_LIP_T + 0.4, A_D - A_FACE - 0.4
B_RAIL, B_FACE, B_LIP_T = 9.0, 3.0, 2.5
B_L, B_TOPWALL = 116.5, 3.5
B_CLOSED_Y, B_TRAVEL = 31.5, 82.0
B_INS = [A_SCREW_Y - (B_CLOSED_Y + B_TRAVEL), A_SCREW_Y - B_CLOSED_Y]   # 26.5, 108.5
B_HOLE_Y = A_ACCESS_Y - B_CLOSED_Y                                       # 96.0

# ---------------- plate C (end) ----------------
C_W = B_W - 2 * B_RAIL - 2 * C
C_Z0, C_Z1 = B_Z0 + B_LIP_T + 0.4, B_Z1 - B_FACE - 0.4
C_RAIL, C_FACE = 9.0, 3.0
C_IN_B, C_L, C_TRAVEL = 4.0, B_L - 4.0, 81.0
C_INS = [B_HOLE_Y - (C_IN_B + C_TRAVEL), B_HOLE_Y - C_IN_B]               # 11.0, 92.0
CHAMF_Y, CHAMF_X = 100.0, 22.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def xcyl(d, x0, x1, y, z):
    """cylinder along X from x0 to x1"""
    return (cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0))


def zcyl(d, x, y, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def keyhole(x, y, z0, z1):
    big = zcyl(10, x, y, z0, z1)
    small = zcyl(5.2, x, y - 8, z0, z1)
    slot = box(x - 2.6, x + 2.6, y - 8, y, z0, z1)
    return big.union(small).union(slot)


def plate_a():
    h = A_W / 2
    a = box(-h, h, 0, A_L, A_D - A_FACE, A_D)                       # face
    for s in (-1, 1):
        x_out, x_in = s * h, s * (h - A_WALL)
        a = a.union(box(min(x_out, x_in), max(x_out, x_in), 0, A_L, 0, A_D))        # wall
        xl = s * (h - A_WALL - LIP_IN)
        a = a.union(box(min(x_in, xl), max(x_in, xl), 0, A_L, 0, A_LIP_T))         # return lip
        a = a.union(zcyl(BOSS_D, s * MOUNT_X, MOUNT_Y, 0, A_D))                    # mount boss
    a = a.union(box(-h, h, 0, 4, 0, A_D))                                           # top end wall
    a = a.union(box(-h, h, STOP_Y0, STOP_Y1, 0, A_D))                               # stop rib
    for s in (-1, 1):
        a = a.cut(zcyl(MOUNT_D, s * MOUNT_X, MOUNT_Y, -1, A_D + 1))                # M6 round hole
        a = a.cut(zcyl(MOUNT_D + 1.2, s * MOUNT_X, MOUNT_Y, A_D - 0.6, A_D + 1))   # small lead-in
        xs = (s * h - s * (A_WALL + 1), s * h + s * 1)
        a = a.cut(xcyl(CLR_D, min(xs), max(xs), A_SCREW_Y, SCREW_Z))               # lock screw hole
        a = a.cut(xcyl(ACCESS_D, min(xs), max(xs), A_ACCESS_Y, SCREW_Z))           # access for C screw
    return a


def plate_b():
    h = B_W / 2
    b = box(-h, h, 0, B_L, B_Z1 - B_FACE, B_Z1)
    b = b.union(box(-h, h, 0, B_TOPWALL, B_Z0, B_Z1))
    for s in (-1, 1):
        xo, xi = s * h, s * (h - B_RAIL)
        b = b.union(box(min(xo, xi), max(xo, xi), 0, B_L, B_Z0, B_Z1))
        xl = s * (h - B_RAIL - LIP_IN)
        b = b.union(box(min(xi, xl), max(xi, xl), 0, B_L, B_Z0, B_Z0 + B_LIP_T))
    for s in (-1, 1):
        for y in B_INS:   # blind insert holes from the outside face
            xs = (s * h + s * 1, s * (h - INSERT_DEPTH))
            b = b.cut(xcyl(INSERT_D, min(xs), max(xs), y, SCREW_Z))
        xs = (s * h + s * 1, s * (h - B_RAIL - 1))
        b = b.cut(xcyl(CLR_D, min(xs), max(xs), B_HOLE_Y, SCREW_Z))               # through, for C screw
        b = b.cut(keyhole(s * 28, 100, B_Z1 - B_FACE - 1, B_Z1 + 1))
    return b


def plate_c():
    h = C_W / 2
    prof = (cq.Workplane("XY").polyline([(-h, 0), (h, 0), (h, CHAMF_Y), (h - CHAMF_X, C_L),
                                         (-h + CHAMF_X, C_L), (-h, CHAMF_Y)]).close())
    outline = prof.extrude(C_Z1 - C_Z0).translate((0, 0, C_Z0))
    c = box(-h, h, 0, C_L, C_Z1 - C_FACE, C_Z1)
    for s in (-1, 1):
        xo, xi = s * h, s * (h - C_RAIL)
        c = c.union(box(min(xo, xi), max(xo, xi), 0, C_L, C_Z0, C_Z1))
    c = c.union(box(-2, 2, 0, C_L, C_Z0, C_Z1))                                    # centre rib
    c = c.intersect(outline)
    for s in (-1, 1):
        for y in C_INS:
            xs = (s * h + s * 1, s * (h - INSERT_DEPTH))
            c = c.cut(xcyl(INSERT_D, min(xs), max(xs), y, SCREW_Z))
        c = c.cut(keyhole(s * 28, 100, C_Z1 - C_FACE - 1, C_Z1 + 1))
    return c


def screw(length, x_head_face, side, y):
    """M5 socket head: head outside x_head_face, shank going inward"""
    s = side
    shank = xcyl(5.0, min(x_head_face, x_head_face - s * length), max(x_head_face, x_head_face - s * length), y, SCREW_Z)
    head = xcyl(8.5, min(x_head_face, x_head_face + s * 5), max(x_head_face, x_head_face + s * 5), y, SCREW_Z)
    return shank.union(head)


STATES = {"closed": (0.0, 0.0), "b_out": (B_TRAVEL, 0.0), "full": (B_TRAVEL, C_TRAVEL)}


def assembly(state, A, B, Cc):
    db, dc = STATES[state]
    by = B_CLOSED_Y + db
    cy = by + C_IN_B + dc
    parts = {"A": A, "B": B.translate((0, by, 0)), "C": Cc.translate((0, cy, 0))}
    screws = []
    for s in (-1, 1):
        screws.append(("M5x10", screw(10, s * A_W / 2, s, A_SCREW_Y)))
        # C screw: head on B rail face, at B_HOLE_Y in B coords
        screws.append(("M5x16", screw(16, s * B_W / 2, s, by + B_HOLE_Y)))
    length = max(A_L, by + B_L, cy + C_L)
    return parts, screws, length


if __name__ == "__main__":
    A, B, Cc = plate_a(), plate_b(), plate_c()
    report = {}
    # print-ready STLs, face down on the bed
    for name, p, ztop in (("plate_A", A, A_D), ("plate_B", B, B_Z1), ("plate_C", Cc, C_Z1)):
        flipped = p.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, ztop))
        cq.exporters.export(flipped, os.path.join(OUT, f"v12_{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(p, os.path.join(OUT, f"v12_{name}.step"))
        bb = p.val().BoundingBox()
        report[name] = {"size_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                        "volume_cm3": round(p.val().Volume() / 1000, 1), "valid": p.val().isValid()}
    for st in STATES:
        parts, screws, length = assembly(st, A, B, Cc)
        r = {"overall_length_mm": round(length, 1)}
        names = list(parts)
        clash = {}
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                v = parts[names[i]].intersect(parts[names[j]])
                clash[names[i] + "-" + names[j]] = round(sum(s.Volume() for s in v.solids().vals()), 3)
        r["plate_overlap_mm3"] = clash
        # screws: shank must hit nothing but holes; check shank vs plates (inserts are 6.4 holes, shank 5)
        sc = []
        for nm, s in screws:
            hit = 0.0
            for pn, p in parts.items():
                v = s.intersect(p)
                hit += sum(x.Volume() for x in v.solids().vals())
            sc.append(round(hit, 3))
        r["screw_vs_plate_mm3"] = sc
        report[st] = r
        asm = parts["A"].union(parts["B"]).union(parts["C"])
        cq.exporters.export(asm, os.path.join(OUT, f"assembly_{st}.stl"), tolerance=0.05)
        allsc = screws[0][1]
        for _, s in screws[1:]:
            allsc = allsc.union(s)
        cq.exporters.export(allsc, os.path.join(OUT, f"screws_{st}.stl"), tolerance=0.05)
        for k, p in parts.items():
            cq.exporters.export(p, os.path.join(OUT, f"_{st}_{k}.stl"), tolerance=0.05)
    json.dump(report, open(os.path.join(OUT, "check.json"), "w"), indent=1)
    print(json.dumps(report, indent=1))
