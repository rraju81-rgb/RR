"""CNC machining of the stack mould (PB-MO-003) in aluminium: set-ups, tools, cutting data, toolpaths.

Drawings: PB-MO-004 (machining blueprint of the plates) and PB-MO-005 (CNC machining diagram).
Programs (tools/export_cnc.py):

  OP 00  FIXTURE      20 mm fixture plate carrying the mould's own bolt pattern (tapped M6 with a drill
                      relief), the 2 dowel holes, 6 clamp-stud holes and a relief groove under the profile
  OP 10  each blank   blank on the fixture, dowel pins not fitted yet, toe clamps on the waste: spot,
                      drill the bolt holes (14 with REV N's plates), drill and ream the 2 dowel holes (all through)
  OP 20  MAIN A       main plate top face up, on the 2 pins and its bolts: Elongated cavity, groove, vents, notches
  OP 30  MAIN B       turned over about X onto the same pins: Hybrid cavity, groove, vents, notches, profile
  OP 20  TOP / BOTTOM clamp plate, teeth side up, on the pins, toe clamps on the waste: seat face, teeth,
                      ramps, notches; M0, fit the bolts; outer profile

Machine coordinates (all set-ups, G54): X along the plate = paddle y, X0 at the butt reference (the butt of
the printed handle, off the plate: the rib support starts at the split line, X130, and the handle points to -X);
Y = -paddle x, Y0 on the centre line; Z0 on the top of the
stock (the parting face of the main plate, the uncut top of a clamp-plate blank).  Every machined face
is symmetric about Y0, so turning the main plate over about X keeps the same program frame.

Each face is a floor (the cavity floor, or a clamp plate's seat face) at Z-10 with teeth 8.4 mm tall:
their sides lean 1.5 deg (the web draft) and finish with a 1.5 deg tapered end mill in one pass; their
handle ends are 45 deg ramps finished with a ball nose from a drop cutter; elsewhere 2.5-D.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import shapely
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import cam, wave
from .cam import Cut, Obstacle, Op, Path, Setup, Tool
from .geometry import CONSTRUCTION as C
from .geometry import Outline
from .mould import BOTTOM, MOULD, TOP, layout, ring, union_ring, vent_span

BLUEPRINT_NO, DIAGRAM_NO = "PB-MO-004", "PB-MO-005"
M = MOULD
MATERIAL = "ALUMINIUM 6061-T651 OR CAST TOOLING PLATE (ALCA 5 / MIC-6)"
STOCK_T = {"main": M.main, "clamp": 20.0}             # blank thickness: main plate at size, clamp blank 20
FIXTURE_T = 20.0
CLAMP_R = 15.0                                        # toe-clamp envelope on the blank (radius)


def _fixturing():
    """Blank, fixture plate, toe clamps and their studs, from the plate outline (machine coordinates): the blank is
    the plate with 8 mm all round, the fixture 48 mm beyond the plate's ends; two toe clamps a side on the waste
    beside the handle end (clear of the profile by the clamp radius + the D10 tool + 4, and of each other) and one at
    each tip corner. The profile's cutter centre runs 5.3 outside the plate, so a clamp clears it by 3.7 or more."""
    from .geometry import DESIGNS, build
    plate = to_m(Polygon(union_ring([build(sp) for sp in DESIGNS], M.flange)))
    x0, y0, x1, y1 = plate.bounds
    blank = (x0 - 8.0, y0 - 8.0, x1 + 8.0, y1 + 8.0)
    fixture = (x0 - 48.0, y0 - 38.0, x1 + 48.0, y1 + 38.0)
    yc = blank[3] - 8.0
    clear = CLAMP_R + 2 * TOOLS[1].r + 4.0
    first = blank[0] + 8.0                                                  # overhangs the blank's end a little
    xs = [float(x) for x in np.arange(first + 2 * CLAMP_R + 4.0, first + 70.0, 1.0)
          if plate.exterior.distance(Point(x, yc)) >= clear]
    if not xs:
        raise ValueError("no room for a second toe clamp beside the handle end: widen the blank")
    near = [first, max(xs)]
    clamps = [(near[0], yc), (near[1], yc), (blank[2] - 5.0, blank[3] - 5.0)]
    studs = [(near[0], y1 + 25.0), (near[1], y1 + 25.0), (blank[2] + 17.0, y1 + 21.0)]
    mirror = lambda pts: pts + [(x, -y) for x, y in pts]                     # noqa: E731
    return blank, fixture, mirror(clamps), mirror(studs)


BOLT_HEAD = dict(r=5.0, h=6.0)                        # M6 socket head cap screw
STOCK_WALL, STOCK_FLOOR = 0.3, 0.2                    # finishing allowances left by roughing
RELIEF_D = 1.5                                        # fixture relief groove depth (profile breaks 0.5 into it)


