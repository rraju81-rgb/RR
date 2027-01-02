"""Step images of the manufacturing and assembly booklet PB-MA-001 (Blender / Cycles).

Each step of paddle.procedure has a scene here: the parts as they are at that step, built from the CAD
(paddle.cad, paddle.mould, paddle.grip), and the workshop items the step uses (dowel pins, M6 bolts,
platens, clamps, the print bed, a drill), in the studio of the product renders.  The images show the
Elongated; the Hybrid is made the same way.  Beside each PNG a JSON file keeps the step's callout anchors,
arrows and dimension lines projected to pixels, so the booklet draws them without rebuilding the CAD.

Units: model mm (x across the paddle, y from the butt, z through the thickness); studio metres, z up.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import numpy as np

from .geometry import CONSTRUCTION as C
from .geometry import HANDLE, Outline

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "assembly" / "steps"
Y0 = 260.0                    # the blade's middle (y 130 ... 390): parts are shifted by -Y0 to sit round the origin


# ---------------------------------------------------------------- camera and projection
def _rot(deg) -> np.ndarray:
    """Blender XYZ Euler (degrees) -> rotation matrix."""
    ax, ay, az = (math.radians(a) for a in deg)
    rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    ry = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    rz = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    return rz @ ry @ rx


def world(group: dict, p_mm) -> np.ndarray:
    """A point in a group's frame (mm, part offsets included) -> studio (m)."""
    r = _rot(group.get("rotation", (90, 0, 0)))
    return np.asarray(group.get("location", (0, 0, 0)), float) + r @ (np.asarray(p_mm, float) * 1e-3 *
                                                                       group.get("scale", 1.0))


def _basis(cam: dict):
    eye, tgt = np.asarray(cam["location"], float), np.asarray(cam["target"], float)
    fwd = (tgt - eye) / np.linalg.norm(tgt - eye)
    right = np.cross(fwd, (0.0, 0.0, 1.0))
    right /= np.linalg.norm(right)
    return eye, fwd, right, np.cross(right, fwd)


def project(cam: dict, res, pw) -> tuple[float, float]:
    """Studio point -> pixel (x right, y down), as Blender's camera (36 mm sensor fitted to the width)."""
    eye, fwd, right, up = _basis(cam)
    v = np.asarray(pw, float) - eye
    k = cam["lens"] / 36.0 * res[0]
    zc = v @ fwd
    return res[0] / 2 + k * (v @ right) / zc, res[1] / 2 - k * (v @ up) / zc


def aim(points, az: float, el: float, dist: float, res, margin: float = 0.06, target=None) -> dict:
    """Camera at azimuth az / elevation el (degrees, az -90 = in front, looking along +y) and distance dist (m)
    from the target, with the lens chosen so that the points fill the frame up to the margin, centred."""
    pts = np.asarray(points, float)
    tgt = np.asarray(target, float) if target is not None else (pts.min(0) + pts.max(0)) / 2
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    cam = dict(location=tuple(tgt + dist * d), target=tuple(tgt), lens=50.0)
    for _ in range(4):
        xy = np.array([project(cam, res, p) for p in pts])
        lo, hi = xy.min(0), xy.max(0)
        if target is None:                       # slide the camera so the picture is centred
            _, fwd, right, up = _basis(cam)
            k = cam["lens"] / 36.0 * res[0]
            c = (lo + hi) / 2 - np.array(res) / 2
            shift = (right * c[0] - up * c[1]) * dist / k
            cam["location"] = tuple(np.asarray(cam["location"]) + shift)
            cam["target"] = tuple(np.asarray(cam["target"]) + shift)
            xy = np.array([project(cam, res, p) for p in pts])
            lo, hi = xy.min(0), xy.max(0)
        span = np.maximum(np.abs(lo - np.array(res) / 2), np.abs(hi - np.array(res) / 2))
        s = min((0.5 - margin) * res[0] / span[0], (0.5 - margin) * res[1] / span[1])
        cam["lens"] *= s
    cam["lens"] = round(cam["lens"], 3)
    cam["location"] = tuple(round(v, 5) for v in cam["location"])
    cam["target"] = tuple(round(v, 5) for v in cam["target"])
    return cam


# ---------------------------------------------------------------- scene description
@dataclass
class Shot:
    """One step image: groups of parts (as in paddle.render3d), a camera, and named overlay geometry.

    anchors: key -> (group name, point mm); arrows: (group name, from mm, to mm); dims: (key, group, p0, p1)."""
    name: str
    groups: list[dict]
    camera: dict
    anchors: dict = field(default_factory=dict)
    arrows: list = field(default_factory=list)
    dims: list = field(default_factory=list)
    light_target: tuple = (0.0, 0.0, 0.05)
    studio: dict = field(default_factory=dict)

    def group(self, name: str) -> dict:
        return next(g for g in self.groups if g["name"] == name)

    def overlay(self, res) -> dict:
        """Callout anchors, arrows and dimension lines in image fractions (0 ... 1)."""
        def px(gname, p):
            x, y = project(self.camera, res, world(self.group(gname), p))
            return [round(x / res[0], 5), round(y / res[1], 5)]
        return dict(name=self.name, size=list(res), camera=self.camera,
                    anchors={k: px(g, p) for k, (g, p) in self.anchors.items()},
                    arrows=[px(g, a) + px(g, b) for g, a, b in self.arrows],
                    dims={k: px(g, a) + px(g, b) for k, g, a, b in self.dims})


def part(name: str, mesh: str, material: str, offset=(0, 0, 0), smooth: float = 28) -> dict:
    return dict(name=name, mesh=mesh, material=material, offset=tuple(float(v) for v in offset), smooth_angle=smooth)


def add(p, off) -> tuple:
    return tuple(float(a) + float(b) for a, b in zip(p, off))


# ---------------------------------------------------------------- meshes
class Kit:
    """The meshes of one run, each written once (OBJ for B-rep shapes, PLY for meshes); `reuse` keeps the files of
    an earlier run (quick re-renders while placing cameras)."""

    def __init__(self, work: Path, reuse: bool = False):
        self.dir = work / "mesh"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.reuse = reuse
        self._done: set[str] = set()
        self._bounds: dict[str, np.ndarray] = {}

    def solid(self, name: str, build, tol: float = 0.02) -> str:
        from .render3d import write_obj
        p = self.dir / f"{name}.obj"
        if p.name not in self._done and not (self.reuse and p.exists()):
            write_obj(build() if callable(build) else build, p, tol)
        self._done.add(p.name)
        return str(p)

    def mesh(self, name: str, build) -> str:
        p = self.dir / f"{name}.ply"
        if p.name not in self._done and not (self.reuse and p.exists()):
            (build() if callable(build) else build).export(str(p))
        self._done.add(p.name)
        return str(p)

    def bounds(self, path: str) -> np.ndarray:
        if path not in self._bounds:
            import trimesh
            self._bounds[path] = trimesh.load(path, force="mesh").bounds
        return self._bounds[path]


def corners(kit: Kit, grp: dict, names=None) -> list[np.ndarray]:
    """Studio corners of the bounding boxes of a group's parts (for aim)."""
    out = []
    for p in grp["parts"]:
        if names is not None and p["name"] not in names:
            continue
        lo, hi = kit.bounds(p["mesh"])
        for x in (lo[0], hi[0]):
            for y in (lo[1], hi[1]):
                for z in (lo[2], hi[2]):
                    out.append(world(grp, add((x, y, z), p["offset"])))
    return out


# ---------------------------------------------------------------- workshop items (build123d, mm)
def _cyl(d: float, h: float, x: float = 0.0, y: float = 0.0, z: float = 0.0):
    from build123d import Align, Cylinder, Pos
    return Pos(x, y, z) * Cylinder(d / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def _box(x0, x1, y0, y1, z0, z1):
    from build123d import Align, Box, Pos
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0,
                                                       align=(Align.CENTER, Align.CENTER, Align.MIN))


def _hex(af: float, h: float, z: float = 0.0):
    from build123d import Plane, Pos, extrude
    from .cad import _hexagon
    return Pos(0, 0, z) * extrude(Plane.XY * _hexagon(af), amount=h)


def m6_bolt(length: float = 60.0):
    """DIN 912 M6 cap screw, the underside of its head at z = 0, the shank down."""
    from build123d import fillet
    head = _cyl(10.0, 6.0)
    try:
        head = fillet(head.edges().sort_by()[-1:], 0.5)
    except Exception:
        pass
    return head - _hex(5.0, 3.2, z=3.0) + _cyl(6.0, length, z=-length)


