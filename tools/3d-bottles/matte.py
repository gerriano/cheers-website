import sys, os, glob, numpy as np
from PIL import Image, ImageFilter
import sys; RAW=sys.argv[1] if len(sys.argv)>1 else 'out/raw'; OUT=sys.argv[2] if len(sys.argv)>2 else 'out/renders'
os.makedirs(OUT+'/png',exist_ok=True); os.makedirs(OUT+'/webp',exist_ok=True); os.makedirs(OUT+'/studio',exist_ok=True)
def lin(x): x=x/255.0; return np.where(x<=0.04045,x/12.92,((x+0.055)/1.055)**2.4)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=0.0031308,x*12.92,1.055*x**(1/2.4)-0.055)*255
def matte(name):
    B=lin(np.array(Image.open(f'{RAW}/{name}_black.png').convert('RGB')).astype(np.float64))
    W=lin(np.array(Image.open(f'{RAW}/{name}_white.png').convert('RGB')).astype(np.float64))
    a=1-np.clip((W-B).mean(2),0,1)
    a[a<0.004]=0
    F=B/np.maximum(a,1e-4)[...,None]
    F=np.clip(F,0,1)
    out=np.dstack([srgb(F),a*255]).round().astype(np.uint8)
    out[a==0,:3]=0
    return Image.fromarray(out,'RGBA'), a
def shadow(a, strength=0.38):
    h,w=a.shape; ys,xs=np.where(a>0.2)
    if len(ys)==0: return np.zeros_like(a)
    bottom=ys.max(); sh=np.zeros_like(a)
    band=a[max(0,bottom-6):bottom+1]>0.2
    cols=np.where(band.any(0))[0]
    # contiguous runs = one bottle each
    runs=np.split(cols,np.where(np.diff(cols)>3)[0]+1)
    img=Image.new('L',(w,h),0)
    from PIL import ImageDraw
    d=ImageDraw.Draw(img)
    for r in runs:
        x0,x1=r.min(),r.max(); cx=(x0+x1)/2; rw=(x1-x0)/2*1.08; rh=max(4,rw*0.10)
        d.ellipse([cx-rw,bottom-rh*0.6,cx+rw,bottom+rh],fill=255)
    img=img.filter(ImageFilter.GaussianBlur(max(3,w/220)))
    return np.array(img)/255.0*strength
def studio(rgba,a,bg=(238,242,245)):
    h,w=a.shape
    base=np.ones((h,w,3))*lin(np.array(bg,float))
    # soft vertical gradient
    g=np.linspace(1.03,0.93,h)[:,None,None]; base=base*g
    base=base*(1-shadow(a)[...,None])
    F=lin(np.array(rgba)[...,:3].astype(float))
    comp=F*a[...,None]+base*(1-a[...,None])
    return Image.fromarray(srgb(comp).round().astype(np.uint8))
names=sorted(set(os.path.basename(p)[:-10] for p in glob.glob(f'{RAW}/*_black.png')))
for n in names:
    im,a=matte(n)
    bb=im.getbbox()
    im.save(f'{OUT}/png/{n}.png',optimize=True)
    im.save(f'{OUT}/webp/{n}.webp',quality=88,method=6)
    st=studio(im,a)
    st.save(f'{OUT}/studio/{n}.jpg',quality=90,optimize=True)
    print(n,im.size,bb)