# ------------------------------------------------------------------------------------------ tools and cutting data
TOOLS = {t.n: t for t in (
    Tool(1, "flat", 10.0, 32.0, "D10 3FL CARBIDE END MILL, LOC 32 (LONG), ALU - CLEARING + PROFILES", stickout=40.0),
    Tool(2, "flat", 8.0, 20.0, "D8 3FL CARBIDE END MILL, LOC 20, ALU - CAVITY ROUGHING", stickout=26.0),
    Tool(3, "flat", 6.0, 16.0, "D6 3FL CARBIDE END MILL, LOC 16, ALU - FLOORS, TOOTH ENDS, NOTCHES", stickout=24.0),
    Tool(4, "taper", 3.0, 12.0, "TAPERED END MILL 1.5 DEG/SIDE, TIP D3 FLAT, LOC 12, SHANK D6 - TEETH SIDES",
         taper=1.5, shank=6.0, stickout=22.0),
    Tool(5, "ball", 6.0, 12.0, "D6 BALL NOSE 2FL CARBIDE - 45 DEG RAMPS", flutes=2, stickout=24.0),
    Tool(6, "flat", 2.0, 6.0, "D2 2FL CARBIDE END MILL, LOC 6 - GROOVES, VENTS", flutes=2, shank=4.0, stickout=14.0),
    Tool(7, "spot", 10.0, 5.0, "D10 90 DEG SPOT DRILL, CARBIDE", flutes=2),
    Tool(8, "drill", 6.6, 40.0, "D6.6 DRILL 5XD (M6 CLEARANCE)", flutes=2, stickout=45.0),
    Tool(9, "drill", 5.8, 40.0, "D5.8 DRILL 5XD (DOWEL PILOT)", flutes=2, stickout=45.0),
    Tool(10, "ream", 6.0, 40.0, "D6 H7 MACHINE REAMER", flutes=6, stickout=45.0),
    Tool(11, "drill", 5.0, 30.0, "D5.0 DRILL (M6 TAP DRILL) - FIXTURE", flutes=2, stickout=35.0),
    Tool(12, "drill", 8.5, 30.0, "D8.5 DRILL (M10 TAP DRILL) - FIXTURE", flutes=2, stickout=35.0),
    Tool(13, "chamfer", 6.0, 3.0, "D6 90 DEG CHAMFER MILL, POINTED, CARBIDE - TOOTH TIP CHAMFERS", flutes=2,
         stickout=20.0),
    Tool(14, "cflat", 6.0, 16.0, "D6 3FL END MILL, 0.5 X 45 DEG CORNER CHAMFER - ROOT CHAMFERS",
         stickout=24.0, corner=C.rib_chamfer),
    Tool(15, "flat", 4.0, 12.0, "D4 3FL CARBIDE END MILL, LOC 12 - FRAME STRIP BESIDE THE TOOTH ENDS (REST)",
         stickout=20.0),
    Tool(16, "cflat", 4.0, 12.0, "D4 3FL END MILL, 0.5 X 45 DEG CORNER CHAMFER, LOC 12 - CAVITY WALL",
         stickout=20.0, corner=C.edge_chamfer),
)}

# cutting data per machine profile and use ("vmc": rigid vertical machining centre, flood coolant, 10k rpm;
# "router": rigid gantry router with a 2.2 kW 24k spindle, mist / air blast)
CUTS = {
    "vmc": {
        "rough_clamp": Cut(8000, 1500, 400, ap=2.05, ae=5.0), "profile": Cut(8000, 700, 400, ap=4.0),
        "relief": Cut(8000, 900, 400, ap=1.5),
        "rough": Cut(10000, 1400, 450, ap=2.05, ae=3.2), "cbore": Cut(10000, 0, 300),
        "floor": Cut(10000, 1000, 350, ap=0.2, ae=3.6), "wall": Cut(10000, 900, 350),
        "notch": Cut(10000, 900, 300, ap=2.5, ae=2.5),
        "taper": Cut(10000, 600, 200), "semi": Cut(10000, 1800, 400, ae=1.0), "ball": Cut(10000, 1500, 400, ae=0.25),
        "groove": Cut(10000, 300, 100, ap=0.5, ramp_deg=2.0), "vent": Cut(10000, 300, 100, ap=0.4, ramp_deg=2.0),
        "spot": Cut(3500, 0, 250), "drill66": Cut(4500, 0, 450, peck=3.0), "drill58": Cut(5000, 0, 450, peck=3.0),
        "ream": Cut(1200, 0, 240), "drill50": Cut(5500, 0, 450, peck=3.0), "drill85": Cut(3500, 0, 350, peck=3.0),
        "chamfer": Cut(10000, 800, 300), "cflat": Cut(10000, 900, 300),
        "rest": Cut(10000, 600, 200, ap=1.05, ae=1.2), "cflat4": Cut(10000, 600, 200),
    },
    "router": {
        "rough_clamp": Cut(16000, 1000, 300, ap=1.0, ae=4.0), "profile": Cut(16000, 600, 300, ap=1.0),
        "relief": Cut(16000, 800, 300, ap=0.75),
        "rough": Cut(18000, 1100, 300, ap=1.0, ae=3.0), "cbore": Cut(16000, 0, 150),
        "floor": Cut(18000, 900, 250, ap=0.2, ae=3.0), "wall": Cut(18000, 800, 250),
        "notch": Cut(18000, 800, 250, ap=1.25, ae=2.5),
        "taper": Cut(18000, 450, 150), "semi": Cut(18000, 1200, 300, ae=1.0), "ball": Cut(18000, 1000, 300, ae=0.25),
        "groove": Cut(24000, 400, 100, ap=0.25, ramp_deg=2.0), "vent": Cut(24000, 400, 100, ap=0.2, ramp_deg=2.0),
        "spot": Cut(8000, 0, 150), "drill66": Cut(6000, 0, 240, peck=2.0), "drill58": Cut(6000, 0, 240, peck=2.0),
        "ream": Cut(6000, 0, 300), "drill50": Cut(6000, 0, 240, peck=2.0), "drill85": Cut(6000, 0, 180, peck=2.0),
        "chamfer": Cut(18000, 700, 200), "cflat": Cut(18000, 800, 250),
        "rest": Cut(20000, 500, 150, ap=0.55, ae=1.0), "cflat4": Cut(20000, 600, 200),
    },
}


# ------------------------------------------------------------------------------------------ frames
def to_m(g):
    """Paddle plan (x across, y along) -> machine plan (X = y, Y = -x)."""
    return rotate(g, -90, origin=(0, 0))


def pt_m(x: float, y: float) -> tuple[float, float]:
    return (y, -x)


BLANK, FIXTURE, CLAMPS, STUDS = _fixturing()   # X0, Y0, X1, Y1 / toe clamps (X, Y) / their studs in the fixture


def ring_m(r, tol: float = 0.003) -> list[tuple[float, float]]:
    """A shapely ring in paddle coordinates as a machine-plan point list (open), simplified to tol."""
    r = Polygon(r).simplify(tol, preserve_topology=True).exterior
    return [pt_m(x, y) for x, y in list(r.coords)[:-1]]


