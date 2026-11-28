"""3-D solid model (build123d / OpenCASCADE) of the sandwich paddle and its butt fixing.

Global axes match the 2-D drawings: x across the face, y from the butt (y = 0 is the
butt face of the printed grip) to the tip, z through the thickness (z = 0 on the
mid-plane).  Lay-up: bottom CF skin, wave-rib core (moulded carbon), top CF skin, sizes from
geometry.CONSTRUCTION.  The printed grip itself is a mesh (paddle.grip).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from build123d import (Align, Axis, Box, Compound, Cylinder, Edge, Face, Kind, Location, Part, Plane, Pos, Rot,
                       Vector, Wire, chamfer, export_step, export_stl, extrude, fillet, offset)

from . import wave
from .geometry import CONSTRUCTION as C
from .geometry import GRIP, Line, Outline, PaddleSpec

# densities [g/cm^3]
DENSITY = {"cf": 1.55, "core": 1.50, "pla": 1.24, "steel": 7.9, "brass": 8.5}   # core: moulded chopped carbon/epoxy


@dataclass
class PartDef:
    name: str
    shape: object
    material: str          # key of DENSITY / render material
    colour: tuple[float, float, float]


def outline_face(o: Outline, z: float = 0.0) -> Face:
    edges = []
    for s in o.segments:
        if isinstance(s, Line):
            edges.append(Edge.make_line((s.p0[0], s.p0[1], z), (s.p1[0], s.p1[1], z)))
        else:
            m = s.point(0.5)
            edges.append(Edge.make_three_point_arc((s.p0[0], s.p0[1], z), (m[0], m[1], z), (s.p1[0], s.p1[1], z)))
    return Face(Wire(edges))


def flute_channel_faces(x_half: float, y0: float, ext: float = 1.0) -> list[tuple[int, Face]]:
    """XZ faces of the open flutes above and below the wave rib.

    Each channel is bounded by the rib surface between two bond lands (where the
    rib meets the face sheet) and is closed `ext` beyond the core faces, so that
    subtracting it from the solid core slab leaves exactly the clipped wave."""
    zlim = C.core_t / 2
    faces = []
    if wave.is_square():                     # straight-sided flutes: faces straight from the polygons
        for s in (+1, -1):
            for poly in wave.channel_polygons(x_half, s, ext):
                pts = [Vector(*_xz(p, y0)) for p in list(poly.exterior.coords)[:-1]]
                faces.append((s, Face(Wire.make_polygon(pts, close=True))))
        return faces
    for s in (+1, -1):
        zt = s * (zlim + ext)
        for a, b in wave.channel_bounds(x_half, s):
            n = max(6, int((b - a) / C.rib_pitch * 60))
            pts = [Vector(*_xz(wave.surface_point(u, s), y0)) for u in np.linspace(a, b, n)]
            faces.append((s, Face(Wire([Edge.make_spline(pts),
                                        Edge.make_line(pts[-1], Vector(pts[-1].X, y0, zt)),
                                        Edge.make_line(Vector(pts[-1].X, y0, zt), Vector(pts[0].X, y0, zt)),
                                        Edge.make_line(Vector(pts[0].X, y0, zt), pts[0])]))))
    return faces


def _xz(p: tuple[float, float], y: float) -> tuple[float, float, float]:
    return p[0], y, p[1]


def _runout_region(s: int, y_start: float, length: float):
    """Half-space where flutes opening towards side s (+1 top, -1 bottom) may exist.

    With length > 0 the flute end is a 45 deg ramp: the flute starts at y_start at its open face
    and reaches the wave at the far side only at y_start + length.  The flute is therefore
    longest where it opens, so the mould tooth that forms it pulls straight out (a wedge under
    the face sheet would lock the tooth in), and the ramp still prints without support."""
    h, zz = C.core_t / 2, 12.0

    def y_at(z: float) -> float:
        return y_start + length * (h - s * z) / (2 * h)
    pts = [Vector(-200, y_at(-zz), -zz), Vector(-200, y_at(zz), zz), Vector(-200, 600, zz), Vector(-200, 600, -zz)]
    face = Face(Wire([Edge.make_line(pts[i], pts[(i + 1) % 4]) for i in range(4)]))
    return extrude(face, amount=400, dir=(1, 0, 0))


def _axial_cylinder(d: float, y0: float, length: float):
    return Pos(0, y0, 0) * Rot(-90, 0, 0) * Cylinder(d / 2, length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def flute_voids(o: Outline) -> dict[int, Part]:
    """The open flutes of the rib support, {+1: opening to the top face, -1: to the bottom face}.

    Each solid runs 1 mm past its open face.  Subtracted from the slab they leave the rib support;
    in the mould they are the teeth of the top and bottom halves."""
    sp = o.spec
    f = outline_face(o, -C.core_t / 2)
    inner = offset(f, amount=-C.frame_w, kind=Kind.ARC)
    prism = extrude(inner.moved(Location((0, 0, -2))), amount=C.core_t + 4)
    y0, y1 = C.solid_to - 2, sp.length + 2
    voids = {}
    for s in (+1, -1):
        chans = [extrude(fc, amount=y1 - y0, dir=(0, 1, 0))
                 for side, fc in flute_channel_faces(sp.width / 2 + C.rib_pitch, y0) if side == s]
        region = prism & (_runout_region(s, C.solid_to, C.runout_len) if C.runout_len > 0 else
                          Pos(0, (C.solid_to + 400) / 2, 0) * Box(400, 400 - C.solid_to, 40))
        voids[s] = (Part() + chans) & region
    return voids


def core_slab(o: Outline, height: float | None = None):
    """The core's outline extruded from its bottom face (z = -core_t / 2), the bottom perimeter edge
    chamfered by edge_chamfer (the mould cavity's floor-to-wall corner)."""
    slab = extrude(outline_face(o, -C.core_t / 2), amount=C.core_t if height is None else height)
    if C.edge_chamfer > 0:
        slab = chamfer(slab.edges().group_by(Axis.Z)[0], C.edge_chamfer)
    return slab


def rib_core(o: Outline, with_hole: bool = True):
    """Closed perimeter frame + solid handle/throat zone + the wave rib (square or sine profile), one part."""
    sp = o.spec
    voids = flute_voids(o)
    core = core_slab(o) - voids[+1] - voids[-1]
    if with_hole:
        core = core - _axial_cylinder(C.insert_d, sp.cap_length, C.insert_depth) \
                    - _axial_cylinder(C.screw_relief_d, sp.cap_length, C.screw_relief_depth)
    return core


def face_sheet(o: Outline, top: bool, edge_r: float = 0.8):
    z0 = C.core_t / 2 if top else -C.core_t / 2 - C.face_t
    plate = extrude(outline_face(o, z0), amount=C.face_t)
    if edge_r and C.face_t > 2 * edge_r:               # thin skins keep a sharp, trimmed edge
        zo = z0 + C.face_t if top else z0               # exposed (outer) face
        edges = plate.edges().filter_by(lambda e: abs(e.center().Z - zo) < 1e-6 and
                                        abs(e.start_point().Z - zo) < 1e-6 and abs(e.end_point().Z - zo) < 1e-6)
        try:
            plate = fillet(edges, edge_r)
        except Exception:                                # keep the sharp edge if OCC cannot fillet
            pass
    return plate


def fixing_parts(sp: PaddleSpec) -> list[PartDef]:
    """DIN 7984 M3 low-head cap screw through the grip base into an M3 brass insert bonded into the core."""
    yb = GRIP.cbore_depth                               # head bears on the floor of the grip's counterbore
    hh = GRIP.screw_head_h
    head = _axial_cylinder(GRIP.screw_head_d, yb - hh, hh)
    try:
        head = fillet(head.edges().filter_by(lambda e: abs(e.center().Y - (yb - hh)) < 1e-6), 0.4)
    except Exception:
        pass
    hexsock = Pos(0, yb - hh - 0.01, 0) * Rot(-90, 0, 0) * extrude(Plane.XY * _hexagon(2.0), amount=1.3)
    screw = head - hexsock + _axial_cylinder(3.0, yb, GRIP.screw_len)
    y0 = sp.cap_length
    insert = _axial_cylinder(C.insert_d, y0, C.insert_len) - _axial_cylinder(2.5, y0 - 1, C.insert_len + 2)
    return [PartDef("screw_M3x12_DIN7984", screw, "steel", (0.75, 0.75, 0.78)),
            PartDef("insert_M3", insert, "brass", (0.78, 0.6, 0.25))]


def _hexagon(af: float):
    from build123d import RegularPolygon
    return RegularPolygon(af / math.sqrt(3), 6)


def assembly(o: Outline) -> list[PartDef]:
    return [PartDef("face_sheet_top", face_sheet(o, True), "cf", (0.12, 0.12, 0.13)),
            PartDef("rib_core", rib_core(o), "core", (0.85, 0.85, 0.2)),
            PartDef("face_sheet_bottom", face_sheet(o, False), "cf", (0.12, 0.12, 0.13))] + fixing_parts(o.spec)


def mass_properties(parts: list[PartDef], meshes=(), pivot_y: float = 100.0) -> dict:
    """Mass [g], balance point [mm from butt], swing weight [kg cm^2 about x at y = pivot_y].

    meshes: (name, trimesh, density g/cm^3) for parts that only exist as meshes (the printed grip)."""
    import trimesh
    items = []
    for p in parts:
        v, f = tessellate(p.shape, 0.05)
        items.append((p.name, trimesh.Trimesh(v, f, process=True), DENSITY[p.material], p.shape.volume))
    items += [(name, m, rho, m.volume) for name, m, rho in meshes]
    total, my, iyy = 0.0, 0.0, 0.0
    per = {}
    for name, m, rho, vol in items:
        rho = rho * 1e-3                                      # g/mm^3
        mass = vol * rho                                      # exact B-rep volume where there is one
        com = m.center_mass
        inertia = m.moment_inertia * rho * vol / m.volume     # g mm^2 about the COM
        per[name] = dict(volume_cm3=vol / 1000, mass_g=mass, watertight=bool(m.is_watertight))
        total += mass
        my += mass * com[1]
        iyy += inertia[0, 0] + mass * ((com[1] - pivot_y) ** 2 + com[2] ** 2)
    return dict(parts=per, mass_g=total, balance_mm=my / total, swing_weight_kgcm2=iyy * 1e-5)


def tessellate(shape, tol: float = 0.05, ang: float = 0.2):
    verts, tris = shape.tessellate(tol, ang)
    return np.array([(v.X, v.Y, v.Z) for v in verts]), np.array(tris)


def export(parts: list[PartDef], stem: str, outdir) -> None:
    from pathlib import Path
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    kids = []
    for p in parts:
        s = p.shape
        s.label = p.name
        kids.append(s)
        export_stl(s, str(outdir / f"{stem}_{p.name}.stl"), tolerance=0.03, angular_tolerance=0.15)
    export_step(Compound(children=kids, label=stem), str(outdir / f"{stem}_assembly.step"))
