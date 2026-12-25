"""usage: match_lut3.py src.mp4 ref.mp4 out.cube -- full tone-curve match: L by quantile mapping (shadows/mids/highlights
each land where the reference has them), a/b by quantile mapping too (saturation + hue balance) -> 33^3 LUT"""
import cv2, numpy as np, sys
def samp(f):
    c=cv2.VideoCapture(f); n=int(c.get(7)); L=[]
    for k in np.linspace(10,n-10,40).astype(int):
        c.set(1,k); ok,fr=c.read()
        if ok: L.append(cv2.cvtColor(fr,cv2.COLOR_BGR2LAB).astype(np.float32).reshape(-1,3)[::30])
    return np.vstack(L)
S=samp(sys.argv[1]); R=samp(sys.argv[2]); q=np.linspace(0.2,99.8,200)
maps=[]
for ch in range(3):
    xs=np.percentile(S[:,ch],q); ys=np.percentile(R[:,ch],q)
    xs,idx=np.unique(xs,return_index=True); ys=ys[idx]
    # extend linearly to the ends, smooth slight wiggles
    ys=np.convolve(np.pad(ys,3,mode='edge'),np.ones(7)/7,'valid')
    maps.append((xs,ys))
def apply(v,ch):
    xs,ys=maps[ch]; out=np.interp(v,xs,ys)
    lo=v<xs[0]; hi=v>xs[-1]; out[lo]=ys[0]+(v[lo]-xs[0]); out[hi]=ys[-1]+(v[hi]-xs[-1]); return out
N=33; g=np.linspace(0,1,N); b,gg,r=np.meshgrid(g,g,g,indexing='ij')
rgb=(np.stack([r,gg,b],-1).reshape(-1,1,3)*255).round().astype(np.uint8)
lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype(np.float32).reshape(-1,3)
for ch in range(3): lab[:,ch]=apply(lab[:,ch],ch)
out=cv2.cvtColor(np.clip(lab,0,255).round().astype(np.uint8).reshape(-1,1,3),cv2.COLOR_LAB2RGB).reshape(-1,3)/255.
with open(sys.argv[3],'w') as f:
    f.write('LUT_3D_SIZE 33\n'); [f.write('%.6f %.6f %.6f\n'%tuple(v)) for v in out]
print(sys.argv[1],'L pct',np.round(np.percentile(S[:,0],[5,50,95])),'->',np.round(np.percentile(R[:,0],[5,50,95])),' chroma std',np.round(S[:,1:].std(0),1),'->',np.round(R[:,1:].std(0),1))
