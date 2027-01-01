"""Parametric 2-D geometry of the paddle outline.

Coordinate system (mm)
    x : across the paddle, 0 on the centre line, + to the right (face view)
    y : along the paddle, 0 at the butt end of the handle, + towards the tip
    z : through the thickness, 0 on the mid-plane

The outline is a closed loop of straight lines and tangent (G1) arcs listed
counter-clockwise.  Every value that is not an input parameter (tangent points,
arc centres, the side-straight length, ...) is derived here, so changing one
parameter keeps the whole profile consistent.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

Pt = tuple[float, float]


def _pt(c: Pt, r: float, a: float) -> Pt:
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def _mx(p: Pt) -> Pt:
    return (-p[0], p[1])


@dataclass(frozen=True)
class Line:
    p0: Pt
    p1: Pt

    @property
    def length(self) -> float:
        return math.dist(self.p0, self.p1)

    def tangent(self, t: float) -> Pt:
        dx, dy = self.p1[0] - self.p0[0], self.p1[1] - self.p0[1]
        n = math.hypot(dx, dy)
        return (dx / n, dy / n)

    def sample(self, step: float) -> list[Pt]:
        n = max(1, math.ceil(self.length / step))
        return [(self.p0[0] + (self.p1[0] - self.p0[0]) * i / n,
                 self.p0[1] + (self.p1[1] - self.p0[1]) * i / n) for i in range(n + 1)]

    def mirrored(self) -> "Line":
        return Line(_mx(self.p1), _mx(self.p0))

    def area_term(self) -> float:
        return 0.5 * (self.p0[0] * self.p1[1] - self.p1[0] * self.p0[1])


@dataclass(frozen=True)
class Arc:
    c: Pt
    r: float
    a0: float       # start angle [rad]
    sweep: float    # signed sweep [rad], + = counter-clockwise

    @property
    def a1(self) -> float:
        return self.a0 + self.sweep

    @property
    def p0(self) -> Pt:
        return _pt(self.c, self.r, self.a0)

    @property
    def p1(self) -> Pt:
        return _pt(self.c, self.r, self.a1)

    @property
    def length(self) -> float:
        return abs(self.sweep) * self.r

    @property
    def ccw(self) -> bool:
        return self.sweep > 0

    def point(self, t: float) -> Pt:
        return _pt(self.c, self.r, self.a0 + t * self.sweep)

    def tangent(self, t: float) -> Pt:
        a = self.a0 + t * self.sweep
        s = 1.0 if self.sweep > 0 else -1.0
        return (-math.sin(a) * s, math.cos(a) * s)

    def sample(self, step: float) -> list[Pt]:
        n = max(2, math.ceil(self.length / step))
        return [self.point(i / n) for i in range(n + 1)]

    def mirrored(self) -> "Arc":
        return Arc(_mx(self.c), self.r, math.pi - self.a1, self.sweep)

    def area_term(self) -> float:
        (x0, y0), (x1, y1) = self.p0, self.p1
        return 0.5 * (self.r ** 2 * self.sweep + self.c[0] * (y1 - y0) - self.c[1] * (x1 - x0))


Segment = Line | Arc


@dataclass(frozen=True)
class PaddleSpec:
    """Design inputs.  All lengths in mm, angles in degrees."""
    key: str
    name: str
    drawing_no: str
    length: float = 390.0           # overall length, butt of the printed handle to the tip
    width: float = 200.0            # blade width
    handle_length: float = 130.0    # the printed handle, butt to the split line: the end of the straight 30 mm
                                    # section, where the carbon blade's throat starts
    handle_width: float = 30.0      # width of the blade's end at the split line, where the R15 throat fillets start
    thickness: float = 16.0         # = Construction.thickness: 3 + 10 + 3 (checked)
    body_from: float = 130.0        # the carbon body (skins + rib support) starts here: at the split line, so the
                                    # carbon is only the 26 cm blade and the handle is fully printed
    head: str = "square"            # "square" (corner radii) or "dome"
    corner_r: float = 48.0          # square head: tip corner radius
    dome_r: float = 150.0           # dome head: crown radius
    dome_shoulder_r: float = 30.0   # dome head: crown-to-side blend radius
    shoulder_r: float = 25.0        # convex radius where the side turns into the taper
    taper_deg: float = 30.0         # taper below horizontal, side -> handle
    throat_r: float = 15.0          # concave fillet blending taper into the handle

    @property
    def blade_length(self) -> float:
        return self.length - self.handle_length

    @property
    def body_length(self) -> float:
        """Length of the carbon body (face plates / rib core): the blade, split line to tip."""
        return self.length - self.body_from



@dataclass(frozen=True)
class Construction:
    """Sandwich lay-up and wave-rib core shared by both paddles (mm)."""
    face_t: float = 3.0          # carbon-fibre face sheet, top and bottom (identical parts)
    core_t: float = 10.0         # rib core height between the face sheets
    frame_w: float = 5.0         # closed perimeter frame of the rib core (covers the whole side); REV Q 5 (was 10)
    rib_layout: str = "frame_in"  # "frame_in" (REV Q): from the frame inward a groove, then n_side_ribs times a
                                 # rib and a groove, each rib_pitch / 2 wide at the mid-plane; the middle rib on the
                                 # centre line takes the rest of the width (Elongated 42, Hybrid 32).
                                 # "periodic" (REV B-P): a wave of rib_pitch with rib_phase, clipped by the frame
    n_side_ribs: int = 2         # frame_in: ribs (top lands) each side of the middle rib
    rib_pitch: float = 29.6      # frame_in: rib + groove at the mid-plane (14.8 + 14.8);
                                 # periodic: wave length, crest to crest (REV K-P: 21.2, 8 waves)
    rib_phase: float = 0.5       # periodic only: crest offset from the centre line, in pitches (0.5: a trough
                                 # on the centre line, the crests symmetric either side)
    rib_profile: str = "square"  # "square": flat lands against each face joined by webs square to the
                                 # faces; "sine": the sinusoidal wave of REV B-J, crests cut flat into lands
    rib_t: float = 1.6           # wave-rib wall (sheet) thickness
    rib_draft: float = 1.5       # square profile: the webs lean this many degrees, so every flute (and the
                                 # mould tooth that forms it) is wider at its open face and releases
    rib_chamfer: float = 0.5     # square profile: 45 deg chamfer along every mould tooth, at its tip (lead-in, so
                                 # the plates close smoothly; fills the rib's inner land/web corner) and at its
                                 # root (breaks the rib's outer land/web edge): the bends keep their thickness
    edge_chamfer: float = 0.5    # 45 deg chamfer where each mould cavity's floor meets its wall: the rib support's
                                 # perimeter edge on its bottom face
    rib_amp: float = 5.2         # sine profile: centre-line amplitude; crests are cut flat at the faces = lands
    solid_to: float = 175.0      # core is solid from its end (the split line) up to here: the throat, which the
                                 # printed handle's prongs grip and bolt through (HandleSpec.top)
    runout_len: float = 10.0     # flute run-out: 45 deg ramp, longest at the flute's open face so the mould
                                 # tooth pulls straight out (and it prints without support); 0 = square

    @property
    def thickness(self) -> float:
        return 2 * self.face_t + self.core_t


CONSTRUCTION = Construction()


@dataclass(frozen=True)
class GripInterface:
    """The rev-8 printed grip family (branch claude/kind-volta-vs8ck6, pickleball_grips) as it was made: a sleeve
    with a slot along its axis.  REV N builds the printed handle from one of these grips (paddle.grip), so only
    the slot and slits matter here: they are filled.  The grip's own frame (z along its axis, slot wide axis x)
    maps to the paddle as x -> x, z -> y, y -> -z."""
    length: float = 135.0        # butt face to the top of the grip
    base: float = 5.0            # solid base under the slot
    slot_w: float = 30.2         # REV M handle width 30 + 0.2 clearance
    slot_t: float = 16.0         # as the user marked it (fit-test coupon: 15.6 / 16.0 / 16.4)
    slit_from: float = 115.0     # both 30-mm-direction end walls are open from here to the top


GRIP = GripInterface()


@dataclass(frozen=True)
class HandleSpec:
    """REV N printed handle: the whole 13 cm handle is 3-D printed, and the carbon is only the 26 cm blade.

    The handle's top splits into two prongs that grip the blade's throat on both faces from the split line
    up to y = length + prong_len, bonded with epoxy and held by 2 M4 bolts through the blade's solid throat.
    The outside is one of the ten rev-8 grip designs: paddle.grip.handle_mesh fills the grip's slot and
    hollow core, gives it a smooth collar that runs on into the prongs, and cuts the slot and the bolt holes."""
    length: float = 130.0        # butt face to the split line (= PaddleSpec.handle_length): where the carbon starts
    collar_from: float = 114.0   # the smooth collar runs from here up into the prongs
    collar_ref: float = 100.0    # height of the grip section whose convex hull is the collar and prong outline
    prong_len: float = 45.0      # the prongs grip the blade from the split line to y = 175
    prong_clear: float = 0.2     # bond line each face: slot = blade thickness + 2 x 0.2
    slot_gap: float = 0.5        # epoxy gap between the slot floor and the blade's end
    taper_len: float = 15.0      # each prong tapers over its last 15 mm ...
    tip_t: float = 1.5           # ... to 1.5 mm at the tip, so the stiffness steps down gently
    tip_r: float = 8.0           # plan radius of the prong tip corners
    slot_r: float = 1.0          # fillets along the slot floor corners (the prong roots); the blade end clears them
    bolt_y: tuple = (144.0, 156.0)   # M4 bolts on the centre line, through the prongs and the blade's solid throat:
                                     # clear of the first 10 mm, where the prongs still carry the whole moment
    bolt_hole: float = 4.3       # clearance, prongs and blade
    cbore_d: float = 7.5         # front prong: counterbore for a DIN 912 M4 head (7.0 x 4.0)
    cbore_depth: float = 4.5
    nut_af: float = 7.2          # back prong: hex pocket for a DIN 934 M4 nut (7 AF x 3.2)
    nut_depth: float = 4.5
    screw_len: float = 25.0      # DIN 912 M4 x 25: from the counterbore floor through the nut
    screw_head_d: float = 7.0
    screw_head_h: float = 4.0
    nut_h: float = 3.2
    material: str = "PETG"       # tougher than PLA under impact; PA-CF is stronger across the layers
    density: float = 1.27        # g/cm3, solid
    walls: float = 1.8           # 4 perimeters of a 0.45 mm line ...
    infill: float = 0.25         # gyroid below solid_from ...
    solid_from: float = 45.0     # ... and solid (100 %) from here up: the hand's moment grows towards the top of the
                                 # hand and the whole moment passes through the printed section (a height-range modifier)
    allow_layers: float = 25.0   # MPa, tension across the layers (it prints butt down, so bending pulls the layers
                                 # apart): PETG ~25-30, PLA ~25, PA-CF ~35
    allow_bearing: float = 50.0  # MPa, PETG under a bolt
    bond_allow: float = 8.0      # MPa, lap shear of a structural methacrylate adhesive on abraded PETG and carbon
    E: float = 2100.0            # MPa, PETG

    def slot(self, sp: "PaddleSpec") -> tuple[float, float]:
        """Slot between the prongs: thickness and floor height for paddle sp."""
        return sp.thickness + 2 * self.prong_clear, sp.handle_length - self.slot_gap

    @property
    def top(self) -> float:
        """Prong tips."""
        return self.length + self.prong_len


HANDLE = HandleSpec()


ELONGATED = PaddleSpec(key="elongated", name="ELONGATED", drawing_no="PB-EL-001",
                       width=200.0, head="square", corner_r=48.0)
HYBRID = PaddleSpec(key="hybrid", name="HYBRID", drawing_no="PB-HY-001",
                    width=190.0, head="dome", dome_r=150.0, dome_shoulder_r=30.0)
DESIGNS = (ELONGATED, HYBRID)


@dataclass
class Outline:
    spec: PaddleSpec
    segments: list[Segment]
    pts: dict[str, Pt] = field(default_factory=dict)        # right-hand key points
    centres: dict[str, tuple[Pt, float]] = field(default_factory=dict)  # name -> (centre, R)
    info: dict[str, float] = field(default_factory=dict)

    # -- derived properties ------------------------------------------------
    @property
    def area(self) -> float:
        return sum(s.area_term() for s in self.segments)

    @property
    def perimeter(self) -> float:
        return sum(s.length for s in self.segments)

    def polyline(self, step: float = 0.5) -> list[Pt]:
        out: list[Pt] = []
        for s in self.segments:
            pts = s.sample(step)
            out.extend(pts if not out else pts[1:])
        return out[:-1]  # closed: last == first

    def bbox(self) -> tuple[float, float, float, float]:
        p = self.polyline(0.2)
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        return min(xs), min(ys), max(xs), max(ys)

    def half_width_at(self, y: float) -> float:
        """Half width of the profile at height y (max |x| of the outline crossing)."""
        best = 0.0
        p = self.polyline(0.1)
        for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
            if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
                x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
                best = max(best, abs(x))
        return best

    def distance_to(self, q: Pt) -> float:
        best = math.inf
        for s in self.segments:
            if isinstance(s, Line):
                (x0, y0), (x1, y1) = s.p0, s.p1
                dx, dy = x1 - x0, y1 - y0
                t = max(0.0, min(1.0, ((q[0] - x0) * dx + (q[1] - y0) * dy) / (dx * dx + dy * dy)))
                d = math.hypot(q[0] - x0 - t * dx, q[1] - y0 - t * dy)
            else:
                a = math.atan2(q[1] - s.c[1], q[0] - s.c[0])
                lo, hi = sorted((s.a0, s.a1))
                k = (a - lo) % (2 * math.pi)
                if k <= hi - lo + 1e-12:
                    d = abs(math.hypot(q[0] - s.c[0], q[1] - s.c[1]) - s.r)
                else:
                    d = min(math.dist(q, s.p0), math.dist(q, s.p1))
            best = min(best, d)
        return best


def _taper(spec: PaddleSpec) -> dict:
    """Convex shoulder arc -> straight taper -> concave throat fillet (right side)."""
    a, h, t = spec.width / 2, spec.handle_width / 2, spec.handle_length
    r1, r2, b = spec.shoulder_r, spec.throat_r, math.radians(spec.taper_deg)
    sb, cb, tb = math.sin(b), math.cos(b), math.tan(b)
    y1 = t + (r1 + r2) * cb + tb * (a - h - (r1 + r2) * (1 - sb))   # side tangent height
    p2 = (h + r2 - r2 * sb, t + r2 * cb)                          # throat fillet -> taper
    p1 = (a - r1 + r1 * sb, y1 - r1 * cb)                         # taper -> shoulder arc
    if p1[0] < p2[0]:
        raise ValueError(f"{spec.key}: shoulder and throat radii overlap - taper line has negative length")
    return dict(y1=y1, p1=p1, p2=p2, c_throat=(h + r2, t), c_shoulder=(a - r1, y1))


def build(spec: PaddleSpec) -> Outline:
    """Outline of the carbon body (face plates / rib core) from y = body_from: the blade above the split line
    y = handle_length (and the straight 30 mm section below it, if body_from is lower).  The printed handle fills
    y = 0 .. handle_length."""
    a, h, t, L = spec.width / 2, spec.handle_width / 2, spec.handle_length, spec.length
    y0 = spec.body_from
    b = math.radians(spec.taper_deg)
    tp = _taper(spec)
    y1, p1, p2 = tp["y1"], tp["p1"], tp["p2"]

    right: list[Segment] = ([Line((h, y0), (h, t))] if t - y0 > 1e-9 else []) + [   # handle side, if any
        Arc(tp["c_throat"], spec.throat_r, math.pi, -(math.pi / 2 - b)),      # throat fillet (concave)
        Line(p2, p1),                                                        # taper
        Arc(tp["c_shoulder"], spec.shoulder_r, -(math.pi / 2 - b), math.pi / 2 - b),  # shoulder (convex)
    ]
    pts = {"butt": (h, y0), "throat": (h, t), "taper_lo": p2, "taper_hi": p1, "side_lo": (a, y1)}
    centres = {"throat": (tp["c_throat"], spec.throat_r), "shoulder": (tp["c_shoulder"], spec.shoulder_r)}
    info: dict[str, float] = {}

    if spec.head == "square":
        rc = spec.corner_r
        y_top = L - rc
        if y_top < y1:
            raise ValueError(f"{spec.key}: corner radius too large for the side length")
        cc = (a - rc, L - rc)
        right += [Line((a, y1), (a, y_top)),
                  Arc(cc, rc, 0.0, math.pi / 2),
                  Line((a - rc, L), (0.0, L))]
        pts.update(side_hi=(a, y_top), crown=(a - rc, L))
        centres["corner"] = (cc, rc)
    elif spec.head == "dome":
        rd, rs = spec.dome_r, spec.dome_shoulder_r
        cd = (0.0, L - rd)
        dx = a - rs
        ys = cd[1] + math.sqrt((rd - rs) ** 2 - dx ** 2)
        cs = (dx, ys)
        th = math.atan2(cs[1] - cd[1], cs[0] - cd[0])
        tpt = _pt(cd, rd, th)
        if ys < y1:
            raise ValueError(f"{spec.key}: dome too deep for the side length")
        right += [Line((a, y1), (a, ys)),
                  Arc(cs, rs, 0.0, th),
                  Arc(cd, rd, th, math.pi / 2 - th)]
        pts.update(side_hi=(a, ys), crown=tpt)
        centres.update(dome_shoulder=(cs, rs), dome=(cd, rd))
        info["dome_rise"] = L - ys
    else:
        raise ValueError(spec.head)

    # left half: mirror and reverse, then merge the two half-lines on the centre line
    left = [s.mirrored() for s in reversed(right)]
    segs: list[Segment] = []
    for s in right[:-1] if spec.head == "square" else right:
        segs.append(s)
    if spec.head == "square":
        segs.append(Line(right[-1].p0, left[0].p1))           # full-width tip edge
        segs.extend(left[1:])
    else:
        segs.extend(left)
    segs.append(Line(left[-1].p1, right[0].p0))               # butt edge (-h,y0) -> (h,y0)

    info.update(
        side_straight=pts["side_hi"][1] - y1,
        taper_length=math.dist(p1, p2),
        shoulder_tangent_y=y1,
        side_top_y=pts["side_hi"][1],
        # where the taper line (extended) meets the handle edge / the blade side
        throat_vertex_y=p2[1] - (p2[0] - h) * math.tan(b),
        shoulder_vertex_y=p1[1] + (a - p1[0]) * math.tan(b),
    )
    o = Outline(spec, segs, pts, centres, info)
    check(o)
    return o


def check(o: Outline) -> None:
    """Assert the loop is closed, G1-continuous and has the specified size."""
    segs = o.segments
    for s0, s1 in zip(segs, segs[1:] + segs[:1]):
        assert math.dist(s0.p1, s1.p0) < 1e-6, ("gap", s0, s1)
    # tangent continuity everywhere except the four butt corners / two tip corners of the square edge
    kinks = 0
    for s0, s1 in zip(segs, segs[1:] + segs[:1]):
        t0, t1 = s0.tangent(1.0), s1.tangent(0.0)
        if abs(t0[0] * t1[1] - t0[1] * t1[0]) > 1e-6 or t0[0] * t1[0] + t0[1] * t1[1] < 0:
            kinks += 1
    assert kinks == 2, f"expected only the 2 butt corners, found {kinks} corners"
    x0, y0, x1, y1 = o.bbox()
    sp = o.spec
    assert abs((x1 - x0) - sp.width) < 1e-3 and abs(y0 - sp.body_from) < 1e-3 and abs(y1 - sp.length) < 1e-3, \
        (x0, y0, x1, y1)
    assert o.area > 0, "outline must be counter-clockwise"
    assert abs(sp.thickness - CONSTRUCTION.thickness) < 1e-9, (sp.thickness, CONSTRUCTION.thickness)


if __name__ == "__main__":
    for sp in DESIGNS:
        o = build(sp)
        print(f"{sp.name:10s} area={o.area/100:7.1f} cm2  perimeter={o.perimeter:6.1f} mm")
        for k, v in o.pts.items():
            print(f"   {k:10s} ({v[0]:7.2f}, {v[1]:7.2f})")
        for k, (c, r) in o.centres.items():
            print(f"   centre {k:14s} R{r:<6g} ({c[0]:7.2f}, {c[1]:7.2f})")
        for k, v in o.info.items():
            print(f"   {k:20s} {v:8.2f}")
