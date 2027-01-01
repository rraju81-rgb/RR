"""Wave-rib geometry shared by the solid model and the drawings (pure math, mm).

The rib is a corrugated sheet of thickness t (rib_t) between the face sheets, z = -h .. +h with
h = core_t / 2, its flutes running along the paddle.  Two layouts across the width (Construction.rib_layout):
  frame_in - (REV Q, square profile only) counted from the frame's inner edge where the paddle is widest
             (a_in = width / 2 - frame_w): a groove (a bottom land under a top flute), then n_side_ribs
             times a rib (a top land over a bottom flute) and a groove, each rib_pitch / 2 wide at the
             mid-plane; the middle rib on the centre line takes the rest.  The layout depends on the
             paddle, so the functions that draw it take a_in (inner_half(spec)).
  periodic - (REV B-P) crests (top bond lands) at x = (k + phase) pitch, so phase 0 puts a crest on the
             paddle centre line x = 0 and phase 0.5 a trough, with the crests symmetric either side.
Two profiles (Construction.rib_profile):
  square - flat lands lying against each face sheet, joined by webs square to the faces.  The webs
           lean by the draft angle, alternately, so that every flute is wider at its open face.
  sine   - the centre line z = A cos(2 pi (x / pitch - phase)); the two surfaces are offset by half
           the wall thickness along the normal and cut flat where they pass the face-sheet plane,
           which forms the bond lands.
"""
from __future__ import annotations

import math

import numpy as np

from .geometry import CONSTRUCTION as C


def is_square() -> bool:
    return C.rib_profile == "square"


def rib_name() -> str:
    """The rib as named on the drawings."""
    if frame_in():
        return "SQUARE-PROFILE RIB"
    return "SQUARE-WAVE RIB" if is_square() else "WAVE RIB"


def frame_in() -> bool:
    """True for the REV Q layout: ribs counted from the frame inward, a wide middle rib on the centre line."""
    return is_square() and C.rib_layout == "frame_in"


def inner_half(spec) -> float:
    """Half width of the frame's inner edge where the paddle is widest: the frame_in layout starts there."""
    return spec.width / 2 - C.frame_w


def webs(a_in: float) -> list[float]:
    """frame_in: mid-plane x (> 0) of the webs between the lands, from the middle rib outward."""
    w = C.rib_pitch / 2
    return sorted(a_in - w * k for k in range(1, 2 * C.n_side_ribs + 2))


def middle_width(a_in: float) -> float:
    """frame_in: width of the middle rib at the mid-plane (between its two web centre lines)."""
    return 2 * webs(a_in)[0]


def _lands(x0: float, x1: float, a_in: float | None = None) -> list[tuple[float, float, int]]:
    """Mid-plane intervals (lo, hi, side) of the lands that cover x0 .. x1, in order: side +1 a top land
    (against the top face sheet, over a bottom flute), -1 a bottom land (under a top flute).  Each land ends at
    the mid-plane crossing of the web beside it; the outer ends run past x0 and x1."""
    big = max(abs(x0), abs(x1)) + 50.0
    if frame_in():
        if a_in is None:
            raise ValueError("the frame_in rib layout depends on the paddle: pass a_in = wave.inner_half(spec)")
        b = webs(a_in)
        edges = [-big] + [-x for x in reversed(b)] + b + [big]
        n = len(b)
        ivs = [(edges[i], edges[i + 1], +1 if abs(i - n) % 2 == 0 else -1) for i in range(len(edges) - 1)]
    else:
        lam, ph = C.rib_pitch, C.rib_phase
        q = lam / 4
        ivs = []
        for k in range(math.floor(x0 / lam - ph) - 1, math.ceil(x1 / lam - ph) + 2):
            xc = (k + ph) * lam                                # a crest: middle of a top land
            ivs += [(xc - q, xc + q, +1), (xc + q, xc + 3 * q, -1)]
    return [iv for iv in ivs if iv[1] > x0 - 1.0 and iv[0] < x1 + 1.0]


