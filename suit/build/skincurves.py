"""Full skin tone-range match to the look reference: L, a, b quantile curves measured on face skin only
(reference vs each camera) -> build/skin_curves_{cam}.npy. Gives the reference's highlights/sheen, depth and copper colour."""
import cv2, sys, numpy as np, mediapipe as mp
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import *
lm = landmarker(False)
def skin(f, n):
    c = cv2.VideoCapture(f); N = int(c.get(7)); out = []
    for k in np.linspace(5, N - 5, n).astype(int):
        c.set(1, k); ok, fr = c.read()
        if not ok: continue
        r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
        if not r.face_landmarks: continue
        P = np.array([(l.x * fr.shape[1], l.y * fr.shape[0]) for l in r.face_landmarks[0]])
        m, _ = skinmask(fr.astype(np.float32), P); out.append(cv2.cvtColor(fr, cv2.COLOR_BGR2LAB)[m > 0.8])
    return np.vstack(out).astype(np.float32)
R = skin(sys.argv[1] if len(sys.argv) > 1 else 'assets/ref/look_ref3.mp4', 30); q = np.linspace(1, 99, 99)
for cam in ('front', 'side'):
    S = skin(f'src/{cam}.mp4', 30); C = np.zeros((3, 256), np.float32); x = np.arange(256, dtype=np.float32)
    for ch in range(3):
        xs = np.percentile(S[:, ch], q); ys = np.percentile(R[:, ch], q); xs, i = np.unique(xs, return_index=True); ys = ys[i]
        y = np.interp(x, xs, ys); lo = x < xs[0]; hi = x > xs[-1]
        y[lo] = ys[0] + (x[lo] - xs[0]); y[hi] = ys[-1] + (x[hi] - xs[-1])
        C[ch] = np.convolve(np.pad(y, 6, mode='edge'), np.ones(13) / 13, 'valid')
    np.save(f'build/skin_curves_{cam}.npy', C)
    print(cam, 'L 5/50/95', np.percentile(S[:, 0], [5, 50, 95]).round(), '->', np.percentile(R[:, 0], [5, 50, 95]).round(),
          '| a', S[:, 1].mean().round(1), '->', R[:, 1].mean().round(1), '| b', S[:, 2].mean().round(1), '->', R[:, 2].mean().round(1))
