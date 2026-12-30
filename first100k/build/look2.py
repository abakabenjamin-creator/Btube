"""Presenter look matched to the owner's reference clip (assets/ref/look_ref.mp4), same method on both cameras:
 1. room + overall colour: LUT measured on background pixels (refmatch.py) -> warm, rich, sharp room like the reference
 2. skin: split into bands scaled to face size; each band's strength set to the reference's measured level
    (pores / wrinkles+dark marks / blotches), skin colour pulled to the reference's skin colour.
    Glasses, eyes, brows, lips, beard never touched.
 3. crisp detail like the reference (luminance sharpen), no background blur, no cut-out.
usage: look2.py front|side out.mp4 [f0 f1 -> PNG stills into out dir]"""
import cv2, sys, json, subprocess, numpy as np, mediapipe as mp, os
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import *
cam, dst = sys.argv[1], sys.argv[2]; CH = len(sys.argv) > 3 and sys.argv[3] == '--chunk'
T0c, T1c = (float(sys.argv[4]), float(sys.argv[5])) if CH else (0.0, 1e9)
STILLS = len(sys.argv) > 4 and not CH
F0 = int(sys.argv[3]) if STILLS else 0; F1 = int(sys.argv[4]) if STILLS else 10**9
B = '/home/user/Btube/suit/'; src = '/home/user/Btube/first100k/renders/' + cam + '.mp4'
T = json.load(open(B + 'build/skin_targets.json')); R, O = T['ref'], T[cam]
K = [float(np.clip(r / max(o, 1e-3), 0.25, 1.3)) for r, o in zip(R['bands'], O['bands'])]   # band gains toward the reference
DM = np.array(R['lab_mean'], np.float32) - np.array(O['lab_mean'], np.float32)            # skin colour shift
PA = 1.5; STAB = [33, 133, 263, 362, 1, 168, 6, 61, 291, 152, 10, 234, 454]; P0 = None; PORE = None
RNG = np.random.default_rng(1)
TX = json.load(open(B + 'build/tex_targets.json')); TREF = TX['ref']; GS = [None] * 6
RLUT = np.load(B + f'build/room_lut_{cam}.npy')   # room colours + brightness matched to the owner's room photo
SC = np.load(B + f'build/skin_curves_{cam}.npy')
print('band gains', np.round(K, 2), 'skin lab shift', np.round(DM, 1), flush=True)
c = cv2.VideoCapture(src); fps = c.get(5); W, H = int(c.get(3)), int(c.get(4)); c.release()
USED = []
for o in json.load(open('/home/user/Btube/first100k/build/shots_timed.json')):
    if (o['ang'] in ('F', 'FC') and cam == 'front') or (o['ang'] == 'S' and cam == 'side'): USED.append((o['c0'] - 0.6, o['c1'] + 0.6))
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(T0c), '-t', str(T1c - T0c), '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
if not STILLS:
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
        '-map', '0:v', '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
else: os.makedirs(dst, exist_ok=True); orig = cv2.VideoCapture(src)
GR = []
for _ in range(8):
    gg = cv2.GaussianBlur(RNG.standard_normal((H, W)).astype(np.float32), (0, 0), 0.65); GR.append(gg / gg.std() * 1.3)
fl = landmarker(True); sg = segmenter(True); last = None; Sprev = None; n = 0; FS = W * H * 3
while n < F1:
    buf = rd.stdout.read(FS)
    if len(buf) < FS: break
    if n < F0: n += 1; continue
    tt = T0c + n / fps
    if not any(a <= tt < b for a, b in USED):
        wr.stdin.write(buf); n += 1; continue
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    mi = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); ts = int(tt * 1000)
    r = fl.detect_for_video(mi, ts)
    cm = sg.segment_for_video(mi, ts).confidence_masks
    BGm = cv2.GaussianBlur(cv2.resize(cm[0].numpy_view(), (W, H)), (0, 0), 4)   # room (background class), soft edge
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
    # skin colour toward the reference (brighter, warmer brown) on every visible bit of skin, so face/neck/arms match
    l8 = cv2.cvtColor(f, cv2.COLOR_BGR2LAB); lab = l8.astype(np.float32)
    for ch in range(3): lab[..., ch] += (SC[ch][l8[..., ch]] - lab[..., ch]) * S * 0.95
    RL = np.empty_like(lab); cq = np.clip(lab / 4, 0, 62.999); c0 = cq.astype(np.int32); fq = cq - c0   # trilinear LUT lookup
    for ch in range(3):
        acc = 0
        for dl in (0, 1):
            for da in (0, 1):
                for db in (0, 1):
                    w = (fq[..., 0] if dl else 1 - fq[..., 0]) * (fq[..., 1] if da else 1 - fq[..., 1]) * (fq[..., 2] if db else 1 - fq[..., 2])
                    acc = acc + w * RLUT[c0[..., 0] + dl, c0[..., 1] + da, c0[..., 2] + db, ch]
        RL[..., ch] = acc
    lab += (RL - lab) * BGm[..., None]               # room brightness matched to the owner's room photo   # full tone-range match to the reference skin
    f = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    # soft camera grain over the whole frame (real-footage feel, hides AI smearing); no sharpening anywhere
    ff = f.astype(np.float32) + np.roll(GR[n % len(GR)], (int(RNG.integers(0, 64)), int(RNG.integers(0, 64))), (0, 1))[..., None]
    o8 = np.clip(ff, 0, 255).astype(np.uint8)
    if STILLS:
        orig.set(1, n); ok, of = orig.read(); cv2.imwrite(f'{dst}/orig{n:05d}.png', of); cv2.imwrite(f'{dst}/full{n:05d}.png', o8)
    else: wr.stdin.write(o8.tobytes())
    n += 1
    if n % 500 == 0: print('frame', n, flush=True)
if not STILLS: wr.stdin.close(); wr.wait()
rd.kill(); print('done', n - F0, flush=True)
