"""The seven grip surface designs (rev 9: NEURO-TREAD, CARBON MATRIX and VORONOI-CORE were dropped).

Each design function receives a Ctx and returns a dict:
    t     (Mp, N) float in [0,1]  - relief: 0 = base wall (1.5 mm), 1 = crest (3.5 mm)
    rgb   (Mp, N, 3) uint8        - preview colour map (render only, never in the STL)
    holes list[shapely Polygon]   - optional (S, z) windows punched through the wall

All designs share the same cavity, foot, top taper and 1.5/3.5 mm wall/crest limits, so
they are drop-in replacements for the reference sleeve.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, map_coordinates
from shapely import affinity
from shapely.geometry import Point, Polygon, MultiPoint, box
from shapely.ops import unary_union, voronoi_diagram

from grip_core import ZONE_LO as Z_LO, ZONE_HI as Z_HI   # textured zone (smooth collars outside)


def sm(e0, e1, x):
    x = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, w):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a + (b - a) * np.asarray(w)[..., None]


def gauss(x, s):
    return np.exp(-0.5 * (x / s) ** 2)


def pdiff(a, b, L):
    return (a - b + L / 2) % L - L / 2


class Ctx:
    def __init__(self, F, res=0.25, seed=7):
        self.F, self.L, self.N, self.S, self.res = F, F.L, F.N, F.S, res
        _, self.Z, _ = F.rows(res)
        self.S2, self.Z2 = np.meshgrid(F.S, self.Z)
        self.z0, self.z1 = Z_LO, Z_HI
        self.hz = self.z1 - self.z0
        self.seed = seed


class Canvas:
    """High-resolution periodic raster of the unrolled surface (S wraps, z does not)."""

    def __init__(self, c, res=0.1):
        self.c, self.L, self.res = c, c.L, res
        self.zlo, self.zhi = c.Z[0], c.Z[-1]
        self.W = int(round(self.L / res))
        self.H = int(round((self.zhi - self.zlo) / res)) + 1

    def image(self):
        return Image.new("L", (self.W, self.H), 0)

    def _pts(self, S, z, shift):
        return [((s + shift) / self.res, (zz - self.zlo) / self.res) for s, zz in zip(S, z)]

    def line(self, draw, S, z, width=1, fill=255):
        for sh in (-self.L, 0.0, self.L):
            draw.line(self._pts(S, z, sh), fill=fill, width=width)

    def polygon(self, draw, S, z, fill=255):
        for sh in (-self.L, 0.0, self.L):
            draw.polygon(self._pts(S, z, sh), fill=fill)

    def edt(self, img):
        """Distance (mm) from every pixel to the nearest drawn pixel."""
        return distance_transform_edt(np.asarray(img) == 0) * self.res

    def sample(self, arr, order=1):
        co = [(self.c.Z2 - self.zlo) / self.res, self.c.S2 / self.res]
        return map_coordinates(np.asarray(arr, float), co, order=order, mode="grid-wrap")


# ---------------------------------------------------------------------------------
# 01  VORTEX GRIP - braided over/under helical straps
# ---------------------------------------------------------------------------------
def vortex(c):
    S, Z = c.S2, c.Z2
    n, m = 8, np.tan(np.radians(36))
    Ls = c.L / n
    a, b = (S - m * Z) / Ls, (S + m * Z) / Ls
    par = (np.floor(a) + np.floor(b)) % 2
    wf = 0.40
    ua, ub = (a % 1 - .5) / (wf / 2), (b % 1 - .5) / (wf / 2)
    mA, mB = 1 - sm(0.55, 1.0, np.abs(ua)), 1 - sm(0.55, 1.0, np.abs(ub))
    lvA, lvB = 0.50 + 0.22 * (1 - np.abs(ua) ** 2), 0.50 + 0.22 * (1 - np.abs(ub) ** 2)
    valley, drop = 0.04, 0.16
    aover = (par == 0)
    tA = valley + (lvA - valley - drop * mB * (~aover)) * mA
    tB = valley + (lvB - valley - drop * mA * aover) * mB
    t = np.maximum(tA, tB)
    w = sm(0.22, 0.45, t)
    rgb = lerp((52, 30, 82), (156, 108, 222), w)
    rgb = rgb * (0.86 + 0.14 * t)[..., None]
    cls = (w > 0.5).astype(np.uint8)
    return dict(t=t, rgb=rgb, cls=cls, collar=1, palette=[(58, 34, 92), (156, 108, 222)])


# ---------------------------------------------------------------------------------
# 02  CELLULAR MOD - staggered stacked cells, some recessed as insert pockets
# ---------------------------------------------------------------------------------
def cellular(c):
    rng = np.random.default_rng(21)
    nr, nc = 10, 8
    pitch, cw = c.hz / nr, c.L / nc
    zz = np.clip(c.Z2 - c.z0, 0, c.hz - 1e-6)
    r = np.floor(zz / pitch).astype(int)
    v = zz - r * pitch
    dze = np.minimum(v, pitch - v) - 0.7
    stag = (r % 2) * cw / 2
    u = np.mod(c.S2 - stag, cw)
    dse = np.minimum(u, cw - u) - 0.7
    ci = np.floor((c.S2 - stag) / cw).astype(int) % nc
    d = np.minimum(dze, dse)
    lv = rng.choice([0.60, 0.70, 0.80], size=(nr, nc), p=[.3, .4, .3])[r, ci]
    ins = (rng.random((nr, nc)) < 0.22)[r, ci]
    t = np.where(d < 0, 0.0, 0.05 + (lv - 0.05) * sm(0.0, 1.0, d))
    pocket = sm(1.6, 2.2, d) * ins
    t = t - (t - 0.28) * pocket
    rgb = lerp((136, 136, 132), (168, 168, 162), (lv - .6) * 5)
    rgb = np.where((d < 0)[..., None], np.array([70, 70, 72.]), rgb)
    rgb = lerp(rgb, (200, 30, 34), pocket > 0.5)
    cls = np.where(pocket > 0.5, 2, np.where(d < 0, 0, 1)).astype(np.uint8)
    return dict(t=t, rgb=rgb, cls=cls, collar=1, palette=[(70, 70, 72), (150, 150, 146), (200, 30, 34)])


# ---------------------------------------------------------------------------------
# 03  TESSEL-BLOCK - faceted triangular pyramids in staggered rows
# ---------------------------------------------------------------------------------
def tessel(c):
    nx, nr = 12, 11
    ell, hr = c.L / nx, c.hz / nr
    zz = np.clip(c.Z2 - c.z0, 0, c.hz - 1e-6)
    q = zz / hr
    r = np.floor(q).astype(int)
    fq = q - r
    p = c.S2 / ell - 0.5 * r
    i = np.floor(p)
    fx = p - i
    up = fq + np.abs(2 * fx - 1) <= 1
    bC, bA, bB = fq, 1 - fx - fq / 2, fx - fq / 2
    ic = np.where(fx < 0.5, 0, 1)
    dx = np.where(fx < 0.5, fx, fx - 1)
    dC, dB, dA = 1 - fq, fq / 2 + dx, fq / 2 - dx
    bmin = np.where(up, np.minimum(np.minimum(bA, bB), bC), np.minimum(np.minimum(dA, dB), dC))
    g = np.clip(3 * bmin, 0, 1)
    lvl = np.where(up, 1.0, 0.80)
    t = 0.05 + (lvl - 0.05) * np.clip(g / 0.88, 0, 1)
    ident = (r + i.astype(int) + ic * (~up) + (~up)) % 2
    rim = (r == 0) | (r == nr - 1)
    base = np.where(ident[..., None] == 0, np.array([232, 116, 42.]), np.array([56, 122, 196.]))
    base = np.where(rim[..., None], np.array([132, 132, 130.]), base)
    rgb = base * (0.45 + 0.55 * np.clip(g / 0.9, 0, 1))[..., None]
    cls = np.where(rim, 0, np.where(ident == 0, 1, 2)).astype(np.uint8)
    return dict(t=t, rgb=rgb, cls=cls, collar=0, palette=[(132, 132, 130), (232, 116, 42), (56, 122, 196)])


# ---------------------------------------------------------------------------------
# 04  LOGIC-GRIP - interlocking jigsaw pieces separated by fine grooves
# ---------------------------------------------------------------------------------
def _knob(ell):
    """Mushroom knob in edge-local coords (u along the edge, v out of it), sized in mm so the
    neck survives the groove: neck 2.9 wide, head r 2.1, tip 5.1 mm out."""
    mid = 0.5 * ell
    neck = box(mid - 1.45, -0.05, mid + 1.45, 2.4)
    head = Point(mid, 3.0).buffer(2.1, 40)
    return unary_union([neck, head]).buffer(0.5, 24).buffer(-0.5, 24)


def _place(k, origin, u, v):
    xs, ys = k.exterior.xy
    xs, ys = np.array(xs), np.array(ys)
    X = origin[0] + xs * u[0] + ys * v[0]
    Y = origin[1] + xs * u[1] + ys * v[1]
    return Polygon(np.c_[X, Y])


def logic(c):
    rng = np.random.default_rng(11)
    nx, ny = 8, 7
    cw, ch = c.L / nx, c.hz / ny
    Vs = rng.choice([-1, 1], size=(ny, nx))          # vertical edge k (at S=k*cw), row r
    Hs = rng.choice([-1, 1], size=(ny + 1, nx))      # horizontal edge r (z=z0+r*ch), col k
    kV, kH = _knob(ch), _knob(cw)
    pieces = {}
    for r in range(ny):
        for k in range(nx):
            s0, s1 = k * cw, (k + 1) * cw
            z0, z1 = c.z0 + r * ch, c.z0 + (r + 1) * ch
            P = box(s0, z0, s1, z1)
            # left edge (index k), right edge (k+1)
            for (edge_k, sgn_side, s_e) in ((k, "L", s0), ((k + 1) % nx, "R", s1)):
                sg = Vs[r, edge_k]
                if sgn_side == "L":
                    if sg == +1:     # knob emerges from left neighbour into this piece
                        P = P.difference(_place(kV, (s_e, z0), (0, 1), (1, 0)))
                    else:            # knob emerges from this piece toward -S
                        P = P.union(_place(kV, (s_e, z0), (0, 1), (-1, 0)))
                else:
                    if sg == +1:     # knob emerges from this piece toward +S
                        P = P.union(_place(kV, (s_e, z0), (0, 1), (1, 0)))
                    else:            # knob emerges from right neighbour into this piece
                        P = P.difference(_place(kV, (s_e, z0), (0, 1), (-1, 0)))
            for (edge_r, side, z_e) in ((r, "B", z0), (r + 1, "T", z1)):
                if edge_r in (0, ny):
                    continue
                sg = Hs[edge_r, k]
                if side == "B":
                    if sg == +1:
                        P = P.difference(_place(kH, (s0, z_e), (1, 0), (0, 1)))
                    else:
                        P = P.union(_place(kH, (s0, z_e), (1, 0), (0, -1)))
                else:
                    if sg == +1:
                        P = P.union(_place(kH, (s0, z_e), (1, 0), (0, 1)))
                    else:
                        P = P.difference(_place(kH, (s0, z_e), (1, 0), (0, -1)))
            pieces[(r, k)] = P
    cv = Canvas(c, 0.1)
    lines, ids = cv.image(), Image.new("L", (cv.W, cv.H), 0)
    dl, di = ImageDraw.Draw(lines), ImageDraw.Draw(ids)
    for (r, k), P in pieces.items():
        for g in (P.geoms if hasattr(P, "geoms") else [P]):
            x, y = g.exterior.xy
            cv.line(dl, x, y, width=1)
            cv.polygon(di, x, y, fill=1 + ((r + k) % 2))
    d = cv.sample(cv.edt(lines))
    ident = cv.sample(np.asarray(ids), order=0)
    gw = 0.42
    t = np.where(d < gw, 0.0, 0.85 * sm(gw, gw + 0.5, d))
    t = t + 0.15 * sm(0.9, 3.6, d)
    t = 0.70 * np.where(ident == 0, 0.0, t)
    rgb = np.where((ident == 1)[..., None], np.array([42, 60, 138.]), np.array([158, 164, 170.]))
    rgb = lerp(np.array([50, 50, 54.]), rgb, sm(0.0, 0.5, t) * 0 + np.clip(t * 4, 0, 1))
    rgb = rgb * (0.75 + 0.25 * t)[..., None]
    cls = np.where(t < 0.25, 0, np.where(ident == 1, 1, 2)).astype(np.uint8)
    return dict(t=t, rgb=rgb, cls=cls, collar=2, palette=[(50, 50, 54), (42, 60, 138), (158, 164, 170)], sigma=0.18)


# ---------------------------------------------------------------------------------
# 05  NEURO-TREAD - raised neural network over a dimpled base
# ---------------------------------------------------------------------------------
def _lattice_dist(S, Z, sp):
    rh = sp * 0.8660254
    q = Z / rh
    j0 = np.floor(q)
    best = np.full(S.shape, 1e9)
    for j in (j0, j0 + 1):
        x0 = (j % 2) * sp / 2
        m = np.round((S - x0) / sp)
        best = np.minimum(best, np.hypot(S - (x0 + m * sp), Z - j * rh))
    return best


def topo(c):
    S, Z, L = c.S2, c.Z2, c.L
    hills = [(0.14, 46, 13, 15, 0.85), (0.52, 78, 17, 19, 1.0), (0.84, 42, 11, 13, 0.75), (0.33, 98, 10, 11, 0.55)]
    H = 0.030 * Z
    for fs, zc, a, b, amp in hills:
        H = H + amp * 0.9 * np.exp(-((pdiff(S, fs * L, L) / a) ** 2 + ((Z - zc) / b) ** 2))
    H = H + 0.05 * np.sin(2 * np.pi * (3 * S / L) + 0.04 * Z + 0.6)
    dH = 0.20
    ph = 2 * np.pi * H / dH
    cr = 0.5 + 0.5 * np.cos(ph)
    t = 0.20 + 0.64 * cr ** 2.3
    grain = 0.5 + 0.5 * np.sin(2 * np.pi * (S / L * 47) + 3.0 * np.sin(2 * np.pi * Z / 37))
    rgb = lerp((214, 172, 128), (120, 72, 40), sm(0.25, 0.80, t))
    rgb = rgb * (0.94 + 0.06 * grain)[..., None]
    cls = np.digitize(t, [0.40, 0.65]).astype(np.uint8)
    return dict(t=t, rgb=rgb, cls=cls, collar=1, palette=[(214, 172, 128), (168, 116, 78), (120, 72, 40)])


# ---------------------------------------------------------------------------------
# 09  ERGO-CONTOUR - smooth anatomical swell, finger flutes and thumb rest
# ---------------------------------------------------------------------------------
def ergo(c):
    S, Z, L = c.S2, c.Z2, c.L
    Sp = 0.0                                             # palm face (back)
    Sf = 0.50 * L                                        # finger face (toward the default camera)
    base = 0.36 + 0.13 * np.cos(2 * np.pi * (Z - c.z0) / c.hz)          # hour-glass swell
    t = base + 0.42 * gauss(pdiff(S, Sp, L), 0.16 * L) * gauss(Z - 62, 22)   # palm pad (reaches the full envelope)
    flutes = sum(gauss(Z - zk, 3.9) for zk in (44, 58, 72, 86))               # four finger flutes
    t = t - 0.34 * gauss(pdiff(S, Sf, L), 0.15 * L) * flutes
    t = t - 0.28 * gauss(pdiff(S, (Sf + 0.20 * L) % L, L), 6.0) * gauss(Z - 97, 8.0)   # thumb dish
    t = np.clip(t, 0.04, 1.0)
    rgb = np.broadcast_to(np.array([66., 66., 72.]), t.shape + (3,)).copy()
    cls = np.zeros(t.shape, np.uint8)
    return dict(t=t, rgb=rgb, cls=cls, collar=0, palette=[(66, 66, 72)])


# ---------------------------------------------------------------------------------
# 10  HEXA-MOD - modular hex pads with level-coded heights
# ---------------------------------------------------------------------------------
def hexa(c):
    rng = np.random.default_rng(17)
    nx = 12
    W = c.L / nx
    R = W / np.sqrt(3)
    rowp = 1.5 * R
    nrows = int(np.round(c.hz / rowp))
    S, zz = c.S2, np.clip(c.Z2 - c.z0, 0, c.hz)
    # nearest pointy-top hex centre (cube rounding)
    qf = (np.sqrt(3) / 3 * S - zz / 3) / R
    rf = (2 / 3 * zz) / R
    xf, zf = qf, rf
    yf = -xf - zf
    rx, ry, rz = np.round(xf), np.round(yf), np.round(zf)
    dxs, dys, dzs = np.abs(rx - xf), np.abs(ry - yf), np.abs(rz - zf)
    fix_x = (dxs > dys) & (dxs > dzs)
    fix_y = ~fix_x & (dys > dzs)
    rx = np.where(fix_x, -ry - rz, rx)
    rz = np.where(~fix_x & ~fix_y, -rx - ry, rz)
    cx = R * np.sqrt(3) * (rx + rz / 2)
    cz = R * 1.5 * rz
    dx, dz = S - cx, zz - cz
    dx = (dx + c.L / 2) % c.L - c.L / 2
    a = W / 2
    nrm = np.maximum.reduce([np.abs(dx), np.abs(0.5 * dx + 0.8660254 * dz), np.abs(-0.5 * dx + 0.8660254 * dz)])
    dedge = a - nrm
    col = (np.round(cx / W - 0.5 * (rz % 2)).astype(int)) % nx
    row = rz.astype(int)
    h = rng.random((nrows + 6, nx))
    hv = h[np.clip(row + 1, 0, nrows + 5), col]
    zc = cz / c.hz
    env = 0.5 + 0.5 * np.sin(2 * np.pi * (1.2 * zc) + 1.4 * np.sin(2 * np.pi * col / nx * 2))
    val = 0.5 * env + 0.5 * hv
    level = np.digitize(val, [0.34, 0.58, 0.80])
    lv = np.array([0.50, 0.68, 0.84, 1.0])[level]
    gap = 0.85
    t = np.where(dedge < gap, 0.0, lv * sm(gap, gap + 0.8, dedge))
    palette = np.array([[70, 74, 78.], [116, 120, 126.], [176, 180, 186.], [214, 58, 40.]])
    rgb = palette[level] * (0.8 + 0.2 * sm(gap, gap + .9, dedge))[..., None]
    rgb = np.where((dedge < gap)[..., None], np.array([28, 28, 30.]), rgb)
    cls = np.where(dedge < gap, 0, level + 1).astype(np.uint8)
    return dict(t=t, rgb=rgb, cls=cls, collar=2, palette=[(28, 28, 30), (70, 74, 78), (116, 120, 126), (176, 180, 186), (214, 58, 40)])


DESIGNS = [
    ("01_vortex_grip", "VORTEX GRIP", vortex),
    ("02_cellular_mod", "CELLULAR MOD", cellular),
    ("03_tessel_block", "TESSEL-BLOCK", tessel),
    ("04_logic_grip", "LOGIC-GRIP", logic),
    ("05_topo_flow", "TOPO-FLOW", topo),
    ("06_ergo_contour", "ERGO-CONTOUR", ergo),
    ("07_hexa_mod", "HEXA-MOD", hexa),
]
