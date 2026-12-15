"""Results picture: mode 1 shape, 10 g stress map, and the v14 -> v15 comparison."""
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
ax.set_title(f"1st bending mode – seen from the side\n(grey = at rest, colour = bending, exaggerated)\nwhole part bends up/down about the 2 bolts", fontsize=11)

vm = d["vm10"][own]
vmax = float(np.ceil(res["10g_up_down"]["max_von_mises_MPa"] * 1.3))
ax = fig.add_subplot(gs[1]); draw(ax, p, vm, (0, 1, 2, 1), "inferno", 0, vmax, "von Mises stress, MPa")
ax.set_title(f"10 g hard bump, play taken up, front view\nstress, MPa (colour capped at {vmax:.0f})", fontsize=11)
ax = fig.add_subplot(gs[2]); draw(ax, p, vm, (0, 1, 2, -1), "inferno", 0, vmax, "von Mises stress, MPa")
ax.set_title("same, bike side\n(peaks: tongue-slot ends in B, M6 bosses)", fontsize=11)

ax = fig.add_subplot(gs[3]); ax.axis("off")
L = lambda f: json.load(open(f"out/{f}"))
nb_loose, seated, springs = L("fea_screws_only_bolts.json"), L("fea_seated_bolts.json"), L("fea_springs_bolts.json")
hz = lambda r, i=0: f"{r['modes_hz'][i]:.0f} Hz"
r10 = res["10g_up_down"]
rows = [("", "no bumps,\njoints loose", "bumps,\nsmall vibration", "bumps,\njoint lifted", "hard bump,\nwalls bearing")]
rows.append(("1st resonance", hz(nb_loose), hz(seated), hz(springs), hz(res)))
rows.append(("2nd resonance", hz(nb_loose, 1), hz(seated, 1), hz(springs, 1), hz(res, 1)))
rows.append(("Rattle", "yes", "none", "cushioned", "–"))
rows.append(("10 g: tip bend", "23 mm", "–", "–", f"{r10['max_deflection_mm']:.1f} mm\n+ 4-6 mm play"))
rows.append(("10 g: stress / SF", "fails", "–", "–", f"{r10['max_von_mises_MPa']:.1f} MPa / {r10['SF_vs_25MPa_across_layers']}"))
tb = ax.table(cellText=rows, loc="upper center", cellLoc="center", colWidths=[0.26, 0.19, 0.19, 0.18, 0.2])
tb.auto_set_font_size(False); tb.set_fontsize(9.5); tb.scale(1, 2.6)
for j in range(5): tb[0, j].set_facecolor("#ddd")
ax.text(0.0, 0.47, "Fully open (311 mm), bolted at the 2 M6 holes, 0.3 kg plate\n+ light on C. Printed upright in ASA: bending runs ACROSS\n"
        "the layers, so E 1600 MPa and 25 MPa strength are used.\n\n"
        "How the bumped joint behaves:\n"
        "• small vibration: the bumps hold each inner plate against\n  the bike-side wall -> no rattle, 19 Hz.\n"
        "• above roughly 0.5 g at the A-B joint (1.5 g at B-C, hand\n  estimate from the spring preload) the joint lifts onto the\n  spring tongues: soft (13 Hz) but cushioned, no hard knock.\n"
        "• a hard bump closes the 0.9 mm play and the plates bear on\n  the walls at both ends. Peak 11.4 MPa now sits at the end of\n  a tongue slot in B (6.8 MPa without slots): SF 2.2.\n"
        "  The spring tongues then bend fully: ~27 MPa along the\n  layers (SF ~1.5 vs 40 MPa).\n\n"
        f"Peak at modelled contact-pad corners (artefact): {r10['peak_at_contact_pad_edges_MPa']} MPa.\n"
        f"At the M6 bosses, 10 g: {r10['max_at_bolt_clamp_MPa']} MPa.", fontsize=9.8, va="top")
plt.tight_layout(); plt.savefig("out/v15_vibration_strength.png", dpi=105)
print("ok")