# --------------------------------------------------------------------------- sine profile
def surface_point(u: float, s: int, amp: float | None = None) -> tuple[float, float]:
    """(x, z) of the upper (s = +1) / lower (s = -1) rib surface at centre-line parameter u (sine)."""
    A = C.rib_amp if amp is None else amp
    k = 2 * math.pi / C.rib_pitch
    v = k * u - 2 * math.pi * C.rib_phase
    z = A * math.cos(v)
    d = -A * k * math.sin(v)
    n = math.sqrt(1 + d * d)
    return u - s * C.rib_t / 2 * d / n, z + s * C.rib_t / 2 / n


def centre_line_formula() -> str:
    """The sine centre line as printed on the drawings."""
    a, p = f"{C.rib_amp:g}", f"{C.rib_pitch:g}"
    if abs(C.rib_phase) < 1e-9:
        return f"{a}·cos(2πx/{p})"
    if abs(C.rib_phase - 0.5) < 1e-9:
        return f"−{a}·cos(2πx/{p})"
    return f"{a}·cos(2π(x/{p} − {C.rib_phase:g}))"


def channel_bounds(x_half: float, s: int, amp: float | None = None) -> list[tuple[float, float]]:
    """Centre-line parameter intervals of the open flutes on side s (+1 top, -1 bottom) for |x| <= x_half (sine).

    A flute on side s lies between two bond lands of that side; its ends are the roots of
    s * z_surface(u) = core_t / 2."""
    zlim = C.core_t / 2

    def g(u: float) -> float:                  # > 0 where the rib surface reaches the face sheet (land)
        return s * surface_point(u, s, amp)[1] - zlim
    us = np.linspace(-x_half, x_half, int(2 * x_half / C.rib_pitch * 400) + 1)
    gv = np.array([g(u) for u in us])
    roots = []
    for i in range(len(us) - 1):
        if (gv[i] > 0) != (gv[i + 1] > 0):
            a, b = us[i], us[i + 1]
            for _ in range(60):
                m = (a + b) / 2
                if (g(m) > 0) == (gv[i] > 0):
                    a = m
                else:
                    b = m
            roots.append((a + b) / 2)
    bounds = ([-x_half] if gv[0] <= 0 else []) + roots + ([x_half] if gv[-1] <= 0 else [])
    return list(zip(bounds[0::2], bounds[1::2]))


# --------------------------------------------------------------------------- square profile
def _square() -> tuple[float, float, float]:
    """(zt, a, d): height of a land's centre line, a land's centre-line length, a web's lean over its height."""
    zt = C.core_t / 2 - C.rib_t / 2
    d = 2 * zt * math.tan(math.radians(C.rib_draft))
    return zt, C.rib_pitch / 2 - d, d


def centre_line_points(x0: float, x1: float, a_in: float | None = None) -> list[tuple[float, float]]:
    """The sheet's centre line from x0 to x1 as a polyline (the exact corners of a square profile): each land
    on its centre line, ending d / 2 short of its web's mid-plane crossing, so that every web leans by the draft
    and every flute is wider at its open face."""
    if not is_square():
        lam = C.rib_pitch
        return [(x, centre_line(x)) for x in np.linspace(x0, x1, max(50, int((x1 - x0) / lam * 400)))]
    from shapely.geometry import LineString, box
    zt, _, d = _square()
    pts = []
    for lo, hi, s in _lands(x0, x1, a_in):
        pts += [(lo + d / 2, s * zt), (hi - d / 2, s * zt)]
    return list(LineString(pts).intersection(box(x0, -zt - 1.0, x1, zt + 1.0)).coords)


def _raw_sheet(x0: float, x1: float, a_in: float | None = None):
    """Shapely cross-section of the square rib sheet between x0 and x1, cut at the face sheets (sharp bends)."""
    from shapely.geometry import LineString, box
    h, lam = C.core_t / 2, C.rib_pitch
    band = LineString(centre_line_points(x0 - lam, x1 + lam, a_in)).buffer(C.rib_t / 2, cap_style="flat",
                                                                             join_style="mitre", mitre_limit=10.0)
    return band.intersection(box(x0, -h, x1, h))


