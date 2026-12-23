# Build a lid texture (RGBA) from a Supernova approval sheet: one lid (row A, col 2), die lines removed,
# the grey "transparent" background keyed out, rotated so the logo reads level with the pull tab at the bottom.
import numpy as np, sys, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1], sys.argv[2]
PXMM = 11.8026
im = np.array(Image.open(src).convert('RGB'))
k = 9331 / 2576
x0, y0, W = int(478 * k), int(150 * k), int(300 * k)
c = im[y0:y0 + W, x0:x0 + W].copy()
r, g, b = [c[..., i].astype(int) for i in range(3)]
blk = (r < 90) & (g < 90) & (b < 90) & (abs(r - g) < 20) & (abs(g - b) < 20)
ys, xs = np.nonzero(blk)
best = (0, W // 2, W // 2)
for cx in range(W // 2 - 60, W // 2 + 61, 2):
    for cy in range(W // 2 - 60, W // 2 + 61, 2):
        d = np.hypot(xs - cx, ys - cy); h, _ = np.histogram(d, bins=np.arange(370, 450, 1)); s = np.sort(h)[-2:].sum()
        if s > best[0]: best = (s, cx, cy)
_, cx, cy = best
# die lines: magenta dashes anywhere, black dashes on the two seal rings
red = (r > 140) & (r - g > 45) & (r - b > 10)
yy, xx = np.mgrid[0:W, 0:W]; rr = np.hypot(xx - cx, yy - cy) / PXMM
bgm = ((abs(r - 215) < 14) & (abs(g - 214) < 14) & (abs(b - 212) < 14)).astype(np.float32)
bgfrac = cv2.blur(bgm, (15, 15))
satn = cv2.blur((np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)).astype(np.float32), (21, 21))          # the dashes cross clear film; where they cross print, leave the print alone
ring = ((abs(rr - 33.0) < 0.7) | (abs(rr - 36.5) < 0.7)) & (r < 170) & (abs(r - g) < 26) & (abs(g - b) < 26) & ((bgfrac > 0.45) | (satn > 12))
mask = (red | ring).astype(np.uint8) * 255
mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
c = cv2.inpaint(c, mask, 6, cv2.INPAINT_TELEA)
# smooth JPEG blocking in the soft gradients, keep edges (text, logo) sharp
c = cv2.bilateralFilter(c, 9, 10, 4)
c = cv2.bilateralFilter(c, 9, 10, 4)
# background grey (the "transparent" swatch)
bgpix = c[(rr > 40) & (rr < 41.5)]
G = np.median(bgpix.reshape(-1, 3), axis=0); print('centre', cx, cy, 'grey', G)
# rotate 45deg clockwise about the lid centre (tab bottom-right -> bottom), output 104 x 104 mm at 2048 px
S = 104.0; N = 2048; sc = N / S / PXMM
M = cv2.getRotationMatrix2D((float(cx), float(cy)), -45, sc)
M[0, 2] += N / 2 - cx; M[1, 2] += N / 2 - cy
rot = cv2.warpAffine(c, M, (N, N), flags=cv2.INTER_LANCZOS4, borderValue=tuple(int(v) for v in G))
f = rot.astype(np.float64)
d = np.sqrt(((f - G) ** 2).sum(2))
a = np.clip((d - 9) / 40.0, 0, 1)
# light, unsaturated pixels: only near-white counts as white ink (the gradients fade to clear film, not to white)
L = f.mean(2); sat = f.max(2) - f.min(2)
light = (L > G.mean()) & (sat < 22)
a = np.where(light, np.clip((L - 238) / 12.0, 0, 1), a)
# white ink shapes enclosed by print (letters, the registered mark): solid white, whatever the JPEG noise
cand = ((L > 225) & (sat < 30)).astype(np.uint8)
bgish = (np.abs(f - G).max(2) < 12).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] < 150: continue
    x, y, w, h = st[i, 0], st[i, 1], st[i, 2], st[i, 3]
    sub = (lab[max(0, y - 3):y + h + 3, max(0, x - 3):x + w + 3] == i).astype(np.uint8)
    ring_ = cv2.dilate(sub, np.ones((5, 5), np.uint8)) - sub
    bsub = bgish[max(0, y - 3):y + h + 3, max(0, x - 3):x + w + 3]
    if (bsub[ring_ > 0].mean() if ring_.any() else 1) < 0.12:
        a[lab == i] = 1.0
        f[lab == i] = 255
a_s = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.6)
a = np.where(a < 0.6, np.minimum(a, a_s * 1.15), a)   # calm the JPEG noise in faint areas, keep print edges sharp
col = G + (f - G) / np.maximum(a, 1e-3)[..., None]
col[a >= 0.999] = f[a >= 0.999]
col = np.clip(col, 0, 255)
# centre the composition on the cup (the die layout places it ~3.4 mm towards the pull tab): bounding box of the solid
# print inside the seal ring (wordmark, leaves, texts, codes; not the side bands that run out to the cut line)
pxmm = N / S
yy2, xx2 = np.mgrid[0:N, 0:N]
rr2 = np.hypot(xx2 - N / 2, yy2 - N / 2) / pxmm
solid = (a > 0.9) & (rr2 < 36.0)
ys_, xs_ = np.nonzero(solid)
# ignore the small supplier code near the tab: keep rows that hold a real share of the print
rows = np.bincount(ys_, minlength=N); keep = rows > 6
ys_ = ys_[keep[ys_]]; xs_ = xs_[keep[ys_]] if False else np.nonzero(solid & keep[:, None])[1]
cyb = (np.nonzero(keep)[0].min() + np.nonzero(keep)[0].max()) / 2
cols_ = np.bincount(xs_, minlength=N); keepc = np.nonzero(cols_ > 6)[0]
cxb = (keepc.min() + keepc.max()) / 2
dx, dy = N / 2 - cxb, N / 2 - cyb
print('composition centre offset (mm): dx %.2f dy %.2f' % (-dx / pxmm, -dy / pxmm))
Mt = np.float32([[1, 0, dx], [0, 1, dy]])
col = cv2.warpAffine(col.astype(np.float32), Mt, (N, N), flags=cv2.INTER_LANCZOS4, borderValue=(0, 0, 0)).astype(np.float64)
a = cv2.warpAffine(a.astype(np.float32), Mt, (N, N), flags=cv2.INTER_LINEAR, borderValue=0).astype(np.float64)
col = np.clip(col, 0, 255); a = np.clip(a, 0, 1)
# cut shape: circle R39.25 union the bottom quadrant rounded to a tab (corner radius 15) -> tip at 49.3 mm
px = (np.arange(N) + 0.5) / N * S - S / 2
X, Y = np.meshgrid(px, px)           # Y down (image), tab now points to +Y
Rc, rc = 39.25, 15.0
circ = np.hypot(X, Y) - Rc
# rounded square quadrant rotated by 45deg so its corner points to +Y
U = (X + Y) / np.sqrt(2); V = (Y - X) / np.sqrt(2)
qx, qy = np.maximum(U, 0), np.maximum(V, 0)   # region U>=0 & V>=0 is the quadrant towards +Y
dq = np.hypot(np.maximum(qx - (Rc - rc), 0), np.maximum(qy - (Rc - rc), 0)) - rc
inq = (U >= -1e9)
sq = np.where((U > -Rc) & (V > -Rc), np.maximum(dq, np.maximum(-U - Rc, -V - Rc)), 1e9)
quad = np.where((U >= 0) & (V >= 0), dq, 1e9)
sd = np.minimum(circ, quad)
shape = np.clip(0.5 - sd / (S / N), 0, 1)
alpha = a * shape
rgba = np.dstack([col, alpha * 255]).round().astype(np.uint8)
rgba[alpha == 0, :3] = 0
Image.fromarray(rgba, 'RGBA').save(out, optimize=True)
Image.fromarray((shape * 255).astype(np.uint8)).save(out.replace('.png', '_shape.png'))
print('saved', out)