def loop_coords(poly, tol: float = 0.003, clockwise: bool = False) -> list[tuple[float, float]]:
    """Exterior of a shapely polygon (machine plan) as an open point list, simplified, oriented."""
    ext = poly.simplify(tol, preserve_topology=True).exterior
    pts = list(ext.coords)[:-1]
    if ext.is_ccw == clockwise:
        pts = pts[::-1]
    return pts


# ------------------------------------------------------------------------------------------ teeth
Z_FLOOR = -C.core_t                      # cavity floor / clamp-plate seat face
Z_TOP = -(C.core_t - M.teeth)            # tooth tips: -1.6


@dataclass
class Teeth:
    """The teeth standing on one machined face, in paddle plan coordinates and machine depth Z.

    side -1: main plate (the paddle's bottom flutes, rib z = Z + h); +1: clamp plate (top flutes,
    rib z = -h - Z).  A tooth at depth Z is the flute's x-interval at that rib height, from the ramp
    (y = solid_to + runout * (Z - Z_FLOOR) / core_t) to the frame's inner edge.  The flutes carry the
    0.5 x 45 deg chamfers of the teeth (wave.rib_chamfer): narrower at the tip, flared at the root;
    `raw` are the same flutes without them (the tooth body, for dimensions and tool positions)."""
    o: Outline
    side: int
    inner: Polygon = field(init=False)
    polys: list = field(init=False)
    raw: list = field(init=False)

    def __post_init__(self):
        x_half = self.o.spec.width / 2 + C.rib_pitch
        self.inner = Polygon(self.o.polyline(0.2)).buffer(-C.frame_w, join_style="round", quad_segs=32)
        a_in = wave.inner_half(self.o.spec)
        self.polys = wave.channel_polygons(x_half, self.side, a_in=a_in)
        self.raw = wave.channel_polygons(x_half, self.side, chamfer=False, a_in=a_in)
        self._prof: dict = {}

    def zrib(self, Z: float) -> float:
        return Z + M.h if self.side < 0 else -M.h - Z

    @staticmethod
    def y_ramp(Z: float) -> float:
        return C.solid_to + C.runout_len * (Z - Z_FLOOR) / C.core_t

    def _iv(self, p, Z: float):
        seg = p.intersection(LineString([(-1e4, self.zrib(Z)), (1e4, self.zrib(Z))]))
        xs = [c[0] for g in cam.parts(seg) if g.length > 1e-6 for c in g.coords]
        return (min(xs), max(xs)) if xs else None

    def intervals(self, Z: float, raw: bool = False) -> list[tuple[float, float]]:
        return [iv for iv in (self._iv(p, Z) for p in (self.raw if raw else self.polys)) if iv]

    def slices(self, Z: float, raw: bool = False):
        """Union of the tooth cross-sections at depth Z (paddle plan); raw: without the chamfers."""
        if Z > Z_TOP + 1e-9:
            return Polygon()
        y0 = self.y_ramp(Z)
        return unary_union([box(a, y0, b, 1000.0) for a, b in self.intervals(Z, raw)]).intersection(self.inner)

    def rough_islands(self, Z: float):
        """What roughing at depth Z must stay clear of (before its wall stock): the tooth bodies without
        the chamfers, plus the root flare as it stands 0.2 above Z.  A level inside the flare (the last
        one, 0.2 above the floor) so leaves the flare 0.1 of the wall stock, and leaves no ledge beyond
        the flared root under the tool that finishes the floor."""
        return unary_union([self.slices(Z, raw=True), self.slices(Z + 0.2)])

    def footprints(self) -> list[Polygon]:
        return cam.polygons(self.slices(Z_FLOOR + 1e-4))

    def index_of(self, fp: Polygon) -> int:
        """Which flute polygon a footprint belongs to."""
        cx = fp.representative_point().x
        return min(range(len(self.polys)), key=lambda k: abs((self.polys[k].bounds[0] + self.polys[k].bounds[2]) / 2 - cx))

    def profile(self, k: int, dz: float = 0.02):
        """(Z, left x, right x) sampled from the floor to the tip of tooth k (chamfers included)."""
        if k not in self._prof:
            Zs = np.arange(Z_FLOOR + 1e-4, Z_TOP - 1e-4 + 1e-9, dz)
            Zs[-1] = min(Zs[-1], Z_TOP - 1e-4)
            ab = [self._iv(self.polys[k], Z) for Z in Zs]
            self._prof[k] = (Zs, np.array([v[0] for v in ab]), np.array([v[1] for v in ab]))
        return self._prof[k]

    def edges(self, fp: Polygon, at: str) -> list[tuple[float, float, float, int]]:
        """Long edges of a tooth body (no chamfers) on which the chamfers run: at "tip" (Z_TOP) or "root"
        (Z_FLOOR).  [(x of the edge line, y from, y to, -1 left / +1 right)], skipping a side cut off by
        the frame line, where the tooth has no flute wall."""
        k = self.index_of(fp)
        Z = Z_TOP - 1e-4 if at == "tip" else Z_FLOOR + 1e-4
        a, b = self._iv(self.raw[k], Z)
        body = self.slices(Z_TOP - C.rib_chamfer - 0.05 if at == "tip" else Z_FLOOR + C.rib_chamfer + 0.05)
        body = max(cam.polygons(body.intersection(fp.buffer(1.0))), key=lambda q: q.area)
        out = []
        for x, side in ((a, -1), (b, +1)):
            probe = LineString([(x - side * 0.05, -1e3), (x - side * 0.05, 1e3)]).intersection(body)
            if probe.is_empty or probe.length < 1.0:
                continue
            y0, y1 = probe.bounds[1], probe.bounds[3]
            if abs(probe.bounds[0] - (x - side * 0.05)) > 1e-6:
                continue
            out.append((x, y0, y1, side))
        return out

    def tooth_table(self) -> list[dict]:
        """Per tooth: body widths at the root and the tip (without the chamfers), length range in y."""
        base, tip = self.intervals(Z_FLOOR + 1e-4, raw=True), self.intervals(Z_TOP - 1e-4, raw=True)
        rows = []
        for (a0, b0) in base:
            t = min(tip, key=lambda iv: abs((iv[0] + iv[1]) - (a0 + b0)))
            fp = box(a0, self.y_ramp(Z_FLOOR), b0, 1000).intersection(self.inner)
            if fp.is_empty or fp.area < 1.0:
                continue
            x0, y0, x1, y1 = fp.bounds
            rows.append(dict(x_base=(round(max(a0, x0), 3), round(min(b0, x1), 3)),
                             x_tip=(round(max(t[0], x0), 3), round(min(t[1], x1), 3)),
                             y_from=round(y0, 2), y_to=round(y1, 2), clipped=bool(a0 < x0 - 1e-3 or b0 > x1 + 1e-3)))
        return rows


