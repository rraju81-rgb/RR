"""Results picture: mode 1 shape, 10 g stress map, and the v13 -> v14 comparison."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
d = np.load("out/_fea_contact_bolts.npz")
p, t = d["p"], d["t"]
res = json.load(open("out/fea_contact_bolts.json"))

def boundary_faces(t):
    f = np.concatenate([t[[0, 1, 2]], t[[0, 1, 3]], t[[0, 2, 3]], t[[1, 2, 3]]], axis=1).T
    fs = np.sort(f, axis=1)
    _, idx, cnt = np.unique(fs, axis=0, return_index=True, return_counts=True)
    owner = np.tile(np.arange(t.shape[1]), 4)
    keep = idx[cnt == 1]
    return f[keep], owner[keep]

F, own = boundary_faces(t)

def draw(ax, P, val, view, cmap, vmin, vmax, label, bar=True, alpha=1.0):
    # view: (horizontal axis, vertical axis, depth axis, depth sign)
    h, v, dz, sgn = view
    tri = P[:, F].transpose(1, 2, 0)                    # (nf, 3, 3)
    order = np.argsort(sgn * tri[:, :, dz].mean(1))
    xy = tri[order][:, :, [h, v]] * [1, -1 if v == 1 else 1]
    vals = val[order]
    pc = PolyCollection(xy, array=vals, cmap=cmap, edgecolors="none", alpha=alpha)
    pc.set_clim(vmin, vmax); ax.add_collection(pc)
    ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
    if bar:
        cb = plt.colorbar(pc, ax=ax, shrink=0.7, pad=0.01); cb.set_label(label)

fig = plt.figure(figsize=(20, 10.5))
gs = fig.add_gridspec(1, 4, width_ratios=[1, 1.15, 1.15, 1.25])

# mode 1, side view, exaggerated
m = d["mode1"]; amp = np.linalg.norm(m, axis=0); s = 40 / amp.max()
ax = fig.add_subplot(gs[0]); 
Pd = p + s * m
draw(ax, p, np.full(F.shape[0], 1.0), (2, 1, 0, 1), "Greys", 0, 4, " ", bar=False, alpha=0.5)
draw(ax, Pd, amp[F].mean(1) / amp.max(), (2, 1, 0, 1), "viridis", 0, 1, "relative movement")
ax.set_title(f"1st resonance {res['modes_hz'][0]:.0f} Hz – seen from the side\n(grey = at rest, colour = bending, exaggerated)\nwhole part bends up/down about the 2 bolts", fontsize=11)

vm = d["vm10"][own]
vmax = 6.0
ax = fig.add_subplot(gs[1]); draw(ax, p, vm, (0, 1, 2, 1), "inferno", 0, vmax, "von Mises stress, MPa")
ax.set_title("10 g bump (up/down), front view\nstress, MPa (colour capped at 6)", fontsize=11)
ax = fig.add_subplot(gs[2]); draw(ax, p, vm, (0, 1, 2, -1), "inferno", 0, vmax, "von Mises stress, MPa")
ax.set_title("same, bike side\n(highest around the M6 bolt bosses)", fontsize=11)

ax = fig.add_subplot(gs[3]); ax.axis("off")
rows = [("", "v13", "v14 pass 1", "v14 (final)")]
v13 = json.load(open("../fender-extender-v13/out/fea_contact_bolts.json"))
v14a = json.load(open("out/fea_v14a_contact_bolts.json"))
rows.append(("Depth/face/lip mm", "26/3/2.5", "32/4/4", "36/4/5"))
rows.append(("1st resonance", f"{v13['modes_hz'][0]:.0f} Hz", f"{v14a['modes_hz'][0]:.0f} Hz", f"{res['modes_hz'][0]:.0f} Hz"))
rows.append(("2nd resonance", f"{v13['modes_hz'][1]:.0f} Hz", f"{v14a['modes_hz'][1]:.0f} Hz", f"{res['modes_hz'][1]:.0f} Hz"))
rows.append(("Tip deflection, 10 g", f"{v13['10g_up_down']['max_deflection_mm']:.1f} mm", f"{v14a['10g_up_down']['max_deflection_mm']:.1f} mm", f"{res['10g_up_down']['max_deflection_mm']:.1f} mm"))
r10 = res["10g_up_down"]
rows.append(("Peak stress, 10 g", "–", "–", f"{r10['max_von_mises_MPa']:.1f} MPa"))
rows.append(("Safety factor*", "–", "–", f"{r10['SF_vs_25MPa_across_layers']} / {r10['SF_vs_40MPa_along_layers']}"))
rows.append(("Mass incl. 0.3 kg plate", f"{v13['mass_kg_incl_plate']:.2f} kg", f"{v14a['mass_kg_incl_plate']:.2f} kg", f"{res['mass_kg_incl_plate']:.2f} kg"))
tb = ax.table(cellText=rows, loc="upper center", cellLoc="center", colWidths=[0.34, 0.2, 0.23, 0.23])
tb.auto_set_font_size(False); tb.set_fontsize(10.5); tb.scale(1, 2.0)
for j in range(4): tb[0, j].set_facecolor("#ddd")
ax.text(0.0, 0.43, "Fully open (311 mm), bolted at the 2 M6 holes only,\n0.3 kg plate + light on C, printed ASA (E 1800 MPa).\n"
        "v13 peaks were at modelled contact-pad corners\n(not a fair comparison), so only v14 final is given.\n"
        f"Peak at the contact-pad corners (model artefact): {r10['peak_at_contact_pad_edges_MPa']} MPa.\n"
        "Sideways 5 g and fore/aft 5 g: safety factor > 10.\n* vs 25 MPa across layers / 40 MPa along layers,\n  away from the bolt clamp. At the bolt bosses:\n  " + f"{r10['max_at_bolt_clamp_MPa']} MPa -> {25/r10['max_at_bolt_clamp_MPa']:.1f} / {40/r10['max_at_bolt_clamp_MPa']:.1f}.", fontsize=10, va="top")
plt.tight_layout(); plt.savefig("out/v14_vibration_strength.png", dpi=105)
print("ok")
