"""Side camera -> front camera: per-channel LAB mean/std transfer (from sampled frames), baked into a 33^3 .cube LUT."""
import cv2, numpy as np
def stats(f):
    c=cv2.VideoCapture(f); n=int(c.get(7)); L=[]
    for k in np.linspace(50,n-50,30).astype(int):
        c.set(1,k); ok,fr=c.read()
        if ok: L.append(cv2.cvtColor(fr,cv2.COLOR_BGR2LAB).astype(np.float32).reshape(-1,3)[::40])
    L=np.vstack(L); return L.mean(0),L.std(0)
mf,sf=stats('src/front.mp4'); ms,ss=stats('src/side.mp4')
N=33; g=np.linspace(0,1,N); b,gg,r=np.meshgrid(g,g,g,indexing='ij')     # cube order: r fastest
rgb=np.stack([r,gg,b],-1).reshape(-1,1,3).astype(np.float32)
lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB)           # float input: L 0..100, a/b -127..127
# stats were measured in 8-bit LAB (L*255/100, a+128, b+128); convert
k=np.array([100/255,1,1]); off=np.array([0,128,128])
mfs,sfs=mf*k-[0,128,128]*np.array([0,1,1]),sf*k; mss,sss=ms*k-[0,128,128]*np.array([0,1,1]),ss*k
x=lab.reshape(-1,3); y=(x-mss)*(sfs/sss)+mfs
out=cv2.cvtColor(y.reshape(-1,1,3).astype(np.float32),cv2.COLOR_LAB2RGB).reshape(-1,3).clip(0,1)
with open('work/side2front.cube','w') as fo:
    fo.write('TITLE "side to front"\nLUT_3D_SIZE 33\n')
    for v in out: fo.write('%.6f %.6f %.6f\n'%tuple(v))
print('front',np.round(mf,1),np.round(sf,1),'side',np.round(ms,1),np.round(ss,1))
