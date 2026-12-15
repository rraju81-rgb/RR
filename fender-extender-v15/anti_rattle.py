"""Close-up cuts through the anti-rattle bumps: in their pockets when closed (as printed), pressing
on the opposite wall when slid out."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import build as g
from slide_diagram import section, COL, O

def cut(ax, st, x, y0, y1, z0, z1):
    for k in "ABC":
        for pts in section(f"{O}_{st}_{k}.stl", [x, 0, 0], [1, 0, 0]):
            ax.add_patch(Polygon(pts[:, [2, 1]] * [1, -1], closed=True, fc=COL[k], ec="k", lw=0.6))
    ax.set_xlim(z0, z1); ax.set_ylim(-y1, -y0); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])

by_f = g.B_CLOSED_Y + g.B_TRAVEL; cy_f = by_f + g.C_IN_B + g.C_TRAVEL; cy_c = g.B_CLOSED_Y + g.C_IN_B
xab = sum(g.AB_BX) / 2
views = [  # title, x, y-centre closed, y-centre full, z window
    ("B's top bump → A\n(A↔B joint, 2 off)", xab, g.B_CLOSED_Y + g.B_TOP_BUMP, by_f + g.B_TOP_BUMP, (12.5, 20.5)),
    ("A's bottom bump → B\n(A↔B joint, 2 off)", xab, g.A_BOT_BUMP, g.A_BOT_BUMP, (12.5, 20.5)),
    ("C's top bump → B\n(B↔C joint, centre)", 0.0, cy_c + g.C_TOP_BUMP, cy_f + g.C_TOP_BUMP, (9.5, 17.5)),
    ("B's bottom bump → C\n(B↔C joint, centre)", 0.0, g.B_CLOSED_Y + g.B_BOT_BUMP, by_f + g.B_BOT_BUMP, (9.5, 17.5)),
]
fig, axs = plt.subplots(2, 4, figsize=(18, 10.5))
for j, (t, x, yc, yf, zw) in enumerate(views):
    for i, (st, y) in enumerate((("closed", yc), ("full", yf))):
        ax = axs[i, j]; cut(ax, st, x, y - 11, y + 11, *zw)
        ax.set_title(("CLOSED (as printed): " if i == 0 else "FULL: ") + t, fontsize=10.5)
        ax.text(zw[0] + 0.2, -y - 10.5, "← bike side", fontsize=8, color="#444")
        ax.text(zw[1] - 0.2, -y - 10.5, "front →", fontsize=8, color="#444", ha="right")
fig.text(0.5, 0.955, "Anti-rattle bumps, cut lengthwise (plate length runs up/down the page)", ha="center", fontsize=14, weight="bold")
fig.text(0.5, 0.015,
         "Each bump sits on a spring tongue cut free by thin 45° slots. Printed closed, every bump sits in a pocket with the full 0.45 mm gap, so nothing fuses.\n"
         "Slide a plate out and the bumps ride up their 45° ramps out of the pockets onto the opposite wall. The tongue bends 0.25 mm and pushes the inner plate\n"
         "against the bike-side wall, taking up the play. In the closed position the bumps drop back into their pockets, which also gives a click to find 'closed'.\n"
         "(The FULL cuts show the CAD with the tongues unbent and the plates centred, so the bumps overlap the wall; in use the tongue bends and the plate moves back instead.)",
         ha="center", fontsize=10.5)
hs = [Polygon([[0, 0]], fc=COL[k], ec="k", label=l) for k, l in (("A", "A"), ("B", "B"), ("C", "C"))]
fig.legend(handles=hs, loc="upper right", ncol=3, frameon=False)
plt.tight_layout(rect=(0, 0.09, 1, 0.94)); plt.savefig(O + "v15_anti_rattle.png", dpi=110)
