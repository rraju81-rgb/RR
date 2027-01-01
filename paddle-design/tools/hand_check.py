#!/usr/bin/env python3
"""Hand check of the sandwich lay-up: beam + plate formulas, calibrated against the REV C FEA.

    python tools/hand_check.py

The full CalculiX model meshes the face sheets with solid tetrahedra, which a 0.3 mm skin cannot be
meshed with, so the thin-skin lay-up is checked by hand instead:
  1. beam:     the paddle as a cantilever from the grip clamp (y = 112) to the ball (LC1 y = 265, LC2 y = 345),
               500 N, flexural rigidity of skins + core section by section -> skin stress, core stress, deflection;
  2. skin:     the skin between two bond lands under the ball's contact pressure, as a clamped strip with
               immovable edges, solved with membrane stretching (large deflection) -> local skin stress;
  3. dimpling: compression buckling of the skin between lands, k = 4 (simply supported long plate).
Cases: REV C (4 / 8 / 4, printed PA-CF core), REV D (0.3 / 10 / 0.3, PA-CF core), REV E (the same
lay-up with the rib support moulded in carbon fibre), REV F (REV E with 8 waves: pitch 18 -> 23.5), REV G
(8 waves at pitch 22 inside a 10 mm frame), REV K (a square-wave rib: flat lands joined by webs square to
the faces, pitch 21.2; with the REV M chamfers it is the blade of REV K-N), REV P (the same rib support with
3 mm carbon face sheets: 3 / 10 / 3, 16 mm overall) and REV Q (the REV P lay-up with a 5 mm frame and 2 ribs each side
of a wide middle rib: 14.8 mm ribs and grooves from the frame inward, middle 42 / 32 mm; the current blade).  The
REV Q core is integrated section by section (the layout is not periodic); the widest open flute, the one under the
middle rib, sets the skin span between lands.
The lay-up cases all run on the outline with carbon down to the butt (as REV C-M were built), so they compare
like for like.  From REV N the carbon is only the 26 cm blade: the whole handle is printed and its two prongs grip
the blade's throat, bonded and bolted (printed_handle, run on the current lay-up; the slot between the prongs
follows the blade thickness).  The hand is two reactions at the ends of the grip band (fea.GRIP_Y), so inside it
the moment falls linearly from the clamp moment to zero at the heel; above it the printed section carries all of
it, then the prongs, which hand it to the blade over the overlap.
The same method run on the REV C lay-up (4 / 8 / 4) is compared with its FEA to give calibration factors
for the skin stress (FEA / beam = 1.4: the throat fillet and plate effects) and the deflection (1.7: shear
and the flexible handle).  The core is quoted as the plain beam bending stress: its REV C FEA peak was a
local one at the flute run-outs, so it calibrates nothing; local core peaks come on top.
Writes analysis/hand_check.json.
"""
import json
import math
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from paddle import fea, grip, wave  # noqa: E402
from paddle.geometry import CONSTRUCTION, DESIGNS, HANDLE, build  # noqa: E402

EF, NUF = fea.CF["E1"], fea.CF["nu12"]
A = fea.ALLOW
# core materials: modulus [MPa] and bending allowable [MPa].  Moulded chopped carbon/epoxy is taken
# conservatively for a hand-laid part with some voids (pressed SMC-grade parts reach 35-40 GPa, 250 MPa).
CORES = {"PA-CF print": dict(E=fea.CORE["E"], allow=A["core_vm"]), "moulded carbon": dict(E=25000.0, allow=120.0)}
CORE = dict(CORES["PA-CF print"])
WAVE = ("face_t", "core_t", "rib_amp", "runout_len", "rib_pitch", "rib_phase", "frame_w", "rib_profile", "rib_draft",
        "rib_layout", "n_side_ribs")