def ramp_passes(teeth: Teeth, footprint: Polygon, tool: Tool, ae: float, offset: float, walls=None,
                grid: float = 0.05, step: float = 0.1) -> list[list[tuple[float, float, float]]]:
    """Ball-nose passes along y over one tooth's 45 deg ramp (paddle plan), z from a drop cutter on the
    exact surface + offset: the tooth (its chamfered profile), the floor around it and, outside `walls`
    (the cavity outline of a main-plate face), the plate top at Z0.  Each pass starts just before the
    tooth at its x.  Zig-zag."""
    x0, y0f, x1, _ = footprint.bounds
    Zs, A, B = teeth.profile(teeth.index_of(footprint))
    a0, b0 = A[0], B[0]
    r = tool.r
    ys_start = teeth.y_ramp(Z_FLOOR) - r - 1.0
    ys_end = teeth.y_ramp(Z_TOP) + r + 1.0
    gx = np.arange(x0 - r - 0.5, x1 + r + 0.5 + grid, grid)
    gy = np.arange(ys_start - r - 0.5, ys_end + r + 0.5 + grid, grid)
    X, Y = np.meshgrid(gx, gy)
    zl = np.where(X >= A[-1], Z_TOP, np.interp(X, A, Zs))              # left side rises from a(Z_FLOOR)
    zr = np.where(X <= B[-1], Z_TOP, np.interp(-X, -B, Zs))            # right side
    zramp = Z_FLOOR + (Y - teeth.y_ramp(Z_FLOOR)) / (teeth.y_ramp(Z_TOP) - teeth.y_ramp(Z_FLOOR)) * (Z_TOP - Z_FLOOR)
    h = np.minimum.reduce([np.full_like(X, Z_TOP), zl, zr, zramp])
    inside = (X >= a0) & (X <= b0) & shapely.contains_xy(teeth.inner, X, Y)
    h = np.where(inside, np.maximum(h, Z_FLOOR), Z_FLOOR)
    if walls is not None:
        h = np.where(shapely.contains_xy(walls, X, Y), h, 0.0)
    n = int(round(r / grid))
    oy, ox = np.mgrid[-n:n + 1, -n:n + 1] * grid
    dd = np.hypot(ox, oy)
    prof = tool.profile(dd)
    xs = list(np.arange(max(a0, x0), min(b0, x1) + 1e-9, ae))
    if xs[-1] < min(b0, x1) - 0.02:
        xs.append(min(b0, x1))
    y_top = teeth.y_ramp(Z_TOP)
    keep = []
    for xc in xs:                          # skip passes where the frame cuts the tooth off above its ramp
        cut = footprint.intersection(LineString([(xc, -1e3), (xc, 1e3)]))
        if not cut.is_empty and cut.bounds[1] < y_top - 0.05:
            keep.append((xc, max(ys_start, cut.bounds[1] - r - 1.0)))
    passes = []
    for k, (xc, y_from) in enumerate(keep):
        ix = int(round((xc - gx[0]) / grid))
        pts = []
        for yc in np.arange(y_from, ys_end + 1e-9, step):
            iy = int(round((yc - gy[0]) / grid))
            win = h[iy - n:iy + n + 1, ix - n:ix + n + 1]
            z = float(np.max(win - prof))
            pts.append((float(xc), float(yc), z + offset))
        passes.append(pts if k % 2 == 0 else pts[::-1])
    return passes


def chamfer_paths(teeth: Teeth, feet: list[Polygon], tool: Tool, at: str, allowed=None) -> list[list[tuple]]:
    """Open paths along the long edges of every tooth for the tip chamfers ("tip": 90 deg chamfer mill,
    tip e = 0.5 outside the edge and below the chamfer) or the root chamfers ("root": corner-chamfer end
    mill with its side on the edge line, at the floor).  Machine plan, climb direction, clipped to the
    tool-centre region `allowed` (machine plan) where given."""
    c, e = C.rib_chamfer, 0.5
    out = []
    for fp in feet:
        for x, y0, y1, side in teeth.edges(fp, at):
            if at == "tip":
                xt, z = x + side * e, Z_TOP - c - e
                ya, yb = max(y0, teeth.y_ramp(Z_TOP)), y1
            else:                       # past both ends of the edge: it comes down clear of the side stock
                xt, z = x + side * tool.r, Z_FLOOR
                ya, yb = y0 - tool.r - 1.0, y1 + tool.r + 1.0
            line = LineString([pt_m(xt, ya), pt_m(xt, yb)])
            pieces = [line] if allowed is None else [g for g in cam.parts(line.intersection(allowed))
                                                    if g.geom_type == "LineString" and g.length > 1.0]
            body = to_m(fp)
            for g in pieces:
                pts = [(px, py, z) for px, py in g.coords]
                # climb: material on the right of the travel; machine Y = -paddle x
                if (side < 0) != (pts[-1][0] > pts[0][0]):
                    pts = pts[::-1]
                if at == "root" and Point(pts[0][:2]).distance(body) < tool.r + STOCK_WALL + 0.05:
                    # the lead past the edge end is cut off (the frame line clips the tooth): the side stock
                    # is under the tool there, so it feeds down from over the tooth tips
                    pts = [(pts[0][0], pts[0][1], Z_TOP + 0.5)] + pts
                out.append(pts)
    return out


