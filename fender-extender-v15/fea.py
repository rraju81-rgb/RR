"""Static + modal FE check of v15 (print-in-place tubes), fully open (311 mm), the longest lever.

Model: the three plates in the FULL position joined into one solid by
  * the 4 lock screws (each modelled as a 7 mm plastic plug across the joint), and
  * case "contact": pads filling the 0.45 mm gap where the tubes bear on each other at both
    ends of each overlap, front and back (screws pulled tight) -> no play
  * case "seated": the anti-rattle bumps hold each inner plate against the bike-side wall:
    back-side pads at both ends of each overlap + the bumps (bonded, = their spring tongues)
  * case "springs": joints lifted off the back wall (above the bumps' preload): only the 4 screws
    and the bump spring tongues connect the plates
  * case "clamped": side screws + the 8 face-clamp screws (countersunk M4 from the bike side, a
    row at each end of each overlap) holding each inner plate seated on the back wall (back-side
    pads at both ends) + bumps. Valid while the screw tension stays below the clamp preload.
  The bumps themselves are left out (they slide on the opposite wall with only 5-16 N behind
  them); the tongues and slots stay in. Earlier runs ("seated", "springs") had them glued on.
Supports: both M6 bosses clamped (bore + 16 mm washer area front and back).
Plate + light: 0.30 kg spread over the lower 32 mm of plate C's face.
Material (printed ASA upright, 4 walls / 40 % infill, knocked down): E = 1600 MPa, nu = 0.35,
density 1.0 g/cm3; strength 40 MPa along layers, 25 MPa across layers.
Units: mm, N, tonne, MPa -> Hz.
"""
import sys, json, numpy as np, cadquery as cq, gmsh
from scipy.sparse.linalg import eigsh, spsolve, splu, LinearOperator
from skfem import MeshTet, Basis, ElementVector, ElementTetP2, BilinearForm, asm, condense
from skfem.models.elasticity import linear_elasticity, lame_parameters
from skfem.helpers import dot
import build as g
g.BUMP_SOLID = False   # bumps slide (spring force ~5-16 N): not a load path in the linear model

E, NU, RHO = 1600.0, 0.35, 1.0e-9   # printed upright: bending runs across the layers
PLATE_KG, G = 0.30, 9810.0
case = sys.argv[1] if len(sys.argv) > 1 else "contact"
H = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
SUP = sys.argv[3] if len(sys.argv) > 3 else "bolts"
TAG = f"{case}_{SUP}"

A, B, C = g.plate_a(), g.plate_b(), g.plate_c()
parts, _, L = g.assembly("full", A, B, C)
by = g.B_CLOSED_Y + g.B_TRAVEL
cy = by + g.C_IN_B + g.C_TRAVEL
solid = parts["A"].union(parts["B"]).union(parts["C"])
# screws as plugs across the joint
for n, s, y, xs in g.lock_screws("full"):
    solid = solid.union(g.xcyl(7.0, s * (xs + 0.1), s * (xs - g.SCREW_L), y, g.SCREW_Z))
