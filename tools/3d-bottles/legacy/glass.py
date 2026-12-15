import json,numpy as np
from PIL import Image
from scipy.ndimage import median_filter, gaussian_filter1d
im=np.array(Image.open('glass_outline.png').convert('RGB')).astype(int)
r,g,b=im[...,0],im[...,1],im[...,2]
st=(abs(r-120)<40)&(abs(g-145)<40)&(abs(b-205)<35)&(b-r>55)
st[:,320:]=False
s=0.25; TOP=44; CAPB=82; BASE=986
ys=np.arange(CAPB,BASE); hw=[]
for y in ys:
    xs=np.where(st[y])[0]
    hw.append((xs.max()-xs.min()+1)/2-1.5 if len(xs)>=2 else np.nan)
hw=np.array(hw); ok=~np.isnan(hw); hw=np.interp(ys,ys[ok],hw[ok])
hw=gaussian_filter1d(median_filter(hw,9),1.2)
y_mm=(BASE-ys)*s; r_mm=hw*s
# lip below cap: neck finish radius ~13.3mm (28mm ROPP); clamp top region
r_mm[y_mm>(BASE-CAPB)*s-6]=np.minimum(r_mm[y_mm>(BASE-CAPB)*s-6],13.6)
prof=[[round(float(a),3),round(float(c),3)] for a,c in zip(r_mm[::-1],y_mm[::-1])]
# base chamfer
prof[0][0]=max(prof[0][0]-2.5,0)
sp=json.load(open('www/spec.json'))
sp['glass-350']=dict(family='glass',ml=350,profile=prof,
  cap=dict(y0=round((BASE-CAPB)*s-4,2),y1=round((BASE-TOP)*s,2),r=14.0,color=[200,203,208]),
  label=None, emblem=dict(tex='emblem_glass.png',width=50.0,center_y=round((BASE-555)*s,2)))
json.dump(sp,open('www/spec.json','w'))
print('H',(BASE-TOP)*s,'D',r_mm.max()*2,'emblem y',(BASE-555)*s)
