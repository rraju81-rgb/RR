"""3-D solid model (build123d / OpenCASCADE) of the sandwich paddle and its butt fixing.

Global axes match the 2-D drawings: x across the face, y from the butt (y = 0 is the
butt face of the printed handle) to the tip, z through the thickness (z = 0 on the
mid-plane).  Lay-up: bottom CF skin, wave-rib core (moulded carbon), top CF skin, sizes from
geometry.CONSTRUCTION; the carbon body is the 26 cm blade, from the split line (PaddleSpec.body_from) to the tip.
The printed handle itself is a mesh (paddle.grip.handle_mesh); its prongs are bolted through the blade's throat.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from build123d import (Align, Axis, Box, Compound, Cylinder, Edge, Face, Kind, Location, Part, Plane, Pos, Rot,
                       Vector, Wire, chamfer, export_step, export_stl, extrude, fillet, offset)

from . import wave
from .geometry import CONSTRUCTION as C
from .geometry import HANDLE, Line, Outline, PaddleSpec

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


def flute_channel_faces(x_half: float, y0: float, ext: float = 1.0,
                        a_in: float | None = None) -> list[tuple[int, Face]]:
    """XZ faces of the open flutes above and below the wave rib.

    Each channel is bounded by the rib surface between two bond lands (where the
    rib meets the face sheet) and is closed `ext` beyond the core faces, so that
    subtracting it from the solid core slab leaves exactly the clipped wave.  a_in: the paddle's inner frame
    half width, which places the REV Q (frame_in) layout."""
    zlim = C.core_t / 2
    faces = []
    if wave.is_square():                     # straight-sided flutes: faces straight from the polygons
        for s in (+1, -1):
            for poly in wave.channel_polygons(x_half, s, ext, a_in=a_in):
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


def _z_cylinder(d: float, x: float, y: float, z0: float, z1: float):
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def bolt_holes():
    """The 2 bolt holes through the blade's solid throat (skins and core), where the handle's prongs grip it."""
    return Part() + [_z_cylinder(HANDLE.bolt_hole, 0.0, yb, -20.0, 20.0) for yb in HANDLE.bolt_y]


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
                 for side, fc in flute_channel_faces(sp.width / 2 + C.rib_pitch, y0, a_in=wave.inner_half(sp))
                 if side == s]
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
    """Closed perimeter frame + solid throat zone + the rib (REV Q: 2 ribs each side of a wide middle rib), one part;
    the 2 bolt holes drilled through the throat."""
    voids = flute_voids(o)
    core = core_slab(o) - voids[+1] - voids[-1]
    if with_hole:
        core = core - bolt_holes()
    return core


def face_sheet(o: Outline, top: bool, edge_r: float = 0.8, holes: bool = True):
    """One skin in place on the core; edge_r rounds its outer edges, holes drills the 2 bolt holes (both are done
    after bonding: the as-cut skin has neither)."""
    z0 = C.core_t / 2 if top else -C.core_t / 2 - C.face_t
    plate = extrude(outline_face(o, z0), amount=C.face_t)
    if holes:
        plate = plate - bolt_holes()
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
    """2 DIN 912 M4 cap screws through the handle's prongs and the blade's throat, heads in the front counterbores,
    DIN 934 M4 nuts in the hex pockets behind."""
    from .grip import handle_mesh
    H = HANDLE
    z_out = handle_mesh().metadata["z_out"]
    zh, zn = z_out - H.cbore_depth, -(z_out - H.nut_depth)        # under the head; the nut's seat (pocket floor)
    screws, nuts = [], []
    for yb in H.bolt_y:
        head = _z_cylinder(H.screw_head_d, 0.0, yb, zh, zh + H.screw_head_h)
        try:
            head = fillet(head.edges().filter_by(lambda e: abs(e.center().Z - (zh + H.screw_head_h)) < 1e-6), 0.3)
        except Exception:
            pass
        sock = Pos(0, yb, zh + H.screw_head_h - 2.0) * extrude(Plane.XY * _hexagon(3.0), amount=2.1)
        screws.append(head - sock + _z_cylinder(4.0, 0.0, yb, zh - H.screw_len, zh))
        nut = Pos(0, yb, zn - H.nut_h) * extrude(Plane.XY * _hexagon(7.0), amount=H.nut_h)
        nuts.append(nut - _z_cylinder(3.3, 0.0, yb, zn - H.nut_h - 1, zn + 1))
    return [PartDef(f"screw_M4x{H.screw_len:g}_DIN912", Part() + screws, "steel", (0.75, 0.75, 0.78)),
            PartDef("nut_M4_DIN934", Part() + nuts, "steel", (0.72, 0.72, 0.75))]


def _hexagon(af: float):
    from build123d import RegularPolygon
    return RegularPolygon(af / math.sqrt(3), 6)


def assembly(o: Outline) -> list[PartDef]:
    return [PartDef("face_sheet_top", face_sheet(o, True), "cf", (0.12, 0.12, 0.13)),
            PartDef("rib_core", rib_core(o), "core", (0.85, 0.85, 0.2)),
            PartDef("face_sheet_bottom", face_sheet(o, False), "cf", (0.12, 0.12, 0.13))] + fixing_parts(o.spec)


def mass_properties(parts: list[PartDef], meshes=(), pivot_y: float = 100.0) -> dict:
    """Mass [g], balance point [mm from butt], swing weight [kg cm^2 about x at y = pivot_y].

    meshes: (name, trimesh, density g/cm^3) for parts that only exist as meshes (the printed handle, at the
    density that gives its printed mass)."""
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