LAYUP = {k: getattr(CONSTRUCTION, k) for k in WAVE}                     # as built (REV Q: 3 / 10 / 3, 2 + 1 + 2 ribs)
LAYUP_P = dict(LAYUP, rib_layout="periodic", rib_pitch=21.2, rib_phase=0.5, frame_w=10.0)   # REV P: 8 square waves
LAYUP_K = dict(LAYUP_P, face_t=0.3)                                       # REV K-N: 0.3 / 10 / 0.3
SINE = dict(rib_profile="sine")
REV_C = dict(LAYUP, face_t=4.0, core_t=8.0, rib_amp=4.0, runout_len=8.0, rib_pitch=18.0, rib_phase=0.0,
             frame_w=6.0, **SINE)                                         # analysed by FEA
LAYUP_E = dict(LAYUP_K, rib_pitch=18.0, rib_phase=0.0, frame_w=6.0, **SINE)  # REV D and E: 11 waves
LAYUP_F = dict(LAYUP_K, rib_pitch=23.5, rib_phase=0.5, frame_w=6.0, **SINE)  # REV F: 8 waves, 6 mm frame
LAYUP_G = dict(LAYUP_K, rib_pitch=22.0, rib_phase=0.5, frame_w=10.0, **SINE)  # REV G-J: 8 waves, 10 mm frame
CASES = (("REV_C", REV_C, "PA-CF print"), ("REV_D", LAYUP_E, "PA-CF print"), ("REV_E", LAYUP_E, "moulded carbon"),
         ("REV_F", LAYUP_F, "moulded carbon"), ("REV_G", LAYUP_G, "moulded carbon"), ("REV_K", LAYUP_K, "moulded carbon"),
         ("REV_P", LAYUP_P, "moulded carbon"), ("REV_Q", LAYUP, "moulded carbon"))
FEA_C = dict(LC1=dict(deflection=2.25), LC2=dict(deflection=3.85, cf=141.0, core=17.5))   # elongated, REV C report


def lay_up(**kw):
    """Temporarily switch the shared construction (frozen dataclass) to another lay-up."""
    for k, v in kw.items():
        object.__setattr__(CONSTRUCTION, k, v)


def wave_I_per_width() -> float:
    """Second moment of the wave walls about the mid-plane per mm of width (mm^4 / mm)."""
    lam = CONSTRUCTION.rib_pitch
    poly = wave.wall_polygon(-lam / 2, lam / 2, 800)
    from shapely.geometry import Polygon
    g = Polygon(poly).buffer(0)
    xs = np.linspace(-lam / 2, lam / 2, 1601)
    zs = np.linspace(-CONSTRUCTION.core_t / 2, CONSTRUCTION.core_t / 2, 401)
    X, Z = np.meshgrid(xs, zs)
    from shapely import contains_xy
    inside = contains_xy(g, X, Z)
    dA = (xs[1] - xs[0]) * (zs[1] - zs[0])
    return float((Z ** 2 * inside).sum() * dA / lam)


def core_inertia(o):
    """i_core(y): second moment (mm^4) of the core about the mid-plane at height y.  Solid up to solid_to, then the
    closed frame both sides and the rib between.  Periodic layouts: the wave's I per mm of width; frame_in (REV Q):
    the rib integrated across the width, column by column, from the centre line to the frame's inner edge."""
    C = CONSTRUCTION
    h = C.core_t / 2
    i_solid = (2 * h) ** 3 / 12                            # per mm of width
    if wave.frame_in():
        from shapely import contains_xy
        from shapely.geometry import Polygon
        a_in = wave.inner_half(o.spec)
        g = Polygon(wave.wall_polygon(0.0, a_in, a_in=a_in)).buffer(0)
        xs = np.linspace(0.0, a_in, int(a_in / 0.05) + 1)
        zs = np.linspace(-h, h, 401)
        X, Z = np.meshgrid(xs, zs)
        col = (Z ** 2 * contains_xy(g, X, Z)).sum(axis=0) * (zs[1] - zs[0])     # I per mm of width at x
        F = np.concatenate([[0.0], np.cumsum((col[1:] + col[:-1]) / 2 * np.diff(xs))])

        def i_core(y: float) -> float:
            w = 2 * o.half_width_at(y)
            if y <= C.solid_to:
                return w * i_solid
            xi = max(w / 2 - C.frame_w, 0.0)
            return 2 * min(C.frame_w, w / 2) * i_solid + 2 * float(np.interp(xi, xs, F))
        return i_core
    i_wave = wave_I_per_width()

    def i_core(y: float) -> float:
        w = 2 * o.half_width_at(y)
        if y <= C.solid_to:
            return w * i_solid
        return 2 * C.frame_w * i_solid + max(w - 2 * C.frame_w, 0.0) * i_wave   # frame both sides + wave walls
    return i_core


