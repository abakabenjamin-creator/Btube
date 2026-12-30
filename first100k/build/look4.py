"""Hybrid look (owner's request): room + overall colour + skin TONE from 'True wisdom' (look3: colour fit, skin
tone/contrast), skin SMOOTHNESS from the Main Monk look (look2: band smoothing scaled to face size, real pore texture
stuck to the face, chroma blotches evened). No room LUT from look2, no sharpening, no grain.
usage: look4.py front|side out.mp4 [--chunk T0 T1] | look4.py front|side outdir --stills t1,t2,..."""
import cv2, sys, json, subprocess, numpy as np, mediapipe as mp, os
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import *
R = '/home/user/Btube/first100k/'
cam, dst = sys.argv[1], sys.argv[2]; CH = '--chunk' in sys.argv; ST = '--stills' in sys.argv
T0c, T1c = (float(sys.argv[4]), float(sys.argv[5])) if CH else (0.0, 1e9)
TW = json.load(open(R + 'build/tw_look.json')); C = np.array(TW['poly'], np.float32)
B = '/home/user/Btube/suit/'; TX = json.load(open(B + 'build/tex_targets.json')); TREF = TX['ref']; GS = [None] * 6
PA = 1.5; STAB = [33, 133, 263, 362, 1, 168, 6, 61, 291, 152, 10, 234, 454]; P0 = None; PORE = None; last = None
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
    global Sprev, P0, PORE, last, GS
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
    f = np.clip(colour(f), 0, 255).astype(np.uint8)
    if r.face_landmarks: last = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
    if last is not None:
        P = last; fw = P[:, 0].max() - P[:, 0].min()
        x0, y0 = np.maximum(P.min(0) - 50, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 50, [W, H]).astype(int)
        roi = f[y0:y1, x0:x1].astype(np.float32); m, sk = skinmask(roi, P - [x0, y0])
        m = cv2.GaussianBlur(m, (0, 0), max(2, fw * 0.02))
        # 1) soften the AI "brush-stroke" micro-structure, match larger detail to the owner's close-up clip.
        #    No flat-patch filling (that read as paint). Dark marks are lifted smoothly in the mid/large sizes.
        lab = cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); Lc = lab[..., 0]
        sc = fw / TX['fw']; mk = m > 0.8; prev = Lc; out = np.zeros_like(Lc)
        for i, sgm in enumerate(TX['sig']):
            bl = cv2.GaussianBlur(Lc, (0, 0), sgm * sc); band = prev - bl; prev = bl
            if i < 2: out += band * 0.35; continue                     # painted micro-strokes mostly out; real pores are added back below
            cur = float(band[mk].std()) if mk.sum() > 500 else TREF[i]
            g = float(np.clip(TREF[i] / max(cur, 1e-3), 0.3, 1.2)); GS[i] = g if GS[i] is None else 0.9 * GS[i] + 0.1 * g
            band = band - np.minimum(band, 0) * 0.45                    # dark marks lifted (smooth, no patches)
            out += band * GS[i]
        # 2) real skin micro-texture (pores, fine mottling) that is stuck to the face and moves with it
        if P0 is None:
            P0 = P.copy(); g0 = np.random.default_rng(7); s0 = fw / TX['fw']
            n1 = g0.standard_normal((H, W)).astype(np.float32); n2 = g0.standard_normal((H, W)).astype(np.float32)
            pore = cv2.GaussianBlur(n1, (0, 0), 0.55 * s0 + 0.3) - cv2.GaussianBlur(n1, (0, 0), 1.6 * s0 + 0.6)
            pore = pore / pore.std(); pore = np.where(pore < 0, pore * 1.35, pore * 0.75)      # pores read as tiny dips
            mot = cv2.GaussianBlur(n2, (0, 0), 3.5 * s0) - cv2.GaussianBlur(n2, (0, 0), 9 * s0); mot /= mot.std()
            PORE = pore * PA + mot * PA * 0.55
        Mx, _ = cv2.estimateAffinePartial2D(P0[STAB].astype(np.float32), P[STAB].astype(np.float32))
        if Mx is not None:
            Mx[:, 2] -= [x0, y0]
            tex = cv2.warpAffine(PORE, Mx, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            out += tex * np.clip(Lc / 120.0, 0.5, 1.2)                   # a little less in deep shadow, like real skin
        lab[..., 0] = prev + out
        # 3) even colour: chroma blotches (mid/large size) evened, fine chroma kept
        for ch in (1, 2):
            cb = cv2.GaussianBlur(lab[..., ch], (0, 0), fw * 0.012); cB = cv2.GaussianBlur(lab[..., ch], (0, 0), fw * 0.06)
            lab[..., ch] = lab[..., ch] - (cb - cB) * 0.5
        out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
        a = m[..., None]; f[y0:y1, x0:x1] = np.clip(roi * (1 - a) + out * a, 0, 255).astype(np.uint8)
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32); Ls = lab[..., 0].copy()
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
