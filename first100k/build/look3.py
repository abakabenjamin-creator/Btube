"""'True wisdom' presenter look (owner's reference clip, measured in tw_fit.py + skin check):
 - room + overall colour: tiny polynomial colour match raw -> reference (room already nearly identical)
 - skin (face, neck, arms, hands): fine texture to the reference level (~-26%), mid texture -6%, skin colour/contrast
   nudged to the reference skin. Eyes, lips, brows, glasses untouched (landmark keep-mask + skin segmentation).
 - no sharpening, no grain (reference is clean and natural).
usage: look3.py front|side out.mp4 [--chunk T0 T1] | look3.py front|side outdir --stills t1,t2,..."""
import cv2, sys, json, subprocess, numpy as np, mediapipe as mp, os
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import landmarker, segmenter, poly, L_EYE, R_EYE, LIPS
R = '/home/user/Btube/first100k/'
cam, dst = sys.argv[1], sys.argv[2]; CH = '--chunk' in sys.argv; ST = '--stills' in sys.argv
T0c, T1c = (float(sys.argv[4]), float(sys.argv[5])) if CH else (0.0, 1e9)
TW = json.load(open(R + 'build/tw_look.json')); C = np.array(TW['poly'], np.float32)
FINE, MID = 4.07 / 5.49, 1.0                    # reference / raw skin texture: fine band smoothed, mid band kept
DA, DB, KL, DL = -1.2, 0.6, 26.7 / 27.9, 1.8           # skin chroma (colour fit adds a little red), tonal contrast + small lift to the reference
src = R + 'renders/' + cam + '.mp4'; W, H, fps = 1920, 1080, 25.0
SIDE = cam == 'side'
if SIDE:   # side camera: warmth/brightness shift measured against the reference room + skin (tw_fit_side.py), contrast kept
    J = TW['side']; RS = np.array([3.0, J['bg_ref'][0][1] - J['bg_src'][0][1], J['bg_ref'][0][2] - J['bg_src'][0][2]], np.float32)
    sk = np.array(J['skin_ref'][0]) - np.array(J['skin_src'][0]) - RS
    FINE, KL = 1.0, 1.0; DL, DA, DB = float(sk[0]), float(sk[1]), float(sk[2])   # side skin already as smooth as the reference
    print('side room shift', np.round(RS, 1), 'skin shift', np.round(sk, 1), flush=True)
def colour(f):
    if SIDE:
        lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32) + RS
        return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    x = f.reshape(-1, 3).astype(np.float32) / 255.0; r, g, b = x[:, 0], x[:, 1], x[:, 2]
    F = np.stack([r, g, b, r * r, g * g, b * b, r * g, g * b, r * b, np.ones_like(r)], 1)
    return np.clip(F @ C * 255.0, 0, 255).reshape(f.shape).astype(np.float32)
fl = landmarker(not ST); sg = segmenter(not ST); Sprev = None
def look(f, ts):
    global Sprev
    mi = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    r = fl.detect_for_video(mi, ts) if not ST else fl.detect(mi)
    cm = (sg.segment_for_video(mi, ts) if not ST else sg.segment(mi)).confidence_masks
    S = cv2.resize(np.clip(cm[2].numpy_view() + cm[3].numpy_view(), 0, 1), (W, H))
    S = cv2.GaussianBlur(np.clip((S - 0.35) / 0.4, 0, 1), (0, 0), 3)
    fw = 225.0
    if r.face_landmarks:
        P = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]]); fw = P[:, 0].max() - P[:, 0].min()
        keep = np.ones((H, W), np.float32); poly(keep, P[LIPS], 0.6, 0.12)
        for part in (L_EYE, R_EYE): poly(keep, P[part], 0.0, 0.5)
        S = S * cv2.GaussianBlur(keep, (0, 0), 3)
    if Sprev is not None and not ST: S = 0.6 * S + 0.4 * Sprev
    Sprev = S
    g = colour(f)
    lab = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
    s1, s2 = 2 * fw / 280, 8 * fw / 280
    b1 = cv2.GaussianBlur(L, (0, 0), s1); b2 = cv2.GaussianBlur(L, (0, 0), s2)
    Ls = b2 + (b1 - b2) * MID + (L - b1) * FINE
    mu = 108.4 if not SIDE else float(TW['side']['skin_src'][0][0]); Ls = mu + (Ls - mu) * KL + DL
    out = lab.copy(); out[..., 0] = Ls; out[..., 1] += DA; out[..., 2] += DB
    a = S[..., None]; lab = lab * (1 - a) + out * a
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
if ST:
    os.makedirs(dst, exist_ok=True)
    for t in sys.argv[sys.argv.index('--stills') + 1].split(','):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', t, '-i', src, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); cv2.imwrite(f'{dst}/raw_{t}.png', f); cv2.imwrite(f'{dst}/new_{t}.png', look(f, 0))
    sys.exit()
USED = [(o['c0'] - 0.6, o['c1'] + 0.6) for o in json.load(open(R + 'build/shots_timed.json'))
        if (o['ang'] in ('F', 'FC') and cam == 'front') or (o['ang'] == 'S' and cam == 'side')]
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(T0c), '-t', str(T1c - T0c), '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '25', '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
n = 0; FS = W * H * 3
while True:
    buf = rd.stdout.read(FS)
    if len(buf) < FS: break
    tt = T0c + n / fps
    if any(a <= tt < b for a, b in USED): wr.stdin.write(look(np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(), int(tt * 1000)).tobytes())
    else: wr.stdin.write(buf)
    n += 1
    if n % 500 == 0: print('frame', n, flush=True)
wr.stdin.close(); wr.wait(); rd.kill(); print('done', n, flush=True)