def section(o, y: float, i_core) -> tuple[float, float, float]:
    """Width, EI (N mm^2) and the outer-skin lever arm at height y (i_core from core_inertia)."""
    C = CONSTRUCTION
    w = 2 * o.half_width_at(y)
    h, t = C.core_t / 2, C.face_t
    i_skin = w * 2 * ((h + t) ** 3 - h ** 3) / 3
    return w, EF * i_skin + CORE["E"] * i_core(y), h + t


def beam(o, y_load: float, P: float = 500.0, y0: float | None = None) -> dict:
    """The carbon as a cantilever from y0 (default: the top of the hand) to the ball."""
    C = CONSTRUCTION
    y0 = fea.GRIP_Y[1] if y0 is None else y0
    i_core = core_inertia(o)
    ys = np.linspace(y0, y_load, 1200)
    secs = [section(o, y, i_core) for y in ys]
    M = P * (y_load - ys)
    EI = np.array([s[1] for s in secs])
    z_out = np.array([s[2] for s in secs])
    sig_f = M * EF * z_out / EI                  # skin outer fibre
    sig_c = M * CORE["E"] * (C.core_t / 2) / EI   # core extreme fibre
    ok = ys >= y0 + 8.0                          # the FEA does not assess the first 8 mm above the clamp
    k = int(np.argmax(np.where(ok, sig_f, 0)))
    y_tip = o.spec.length
    defl = float(np.trapezoid(M / EI * (y_tip - ys), ys))
    blade = ys >= C.solid_to + C.runout_len       # skin over the wave rib (supported only on the lands)
    kb = int(np.argmax(np.where(blade, sig_f, 0))) if blade.any() else None
    return dict(skin_max=float(sig_f[k]), skin_at_y=float(ys[k]), core_max=float(np.max(np.where(ok, sig_c, 0))),
                tip_deflection=defl, skin_blade_max=float(sig_f[kb]) if kb is not None else 0.0,
                skin_blade_at_y=float(ys[kb]) if kb is not None else None)


def skin_strip(p: float, b: float, t: float, n: int = 201) -> dict:
    """Clamped strip, immovable edges, uniform pressure p: D w'''' - N w'' = p with N from the stretch."""
    D = EF * t ** 3 / (12 * (1 - NUF ** 2))
    x = np.linspace(0, b, n)
    hx = x[1] - x[0]
    N = 0.0
    for _ in range(200):
        # finite differences with ghost-free clamped ends (w = w' = 0) on the interior unknowns
        m = n - 2
        K = np.zeros((m, m))
        for i in range(m):
            for j, c in ((i - 2, 1), (i - 1, -4), (i, 6), (i + 1, -4), (i + 2, 1)):
                if 0 <= j < m:
                    K[i, j] += D * c / hx ** 4
            for j, c in ((i - 1, -1), (i, 2), (i + 1, -1)):
                if 0 <= j < m:
                    K[i, j] += N * c / hx ** 2
        K[0, 0] += D / hx ** 4                    # clamped: mirror node w(-1) = w(1)
        K[-1, -1] += D / hx ** 4
        w = np.zeros(n)
        w[1:-1] = np.linalg.solve(K, np.full(m, p))
        slope = np.gradient(w, hx)
        N_new = EF * t / (1 - NUF ** 2) / (2 * b) * np.trapezoid(slope ** 2, x)
        if abs(N_new - N) < 1e-6 * max(N_new, 1.0):
            N = N_new
            break
        N = 0.5 * N + 0.5 * N_new
    curv = np.gradient(slope, hx)
    sig = N / t + 6 * D * np.abs(curv) / t ** 2
    lin = p * b ** 2 / (2 * t ** 2)
    return dict(stress=float(sig.max()), membrane=float(N / t), deflection=float(w.max()), linear_stress=float(lin))


