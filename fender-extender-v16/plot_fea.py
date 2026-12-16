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

fig = plt.figure(figsize=(22, 10.5))
gs = fig.add_gridspec(1, 4, width_ratios=[0.9, 1.1, 1.1, 1.7])

# mode 1, side view, exaggerated
m = d["mode1"]; amp = np.linalg.norm(m, axis=0); s = 40 / amp.max()
ax = fig.add_subplot(gs[0]); 
Pd = p + s * m
draw(ax, p, np.full(F.shape[0], 1.0), (2, 1, 0, 1), "Greys", 0, 4, " ", bar=False, alpha=0.5)
draw(ax, Pd, amp[F].mean(1) / amp.max(), (2, 1, 0, 1), "viridis", 0, 1, "relative movement")
ax.set_title(f"1st bending mode – seen from the side\n(grey = at rest, colour = bending, exaggerated)\nwhole part bends up/down about the 2 bolts", fontsize=11)

vm = d["vm10"][own]
vmax = 15.0
ax = fig.add_subplot(gs[1]); draw(ax, p, vm, (0, 1, 2, 1), "inferno", 0, vmax, "von Mises stress, MPa")
ax.set_title(f"10 g hard bump, play taken up, front view\nstress, MPa (colour capped at {vmax:.0f})", fontsize=11)
ax = fig.add_subplot(gs[2]); draw(ax, p, vm, (0, 1, 2, -1), "inferno", 0, vmax, "von Mises stress, MPa")
ax.set_title("same, bike side\n(peak: C where it bears on B's bottom end)", fontsize=11)

ax = fig.add_subplot(gs[3]); ax.axis("off")
L = lambda f: json.load(open(f"out/{f}"))
seated, springs = L("fea_seated_bolts.json"), L("fea_springs_bolts.json")
hz = lambda r, i=0: f"{r['modes_hz'][i]:.1f} Hz"
r10 = res["10g_up_down"]
rows = [("", "v15\n19.8 mm thick", "v16 15 mm\nbumps holding", "v16 15 mm\njoint lifted", "v16 15 mm\nwalls bearing")]
rows.append(("1st resonance", "19-21.5 Hz", hz(seated), hz(springs), hz(res)))
rows.append(("10 g: tip bend", "6.8 mm", "–", "–", f"{r10['max_deflection_mm']:.1f} mm\n+ 0.9 mm play"))
rows.append(("10 g: peak / SF", "11.7 MPa / 2.1", "–", "–", f"{r10['max_von_mises_MPa']:.1f} MPa / {r10['SF_vs_25MPa_across_layers']}"))
tb = ax.table(cellText=rows, loc="upper center", cellLoc="center", colWidths=[0.2, 0.2, 0.2, 0.2, 0.2])
tb.auto_set_font_size(False); tb.set_fontsize(9.5); tb.scale(1, 3.0)
for j in range(5): tb[0, j].set_facecolor("#ddd")
ax.text(0.0, 0.55, "Fully open (311 mm), bolted at the 2 M6 holes, 0.3 kg plate\n+ light on C. Printed upright in ASA: bending runs ACROSS\n"
        "the layers, so E 1600 MPa and 25 MPa strength are used.\n\n"
        "v16 is 15 mm thick (A 15, B 10.1, C 5.2 mm, 2.0 mm walls),\n"
        "no face clamps, no spring slots on B's visible part.\n"
        "• bumps holding (normal riding): 11.5 Hz, down from 19 Hz.\n"
        "• a hard bump closes the play and the walls bear: 13.9 Hz,\n"
        f"  {r10['max_deflection_mm']:.0f} mm tip bend, peak {r10['max_von_mises_MPa']:.0f} MPa where C bears on B's\n  bottom end, SF {r10['SF_vs_25MPa_across_layers']}.\n"
        "• lifted joint (above the bump preload): 6 Hz, soft.\n\n"
        "Thinner = softer: resonance falls about in proportion to\nthickness, and the B-C bump and clamps are gone.\n"
        f"At the M6 bosses, 10 g: {r10['max_at_bolt_clamp_MPa']} MPa (SF {25 / r10['max_at_bolt_clamp_MPa']:.1f}).", fontsize=9.6, va="top")
plt.tight_layout(); plt.savefig("out/v16_vibration_strength.png", dpi=105)
print("ok")