def m6_nut():
    """DIN 934 M6 nut with a DIN 125 washer, the washer's top at z = 0 (they hang under a plate)."""
    from build123d import Compound
    washer = _cyl(12.0, 1.6, z=-1.6) - _cyl(6.4, 3.0, z=-2.5)
    nut = _hex(10.0, 5.0, z=-6.6) - _cyl(6.0, 7.0, z=-7.0)
    return Compound(children=[washer, nut])


def dowel(length: float = 50.0, z0: float = 0.0):
    from build123d import chamfer
    pin = _cyl(6.0, length, z=z0)
    return chamfer(pin.edges(), 0.5)


def f_clamp(zb: float, zt: float, reach: float = 58.0):
    """F-clamp, bar at x = 0 and the jaws along +x, gripping z = zb ... zt from below (fixed jaw) and above (screw).
    Returns (steel parts, painted parts)."""
    from build123d import Part
    xs = reach - 12.0
    steel = Part() + [_box(-5, 3, -9, 9, zb - 24, zt + 64),                    # bar
                      _cyl(10.0, 78.0, x=xs, z=zt + 4.0),                      # screw
                      _cyl(22.0, 4.0, x=xs, z=zb - 4.0),                       # pads
                      _cyl(22.0, 4.0, x=xs, z=zt)]
    paint = Part() + [_box(-5, reach, -9, 9, zb - 24, zb - 4),                 # fixed jaw
                      _box(-5, reach, -9, 9, zt + 42, zt + 58),                # sliding jaw
                      _cyl(26.0, 40.0, x=xs, z=zt + 82.0)]                     # handle
    return steel, paint


def chips(n: int = 420, seed: int = 7, r_cup: float = 53.0, z0: float = 50.0, z_top: float = 100.0):
    """Chopped carbon tow heaped in a cup (trimesh): n flat strands 10-25 mm long."""
    import trimesh
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        ln, w = rng.uniform(10, 25), rng.uniform(2.0, 4.0)
        r = (r_cup - ln / 2 - 1.0) * math.sqrt(rng.uniform())
        a = rng.uniform(0, 2 * math.pi)
        top = z0 + (z_top - z0) * (1 - (r / r_cup) ** 2)
        z = rng.uniform(z0, top)
        m = trimesh.creation.box((ln, w, 0.4))
        rot = trimesh.transformations.euler_matrix(rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6),
                                                   rng.uniform(0, 2 * math.pi))
        rot[:3, 3] = (r * math.cos(a), r * math.sin(a), z)
        m.apply_transform(rot)
        out.append(m)
    return trimesh.util.concatenate(out)


