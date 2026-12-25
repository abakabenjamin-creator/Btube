"""Skin retouch for the avatar: per-frame face mesh (MediaPipe) -> skin mask = face oval minus eyes, brows, lips,
nostrils; dark pixels (beard, glasses frames, pupils) and strong edges are kept out of the mask. Inside the mask:
edge-preserving smoothing (bilateral on the low band, fine texture partly kept so it never looks plastic) and a
wrinkle pass that lifts small dark creases toward the surrounding skin. -> <out>.mp4 (audio copied)
usage: skin.py in.mp4 out.mp4 [strength 0..1] [f0 f1 for a preview]"""
import cv2, sys, subprocess, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
src, dst = sys.argv[1], sys.argv[2]; S = float(sys.argv[3]) if len(sys.argv) > 3 else 0.7
F0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0; F1 = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9
import os; DBG = os.environ.get('SKIN_DBG')
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
L_EYE = [33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]; R_EYE = [362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]
L_BROW = [70,63,105,66,107,55,65,52,53,46]; R_BROW = [300,293,334,296,336,285,295,282,283,276]
LIPS = [61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
NOSTR = [98,97,2,326,327,294,278,344,440,275,4,45,220,115,48,64]
opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/Btube/ahead/models/face_landmarker.task'),
                                   running_mode=vision.RunningMode.VIDEO, num_faces=1, min_face_detection_confidence=0.3, min_tracking_confidence=0.3)
fl = vision.FaceLandmarker.create_from_options(opt)
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); W = int(cap.get(3)); H = int(cap.get(4))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
                      '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', dst], stdin=subprocess.PIPE)
def poly(m, pts, val, grow=0):
    pts = np.array(pts, np.int32)
    if grow:
        c = pts.mean(0); pts = (c + (pts - c) * (1 + grow)).astype(np.int32)
    cv2.fillPoly(m, [pts], val)
n = 0; last = None; done = 0
while True:
    ok, f = cap.read()
    if not ok or n >= F1: break
    if n < F0: n += 1; continue
    r = fl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), int(n * 1000 / fps))
    if r.face_landmarks: last = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
    if last is not None:
        P = last; x0, y0 = np.maximum(P.min(0) - 40, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 40, [W, H]).astype(int)
        roi = f[y0:y1, x0:x1].astype(np.float32); Q = P - [x0, y0]
        m = np.zeros(roi.shape[:2], np.float32)
        poly(m, Q[OVAL], 1.0)
        for part, g in ((L_EYE, 0.6), (R_EYE, 0.6), (L_BROW, 0.35), (R_BROW, 0.35), (LIPS, 0.15), (NOSTR, 0.05)): poly(m, Q[part], 0.0, g)
        gray = cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        skinlum = np.median(gray[m > 0.5]) if (m > 0.5).any() else 120
        m *= np.clip((gray - (skinlum * 0.55)) / (skinlum * 0.2), 0, 1)          # beard, glasses frames, pupils stay sharp
        edges = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(gray, (0, 0), 2.0), cv2.CV_32F)), (0, 0), 3)
        m *= np.clip(1 - (edges - 16) / 14, 0, 1)                                  # strong structure (jaw line, glasses) stays
        m = cv2.GaussianBlur(m, (0, 0), 6)
        # smoothing: bilateral low band + 35% of the original fine texture back
        low = cv2.bilateralFilter(cv2.bilateralFilter(roi, 0, 30, 7), 0, 26, 7)
        fine = roi - cv2.GaussianBlur(roi, (0, 0), 1.2)
        smooth = low + 0.22 * fine
        # wrinkles: small dark creases lifted toward local skin (morphological closing on luminance)
        lab = cv2.cvtColor(np.clip(smooth, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
        Lc = cv2.morphologyEx(lab[..., 0], cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        lab[..., 0] += 0.8 * np.clip(Lc - lab[..., 0], 0, 30)
        smooth = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
        a = (S * m)[..., None]
        f[y0:y1, x0:x1] = np.clip(roi * (1 - a) + smooth * a, 0, 255).astype(np.uint8)
        if DBG and n == F0 + 10: cv2.imwrite(DBG, np.hstack([roi.astype(np.uint8), (np.dstack([m]*3)*255).astype(np.uint8), f[y0:y1, x0:x1]]))
        done += 1
    p.stdin.write(f.tobytes()); n += 1
p.stdin.close(); p.wait(); print('frames', n - F0, 'retouched', done)
