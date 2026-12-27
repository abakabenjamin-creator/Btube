"""Presenter look (MAIN_MONK §1b), one pass per camera, same grade for both:
 1. skin smoothing on the face (landmark mask: eyes, brows, lips, beard, glasses stay sharp)
 2. relight in post: person mask (MediaPipe selfie multiclass) -> background ~1.2 stops under the face, soft key from
    camera-left (about 3:1 modelling across the face), warm-white rim on the far edge of head and shoulders
 3. one grade: gentle filmic S-curve, warm highlights / cool shadows, light grain
usage: look.py in.mp4 out.mp4 [key_side l|r] [f0 f1 -> writes PNG stills to out dir instead]"""
import cv2, sys, subprocess, numpy as np, mediapipe as mp, os
from mediapipe.tasks.python import vision, BaseOptions
src, dst = sys.argv[1], sys.argv[2]; KEY = sys.argv[3] if len(sys.argv) > 3 else 'l'
STILLS = len(sys.argv) > 5; F0 = int(sys.argv[4]) if STILLS else 0; F1 = int(sys.argv[5]) if STILLS else 10**9
M = '/home/user/Btube/ahead/models/'
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
L_EYE = [33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]; R_EYE = [362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]
L_BROW = [70,63,105,66,107,55,65,52,53,46]; R_BROW = [300,293,334,296,336,285,295,282,283,276]
LIPS = [61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
NOSTR = [98,97,2,326,327,294,278,344,440,275,4,45,220,115,48,64]
fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=M + 'face_landmarker.task'),
     running_mode=vision.RunningMode.VIDEO, num_faces=1, min_face_detection_confidence=0.3, min_tracking_confidence=0.3))
sg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=M + 'selfie_multiclass.tflite'),
     running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
cap = cv2.VideoCapture(src); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4))
if not STILLS:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
        '-map', '0:v', '-map', '1:a?', '-vf', 'colorbalance=rh=0.01:bh=-0.012', '-c:v', 'libx264', '-preset', 'medium', '-crf', '11', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', dst], stdin=subprocess.PIPE)
else: os.makedirs(dst, exist_ok=True)
def poly(m, pts, val, grow=0):
    pts = np.array(pts, np.float32)
    if grow: c = pts.mean(0); pts = c + (pts - c) * (1 + grow)
    cv2.fillPoly(m, [pts.astype(np.int32)], val)
# grade curve (on 0..1): soft S, lifted blacks a touch, highlights rolled off
x = np.linspace(0, 1, 256)
curve = np.clip(0.008 + 0.985 * (x + 0.10 * x * (1 - x) * (x - 0.45) * 2.2), 0, 1)
LUT = (curve * 255).astype(np.uint8)
W4, H4 = W // 4, H // 4
yy4, xx4 = np.mgrid[0:H4, 0:W4].astype(np.float32)
vig4 = np.clip(1 - 0.16 * (((xx4 - W4 / 2) / (W4 * 0.62)) ** 2 + ((yy4 - H4 * 0.45) / (H4 * 0.75)) ** 2), 0.78, 1).astype(np.float32)
WARM = np.array([0.55, 0.8, 1.0], np.float32); RIMC = np.array([0.80, 0.92, 1.0], np.float32)
last = None; n = 0; alpha_prev = None
while True:
    ok, f = cap.read()
    if not ok or n >= F1: break
    if n < F0: n += 1; continue
    f0 = f.copy(); ts = int(n * 1000 / fps); rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB); mi = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    r = fl.detect_for_video(mi, ts)
    if r.face_landmarks: last = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
    # ---- 1. skin
    if last is not None:
        P = last; x0, y0 = np.maximum(P.min(0) - 40, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 40, [W, H]).astype(int)
        roi = f[y0:y1, x0:x1].astype(np.float32); Q = P - [x0, y0]
        m = np.zeros(roi.shape[:2], np.float32); poly(m, Q[OVAL], 1.0)
        for part, g in ((L_EYE, 0.6), (R_EYE, 0.6), (L_BROW, 0.35), (R_BROW, 0.35), (LIPS, 0.15), (NOSTR, 0.05)): poly(m, Q[part], 0.0, g)
        gray = cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        sk = np.median(gray[m > 0.5]) if (m > 0.5).any() else 120
        m *= np.clip((gray - sk * 0.55) / (sk * 0.2), 0, 1)
        ed = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(gray, (0, 0), 2.0), cv2.CV_32F)), (0, 0), 3)
        m *= np.clip(1 - (ed - 16) / 14, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 6)
        # real skin: frequency separation. Pores and fine texture (high band) are kept at full strength;
        # only the tone layer is evened out (blotches, dark patches, uneven colour), and shine is tamed.
        base = cv2.GaussianBlur(roi, (0, 0), 5)
        tex = roi - base                                             # pores, fine lines, hair: untouched
        even = cv2.bilateralFilter(base, 0, 18, 9)                    # tone layer only
        even = 0.75 * even + 0.25 * cv2.GaussianBlur(base, (0, 0), 10)
        lum = even.mean(2, keepdims=True); hi = np.clip((lum - sk * 1.25) / 40, 0, 1)
        even = even - hi * (lum - sk * 1.25) * 0.5                   # hot spots / shine pulled down
        sm = even + 1.0 * tex
        a = (0.55 * m)[..., None]; f[y0:y1, x0:x1] = np.clip(roi * (1 - a) + sm * a, 0, 255).astype(np.uint8)
    # ---- 2. natural light: no cut-out, no fake rim. A soft lens-like falloff and a gentle lift where the face is,
    #      the way a key light on a real set reads. Everything is smooth and global, so it stays photographic.
    if last is not None: cx, cy = last[:, 0].mean() / 4, last[:, 1].mean() / 4; fw = (last[:, 0].max() - last[:, 0].min()) / 4
    else: cx, cy, fw = W4 / 2, H4 * 0.35, 50
    face = np.exp(-(((xx4 - cx) / (fw * 1.8)) ** 2 + ((yy4 - cy) / (fw * 2.4)) ** 2))
    G = (vig4 * (1 + 0.06 * face)).astype(np.float32)
    G = cv2.resize(G, (W, H), interpolation=cv2.INTER_LINEAR)
    ff = f.astype(np.float32); ylum = ff.mean(2, keepdims=True)
    ff = ff + 0.35 * (ylum - cv2.GaussianBlur(ylum, (0, 0), 1.0)[..., None])   # restore crispness lost in the avatar encode
    o8 = cv2.LUT(np.clip(ff * G[..., None], 0, 255).astype(np.uint8), LUT)
    if STILLS: cv2.imwrite(f'{dst}/full{n:05d}.png', o8); cv2.imwrite(f'{dst}/orig{n:05d}.png', cv2.imread('/dev/null') if False else f0); cv2.imwrite(f'{dst}/f{n:05d}.jpg', np.hstack([cv2.resize(f, (960, 540)), cv2.resize(o8, (960, 540))]), [cv2.IMWRITE_JPEG_QUALITY, 92]); 
    else: p.stdin.write(o8.tobytes())
    n += 1
    if n % 500 == 0: print('frame', n, flush=True)
if not STILLS: p.stdin.close(); p.wait()
print('done', n - F0, flush=True)