def run_paths(p: Path, paths: list[list[tuple]]) -> None:
    """Open 3-D paths, each entered from above in cleared space (plunge feed also for a straight drop at the
    start of a path) and left by a retract."""
    for pts in paths:
        x0, y0, z0 = pts[0]
        p.retract()
        p.travel(x0, y0, z0 + 1.0)
        p.g1(x0, y0, z0, p.c.plunge)
        for x, y, z in pts[1:]:
            down = abs(x - p.x) < 1e-6 and abs(y - p.y) < 1e-6 and z < p.z
            p.g1(x, y, z, p.c.plunge if down else None)
    p.retract()


# ------------------------------------------------------------------------------------------ plan helpers
def plate_outline(outlines) -> Polygon:
    return Polygon(union_ring(outlines, M.flange))


def notch_rect(n) -> Polygon:
    """Pry notch footprint (paddle plan): notch_w wide, notch_depth deep from the plate edge, 1 mm proud."""
    x, y, nx, ny = n
    cn = M.notch_depth / 2 - 0.5
    cx, cy = x - nx * cn, y - ny * cn
    tx, ty = -ny, nx
    L, W = (M.notch_depth + 1.0) / 2, M.notch_w / 2
    return Polygon([(cx + nx * L + tx * W, cy + ny * L + ty * W), (cx - nx * L + tx * W, cy - ny * L + ty * W),
                    (cx - nx * L - tx * W, cy - ny * L - ty * W), (cx + nx * L - tx * W, cy + ny * L - ty * W)])


def levels(z_from: float, z_to: float, ap: float) -> list[tuple[float, float]]:
    """Depth levels from z_from down to z_to in equal steps <= ap: [(z, z_above)]."""
    n = max(1, math.ceil((z_from - z_to) / ap - 1e-9))
    zs = [z_from - (z_from - z_to) * (k + 1) / n for k in range(n)]
    return list(zip(zs, [z_from] + zs[:-1]))


def swept_at(p: Path, z: float, r: float):
    """Plan area that the tool of path p swept at depth z (its feed moves at that depth, grown by r): what is
    really clear down to z, for the next tool's safe entry (a sliver of a tool-centre region that no row and no
    loop visits is not)."""
    lines, prev = [], None
    for kind, x, y, zz, _ in p.moves:
        if prev is not None and kind == "G1" and abs(zz - z) < 1e-4 and abs(prev[2] - z) < 1e-4:
            lines.append(LineString([prev[:2], (x, y)]) if math.dist(prev[:2], (x, y)) > 1e-9 else Point(x, y))
        prev = (x, y, zz)
    return unary_union(lines).buffer(r, quad_segs=16) if lines else Polygon()


def obstacles(kind: str) -> list[Obstacle]:
    """What stands on the stock in a set-up: toe clamps on the blank's waste, bolt heads in the flange."""
    obs = [Obstacle(x, y, CLAMP_R, 25.0, "toe clamp") for x, y in CLAMPS]
    if kind == "bolted":
        obs += [Obstacle(*pt_m(x, y), BOLT_HEAD["r"] + 1.0, BOLT_HEAD["h"] + 0.5, "bolt head")
                for x, y in layout_cache()[1].bolts]
    return obs


_CACHE: dict = {}


def layout_cache():
    if "lay" not in _CACHE:
        from .geometry import DESIGNS, build
        outs = {sp.key: build(sp) for sp in DESIGNS}
        _CACHE["lay"] = (outs, layout((outs[TOP], outs[BOTTOM])))
    return _CACHE["lay"]


# ------------------------------------------------------------------------------------------ programs
@dataclass
class Program:
    number: int
    key: str               # file stem
    title: str
    plate: str             # main | clamp | fixture
    stock_t: float
    setup: Setup
    ops: list = field(default_factory=list)
    header: list = field(default_factory=list)
    face: str = ""          # the paddle whose cavity / teeth this face carries


def _p(tool: int, cut: Cut, setup: Setup) -> Path:
    return Path(TOOLS[tool], cut, setup)


def _op(name: str, path: Path, **kw) -> Op:
    path.end()
    return Op(name, path.t, path.c, moves=path.moves, **kw)


def teeth_finish(teeth: Teeth, feet, free, allowed, prof: str, setup: Setup, walls=None) -> list[Op]:
    """Finishing of the teeth on a floor already finished up to their flared roots: the 0.5 x 45 deg root
    chamfers (T14 along the long sides), the 1.5 deg sides above them (T4 round each tooth), the tip
    chamfers (T13 along the long top edges) and the 45 deg ramps (T5, semi-finish and finish)."""
    K = CUTS[prof]
    t4, t5, t13, t14 = (TOOLS[n] for n in (4, 5, 13, 14))
    c = C.rib_chamfer
    feet_p = teeth.footprints()                                     # paddle plan
    ops = []
    p = _p(14, K["cflat"], setup)
    run_paths(p, chamfer_paths(teeth, feet_p, t14, "root", allowed))
    ops.append(_op(f"ROOT CHAMFERS {c:g} X 45 DEG ALONG THE TEETH (CORNER-CHAMFER END MILL)", p))
    p = _p(4, K["taper"], setup)
    z4 = Z_FLOOR + c                                                # tip clear of the root chamfers
    for fp in cam.polygons(to_m(teeth.slices(z4 + 1e-4))):
        ringcw = loop_coords(fp.buffer(t4.r, join_style="round", quad_segs=16), clockwise=True)
        if not cam.contour(p, ringcw, z4, free, lead=2.5, gap=TOOLS[3].r + c - t4.r + 0.1):
            raise RuntimeError("no lead-in found for a tooth")
    ops.append(_op(f"FINISH TOOTH SIDES 1.5 DEG ABOVE THE ROOT CHAMFERS (TAPERED TOOL AT Z{z4:g}, CLIMB)", p))
    p = _p(13, K["chamfer"], setup)
    run_paths(p, chamfer_paths(teeth, feet_p, t13, "tip"))
    ops.append(_op(f"TIP CHAMFERS {c:g} X 45 DEG ALONG THE TEETH (CHAMFER MILL)", p))
    for use, off in (("semi", 0.25), ("ball", 0.0)):
        p = _p(5, K[use], setup)
        for fp in feet_p:
            passes = ramp_passes(teeth, fp, t5, K[use].ae, off, walls=walls)
            cam.raster3d(p, [[(*pt_m(x, y), z) for x, y, z in ps] for ps in passes])
        ops.append(_op(("SEMI-FINISH" if use == "semi" else "FINISH") + " 45 DEG TOOTH RAMPS (BALL)", p))
    return ops


