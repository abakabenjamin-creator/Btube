"""Measure the owner's look reference (assets/ref/look_ref.mp4) and our two cameras:
 - room LUT per camera (LAB quantiles on background pixels only, so shirt colours don't bias it) -> work/lut_{front,side}.cube
 - skin targets: LAB mean/std of skin + std of each texture band (scaled to face size) -> build/skin_targets.json"""
import cv2, json, sys, subprocess, numpy as np, mediapipe as mp
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import *
lm = landmarker(False); sg = segmenter(False)
def frames(f, n=14, lut=None):
    c = cv2.VideoCapture(f); N = int(c.get(7)); out = []
    for k in np.linspace(5, N - 5, n).astype(int):
        c.set(1, k); ok, fr = c.read()
        if ok: out.append(fr)
    return out
def stats(frs):
    bg = []; sk = []; bd = []
    for fr in frs:
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        b = cv2.resize(sg.segment(img).confidence_masks[0].numpy_view(), (fr.shape[1], fr.shape[0])) > 0.95
        bg.append(cv2.cvtColor(fr, cv2.COLOR_BGR2LAB)[b][::9])
        r = lm.detect(img)
        if not r.face_landmarks: continue
        P = np.array([(l.x * fr.shape[1], l.y * fr.shape[0]) for l in r.face_landmarks[0]]); fw = P[:, 0].max() - P[:, 0].min()
        x0, y0 = np.maximum(P.min(0) - 40, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 40, [fr.shape[1], fr.shape[0]]).astype(int)
        roi = fr[y0:y1, x0:x1].astype(np.float32); m, _ = skinmask(roi, P - [x0, y0]); k = m > 0.8
        sk.append(cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2LAB)[k])
        B = bands(roi, fw); bd.append([float(np.std(x.mean(2)[k])) for x in B[:3]])
    sk = np.vstack(sk).astype(np.float32)
    return np.vstack(bg), dict(lab_mean=sk.mean(0).tolist(), lab_std=sk.std(0).tolist(), bands=np.median(bd, 0).tolist())
def lut(S, R, out):
    q = np.linspace(0.5, 99.5, 120); maps = []
    for ch in range(3):
        xs = np.percentile(S[:, ch], q); ys = np.percentile(R[:, ch], q); xs, i = np.unique(xs, return_index=True); ys = ys[i]
        ys = np.convolve(np.pad(ys, 3, mode='edge'), np.ones(7) / 7, 'valid'); maps.append((xs, ys))
    def ap(v, ch):
        xs, ys = maps[ch]; o = np.interp(v, xs, ys); lo = v < xs[0]; hi = v > xs[-1]; o[lo] = ys[0] + (v[lo] - xs[0]); o[hi] = ys[-1] + (v[hi] - xs[-1]); return o
    N = 33; g = np.linspace(0, 1, N); b, gg, r = np.meshgrid(g, g, g, indexing='ij')
    rgb = (np.stack([r, gg, b], -1).reshape(-1, 1, 3) * 255).round().astype(np.uint8)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32).reshape(-1, 3)
    for ch in range(3): lab[:, ch] = ap(lab[:, ch], ch)
    o = cv2.cvtColor(np.clip(lab, 0, 255).round().astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3) / 255.
    with open(out, 'w') as f: f.write('LUT_3D_SIZE 33\n'); [f.write('%.6f %.6f %.6f\n' % tuple(v)) for v in o]
RB, RS = stats(frames('assets/ref/look_ref.mp4'))
T = {'ref': RS}
for cam in ('front', 'side'):
    B, _ = stats(frames(f'src/{cam}.mp4', 10)); lut(B, RB, f'work/lut_{cam}.cube')
    # skin stats AFTER the room LUT, so the skin pass only corrects what the LUT leaves
    tmp = f'/tmp/claude-0/s/922843399057/scratchpad/{cam}_lut.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'src/{cam}.mp4', '-t', '60', '-vf', f'lut3d=work/lut_{cam}.cube', '-c:v', 'libx264', '-crf', '12', '-an', tmp], check=True)
    _, T[cam] = stats(frames(tmp, 12))
json.dump(T, open('build/skin_targets.json', 'w'), indent=1); print(json.dumps(T, indent=1))
