"""Build spec.json v2 from technical-drawing traces (trace/td_trace.json).
Drawing-based: alk230, alk500, alk1200, nat220, nat600, nat1500, glass350.
Approximated: alk330 (from alk500), nat330 (from nat600).
"""
import json, math, sys
import numpy as np
from scipy.ndimage import median_filter, gaussian_filter1d

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
T = json.load(open(f'{ROOT}/trace/td_trace.json'))
OLD = json.load(open(f'{ROOT}/www/spec_v1.json'))
STEP = 0.25


def tr(name):
    t = T[name]
    return np.array(t['y']), np.array(t['r'])


def clean(y, r, med=7, tol=0.6):
    rs = median_filter(r, size=med, mode='nearest')
    out = np.where(np.abs(r - rs) > tol, rs, r)
    return out


def on_grid(y, r, y1):
    g = np.arange(0, y1 + 1e-6, STEP)
    return g, np.interp(g, y, r)


def finish_neck(g, r, y_neck0, ringB, neck_r):
    """straight neck of radius neck_r from y_neck0 to ringB, blended into shoulder"""
    r = r.copy()
    m = g >= y_neck0
    r[m] = neck_r
    # blend 2 mm below
    b = (g > y_neck0 - 2.5) & (g < y_neck0)
    r[b] = np.maximum(r[b], neck_r)
    return r[g <= ringB + 1e-6], g[g <= ringB + 1e-6]


def smooth(r, s=0.6):
    return gaussian_filter1d(r, s / STEP, mode='nearest')


def base_round(g, r, rc=3.0):
    """round the base corner: radius rc"""
    r = r.copy()
    R = r[int(round(rc * 2 / STEP))]
    for i, y in enumerate(g):
        if y < rc:
            r[i] = R - rc + math.sqrt(max(0, rc * rc - (rc - y) ** 2))
    return r


def volume(prof, y1, wall=0.45, base=1.5):
    v = 0.0
    for (ra, ya), (rb, yb) in zip(prof[:-1], prof[1:]):
        if ya < base or yb > y1:
            continue
        rr = max(0, (ra + rb) / 2 - wall)
        v += math.pi * rr * rr * (yb - ya)
    return v / 1000.0  # ml


def fill_for(prof, ml, wall=0.45, base=1.5, frac=1.0):
    acc = 0.0
    for (ra, ya), (rb, yb) in zip(prof[:-1], prof[1:]):
        if ya < base:
            continue
        rr = max(0, (ra + rb) / 2 - wall)
        acc += math.pi * rr * rr * (yb - ya) / 1000.0
        if acc >= ml * frac:
            return yb
    return prof[-1][1]


spec = {}

# ---------------- alkaline ----------------
def alk_two(mid, left, ycut, ytop):
    ym, rm = tr(mid); yl, rl = tr(left)
    g = np.arange(0, ytop + 1e-6, STEP)
    rm = np.interp(g, ym, clean(ym, rm, 9, 0.5)); rl = np.interp(g, yl, clean(yl, rl, 9, 0.5))
    ref = (g > 20) & (g < ycut - 10)
    off = float(np.median(rl[ref] - rm[ref]))
    rl2 = rl - off
    rm = np.where(rm < rl2 - 1.0, rl2, rm)          # dropouts in one view
    r = np.where(g < ycut, np.minimum(rm, rl2), rl2)
    return g, r, off


# alk230 (dimensioned purple view)
y, r = tr('alk230'); r = clean(y, r, 9, 0.5)
g, rr = on_grid(y, r, 149.2)
rr, g = finish_neck(g, rr, 132.0, 136.3, 13.9)
rr = base_round(g, smooth(rr, 0.4), 2.5)
alk230 = dict(profile=rr, g=g, ringB=136.3, H=149.2, neck_r=13.9, ring_r=16.25,
              band=(80.3, 108.3), panels=(4.8, 60.0), rib_top=70.0, flute=(114.0, 131.0), waist=60.0)