# ---------------------------------------------------------------- materials
def carbon_texture(path: Path, o: Outline, box=(-260.0, 100.0, 520.0, 330.0), px_per_mm: float = 6.0):
    """Plain 2 x 2 twill carbon (no artwork) over box = (x0, y0, w, h) mm; returns the texture map in metres."""
    from .export import Chromium
    from .render import THEMES, defs_for
    from .svgkit import f
    x0, y0, w, h = box
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(w * px_per_mm)}" height="{f(h * px_per_mm)}" '
           f'viewBox="{f(x0)} 0 {f(w)} {f(h)}"><defs>{defs_for(o, "cf", THEMES["elongated"])}</defs>'
           f'<g transform="translate(0 {f(y0 + h)}) scale(1 -1)">'
           f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(w)}" height="{f(h)}" fill="#141517"/>'
           f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(w)}" height="{f(h)}" fill="url(#carbon-cf)"/></g></svg>')
    with Chromium() as c:
        c.png_px(svg, int(round(w * px_per_mm)), int(round(h * px_per_mm)), path, scale=1.0)
    return str(path), (x0 / 1000, y0 / 1000, w / 1000, h / 1000)


def step_materials(carbon: tuple) -> dict:
    from .render3d import GRIP_COLOUR
    layers = dict(type="bands", direction="Z", scale=1100.0, strength=0.06, distance=0.0002)   # print layer lines
    return {
        "carbon": dict(texture=carbon[0], tex_map=carbon[1], roughness=0.5, coat=0.05, coat_roughness=0.3,
                       specular=0.22),
        "forged": dict(forged=dict(scale=150.0, warp=0.02, dark=(0.006, 0.006, 0.007), light=(0.045, 0.045, 0.048),
                                   ramp=(0.45, 1.0)),
                       roughness=0.38, coat=0.12, coat_roughness=0.15, specular=0.35),
        "mould": dict(color=(0.13, 0.14, 0.155), roughness=0.62, specular=0.25, bump=layers),
        "trial": dict(color=(0.02, 0.16, 0.62), roughness=0.5, specular=0.35, bump=layers),
        "petg": dict(color=GRIP_COLOUR["elongated"], roughness=0.58, specular=0.32),
        "epoxy": dict(color=(0.46, 0.27, 0.06), roughness=0.32, coat=0.25, coat_roughness=0.3, specular=0.3),
        "adhesive": dict(color=(0.60, 0.56, 0.40), roughness=0.28, coat=0.4, coat_roughness=0.1, specular=0.5),
        "highlight": dict(color=(0.0, 0.42, 0.85), roughness=0.5, alpha=0.5, specular=0.3),
        "film": dict(color=(0.10, 0.30, 0.75), roughness=0.25, alpha=0.6, specular=0.5),
        "alu": dict(color=(0.80, 0.81, 0.83), metallic=1.0, roughness=0.32),
        "steel": dict(color=(0.62, 0.63, 0.66), metallic=1.0, roughness=0.22),
        "black_oxide": dict(color=(0.035, 0.035, 0.04), metallic=0.9, roughness=0.32),
        "brass": dict(color=(0.75, 0.55, 0.22), metallic=1.0, roughness=0.28),
        "drill": dict(color=(0.78, 0.58, 0.20), metallic=1.0, roughness=0.25),          # TiN-coated bit
        "pei": dict(color=(0.55, 0.36, 0.12), roughness=0.78, specular=0.4,
                    bump=dict(type="noise", scale=2500.0, strength=0.3, distance=0.0002)),
        "clamp": dict(color=(0.02, 0.10, 0.45), roughness=0.38, specular=0.5),
        "wood": dict(color=(0.42, 0.25, 0.11), roughness=0.72, specular=0.25,
                     bump=dict(type="bands", direction="X", scale=260.0, strength=0.08, distance=0.0003)),
        "cup": dict(color=(0.86, 0.86, 0.87), roughness=0.25, alpha=0.12, specular=0.5),   # 4 walls deep
        "tow": dict(color=(0.012, 0.012, 0.014), roughness=0.22, coat=0.4, coat_roughness=0.1, specular=0.6),
        "plastic_black": dict(color=(0.018, 0.018, 0.02), roughness=0.45, specular=0.4),
        "plastic_white": dict(color=(0.55, 0.55, 0.53), roughness=0.4, specular=0.35),
        "nylon": dict(color=(0.80, 0.78, 0.70), roughness=0.45, specular=0.35),
        "cap_red": dict(color=(0.55, 0.03, 0.02), roughness=0.4, specular=0.4),
        "cap_blue": dict(color=(0.02, 0.08, 0.45), roughness=0.4, specular=0.4),
        "display": dict(color=(0.004, 0.004, 0.005), roughness=0.08, coat=0.5, specular=0.6),
        "abrasive": dict(color=(0.10, 0.09, 0.08), roughness=0.95, specular=0.2,
                         bump=dict(type="noise", scale=4000.0, strength=0.4, distance=0.0002)),
        "rubber": dict(color=(0.03, 0.03, 0.032), roughness=0.8, specular=0.2),
    }


# ---------------------------------------------------------------- the parts of the steps
class Build:
    """CAD of the step scenes; each shape is made only when its mesh is (re)written."""

    def __init__(self, el: Outline, hy: Outline, kit: Kit):
        self.el, self.hy, self.kit = el, hy, kit

    # -- paddle parts (paddle coordinates) --
    def skin(self, top: bool, stage: str) -> str:
        """stage 'raw' (as cut: sharp, no holes), 'finished' (edges rounded R0.8), 'drilled' (+ the bolt holes)."""
        from .cad import face_sheet
        name = f"skin_{'top' if top else 'bottom'}_{stage}"
        return self.kit.solid(name, lambda: face_sheet(self.el, top, 0.0 if stage == "raw" else 0.8,
                                                       holes=stage == "drilled"))

    def core(self, drilled: bool = False, o: Outline | None = None) -> str:
        from .cad import rib_core
        o = o or self.el
        return self.kit.solid(f"core_{o.spec.key}_{'drilled' if drilled else 'moulded'}",
                              lambda: rib_core(o, with_hole=drilled))

    def epoxy_film(self, top: bool) -> str:
        """Epoxy rolled onto the core's bond faces (frame, lands, throat): the core's outer 0.4 mm, moved out by it."""
        from build123d import Pos
        from .cad import rib_core
        z = C.core_t / 2

        def build():
            core = rib_core(self.el, with_hole=False)
            if top:
                return Pos(0, 0, 0.4) * (core & _box(-300, 300, 0, 600, z - 0.4, z))
            return Pos(0, 0, -0.4) * (core & _box(-300, 300, 0, 600, -z, -z + 0.4))
        return self.kit.solid(f"epoxy_{'top' if top else 'bottom'}", build)

    def flash(self, o: Outline) -> str:
        """Moulding flash on the core's top face: a thin web over the 2 mm land and the bead from the overflow groove."""
        from build123d import Kind, Pos, extrude, offset
        from .cad import outline_face
        from .mould import MOULD as M
        z = C.core_t / 2

        def build():
            face = outline_face(o, 0.0)
            web = extrude(offset(face, M.land + M.groove_w, kind=Kind.ARC) - face, amount=0.3)
            bead = extrude(offset(face, M.land + M.groove_w, kind=Kind.ARC) - offset(face, M.land, kind=Kind.ARC),
                           amount=M.groove_d)
            return Pos(0, 0, z - 0.3) * web + Pos(0, 0, z - M.groove_d) * bead
        return self.kit.solid(f"flash_{o.spec.key}", build)

    def handle(self) -> str:
        from .grip import PADDLE_GRIP, handle_mesh
        return self.kit.mesh("handle", lambda: handle_mesh(PADDLE_GRIP["elongated"]))

    @cached_property
    def prong_area(self):
        """The throat under the prongs, in plan (shapely, paddle x, y): the blade outline inside the handle's face
        silhouette, from the split line to the prong tips. The bond is here only; the throat flares out past it."""
        from shapely.geometry import Polygon, box
        from .grip import PADDLE_GRIP, handle_mesh, silhouettes
        plan = Polygon(silhouettes(handle_mesh(PADDLE_GRIP["elongated"]))["face"]).buffer(0)
        band = plan & Polygon(self.el.polyline(0.5)) & box(-100, HANDLE.length, 100, HANDLE.top)
        return band.simplify(0.05)

    @cached_property
    def z_out(self) -> float:
        from .grip import handle_mesh
        return float(handle_mesh().metadata["z_out"])

    def fixings(self) -> tuple[str, str]:
        from .cad import fixing_parts
        sc, nu = fixing_parts(self.el.spec)
        return self.kit.solid("m4_screws", sc.shape), self.kit.solid("m4_nuts", nu.shape)

    def coupon(self) -> str:
        """The slot fit-test coupon pushed onto the throat's end with its middle slot (+0.2): coupon x -> paddle x,
        its z (base to slot mouth) -> paddle +y, its y (across the slots) -> paddle -z."""
        from .grip import COUPON, slot_coupon

        def build():
            m = slot_coupon()
            t = np.array([[1.0, 0, 0, 0], [0, 0, 1, HANDLE.length - COUPON["base"]], [0, -1, 0, 0], [0, 0, 0, 1]])
            m.apply_transform(t)
            return m
        return self.kit.mesh("coupon", build)

    # -- printed mould (PB-MO-006): one two-part mould for each paddle --
    # Poses: 'print' (back face on the bench, cavity or teeth up, as printed), 'closed' (the closed mould, bottom plate
    # back face at z = 0, parting face at z = PRINT.bottom), 'flipped' (back face up: the hex pockets, the
    # counterbores and the cut names; the bottom plate rests on its parting face, the top plate on its teeth).
    def _pm(self, o: Outline | None = None):
        from .mould import two_part
        o = o or self.el
        if o.spec.key not in self._pm_cache:
            self._pm_cache[o.spec.key] = two_part(o)          # (top, bottom, layout), parting face z = 0
        return self._pm_cache[o.spec.key]

    @cached_property
    def _pm_cache(self) -> dict:
        return {}

    @property
    def lay(self):
        """Bolts, dowels, vents and notches of the Elongated printed mould."""
        from .mould import PRINT, layout
        return layout((self.el,), PRINT)

    @staticmethod
    def _pose(shape, which: str, pose: str):
        from build123d import Pos, Rot
        from .mould import PRINT as P
        from .mould import print_pose_two_part
        if pose == "print":
            return print_pose_two_part(shape, which)
        if pose == "closed":
            return Pos(0, 0, P.bottom) * shape
        if pose == "flipped":
            return Rot(0, 180, 0) * shape if which == "bottom" else Pos(0, 0, P.teeth) * shape
        raise ValueError(pose)

    def mplate(self, which: str, pose: str, o: Outline | None = None) -> str:
        """A plate of the printed mould: which 'top' / 'bottom', in a pose (above)."""
        o = o or self.el
        if which == "bottom" and pose == "closed":         # the same placement as printed: one mesh
            pose = "print"

        def build():
            top, bottom, _ = self._pm(o)
            return self._pose(top if which == "top" else bottom, which, pose)
        return self.kit.solid(f"pm_{o.spec.key}_{which}_{pose}", build, tol=0.04)

    def pm_nuts(self, pose: str, o: Outline | None = None) -> str:
        """The 14 nuts in the hex pockets of a bottom plate."""
        from build123d import Compound, Pos, Rot
        from .mould import PRINT as P
        o = o or self.el

        def build():
            nut = Rot(0, 0, 30) * (_hex(P.nut_af, P.nut_h, z=P.z_nut[0]) - _cyl(6.0, P.nut_h + 2.0, z=P.z_nut[0] - 1.0))
            return self._pose(Compound(children=[Pos(x, y, 0) * nut for x, y in self._pm(o)[2].bolts]), "bottom", pose)
        return self.kit.solid(f"pm_nuts_{o.spec.key}_{pose}", build)

    def pm_charge(self, o: Outline | None = None, from_y: float | None = None) -> str:
        """The rib support (forged charge) in the cavity of the closed pose (or of a bottom plate as printed)."""
        from build123d import Pos
        from .cad import rib_core
        from .mould import PRINT as P
        o = o or self.el

        def build():
            s = rib_core(o, with_hole=False)
            if from_y is not None:
                s = s & _box(-300, 300, from_y, 600, -100, 100)
            return Pos(0, 0, P.bottom - P.h) * s
        tag = "" if from_y is None else f"_from{from_y:g}"
        return self.kit.solid(f"pm_charge_{o.spec.key}{tag}", build)

    def pm_screws(self, z_head: float | None = None, pick=None) -> str:
        """Cap screws with their washers: seated (z_head None, closed pose) or with the heads' undersides at z_head."""
        from build123d import Compound, Pos
        from .mould import PRINT as P
        pts = self.lay.bolts if pick is None else [self.lay.bolts[i] for i in pick]
        zh = P.bottom + P.z_head if z_head is None else z_head
        tag = "all" if pick is None else "_".join(map(str, pick))

        def build():
            kids = []
            for x, y in pts:
                kids += [Pos(x, y, zh) * m6_bolt(P.screw_len),
                         _cyl(P.washer_d, P.washer_t, x, y, zh - P.washer_t) - _cyl(6.4, 3.0, x, y, zh - 2.5)]
            return Compound(children=kids)
        return self.kit.solid(f"pm_screws_{tag}_{zh:g}", build)

    def pm_dowels(self) -> str:
        """The 2 dowel pins, Ø6 x 30, in the closed pose (through both plates)."""
        from build123d import Compound, Pos
        from .mould import PRINT as P
        return self.kit.solid("pm_dowels", lambda: Compound(children=[Pos(x, y, 0) * dowel(P.height, 0.0)
                                                                      for x, y in self.lay.dowels]))

    def pm_drips(self, z: float) -> str:
        """Resin squeezed out of the vents of the printed mould's parting face at height z."""
        from build123d import Compound, Pos, Sphere
        from .mould import PRINT, vent_span

        def build():
            kids = []
            for v in self.lay.vents:
                _, (rx, ry) = vent_span(self.el, v, PRINT)
                nx, ny = v[2], v[3]
                x, y = rx - nx * 1.0, ry - ny * 1.0
                kids += [Pos(x, y, z) * Sphere(2.2), Pos(x + nx * 0.8, y + ny * 0.8, z - 4) * Sphere(1.6),
                         _cyl(2.4, 4.0, x + nx * 0.5, y + ny * 0.5, z - 4)]
            return Compound(children=kids)
        return self.kit.solid(f"pm_drips_{z:g}", build)

    # -- cut plate --
    def cut_plate(self, xs=(-110.0, 110.0)) -> tuple[str, list[str]]:
        from build123d import Pos, extrude
        from .cad import outline_face
        ys = (115.0, 405.0)

        def plate():
            p = _box(-230, 230, ys[0], ys[1], 0, C.face_t)
            for x in xs:
                p = p - Pos(x, 0, -1) * extrude(outline_face(self.el, 0.0), amount=C.face_t + 2)
            return p
        skins = [self.kit.solid(f"cut_skin_{i}", lambda x=x: Pos(x, 0, 0) * extrude(outline_face(self.el, 0.0),
                                                                                    amount=C.face_t))
                 for i, x in enumerate(xs)]
        return self.kit.solid("cut_plate", plate), skins


# ---------------------------------------------------------------- shots
SHOTS = ("parts", "A1_plates", "A2_trial", "A3_prepare", "B1_mix", "B2_pack", "B3_close", "B4_press", "B5_demould",
         "B6_trim", "C1_cut", "C2_layup", "C3_press", "C4_edges", "D1_coupon", "D2_print", "E1_fit", "E2_drill",
         "E3_glue", "E4_bolts", "E5_final")


def _paddle_group(b: Build, name: str, stage: str, loc=(0, 0, 0), rot=(0, 0, 0), off=(0, -Y0, 0),
                  handle_off=None, fixings_off=None, explode=None) -> dict:
    """The Elongated at a stage ('raw', 'finished', 'drilled'), the blade shifted by off; the handle (and the fixings)
    added when their offsets are given."""
    explode = explode or {}
    drilled = stage == "drilled"
    ps = [part("skin_top", b.skin(True, stage), "carbon", add(off, explode.get("skin_top", (0, 0, 0)))),
          part("core", b.core(drilled), "forged", add(off, explode.get("core", (0, 0, 0)))),
          part("skin_bottom", b.skin(False, stage), "carbon", add(off, explode.get("skin_bottom", (0, 0, 0))))]
    if handle_off is not None:
        ps.append(part("handle", b.handle(), "petg", add(off, handle_off), smooth=30))
    if fixings_off is not None:
        sc, nu = b.fixings()
        ps += [part("screws", sc, "steel", add(off, fixings_off[0])), part("nuts", nu, "steel", add(off, fixings_off[1]))]
    return dict(name=name, location=tuple(loc), rotation=tuple(rot), parts=ps)


def shot_parts(b: Build, res) -> Shot:
    """Exploded view of one paddle: the parts list."""
    ex = {"skin_top": (0, 0, 60), "skin_bottom": (0, 0, -60)}
    g = _paddle_group(b, "X", "drilled", loc=(0.0, 0.0, 0.13), rot=(10, 0, -32), off=(0, -Y0, 0),
                      handle_off=(0, -150, 0), fixings_off=((0, -150, 52), (0, -150, -46)), explode=ex)
    cam = aim(corners(b.kit, g), -55, 30, 1.2, res, margin=0.05)
    o = (0, -Y0, 0)
    return Shot("parts", [g], cam, anchors={
        "skin_top": ("X", add((40, 330, 68), o)), "core": ("X", add((70, 300, 5), o)),
        "skin_bottom": ("X", add((80, 280, -68), o)), "handle": ("X", add((0, -150 + 70, 16), o)),
        "screws": ("X", add((0, -150 + 144, 14.88 + 52 + 4), o)), "nuts": ("X", add((0, -150 + 156, -14.88 - 46 - 2), o))})


def _plate_x(o: Outline, y: float) -> float:
    """Half width of the printed mould plate of paddle o at height y."""
    from shapely.geometry import Polygon
    from .mould import PRINT, ring
    from .sheets_mould import _x_extent
    return _x_extent(Polygon(ring(o, PRINT.flange)), y)


def shot_A1(b: Build, res) -> Shot:
    """The four printed plates: the Elongated mould as printed (cavity and teeth up), the Hybrid mould turned over
    (back faces up: the nuts in their hex pockets, the counterbores and the cut names), and the hardware."""
    from build123d import Pos, Rot
    from .mould import PRINT as P
    from .mould import vent_span
    cx, ry = 140.0, (-172.0, 172.0)
    o_eb, o_et = (-cx, -Y0 + ry[0], 0), (-cx, -Y0 + ry[1], 0)
    o_hb, o_ht = (cx, -Y0 + ry[0], 0), (cx, -Y0 + ry[1], 0)
    hw_screw = b.kit.solid("hw_screw20", lambda: Pos(0, 0, 5) * Rot(0, 90, 0) * m6_bolt(P.screw_len))
    hw_pins = b.kit.solid("hw_pins30", lambda: Pos(0, 0, 3) * Rot(0, 90, 0) * dowel(P.height, -P.height / 2) +
                          Pos(0, 14, 3) * Rot(0, 90, 0) * dowel(P.height, -P.height / 2))
    hw_nut = b.kit.solid("hw_nut", lambda: Pos(0, 0, 6.6) * m6_nut())
    y_hw = ry[0] - 190.0
    parts = [part("el_bottom", b.mplate("bottom", "print"), "mould", o_eb),
             part("el_top", b.mplate("top", "print"), "mould", o_et),
             part("hy_bottom", b.mplate("bottom", "flipped", b.hy), "mould", o_hb),
             part("hy_nuts", b.pm_nuts("flipped", b.hy), "steel", o_hb),
             part("hy_top", b.mplate("top", "flipped", b.hy), "mould", o_ht),
             part("screw", hw_screw, "black_oxide", (-45, y_hw, 0)), part("pins", hw_pins, "steel", (25, y_hw - 9, 0)),
             part("nut", hw_nut, "steel", (85, y_hw, 0))]
    grp = dict(name="M", location=(0, 0, 0), rotation=(0, 0, 0), parts=parts)
    cam = aim(corners(b.kit, grp), -90, 50, 1.6, res, margin=0.04)
    hy_bolts = b._pm(b.hy)[2].bolts
    px, py = min(hy_bolts, key=lambda q: q[1])                    # throat-end bolt, nearest the camera
    y_name = b.hy.spec.length - 0.35 * (b.hy.spec.length - C.solid_to) + 7.0
    dx, dy = b.lay.dowels[0]
    vx, vy = vent_span(b.el, min(b.lay.vents, key=lambda v: v[1]), P)[1]
    nx_, ny_ = max(b.lay.notches, key=lambda n: (n[0], -n[1]))[:2]
    return Shot("A1_plates", [grp], cam, light_target=(0, 0, 0.02), anchors={
        "top": ("M", add((_groove_mid(b.el), 330, P.top_part), o_et)),
        "bottom": ("M", add((-_rib_mid(b.el), 300, P.bottom - C.rib_t), o_eb)),
        "pocket": ("M", add((-px, py, P.bottom - P.pocket_depth + P.nut_h), o_hb)),
        "cbore": ("M", add((px, py, P.teeth + P.top - P.cbore_depth), o_ht)),
        "label": ("M", add((-18.0, y_name, P.teeth + P.top), o_ht)),
        "dowel": ("M", add((dx, dy, P.bottom), o_eb)),
        "vent": ("M", add((vx, vy, P.bottom - 0.4), o_eb)),
        "notch": ("M", add((nx_, ny_, P.bottom - 1.0), o_eb)),
        "hardware": ("M", (-45 + 3, y_hw, 10))})


def shot_A2(b: Build, res) -> Shot:
    """Dry fit: the PLA trial rib support in the Elongated bottom plate, the top plate coming down over the pins."""
    from .mould import PRINT as P
    o = (0, -Y0, 0)
    lift = 110.0
    parts = [part("bottom", b.mplate("bottom", "closed"), "mould", o),
             part("trial", b.pm_charge(), "trial", o),
             part("pins", b.pm_dowels(), "steel", o),
             part("top", b.mplate("top", "closed"), "mould", add(o, (0, 0, lift)))]
    grp = dict(name="M", location=(0, 0, 0), rotation=(0, 0, -18), parts=parts)
    cam = aim(corners(b.kit, grp), -62, 44, 1.3, res, margin=0.05)
    dx, dy = b.lay.dowels[0]
    xr = _plate_x(b.el, 250.0)
    return Shot("A2_trial", [grp], cam, anchors={
        # the trial part and the parting face on the near side, where the lifted plate does not hide them
        "trial": ("M", add((_rib_mid(b.el), 210, P.bottom), o)), "top": ("M", add((60, 395, P.height + lift), o)),
        "bottom": ("M", add((xr, 250, P.bottom / 2), o)), "pins": ("M", add((dx, dy, P.height), o)),
        "parting": ("M", add((xr - 7, 285, P.bottom), o))},
        arrows=[("M", add((150, 260, P.height + lift + 10), o), add((150, 260, P.height + 18), o))])


def shot_A3(b: Build, res) -> Shot:
    """Close-up of the Elongated cavity: the faces to sand, seal, wax and coat with PVA."""
    from .mould import PRINT as P
    o = (0, -Y0, 0)
    grp = dict(name="M", location=(0, 0, 0), rotation=(0, 0, 0),
               parts=[part("bottom", b.mplate("bottom", "closed"), "mould", o)])
    f = P.bottom
    pts = [world(grp, add((x, y, z), o)) for x in (-122, 122) for y in (250, 412) for z in (0, f)]
    cam = aim(pts, -70, 42, 0.8, res, margin=0.02)
    return Shot("A3_prepare", [grp], cam, anchors={
        "floor": ("M", add((-_groove_mid(b.el), 345, f - C.core_t + 0.2), o)),
        "teeth": ("M", add((10.6, 352, f - C.rib_t), o)),
        "wall": ("M", add((-60, 386.5, f - 5.0), o)), "groove": ("M", add((40, 394.8, f - 0.7), o)),
        "parting": ("M", add((-95, 405, f), o))})


def _groove_mid(o: Outline) -> float:
    """x of the middle of the groove beside the middle rib (cavity floor between two main-plate teeth)."""
    from . import wave
    xs = wave.crossings(0.0, wave.inner_half(o.spec), wave.inner_half(o.spec))
    return (xs[0] + xs[1]) / 2


def _rib_mid(o: Outline) -> float:
    """x of the middle of the outermost rib (a main-plate tooth under the charge's top land)."""
    from . import wave
    a_in = wave.inner_half(o.spec)
    return max(wave.crests(0.0, a_in, a_in))


def _cup(b: Build) -> list[tuple[str, str]]:
    cup = b.kit.solid("cup", lambda: _cyl(110, 110) - _cyl(107, 110, z=2.0))
    resin = b.kit.solid("cup_resin", lambda: _cyl(106.4, 22, z=2.0))
    tow = b.kit.mesh("cup_tow", lambda: chips(z0=18.0, z_top=72.0))
    return [("cup", cup, "cup"), ("resin", resin, "epoxy"), ("tow", tow, "tow")]


def shot_B1(b: Build, res) -> Shot:
    """Forged-carbon charge: chopped tow and epoxy weighed into a cup on the scale; resin and hardener."""
    from build123d import Pos
    body = b.kit.solid("scale_body", lambda: _box(-100, 100, -130, 100, 0, 32))
    pan = b.kit.solid("scale_pan", lambda: _box(-85, 85, -80, 90, 32, 36))
    disp = b.kit.solid("scale_display", lambda: _box(-38, 38, -124, -102, 32, 33.2))
    bottle = b.kit.solid("bottle", lambda: _cyl(64, 150) + _cyl(30, 10, z=150))
    cap = b.kit.solid("bottle_cap", lambda: Pos(0, 0, 160) * _cyl(34, 22))
    bottle2 = b.kit.solid("bottle2", lambda: _cyl(54, 120) + _cyl(26, 8, z=120))
    cap2 = b.kit.solid("bottle2_cap", lambda: Pos(0, 0, 128) * _cyl(30, 18))
    cup = [part(n, m, mat, (0, 5, 36)) for n, m, mat in _cup(b)]
    parts = [part("body", body, "plastic_black"), part("pan", pan, "alu"), part("display", disp, "display"),
             *cup, part("resin_bottle", bottle, "plastic_white", (175, 40, 0)), part("resin_cap", cap, "cap_red", (175, 40, 0)),
             part("hardener_bottle", bottle2, "plastic_white", (165, -70, 0)),
             part("hardener_cap", cap2, "cap_blue", (165, -70, 0))]
    grp = dict(name="S", location=(0, 0, 0), rotation=(0, 0, -12), parts=parts)
    cam = aim(corners(b.kit, grp), -80, 30, 1.0, res, margin=0.05)
    return Shot("B1_mix", [grp], cam, light_target=(0, 0, 0.08), anchors={
        "tow": ("S", (10, 0, 36 + 62)), "resin": ("S", (175, 40 + 32, 90)), "hardener": ("S", (165, -70 + 27, 70)),
        "display": ("S", (0, -113, 33.2)), "cup": ("S", (52, -20, 36 + 100))})


def shot_B2(b: Build, res) -> Shot:
    """Filling the Elongated cavity: the gaps between the teeth and the frame first; the throat end still to fill."""
    from .mould import PRINT as P
    o = (0, -Y0, 0)
    y_fill = 240.0
    parts = [part("bottom", b.mplate("bottom", "closed"), "mould", o),
             part("charge", b.pm_charge(from_y=y_fill), "forged", o)]
    parts += [part(n, m, mat, (205, 40, 0)) for n, m, mat in _cup(b)]
    grp = dict(name="M", location=(0, 0, 0), rotation=(0, 0, -10), parts=parts)
    cam = aim(corners(b.kit, grp), -68, 40, 1.3, res, margin=0.05)
    f = P.bottom
    return Shot("B2_pack", [grp], cam, anchors={
        "gaps": ("M", add((-_groove_mid(b.el), 300, f - C.core_t + C.rib_t), o)),
        "frame": ("M", add((-(b.el.spec.width / 2 - C.frame_w / 2), 280, f), o)),
        "throat": ("M", add((0, 150, f - C.core_t + 0.5), o)), "cup": ("M", (205 + 30, 40, 80)),
        "teeth": ("M", add((_rib_mid(b.el), 205, f - C.rib_t), o))})


def shot_B3(b: Build, res) -> Shot:
    """Closing the Elongated mould: dowel pins in the bottom plate, the top plate and 4 cap screws coming down."""
    from .mould import PRINT as P
    o = (0, -Y0, 0)
    lift = 85.0
    pick = (0, 1, 2, len(b.lay.bolts) - 1)
    zh = P.height + lift + 60.0                     # undersides of the screw heads, above the lifted plate
    parts = [part("bottom", b.mplate("bottom", "closed"), "mould", o),
             part("charge", b.pm_charge(), "forged", o),
             part("pins", b.pm_dowels(), "steel", o),
             part("top", b.mplate("top", "closed"), "mould", add(o, (0, 0, lift))),
             part("screws", b.pm_screws(zh, pick), "black_oxide", o)]
    grp = dict(name="M", location=(0, 0, 0), rotation=(0, 0, -15), parts=parts)
    cam = aim(corners(b.kit, grp), -64, 30, 1.4, res, margin=0.05)
    dx, dy = b.lay.dowels[0]
    bx, by = b.lay.bolts[pick[1]]
    xr = _plate_x(b.el, 250.0)
    return Shot("B3_close", [grp], cam, anchors={
        "pins": ("M", add((dx, dy, P.height), o)), "top": ("M", add((-80, 380, P.height + lift), o)),
        "screws": ("M", add((bx, by, zh + 6), o)), "bottom": ("M", add((xr, 250, P.bottom / 2), o)),
        "charge": ("M", add((_rib_mid(b.el), 200, P.bottom), o))},     # near side, not under the lifted plate
        arrows=[("M", add((150, 230, P.height + lift + 10), o), add((150, 230, P.height + 22), o))])


def shot_B4(b: Build, res) -> Shot:
    """The closed mould between two platens with four F-clamps, on two battens; resin at the vents."""
    from build123d import Compound, Pos, Rot
    from .mould import PRINT as P
    from .mould import vent_span
    zb = 40.0                                       # battens
    p1 = (zb, zb + 12.0)                            # lower platen
    m0 = p1[1]                                      # back face of the bottom plate
    p2 = (m0 + P.height, m0 + P.height + 12.0)      # upper platen
    zt = p2[1]
    top_, _, _ = b._pm()
    bb = top_.bounding_box()                        # the mould plate; the platens are 6 mm larger all round
    px0, px1, py0, py1 = bb.min.X - 6, bb.max.X + 6, bb.min.Y - 6 - Y0, bb.max.Y + 6 - Y0
    platen = b.kit.solid("platen_mould", lambda: _box(px0, px1, py0, py1, 0, 12))
    places = [(px0 - 8, 80, 0), (px1 + 8, 80, 180), (0, py0 - 8, 90), (0, py1 + 8, -90)]

    def clamps(i):
        def build():
            kids = []
            for x, y, a in places:
                s_, p_ = f_clamp(zb, zt)
                kids.append(Pos(x, y, 0) * Rot(0, 0, a) * (s_ if i == 0 else p_))
            return Compound(children=kids)
        return build
    o = (0, -Y0, m0)
    parts = [part("batten_l", b.kit.solid("batten2", lambda: _box(-25, 25, -200, 200, 0, zb)), "wood", (-75, 0, 0)),
             part("batten_r", b.kit.solid("batten2", lambda: _box(-25, 25, -200, 200, 0, zb)), "wood", (75, 0, 0)),
             part("platen_lo", platen, "alu", (0, 0, p1[0])),
             part("bottom", b.mplate("bottom", "closed"), "mould", o),
             part("top", b.mplate("top", "closed"), "mould", o),
             part("drips", b.pm_drips(P.bottom), "epoxy", o),
             part("platen_hi", platen, "alu", (0, 0, p2[0])),
             part("clamp_steel", b.kit.solid(f"clamps4_steel_{zt:g}_{px1:.0f}_{py1:.0f}", clamps(0)), "steel"),
             part("clamp_paint", b.kit.solid(f"clamps4_paint_{zt:g}_{px1:.0f}_{py1:.0f}", clamps(1)), "clamp")]
    grp = dict(name="M", location=(0, 0, 0), rotation=(0, 0, -20), parts=parts)
    cam = aim(corners(b.kit, grp), -58, 20, 1.4, res, margin=0.05)
    vx, vy = vent_span(b.el, min((v for v in b.lay.vents if v[0] >= 0), key=lambda v: v[1]), P)[1]
    nx_, ny_ = max(b.lay.notches, key=lambda n: (n[0], -n[1]))[:2]
    xr = _plate_x(b.el, 250.0)
    return Shot("B4_press", [grp], cam, light_target=(0, 0, 0.06), anchors={
        "platen": ("M", (60, -100, zt)), "clamp": ("M", (px1 + 8, 80 - 9, zt + 50)),
        "mould": ("M", add((xr, 250, P.bottom / 2), o)),
        "vent": ("M", add((vx, vy, P.bottom), o)), "notch": ("M", add((nx_, ny_, P.bottom + 0.5), o)),
        "battens": ("M", (75, -200, 20))})


def shot_B5(b: Build, res) -> Shot:
    """The opened mould after the cure: the rib support eased out from the throat end with a plastic wedge."""
    from build123d import Plane, Pos, extrude
    from build123d import Polygon as BPolygon
    from .mould import PRINT as P
    cx, lift = 140.0, 55.0
    o_top, o_bot = (-cx, -Y0, 0), (cx, -Y0, 0)
    wedge = b.kit.solid("wedge", lambda: extrude(Plane.YZ * BPolygon((0, 9), (0, 0), (70, 0), align=None),
                                                 amount=24).moved(Pos(-12, 0, 0)))
    parts = [part("top", b.mplate("top", "print"), "mould", o_top),
             part("bottom", b.mplate("bottom", "closed"), "mould", o_bot),
             part("el", b.pm_charge(), "forged", add(o_bot, (0, 0, lift))),
             part("wedge", wedge, "nylon", add(o_bot, (0, 58, P.bottom)))]
    grp = dict(name="M", location=(0, 0, 0), rotation=(0, 0, 0), parts=parts)
    cam = aim(corners(b.kit, grp), -90, 46, 1.6, res, margin=0.04)
    nx_, ny_ = max(b.lay.notches, key=lambda n: (n[0], -n[1]))[:2]
    xf = b.el.spec.width / 2 - C.frame_w / 2
    return Shot("B5_demould", [grp], cam, light_target=(0, 0, 0.03), anchors={
        "el": ("M", add((xf, 300, P.bottom + lift), o_bot)), "wedge": ("M", add((0, 90, P.bottom + 4.5), o_bot)),
        "notch": ("M", add((nx_, ny_, P.bottom - 1.0), o_bot)),
        "top": ("M", add((_groove_mid(b.el), 300, P.top_part), o_top)),
        "bottom": ("M", add((-(_plate_x(b.el, 300.0) - 9.0), 300, P.bottom), o_bot))},
        arrows=[("M", add((-118, 190, P.bottom + 8), o_bot), add((-118, 190, P.bottom + lift + 22), o_bot))])


def shot_B6(b: Build, res) -> Shot:
    """The two moulded rib supports with their flash, before trimming."""
    oe, oh = (-112, -Y0, 5), (112, -Y0, 5)
    blk = b.kit.solid("sanding_block", lambda: _box(-35, 35, -15, 15, 2, 26))
    pad = b.kit.solid("sanding_pad", lambda: _box(-35, 35, -15, 15, 0, 2))
    parts = [part("el", b.core(False), "forged", oe), part("el_flash", b.flash(b.el), "forged", oe),
             part("hy", b.core(False, b.hy), "forged", oh), part("hy_flash", b.flash(b.hy), "forged", oh),
             part("block", blk, "rubber", (0, -175, 0)), part("pad", pad, "abrasive", (0, -175, 0))]
    grp = dict(name="R", location=(0, 0, 0), rotation=(0, 0, 0), parts=parts)
    cam = aim(corners(b.kit, grp), -90, 52, 1.3, res, margin=0.05)
    return Shot("B6_trim", [grp], cam, anchors={
        "flash": ("R", add((-103.5, 300, 5), oe)), "el": ("R", add((0, 330, 5), oe)), "hy": ("R", add((0, 330, 5), oh)),
        "edge": ("R", add((95, 250, 0), oh)), "block": ("R", (0, -175, 26))})


def shot_C1(b: Build, res) -> Shot:
    """Two skins cut from a 3 mm cured carbon plate, lifted out of it."""
    plate, skins = b.cut_plate()
    o, lift = (0, -Y0, 0), 40.0
    parts = [part("plate", plate, "carbon", o)] + [part(f"skin{i}", s, "carbon", add(o, (0, 0, lift)))
                                                   for i, s in enumerate(skins)]
    grp = dict(name="P", location=(0, 0, 0), rotation=(0, 0, 0), parts=parts)
    cam = aim(corners(b.kit, grp), -90, 40, 1.4, res, margin=0.05)
    return Shot("C1_cut", [grp], cam, anchors={
        "plate": ("P", add((0, 140, 3), o)), "skin": ("P", add((110 + 40, 300, 3 + lift), o)),
        # the cut line on the plate along the taper, in front of the lifted skin
        "outline": ("P", add((-110 - b.el.half_width_at(170.0) - 1.5, 170, 3), o)),
        "edge": ("P", add((110 + 100, 280, 1.5 + lift), o))},
        arrows=[("P", add((-110, 255, 6), o), add((-110, 255, lift + 2), o))])


def shot_C2(b: Build, res) -> Shot:
    """Lay-up: bottom skin, the core with epoxy on its bond faces, the top skin coming down."""
    o = (0, -Y0, 8.0)
    ex = {"core": (0, 0, 35), "skin_top": (0, 0, 75)}
    g = _paddle_group(b, "L", "raw", rot=(0, 0, -25), off=o, explode=ex)
    g["parts"] += [part("epoxy_top", b.epoxy_film(True), "epoxy", add(o, ex["core"])),
                   part("epoxy_bottom", b.epoxy_film(False), "epoxy", add(o, ex["core"]))]
    cam = aim(corners(b.kit, g), -60, 30, 1.2, res, margin=0.05)
    return Shot("C2_layup", [g], cam, anchors={
        "skin_top": ("L", add((60, 330, 8 + 75), o)),
        "epoxy": ("L", add((b.el.spec.width / 2 - C.frame_w / 2, 330, 5.4 + 35), o)),
        "core": ("L", add((100, 250, 0 + 35), o)), "skin_bottom": ("L", add((80, 220, -5), o)),
        "split": ("L", add((0, 130, 8 + 75), o))},
        arrows=[("L", add((135, 300, 8 + 75), o), add((135, 300, 8 + 40), o)),
                ("L", add((135, 300, 0 + 32), o), add((135, 300, 0 + 8), o))])


def shot_C3(b: Build, res) -> Shot:
    """The bonded blade pressed between aluminium platens with release film, six F-clamps, on two battens."""
    from build123d import Compound, Pos, Rot
    zb = 40.0
    p1 = (zb, zb + 12.0)                      # lower platen
    f1 = p1[1] + 0.2                          # film
    blade = (f1, f1 + 16.0)
    f2 = blade[1] + 0.2
    p2 = (f2, f2 + 12.0)
    zt = p2[1]
    platen = b.kit.solid("platen", lambda: _box(-150, 150, -170, 170, 0, 12))
    film = b.kit.solid("film", lambda: _box(-158, 158, -178, 178, 0, 0.2))
    places = [(-158, -80, 0), (-158, 80, 0), (158, -80, 180), (158, 80, 180), (0, -178, 90), (0, 178, -90)]

    def clamps(i):
        def build():
            kids = []
            for x, y, a in places:
                s, p_ = f_clamp(zb, zt)
                kids.append(Pos(x, y, 0) * Rot(0, 0, a) * (s if i == 0 else p_))
            return Compound(children=kids)
        return build
    o = (0, -Y0, blade[0] + 8.0)
    blade_parts = _paddle_group(b, "P", "raw", off=o)["parts"]
    parts = [part("batten_l", b.kit.solid("batten2", lambda: _box(-25, 25, -200, 200, 0, zb)), "wood", (-75, 0, 0)),
             part("batten_r", b.kit.solid("batten2", lambda: _box(-25, 25, -200, 200, 0, zb)), "wood", (75, 0, 0)),
             part("platen_lo", platen, "alu", (0, 0, p1[0])), part("film_lo", film, "film", (0, 0, p1[1])),
             *blade_parts, part("film_hi", film, "film", (0, 0, blade[1])), part("platen_hi", platen, "alu", (0, 0, p2[0])),
             part("clamp_steel", b.kit.solid(f"clamps_steel_{zt:g}", clamps(0)), "steel"),
             part("clamp_paint", b.kit.solid(f"clamps_paint_{zt:g}", clamps(1)), "clamp")]
    grp = dict(name="P", location=(0, 0, 0), rotation=(0, 0, -15), parts=parts)
    cam = aim(corners(b.kit, grp), -55, 26, 1.5, res, margin=0.05)
    return Shot("C3_press", [grp], cam, light_target=(0, 0, 0.08), anchors={
        "platen": ("P", (60, -120, zt)), "film": ("P", (157, -40, blade[1] + 0.2)),
        "clamp": ("P", (158 - 0, 80 - 9, zt + 50)), "battens": ("P", (75, -200, 20))})


def shot_C4(b: Build, res) -> Shot:
    """Close-up of the head corner after bonding: edges sanded flush with the core, outer edges rounded R0.8."""
    o = (0, -Y0, 8.0)
    g = _paddle_group(b, "B", "finished", off=o)
    blk = b.kit.solid("sanding_block", lambda: _box(-35, 35, -15, 15, 2, 26))
    pad = b.kit.solid("sanding_pad", lambda: _box(-35, 35, -15, 15, 0, 2))
    g["parts"] += [part("block", blk, "rubber", (172, 105, 0)), part("pad", pad, "abrasive", (172, 105, 0))]
    pts = [world(g, add((x, y, z), o)) for x in (20, 128) for y in (296, 392) for z in (-8, 8)]
    cam = aim(pts, -35, 22, 0.55, res, margin=0.03)
    cx, cy = b.el.spec.width / 2 - b.el.spec.corner_r, b.el.spec.length - b.el.spec.corner_r
    def edge(deg, inset):
        a = math.radians(deg)
        return cx + (b.el.spec.corner_r - inset) * math.cos(a), cy + (b.el.spec.corner_r - inset) * math.sin(a)
    (ex, ey), (rx, ry) = edge(-10, 0.2), edge(45, 0.4)
    return Shot("C4_edges", [g], cam, anchors={
        "skin": ("B", add((ex, ey, 6.5), o)), "core": ("B", add((100.0, 320, 0), o)),
        "round": ("B", add((rx, ry, 7.8), o)), "skin_b": ("B", add((100.0, 300, -6.5), o)),
        "face": ("B", add((60, 330, 8), o))},
        dims=[("thick", "B", add((100.0, 305, -8), o), add((100.0, 305, 8), o))])


def shot_D1(b: Build, res) -> Shot:
    """The slot fit-test coupon pushed onto the end of the throat (the blade on a block)."""
    zb = 45.0
    o = (0, -Y0, zb + 8.0)
    g = _paddle_group(b, "B", "finished", off=o)
    g["parts"] += [part("block", b.kit.solid("block_d1", lambda: _box(-70, 70, -60, 120, 0, zb)), "wood"),
                   part("coupon", b.coupon(), "petg", o, smooth=20)]
    # from the side and a little from the blade end: all 3 blocks, the blade in the middle slot and the slot mouths
    # (the dimples are on the middle block's mouth face) in view
    pts = [world(g, add((x, y, z), o)) for x in (-20, 30) for y in (125, 168) for z in (-40, 40)]
    cam = aim(pts, 25, 22, 0.6, res, margin=0.07)
    return Shot("D1_coupon", [g], cam, anchors={
        "coupon": ("B", add((6, 136, 36.5), o)),             # top wall of the +0.1 mm block (solid, not a slot)
        "slot": ("B", add((6, 141, 8.6), o)),                # +x face of the middle block, at the slot mouth
        "dimples": ("B", add((-2.2, 142, 10.4), o)), "throat": ("B", add((18, 160, 8), o))})


def shot_D2(b: Build, res) -> Shot:
    """The handle printed butt down on a textured PEI sheet, the hot end just lifted off."""
    from build123d import Align, Cone
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    bed = b.kit.solid("bed", lambda: _box(-125, 125, -105, 105, 0, 5))
    base = b.kit.solid("bed_base", lambda: _box(-128, 128, -108, 108, -6, 0))
    blockm = b.kit.solid("hotend_block", lambda: _box(-11, 9, -8, 8, 7, 18))
    nozzle = b.kit.solid("nozzle", lambda: Cone(0.6, 3.5, 4.0, align=low) + _hex(7.0, 3.0, z=4.0))
    sink = b.kit.solid("heatsink", lambda: _cyl(6, 12, z=18) + _cyl(22, 26, z=30))
    hx, hy_, hz = 26.0, -16.0, 5.0 + HANDLE.top + 4.0      # the nozzle tip, 4 mm over the prong tips
    bedg = dict(name="B", location=(0, 0, 0), rotation=(0, 0, 25), parts=[
        part("bed", bed, "pei"), part("base", base, "plastic_black"),
        part("block", blockm, "alu", (hx, hy_, hz)), part("nozzle", nozzle, "brass", (hx, hy_, hz)),
        part("sink", sink, "alu", (hx, hy_, hz))])
    hg = dict(name="H", location=(0, 0, 0.005), rotation=(90, 0, 25), parts=[part("handle", b.handle(), "petg", smooth=30)])
    pts = (corners(b.kit, hg) + [world(bedg, (x, y, 0)) for x in (-125, 125) for y in (-105, 105)] +
           [world(bedg, (hx + dx, hy_, hz + 32)) for dx in (-13, 13)])
    cam = aim(pts, -62, 24, 0.9, res, margin=0.05)
    zo = b.z_out
    return Shot("D2_print", [bedg, hg], cam, light_target=(0, 0, 0.08), anchors={
        "solid": ("H", (14.0, 95, zo)), "infill": ("H", (12.0, 25, 15.0)), "prongs": ("H", (0, 168, zo - 1.0)),
        "bed": ("B", (90, -70, 5)), "nozzle": ("B", (hx, hy_, hz + 0.5))},
        dims=[("level45", "H", (-28, 45, 0), (28, 45, 0))])


def _handle_cam(res, target_y=0.122, eye_rel=(0.150, 0.040, 0.120)):
    from .render3d import handle_view
    tgt, eye = handle_view(target_y, eye_rel)
    return dict(location=eye, target=tgt, lens=38)


def _slot_mouth(pull: float) -> tuple:
    """A point in the handle's slot (mid-plane), seen through its open near side with the handle pulled back."""
    return (12.0, 160.0 + pull, 0.0)


def shot_E1(b: Build, res) -> Shot:
    """Dry fit: the handle slides onto the throat (no holes in the blade yet)."""
    from .render3d import HANDLE_Z
    pull = -60.0
    o = (0, 0, 0)
    g = _paddle_group(b, "H", "finished", loc=(0, 0, HANDLE_Z), rot=(0, 0, -60), off=o, handle_off=(0, pull, 0))
    cam = _handle_cam(res)
    zo = b.z_out
    return Shot("E1_fit", [g], cam, anchors={
        "slot": ("H", _slot_mouth(pull)), "throat": ("H", (0, 152, 8)), "prong": ("H", (0, 168 + pull, zo - 0.5)),
        "split": ("H", (0, 130, 8)), "blade": ("H", (20, 185, 8))},
        arrows=[("H", (0, 120 + pull, zo + 5), (0, 168 + pull, zo + 5))])


def shot_E2(b: Build, res) -> Shot:
    """Drilling the blade Ø4.3 through the handle's printed holes, the throat backed by a scrap block."""
    from build123d import Align, Cone, Pos
    from .render3d import HANDLE_Z
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    zo = b.z_out
    y1 = HANDLE.bolt_y[0]
    tip = HANDLE.bolt_hole / 2 / math.tan(math.radians(59))          # 118 deg point
    bit = b.kit.solid("drill_bit", lambda: Cone(0.05, HANDLE.bolt_hole / 2, tip, align=low) +
                      _cyl(HANDLE.bolt_hole, 62.0, z=tip))
    chuck = b.kit.solid("chuck", lambda: Pos(0, 0, 62.0) * (Cone(7.0, 14.0, 16.0, align=low) + _cyl(28.0, 44.0, z=16.0)))
    blk = b.kit.solid("block_e2", lambda: _box(-45, 45, 118, 200, 0, HANDLE_Z * 1000 - zo))
    g = _paddle_group(b, "H", "finished", loc=(0, 0, HANDLE_Z), rot=(0, 0, -60), off=(0, 0, 0), handle_off=(0, 0, 0))
    g["parts"] += [part("bit", bit, "drill", (0, y1, zo + 6.0)), part("chuck", chuck, "steel", (0, y1, zo + 6.0)),
                   part("block", blk, "wood", (0, 0, -HANDLE_Z * 1000))]
    cam = _handle_cam(res, 0.150, (0.17, 0.03, 0.19))
    return Shot("E2_drill", [g], cam, anchors={
        "bit": ("H", (0, y1, zo + 30)), "hole2": ("H", (0, HANDLE.bolt_y[1], zo - 4.5)),
        "block": ("H", (40, 120, -zo - 3)), "handle": ("H", (16, 110, 14))},
        arrows=[("H", (-22, y1, zo + 50), (-22, y1, zo + 10))])


def shot_E3(b: Build, res) -> Shot:
    """Bonding: the abraded prong area of the throat (blue), methacrylate adhesive on it, the handle ready to slide
    back on."""
    from build123d import Pos, Rot, Sphere
    from shapely.geometry import LineString
    from .render3d import HANDLE_Z
    pull = -60.0
    area = b.prong_area                          # where the prongs touch the throat

    def zone():
        from build123d import Polygon as BPolygon
        from build123d import extrude
        from .cad import bolt_holes, outline_face
        prongs = extrude(BPolygon(*area.exterior.coords[:-1], align=None), amount=30, both=True)   # either winding
        return (extrude(outline_face(b.el, C.thickness / 2), amount=0.15) & prongs) - bolt_holes()

    def beads():
        from build123d import Compound
        kids = []
        for y in (137.0, 150.0, 165.0, 171.0):
            seg = area.intersection(LineString([(-200, y), (200, y)]))
            half = 0.38 * seg.length
            r = 1.4
            z = C.thickness / 2 + 0.15 + r * 0.8
            kids += [Pos(-half, y, z) * Rot(0, 90, 0) * _cyl(2 * r, 2 * half), Pos(-half, y, z) * Sphere(r),
                     Pos(half, y, z) * Sphere(r)]
        return Compound(children=kids)
    g = _paddle_group(b, "H", "drilled", loc=(0, 0, HANDLE_Z), rot=(0, 0, -60), off=(0, 0, 0), handle_off=(0, pull, 0))
    g["parts"] += [part("zone", b.kit.solid("throat_zone", zone), "highlight"),
                   part("beads", b.kit.solid("adhesive_beads", beads), "adhesive")]
    cam = _handle_cam(res)
    return Shot("E3_glue", [g], cam, anchors={
        "zone": ("H", (-12, 133, 8.1)), "beads": ("H", (6, 150, 9.6)), "slot": ("H", _slot_mouth(pull)),
        "hole": ("H", (0, HANDLE.bolt_y[0], 8))},
        arrows=[("H", (0, 120 + pull, b.z_out + 5), (0, 168 + pull, b.z_out + 5))])


def shot_E4(b: Build, res) -> Shot:
    """Screws in from the front, nuts in the hex pockets behind."""
    from .render3d import HANDLE_Z
    up, down = 30.0, -26.0
    g = _paddle_group(b, "H", "drilled", loc=(0, 0, HANDLE_Z), rot=(0, 0, -60), off=(0, 0, 0), handle_off=(0, 0, 0),
                      fixings_off=((0, 0, up), (0, 0, down)))
    cam = _handle_cam(res, 0.135, (0.16, 0.02, 0.10))
    zo = b.z_out
    return Shot("E4_bolts", [g], cam, anchors={
        "screw": ("H", (3.5, HANDLE.bolt_y[1], zo - HANDLE.cbore_depth + 4 + up)),
        "thread": ("H", (2.0, HANDLE.bolt_y[0], zo - 12 + up)),
        "nut": ("H", (3.5, HANDLE.bolt_y[0], -(zo - HANDLE.nut_depth) - 3.2 + down)),
        "cbore": ("H", (0, HANDLE.bolt_y[0], zo))},
        arrows=[("H", (-14, 150, zo + up - 6), (-14, 150, zo + 3)), ("H", (-14, 150, -zo + down - 4), (-14, 150, -zo - 2))])


def shot_E5(b: Build, res) -> Shot:
    """The finished paddle on the bench: the checks of the last inspection."""
    import trimesh
    hm = trimesh.load(b.handle(), force="mesh")
    i = int(np.argmin(hm.vertices[:, 2]))
    y1, z1 = float(hm.vertices[i, 1]), float(hm.vertices[i, 2])
    y2, z2 = b.el.spec.length, -C.thickness / 2
    tilt = math.degrees(math.atan2(z1 - z2, y2 - y1))       # handle and tip both on the bench
    g = _paddle_group(b, "F", "drilled", rot=(tilt, 0, -28), off=(0, 0, 0), handle_off=(0, 0, 0),
                      fixings_off=((0, 0, 0), (0, 0, 0)))
    r = _rot((tilt, 0, 0))
    g["location"] = (0.0, 0.0, float(-(r @ np.array([0, y1, z1]) * 1e-3)[2]))
    sp = b.el.spec
    dim_pts = [world(g, (x, y, 0)) for x, y in ((sp.width / 2 + 34, 0), (sp.width / 2 + 34, sp.length),
                                                (-sp.width / 2, sp.length + 28), (sp.width / 2, sp.length + 28))]
    cam = aim(corners(b.kit, g, names=("skin_top", "handle")) + dim_pts, -72, 42, 1.2, res, margin=0.06)
    bal = 232.3
    return Shot("E5_final", [g], cam, anchors={
        "balance": ("F", (0, bal, 8)), "edge": ("F", (sp.width / 2, 250, 0)), "handle": ("F", (10, 60, 14)),
        "screws": ("F", (0, HANDLE.bolt_y[0], b.z_out))},
        dims=[("length", "F", (sp.width / 2 + 28, 0, 0), (sp.width / 2 + 28, sp.length, 0)),
              ("width", "F", (-sp.width / 2, sp.length + 22, 0), (sp.width / 2, sp.length + 22, 0)),
              ("len_a", "F", (16, 0, 0), (sp.width / 2 + 34, 0, 0)), ("len_b", "F", (0, sp.length, 0),
                                                                        (sp.width / 2 + 34, sp.length, 0)),
              ("wid_a", "F", (-sp.width / 2, sp.length - 40, 0), (-sp.width / 2, sp.length + 28, 0)),
              ("wid_b", "F", (sp.width / 2, sp.length - 40, 0), (sp.width / 2, sp.length + 28, 0))])


# ---------------------------------------------------------------- render
def render_steps(el: Outline, hy: Outline, out: Path = OUT, resolution=(1600, 1000), samples: int = 64,
                 names=SHOTS, reuse: bool = False, render: bool = True, log=print) -> list[Path]:
    """Build every shot's scene, render it with Blender and write <name>.jpg and <name>.json (the overlay)."""
    from PIL import Image
    from .render3d import STUDIO, run_blender, studio_lights, write_scene
    out.mkdir(parents=True, exist_ok=True)
    work = out / "_work"
    kit = Kit(work, reuse)
    b = Build(el, hy, kit)
    tex = work / "carbon_plain.png"
    if reuse and tex.exists():
        carbon = (str(tex), (-0.26, 0.10, 0.52, 0.33))
    else:
        carbon = carbon_texture(tex, el)
    mats = step_materials(carbon)
    done = []
    for n in names:
        s = globals()["shot_" + ("parts" if n == "parts" else n.split("_")[0])](b, resolution)
        (out / f"{n}.json").write_text(json.dumps(s.overlay(resolution), indent=1))
        if not render:
            continue
        png = work / f"{n}.png"                 # Blender's PNG stays in _work; the booklet uses the JPEG
        studio = {**STUDIO, "exposure": -0.5, **s.studio}
        lights = studio_lights(s.light_target)
        for i, k in ((2, 0.3), (3, 0.3), (4, 0.6)):          # weaker rim and top lights: flat carbon faces read dark
            lights[i]["energy"] *= k
        scene = write_scene(work / f"{n}.json", resolution=list(resolution), samples=samples, denoise=True,
                            materials=mats, groups=s.groups, lights=lights,
                            camera=s.camera, output=str(png), **studio)
        run_blender(scene, work / f"{n}.log")
        jpg = out / f"{n}.jpg"
        Image.open(png).convert("RGB").save(jpg, quality=92, optimize=True)
        done.append(jpg)
        log(f"rendered {jpg}")
    return done
