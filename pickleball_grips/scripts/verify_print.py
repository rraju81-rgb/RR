#!/usr/bin/env python3
"""Print-readiness check for a solid part: 100 % infill, 0.20 mm layers, 0.4 mm nozzle.

For every STL:
  * MESH      closed, consistently wound, ONE outer body, no degenerate triangles; genus of the outer body
              (0 = no through-hole: the two pilot holes in the top are blind); the hollow interior is a sealed,
              inward-facing shell, counted as a cavity, whose wall is measured in 3D (cavity surface -> nearest outer
              surface, must be >= 2 mm less a small voxel/smoothing tolerance)
  * WEIGHT    volume x density for PLA / PETG / TPU / ABS  (100 % infill => mass = volume x density)
  * LAYERS    the part is sliced at the mid-plane of every 0.20 mm layer (650 layers); each layer's
              cross-section is opened with a 0.4 mm and a 0.8 mm disc.  Material that vanishes under
              the opening is thinner than one nozzle line / two perimeters, i.e. the slicer would drop
              it or print it as a lone thin line
  * SUPPORT   layer-to-layer: material more than 0.35 mm (a 60 degree overhang at 0.2 mm layers) beyond
              the layer below is unsupported; the widest such patch (diameter of the largest circle inside it - the
              distance a printed line must bridge) is the bridge width (must be <= 5 mm, the reliable bridging length for PLA/PETG).  Also reports the share of downward-facing
              surface steeper than 45 / 60 degrees from vertical (first mm, bed flare, excluded)
  * ISLANDS   an unsupported patch that does not even touch supported material in its own layer would be printed in
              mid-air (the tip of a downward spike under the roof): there must be none

Writes ../print_report.json
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from designs import DESIGNS  # noqa: E402
from lighten import HEAD_SOLID_FROM, SOLID_BOTTOM, CORE_WALL  # noqa: E402

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
LAYER = 0.20
DENSITY = {"PLA": 1.24, "PETG": 1.27, "TPU": 1.21, "ABS": 1.04}      # g/cm3


def layer_solids(mesh, heights):
    secs = mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=heights)
    for z, s in zip(heights, secs):
        if s is None:
            yield Polygon()
            continue
        try:
            polys = s.polygons_full
        except ValueError:                          # plane runs exactly through a ring of skin vertices: slice 2 um higher
            s = mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=[z + 0.002])[0]
            polys = s.polygons_full if s is not None else []
        yield unary_union(polys) if len(polys) else Polygon()


def bridge_span(cur, below, tol=0.35):
    """Widest flat bridge in this layer: material farther than `tol` mm from the layer below is unsupported; for every such
    patch take the diameter of the largest circle that fits inside it (a 1.35 mm ring ledge round a counterbore -> 1.35 mm,
    a 4 mm wide flat ceiling strip -> 4 mm), i.e. the distance a printed line has to bridge."""
    from shapely.geometry import Point
    from shapely.ops import polylabel
    if cur.is_empty:
        return 0.0
    uns = cur.difference(below.buffer(tol)) if not below.is_empty else cur
    if uns.is_empty:
        return 0.0
    best = 0.0
    for g in (uns.geoms if hasattr(uns, "geoms") else [uns]):
        if g.area < 0.3 or g.geom_type != "Polygon":
            continue
        c = polylabel(g, tolerance=0.05)
        best = max(best, 2 * g.boundary.distance(c))
    return best


def islands(cur, below, tol=0.35, min_area=0.05):
    """Patches of this layer with no material under them that do not touch any supported material of the layer either:
    they would start in mid-air.  Returns (count, largest area mm2)."""
    if cur.is_empty or below.is_empty:
        return 0, 0.0
    grown = below.buffer(tol)
    uns = cur.difference(grown)
    sup = cur.intersection(grown)
    n, big = 0, 0.0
    for g in (uns.geoms if hasattr(uns, "geoms") else [uns]):
        if g.is_empty or g.area < min_area:
            continue
        if sup.is_empty or g.distance(sup) > 0.02:
            n, big = n + 1, max(big, g.area)
    return n, big


def thin_stats(solid, r, min_piece=0.02):
    """Area of material narrower than 2r: what a morphological opening with a disc of radius r removes.
    Fragments under `min_piece` mm2 are the rounded tips of sharp convex corners, not thin walls."""
    if solid.is_empty:
        return 0.0
    opened = solid.buffer(-r, join_style=1).buffer(r, join_style=1)
    lost = solid.difference(opened)
    parts = lost.geoms if hasattr(lost, "geoms") else [lost]
    return float(sum(g.area for g in parts if g.area >= min_piece))


def main():
    rows = []
    heights = None
    for name, label, _ in DESIGNS:
        m = trimesh.load(ROOT / "stl" / f"{name}.stl", process=True)
        m.merge_vertices()
        heights = np.arange(LAYER / 2, m.bounds[1][2], LAYER) + 0.0013     # mid-layer planes, nudged 1.3 um off the 0.1 mm grid the cavity mesh's vertices sit on
        r = dict(name=name, label=label)
        # ---- mesh
        shells = m.split(only_watertight=False)
        bodies = [s for s in shells if s.volume > 0]
        cavities = [s for s in shells if s.volume < 0]
        r["bodies"] = len(bodies)
        r["sealed_cavities"] = len(cavities)
        r["cavity_volume_cm3"] = round(-sum(s.volume for s in cavities) / 1000, 2)
        r["watertight"] = bool(m.is_watertight)
        r["winding_ok"] = bool(m.is_winding_consistent)
        r["genus"] = int(round((2 - bodies[0].euler_number) / 2)) if len(bodies) == 1 else None
        # ---- wall around the cavity, in 3D: cavity surface samples -> nearest point on the outer body
        if cavities:
            from trimesh.proximity import closest_point
            cav = trimesh.util.concatenate(cavities)               # every cavity piece
            pts, _ = trimesh.sample.sample_surface_even(cav, 60000)
            dist = np.concatenate([closest_point(bodies[0], pts[i:i + 20000])[1] for i in range(0, len(pts), 20000)])
            r["cavity_wall_min_mm"] = round(float(dist.min()), 2)
            r["cavity_wall_p1_mm"] = round(float(np.percentile(dist, 1)), 2)
            r["cavity_wall_median_mm"] = round(float(np.median(dist)), 2)
            r["cavity_top_z_mm"] = round(float(max(c.bounds[1][2] for c in cavities)), 1)     # the head above HEAD_SOLID_FROM must be solid
            r["cavity_bottom_z_mm"] = round(float(min(c.bounds[0][2] for c in cavities)), 1)
        r["degenerate_tris"] = int((m.area_faces < 1e-9).sum())
        r["volume_cm3"] = round(m.volume / 1000, 2)
        r["weight_g"] = {k: round(m.volume / 1000 * d, 1) for k, d in DENSITY.items()}
        # ---- overhang
        nz = m.face_normals[:, 2]
        zc = m.triangles_center[:, 2]
        for deg in (45, 60):
            bad = (nz < -np.sin(np.radians(deg))) & (zc > 1.0)
            r[f"downfacing_gt{deg}deg_pct_of_surface"] = round(float(m.area_faces[bad].sum() / m.area * 100), 2)
        # ---- layer analysis
        vol_total = vol_t04 = vol_t08 = 0.0
        worst04 = worst08 = 0.0
        layers04 = layers08 = 0
        z_thin08 = []
        span_max, span_z, prev = 0.0, 0.0, Polygon()
        n_isl, isl_max, isl_z = 0, 0.0, []
        for z, sol in zip(heights, layer_solids(m, heights)):
            if z > 1.0:
                sp = bridge_span(sol, prev)
                if sp > span_max:
                    span_max, span_z = sp, float(z)
                ni, ai = islands(sol, prev)
                if ni:
                    n_isl, isl_max = n_isl + ni, max(isl_max, ai)
                    isl_z.append(round(float(z), 1))
            prev = sol
            a = sol.area
            t04 = thin_stats(sol, 0.20)                # < 0.4 mm : one nozzle line
            t08 = thin_stats(sol, 0.38)                # < 0.76 mm: cannot hold two perimeters
            vol_total += a * LAYER
            vol_t04 += t04 * LAYER
            vol_t08 += t08 * LAYER
            if t04 > 0.5:
                layers04 += 1
            if t08 > 2.0:
                layers08 += 1
                z_thin08.append(round(float(z), 1))
            worst04, worst08 = max(worst04, t04), max(worst08, t08)
        r["max_bridge_span_mm"] = round(span_max, 1)           # bridge width
        r["max_bridge_span_at_z"] = round(span_z, 1)
        r["islands"] = n_isl
        r["island_max_mm2"] = round(isl_max, 3)
        r["island_z"] = isl_z[:20]
        r["layers"] = len(heights)
        r["sliced_volume_cm3"] = round(vol_total / 1000, 2)
        r["thin_lt_0.4mm_pct_of_volume"] = round(vol_t04 / vol_total * 100, 3)
        r["thin_lt_0.76mm_pct_of_volume"] = round(vol_t08 / vol_total * 100, 3)
        r["layers_with_thin_lt_0.4mm"] = layers04
        r["layers_with_thin_lt_0.76mm"] = layers08
        r["thin_lt_0.76mm_z_range"] = [min(z_thin08), max(z_thin08)] if z_thin08 else None
        r["pass"] = bool(r["bodies"] == 1 and r["watertight"] and r["winding_ok"] and r["genus"] == 0 and len(cavities) >= 1 and
                         r["cavity_wall_min_mm"] >= CORE_WALL - 0.15 and r["cavity_top_z_mm"] <= HEAD_SOLID_FROM + 0.3 and
                         r["cavity_bottom_z_mm"] >= SOLID_BOTTOM - 0.3 and r["islands"] == 0 and
                         r["thin_lt_0.4mm_pct_of_volume"] < 0.05 and r["max_bridge_span_mm"] <= 5.0)
        rows.append(r)
        print(f"{name:18s} pass={r['pass']} bodies={r['bodies']} genus={r['genus']} vol={r['volume_cm3']:5.2f} "
              f"cav={r['sealed_cavities']}x{r['cavity_volume_cm3']:.1f}cm3 wall_min={r.get('cavity_wall_min_mm')} PLA={r['weight_g']['PLA']:5.1f}g PETG={r['weight_g']['PETG']:5.1f}g TPU={r['weight_g']['TPU']:5.1f}g "
              f"thin<0.4={r['thin_lt_0.4mm_pct_of_volume']:.3f}% thin<0.76={r['thin_lt_0.76mm_pct_of_volume']:.3f}% "
              f"bridge={r['max_bridge_span_mm']:.1f}mm@z{r['max_bridge_span_at_z']:.0f} islands={r['islands']} down>45={r['downfacing_gt45deg_pct_of_surface']:.2f}%", flush=True)
    (ROOT / "print_report.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