# alk500
g, rr, off = alk_two('alk500', 'alk500l', 172.0, 217.0)
rr, g = finish_neck(g, rr, 200.0, 204.1, 13.9)
rr = base_round(g, smooth(rr, 0.4), 3.0)
alk500 = dict(profile=rr, g=g, ringB=204.1, H=217.0, neck_r=13.9, ring_r=16.25,
              band=(130.0, 170.0), panels=(8.0, 106.0), rib_top=124.0, flute=(176.0, 198.0), waist=108.0)
print('alk500 left-mid offset', round(off, 2))

# alk1200
g, rr, off = alk_two('alk1200', 'alk1200l', 238.0, 290.0)
rr, g = finish_neck(g, rr, 273.0, 277.1, 13.9)
rr = base_round(g, smooth(rr, 0.4), 3.5)
alk1200 = dict(profile=rr, g=g, ringB=277.1, H=290.0, neck_r=13.9, ring_r=16.25,
               band=(164.0, 234.0), panels=(19.0, 124.0), rib_top=150.0, flute=(240.0, 270.0), waist=128.0)
print('alk1200 left-mid offset', round(off, 2))

# ---------------- natural ----------------
# nat220: side view (a) for body/grip, front view (b) for base corner and shoulder
ya, ra = tr('nat220a'); yb, rb = tr('nat220')
g = np.arange(0, 145 + 1e-6, STEP)
ra = np.interp(g, ya, clean(ya, ra, 9, 0.5)); rb = np.interp(g, yb, clean(yb, rb, 9, 0.5))
rr = np.where(g < 10, np.minimum(ra, rb), np.where(g < 105, ra, rb))
rr, g = finish_neck(g, rr, 126.5, 132.4, 14.05)
rr = base_round(g, smooth(rr, 0.4), 3.0)
nat220 = dict(profile=rr, g=g, ringB=132.4, H=145.0, neck_r=14.05, ring_r=16.5,
              band=(64.7, 93.6), grip=(14.5, 58.0), shoulder=(104.0, 126.5), feet_h=6.0)

# nat600: front view (b) except grip zone from side view (a), heavily smoothed (noisy scan)
yb, rb = tr('nat600'); ya, ra = tr('nat600a')
g = np.arange(0, 220.2 + 1e-6, STEP)
rb = np.interp(g, yb, clean(yb, rb, 9, 0.5))
ra = np.interp(g, ya, median_filter(clean(ya, ra, 9, 0.5), size=31, mode='nearest'))
gz = (g >= 22.0) & (g < 84.5)
rr = rb.copy(); rr[gz] = np.maximum(rb[gz], ra[gz])
rr, g = finish_neck(g, rr, 202.1, 207.6, 14.05)
rr = base_round(g, smooth(rr, 0.4), 4.0)
nat600 = dict(profile=rr, g=g, ringB=207.6, H=220.2, neck_r=14.05, ring_r=16.5,
              band=(86.5, 136.5), grip=(20.6, 86.5), shoulder=(140.0, 202.1), feet_h=9.4)

# nat1500: panel-centred view (side silhouette = non-recessed)
y, r = tr('nat1500b'); r = clean(y, r, 9, 0.5)
g, rr = on_grid(y, r, 309.0)
rr, g = finish_neck(g, rr, 290.9, 296.4, 14.05)
rr = base_round(g, smooth(rr, 0.4), 5.0)
nat1500 = dict(profile=rr, g=g, ringB=296.4, H=309.0, neck_r=14.05, ring_r=16.5,
               band=(133.0, 203.0), grip=(32.0, 133.0), shoulder=(206.0, 290.9), feet_h=10.0)


