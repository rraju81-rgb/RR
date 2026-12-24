"""The printed handle (REV N) and the rev-8 grip family it is made from: catalogue, STL loading, the handle
build and 2-D cuts for the drawings.

The ten grips come from branch claude/kind-volta-vs8ck6 (pickleball_grips, revision 8).  They share one
interface (a slot along the axis, solid base, head slits; see geometry.GRIP) and differ only in the outer
surface.  A grip STL is z-up with its butt face at z = 0 and the slot centred on the z axis, slot width
along x; on the paddle that axis becomes y (butt at y = 0) and the grip's y becomes -z.

handle_mesh() turns any of them into the REV N printed handle: the whole 13 cm handle, solid, whose two prongs
grip the carbon blade's throat above the split line, bonded and held by 2 M4 bolts.
"""
from __future__ import annotations

import functools
import subprocess
from pathlib import Path

import numpy as np

from .geometry import ELONGATED, GRIP, HANDLE

ROOT = Path(__file__).resolve().parent.parent
GRIP_DIR = ROOT / "reference" / "grips"
GRIP_BRANCH = "origin/claude/kind-volta-vs8ck6"
DESIGNS = {"01_vortex_grip": "VORTEX GRIP", "02_cellular_mod": "CELLULAR MOD", "03_tessel_block": "TESSEL-BLOCK",
           "04_logic_grip": "LOGIC-GRIP", "05_neuro_tread": "NEURO-TREAD", "06_carbon_matrix": "CARBON MATRIX",
           "07_voronoi_core": "VORONOI-CORE", "08_topo_flow": "TOPO-FLOW", "09_ergo_contour": "ERGO-CONTOUR",
           "10_hexa_mod": "HEXA-MOD"}
DEFAULT = "06_carbon_matrix"                     # used on the drawings; every design has the same interface
PADDLE_GRIP = {"elongated": "06_carbon_matrix", "hybrid": "01_vortex_grip"}     # shown in the renders
TO_PADDLE = np.array([[1.0, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]])   # (x, y, z) -> (x, z, -y)


def stl_path(gid: str) -> Path:
    """Path of a grip STL, copied out of the grip branch the first time it is needed."""
    p = GRIP_DIR / f"{gid}.stl"
    if not p.exists():
        GRIP_DIR.mkdir(parents=True, exist_ok=True)
        src = f"{GRIP_BRANCH}:pickleball_grips/stl/{gid}.stl"
        r = subprocess.run(["git", "show", src], cwd=ROOT, capture_output=True)
        if r.returncode:
            raise FileNotFoundError(f"{p} is missing and `git show {src}` failed: {r.stderr.decode().strip()}")
        p.write_bytes(r.stdout)
    return p


def load(gid: str = DEFAULT):
    """Grip mesh in paddle coordinates (mm): butt face at y = 0, slot axis on x = z = 0."""
    import trimesh
    m = trimesh.load(stl_path(gid), force="mesh")
    m.apply_transform(TO_PADDLE)
    return m


def _box(x0, x1, y0, y1, z0, z1):
    import trimesh
    return trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0),
                                transform=trimesh.transformations.translation_matrix(((x0 + x1) / 2, (y0 + y1) / 2,
                                                                                      (z0 + z1) / 2)))


def _hull_prism(poly, y0: float, y1: float):
    """Prism of a shapely polygon in the paddle (x, z) plane, from y0 to y1."""
    import trimesh
    from shapely.affinity import scale
    m = trimesh.creation.extrude_polygon(scale(poly, 1.0, -1.0, origin=(0, 0)), y1 - y0)   # (x, -z, h)
    m.apply_transform(np.array([[1.0, 0, 0, 0], [0, 0, 1, y0], [0, -1, 0, 0], [0, 0, 0, 1]]))  # -> (x, h+y0, z)
    return m


def _y_cylinder(d: float, y0: float, y1: float, sections: int = 64):
    import trimesh
    c = trimesh.creation.cylinder(radius=d / 2, height=y1 - y0, sections=sections)
    c.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, (1, 0, 0)))       # z axis -> y axis
    c.apply_translation((0, (y0 + y1) / 2, 0))
    return c


def _z_prism(poly2d, z0: float, z1: float):
    """Prism of a shapely polygon in the paddle (x, y) plane, from z0 to z1."""
    import trimesh
    m = trimesh.creation.extrude_polygon(poly2d, z1 - z0)
    m.apply_translation((0, 0, z0))
    return m


