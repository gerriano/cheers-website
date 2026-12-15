import numpy as np, json, sys
from PIL import Image
import os; SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../src/assets/legacy/products/')
fs={'alk_b':'cheers-alkaline/dgr7ymhbs743pzcr4afx.png','alk_c':'cheers-alkaline/gmwpx1ox9qxdyzish3nq.png','alk_a':'cheers-alkaline/bxdusc7wwigffu9dijcm.png','alk_d':'cheers-alkaline/hwwcj6xyem6ihyozoyfj.png','nat_a':'cheers-natural/dbh9pkyq2hnuafndlett.png','nat_d':'cheers-natural/zkrhxitzxhg6v9wxg4cm.png','nat_c':'cheers-natural/lrqlnffoptpv82rxzuvl.png','nat_b':'cheers-natural/fc6f5uew5xdozxkakjuz.png'}
out={}
for k,f in fs.items():
    im=np.array(Image.open(SRC+f)).astype(float)
    a=im[:,:,3]; rgb=im[:,:,:3]
    mask=a>100
    ys=np.where(mask.any(1))[0]
    rows=[]
    for y in range(ys.min(),ys.max()+1):
        xs=np.where(mask[y])[0]
        if len(xs)==0: continue
        rows.append((y,xs.min(),xs.max()))
    rows=np.array(rows)
    cx=np.median((rows[:,1]+rows[:,2])/2)
    # cap detection: saturated red or teal near top
    mx=rgb.max(2); mn=rgb.min(2); sat=(mx-mn)/(mx+1e-6)
    capRows=[y for y in range(ys.min(),ys.min()+200) if (sat[y][mask[y]]>0.45).mean()>0.6]
    capColor=np.median(rgb[ys.min()+5:ys.min()+25, int(cx)-10:int(cx)+10].reshape(-1,3),0)
    out[k]=dict(cx=float(cx),top=int(ys.min()),bottom=int(ys.max()),capBottom=int(max(capRows)) if capRows else None,
      capColor=[int(c) for c in capColor],
      prof=[[int(y),float((r-l)/2)] for y,l,r in rows])
    print(k,'cx',cx,'top',ys.min(),'capBottom',out[k]['capBottom'],'cap',out[k]['capColor'])
json.dump(out,open('prof/profiles.json','w'))