def second_moment(poly) -> tuple[float, float]:
    """(I about the centroidal x axis, area) of a shapely (Multi)Polygon in the paddle (x, z) plane: bending in z."""
    A = Az = Az2 = 0.0
    for g in getattr(poly, "geoms", [poly]):
        for ring, sign in [(g.exterior, 1.0)] + [(r, -1.0) for r in g.interiors]:
            x, z = np.array(ring.coords).T
            cr = x[:-1] * z[1:] - x[1:] * z[:-1]
            a = cr.sum() / 2
            k = sign * np.sign(a)
            A += k * a                                       # = sign * |a|
            Az += k * ((z[:-1] + z[1:]) * cr).sum() / 6
            Az2 += k * ((z[:-1] ** 2 + z[:-1] * z[1:] + z[1:] ** 2) * cr).sum() / 12
    zc = Az / A
    return Az2 - A * zc ** 2, A


def printed_section(mesh, y: float, walls: float | None = None) -> dict:
    """Section of the printed handle at height y (the blade, where it is in the slot, is not part of it): solid, or
    only the outer `walls` band where the handle is printed with infill (the infill is ignored)."""
    from shapely.geometry import Polygon
    sec = grip.cross_section(mesh, y)
    if walls:
        outer = Polygon(max(getattr(sec, "geoms", [sec]), key=lambda g: g.area).exterior)
        sec = outer.difference(outer.buffer(-walls))
    I, A = second_moment(sec)
    zmax = max(abs(sec.bounds[1]), abs(sec.bounds[3]))
    return dict(I=I, area=A, zmax=zmax, Z=I / zmax)