def cavity_face(o: Outline, prof: str, setup: Setup, outlines, lay) -> list[Op]:
    """Main plate face: pocket of paddle o with its bottom-flute teeth, groove, vents, notches."""
    K = CUTS[prof]
    teeth = Teeth(o, -1)
    pocket = to_m(Polygon(o.polyline(0.2)))
    t2, t3, t14 = (TOOLS[n] for n in (2, 3, 14))
    ops = []

    # T2 roughing: open to the tooth tips, then around the teeth (wall 0.3, floor 0.2 left)
    p = _p(2, K["rough"], setup)
    lv = [(z, pocket.buffer(-(t2.r + STOCK_WALL)), za) for z, za in levels(0.0, Z_TOP, K["rough"].ap)]
    for z, za in levels(Z_TOP, Z_FLOOR + STOCK_FLOOR, K["rough"].ap):
        isl = to_m(teeth.rough_islands(z))
        lv.append((z, cam.minus_islands(pocket.buffer(-(t2.r + STOCK_WALL)), isl, t2.r + STOCK_WALL), za))
    cam.raster_pocket(p, lv)
    ops.append(_op(f"ROUGH {o.spec.name} CAVITY TO Z{Z_FLOOR + STOCK_FLOOR:g}, TEETH +{STOCK_WALL:g}", p))
    swept = swept_at(p, lv[-1][0], t2.r)                           # cleared to the last level

    # T3: the floor, right up to the flared tooth roots (the cavity wall keeps its 0.3), the notches.
    # It comes down only where nothing above the floor stock lies under it (the roughed area).
    feet = to_m(teeth.slices(Z_FLOOR + 1e-4))
    floor_r = cam.minus_islands(pocket.buffer(-(t3.r + STOCK_WALL)), feet, t3.r)
    p = _p(3, K["floor"], setup)
    cam.raster_pocket(p, [(Z_FLOOR, floor_r, Z_FLOOR + STOCK_FLOOR)],
                      safe=floor_r.intersection(swept.buffer(-(t3.r - 0.02))))
    ops.append(_op(f"FINISH CAVITY FLOOR Z{Z_FLOOR:g} UP TO THE TOOTH ROOTS", p))
    p = _p(3, K["notch"], setup)
    for n in lay.notches:
        rect = to_m(notch_rect(n))
        cam.raster_pocket(p, [(z, rect.buffer(-t3.r, join_style="mitre"), za)
                              for z, za in levels(0.0, -M.notch_h, K["notch"].ap)])
    ops.append(_op(f"PRY NOTCHES {M.notch_w:g} X {M.notch_depth:g} X {M.notch_h:g} DEEP", p))

    # T15: what T2 and T3 cannot reach, mainly the frame strip between the cavity wall and the tooth ends (and
    # the sides of the teeth the frame line cuts): frame_w wide, too narrow for them.  The tool-centre region
    # there is a thin band, so the tool follows its boundary (a slot, then the tooth ends) level by level from
    # the tooth tips down, then the floor, inner offsets first where a band is wider; the cavity wall keeps its 0.3.
    t15, t16 = TOOLS[15], TOOLS[16]
    done = floor_r.buffer(t3.r, quad_segs=16)                      # floor finished by T3 (its footprint)
    r15 = cam.minus_islands(pocket.buffer(-(t15.r + STOCK_WALL)), feet, t15.r)
    left_ = pocket.buffer(-STOCK_WALL).difference(feet.buffer(0.05)).difference(done)
    rest = r15.intersection(left_.buffer(t15.r - 0.05, quad_segs=16))
    bands = [g for g in cam.polygons(rest) if g.distance(feet) < t3.d]  # not the R3 corners at the blade end
    rest = unary_union(bands) if bands else Polygon()
    if bands:
        p = _p(15, K["rest"], setup)
        zs = [z for z, _ in levels(Z_TOP, Z_FLOOR + STOCK_FLOOR, K["rest"].ap)] + [Z_FLOOR]
        for band in sorted(bands, key=lambda g: (g.centroid.x, g.centroid.y)):
            loops, k = [], 0
            while not (g := band.buffer(-k * K["rest"].ae) if k else band).is_empty:
                loops = cam.climb_rings(g) + loops                  # innermost first
                k += 1
            for lp in loops:
                cam.trace_closed(p, lp, zs, z_start=Z_TOP + 0.5)
        ops.append(_op(f"REST: FRAME STRIP AT THE TOOTH ENDS TO Z{Z_FLOOR:g} (D4, WHERE T2 / T3 DO NOT FIT)", p))

    # T16: the cavity wall, full depth, with its 0.5 x 45 deg floor chamfer (D4: it passes the tooth ends)
    p = _p(16, K["cflat4"], setup)
    wall = cam.climb_rings(pocket.buffer(-t16.r, join_style="mitre", mitre_limit=10.0))[0]
    free = floor_r if rest.is_empty else floor_r.union(rest)
    if not cam.contour(p, wall, Z_FLOOR, free, lead=2.0, gap=STOCK_WALL):
        raise RuntimeError("no lead-in found for the cavity wall")
    ops.append(_op(f"FINISH CAVITY WALL + {C.edge_chamfer:g} X 45 DEG FLOOR CHAMFER (CLIMB)", p))

    allowed = pocket.buffer(-t14.r).difference(to_m(teeth.slices(Z_FLOOR + C.rib_chamfer + 1e-4)).buffer(t14.r - 0.01))
    ops += teeth_finish(teeth, feet, floor_r, allowed, prof, setup, walls=Polygon(o.polyline(0.2)))

    # T6: overflow groove and vents
    p = _p(6, K["groove"], setup)
    g = ring_m(ring(o, M.land + M.groove_w / 2))
    cam.trace_closed(p, g, [z for z, _ in levels(0.0, -M.groove_d, K["groove"].ap)])
    ops.append(_op(f"OVERFLOW GROOVE {M.groove_w:g} X {M.groove_d:g}", p))
    p = _p(6, K["vent"], setup)
    for v in lay.vents:
        a, b = vent_span(o, v)
        cam.trace_open(p, [pt_m(*a), pt_m(*b)], [z for z, _ in levels(0.0, -M.vent_d, K["vent"].ap)])
    ops.append(_op(f"VENTS {M.vent_w:g} X {M.vent_d:g}", p))
    return ops


