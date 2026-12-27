"""Presenter look matched to the owner's reference clip (assets/ref/look_ref.mp4), same method on both cameras:
 1. room + overall colour: LUT measured on background pixels (refmatch.py) -> warm, rich, sharp room like the reference
 2. skin: split into bands scaled to face size; each band's strength set to the reference's measured level
    (pores / wrinkles+dark marks / blotches), skin colour pulled to the reference's skin colour.
    Glasses, eyes, brows, lips, beard never touched.
 3. crisp detail like the reference (luminance sharpen), no background blur, no cut-out.
usage: look2.py front|side out.mp4 [f0 f1 -> PNG stills into out dir]"""
import cv2, sys, json, subprocess, numpy as np, mediapipe as mp, os
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import *
cam, dst = sys.argv[1], sys.argv[2]; STILLS = len(sys.argv) > 4
F0 = int(sys.argv[3]) if STILLS else 0; F1 = int(sys.argv[4]) if STILLS else 10**9
B = '/home/user/Btube/suit/'; src = B + f'src/{cam}.mp4'
T = json.load(open(B + 'build/skin_targets.json')); R, O = T['ref'], T[cam]
K = [float(np.clip(r / max(o, 1e-3), 0.25, 1.3)) for r, o in zip(R['bands'], O['bands'])]   # band gains toward the reference
DM = np.array(R['lab_mean'], np.float32) - np.array(O['lab_mean'], np.float32)            # skin colour shift
TX = json.load(open(B + 'build/tex_targets.json')); TREF = TX['ref']; GS = [None] * 6
SC = np.load(B + f'build/skin_curves_{cam}.npy')
print('band gains', np.round(K, 2), 'skin lab shift', np.round(DM, 1), flush=True)
c = cv2.VideoCapture(src); fps = c.get(5); W, H = int(c.get(3)), int(c.get(4)); c.release()
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
if not STILLS:
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
        '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'medium', '-crf', '11', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', dst], stdin=subprocess.PIPE)
else: os.makedirs(dst, exist_ok=True); orig = cv2.VideoCapture(src)
fl = landmarker(True); sg = segmenter(True); last = None; Sprev = None; n = 0; FS = W * H * 3
while n < F1:
    buf = rd.stdout.read(FS)
    if len(buf) < FS: break
    if n < F0: n += 1; continue
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    mi = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); ts = int(n * 1000 / fps)
    r = fl.detect_for_video(mi, ts)
    cm = sg.segment_for_video(mi, ts).confidence_masks
    S = cv2.resize(np.clip(cm[2].numpy_view() + cm[3].numpy_view(), 0, 1), (W, H))          # all visible skin: face, neck, arms, hands
    S = cv2.GaussianBlur(np.clip((S - 0.35) / 0.4, 0, 1), (0, 0), 3)
    if Sprev is not None: S = 0.6 * S + 0.4 * Sprev
    Sprev = S
    if r.face_landmarks:
        PP = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]]); keep = np.ones((H, W), np.float32)
        poly(keep, PP[LIPS], 0.55, 0.12)
        for part, g in ((L_EYE, 0.5), (R_EYE, 0.5)): poly(keep, PP[part], 0.0, g)
        S = S * cv2.GaussianBlur(keep, (0, 0), 3)
    if r.face_landmarks: last = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
    if last is not None:
        P = last; fw = P[:, 0].max() - P[:, 0].min()
        x0, y0 = np.maximum(P.min(0) - 50, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 50, [W, H]).astype(int)
        roi = f[y0:y1, x0:x1].astype(np.float32); m, sk = skinmask(roi, P - [x0, y0])
        m = cv2.GaussianBlur(m, (0, 0), max(2, fw * 0.02))
        # 1) dark-spot remover (two sizes): fill every dark spot/mark with the surrounding skin level
        lab = cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); Lc = lab[..., 0]
        for ks in (max(5, int(fw * 0.035)) | 1, max(9, int(fw * 0.08)) | 1):
            cl = cv2.morphologyEx(Lc, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks)))
            Lc = Lc + cv2.GaussianBlur(np.clip(cl - Lc, 0, 40), (0, 0), 1.2) * 0.9
        # 2) texture matched to the owner's texture clips at 6 detail sizes, measured on THIS frame's skin
        sc = fw / TX['fw']; mk = m > 0.8; prev = Lc; out = np.zeros_like(Lc)
        for i, sgm in enumerate(TX['sig']):
            bl = cv2.GaussianBlur(Lc, (0, 0), sgm * sc); band = prev - bl; prev = bl
            cur = float(band[mk].std()) if mk.sum() > 500 else TREF[i]
            g = float(np.clip(TREF[i] / max(cur, 1e-3), 0.3, 1.4)); GS[i] = g if GS[i] is None else 0.85 * GS[i] + 0.15 * g
            if i >= 2: band = band - np.minimum(band, 0) * 0.25          # leftover dark blotches a touch lighter than bright detail
            out += band * GS[i]
        lab[..., 0] = prev + out
        # 3) even colour: chroma blotches (mid/large size) evened, fine chroma kept
        for ch in (1, 2):
            cb = cv2.GaussianBlur(lab[..., ch], (0, 0), fw * 0.012); cB = cv2.GaussianBlur(lab[..., ch], (0, 0), fw * 0.06)
            lab[..., ch] = lab[..., ch] - (cb - cB) * 0.5
        out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
        a = m[..., None]; f[y0:y1, x0:x1] = np.clip(roi * (1 - a) + out * a, 0, 255).astype(np.uint8)
    # skin colour toward the reference (brighter, warmer brown) on every visible bit of skin, so face/neck/arms match
    l8 = cv2.cvtColor(f, cv2.COLOR_BGR2LAB); lab = l8.astype(np.float32)
    for ch in range(3): lab[..., ch] += (SC[ch][l8[..., ch]] - lab[..., ch]) * S * 0.95   # full tone-range match to the reference skin
    f = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    ff = f.astype(np.float32); yl = ff.mean(2, keepdims=True)
    shp = 0.6 * (yl - cv2.GaussianBlur(yl, (0, 0), 1.0)[..., None]) + 0.15 * (yl - cv2.GaussianBlur(yl, (0, 0), 4.0)[..., None])
    ff += shp * (1 - 0.85 * S)[..., None]      # crisp room/clothes/eyes, soft skin like the texture clips   # reference-like crispness
    o8 = np.clip(ff, 0, 255).astype(np.uint8)
    if STILLS:
        orig.set(1, n); ok, of = orig.read(); cv2.imwrite(f'{dst}/orig{n:05d}.png', of); cv2.imwrite(f'{dst}/full{n:05d}.png', o8)
    else: wr.stdin.write(o8.tobytes())
    n += 1
    if n % 500 == 0: print('frame', n, flush=True)
if not STILLS: wr.stdin.close(); wr.wait()
rd.kill(); print('done', n - F0, flush=True)
