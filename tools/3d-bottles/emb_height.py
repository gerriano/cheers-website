"""Glass emblem deboss height map.
shape: leaf line-logo (emb_src.png, the emblem the drawing hatches as DEBOSSED)
tones: natural-label logogram greens (dark green -> deep, light green -> shallow); wordmark flush.
out: 8-bit grey PNG, 0 = flush, 255 = DMAX_ENC mm deep; plus a preview."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
emb_p, nat_p, out_p, prev_p = sys.argv[1:5]
D_DARK, D_LIGHT, DMAX_ENC = 0.50, 0.20, 0.60
UP = 3
E = Image.open(emb_p).convert('RGB'); W0, H0 = E.size
E = np.asarray(E.resize((W0 * UP, H0 * UP), Image.BICUBIC), float)
ink = (255 - E.min(axis=2)) > 60                      # blue line art on white
H, W = ink.shape
# leaf = largest region not reachable from the border through non-ink
lab, n = ndi.label(~ink)
border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
outside = np.isin(lab, list(border))
lab2, n2 = ndi.label(~outside)
sizes = ndi.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
leaf = lab2 == (1 + int(np.argmax(sizes)))
leaf = ndi.binary_fill_holes(leaf)
# wordmark = thick ink (letters); thin strokes (outline, inner lines) open away
rad = 5 * UP
yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]; disk = xx * xx + yy * yy <= rad * rad
word = ndi.binary_opening(ink, structure=disk)
wl, wn = ndi.label(word)
ws = ndi.sum(np.ones_like(wl), wl, range(1, wn + 1))
cms = ndi.center_of_mass(word, wl, range(1, wn + 1))
keep = [i + 1 for i in range(wn) if ws[i] > 150 * UP * UP and leaf[int(cms[i][0]), int(cms[i][1])]]
word = np.isin(wl, keep)
word = ndi.binary_dilation(word, iterations=UP)
word = ndi.gaussian_filter(word.astype(float), 2.0 * UP) > 0.5  # round off line stubs      # give back the stroke width lost to the opening
ys_, xs_ = np.nonzero(word); ebb = (xs_.min(), ys_.min(), xs_.max(), ys_.max())
print('emb size', W, H, 'word bbox', ebb, 'leaf px', int(leaf.sum()))
# natural logogram
N = np.asarray(Image.open(nat_p).convert('RGB'), float)
r, g, b = N[..., 0], N[..., 1], N[..., 2]
white = N.min(axis=2) > 225
green = (g > r + 25) & (g > b + 25)
blue = (b > r + 60) & (b > g + 10)
nl, nn = ndi.label(white)
nb = set(np.unique(np.r_[nl[0], nl[-1], nl[:, 0], nl[:, -1]])) - {0}
ns = ndi.sum(np.ones_like(nl), nl, range(1, nn + 1))
ncm = ndi.center_of_mass(white, nl, range(1, nn + 1))
letters = [i + 1 for i in range(nn) if (i + 1) not in nb and ns[i] > 2000 and ncm[i][0] < 0.70 * N.shape[0]]
L = np.isin(nl, letters)
ly, lx = np.nonzero(L); nbb = (lx.min(), ly.min(), lx.max(), ly.max())
print('nat size', N.shape[1], N.shape[0], 'word bbox', nbb)
# tone on the natural grid (greens only), filled outward by nearest green
lum = 0.30 * r + 0.59 * g + 0.11 * b
gl = lum[green]; lo, hi = np.percentile(gl, 2), np.percentile(gl, 98)
tone = np.clip((lum - lo) / (hi - lo), 0, 1)        # 0 dark green .. 1 light green
idx = ndi.distance_transform_edt(~green, return_distances=False, return_indices=True)
tone = tone[idx[0], idx[1]]
# map emb pixels -> natural pixels by matching the wordmark boxes
X, Y = np.meshgrid(np.arange(W), np.arange(H))
nx = (X - ebb[0]) / (ebb[2] - ebb[0]) * (nbb[2] - nbb[0]) + nbb[0]
ny = (Y - ebb[1]) / (ebb[3] - ebb[1]) * (nbb[3] - nbb[1]) + nbb[1]
nx = np.clip(nx, 0, N.shape[1] - 1); ny = np.clip(ny, 0, N.shape[0] - 1)
t = ndi.map_coordinates(tone, [ny, nx], order=1)
t = ndi.gaussian_filter(t, 2.0 * UP)
depth = np.where(leaf, D_DARK + (D_LIGHT - D_DARK) * t, 0.0)
px_mm = W / 45.0
depth = ndi.gaussian_filter(depth, 0.18 * px_mm)      # soft bevel at the leaf edge
wsoft = ndi.gaussian_filter(word.astype(float), 0.10 * px_mm)
depth = depth * (1 - wsoft)                           # wordmark stays at the bottle surface
# crop to the leaf box (+pad) so the patch is centred on the leaf, not on the art board (which holds the (R) mark)
ly_, lx_ = np.nonzero(leaf); pad = int(0.04 * (lx_.max() - lx_.min()))
x0, x1 = max(0, lx_.min() - pad), min(W, lx_.max() + pad + 1); y0, y1 = max(0, ly_.min() - pad), min(H, ly_.max() + pad + 1)
depth = depth[y0:y1, x0:x1]
leaf_h = ly_.max() - ly_.min() + 1
print('CROP', depth.shape[1], depth.shape[0], 'leaf_h', leaf_h, 'leaf_w', lx_.max() - lx_.min() + 1,
      'leaf box centre in crop (u,v)', round(((lx_.min() + lx_.max()) / 2 - x0) / depth.shape[1], 4), round(((ly_.min() + ly_.max()) / 2 - y0) / depth.shape[0], 4))
enc = np.clip(depth / DMAX_ENC * 255, 0, 255).astype(np.uint8)
Image.fromarray(enc).save(out_p)
pv = np.dstack([255 - enc] * 3).astype(np.uint8)
Image.fromarray(pv).save(prev_p)
print('px/mm', round(px_mm, 2), 'depth range', round(float(depth.max()), 3))
