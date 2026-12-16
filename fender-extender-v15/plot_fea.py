"""Results picture: mode 1 shape, 10 g stress map, and the v14 -> v15 comparison."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
d = np.load("out/_fea_clamped_bolts.npz")
p, t = d["p"], d["t"]
res = json.load(open("out/fea_clamped_bolts.json"))

def boundary_faces(t):
    f = np.concatenate([t[[0, 1, 2]], t[[0, 1, 3]], t[[0, 2, 3]], t[[1, 2, 3]]], axis=1).T
    fs = np.sort(f, axis=1)
    _, idx, cnt = np.unique(fs, axis=0, return_index=True, return_counts=True)
    owner = np.tile(np.arange(t.shape[1]), 4)
    keep = idx[cnt == 1]
    return f[keep], owner[keep]

F, own = boundary_faces(t)
AWAY = 10.8   # clamped 10 g peak with pads, M6 bosses and all screw plugs excluded (post-processed npz)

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
ax.set_title(f"10 g hard bump, 8 face clamps tight, front view\nstress, MPa (colour capped at {vmax:.0f})", fontsize=11)
ax = fig.add_subplot(gs[2]); draw(ax, p, vm, (0, 1, 2, -1), "inferno", 0, vmax, "von Mises stress, MPa")
ax.set_title("same, bike side\n(peaks: at the screws, then the B-to-C overlap)", fontsize=11)

ax = fig.add_subplot(gs[3]); ax.axis("off")
L = lambda f: json.load(open(f"out/{f}"))
seated, springs, cont = L("fea_seated_bolts.json"), L("fea_springs_bolts.json"), L("fea_contact_bolts.json")
hz = lambda r, i=0: f"{r['modes_hz'][i]:.0f} Hz"
r10, c10 = res["10g_up_down"], cont["10g_up_down"]
rows = [("", "v14\n36 mm deep", "bumps only,\nsmall vibration", "bumps only,\njoint lifted", "8 M4 face\nclamps tight", "hard bump,\nwalls bearing")]
rows.append(("1st resonance", "43 Hz", hz(seated), hz(springs), hz(res), hz(cont)))
rows.append(("10 g: tip bend", "1.7 mm", "–", "–", f"{r10['max_deflection_mm']:.1f} mm", f"{c10['max_deflection_mm']:.1f} mm\n+ play"))
rows.append(("10 g: peak away\nfrom screws / SF", "– / 5.2", "–", "–", f"{AWAY:.1f} MPa / {25/AWAY:.1f}", f"{c10['max_von_mises_MPa']:.1f} MPa / {c10['SF_vs_25MPa_across_layers']}"))
rows.append(("10 g: at screws", "–", "–", "–", f"{r10['max_von_mises_MPa']:.0f} MPa*", "–"))
tb = ax.table(cellText=rows, loc="upper center", cellLoc="center", colWidths=[0.2, 0.14, 0.17, 0.16, 0.16, 0.17])
tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 3.0)
for j in range(6): tb[0, j].set_facecolor("#ddd")
ax.text(0.0, 0.5, "Fully open (311 mm), bolted at the 2 M6 holes, 0.3 kg plate\n+ light on C. Printed upright in ASA: bending runs ACROSS\n"
        "the layers, so E 1600 MPa and 25 MPa strength are used.\n\n"
        "Face clamps: 2 M4 countersunk screws at each end of each\n"
        "overlap (8 at full length), from the bike side, pulling the\n"
        "inner plate onto the bike-side wall the bumps press it on.\n"
        "• rattle and joint lift are gone at any g level.\n"
        "• but the clamps grip through 2.5 mm walls, so stiffness\n  stays at ~18 Hz / 9.4 mm, not better than walls bearing.\n"
        f"• *peak {r10['max_von_mises_MPa']:.0f} MPa is at the bonded screw plugs in the\n  model (a sharp-corner artefact, but load does gather\n  there). Away from the screws: {AWAY:.1f} MPa, SF {25/AWAY:.1f}.\n"
        "• slot-end holes (2.4 mm) took the slot-end peak in B\n  down to ~8.6 MPa.\n\n"
        "Real stiffness fix is depth: resonance scales about\nlinearly with it (24 mm ≈ 26 Hz, 30 mm ≈ 33 Hz).\n"
        f"At the M6 bosses, 10 g: {r10['max_at_bolt_clamp_MPa']} MPa.", fontsize=9.6, va="top")
plt.tight_layout(); plt.savefig("out/v15_vibration_strength.png", dpi=105)
print("ok")