pads = {"contact": g.contact_pads("full"), "seated": g.contact_pads("full", front=False)}.get(case, [])
if case == "clamped":
    pads = g.contact_pads("full", front=False)   # the clamps hold each inner plate seated on the back wall
    # face clamps (countersunk M4 from the bike side): screw + head as plastic plug, clamped area bridging the gap
    for nm, sc in g.face_screws("full"):
        solid = solid.union(sc)
        bb = sc.val().BoundingBox(); x, y = (bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2
        z0, z1 = (g.A_Z0 + g.T, g.B_Z0) if nm.startswith("A") else (g.B_Z0 + g.T, g.C_Z0)
        pads.append(g.zcyl(10.0, x, y, z0, z1))
if pads:
    for p in pads:
        solid = solid.union(p)
PADBOX = [p.val().BoundingBox() for p in pads]
nsol = len(solid.solids().vals())
assert nsol == 1, f"{nsol} separate solids"
cq.exporters.export(solid, f"out/_fea_{TAG}.step")

gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.importShapes(f"out/_fea_{TAG}.step"); gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", H); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.8)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
gmsh.model.mesh.generate(3)
_, coords, _ = gmsh.model.mesh.getNodes()
et, tags, nodes = gmsh.model.mesh.getElements(3)
tags_all = gmsh.model.mesh.getNodes()[0]
idx = {t: i for i, t in enumerate(tags_all)}
pts = coords.reshape(-1, 3)
tets = np.array([idx[t] for t in nodes[0]]).reshape(-1, 4)
gmsh.finalize()
used = np.unique(tets); remap = -np.ones(len(pts), int); remap[used] = np.arange(len(used))
mesh = MeshTet(pts[used].T, remap[tets].T)
print(f"[{TAG}] solids={nsol} nodes={mesh.p.shape[1]} tets={mesh.t.shape[1]}", flush=True)

e = ElementVector(ElementTetP2())
ib = Basis(mesh, e, intorder=4)
lam, mu = lame_parameters(E, NU)
K = asm(linear_elasticity(lam, mu), ib)
@BilinearForm
def mass(u, v, w): return RHO * dot(u, v)
M = asm(mass, ib)

X = ib.doflocs                                   # (3, ndof) positions of every dof
x, y, z = X
# clamp: bore + washer areas at the two M6 bosses
clamp = np.zeros(X.shape[1], bool)
for s in (-1, 1):
    r = np.hypot(x - s * g.MOUNT_X, y - g.MOUNT_Y)
    clamp |= (r < g.MOUNT_D / 2 + 0.3)
    clamp |= (r < g.BOSS_D / 2 - 1.0) & ((z < 0.3) | (z > g.D - 0.3))
D = np.where(clamp)[0]
# plate mass region: C face front, lower 32 mm
plate_nodes = np.where((z > g.C_Z1 - 0.3) & (y > cy + g.C_L - 32) & (y < cy + g.C_L))[0]
plate_nodes = plate_nodes[np.arange(len(plate_nodes)) % 1 == 0]
ndofs = K.shape[0]
madd = np.zeros(ndofs)
nn = len(plate_nodes) // 3
madd[plate_nodes] = (PLATE_KG / 1000.0) / nn     # tonne per node (each of 3 directions)
from scipy.sparse import diags
M2 = M + diags(madd)
total_mass_kg = (np.ones(ndofs) @ (M2 @ np.ones(ndofs))) / 3 * 1000
print(f"[{TAG}] modelled mass incl. plate {total_mass_kg:.3f} kg", flush=True)

# --- modal ---
I = ib.complement_dofs(D)
Kc, Mc = K[I][:, I].tocsc(), M2[I][:, I].tocsc()
lu = splu(Kc)
op = LinearOperator(Kc.shape, matvec=lu.solve, dtype=float)
w, V = eigsh(Kc, k=6, M=Mc, sigma=0, OPinv=op, which="LM")
order = np.argsort(w); w, V = w[order], V[:, order]
freqs = np.sqrt(w) / (2 * np.pi)
u1 = np.zeros(ndofs); u1[I] = V[:, 0]
um = np.sqrt(sum(u1[ib.nodal_dofs[k]] ** 2 for k in range(3)))
pn = mesh.p
amax = um.max()
mode1 = {"dominant_direction": "XYZ"[int(np.argmax([np.abs(u1[ib.nodal_dofs[k]]).max() for k in range(3)]))],
         "rel_amp_at_A_bottom": round(float(um[(pn[1] > g.A_L - 5) & (pn[1] < g.A_L)].max() / amax), 3),
         "rel_amp_at_B_bottom": round(float(um[(pn[1] > by + g.B_L - 5) & (pn[1] < by + g.B_L)].max() / amax), 3),
         "rel_amp_at_C_bottom": round(float(um[pn[1] > cy + g.C_L - 5].max() / amax), 3)}
print(f"[{TAG}] mode 1 shape {mode1}", flush=True)
print(f"[{TAG}] modes Hz: {np.round(freqs, 1)}", flush=True)

def von_mises(u):
    # stress at P2 nodes approx via projection to element quadrature
    from skfem.helpers import sym_grad, eye, trace, ddot
    ug = ib.interpolate(u)
    eps = sym_grad(ug)
    sig = 2 * mu * eps + lam * eye(trace(eps), 3)
    s = sig
    vm = np.sqrt(0.5 * ((s[0, 0] - s[1, 1]) ** 2 + (s[1, 1] - s[2, 2]) ** 2 + (s[2, 2] - s[0, 0]) ** 2)
                 + 3 * (s[0, 1] ** 2 + s[1, 2] ** 2 + s[2, 0] ** 2))
    return vm                                       # (nelem, nqp)

res = {"case": case, "mesh_nodes": int(mesh.p.shape[1]), "tets": int(mesh.t.shape[1]),
       "mass_kg_incl_plate": round(float(total_mass_kg), 3), "modes_hz": [round(float(f), 1) for f in freqs], "mode1": mode1, "support": SUP}
cent = mesh.p[:, mesh.t].mean(axis=1)
far = np.ones(mesh.t.shape[1], bool)
nearpad = np.zeros(mesh.t.shape[1], bool)
for bb in PADBOX:
    nearpad |= ((cent[0] > bb.xmin - 3) & (cent[0] < bb.xmax + 3) & (cent[1] > bb.ymin - 3) & (cent[1] < bb.ymax + 3)
                & (cent[2] > bb.zmin - 3) & (cent[2] < bb.zmax + 3))
for s in (-1, 1):
    far &= np.hypot(cent[0] - s * g.MOUNT_X, cent[1] - g.MOUNT_Y) > 12   # leave out the bolt clamp itself
for name, comp, gs in (("10g_up_down", 2, 10.0), ("5g_sideways", 0, 5.0), ("5g_fore_aft", 1, 5.0)):
    d = np.zeros(ndofs)
    d[ib.nodal_dofs[comp]] = 1.0
    d[ib.edge_dofs[comp]] = 1.0
    f = M2 @ d * gs * G
    u = np.zeros(ndofs); u[I] = lu.solve(f[I])
    vm = von_mises(u)
    vmax_el = vm.max(axis=1)
    i = np.argmax(np.where(far, vmax_el, 0))
    defl = np.abs(u[ib.nodal_dofs[comp]]).max()
    ok = far & ~nearpad
    j = np.argmax(np.where(ok, vmax_el, 0))
    res[name] = {"max_von_mises_MPa": round(float(vmax_el[ok].max()), 2),
                 "at_xyz_mm": [round(float(c), 1) for c in cent[:, j]],
                 "peak_at_contact_pad_edges_MPa": round(float(vmax_el[nearpad].max()), 2) if nearpad.any() else None,
                 "max_at_bolt_clamp_MPa": round(float(vmax_el[~far].max()), 2),
                 "max_deflection_mm": round(float(defl), 3),
                 "SF_vs_25MPa_across_layers": round(25 / float(vmax_el[ok].max()), 1),
                 "SF_vs_40MPa_along_layers": round(40 / float(vmax_el[ok].max()), 1)}
    if name == "10g_up_down":
        u10, vm10 = u.copy(), vmax_el.copy()
    print(f"[{TAG}] {name}: {res[name]}", flush=True)
json.dump(res, open(f"out/fea_{TAG}.json", "w"), indent=1)
np.savez_compressed(f"out/_fea_{TAG}.npz", p=mesh.p, t=mesh.t, mode1=np.stack([u1[ib.nodal_dofs[k]] for k in range(3)]),
                    u10=np.stack([u10[ib.nodal_dofs[k]] for k in range(3)]), vm10=vm10, freqs=freqs, nearpad=nearpad)
