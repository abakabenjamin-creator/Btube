import sys, json, glob, cv2, numpy as np, mediapipe as mp
sys.path.insert(0,'/home/user/Btube/ahead/build'); from facecommon import landmarker
lm=landmarker(False); out={}
for f in sorted(glob.glob('frames/shot_*.jpg')):
    im=cv2.imread(f); r=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))
    k=int(f[-7:-4])
    if not r.face_landmarks: out[k]=None; continue
    Q=np.array([[p.x*im.shape[1],p.y*im.shape[0]] for p in r.face_landmarks[0]])
    l,rr,n=Q[33],Q[263],Q[1]; ratio=(n[0]-l[0])/(rr[0]-l[0]+1e-6)
    out[k]=dict(yaw=round(float(ratio),2),w=round(float(Q[:,0].max()-Q[:,0].min()),1),cx=round(float(Q[:,0].mean()),1))
json.dump(out,open('work/faces.json','w'))