def _x_prism(poly_yz, x0: float, x1: float):
    """Prism of a shapely polygon in the paddle (y, z) plane, from x0 to x1."""
    import trimesh
    m = trimesh.creation.extrude_polygon(poly_yz, x1 - x0)
    m.apply_transform(np.array([[0.0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]))   # (u, v, w) -> (w, u, v)
    return m


def _hex_z(af: float, x: float, y: float, z0: float, z1: float):
    from shapely.geometry import Polygon
    r = af / np.sqrt(3)
    hexa = Polygon([(x + r * np.cos(a), y + r * np.sin(a)) for a in np.arange(6) * np.pi / 3])
    return _z_prism(hexa, z0, z1)


def _z_cylinder(d: float, x: float, y: float, z0: float, z1: float, sections: int = 48):
    import trimesh
    c = trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=sections)
    c.apply_translation((x, y, (z0 + z1) / 2))
    return c


def slot_profile(sp=ELONGATED):
    """The slot between the prongs: its (y, z) profile (floor corners filleted) and its plan (x, y): the blade's
    outline plus the bond line, so the handle wraps the throat's edges until the throat grows wider than it."""
    from shapely.geometry import Point, Polygon, box
    from shapely.ops import unary_union
    from .geometry import build
    H = HANDLE
    st, sf = H.slot(sp)
    r, top = H.slot_r, H.top + 2.0
    side = box(sf + r, -st / 2, top, st / 2)
    floor = box(sf, -st / 2 + r, top, st / 2 - r)
    corners = [Point(sf + r, sgn * (st / 2 - r)).buffer(r, quad_segs=12) for sgn in (1, -1)]
    yz = unary_union([side, floor, *corners])
    o = build(sp)
    blade = Polygon(o.polyline(0.2)).intersection(box(-200, 0, 200, top)).buffer(H.prong_clear, join_style=2)
    end = box(-(sp.handle_width / 2 + H.prong_clear), sf - 1.0, sp.handle_width / 2 + H.prong_clear, sp.handle_length + 1)
    return yz, unary_union([blade, end])


@functools.lru_cache(maxsize=4)
def handle_mesh(gid: str = DEFAULT):
    """The REV N printed handle made from rev-8 grip gid, in paddle coordinates (butt face at y = 0, axis on x = z = 0).

    The grip's outer body is kept up to HANDLE.collar_from and its sealed hollow core dropped, so the handle is solid;
    the slot is filled.  From there a smooth collar (the convex hull of the grip's section at HANDLE.collar_ref) runs
    up past the split line to HANDLE.top.  Above the split line a slot as thick as the blade (plus the bond lines)
    splits it into the two prongs that grip the blade's throat; in plan the slot is the blade's outline, so the
    handle wraps the throat's edges for the first few mm.  The prongs taper to their tips, which are rounded in plan;
    the 2 bolt holes go through both, counterbored in front (+z) and with a nut pocket behind.  Both paddles have
    the same throat, so one handle fits both."""
    from shapely.geometry import box as sbox
    from shapely.geometry import Point
    from shapely.ops import unary_union
    import trimesh
    from trimesh import boolean
    sp, H, G = ELONGATED, HANDLE, GRIP
    m = load(gid)
    body = max(m.split(only_watertight=False), key=lambda q: q.volume)       # the outer body; the hollow is < 0
    sec = cross_section(body, H.collar_ref)
    collar = unary_union(list(getattr(sec, "geoms", [sec]))).convex_hull.buffer(-0.3)
    z_out = collar.intersection(sbox(-0.5, -40, 0.5, 40)).bounds[3]            # outer face on the centre line
    xw = collar.bounds[2]
    body = boolean.intersection([body, _box(-40, 40, -1, H.collar_from + 0.5, -40, 40)], engine="manifold")
    e = 0.5                                       # into the solid round the slot: no coplanar faces
    fill = _box(-G.slot_w / 2 - e, G.slot_w / 2 + e, G.base - e, H.collar_from + 1.0, -G.slot_t / 2 - e,
                G.slot_t / 2 + e)
    solid = boolean.union([body, fill, _hull_prism(collar, H.collar_from, H.top)], engine="manifold")
    yz, plan = slot_profile(sp)
    slot = boolean.intersection([_x_prism(yz, -60, 60), _z_prism(plan, -30, 30)], engine="manifold")
    st = H.slot(sp)[0]
    cuts = [slot]
    y0, zt = H.top - H.taper_len, st / 2 + H.tip_t
    for sgn in (1, -1):                                                         # taper of each prong's outer face
        slope = (z_out - zt) / H.taper_len
        pts = [(x, y, sgn * z) for x in (-60, 60) for y, z in ((y0, z_out), (y0, z_out + 10),
                                                               (H.top + 1, zt - slope), (H.top + 1, z_out + 10))]
        cuts.append(trimesh.convex.convex_hull(np.array(pts)))
    r = H.tip_r
    for sx in (1, -1):                                                          # tip corners rounded in plan
        corner = sbox(min(sx * (xw - r), sx * (xw + 5)), H.top - r, max(sx * (xw - r), sx * (xw + 5)), H.top + 1)
        corner = corner.difference(Point(sx * (xw - r), H.top - r).buffer(r, quad_segs=16))
        cuts.append(_z_prism(corner, -30, 30))
    for yb in H.bolt_y:
        cuts += [_z_cylinder(H.bolt_hole, 0, yb, -30, 30),
                 _z_cylinder(H.cbore_d, 0, yb, z_out - H.cbore_depth, 30),
                 _hex_z(H.nut_af, 0, yb, -30, -(z_out - H.nut_depth))]
    out = boolean.difference([solid] + cuts, engine="manifold")
    assert out.is_watertight and out.volume > 0, gid
    out.metadata["z_out"] = z_out
    return out