def printed_handle(o, cal: dict) -> dict:
    """Checks of the printed handle (REV N on), its socket over the blade's throat and the carbon round it.

    The hand is two reactions at the ends of the grip band, so inside it the moment falls linearly from the clamp
    moment to zero at the heel.  Above the hand the whole moment passes through the printed section, then through
    the two prongs; within 10 mm of the blade's end they carry all of it (the blade picks its share up over that
    length), beyond it prongs and blade share it in proportion to EI.  The bond transfers the moment from the
    prongs into the blade over the overlap (average shear); the bolts clamp the bond and hold the handle on if it
    lets go (their bearing in the prongs alone)."""
    C, sp, H = CONSTRUCTION, o.spec, HANDLE
    mesh = grip.handle_mesh(grip.DEFAULT)
    y_heel, y_top = fea.GRIP_Y
    y_end, y_tip = sp.handle_length, H.top                     # the blade's end, the prong tips
    i_core = core_inertia(o)
    h, t = C.core_t / 2, C.face_t
    zone = y_end + 10.0                                        # the prongs carry the whole moment up to here
    secs = dict(walls_below_solid=(H.solid_from - 1.0, printed_section(mesh, H.solid_from - 1.0, H.walls)),
                top_of_hand=(y_top, printed_section(mesh, y_top)),
                collar=(y_end - 1.0, printed_section(mesh, y_end - 1.0)))
    zs = [(y, printed_section(mesh, y)) for y in np.arange(y_end + 0.5, zone + 0.01, 0.5)]
    secs["prongs_first_10mm"] = min(zs, key=lambda q: q[1]["Z"])
    bolts = {yb: printed_section(mesh, yb) for yb in H.bolt_y}
    # the bond: the faces of the slot (both faces of the blade inside the socket)
    yy = np.arange(y_end + 0.25, y_tip, 0.5)
    sil = grip.silhouettes(mesh)["face"]
    width = np.interp(yy, sil[: len(sil) // 2, 1], 2 * sil[: len(sil) // 2, 0])
    blade_w = np.array([2 * o.half_width_at(y) for y in yy])
    a_face = float(np.sum(np.minimum(width, blade_w)) * 0.5) - len(H.bolt_y) * math.pi * H.bolt_hole ** 2 / 4
    # the bolts on their own: bearing of the shank in each prong (less the counterbore / nut pocket)
    z_out = mesh.metadata["z_out"]
    prong_t = z_out - H.slot(sp)[0] / 2
    t_bear = prong_t - max(H.cbore_depth, H.nut_depth)
    arm = H.slot(sp)[0] / 2 + prong_t / 2 + H.slot(sp)[0] / 2 + prong_t / 2     # prong centroid to prong centroid
    n_bolt = len(H.bolt_y)
    M_bolts = n_bolt * H.allow_bearing * 4.0 * t_bear * arm
    res = dict(blade_thickness=sp.thickness, prong_slot=round(H.slot(sp)[0], 2), material=H.material, walls_mm=H.walls, infill_below=H.infill, solid_from=H.solid_from, E=H.E,
               allow_across_layers=H.allow_layers, allow_bearing=H.allow_bearing, bond_allow=H.bond_allow,
               grip_band=[y_heel, y_top], blade_from=y_end, prong_tips=y_tip, transfer_zone_to=zone,
               sections={k: dict(y=round(y, 1), **{q: round(v, 1) for q, v in d.items()}) for k, (y, d) in secs.items()},
               bolt_sections={str(yb): {q: round(v, 1) for q, v in d.items()} for yb, d in bolts.items()},
               bond_area_cm2=round(2 * a_face / 100, 1), prong_thickness=round(prong_t, 2),
               bolts_alone=dict(bearing_length=round(t_bear, 2), arm=round(arm, 2), M_Nm=round(M_bolts / 1000, 1)),
               print_mass_g=round(grip.print_mass(mesh)["mass_g"], 1), loads={})

    def moment(lc, y):
        if y >= y_top:
            return lc.force * (lc.y - y)
        return lc.force * (lc.y - y_top) * max(y - y_heel, 0.0) / (y_top - y_heel)

    for lc in fea.LOADS:
        r = dict(M_top_Nm=round(moment(lc, y_top) / 1000, 1), heel_force_N=round(moment(lc, y_top) / (y_top - y_heel)))
        for k, (y, d) in secs.items():
            sig = moment(lc, y) / d["Z"]
            r[k] = dict(y=round(y, 1), M_Nm=round(moment(lc, y) / 1000, 1), stress=round(sig, 1),
                        rf=round(H.allow_layers / sig, 2))
        r["at_bolts"] = []
        for yb, d in bolts.items():
            ei_p, ei_b = H.E * d["I"], section(o, yb, i_core)[1]
            share = ei_p / (ei_p + ei_b)
            Mb = moment(lc, yb)
            sig = share * Mb / d["Z"]
            w = 2 * o.half_width_at(yb)                          # the carbon round the bolt hole: net section, Kt 3
            skin = EF * (1 - share) * Mb * (h + t) / ei_b * w / (w - H.bolt_hole) * 3.0
            r["at_bolts"].append(dict(y=yb, prong_share=round(share, 2), stress=round(sig, 1),
                                      rf=round(H.allow_layers / sig, 2), carbon_skin_at_hole=round(skin),
                                      rf_carbon=round(A["cf_t"] / skin, 2)))
        tau = moment(lc, y_end) / (a_face * sp.thickness)
        r["bond"] = dict(tau_avg=round(tau, 2), rf=round(H.bond_allow / tau, 2))
        r["bolts_alone_rf"] = round(M_bolts / moment(lc, y_end), 2)
        Ms = moment(lc, y_tip)                                   # bare carbon where it leaves the socket
        EI = section(o, y_tip, i_core)[1]
        skin = EF * Ms * (h + t) / EI * cal["skin"]
        core = CORE["E"] * Ms * h / EI
        r["carbon_at_prong_tips"] = dict(y=y_tip, M_Nm=round(Ms / 1000, 1), skin=round(skin), rf_skin=round(A["cf_c"] / skin, 2),
                                         core=round(core, 1), rf_core=round(CORE["allow"] / core, 2))
        r["blade_beyond_socket"] = beam(o, lc.y, y0=y_tip)
        res["loads"][lc.key] = r
    # what the handle's weakest section gives in other materials / print orientations (LC2)
    lc2 = next(lc for lc in fea.LOADS if lc.key == "LC2")
    worst = min(res["loads"]["LC2"][k]["rf"] for k in secs)
    res["materials_LC2"] = [dict(case=c, allow=a, rf_500N=round(worst * a / H.allow_layers, 2),
                                 rf_340N=round(worst * a / H.allow_layers * 500 / 340, 2))
                            for c, a in (("PETG, butt down (as specified)", 25.0), ("PLA, butt down", 25.0),
                                         ("PA-CF, butt down", 35.0), ("PETG, printed on its side", 45.0))]
    res["solid_print_needed"] = dict(
        walls_only_top_of_hand_rf=round(H.allow_layers / (moment(lc2, y_top) / printed_section(mesh, y_top, H.walls)["Z"]), 2))
    return res


def main() -> None:
    out = {}
    # plan outlines do not depend on the lay-up.  REV C-M had carbon down to the butt, so their checks (and the
    # FEA calibration) run on that outline; REV N's carbon starts at the split line (printed_handle below)
    outlines = {sp.key: build(replace(sp, body_from=5.0)) for sp in DESIGNS}
    p = 500.0 / (math.pi * 15.0 ** 2)             # ball contact pressure, 500 N on a 30 mm patch
    for tag, kw, core in CASES:
        lay_up(**kw)
        CORE.update(CORES[core])
        C = CONSTRUCTION
        if wave.frame_in():                       # the widest open flute: under the middle rib (bottom face)
            spans = {sp.key: {("top" if s > 0 else "bottom"): round(v, 2)
                              for s, v in wave.flute_spans(wave.inner_half(sp)).items()} for sp in DESIGNS}
            b = max(v for d in spans.values() for v in d.values())
        else:
            spans, b = None, C.rib_pitch - wave.land_width()
        res = dict(lay_up=f"{C.face_t:g} / {C.core_t:g} / {C.face_t:g}", profile=C.rib_profile, wave_pitch=C.rib_pitch,
                   layout="frame_in" if wave.frame_in() else "periodic", frame=C.frame_w, flute_spans=spans,
                   core=core, core_E=CORE["E"],
                   core_allow=CORE["allow"], span_between_lands=round(b, 2), designs={})
        for key, o in outlines.items():
            res["designs"][key] = {lc.key: beam(o, lc.y) for lc in fea.LOADS}
        sk = skin_strip(p, b, C.face_t)
        res["skin_between_lands"] = dict(pressure=round(p, 3), **{k: round(v, 3) for k, v in sk.items()})
        res["dimpling_stress"] = 4 * math.pi ** 2 * EF / (12 * (1 - NUF ** 2)) * (C.face_t / b) ** 2
        res["land_width"] = round(wave.land_width(), 2)
        out[tag] = res
    # calibration on REV C elongated (FEA results of the REV C report)
    bc = out["REV_C"]["designs"]["elongated"]
    cal = dict(skin=FEA_C["LC2"]["cf"] / bc["LC2"]["skin_max"],
               deflection=float(np.mean([FEA_C[k]["deflection"] / bc[k]["tip_deflection"] for k in ("LC1", "LC2")])))
    out["calibration_fea_over_beam"] = cal
    for tag, _, _ in CASES:
        for key, d in out[tag]["designs"].items():
            for lc, r in d.items():
                r["skin_expected"] = r["skin_max"] * cal["skin"]
                r["rf_core"] = out[tag]["core_allow"] / r["core_max"]   # bending only: no factor, see the docstring
                r["deflection_expected"] = r["tip_deflection"] * cal["deflection"]
                r["rf_skin"] = A["cf_c"] / r["skin_expected"]
                r["rf_dimpling"] = out[tag]["dimpling_stress"] / max(r["skin_blade_max"], 1e-9)
                for k2 in list(r):
                    if isinstance(r[k2], float):
                        r[k2] = round(r[k2], 3)
        out[tag]["dimpling_stress"] = round(out[tag]["dimpling_stress"], 1)
        sk = out[tag]["skin_between_lands"]
        sk["rf"] = round(A["cf_c"] / sk["stress"], 3)
    out["calibration_fea_over_beam"] = {k: round(v, 3) for k, v in cal.items()}
    out["allowables_MPa"] = dict(cf_tension=A["cf_t"], cf_compression=A["cf_c"],
                                 **{f"core_{k}": v["allow"] for k, v in CORES.items()})
    lay_up(**LAYUP)
    CORE.update(CORES["moulded carbon"])
    out["printed_handle"] = printed_handle(build(DESIGNS[0]), cal)
    (ROOT / "analysis" / "hand_check.json").write_text(json.dumps(out, indent=1))

    print("calibration FEA / beam (REV C elongated):", out["calibration_fea_over_beam"])
    for tag, _, _ in CASES:
        r = out[tag]
        print(f"\n{tag}  lay-up {r['lay_up']}, {r['profile']} pitch {r['wave_pitch']:g}, core {r['core']}  span between lands "
              f"{r['span_between_lands']} mm")
        for key, d in r["designs"].items():
            for lc, v in d.items():
                print(f"  {key:9s} {lc}: skin {v['skin_expected']:7.0f} MPa (beam {v['skin_max']:6.0f} at y {v['skin_at_y']:5.0f})"
                      f"  RF {v['rf_skin']:5.2f} | core {v['core_max']:5.1f} MPa RF {v['rf_core']:4.2f} | tip deflection "
                      f"{v['deflection_expected']:6.2f} mm | blade skin {v['skin_blade_max']:5.0f} MPa vs dimpling "
                      f"{r['dimpling_stress']:7.0f} (RF {v['rf_dimpling']:.2f})")
        s = r["skin_between_lands"]
        print(f"  skin between lands under the ball: {s['stress']:.0f} MPa (linear {s['linear_stress']:.0f}), "
              f"deflection {s['deflection']:.3f} mm, RF {s['rf']:.2f}")
    r = out["printed_handle"]
    print(f"\nPrinted handle on the {r['blade_thickness']:g} mm blade ({r['material']}, solid from y {r['solid_from']:g}, "
          f"{r['print_mass_g']:.0f} g), blade from y {r['blade_from']:g}, prongs to y {r['prong_tips']:g}, "
          f"{r['prong_thickness']:g} mm thick, bond {r['bond_area_cm2']} cm2")
    for lc, v in r["loads"].items():
        print(f"  {lc}: " + " | ".join(f"{k} {v[k]['stress']:.1f} MPa RF {v[k]['rf']:.2f}" for k in r["sections"]))
        for b in v["at_bolts"]:
            print(f"      bolt y {b['y']:g}: prongs carry {b['prong_share']:.0%}, {b['stress']:.1f} MPa RF {b['rf']:.2f}; "
                  f"carbon at the hole {b['carbon_skin_at_hole']} MPa RF {b['rf_carbon']:.2f}")
        c = v["carbon_at_prong_tips"]
        print(f"      bond {v['bond']['tau_avg']:.2f} MPa RF {v['bond']['rf']:.2f} | bolts alone RF {v['bolts_alone_rf']:.2f} | "
              f"carbon at the prong tips: skin {c['skin']} MPa RF {c['rf_skin']:.2f}, core {c['core']} MPa RF {c['rf_core']:.2f}"
              f" | blade beyond: skin {v['blade_beyond_socket']['skin_max'] * cal['skin']:.0f} MPa at y "
              f"{v['blade_beyond_socket']['skin_at_y']:.0f}")
    for m in r["materials_LC2"]:
        print(f"  {m['case']:32s} weakest section RF {m['rf_500N']:.2f} at 500 N, {m['rf_340N']:.2f} at 340 N")
    print(f"  walls only (no solid print) at the top of the hand: RF {r['solid_print_needed']['walls_only_top_of_hand_rf']:.2f}")


if __name__ == "__main__":
    main()
