# Lid textures (RGBA) from the designer's vector PDFs, checked against and coloured like the approved Supernova sheets.
#   python3 -I lid_tex.py <src dir with lid{120,150,220}.pdf + sheet{120,150,220}.jpg> <out dir>
# The PDFs' grey "transparent" fill is rendered once white and once black: the difference gives the exact alpha.
import sys, numpy as np, cv2, pymupdf
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
SRC, OUT = sys.argv[1], sys.argv[2]
DPI, N, SIZE, OFF = 1100, 4096, 92.0, 5.0         # texture: SIZE mm square, centre OFF mm towards the pull tab
PXS = 11.8026                                      # px/mm of the approval sheets
CLIP = {120: (156.9, 99.9), 150: (467.7, 172.9), 220: (298.8, 161.8)}
GREY = b'0.00 0.00 0.00 0.40 scn'

def render(ml, k):
    d = pymupdf.open(f'{SRC}/lid{ml}.pdf'); p = d[0]; x = p.get_contents()[0]; st = d.xref_stream(x)
    assert GREY in st
    st = st.replace(GREY, b'0.00 0.00 0.00 %.2f scn' % k)
    import re                                      # the dotted seal guide: a stroke in 30 % grey -> not painted
    st, n = re.subn(rb'(0\.00 0\.00 0\.00 0\.30 SCN[^S]*?[\r\n]+)s([\r\n])', rb'\1n\2', st)
    d.update_stream(x, st)
    x0, y0 = CLIP[ml]
    pm = p.get_pixmap(dpi=DPI, clip=pymupdf.Rect(x0 - 2, y0 - 2, x0 + 223.2, y0 + 252), alpha=False)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, 3).astype(np.float32), n

def art(ml):                                       # -> straight colour (0..255), alpha (0..1)
    W, n = render(ml, 0); B, _ = render(ml, 1); G, _ = render(ml, .4)
    print(ml, 'guide strokes removed', n)
    out = (B.min(2) > 250).astype(np.uint8); ff = np.zeros((out.shape[0] + 2, out.shape[1] + 2), np.uint8)
    for c in ((0, 0), (out.shape[1] - 1, 0), (0, out.shape[0] - 1), (out.shape[1] - 1, out.shape[0] - 1)): cv2.floodFill(out, ff, c, 2)
    inside = cv2.erode((out != 2).astype(np.uint8), np.ones((7, 7), np.uint8))
    K = B[inside > 0].reshape(-1, 3); K = np.array([35., 25., 22.])
    a = np.clip(1 - ((W - B) / (255 - K)).mean(2), 0, 1); t = np.clip((a - .008) / .06, 0, 1); a = a * t * t * (3 - 2 * t)      # let the bands end softly
    col = np.clip((B - (1 - a[..., None]) * K) / np.maximum(a, 1e-3)[..., None], 0, 255)
    # the side bands end on the PDF's narrower outline: carry each row out to the die-cut edge
    H, Wd = a.shape
    for y in range(H):
        xs = np.nonzero(inside[y])[0]
        if len(xs) < 50: a[y] = 0; continue
        l, r = xs[0], xs[-1]
        a[y, :l] = a[y, l]; col[y, :l] = col[y, l]; a[y, r + 1:] = a[y, r]; col[y, r + 1:] = col[y, r]
    return col, a, G

def sheet(ml):                                     # approved lid, tab down, 2048 px = 104 mm
    im = np.array(Image.open(f'{SRC}/sheet{ml}.jpg').convert('RGB')); k = 9331 / 2576
    x0, y0, W = int(478 * k), int(150 * k), int(300 * k); c = im[y0:y0 + W, x0:x0 + W]
    M = cv2.getRotationMatrix2D((511., 561.), -45, 2048 / 104 / PXS); M[0, 2] += 1024 - 511; M[1, 2] += 1024 - 561
    return cv2.warpAffine(c, M, (2048, 2048), flags=cv2.INTER_LANCZOS4, borderValue=(215, 214, 212))

