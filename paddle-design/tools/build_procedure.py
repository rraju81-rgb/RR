#!/usr/bin/env python3
"""Lay out the manufacturing and assembly procedure PB-MA-001 from the step pictures.

    python tools/render_steps.py        # first: the 21 step pictures (Blender)
    python tools/build_procedure.py     # HTML, PDF, page previews, annotated pictures, Markdown

Everything goes to output/assembly/.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from paddle.procedure import OUT, build  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--out", type=Path, default=OUT, help="output folder; the step pictures are read from <out>/steps")
ap.add_argument("--dpi", type=int, default=110, help="resolution of the page previews")
a = ap.parse_args()
build(a.out, a.dpi)
