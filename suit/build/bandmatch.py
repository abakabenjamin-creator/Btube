"""Skin texture match at 6 detail sizes (pores -> broad patches). Faces are resized to the same width (320 px) before
measuring, so close-ups and wide shots compare fairly. Reference = owner's texture clips look_ref2/3.
Writes build/tex_targets.json: per-band std of reference skin and of each camera, plus gains."""
import cv2, sys, json, numpy as np, mediapipe as mp
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import *
SIG = [0.6, 1.2, 2.4, 4.8, 9.6, 19.2]; FW = 320
lm = landmarker(False)
def pyr(x, sig):
    out = []; prev = x
    for s in sig:
        b = cv2.GaussianBlur(x, (0, 0), s); out.append(prev - b); prev = b
    return out, prev
def meas(f, n):
    c = cv2.VideoCapture(f); N = int(c.get(7)); R = []; L = []
    for k in np.linspace(3, N - 3, n).astype(int):
        c.set(1, k); ok, fr = c.read()
        if not ok: continue
        r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
        if not r.face_landmarks: continue
        P = np.array([(l.x * fr.shape[1], l.y * fr.shape[0]) for l in r.face_landmarks[0]]); fw = P[:, 0].max() - P[:, 0].min()
        sc = FW / fw; im = cv2.resize(fr, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC).astype(np.float32)
        m, _ = skinmask(im, P * sc); m = cv2.erode((m > 0.8).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        y = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
        bs, _ = pyr(y, SIG); R.append([float(b[m].std()) for b in bs]); L.append(fw)
    return np.median(R, 0), float(np.median(L))
ref = []; 
for f in ('assets/ref/look_ref2.mp4', 'assets/ref/look_ref3.mp4'):
    v, fw = meas(f, 20); print(f, 'face px', round(fw), np.round(v, 2)); ref.append(v)
ref = np.mean(ref, 0); T = {'sig': SIG, 'fw': FW, 'ref': ref.tolist()}
for cam in ('front', 'side'):
    v, fw = meas(f'src/{cam}.mp4', 20); T[cam] = v.tolist(); T[cam + '_gain'] = np.clip(ref / v, 0.2, 1.5).tolist()
    print(cam, 'face px', round(fw), np.round(v, 2), 'gain', np.round(ref / v, 2))
json.dump(T, open('build/tex_targets.json', 'w'), indent=1)
