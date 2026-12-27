"""Room brightness matched to the owner's room photo (assets/ref/brightness_ref.jpg): L-channel quantile curve
measured on room pixels only (person masked out), both cameras -> build/room_curve.npy (256 LUT on LAB L)."""
import cv2, sys, numpy as np, mediapipe as mp
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import segmenter
sg = segmenter(False)
R = cv2.cvtColor(cv2.imread('assets/ref/brightness_ref.jpg'), cv2.COLOR_BGR2LAB)[..., 0].ravel().astype(np.float32)
S = []
for f in ('src/front.mp4', 'src/side.mp4'):
    c = cv2.VideoCapture(f); N = int(c.get(7))
    for k in np.linspace(20, N - 20, 8).astype(int):
        c.set(1, k); ok, fr = c.read()
        if not ok: continue
        m = cv2.resize(sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view(), (fr.shape[1], fr.shape[0])) > 0.95
        S.append(cv2.cvtColor(fr, cv2.COLOR_BGR2LAB)[..., 0][m][::7])
S = np.concatenate(S).astype(np.float32); q = np.linspace(2, 98, 97)
xs = np.percentile(S, q); ys = np.percentile(R, q); xs, i = np.unique(xs, return_index=True); ys = ys[i]
x = np.arange(256, dtype=np.float32); y = np.interp(x, xs, ys)
lo = x < xs[0]; hi = x > xs[-1]; y[lo] = ys[0] * x[lo] / max(xs[0], 1); y[hi] = ys[-1] + (x[hi] - xs[-1])
y = np.convolve(np.pad(y, 10, mode='edge'), np.ones(21) / 21, 'valid'); y = np.maximum.accumulate(np.clip(y, 0, 255))
w = np.clip((x - 95) / 55, 0, 1); y = x + w * np.maximum(y - x, 0); y = np.maximum.accumulate(np.clip(y, 0, 255))   # shadows kept, mids/highlights matched
np.save('build/room_curve.npy', y.astype(np.float32))
print('room L 5/25/50/75/95', np.percentile(S, [5, 25, 50, 75, 95]).round(), '-> ref', np.percentile(R, [5, 25, 50, 75, 95]).round())
print('curve at 60/100/130/150/160/180:', [round(float(y[v])) for v in (60, 100, 130, 150, 160, 180)])