def clamp_face(o: Outline, prof: str, setup: Setup, outlines, lay) -> list[Op]:
    """Clamp plate, teeth side up: seat face at Z-10 with the paddle's top-flute teeth, notches."""
    K = CUTS[prof]
    teeth = Teeth(o, +1)
    plate = to_m(plate_outline(outlines)).buffer(1.0)               # 1 mm into the profile kerf
    t1, t3, t14 = (TOOLS[n] for n in (1, 3, 14))
    ops = []
    p = _p(1, K["rough_clamp"], setup)
    lv = [(z, plate.buffer(-t1.r), za) for z, za in levels(0.0, Z_TOP, K["rough_clamp"].ap)]
    for z, za in levels(Z_TOP, Z_FLOOR + STOCK_FLOOR, K["rough_clamp"].ap):
        lv.append((z, cam.minus_islands(plate.buffer(-t1.r), to_m(teeth.rough_islands(z)), t1.r + STOCK_WALL), za))
    cam.raster_pocket(p, lv)
    ops.append(_op(f"FACE TOOTH TIPS Z{Z_TOP:g}, CLEAR TO SEAT Z{Z_FLOOR + STOCK_FLOOR:g}", p))
    swept = swept_at(p, lv[-1][0], t1.r)                           # cleared to the last level

    feet = to_m(teeth.slices(Z_FLOOR + 1e-4))
    seat_r = cam.minus_islands(plate.buffer(-t3.r), feet, t3.r)
    p = _p(3, K["floor"], setup)
    cam.raster_pocket(p, [(Z_FLOOR, seat_r, Z_FLOOR + STOCK_FLOOR)],
                      safe=seat_r.intersection(swept.buffer(-(t3.r - 0.02))))
    ops.append(_op(f"FINISH SEAT FACE Z{Z_FLOOR:g} UP TO THE TOOTH ROOTS", p))
    p = _p(3, K["notch"], setup)
    for n in lay.notches:
        rect = to_m(notch_rect(n))
        cam.raster_pocket(p, [(z, rect.buffer(-t3.r, join_style="mitre"), za)
                              for z, za in levels(Z_FLOOR, Z_FLOOR - M.notch_h, K["notch"].ap)])
    ops.append(_op(f"PRY NOTCHES {M.notch_w:g} X {M.notch_depth:g} X {M.notch_h:g} DEEP IN THE SEAT", p))

    allowed = plate.buffer(-t14.r).difference(to_m(teeth.slices(Z_FLOOR + C.rib_chamfer + 1e-4)).buffer(t14.r - 0.01))
    ops += teeth_finish(teeth, feet, seat_r, allowed, prof, setup)
    return ops


def profile_op(outlines, prof: str, setup: Setup, depth: float, stop: str = "") -> Op:
    K = CUTS[prof]
    t1 = TOOLS[1]
    plate = to_m(plate_outline(outlines))
    rough = loop_coords(plate.buffer(t1.r + STOCK_WALL, join_style="round", quad_segs=32), clockwise=True)
    fin = loop_coords(plate.buffer(t1.r, join_style="round", quad_segs=32), clockwise=True)   # climb, plate side
    p = _p(1, K["profile"], setup)
    cam.profile(p, rough, -depth - 0.5, STOCK_WALL, fin)
    return _op(f"OUTER PROFILE THROUGH {depth:g} (+0.5 INTO THE FIXTURE RELIEF)", p, stop=stop)


def drill_ops(prof: str, t: float, lay) -> list[Op]:
    K = CUTS[prof]
    bolts = cam.order_points([pt_m(*b) for b in lay.bolts], start=(BLANK[0], 0.0))
    dowels = cam.order_points([pt_m(*d) for d in lay.dowels], start=bolts[-1])
    n = len(bolts)
    return [
        cam.drill(f"SPOT {n} BOLT HOLES (0.4 X 45 DEG CHAMFER)", TOOLS[7], K["spot"], "spot", bolts,
                  -(M.bolt_d / 2 + 0.4)),
        cam.drill("SPOT 2 DOWEL HOLES", TOOLS[7], K["spot"], "spot", dowels, -(M.dowel_d / 2 + 0.4)),
        cam.drill(f"DRILL {n} X D{M.bolt_d:g} THRU (PECK)", TOOLS[8], K["drill66"], "peck", bolts, -(t + 2.5)),
        cam.drill("DRILL 2 X D5.8 THRU (DOWEL PILOT)", TOOLS[9], K["drill58"], "peck", dowels, -(t + 2.5)),
        cam.drill(f"REAM 2 X D{M.dowel_d:g} H7 THRU", TOOLS[10], K["ream"], "ream", dowels, -(t + 1.0)),
    ]


