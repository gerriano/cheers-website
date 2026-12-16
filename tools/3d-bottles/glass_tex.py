"""Glass-350 textures.
 print:  back-side ACL print from the artwork sheet (240 mm tall unwrap, 4 x 65 mm views), white ink, alpha = ink
 tint:   K10 grey overlay for the debossed logo, opacity 5 % (shallow, 0.2 mm) .. 10 % (deep, 0.5 mm)
 base:   normal map for the moulded marks on the bottom (drawing S-104-F bottom view):
         crescent stippling on the bearing ring, job no. 15053, set letter A, mfr mark, year-code box
usage: python3 -I glass_tex.py <artwork.jpg> <emblem_glass_height.png> <outdir>"""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
from scipy import ndimage as ndi
art_p, hgt_p, out = sys.argv[1:4]
info = {}
# ---------- print ----------
A = np.asarray(Image.open(art_p).convert('L'), float)
rows = [y for y in range(A.shape[0]) if (A[y] < 230).mean() > 0.5]
top, bot = np.mean([r for r in rows if r < A.shape[0] / 2]), np.mean([r for r in rows if r > A.shape[0] / 2])
ppm = (bot - top) / 240.0
cols = [x for x in range(A.shape[1]) if (A[:, x] < 230).mean() > 0.75]
left = np.mean([c for c in cols if c < A.shape[1] / 2]); colw = 65.0 * ppm
reg = A[:, int(left + 5):int(left + colw - 5)]
ys, xs = np.nonzero(reg[int(top + 5):int(bot - 5)] < 140); ys += int(top + 5); xs += int(left + 5)
pad = 6
x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad + 1, ys.min() - pad, ys.max() + pad + 1
crop = Image.fromarray(A[y0:y1, x0:x1].astype(np.uint8))
UP = 3
crop = np.asarray(crop.resize((crop.width * UP, crop.height * UP), Image.LANCZOS), float)
alpha = np.clip((232 - crop) / 165, 0, 1); alpha[alpha < 0.08] = 0
rgba = np.dstack([np.full_like(alpha, 246), np.full_like(alpha, 246), np.full_like(alpha, 244), alpha * 255]).astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save(f'{out}/print_glass.png')
w_mm, h_mm = (x1 - x0) / ppm, (y1 - y0) / ppm
cy = (bot - (y0 + y1) / 2) / ppm
cx_off = ((x0 + x1) / 2 - (left + colw / 2)) / ppm
info['print'] = dict(tex='print_glass.png', width=round(w_mm, 2), height=round(h_mm, 2), center_y=round(cy, 2), x_offset=round(cx_off, 2))
# ---------- tint ----------
Hm = np.asarray(Image.open(hgt_p).convert('L'), float) / 255 * 0.6
op = np.where(Hm >= 0.2, 0.05 + 0.05 * np.clip((Hm - 0.2) / 0.3, 0, 1), 0.05 * Hm / 0.2)
t = np.dstack([np.full_like(op, 230), np.full_like(op, 230), np.full_like(op, 230), op * 255]).astype(np.uint8)
Image.fromarray(t, 'RGBA').save(f'{out}/emblem_glass_tint.png')
# ---------- base marks ----------
R, P = 32.0, 40                     # half size (mm), px/mm while drawing
N = int(2 * R * P)
def px(X, Z): return (N / 2 + X * P, N / 2 - Z * P)   # image right = +X, image up = +Z (bottom view, read from below)
up = Image.new('L', (N, N), 0); dn = Image.new('L', (N, N), 0)
du, dd = ImageDraw.Draw(up), ImageDraw.Draw(dn)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(4.2 * P))
def text(s, X, Z, size):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(size * P * 1.38))
    bb = du.textbbox((0, 0), s, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    cx, cz = px(X, Z); du.text((cx - w / 2 - bb[0], cz - h / 2 - bb[1]), s, fill=255, font=f)
text('15053', 0, 7.0, 3.6)
text('A', 11.0, 0, 3.6)
# mfr mark: two rounded arches
lw = int(0.75 * P)
for sx in (-1.55, 1.55):
    cx, cz = px(sx, 0.4); r = 1.55 * P
    du.arc([cx - r, cz - r, cx + r, cz + r], 180, 360, fill=255, width=lw)
    for lx in (sx - 1.55 + 0.37, sx + 1.55 - 0.37):
        a, b = px(lx, 0.4), px(lx, -1.9); du.line([a, b], fill=255, width=lw)
# year code box with a dot
a, b = px(-12.3, 1.3), px(-9.7, -1.3); du.rectangle([a, b], outline=255, width=int(0.5 * P))
c = px(-11.0, 0); du.ellipse([c[0] - 0.35 * P, c[1] - 0.35 * P, c[0] + 0.35 * P, c[1] + 0.35 * P], fill=255)
# crescent stippling on the bearing ring (indented)
NC, rc, rr, off = 72, 25.6, 1.45, 0.55
for k in range(NC):
    th = 2 * np.pi * k / NC
    X, Z = rc * np.sin(th), rc * np.cos(th)
    tx, tz = np.cos(th), -np.sin(th)
    # each crescent drawn on its own tile so neighbours never erase each other
    m = int((rr + off + 0.5) * P); tile = Image.new('L', (2 * m, 2 * m), 0); td = ImageDraw.Draw(tile)
    td.ellipse([m - rr * P, m - rr * P, m + rr * P, m + rr * P], fill=255)
    td.ellipse([m + off * tx * P - rr * P, m - off * tz * P - rr * P, m + off * tx * P + rr * P, m - off * tz * P + rr * P], fill=0)
    a = px(X, Z); box = (int(a[0]) - m, int(a[1]) - m)
    region = dn.crop((box[0], box[1], box[0] + 2 * m, box[1] + 2 * m))
    dn.paste(ImageChops.lighter(region, tile), box)
h = 0.30 * np.asarray(up, float) / 255 - 0.28 * np.asarray(dn, float) / 255
h = np.asarray(Image.fromarray(((h + 0.5) * 255 / 1.0).clip(0, 255).astype(np.uint8)).resize((N // 2, N // 2), Image.LANCZOS), float) / 255 - 0.5
ppx = P / 2
h = ndi.gaussian_filter(h, 0.12 * ppx)
gy, gx = np.gradient(h * ppx)          # mm per mm; gy along rows (= -Z = -v)
nx, ny = -gx, gy                       # tangent space: x along +u (+X), y along +v (+Z)
nz = np.ones_like(nx); L = np.sqrt(nx * nx + ny * ny + nz * nz)
nm = np.dstack([(nx / L + 1) * 127.5, (ny / L + 1) * 127.5, (nz / L + 1) * 127.5]).round().astype(np.uint8)
Image.fromarray(nm).save(f'{out}/base_glass_normal.png')
Image.fromarray(((h + 0.35) / 0.7 * 255).clip(0, 255).astype(np.uint8)).save(f'{out}/base_glass_height_preview.png')
info['base'] = dict(normal_tex='base_glass_normal.png', half_size=R)
print(json.dumps(info))
