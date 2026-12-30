"""Fit the 'True wisdom' look (owner's reference, assets/dl_truewisdom/true_wisdom.mp4) from raw HeyGen frames.
Same room + framing, so background pixels line up: fit a 2nd-order RGB polynomial raw->reference on room pixels
(person excluded), and measure skin colour + skin texture targets on the reference face. Writes build/tw_look.json."""
import cv2, json, subprocess, numpy as np
R = '/home/user/Btube/first100k/'
def grab(src, t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', 'scale=1920:1080:flags=area',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
def feats(x):  # x: N x 3 in 0..1
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    return np.stack([r, g, b, r * r, g * g, b * b, r * g, g * b, r * b, np.ones_like(r)], 1)
X, Y = [], []
pairs = [(3, 20.0), (12, 5.27), (22, 289.74), (8, 100.0), (27, 450.0)]
for tr, tw_ in pairs:
    ref = grab(R + 'assets/dl_truewisdom/true_wisdom.mp4', tr); raw = grab(R + 'renders/front.mp4', tw_)
    g = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(np.float32)
    W = np.eye(2, 3, dtype=np.float32)
    _, W = cv2.findTransformECC(g(ref), g(raw), W, cv2.MOTION_AFFINE, (3, 100, 1e-5), None, 5)
    rw = cv2.warpAffine(raw, W, (1920, 1080), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    m = np.ones((1080, 1920), bool); m[150:, 560:1360] = False; m[:20] = m[-20:] = False; m[:, :20] = m[:, -20:] = False
    d = np.abs(cv2.GaussianBlur(ref, (0, 0), 2).astype(float) - cv2.GaussianBlur(rw, (0, 0), 2).astype(float)).max(2)
    m &= d < 25
    a = cv2.GaussianBlur(rw, (0, 0), 1.5)[m][::7] / 255.0; b = cv2.GaussianBlur(ref, (0, 0), 1.5)[m][::7] / 255.0
    X.append(a); Y.append(b); print('pair', tr, tw_, 'pixels', int(m.sum()))
X = np.concatenate(X); Y = np.concatenate(Y)
C, *_ = np.linalg.lstsq(feats(X), Y, rcond=None)
err0 = np.abs(X - Y).mean() * 255; err1 = np.abs(feats(X) @ C - Y).mean() * 255
print(f'room colour error: before {err0:.2f}  after {err1:.2f} (0-255)')
# skin targets on the reference face (cheeks + forehead), measured in 1080p
fc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
def skin(im):
    gr = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); x, y, w, h = max(fc.detectMultiScale(gr, 1.1, 6, minSize=(80, 80)), key=lambda r: r[2] * r[3])
    boxes = [(y + int(.45 * h), y + int(.7 * h), x + int(.12 * w), x + int(.32 * w)), (y + int(.45 * h), y + int(.7 * h), x + int(.68 * w), x + int(.88 * w)),
             (y + int(.08 * h), y + int(.25 * h), x + int(.3 * w), x + int(.7 * w))]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
    px = np.concatenate([lab[a:b, c:d].reshape(-1, 3) for a, b, c, d in boxes])
    tex = np.mean([np.std(L[a:b, c:d] - cv2.GaussianBlur(L[a:b, c:d], (0, 0), 2)) for a, b, c, d in boxes])
    return px.mean(0), px.std(0), float(tex), int(w)
refs = [skin(grab(R + 'assets/dl_truewisdom/true_wisdom.mp4', t)) for t in (3, 8, 12, 17, 22, 27)]
raws = [skin(grab(R + 'renders/front.mp4', t)) for t in (5.27, 100, 289.74, 450, 582.73)]
out = dict(poly=C.tolist(), skin_ref_mean=np.mean([r[0] for r in refs], 0).tolist(), skin_ref_std=np.mean([r[1] for r in refs], 0).tolist(),
           tex_ref=float(np.mean([r[2] for r in refs])), tex_raw=float(np.mean([r[2] for r in raws])), skin_raw_mean=np.mean([r[0] for r in raws], 0).tolist(),
           face_w=float(np.mean([r[3] for r in refs])))
json.dump(out, open(R + 'build/tw_look.json', 'w'), indent=1)
print('skin ref Lab', np.round(out['skin_ref_mean'], 1), 'raw', np.round(out['skin_raw_mean'], 1), ' texture ref', round(out['tex_ref'], 2), 'raw', round(out['tex_raw'], 2))