def print_mass(mesh, step: float = 1.0) -> dict:
    """Printed mass estimate [g] of a handle: solid from HANDLE.solid_from up; below it walls (HANDLE.walls round every
    outline, solid over HANDLE.walls at the butt face) plus HANDLE.infill of what lies inside them."""
    H = HANDLE
    y_lo, y_hi = mesh.bounds[0][1], mesh.bounds[1][1]
    pf = H.slot(ELONGATED)[1]
    solid_v = shell_v = 0.0
    for y in np.arange(y_lo + step / 2, y_hi, step):
        try:
            sec = cross_section(mesh, y)
        except Exception:
            continue
        A = sec.area
        P = sum(r.length for g in getattr(sec, "geoms", [sec]) for r in [g.exterior, *g.interiors])
        flat = min(y - y_lo, abs(y - pf), y_hi - y) < H.walls or y >= H.solid_from
        shell = A if flat else min(A, P * H.walls)
        shell_v += shell * step
        solid_v += A * step
    infill_v = solid_v - shell_v
    g = (shell_v + H.infill * infill_v) / 1000.0 * H.density
    return dict(mass_g=g, solid_g=solid_v / 1000.0 * H.density, volume_cm3=solid_v / 1000.0)


def print_stl(mesh, path) -> None:
    """Write a handle as a print file: butt face down on the bed (z = 0), prongs up."""
    q = mesh.copy()
    q.apply_transform(np.linalg.inv(TO_PADDLE))
    q.export(str(path))


def mass_g(mesh) -> float:
    """Printed mass [g] at the HANDLE print settings."""
    return print_mass(mesh)["mass_g"]


def silhouettes(mesh, step: float = 0.5) -> dict[str, np.ndarray]:
    """Outline of the handle in the face view (x against y) and the side view (z against y).

    Each is a closed polygon (N, 2) built from the extents of cross-sections every `step` mm."""
    length = float(mesh.bounds[1][1])
    ys = np.arange(step / 2, length, step)
    secs = mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0], heights=ys)
    face, side = [], []
    for y, s in zip(ys, secs):
        if s is None or not len(s.vertices):
            continue
        v3 = np.c_[s.vertices, np.zeros(len(s.vertices)), np.ones(len(s.vertices))] @ s.metadata["to_3D"].T
        face.append((y, v3[:, 0].min(), v3[:, 0].max()))
        side.append((y, v3[:, 2].min(), v3[:, 2].max()))
    out = {}
    for key, rows in (("face", face), ("side", side)):
        r = np.array(rows)
        y = np.r_[0.0, r[:, 0], length]
        lo = np.r_[r[0, 1], r[:, 1], r[-1, 1]]
        hi = np.r_[r[0, 2], r[:, 2], r[-1, 2]]
        out[key] = np.vstack([np.c_[hi, y], np.c_[lo, y][::-1]])[:, [0, 1]]
    return out


