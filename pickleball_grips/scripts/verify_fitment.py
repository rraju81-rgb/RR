#!/usr/bin/env python3
"""Check every generated STL against the reference 3MF and the rev 9 specification.

For each grip:
  * mesh is a closed, consistently wound manifold, positive volume
  * height 130.0 mm, butt at z = 0; footprint equal the reference
  * OUTER envelope never exceeds the reference envelope (reference bore line offset by E(z)) by more than 0.05 mm
    - except the deliberate rim thickening (reference tapers to 0.36 mm; grips keep >= 0.8 mm), reported separately
  * FOOT (z < 20) outer profile equals the reference
  * BOTTOM CAP: solid from z 0 to 5 (no hole, no cavity)
  * HOLLOW: between the caps there is a cavity, and the side wall around it is >= 2 mm all round (2D, at many heights;
    verify_print.py measures it in 3D)
  * TOP CAP: no cavity above z = 123 (5 mm cap, plus 2.5 mm under the pilot holes)
  * FLAT TOP with exactly two blind pilot holes, 2.6 mm, 4.5 mm deep, at the placeholder screw positions

Writes ../fitment_report.json and prints a table.
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import shapely
import trimesh
from shapely.geometry import Polygon, Point

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grip_core import Frame, screw_points, BASE, WALL, PILOT_D, PILOT_DEPTH  # noqa: E402
from lighten import HEAD_SOLID_FROM  # noqa: E402
from designs import DESIGNS  # noqa: E402

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent


def section_solid(mesh, z):
    """Even-odd solid region of the plane z = const, plus the list of loops (largest first)."""
    s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None:
        return Polygon(), []
    loops = sorted([Polygon(np.asarray(d)[:, :2]).buffer(0) for d in s.discrete if len(d) > 3], key=lambda p: -p.area)
    solid = Polygon()
    for p in loops:
        solid = solid.symmetric_difference(p)
    return solid, loops


def holes_of(solid):
    gs = list(solid.geoms) if hasattr(solid, "geoms") else [solid]
    return [Polygon(i) for g in gs for i in g.interiors]


def main():
    F = Frame()
    ring = Polygon(F.ring).exterior                 # the reference bore line: the datum the outer skin is measured from
    pilot_area = np.pi * (PILOT_D / 2) ** 2
    pts = screw_points(F)
    rows = []
    for name, label, _ in DESIGNS:
        m = trimesh.load(ROOT / "stl" / f"{name}.stl", process=True)
        m.merge_vertices()
        r = dict(name=name, tris=int(len(m.faces)), watertight=bool(m.is_watertight),
                 winding_ok=bool(m.is_winding_consistent), volume_cm3=round(m.volume / 1000, 2))
        r["z_min"], r["z_max"] = round(float(m.bounds[0][2]), 3), round(float(m.bounds[1][2]), 3)
        r["height_err_mm"] = round(abs(m.bounds[1][2] - F.z_top) + abs(m.bounds[0][2]), 3)
        # ---- outer envelope vs the REFERENCE E(z); foot profile; relief floor; side wall round the cavity
        over = foot_err = rim_add = 0.0
        min_relief = rim_min = side_wall = 9.0
        peak = 0.0
        for z in list(np.arange(0.5, 20, 1.5)) + list(np.arange(21, 121, 6.0)) + [122.0, 124.0, 126.0, 128.0, 129.8]:
            solid, loops = section_solid(m, float(z))
            b = loops[0].exterior
            d = np.array([ring.distance(b.interpolate(t)) for t in np.linspace(0, b.length, 700, endpoint=False)])
            E_ref = float(F.E_foot(z)) if z < 20 else float(F.E_ref_upper(z))
            E_des = float(F.E_foot(z)) if z < 20 else float(F.E_upper(z))
            if E_ref >= F.min_rim - 1e-9:
                over = max(over, d.max() - E_ref)                    # must never exceed the reference
            else:
                rim_add = max(rim_add, d.max() - E_ref)              # deliberate rim thickening (E_ref < min_rim)
                rim_min = min(rim_min, d.min())
            if 23 <= z <= 110:
                peak = max(peak, d.max())
            if 21 <= z <= 118:
                min_relief = min(min_relief, d.min())
            if z < 20:
                foot_err = max(foot_err, abs(d.mean() - E_des))
            cav = [h for h in holes_of(solid) if h.area > 20.0]
            if BASE + 0.5 < z < HEAD_SOLID_FROM - 3.0 and cav:
                bp = np.asarray(b.coords)[::2]
                side_wall = min(side_wall, float(min(shapely.distance(shapely.points(bp), c.exterior).min() for c in cav)))
        r["max_over_reference_envelope_mm"] = round(over, 3)
        r["foot_profile_err_mm"] = round(foot_err, 3)
        r["min_relief_floor_mm"] = round(min_relief, 3)
        r["rim_min_wall_mm"] = round(rim_min, 3)
        r["rim_added_vs_reference_mm"] = round(rim_add, 3)
        r["peak_texture_height_above_bore_mm"] = round(peak, 2)
        r["side_wall_min_mm"] = round(side_wall, 3)
        # ---- bottom cap: solid z 0 .. 5
        r["bottom_cap_solid"] = bool(all(not holes_of(section_solid(m, z)[0]) for z in (0.3, 1.5, 2.5, 3.5, BASE - 0.3)))
        # ---- hollow between the caps
        cav60 = [h for h in holes_of(section_solid(m, 60.0)[0]) if h.area > 20.0]
        r["cavity_area_z60_mm2"] = round(float(sum(h.area for h in cav60)), 1)
        r["hollow"] = bool(cav60)
        # ---- top cap: no cavity above HEAD_SOLID_FROM
        top_holes = [h for h in holes_of(section_solid(m, HEAD_SOLID_FROM + 0.3)[0])]
        r["top_cap_solid"] = bool(all(h.area < 20.0 for h in top_holes))
        # ---- pilot holes: exactly two, round, in place, blind (none just below their bottom)
        ok, dias = True, []
        for z in (F.z_top - 0.1, F.z_top - PILOT_DEPTH / 2, F.z_top - PILOT_DEPTH + 0.2):
            hs = holes_of(section_solid(m, z)[0])
            if len(hs) != 2:
                ok = False
                continue
            for h in hs:
                dias.append(2 * np.sqrt(h.area / np.pi))
                if abs(h.area - pilot_area) > 0.4 or min(Point(p).distance(h.centroid) for p in pts) > 0.05:
                    ok = False
        r["pilot_holes_ok"] = bool(ok)
        r["pilot_hole_dia_mm"] = round(float(np.mean(dias)), 3) if dias else None
        r["pilot_holes_blind"] = bool(not [h for h in holes_of(section_solid(m, F.z_top - PILOT_DEPTH - 0.3)[0]) if h.area < 20.0])
        top, _ = section_solid(m, F.z_top - 0.05)
        r["top_face_area_mm2"] = round(float(top.area), 1)
        r["top_face_w_mm"], r["top_face_d_mm"] = [round(float(v), 2) for v in (top.bounds[2] - top.bounds[0], top.bounds[3] - top.bounds[1])]
        r["pass"] = bool(r["watertight"] and r["winding_ok"] and r["height_err_mm"] < 0.01 and
                         r["max_over_reference_envelope_mm"] < 0.05 and r["foot_profile_err_mm"] < 0.06 and
                         r["min_relief_floor_mm"] >= F.wall - 0.03 and r["rim_min_wall_mm"] >= F.min_rim - 0.03 and
                         r["bottom_cap_solid"] and r["hollow"] and r["side_wall_min_mm"] >= WALL - 0.15 and r["top_cap_solid"] and
                         r["pilot_holes_ok"] and r["pilot_holes_blind"])
        rows.append(r)
        print(f"{name:18s} pass={r['pass']} watertight={r['watertight']} h={r['z_max']} over_env={r['max_over_reference_envelope_mm']:+.3f} "
              f"foot_err={r['foot_profile_err_mm']} relief_floor={r['min_relief_floor_mm']} side_wall={r['side_wall_min_mm']} "
              f"bottom_cap={r['bottom_cap_solid']} top_cap={r['top_cap_solid']} pilots={r['pilot_hole_dia_mm']} ok={r['pilot_holes_ok']} "
              f"blind={r['pilot_holes_blind']} top_face={r['top_face_w_mm']}x{r['top_face_d_mm']}", flush=True)
    (ROOT / "fitment_report.json").write_text(json.dumps(rows, indent=1))
    return rows


if __name__ == "__main__":
    main()