# ---------------- approximations (no drawing) ----------------
def derive(src, D_target, ml_brim, finish_h, nominal):
    """scale body of a drawn bottle radially to D_target and axially to hit brimful volume;
    finish (neck above ringB - 6) keeps its absolute size."""
    g, r = src['g'], src['profile']
    sr = D_target / (2 * r.max())
    prof = [[float(a), float(b)] for a, b in zip(r, g)]
    lo, hi = 0.5, 1.5
    for _ in range(50):
        sy = (lo + hi) / 2
        p = [[a * sr, b * sy] for a, b in prof]
        v = volume(p, p[-1][1])
        lo, hi = (sy, hi) if v < ml_brim else (lo, sy)
    out = dict(src)
    gg = np.arange(0, g[-1] * sy + 1e-6, STEP)
    rrr = np.interp(gg, g * sy, r * sr)
    # restore neck radius (finish does not scale)
    neck0 = (src['ringB'] - (src['ringB'] - 0)) if False else None
    out.update(profile=rrr, g=gg, ringB=float(gg[-1]), H=float(gg[-1] + finish_h), sy=sy, sr=sr)
    for k in ('band', 'panels', 'grip', 'shoulder', 'flute'):
        if k in src:
            out[k] = tuple(v * sy for v in src[k])
    for k in ('rib_top', 'waist', 'feet_h'):
        if k in src:
            out[k] = src[k] * sy
    # neck: keep absolute neck radius on the top 5 mm
    m = gg > gg[-1] - 5.0
    rrr[m] = src['neck_r']
    out['profile'] = rrr
    return out


# label circumference: L = 2*pi*r + 6  ->  alk330 r=28.49 (D 57.0), nat330 r=29.44 (D 58.9)
# alk330: drawing "Botol new cheers 330 ml" Duta Perkasa 2018 (shaded silhouette view)
y, r = tr('alk330'); r = clean(y, r, 9, 0.5)
g, rr = on_grid(y, r, 180.0)
rr, g = finish_neck(g, rr, 158.5, 167.1, 13.9)   # finish = alkaline-500 master (same cap)
rr = base_round(g, smooth(rr, 0.4), 3.0)
alk330 = dict(profile=rr, g=g, ringB=167.1, H=180.0, neck_r=13.9, ring_r=16.25,
              band=(93.9, 128.8), panels=(13.2, 73.0), rib_top=93.0, flute=(131.0, 157.0), waist=74.0)
# nat330: drawing "Bottle Cheers 330ml (2)" Duta Perkasa 2018 (shaded silhouette view)
y, r = tr('nat330'); r = clean(y, r, 9, 0.5)
g, rr = on_grid(y, r, 181.0)
rr = rr * (56.0 / (2 * float(np.max(rr[(g > 6) & (g < 14)]))))   # drawing: base dia 56
rr, g = finish_neck(g, rr, 156.3, 168.4, 14.05)   # finish = natural-600 master (same cap)
rr = base_round(g, smooth(rr, 0.4), 3.0)
nat330 = dict(profile=rr, g=g, ringB=168.4, H=181.0, neck_r=14.05, ring_r=16.5,
              band=(77.6, 110.8), grip=(8.0, 77.6), shoulder=(115.3, 156.3), feet_h=6.0)

# ---------------- glass ----------------
y, r = tr('glass'); r = clean(y, r, 13, 0.5)
g, rr = on_grid(y, r, 225.5)
# the tracer caught the FILL POINT dimension line at y 194-201 (false 1.2 mm bulge right at the
# water line): bridge it with a monotone cubic through the clean neck on both sides
from scipy.interpolate import PchipInterpolator
keep = (g < 189.5) | (g > 204.0)
rr = PchipInterpolator(g[keep], rr[keep])(g)
# trace reads small in the neck vs the drawing dims (o27.9 at fill point y195, o25.4 at y223.8):
# blend a correction in above the shoulder so those two diameters are met
dlt = np.interp(g, [195.0, 223.8], [13.95 - np.interp(195.0, g, rr), 12.70 - np.interp(223.8, g, rr)])
w = np.clip((g - 150.0) / 40.0, 0, 1); w = w * w * (3 - 2 * w)
rr = rr + dlt * w
rr = smooth(rr, 0.8)
# body: remove trace ripple (0.02-0.04 mm, shows as rings in reflections); fade in/out near heel and finish
rs_ = gaussian_filter1d(rr, 2.0 / STEP, mode='nearest')
wb = np.clip((g - 12.0) / 6.0, 0, 1) * np.clip((218.0 - g) / 6.0, 0, 1)
print('glass ripple removed: max', round(float(np.max(np.abs(rr - rs_)[wb > 0])), 3), 'mm')
rr = rr * (1 - wb) + rs_ * wb
rr = base_round(g, rr, 4.0)
print('glass neck r@195', round(float(np.interp(195, g, rr)), 2), 'r@223.8', round(float(np.interp(223.8, g, rr)), 2),
      'max rise 150-223:', round(float(np.max(np.diff(rr[(g > 150) & (g < 223)]))), 4))
