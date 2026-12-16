"""Sliding-mechanism picture made from true cuts through the CAD model."""
import trimesh, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch
import build as g
O = "out/"
COL = {"A": "#6c6c75", "B": "#4a90c8", "C": "#58b368", "S": "#f0902a"}

def section(path, origin, normal):
    m = trimesh.load(path)
    s = m.section(plane_origin=origin, plane_normal=normal)
    if s is None: return []
    p2, T = s.to_2D(to_2D=np.linalg.inv(np.eye(4)) if False else None) if False else (None, None)
    polys = []
    for ent in s.discrete:
        polys.append(ent)
    return polys

def draw(ax, path, col, origin, normal, axes, alpha=1.0, z=2):
    for pts in section(path, origin, normal):
        xy = pts[:, axes]
        if axes == [0, 1]: xy = xy * [1, -1]
        ax.add_patch(Polygon(xy, closed=True, fc=col, ec="k", lw=0.5, alpha=alpha, zorder=z))

fig = plt.figure(figsize=(20, 11.5))
gs = fig.add_gridspec(2, 4, height_ratios=[1.6, 0.75])

# ---- row 1: plan cut through the screw line (z = 12.5) for the 3 positions ----
titles = {"closed": "CLOSED  148 mm", "b_out": "B OUT  230 mm  (B slides 82 mm)", "full": "FULL  311 mm  (C slides 81 mm more)"}
for i, st in enumerate(("closed", "b_out", "full")):
    ax = fig.add_subplot(gs[0, i])
    for k in "ABC":
        draw(ax, f"{O}_{st}_{k}.stl", COL[k], [0, 0, g.SCREW_Z], [0, 0, 1], [0, 1])
    draw(ax, f"{O}screws_{st}.stl", COL["S"], [0, 0, g.SCREW_Z], [0, 0, 1], [0, 1], z=5)
    db, dc = g.STATES[st]; by = g.B_CLOSED_Y + db; cy = by + g.C_IN_B + dc
    for n, s, y, xs in g.lock_screws(st):
        if s == 1:
            ax.annotate("A→B screw" if n == "A>B" else "B→C screw", (s * (xs + 5), -y), (95, -y),
                        fontsize=9, va="center", arrowprops=dict(arrowstyle="-", lw=0.6))
    if db:
        ax.add_patch(FancyArrowPatch((-88, -g.A_L + 20), (-88, -(g.A_L + db - 0)), arrowstyle="-|>", mutation_scale=15, color=COL["B"], lw=2))
        ax.text(-92, -(g.A_L + db / 2 - 10), "B +82", color=COL["B"], ha="right", fontsize=10, rotation=90)
    if dc:
        ax.add_patch(FancyArrowPatch((-88, -(by + g.B_L) + 10), (-88, -(by + g.B_L + dc)), arrowstyle="-|>", mutation_scale=15, color=COL["C"], lw=2))
        ax.text(-92, -(by + g.B_L + dc / 2), "C +81", color=COL["C"], ha="right", fontsize=10, rotation=90)
    ax.axhline(-g.A_L, color="#999", lw=0.6, ls="--"); 
    ax.set_xlim(-130, 150); ax.set_ylim(-325, 8); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titles[st] + "\ncut through the screw line, seen from the front", fontsize=11)

ax = fig.add_subplot(gs[0, 3]); ax.axis("off")
ax.text(0, 1, "How it slides and locks", fontsize=14, weight="bold", va="top")
txt = (
"• One print: A (grey) is a tube bolted to the bike,\n"
"  B (blue) is a tube inside A, C (green) a channel\n"
"  inside B. 0.45 mm gap all round, printed nested.\n"
"  A printed tab on B / C runs in a groove in A / B\n"
"  so nothing can come apart (see sections below).\n\n"
"• Insides stay straight so the plates can slide;\n"
"  only the outsides taper. B now narrows below A\n"
"  on the line of A's taper. 15 mm thick overall.\n\n"
"• Locking: side screws, 2 per side at full.\n"
"  - A→B: M4x12 through A's side wall, cutting its\n"
"    own thread in the 3.3 mm pilot in B.\n"
"    A has 2 holes per side: closed / B out + full.\n"
"  - B→C: M3x10 through B's wall into the 2.5 mm\n"
"    pilot in C (C is only 5.2 mm thick).\n"
"    Used at full length only (B has 1 hole per side);\n"
"    closed / B out, C is held by the captive tabs\n"
"    and the bumps (A has no access holes).\n\n"
"• To change length: take out the screws, slide,\n"
"  line the holes up, refit. No thread-locker (it\n"
"  cracks ASA/ABS); use nylon-insert washers if needed.\n"
"  With the screws out B and C slide freely.\n\n"
"• Straight guided length at full extension:\n"
"  A over B 40 mm, B over C 37 mm.")
ax.text(0, 0.93, txt, fontsize=10.5, va="top", family="DejaVu Sans")

# ---- row 2: cross-sections through each screw (closed position) ----
secs = [("closed", g.A_BHOLES[0], "CLOSED, section at A→B screw\n(y = 54 mm)"),
        ("b_out", g.A_BHOLES[1], "B OUT, section at A→B screw\n(y = 136 mm)"),
        ("full", g.A_BHOLES[1], "FULL, section at A→B screw\n(y = 136 mm, A over B)"),
        ("full", g.B_CLOSED_Y + g.B_TRAVEL + g.B_CHOLES[1], "FULL, section at B→C screw\n(y = 201 mm, B over C)")]
for i, (st, y, t) in enumerate(secs):
    ax = fig.add_subplot(gs[1, i])
    for k in "ABC":
        draw(ax, f"{O}_{st}_{k}.stl", COL[k], [0, y, 0], [0, 1, 0], [0, 2])
    draw(ax, f"{O}screws_{st}.stl", COL["S"], [0, y, 0], [0, 1, 0], [0, 2], z=5)
    ax.set_xlim(-5, 85); ax.set_ylim(-5, 19); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(t, fontsize=10.5)
    ax.text(-4, -3.5, "← centre line", fontsize=8.5, color="#555")
    ax.text(84, -3.5, "outside →", fontsize=8.5, ha="right", color="#555")
    ax.text(-4, 22, "↑ front (seen)", fontsize=8.5, color="#555")
    ax.text(30, -3.5, "↓ bike side", fontsize=8.5, color="#555")
handles = [Polygon([[0, 0]], fc=COL[k], ec="k", label=l) for k, l in
           (("A", "A – fixed to bike"), ("B", "B – middle slide"), ("C", "C – end slide"), ("S", "lock screw"))]
fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=11, frameon=False)
plt.tight_layout(rect=(0, 0.03, 1, 1)); plt.savefig(O + "v16_sliding_mechanism.png", dpi=110)