def cross_section(mesh, y: float):
    """Shapely (Multi)Polygon of the grip cut at height y, in paddle (x, z) coordinates."""
    from shapely.geometry import MultiPolygon, Polygon
    s = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    to_2d = np.array([[1.0, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])      # (x, y, z) -> (x, z, y)
    p2, _ = s.to_2D(to_2D=to_2d)
    polys = [Polygon(p.exterior.coords, [i.coords for i in p.interiors]) for p in p2.polygons_full]
    return polys[0] if len(polys) == 1 else MultiPolygon(polys)


def long_section(mesh, x: float = 0.0):
    """Shapely (Multi)Polygon of the grip cut by the plane x = const, in paddle (y, z) coordinates."""
    from shapely.geometry import MultiPolygon, Polygon
    s = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    to_2d = np.array([[0.0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -x], [0, 0, 0, 1]])     # (x, y, z) -> (y, z, x)
    p2, _ = s.to_2D(to_2D=to_2d)
    polys = [Polygon(p.exterior.coords, [i.coords for i in p.interiors]) for p in p2.polygons_full]
    return polys[0] if len(polys) == 1 else MultiPolygon(polys)


@functools.lru_cache(maxsize=4)
def drawing_data(gid: str = DEFAULT) -> dict:
    """Everything the drawings need from one printed handle (cached: slicing a 300 k-triangle mesh takes seconds)."""
    m = handle_mesh(gid)
    sil = silhouettes(m)
    pm = print_mass(m)
    return dict(gid=gid, name=DESIGNS[gid], mass_g=pm["mass_g"], solid_g=pm["solid_g"], face=sil["face"],
                side=sil["side"], sec_e=cross_section(m, 70.0), sec_s=cross_section(m, SOCKET_Y), long=long_section(m),
                z_out=m.metadata.get("z_out", 15.0))


SOCKET_Y = 140.0                                 # section through the socket on the drawings (between the split line
                                                 # and the first bolt)


COUPON_CLEAR = (0.1, 0.2, 0.3)                   # bond line each side in the three slots of the fit-test coupon
COUPON = dict(width=12.0, wall=4.0, gap=2.0, base=2.0, depth=12.0)


def slot_coupon():
    """Fit-test coupon for the slot between the prongs: three blocks on one base plate, each with a 12 mm deep slot
    through it, as thick as the blade plus 0.1 / 0.2 / 0.3 each side (one, two and three dimples on top), to try on the
    finished blade's throat before the handle is printed.  Print frame: z up, slots open at the top; the blocks stand
    side by side along y, the slots run through along x."""
    from trimesh import boolean
    sp, K = ELONGATED, COUPON
    ts = [sp.thickness + 2 * c for c in COUPON_CLEAR]
    ys, y = [], 0.0
    for t in ts:
        ys.append((y, y + t + 2 * K["wall"]))
        y += t + 2 * K["wall"] + K["gap"]
    yc = (ys[0][0] + ys[-1][1]) / 2
    w, hgt = K["width"] / 2, K["base"] + K["depth"]
    parts = [_box(-w, w, ys[0][0] - yc, ys[-1][1] - yc, 0.0, K["base"])]
    parts += [_box(-w, w, a - yc, b - yc, 0.0, hgt) for a, b in ys]
    cuts = []
    for k, ((a, b), t) in enumerate(zip(ys, ts)):
        mid = (a + b) / 2 - yc
        cuts.append(_box(-w - 1, w + 1, mid - t / 2, mid + t / 2, K["base"], hgt + 1))
        for j in range(k + 1):                                                  # 1 / 2 / 3 dimples on one wall
            cuts.append(_z_cylinder(1.6, -w + 2.5 + 2.6 * j, a - yc + K["wall"] / 2, hgt - 0.6, hgt + 1, 16))
    return boolean.difference([boolean.union(parts, engine="manifold")] + cuts, engine="manifold")


def fit_test_section():
    """Section of the slot fit-test coupon through its middle (x = 0), in its own (y, z) (mm)."""
    from shapely.geometry import MultiPolygon, Polygon
    m = slot_coupon()
    s = m.section(plane_origin=[0, 0, 0], plane_normal=[1, 0, 0])
    p2, _ = s.to_2D(to_2D=np.array([[0.0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]]))
    polys = [Polygon(p.exterior.coords, [i.coords for i in p.interiors]) for p in p2.polygons_full]
    return polys[0] if len(polys) == 1 else MultiPolygon(polys)


def face_path(gid: str = DEFAULT, tol: float = 0.15) -> str:
    """SVG path data of the grip's face-view outline in model coordinates (x, y; y up), simplified."""
    from shapely.geometry import Polygon
    poly = Polygon(drawing_data(gid)["face"]).simplify(tol)
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in list(poly.exterior.coords)[:-1]) + " Z"
