"""Depth-buffered orthographic renders of the v15 print-in-place assembly (numpy only)."""
import trimesh, numpy as np
from PIL import Image, ImageDraw, ImageFont
O = "out/"
COL = {"A": (118, 118, 126), "B": (62, 120, 170), "C": (70, 150, 85), "S": (230, 130, 30)}

def rot(yaw, pitch):
    y, p = np.radians(yaw), np.radians(pitch)
    Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(p), -np.sin(p)], [0, np.sin(p), np.cos(p)]])
    return Rx @ Ry

def render(meshes, R, scale, size, center):
    W, H = size
    zb = np.full((H, W), -1e9); img = np.full((H, W, 3), 255.0); sid = np.full((H, W), -1.0)
    L = np.array([-0.3, 0.5, 0.8]); L /= np.linalg.norm(L)
    for path, col in meshes:
        m = trimesh.load(path); v = m.vertices.copy(); v[:, 1] *= -1   # y down the screen
        v = (v - center) @ R.T
        tri = v[m.faces]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        shade = 0.35 + 0.65 * np.clip(n @ L, 0, 1) + 0.15 * np.clip(n[:, 2], 0, 1)
        P = np.stack([tri[..., 0] * scale + W / 2, -tri[..., 1] * scale + H / 2, tri[..., 2]], -1)
        for t, s in zip(P, shade):
            if n is None: pass
            x0, x1 = int(max(0, np.floor(t[:, 0].min()))), int(min(W - 1, np.ceil(t[:, 0].max())))
            y0, y1 = int(max(0, np.floor(t[:, 1].min()))), int(min(H - 1, np.ceil(t[:, 1].max())))
            if x1 < x0 or y1 < y0: continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9: continue
            w1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
            w2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
            w3 = 1 - w1 - w2
            inside = (w1 >= -1e-6) & (w2 >= -1e-6) & (w3 >= -1e-6)
            z = w1 * az + w2 * bz + w3 * cz
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = inside & (z > sub)
            sub[upd] = z[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = np.clip(np.array(col) * (0.55 + 1.1 * s), 0, 255)
            sid[y0:y1 + 1, x0:x1 + 1][upd] = s
    bg = zb < -1e8
    e = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1)):
        a, b = zb[:H - dy, :W - dx], zb[dy:, dx:]
        sa, sb = sid[:H - dy, :W - dx], sid[dy:, dx:]
        ba, bb = bg[:H - dy, :W - dx], bg[dy:, dx:]
        m = (ba != bb) | (~ba & ~bb & ((np.abs(a - b) > 1.2) | (np.abs(sa - sb) > 0.04)))
        e[:H - dy, :W - dx] |= m
    img[e] = (15, 15, 15)
    return Image.fromarray(img.astype(np.uint8))

def panel(st, R, title, scale=1.6, size=(560, 640), center=(0, -160, 10), screws=True, parts="ABC"):
    ms = [(f"{O}_{st}_{k}.stl", COL[k]) for k in parts]
    if screws: ms.append((f"{O}screws_{st}.stl", COL["S"]))
    body = render(ms, R, scale, size, np.array(center))
    im = Image.new("RGB", (size[0], size[1] + 60), "white"); im.paste(body, (0, 60))
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype("DejaVuSans.ttf", 17)
    except Exception: f = ImageFont.load_default()
    for i, line in enumerate(title.split("\n")):
        w = d.textlength(line, font=f); d.text(((size[0] - w) / 2, 10 + 22 * i), line, fill=(0, 0, 0), font=f)
    return im

front = rot(-25, 20); back = rot(180 + 25, 20)
row = [panel("closed", front, "CLOSED  148 mm (as printed)\n4 x M5x12 side screws"),
       panel("b_out", front, "B OUT  230 mm\n4 side screws + 4 M4 face clamps"),
       panel("full", front, "FULL  311 mm\n4 side screws + 8 M4 face clamps"),
       panel("full", back, "FULL, bike side: M6 holes top,\norange = M4 face clamps (heads flush)")]
W = sum(p.width for p in row); out = Image.new("RGB", (W, row[0].height), "white")
x = 0
for p in row: out.paste(p, (x, 0)); x += p.width
out.save(O + "v15_overview.png")

# close-ups of the right-hand side
side = rot(-82, 8)
a = panel("closed", side, "CLOSED, right side: both M5x12; the B-to-C screw\ngoes in through the 12 mm hole in A", 4.0, (760, 520), (65, -95, 10))
b = panel("full", side, "FULL, right side: M5x12 locks A to B,\nM5x12 locks B to C", 2.6, (760, 520), (60, -175, 10))
out = Image.new("RGB", (1520, 580), "white"); out.paste(a, (0, 0)); out.paste(b, (760, 0)); out.save(O + "v15_side_lock_detail.png")

# top of plate A, front, showing the round M6 holes
c = panel("closed", rot(0, 0), "Plate A, front: round 6.6 mm holes for M6 (bike)", 3.0, (620, 300), (0, -30, 10), screws=False, parts="A")
d = panel("full", rot(0, 0), "Plate C, front: 2 M6 slots for the number plate\n(hole spacing 20 to 40 mm)", 3.0, (620, 300), (0, -295, 10), screws=False, parts="C")
out = Image.new("RGB", (1240, c.height), "white"); out.paste(c, (0, 0)); out.paste(d, (620, 0)); out.save(O + "v15_holes.png")

# the single print file as it sits on the bed, cut in half to show the nesting
m = trimesh.load(O + "v15_fender_print_in_place.stl")
pr = []
for i, p in enumerate(m.split(only_watertight=False)):
    q = p.slice_plane([0, 9.9, 0], [0, -1, 0], cap=True)          # keep the bike-side half (printer y < 9.9)
    q.vertices = q.vertices[:, [0, 2, 1]] * [1, -1, 1]             # printer z (up) -> screen up
    q.export(f"{O}_print_{i}.stl"); pr.append((f"{O}_print_{i}.stl", COL["ABC"[i]]))
bed = trimesh.creation.box([190, 3, 60]); bed.apply_translation([0, 1.5, 5]); bed.export(f"{O}_print_bed.stl")
pr.append((f"{O}_print_bed.stl", (200, 200, 200)))
img = render(pr, rot(-35, 22), 3.0, (900, 640), np.array([0, 72, 5]))
im = Image.new("RGB", (900, 700), "white"); im.paste(img, (0, 60)); dr = ImageDraw.Draw(im)
try: f = ImageFont.truetype("DejaVuSans.ttf", 17)
except Exception: f = ImageFont.load_default()
for i, line in enumerate(("ONE STL, as it sits on the bed (cut in half here to show inside):",
                          "standing on its bottom end, closed and nested, no supports. A grey, B blue, C green")):
    w = dr.textlength(line, font=f); dr.text(((900 - w) / 2, 10 + 22 * i), line, fill=(0, 0, 0), font=f)
im.save(O + "v15_print_orientation.png")