def register(src, dst, ymax=None):                 # similarity transform src px -> dst px
    f = cv2.SIFT_create(9000); g = lambda i: cv2.cvtColor(i.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    s = .5; k1, d1 = f.detectAndCompute(g(cv2.resize(src, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)), None); k2, d2 = f.detectAndCompute(g(dst), None)
    m = [p for p, q in cv2.BFMatcher().knnMatch(d1, d2, k=2) if p.distance < .75 * q.distance]
    if ymax: m = [p for p in m if k1[p.queryIdx].pt[1] / s < ymax * src.shape[0]]
    P = np.float32([[(v + .5) / s - .5 for v in k1[p.queryIdx].pt] for p in m]); Q = np.float32([k2[p.trainIdx].pt for p in m])
    A, inl = cv2.estimateAffinePartial2D(P, Q, ransacReprojThreshold=2.0)
    return A, int(inl.sum())

def feats(c): r, g, b = [c[..., i] / 255. for i in range(3)]; return np.stack([np.ones_like(r), r, g, b, r*g, r*b, g*b, r*r, g*g, b*b], -1)

import os
def cached(ml):
    f = f'{OUT}/_art{ml}.npz'
    if not os.path.exists(f): c, a, G = art(ml); np.savez(f, c=c.astype(np.float32), a=a.astype(np.float32), G=G)
    z = np.load(f); return z['c'].copy(), z['a'].copy(), z['G']
arts = {ml: cached(ml) for ml in (120, 150, 220)}; S = {ml: sheet(ml) for ml in arts}; A = {}
for ml, (col, a, G) in arts.items():
    A[ml], n = register(G, S[ml], .62 if ml == 120 else None)
    sc = np.hypot(A[ml][0, 0], A[ml][1, 0]) * DPI / 25.4 / (2048 / 104)
    print(ml, 'inliers', n, 'physical scale vs approved sheet %.4f' % sc)
# 150: the PDF's barcode digits are a 1-bit bitmap; set the same digits in the vector digit shapes of the 120
def box(ml, r): k = DPI / 72; x0, y0 = CLIP[ml][0] - 2, CLIP[ml][1] - 2; return [int(round(v)) for v in ((r[0]-x0)*k, (r[1]-y0)*k, (r[2]-x0)*k, (r[3]-y0)*k)]
def runs(v): return np.nonzero(np.diff(np.r_[0, v.astype(int), 0]))[0].reshape(-1, 2).tolist()
b1, b2 = box(120, (216.11, 273.77, 258.09, 297.40)), box(150, (527.37, 347.63, 568.55, 371.63))
src = arts[120][0][b1[1]:b1[3], b1[0]:b1[2]]; dst = arts[150][0][b2[1]:b2[3], b2[0]:b2[2]]
dark = lambda c: c.max(2) < 128
inner = lambda q, w: [r for r in q if r[0] > 15 and r[1] < w - 8]
bars1 = inner(runs(dark(src)[60]), src.shape[1]); bars2 = inner(runs(dark(dst)[60]), dst.shape[1]); print('bars', bars1[0], bars1[-1], bars2[0], bars2[-1]); f = lambda x: bars2[0][0] + (x - bars1[0][0]) * (bars2[-1][1] - bars2[0][0]) / (bars1[-1][1] - bars1[0][0])
g = [r for r in inner(runs(dark(src[300:344]).any(0)), src.shape[1]) if r[1] - r[0] > 10]; print('digits', g); assert len(g) == 13, g
glyph = dict(zip('8994588342251', g)); want = '8994588342312'
rowb = next(y for y in range(200, 340) if dark(dst)[y].sum() < dark(dst)[60].sum() * .97)   # where the bars end
ink = np.median(dst[60][dark(dst)[60]], 0); dst[rowb - 6:] = 255
for r in (bars2[0], bars2[1], bars2[-2], bars2[-1], *[r for r in bars2 if abs((r[0] + r[1]) / 2 - (bars2[0][0] + bars2[-1][1]) / 2) < 12]): dst[rowb - 6:rowb + 26, r[0]:r[1]] = ink
for ch, slot in zip(want, g):
    q = glyph[ch]; c = int(round(f((slot[0] + slot[1]) / 2))); w2 = q[1] - q[0] + 4; xs = c - w2 // 2; pt = src[298:346, q[0] - 2:q[1] + 2]
    yy = rowb + 4; dst[yy:yy + 48, xs:xs + w2] = np.minimum(dst[yy:yy + 48, xs:xs + w2], pt)
# black codes are printed in the dark green ink on the approved sheets
for ml, (col, a, G) in arts.items():
    m = (col.max(2) < 90) & (col.max(2) - col.min(2) < 25); col[m] = (0, 106, 75)
# ink colours: fit designer RGB -> approved sheet RGB on solid, flat areas
X, Y = [], []
for ml in (150, 220):
    col, a, G = arts[ml]
    c = cv2.warpAffine(col, A[ml], (2048, 2048), flags=cv2.INTER_AREA); al = cv2.warpAffine(a, A[ml], (2048, 2048))
    ok = cv2.erode((al > .995).astype(np.uint8), np.ones((9, 9))) > 0
    gx = cv2.morphologyEx(c.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((7, 7))).max(2); gy = cv2.morphologyEx(S[ml], cv2.MORPH_GRADIENT, np.ones((7, 7))).max(2)
    ok &= (gx < 22) & (gy < 40); yy, xx = np.mgrid[0:2048, 0:2048]; ok &= np.hypot(xx - 1024, yy - 1024) < 38 * 2048 / 104
    X.append(c[ok]); Y.append(S[ml][ok].astype(float))
X, Y = np.concatenate(X), np.concatenate(Y); w = np.where(X.min(1) > 250, .3, 1.)[:, None]
C, *_ = np.linalg.lstsq(feats(X) * w, Y * w, rcond=None); e = np.abs(feats(X) @ C - Y).mean(); print('colour fit: mean error %.1f / 255 on %d px' % (e, len(X)))
DG = np.median(np.concatenate([S[ml][(np.abs(S[ml].astype(int) - (0, 102, 68)).max(2) < 14)] for ml in S]), 0); print('dark green ink', DG)

def tex_of(ml):
    # sheet px (104 mm / 2048, centre 1024) -> texture px (SIZE mm / N, centre shifted OFF mm)
    k = (104 / 2048) * (N / SIZE); T = np.array([[k, 0, N / 2 - 1024 * k], [0, k, N / 2 - OFF * N / SIZE - 1024 * k], [0, 0, 1]])
    return T
def warp(col, a, M):
    pre = cv2.warpAffine(col * a[..., None], M[:2], (N, N), flags=cv2.INTER_CUBIC); al = cv2.warpAffine(a, M[:2], (N, N), flags=cv2.INTER_CUBIC)
    al = np.clip(al, 0, 1); return np.clip(pre / np.maximum(al, 1e-3)[..., None], 0, 255), al
def recolour(c):
    white = c.min(-1) > 235; dg = np.abs(c - (0, 106, 75)).max(-1) < 14
    o = np.clip(feats(c) @ C, 0, 255)
    # teal gradients (leaves, side bands): tint of one ink towards white, kept on that line (no hue drift in the pale end)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; teal = (b >= .8 * g) & (b <= 1.12 * g) & (r <= g + 8) & (g > 110)
    u = np.clip((255 - r) / 255., 0, 1)[..., None]; T = np.clip(feats(np.array([[0., 171., 150.]])) @ C, 0, 255)
    o = np.where(teal[..., None], 255 * (1 - u) + T * u, o); o[white & ~teal] = 255; o[dg] = DG; return o

res = {}
for ml, (col, a, G) in arts.items():
    Tm = tex_of(ml); M = Tm @ np.vstack([A[ml], [0, 0, 1]])
    res[ml] = list(warp(recolour(col).astype(np.float32), a.astype(np.float32), M))
# 150, approved Dec 2026: + SNI 3553:2023 QR (same ABR code as on the 220), - the old "SNI 3553:2015" line
def px(x, y): return Tm @ np.array([x, y, 1.])     # sheet px -> texture px
q0 = 220; col, a, G = arts[220]; Ainv = cv2.invertAffineTransform(A[220])
def box220(x0, y0, x1, y1):
    p = Ainv @ np.array([[x0, x1], [y0, y1], [1, 1]]); return [int(round(v)) for v in (p[0, 0], p[1, 0], p[0, 1], p[1, 1])]
bx = box220(1049, 1310, 1172, 1443); xq = box(220, (427.2, 319.95, 428, 321))   # the label is wider than the code; the next code is masked
patchG = G[bx[1]:bx[3], bx[0]:bx[2]].copy(); patchA = a[bx[1]:bx[3], bx[0]:bx[2]].copy()
patchA[xq[1] - bx[1]:, xq[0] - bx[0]:] = 0; patchG[xq[1] - bx[1]:, xq[0] - bx[0]:] = 181; patchA[patchA < .15] = 0; patchA[:max(0, box(220, (420, 316.55, 421, 317))[1] - bx[1])] = 0; region = S[150][1270:1450, 610:770]
up = cv2.resize(region, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
Aq, nq = register(patchG, up); sq = np.hypot(Aq[0, 0], Aq[1, 0]); print('SNI QR 220 -> 150: inliers', nq, 'scale %.3f' % (sq / 4 / np.hypot(A[220][0, 0], A[220][1, 0])))
Aq3 = np.array([[.25, 0, 610 - .375], [0, .25, 1270 - .375], [0, 0, 1]]) @ np.vstack([Aq, [0, 0, 1]])
chk = cv2.warpAffine(patchG, Aq3[:2], (2048, 2048), flags=cv2.INTER_AREA)[1270:1450, 610:770]; v = chk.max(2) > 0
print('SNI QR correlation with the approved 150 sheet: %.3f' % np.corrcoef(chk[v].mean(1), region[v].mean(1))[0, 1])
pc, pa = warp(recolour(col)[bx[1]:bx[3], bx[0]:bx[2]].astype(np.float32), patchA.astype(np.float32), Tm @ Aq3)
c150, a150 = res[150]
o0, o1 = px(972, 1580), px(1172, 1622); a150[int(o0[1]):int(o1[1]), int(o0[0]):int(o1[0])] = 0
na = pa + a150 * (1 - pa); c150 = (pc * pa[..., None] + c150 * (a150 * (1 - pa))[..., None]) / np.maximum(na, 1e-3)[..., None]; res[150] = [c150, na]

# die-cut outline; composition centred on the cup (the die layout has it ~2.6 mm towards the tab)
g = (np.arange(N) + .5) / N * SIZE - SIZE / 2; Xm, Ym = np.meshgrid(g, g + OFF); Rc, rc = 39.25, 15.
U, V = (Xm + Ym) / np.sqrt(2), (Ym - Xm) / np.sqrt(2)
dq = np.hypot(np.maximum(U - (Rc - rc), 0), np.maximum(V - (Rc - rc), 0)) - rc
sd = np.minimum(np.hypot(Xm, Ym) - Rc, np.where((U >= 0) & (V >= 0), dq, 1e9)); shape = np.clip(.5 - sd / (SIZE / N), 0, 1)
for ml, (c, a) in res.items():
    m = (a > .9) & (np.abs(Xm) < 26); ys = np.nonzero(m.sum(1) > 6)[0]; cy = Ym[(ys[0] + ys[-1]) // 2, 0]
    print(ml, 'composition centre %.2f mm towards the tab -> 0' % cy)
    Ms = np.float32([[1, 0, 0], [0, 1, -cy * N / SIZE]])
    a2 = np.clip(cv2.warpAffine(a.astype(np.float32), Ms, (N, N), flags=cv2.INTER_CUBIC), 0, 1); c2 = cv2.warpAffine(c.astype(np.float32), Ms, (N, N), flags=cv2.INTER_LINEAR)
    al = a2 * shape; o = np.dstack([np.clip(c2, 0, 255), al * 255]).round().astype(np.uint8)
    # bleed the ink colour into the transparent pixels, so filtering does not darken the edges
    k0 = al < .02; near = cv2.dilate(np.where(k0[..., None], 0, o[..., :3]).astype(np.uint8), np.ones((9, 9), np.uint8)); o[k0, :3] = near[k0]
    Image.fromarray(o, 'RGBA').save(f'{OUT}/lid_{ml}.png', optimize=True)
