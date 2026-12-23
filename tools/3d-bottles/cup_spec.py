# Cup profiles (outer surface, mm) from the measured sizes: height / bottom diameter / top diameter 73 (flange),
# lid seal ring 66-73 mm (Supernova lid sheets). Wall shape and mould detail from the reference videos.
import json, numpy as np, sys
def prof(H, rb, steps):
    pts = [[rb - 2.2, 0.0], [rb - 0.9, 0.35], [rb - 0.2, 1.2], [rb, 2.4]]  # heel (rounded, 2.4 mm)
    pts += steps
    pts += [[33.35, H - 0.6]]
    return pts
cups = {
  'cup-120': dict(ml=120, H=45.0, rb=25.0, steps=[[25.7, 4.0], [29.6, 22.0], [32.5, 38.4], [32.6, 39.6], [33.2, 40.4], [33.3, 43.2]],
                  mould=dict(type='flutes', n=18, depth=1.15, y=[4.2, 38.6], arch=True),
                  base=dict(foot=0.16, step=0.9, dome=0.5, groove_u=0.58)),
  'cup-150': dict(ml=150, H=58.0, rb=26.0, steps=[[26.4, 4.0], [28.8, 20.0], [32.4, 51.2], [33.0, 52.4], [33.3, 56.4]],
                  mould=dict(type='panels', n=14, depth=0.9, y=[4.0, 21.0], arch=True),
                  base=dict(foot=0.15, step=1.4, dome=0.7, groove_u=0.58)),
  'cup-220': dict(ml=220, H=95.0, rb=21.0, steps=[[21.25, 4.0], [21.7, 6.5], [27.6, 46.0], [32.6, 85.6], [33.1, 86.6], [33.3, 93.6]],
                  mould=dict(type='helix', n=56, depth=0.45, y=[7.5, 85.0], angle_deg=38),
                  base=dict(foot=0.17, step=1.6, dome=0.6, groove_u=0.62), lug=dict(phi=1.2, y=3.4, w=4.4, h=2.6, d=0.8)),
}
wall = 0.35
out = {}
for k, c in cups.items():
    p = prof(c['H'], c['rb'], c['steps'])
    ys = np.linspace(0.6, c['H'] - 0.6, 4000)
    r = np.interp(ys, [q[1] for q in p], [q[0] for q in p]) - wall
    # flutes / panels take a little volume: mean depth over the zone ~ depth*2/3 on the covered fraction
    md = c['mould']; loss = np.zeros_like(ys)
    z = (ys > md['y'][0]) & (ys < md['y'][1])
    if md['type'] in ('flutes', 'panels'): loss[z] = -md['depth'] * 2 / 3 * 0.85
    if md['type'] == 'helix': loss[z] = -md['depth'] * 0.35
    re = r - loss
    area = np.pi * re ** 2
    vol = np.concatenate([[0], np.cumsum((area[1:] + area[:-1]) / 2 * np.diff(ys))]) / 1000 + 0  # ml from y=0.6
    B = c['base']; Re = c['rb'] - 2.2
    uu = np.linspace(0, 1, 400); u0 = 1 - B['foot']
    step_ = B['step'] * np.clip((u0 + 0.06 - uu) / 0.06, 0, 1) ** 2 * (3 - 2 * np.clip((u0 + 0.06 - uu) / 0.06, 0, 1))
    bh = step_ + B['dome'] * np.clip(1 - (uu / u0) ** 2, 0, 1) ** 2
    bvol = np.trapezoid(np.maximum(bh + wall - 0.6, 0) * 2 * np.pi * uu * Re * Re, uu) / 1000
    vol = vol - bvol
    brim = vol[-1]
    fy = float(np.interp(c['ml'], vol, ys))
    print(k, 'brimful %.1f ml' % brim, 'fill for %d ml at y=%.1f (headspace %.1f mm)' % (c['ml'], fy, c['H'] - fy))
    out[k] = dict(family='cup', ml=c['ml'], source='sizes table (Dec 2026) + reference videos; lid: Supernova sheets',
                  height=c['H'], profile=p, flange=dict(r_in=33.0, r_out=36.5, t=0.6), fill_y=round(fy, 2),
                  mould=md, base=c['base'], lug=c.get('lug'), lid=dict(tex=f'lid_{c["ml"]}.png', size=104.0, r_cut=39.25, tab_r=15.0, tip=49.3))
json.dump(out, open(sys.argv[1], 'w'), indent=1)
