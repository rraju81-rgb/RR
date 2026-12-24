#!/usr/bin/env python3
"""Export the 3-D model of both paddles with the printed handle, the handle print files and the mass properties.

    python tools/export_cad.py [--grip 06_carbon_matrix]

Writes to output/cad/:
  <design>_assembly.step     face sheets, rib core, the 2 M4 screws and nuts (named B-rep solids)
  <design>_assembly.3mf      the same plus the printed handle, in place, as one multi-part file for viewers/slicers
  <design>_<part>.stl        every B-rep part in mm
to output/handle/:
  <grip>_handle.stl          the printed handle made from rev-8 grip <grip>, butt face down: the print file
                             (one handle fits both paddles: they share the throat)
  fit_test_slot.stl          coupon with three slots (blade + 0.1 / 0.2 / 0.3 each side) to check the fit first
and analysis/mass_properties.json (mass, balance point, swing weight; the handle at its printed mass).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import trimesh  # noqa: E402
from build123d import export_step  # noqa: E402

from paddle import cad, grip  # noqa: E402
from paddle.geometry import DESIGNS, HANDLE, build  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--grip", default=grip.DEFAULT, choices=sorted(grip.DESIGNS))
ap.add_argument("--all-handles", action="store_true", help="also write the print file of every grip design")
a = ap.parse_args()

out = ROOT / "output" / "cad"
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("*"):                      # parts of the previous hardware must not linger
    old.unlink()
hdir = ROOT / "output" / "handle"
hdir.mkdir(parents=True, exist_ok=True)
for gid in (sorted(grip.DESIGNS) if a.all_handles else sorted({a.grip, *grip.PADDLE_GRIP.values()})):
    try:
        grip.print_stl(grip.handle_mesh(gid), hdir / f"{gid}_handle.stl")
    except FileNotFoundError as e:             # a grip that is neither in reference/grips nor on a fetched branch
        print(f"skipped {gid}: {e}")
grip.slot_coupon().export(str(hdir / "fit_test_slot.stl"))
h = grip.handle_mesh(a.grip)
pm = grip.print_mass(h)
rho = pm["mass_g"] / pm["volume_cm3"]          # density that gives the printed mass
mass = {"handle": dict(design=a.grip, name=grip.DESIGNS[a.grip],
                       material=f"{HANDLE.material} {HANDLE.density} g/cm3, solid from y = {HANDLE.solid_from:g}, "
                                f"below it {HANDLE.walls:g} mm walls + {HANDLE.infill:.0%} gyroid",
                       printed_g=round(pm["mass_g"], 1),
                       solid_g=round(pm["solid_g"], 1), volume_cm3=round(pm["volume_cm3"], 2))}
for sp in DESIGNS:
    parts = cad.assembly(build(sp))
    core = next(p for p in parts if p.name == "rib_core")
    export_step(core.shape, str(out / f"{sp.key}_rib_core.step"))      # before cad.export re-parents the parts
    scene = trimesh.Scene()
    for p in parts:
        v, f = cad.tessellate(p.shape, 0.03, 0.15)
        scene.add_geometry(trimesh.Trimesh(v, f, process=True), node_name=p.name, geom_name=p.name)
    scene.add_geometry(h, node_name=f"handle_{a.grip}", geom_name=f"handle_{a.grip}")
    scene.export(str(out / f"{sp.key}_assembly.3mf"))
    cad.export(parts, sp.key, out)
    mp = cad.mass_properties(parts, meshes=[("handle", h, rho)])
    mp["parts"] = {k: {kk: round(vv, 2) if isinstance(vv, float) else vv for kk, vv in v.items()}
                   for k, v in mp["parts"].items()}
    mass[sp.key] = {k: round(v, 1) if isinstance(v, float) else v for k, v in mp.items()}
    print(f"{sp.name:9s} {mass[sp.key]['mass_g']:.0f} g with the {grip.DESIGNS[a.grip]} handle "
          f"({pm['mass_g']:.0f} g printed), balance {mass[sp.key]['balance_mm']:.0f} mm, swing weight "
          f"{mass[sp.key]['swing_weight_kgcm2']:.0f} kg cm2 -> {out}")
(ROOT / "analysis" / "mass_properties.json").write_text(json.dumps(mass, indent=1))
