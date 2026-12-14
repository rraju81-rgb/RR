"""Positive check: which plates each lock screw actually passes through, and how far it reaches into the insert."""
from build import *
A, B, Cc = plate_a(), plate_b(), plate_c()
out = {}
for st in STATES:
    parts, screws, _ = assembly(st, A, B, Cc)
    db, dc = STATES[st]; by = B_CLOSED_Y + db
    rows = []
    for (nm, s), (y, xface, L) in zip(screws, [(A_SCREW_Y, A_W/2, 10), (by + B_HOLE_Y, B_W/2, 16)] * 2):
        fat = xcyl(7.0, xface - L, xface, y, SCREW_Z)      # 7 mm tube: touches material around 5.5/6.4 holes
        passes = {}
        for pn, p in parts.items():
            v = sum(x.Volume() for x in fat.intersect(p).solids().vals())
            if v > 0.01: passes[pn] = round(v, 1)
        tip = xface - L
        target = "B" if nm == "M5x10" else "C"
        face = B_W/2 if target == "B" else C_W/2
        rows.append({"screw": nm, "y": y, "goes_through": passes, "into_" + target + "_mm": round(face - tip, 2),
                     "left_in_hole_mm": round(INSERT_DEPTH - (face - tip), 2)})
    out[st] = rows[:2]
import json; print(json.dumps(out, indent=1))
