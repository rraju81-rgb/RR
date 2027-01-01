#!/usr/bin/env python3
"""Step images of the manufacturing and assembly booklet PB-MA-001 (needs Blender with Cycles on PATH).

    python tools/render_steps.py [--samples 64] [--res 1600 1000] [--shots A1_plates B4_press ...]
                                 [--reuse-meshes] [--no-render]

Writes output/assembly/steps/<step>.jpg and <step>.json (callout anchors in image fractions);
python tools/build_procedure.py then lays out the booklet PB-MA-001 from them.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from paddle.geometry import ELONGATED, HYBRID, build  # noqa: E402
from paddle.steps3d import OUT, SHOTS, render_steps  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--res", type=int, nargs=2, default=(1600, 1000))
ap.add_argument("--shots", nargs="*", default=list(SHOTS))
ap.add_argument("--out", type=Path, default=OUT)
ap.add_argument("--reuse-meshes", action="store_true", help="keep the meshes of an earlier run")
ap.add_argument("--no-render", action="store_true", help="write the meshes and the overlay JSON only")
a = ap.parse_args()
render_steps(build(ELONGATED), build(HYBRID), a.out, tuple(a.res), a.samples, a.shots, a.reuse_meshes,
             not a.no_render)