glass = dict(profile=rr, g=g)


# ---------------- assemble ----------------
LABEL_SRC = {  # print files replaced since v1: (length, height) in mm incl. overlap
    'natural-600': ('label_nat600.png', 220.0, 49.0),   # proof 2605-187 (May 2026), 300 dpi
}


def label_fit(old_label, r_band, band, name):
    """labels are applied at true print size; any length beyond the circumference is the glue overlap"""
    tex, L0, H0 = old_label['tex'], old_label['length'], old_label['height']
    if name in LABEL_SRC:
        tex, L0, H0 = LABEL_SRC[name]
    C = 2 * math.pi * r_band
    print(f"  label {name}: print {L0}x{H0} mm, band circumference {C:.1f} -> overlap {L0 - C:+.1f} mm; "
          f"label height {H0} vs band {band[1]-band[0]:.1f} mm")
    return dict(tex=tex, length=L0, height=H0,
                center_y=round((band[0] + band[1]) / 2, 2), print_length=L0, print_height=H0, scale=1.0)


def pet(sid, fam, ml, d, source, mould):
    if fam == 'alkaline':
        # the traced silhouette carries ripples from the horizontal ribs (up to ~1 mm); the ribs are added
        # procedurally, so smooth the profile in the rib/panel zone (otherwise the smooth panel floors look dented)
        g_, r_ = np.asarray(d['g'], float), np.asarray(d['profile'], float)
        rs = gaussian_filter1d(r_, 3.0 / STEP, mode='nearest')
        w = np.clip((g_ - 3.0) / 3.0, 0, 1) * np.clip((d['rib_top'] + 4.0 - g_) / 4.0, 0, 1)
        d = dict(d, profile=r_ * (1 - w) + rs * w)
    prof = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(d['profile'], d['g'])]
    ringB = d['ringB']; ring_t = 1.6
    cap_y0 = ringB + ring_t + 2.4          # tamper band (2.2 mm) sits just above the support ring
    cap_y1 = d['H'] + 1.2                  # cap top wall above the finish lip
    capR = 15.4
    gb = d['g']; rb = d['profile']
    band = d['band']
    m = (gb > band[0] + 2) & (gb < band[1] - 2)
    r_band = float(np.median(rb[m]))
    lab = label_fit(OLD[sid]['label'], r_band, band, sid)
    if fam == 'alkaline':
        fill = ringB - 4.8                 # drawing: filling level 4.8 below the support ring
    else:
        fill = min(fill_for(prof, ml), ringB - 5.0)
    v = volume(prof, ringB)
    vf = volume(prof, fill)
    print(f"{sid:14s} H {d['H']:.1f}  D {2*max(p[0] for p in prof):.1f}  brim~{v:.0f} ml  fill@{fill:.1f} ({vf:.0f} ml)  {source}")
    return dict(family=fam, ml=ml, source=source, height=round(d['H'], 2),
                profile=prof,
                finish=dict(ring_y0=round(ringB, 2), ring_y1=round(ringB + ring_t, 2), ring_r=d['ring_r'], neck_r=d['neck_r']),
                cap=dict(y0=round(cap_y0, 2), y1=round(cap_y1, 2), r=capR, color=OLD[sid]['cap']['color']),
                fill_y=round(fill, 2), label=lab, mould=mould)