def _chamfer_flute(p, s: int, c: float):
    """A flute opening to side s with the mould tooth's 45 deg chamfers: each floor corner is cut back c
    along both edges (the tooth tip; the rib's inner corner gets the material) and each opening corner is
    flared out c along the face and c down the wall (the tooth root; the rib's outer edge loses it).
    Done on the vertex list, so the new edges stay exactly on the old ones."""
    from shapely.geometry import Polygon
    h = C.core_t / 2
    zf, zo = -s * (h - C.rib_t), s * h
    pts = list(p.exterior.coords)[:-1]
    n = len(pts)

    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        return dx / L, dy / L
    out = []
    for i, q in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        kind = None
        for z_line, k in ((zf, "floor"), (zo, "open")):
            if abs(q[1] - z_line) < 1e-6 and (abs(a[1] - z_line) < 1e-6) != (abs(b[1] - z_line) < 1e-6):
                kind = k
        if kind is None:
            out.append(q)
            continue
        ua, ub = unit(q, a), unit(q, b)
        if kind == "floor":
            out += [(q[0] + c * ua[0], q[1] + c * ua[1]), (q[0] + c * ub[0], q[1] + c * ub[1])]
        elif abs(a[1] - zo) < 1e-6:                    # a along the face, b down the wall
            out += [(q[0] - c * ua[0], q[1] - c * ua[1]), (q[0] + c * ub[0], q[1] + c * ub[1])]
        else:                                          # a down the wall, b along the face
            out += [(q[0] + c * ua[0], q[1] + c * ua[1]), (q[0] - c * ub[0], q[1] - c * ub[1])]
    return Polygon(out).buffer(0)


def _flutes(x0: float, x1: float, chamfer: bool = True, a_in: float | None = None) -> list:
    """[(polygon, side)] of the square profile's flutes between x0 and x1: side +1 opens to the top face,
    -1 to the bottom, 0 neither (cut by the window).  With chamfer, the mould tooth chamfers (rib_chamfer)."""
    from shapely.geometry import box
    h, lam = C.core_t / 2, C.rib_pitch
    X0, X1 = x0 - lam, x1 + lam                        # whole flutes near the window edges
    voids = box(X0, -h, X1, h).difference(_raw_sheet(X0, X1, a_in))
    win = box(x0, -h - 2.0, x1, h + 2.0)
    out = []
    for p in getattr(voids, "geoms", [voids]):
        if p.area < 1e-6:
            continue
        up, down = _open_face(p, +1) is not None, _open_face(p, -1) is not None
        s = +1 if up and not down else (-1 if down and not up else 0)
        if chamfer and s and C.rib_chamfer > 0:
            p = _chamfer_flute(p, s, C.rib_chamfer)
        q = p.intersection(win)
        for g in getattr(q, "geoms", [q]):
            if g.geom_type == "Polygon" and g.area > 1e-6:
                out.append((g, s))
    return out


def _sheet(x0: float, x1: float, chamfer: bool = True, a_in: float | None = None):
    """Shapely cross-section of the square rib sheet between x0 and x1, cut at the face sheets, with the
    chamfered bends of the mould teeth (see _flutes)."""
    from shapely.geometry import box
    from shapely.ops import unary_union
    h = C.core_t / 2
    if not chamfer or C.rib_chamfer <= 0:
        return _raw_sheet(x0, x1, a_in)
    return box(x0, -h, x1, h).difference(unary_union([p for p, _ in _flutes(x0, x1, a_in=a_in)]))


def _open_face(p, s: int) -> tuple[float, float] | None:
    """x extent where polygon p meets the face z = s * h (None if it does not)."""
    from shapely.geometry import LineString
    h = C.core_t / 2
    seg = p.intersection(LineString([(-1e4, s * h), (1e4, s * h)]))
    return None if seg.is_empty or seg.length < 1e-6 else (seg.bounds[0], seg.bounds[2])


