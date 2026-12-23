# Cup profiles (outer surface, mm). Sizes: QC standard "Standar Spesifikasi Gelas Cup" (PT Atlantic Biruraya, rev 0,
# Apr 2023; mailed 30 Apr 2024): inner (opening) diameter 64.5-65, outer (flange) 73.5, lip 0.55/0.65 mm, minimum volume
# = nominal; heights and bottom diameters from the sizes table (Dec 2026). Wall shape and mould detail from the videos.
import json, numpy as np, sys
def prof(H, rb, steps, top_r, lip):
    pts = [[rb - 2.2, 0.0], [rb - 0.9, 0.35], [rb - 0.2, 1.2], [rb, 2.4]]  # heel (rounded, 2.4 mm)
    pts += steps
    pts += [[top_r, H - lip]]
    return pts
cups = {
  'cup-120': dict(ml=120, H=45.0, rb=25.0, d_in=64.5, d_out=73.5, lip=0.55, steps=[[25.8, 4.0], [30.2, 20.0], [32.3, 34.0], [32.6, 40.0], [32.6, 43.6]],
                  mould=dict(type='flutes', n=18, depth=1.15, y=[4.2, 38.6], arch=True),
                  base=dict(foot=0.16, step=0.9, dome=0.5, groove_u=0.58)),
  'cup-150': dict(ml=150, H=58.0, rb=26.0, d_in=64.5, d_out=73.5, lip=0.55, steps=[[26.5, 4.0], [29.2, 20.0], [32.0, 48.0], [32.3, 51.6], [32.7, 52.6], [32.65, 57.0]],
                  mould=dict(type='panels', n=14, depth=0.9, y=[4.0, 21.0], arch=True),
                  base=dict(foot=0.15, step=1.4, dome=0.7, groove_u=0.58)),
  'cup-220': dict(ml=220, H=95.0, rb=21.0, d_in=65.0, d_out=73.5, lip=0.65, steps=[[21.3, 4.0], [21.8, 6.5], [28.0, 46.0], [32.0, 84.6], [32.8, 86.0], [32.85, 94.0]],
                  mould=dict(type='helix', n=56, depth=0.45, y=[7.5, 85.0], angle_deg=38),
                  base=dict(foot=0.17, step=1.6, dome=0.6, groove_u=0.62), lug=dict(phi=1.2, y=3.4, w=4.4, h=2.6, d=0.8)),
}
wall = 0.35
out = {}
for k, c in cups.items():
    p = prof(c['H'], c['rb'], c['steps'], c['d_in'] / 2 + wall, c['lip'])
    ys = np.linspace(0.6, c['H'] - c['lip'], 4000)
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
                  height=c['H'], profile=p, flange=dict(r_in=c['d_in'] / 2, r_out=c['d_out'] / 2, t=c['lip']), fill_y=round(fy, 2),
                  mould=md, base=c['base'], lug=c.get('lug'), lid=dict(tex=f'lid_{c["ml"]}.png', size=92.0, off=5.0, r_cut=39.25, tab_r=15.0, tip=49.3))
json.dump(out, open(sys.argv[1], 'w'), indent=1)
