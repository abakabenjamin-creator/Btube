"""usage: match_lut2.py src.mp4 ref.mp4 out.cube  -- per-channel LAB mean/std transfer src->ref, baked as a 33^3 LUT"""
import cv2, numpy as np, sys
def stats(f):
    c=cv2.VideoCapture(f); n=int(c.get(7)); L=[]
    for k in np.linspace(10,n-10,30).astype(int):
        c.set(1,k); ok,fr=c.read()
        if ok: L.append(cv2.cvtColor(fr,cv2.COLOR_BGR2LAB).astype(np.float32).reshape(-1,3)[::40])
    L=np.vstack(L); return L.mean(0),L.std(0)
ms,ss=stats(sys.argv[1]); mr,sr=stats(sys.argv[2])
k=np.array([100/255,1,1]); o=np.array([0,128,128])
ms,ss,mr,sr=ms*k-o,ss*k,mr*k-o,sr*k
N=33; g=np.linspace(0,1,N); b,gg,r=np.meshgrid(g,g,g,indexing='ij')
x=cv2.cvtColor(np.stack([r,gg,b],-1).reshape(-1,1,3).astype(np.float32),cv2.COLOR_RGB2LAB).reshape(-1,3)
y=(x-ms)*(sr/ss)+mr
out=cv2.cvtColor(y.reshape(-1,1,3).astype(np.float32),cv2.COLOR_LAB2RGB).reshape(-1,3).clip(0,1)
with open(sys.argv[3],'w') as f:
    f.write('LUT_3D_SIZE 33\n'); [f.write('%.6f %.6f %.6f\n'%tuple(v)) for v in out]
print(sys.argv[1],'mean',np.round(ms,1),'->',np.round(mr,1),'std',np.round(ss,1),'->',np.round(sr,1))
