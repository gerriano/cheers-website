"""Trace bottle silhouettes from technical drawing rasters.
Usage: python3 -I trace_td.py <td_dir> <out_dir>
Per-view config: rough crop box (fraction of page), orientation, true height mm.
Radius per station = min(distance to upper edge, distance to lower edge) from the axis,
so dimension/leader lines that touch one side only are ignored; then a median filter.
"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import median_filter, binary_opening

TD, OUT = sys.argv[1], sys.argv[2]

# box in thumbnail coords (portrait thumb width 1000 / landscape 1400), orient: 'L' = neck left (horizontal), 'U' = neck up
VIEWS = {
  'nat220':  dict(src='nat220-1.png', thumb=1000, box=(150, 690, 640, 886), orient='L', H=145.0, thr=150),
  'nat220a': dict(src='nat220-1.png', thumb=1000, box=(155, 1022, 625, 1203), orient='L', H=145.0, thr=150),
  'nat600':  dict(src='nat600-1.png', thumb=1000, box=(165, 1040, 735, 1245), orient='L', H=220.2, thr=150),
  'nat600a': dict(src='nat600-1.png', thumb=1000, box=(170, 662, 735, 852), orient='L', H=220.2, thr=150),
  'nat1500': dict(src='nat1500-1.png', thumb=1000, box=(108, 884, 745, 1082), orient='L', H=309.0, thr=150),
  'nat1500b':dict(src='nat1500-1.png', thumb=1000, box=(105, 497, 745, 697), orient='L', H=309.0, thr=150),
  'alk230':  dict(src='alk230-1.png', thumb=1000, box=(185, 675, 680, 856), orient='L', H=149.2, thr=235),
  'alk230b': dict(src='alk230-1.png', thumb=1000, box=(160, 1060, 735, 1240), orient='L', H=149.2, thr=150),
  'alk1200': dict(src='alk1200_400-1.png', thumb=1400, box=(493, 52, 692, 742), orient='U', H=290.0, thr=150, scale=7.874),
  'alk1200l':dict(src='alk1200_400-1.png', thumb=1400, box=(95, 52, 297, 742), orient='U', H=290.0, thr=150, scale=7.874),
  'alk500':  dict(src='alk500_400-1.png', thumb=1400, box=(486, 86, 642, 606), orient='U', H=217.0, thr=150, scale=7.874),
  'alk500l': dict(src='alk500_400-1.png', thumb=1400, box=(100, 86, 262, 606), orient='U', H=217.0, thr=150, scale=7.874),
  'nat330':  dict(src='nat330-1.png', thumb=1000, box=(205, 112, 448, 803), orient='U', H=181.0, thr=235, med=21, open=7),
  'alk330':  dict(src='alk330-1.png', thumb=1000, box=(200, 92, 438, 805), orient='U', H=180.0, thr=235, med=21, open=7),
  'glass':   dict(src='glass350-1.png', thumb=1000, box=(243, 60, 484, 892), orient='U', H=240.0, thr=150),
}

res = {}
for name, v in VIEWS.items():
    im = Image.open(f"{TD}/{v['src']}").convert('RGB')
    f = im.width / v['thumb']
    box = tuple(int(round(c * f)) for c in v['box'])
    crop = im.crop(box)
    a = np.asarray(crop).astype(np.int16)
    g = a.min(axis=2)
    fg = g < v['thr']
    if v.get('open'):
        k = v['open']; fg = binary_opening(fg, structure=np.ones((k, k), bool))
    if v['orient'] == 'U':          # make axis horizontal, neck left
        fg = np.rot90(fg, 1)        # top of image -> left
    h, w = fg.shape
    top = np.full(w, -1); bot = np.full(w, -1)
    for x in range(w):
        ys = np.nonzero(fg[:, x])[0]
        if len(ys):
            top[x], bot[x] = ys[0], ys[-1]
    valid = (top >= 0) & ((bot - top) > 6)
    c = (top + bot) / 2.0
    # axis: median centre over the widest 60% of stations
    span = np.where(valid, bot - top, 0)
    big = span > np.percentile(span[valid], 40)
    axis = float(np.median(c[big]))
    rt = np.where(valid, axis - top, 0.0)
    rb = np.where(valid, bot - axis, 0.0)
    side = v.get('side', 'min')
    r = rt if side == 'top' else rb if side == 'bot' else np.minimum(rt, rb)
    r = np.clip(r, 0, None)
    r = median_filter(r, size=v.get('med', 9), mode='nearest')
    ok = np.nonzero(r > 4)[0]
    x0, x1 = int(ok[0]), int(ok[-1])
    scale = v.get('scale') or (x1 - x0) / v['H']        # px per mm
    # stations: y measured from base (base = x1)
    ys = np.arange(0, v['H'] + 1e-6, 0.5)
    xs = x1 - ys * scale
    rr = np.interp(xs, np.arange(w), r) / scale
    res[name] = dict(scale=scale, axis=axis, x0=x0, x1=x1, y=ys.tolist(), r=rr.round(3).tolist())
    # overlay
    rgb = np.stack([np.where(fg, 0, 255)] * 3, axis=-1).astype(np.uint8)
    ov = Image.fromarray(rgb); d = ImageDraw.Draw(ov)
    pts_t = [(x, axis - r[x]) for x in range(x0, x1 + 1)]
    pts_b = [(x, axis + r[x]) for x in range(x0, x1 + 1)]
    d.line(pts_t, fill=(255, 0, 0), width=2); d.line(pts_b, fill=(255, 0, 0), width=2)
    d.line([(0, axis), (w, axis)], fill=(0, 160, 255), width=1)
    ov.save(f"{OUT}/ov_{name}.png")
    D = 2 * max(rr)
    print(f"{name:9s} scale {scale:.3f}px/mm  maxD {D:.1f}  px-len {x1-x0}")

json.dump(res, open(f"{OUT}/td_trace.json", 'w'))