def channel_polygons(x_half: float, s: int, ext: float = 0.0, chamfer: bool = True,
                     a_in: float | None = None) -> list:
    """Open flutes on side s (+1 top, -1 bottom) within |x| <= x_half as shapely (x, z) polygons, each run
    `ext` past its open face, so that subtracting them from the core slab leaves the rib (square profile).
    chamfer=False gives the flutes without the mould tooth chamfers (for the tooth body dimensions).
    frame_in: the outermost grooves run on past the frame's inner edge; the frame (the outline offset by
    frame_w) trims them."""
    from shapely.geometry import box
    h = C.core_t / 2
    out = []
    for p, side in _flutes(-x_half, x_half, chamfer, a_in):
        if side != s:
            continue
        span = _open_face(p, s)
        if span is None:
            continue
        if ext > 0:
            p = p.union(box(span[0], min(s * h, s * (h + ext)), span[1], max(s * h, s * (h + ext))))
        out.append(p)
    return sorted(out, key=lambda q: q.bounds[0])


# --------------------------------------------------------------------------- both profiles
def centre_line(x: float, a_in: float | None = None) -> float:
    """z of the sheet's centre line at x."""
    if not is_square():
        return C.rib_amp * math.cos(2 * math.pi * (x / C.rib_pitch - C.rib_phase))
    xs, zs = zip(*centre_line_points(x - C.rib_pitch, x + C.rib_pitch, a_in))
    return float(np.interp(x, xs, zs))


def crests(x0: float, x1: float, a_in: float | None = None) -> list[float]:
    """x of the crests (middles of the top lands) strictly between x0 and x1."""
    if not is_square():
        k0 = math.floor(x0 / C.rib_pitch - C.rib_phase)
        xs = ((k + C.rib_phase) * C.rib_pitch for k in range(k0, k0 + int((x1 - x0) / C.rib_pitch) + 3))
        return [x for x in xs if x0 < x < x1]
    return [(lo + hi) / 2 for lo, hi, s in _lands(x0, x1, a_in) if s > 0 and x0 < (lo + hi) / 2 < x1]


def crossings(x0: float, x1: float, a_in: float | None = None) -> list[float]:
    """x where the centre line crosses the mid-plane z = 0 (the webs, for a square profile), strictly
    between x0 and x1."""
    if not is_square():
        q = C.rib_pitch / 4
        return sorted({c + d for c in crests(x0 - q, x1 + q) for d in (-q, q) if x0 < c + d < x1})
    return [hi for lo, hi, s in _lands(x0, x1, a_in)[:-1] if x0 < hi < x1]


def land_intervals(x_half: float, s: int, a_in: float | None = None) -> list[tuple[float, float]]:
    """x intervals of the bond lands on side s within |x| <= x_half (face-sheet plane)."""
    if is_square():
        from shapely.geometry import box
        h = C.core_t / 2
        strip = box(-x_half, h - 0.01, x_half, h) if s > 0 else box(-x_half, -h, x_half, -h + 0.01)
        hit = _sheet(-x_half, x_half, a_in=a_in).intersection(strip)
        return sorted((g.bounds[0], g.bounds[2]) for g in getattr(hit, "geoms", [hit]) if not g.is_empty)
    edges = [-x_half]
    for a, b in channel_bounds(x_half + C.rib_pitch, s):
        edges += [surface_point(a, s)[0], surface_point(b, s)[0]]
    edges.append(x_half)
    out = []
    for lo, hi in zip(edges[0::2], edges[1::2]):
        lo, hi = max(lo, -x_half), min(hi, x_half)
        if hi > lo + 1e-6:
            out.append((lo, hi))
    return out


NOMINAL_A_IN = 100.0                  # frame_in: any inner half width gives the same outer ribs and grooves


def land_width(amp: float | None = None) -> float:
    """Width of one bond land in the face-sheet plane (frame_in: an outer rib's top land, the same on every
    paddle; middle_land_width gives the middle one)."""
    if frame_in():
        return min(b - a for a, b in land_intervals(NOMINAL_A_IN, +1, NOMINAL_A_IN))
    x_half = 2.5 * C.rib_pitch
    if is_square():
        return next(b - a for a, b in land_intervals(x_half, +1) if -x_half < a and b < x_half)
    # lands and top flutes alternate with the pitch: land = pitch - one whole flute
    a, b = next(iv for iv in channel_bounds(x_half, +1, amp) if -x_half < iv[0] and iv[1] < x_half)
    return C.rib_pitch - (surface_point(b, +1, amp)[0] - surface_point(a, +1, amp)[0])


