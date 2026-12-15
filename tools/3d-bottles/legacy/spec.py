import json, numpy as np
from PIL import Image
from scipy.ndimage import median_filter, gaussian_filter1d
P=json.load(open('prof/profiles.json'))
import os; SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../src/assets/legacy/products/')
fs={'alk_b':'cheers-alkaline/dgr7ymhbs743pzcr4afx.png','alk_c':'cheers-alkaline/gmwpx1ox9qxdyzish3nq.png','alk_a':'cheers-alkaline/bxdusc7wwigffu9dijcm.png','alk_d':'cheers-alkaline/hwwcj6xyem6ihyozoyfj.png','nat_a':'cheers-natural/dbh9pkyq2hnuafndlett.png','nat_d':'cheers-natural/zkrhxitzxhg6v9wxg4cm.png','nat_c':'cheers-natural/lrqlnffoptpv82rxzuvl.png','nat_b':'cheers-natural/fc6f5uew5xdozxkakjuz.png'}
# id: (ref key, ml, label key, label length mm, label height mm)
B={
 'alkaline-230':('alk_b',230,'alk230',171.9,33.0),
 'alkaline-330':('alk_c',330,'alk330',185.0,36.0),
 'alkaline-500':('alk_a',500,'alk500',200.0,42.0),
 'alkaline-1200':('alk_d',1200,'alk1200',262.0,60.0),
 'natural-220':('nat_a',220,'nat220',None,None),
 'natural-330':('nat_d',330,'nat330',191.0,35.0),
 'natural-600':('nat_c',600,'nat600',215.0,49.0),
 'natural-1500':('nat_b',1500,'nat1500',283.0,73.0),
}
OVERLAP=6.0
out={}
for bid,(rk,ml,lk,L,LH) in B.items():
    d=P[rk]; pr=np.array(d['prof'],float)
    ys=pr[:,0]; rs=pr[:,1]
    cap_bot=d['capBottom']
    # base: walk up from bottom until radius stops shrinking
    n=len(rs); i=n-1
    while i>n-60 and rs[i] < 0.985*rs[max(0,i-6):i].max(): i-=1
    base_row=ys[i]
    keep=ys<=base_row
    ys,rs=ys[keep],rs[keep]
    # smoothing (natural facets -> heavier)
    k=9 if rk.startswith('nat') else 5
    rs_s=median_filter(rs,size=k,mode='nearest'); rs_s=gaussian_filter1d(rs_s,1.5)
    # label logo center row from strongly saturated pixels
    im=np.array(Image.open(SRC+fs[rk]).convert('RGBA')).astype(float)
    rgb=im[:,:,:3]; a=im[:,:,3]; mx=rgb.max(2); mn=rgb.min(2); sat=(mx-mn)/(mx+1e-6)
    if rk.startswith('alk'): m=(sat>0.6)&(rgb[:,:,0]>150)&(rgb[:,:,1]<90)&(a>200)
    else: m=(sat>0.5)&(rgb[:,:,1]>rgb[:,:,0]+40)&(rgb[:,:,1]>=rgb[:,:,2])&(a>200)
    m[:cap_bot+10]=False
    rows=np.where(m.sum(1)>3)[0]
    logo_c=np.median(np.repeat(rows, m.sum(1)[rows]))
    r_logo=np.interp(logo_c,ys,rs_s)
    out[bid]=dict(ref=rk,ml=ml,label=lk,ys=ys,rs=rs_s,cap_bot=cap_bot,top=d['top'],base=base_row,logo_c=logo_c,r_logo=r_logo,L=L,LH=LH,cap_color=d['capColor'])
# scale: from label circumference where available
for bid,o in out.items():
    if o['L']:
        r_mm=(o['L']-OVERLAP)/(2*np.pi); o['s_label']=r_mm/o['r_logo']
    body=o['ys']>o['cap_bot']+3
    V=np.sum(np.pi*o['rs'][body]**2)
    o['s_vol']=(o['ml']*1000*1.06/V)**(1/3)
for bid,o in out.items():
    s=np.sqrt(o['s_label']*o['s_vol']) if o.get('s_label') else o['s_vol']
    o['s']=s
    body=o['ys']>o['cap_bot']+3
    V=np.sum(np.pi*(o['rs'][body]*s)**2)*s/1000
    print(f"{bid:14s} s_label={o.get('s_label',0):.4f} s_vol={o['s_vol']:.4f} -> brimful-ish vol {V:.0f}ml (nominal {o['ml']}), H={(o['base']-o['top'])*s:.0f}mm, D={o['rs'].max()*2*s:.1f}mm, capD={np.median(o['rs'][(o['ys']>o['top']+8)&(o['ys']<o['cap_bot']-4)])*2*s:.1f}mm")
# nat220 label size: scale nat330 label by circumference ratio
o=out['natural-220']; r_mm=o['r_logo']*o['s']; C=2*np.pi*r_mm
o['L']=C+OVERLAP; o['LH']=35.0*(o['L']/191.0)
print('nat220 label L,LH',o['L'],o['LH'])
spec={}
for bid,o in out.items():
    s=o['s']; base=o['base']
    y_mm=(base-o['ys'])*s; r_mm=o['rs']*s
    cap=y_mm>=(base-o['cap_bot'])*s
    body_pts=[[round(float(r),3),round(float(y),3)] for r,y in zip(r_mm[~cap][::-1],y_mm[~cap][::-1])]
    cap_r=float(np.median(r_mm[(o['ys']>o['top']+6)&(o['ys']<o['cap_bot']-3)]))
    spec[bid]=dict(family=bid.split('-')[0],ml=o['ml'],profile=body_pts,
        cap=dict(y0=round(float((base-o['cap_bot'])*s),2),y1=round(float((base-o['top'])*s),2),r=round(cap_r,2),color=o['cap_color']),
        label=dict(tex=f"label_{o['label']}.png",length=round(float(o['L']),1),height=round(float(o['LH']),1),
                   center_y=round(float((base-o['logo_c'])*s),2)))
json.dump(spec,open('www/spec.json','w'))