def fixture_ops(prof: str, outlines, lay, setup: Setup) -> list[Op]:
    K = CUTS[prof]
    bolts = cam.order_points([pt_m(*b) for b in lay.bolts], start=(FIXTURE[0], 0.0))
    dowels = [pt_m(*d) for d in lay.dowels]
    studs = cam.order_points(STUDS, start=bolts[-1])
    n = len(bolts)
    ops = [
        cam.drill(f"DRILL RELIEFS D8 X 4 DEEP AT THE {n} BOLT HOLES (PLUNGE)", TOOLS[2], K["cbore"], "spot", bolts, -4.0),
        cam.drill(f"SPOT THE {n} RELIEF FLOORS", TOOLS[7], K["spot"], "spot", bolts, -4.5),
        cam.drill("SPOT 2 DOWEL HOLES", TOOLS[7], K["spot"], "spot", dowels, -(M.dowel_d / 2 + 0.4)),
        cam.drill("SPOT 6 CLAMP-STUD HOLES", TOOLS[7], K["spot"], "spot", studs, -5.0),
        # blind holes: the fixture lies on the machine table
        cam.drill(f"DRILL {n} X D5.0 X 18 DEEP (M6 TAP DRILL, BLIND)", TOOLS[11], K["drill50"], "peck", bolts, -18.0),
        cam.drill("DRILL 6 X D8.5 X 18 DEEP (M10 TAP DRILL, BLIND)", TOOLS[12], K["drill85"], "peck", studs, -18.0),
        cam.drill("DRILL 2 X D5.8 X 14 DEEP (DOWEL PILOT, BLIND)", TOOLS[9], K["drill58"], "peck", dowels, -14.0),
        cam.drill(f"REAM 2 X D{M.dowel_d:g} H7 X 12 DEEP (PRESS FIT FOR M6 PINS)", TOOLS[10], K["ream"], "ream", dowels,
                  -12.0),
    ]
    # relief groove under the mould profile: covers the profile kerf (plate edge +0 .. +10.3) with margin
    plate = to_m(plate_outline(outlines))
    p = _p(1, K["relief"], setup)
    for off in (TOOLS[1].r - 2.0, TOOLS[1].r + STOCK_WALL + 2.0):
        rr = loop_coords(plate.buffer(off, join_style="round", quad_segs=32), clockwise=True)
        cam.trace_closed(p, rr, [z for z, _ in levels(0.0, -RELIEF_D, K["relief"].ap)])
    ops.append(_op(f"RELIEF GROOVE {RELIEF_D:g} DEEP UNDER THE PROFILE PATH", p))
    return ops


def header(prog: Program, prof: str) -> list[str]:
    return [f"{BLUEPRINT_NO} / {DIAGRAM_NO} STACK MOULD - CNC",
            f"MACHINE PROFILE: {prof.upper()} - CHECK FEEDS AND SPEEDS FOR YOUR MACHINE",
            f"MATERIAL: {MATERIAL if prog.plate != 'fixture' else 'ALUMINIUM 6061, 20 MM'}",
            f"STOCK: {BLANK[2] - BLANK[0]:g} X {BLANK[3] - BLANK[1]:g} X {prog.stock_t:g}" if prog.plate != "fixture" else
            f"STOCK: {FIXTURE[2] - FIXTURE[0]:g} X {FIXTURE[3] - FIXTURE[1]:g} X {FIXTURE_T:g}",
            "G54: X0 = PADDLE BUTT REFERENCE (HANDLE TOWARDS -X), Y0 = CENTRE LINE, Z0 = TOP OF STOCK",
            f"DOWEL PINS AT X{num_s(pt_m(*layout_cache()[1].dowels[0])[0])} Y+/-{num_s(abs(pt_m(*layout_cache()[1].dowels[0])[1]))}",
            "UNITS MM. VERIFY IN SIMULATION BEFORE RUNNING."]


def num_s(v: float) -> str:
    return f"{v:.2f}"


def programs(prof: str = "vmc") -> list[Program]:
    """All programs of the mould for one machine profile."""
    outlines, lay = layout_cache()
    pair = (outlines[TOP], outlines[BOTTOM])
    progs = []

    s0 = Setup(obstacles=[])
    pr = Program(100, "OP00_fixture_plate", "FIXTURE PLATE (OP 00)", "fixture", FIXTURE_T, s0)
    pr.ops = fixture_ops(prof, pair, lay, s0)
    progs.append(pr)

    s10 = Setup(obstacles=obstacles("clamped"))
    for num_, key, title, t in ((110, "OP10_main_plate_drill", "MAIN PLATE - OP 10 DRILL AND REAM", STOCK_T["main"]),
                                (210, "OP10_clamp_plates_drill", "CLAMP PLATES (TOP + BOTTOM) - OP 10 DRILL AND REAM",
                                 STOCK_T["clamp"])):
        pr = Program(num_, key, title, "main" if t == STOCK_T["main"] else "clamp", t, s10)
        pr.ops = drill_ops(prof, t, lay)
        progs.append(pr)

    sb = Setup(obstacles=obstacles("bolted"))
    pr = Program(120, "OP20_main_plate_face_A_elongated", f"MAIN PLATE - OP 20 FACE A ({outlines[TOP].spec.name})",
                 "main", STOCK_T["main"], sb, face=TOP)
    pr.ops = cavity_face(outlines[TOP], prof, sb, pair, lay)
    progs.append(pr)
    pr = Program(130, "OP30_main_plate_face_B_hybrid", f"MAIN PLATE - OP 30 FACE B ({outlines[BOTTOM].spec.name}) + PROFILE",
                 "main", STOCK_T["main"], sb, face=BOTTOM)
    pr.ops = cavity_face(outlines[BOTTOM], prof, sb, pair, lay) + [profile_op(pair, prof, sb, STOCK_T["main"])]
    progs.append(pr)

    sc = Setup(obstacles=obstacles("clamped"))
    for num_, key, title, face in ((220, "OP20_top_clamp_plate", "TOP CLAMP PLATE - OP 20 TEETH + PROFILE", TOP),
                                   (320, "OP20_bottom_clamp_plate", "BOTTOM CLAMP PLATE - OP 20 TEETH + PROFILE", BOTTOM)):
        pr = Program(num_, key, title, "clamp", STOCK_T["clamp"], sc, face=face)
        stop = (f"FIT THE {len(lay.bolts)} BOLTS M6 X 25 THROUGH THE FLANGE INTO THE FIXTURE (HEADS ON THE SEAT FACE), "
                "KEEP THE TOE CLAMPS ON THE WASTE, CYCLE START")
        pr.ops = clamp_face(outlines[face], prof, sc, pair, lay) + [profile_op(pair, prof, sc, STOCK_T["clamp"], stop)]
        progs.append(pr)
    for pr in progs:
        pr.header = header(pr, prof)
    return progs