def alk_mould(d):
    return dict(panels=6, panel_y=[round(d['panels'][0], 2), round(d['panels'][1], 2)],
                panel_w=[0.38, 0.13], rib_top=round(d['rib_top'], 2), flute=[round(v, 2) for v in d['flute']],
                band=[round(v, 2) for v in d['band']], feet=10, feet_h=4.5)


def nat_mould(d, extra=None):
    g0, g1 = d['grip']
    s0, s1 = d['shoulder']
    return dict(grip=[round(g0, 2), round(g1, 2)], shoulder=[round(s0, 2), round(s1, 2)],
                band=[round(v, 2) for v in d['band']], feet=5, feet_h=round(d['feet_h'], 2),
                panel=dict(y=[round(g0 + 0.12 * (g1 - g0), 2), round(g0 + 0.86 * (g1 - g0), 2)],
                           half_angle=[0.50, 0.95], depth=1.3), **(extra or {}))


spec['alkaline-230'] = pet('alkaline-230', 'alkaline', 230, alk230, 'drawing FJSH-260721-220ml-A2', alk_mould(alk230))
spec['alkaline-330'] = pet('alkaline-330', 'alkaline', 330, alk330, 'drawing Botol new cheers 330 ml, Duta Perkasa 2018', alk_mould(alk330))
spec['alkaline-500'] = pet('alkaline-500', 'alkaline', 500, alk500, 'drawing BT.500mL (2021)', alk_mould(alk500))
spec['alkaline-1200'] = pet('alkaline-1200', 'alkaline', 1200, alk1200, 'drawing BT.1200mL (2021)', alk_mould(alk1200))
spec['natural-220'] = pet('natural-220', 'natural', 220, nat220, 'drawing natural 220 (2026)', nat_mould(nat220))
m330 = nat_mould(nat330, dict(
    sh_groups=3, sh_w=0.95, sh_frac=[0.32, 0.60, 0.88], sh_drop=4.5,
    gr_w=0.55, zigzag=dict(rows=[83.3, 94.0, 102.5], amp=4.0)))
m330['panel'] = dict(y=[22.9, 63.3], half_angle=[0.60, 1.0], depth=1.2)
spec['natural-330'] = pet('natural-330', 'natural', 330, nat330, 'drawing Bottle Cheers 330ml (2), Duta Perkasa 2018', m330)
spec['natural-600'] = pet('natural-600', 'natural', 600, nat600, 'drawing BS-C0494-002-00C (2026)', nat_mould(nat600))
spec['natural-1500'] = pet('natural-1500', 'natural', 1500, nat1500, 'drawing natural 1500 (2026)', nat_mould(nat1500))

gp = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(glass['profile'], glass['g'])]
spec['glass-350'] = dict(family='glass', ml=350, source='drawing S-104-F (Muliaglass mould 15053)', height=240.0,
                         profile=gp, finish=dict(neck_r=12.7),
                         cap=dict(y0=226.2, y1=241.0, r=14.6, color=OLD['glass-350']['cap']['color']),
                         fill_y=195.0, label=None,
                         emblem=dict(height_tex='emblem_glass_height.png', width=51.2, aspect=round(900/1704, 4), center_y=107.8, dmax=0.6,
                                     note='leaf 25 mm tall, box 95.3-120.3 mm (drawing); depth map: dark-green areas 0.5 mm, light-green 0.2 mm, wordmark flush',
                                     tint_tex='emblem_glass_tint.png'),
                         print=dict(tex='print_glass.png', width=57.35, height=58.12, center_y=62.88, x_offset=0.09, raise_mm=0.08,
                                    note='ACL print on the back, artwork sheet (2026); content 34.9-91.0 mm, 55.4 mm wide'),
                         base=dict(push_up=4.5, ring_d=45.0, normal_tex='base_glass_normal.png', half_size=32.0,
                                   note='drawing bottom view: push-up 4.5 mm inside the o45 bearing ring, crescent stippling, 15053 / A / mfr mark / year box'))
print('glass brim~', round(volume(gp, 225.5, 3.0, 7.0)), 'ml (inner, wall 3 mm assumed)')

json.dump(spec, open(f'{ROOT}/www/spec.json', 'w'), indent=1)