def middle_land_width(a_in: float) -> float:
    """frame_in: width of the middle rib's top land in the face-sheet plane."""
    return max(b - a for a, b in land_intervals(a_in, +1, a_in))


def flute_spans(a_in: float | None = None) -> dict[int, float]:
    """Widest open flute on each face, in the face-sheet plane: the span a face sheet bridges between two lands
    ({+1: top face, -1: bottom face}).  frame_in: the bottom flute under the middle rib is the widest."""
    x_half = a_in if frame_in() else 2.5 * C.rib_pitch
    out = {}
    for s in (+1, -1):
        lands = land_intervals(x_half, s, a_in)
        out[s] = max(lands[i + 1][0] - lands[i][1] for i in range(len(lands) - 1))
    return out


def wall_polygon(x0: float, x1: float, n: int = 400, a_in: float | None = None) -> list[tuple[float, float]]:
    """Cross-section (x, z) of the rib wall between x0 and x1, clipped flat at the face sheets."""
    if is_square():
        sheet = _sheet(x0, x1, a_in=a_in)
        if sheet.geom_type != "Polygon":
            sheet = max(sheet.geoms, key=lambda g: g.area)
        return list(sheet.exterior.coords)
    h = C.core_t / 2
    us = np.linspace(x0, x1, n)
    top = [surface_point(u, +1) for u in us]
    bot = [surface_point(u, -1) for u in us]
    top = [(x, min(z, h)) for x, z in top if x0 <= x <= x1]
    bot = [(x, max(z, -h)) for x, z in bot if x0 <= x <= x1]
    return top + bot[::-1]


def under_land_wall(amp: float | None = None) -> float:
    """Wall thickness under the middle of a land: the sheet itself for a square profile,
    core_t/2 - (A - t/2) for a sine."""
    if is_square():
        return C.rib_t
    return C.core_t / 2 - ((C.rib_amp if amp is None else amp) - C.rib_t / 2)


def flute_floors(x_half: float, s: int, n: int = 41, a_in: float | None = None) -> list[list[tuple[float, float]]]:
    """For each open flute on side s: (x, z of its floor) across its open face (for the drawings)."""
    if not is_square():
        out = []
        for a, b in channel_bounds(x_half, s):
            out.append([surface_point(a + (b - a) * i / (n - 1), s) for i in range(n)])
        return out
    from shapely.geometry import LineString
    out = []
    for p in channel_polygons(x_half, s, a_in=a_in):
        xa, xb = _open_face(p, s)
        pts = []
        for x in np.linspace(xa + 1e-4, xb - 1e-4, n):
            cut = p.intersection(LineString([(x, -1e3), (x, 1e3)]))
            zs = [z for g in getattr(cut, "geoms", [cut]) for _, z in g.coords]
            if zs:
                pts.append((x, min(zs) if s > 0 else max(zs)))
        out.append(pts)
    return out


def layout_note(spec) -> str:
    """The rib layout in one line for the drawing notes (frame_in: the mid-plane widths)."""
    if frame_in():
        w = C.rib_pitch / 2
        return (f"{C.n_side_ribs} + 1 + {C.n_side_ribs} RIBS: MIDDLE RIB {middle_width(inner_half(spec)):g}, OUTER RIBS "
                f"AND GROOVES {w:g} FROM THE FRAME INWARD")
    return f"{rib_name()} λ{C.rib_pitch:g}"


def profile_note() -> str:
    """How the profile is described in section C-C of the rib-support sheet."""
    if frame_in():
        return f"SQUARE PROFILE: WEBS SQUARE TO THE FACES, {C.rib_draft:g}° DRAFT"
    if is_square():
        return f"SQUARE WAVE: WEBS SQUARE TO THE FACES, {C.rib_draft:g}° DRAFT"
    return f"CENTRE LINE z = {centre_line_formula()}"
