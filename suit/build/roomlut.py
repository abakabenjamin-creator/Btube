"""Room colours matched to the owner's room photo (assets/ref/brightness_ref.jpg), object by object.
Matching regions (wall, curtain, wood frame, slats, sky light, lamp shade, lamp base, table top, table legs) are
paired between the photo and both cameras; each region gives brightness-quantile pairs (light->light, dark->dark
inside that object). A smooth 3-D mapping (thin-plate RBF in LAB) is fitted through all pairs and fades back to no
change far from any sampled colour. Applied to room pixels only (person masked). -> build/room_lut.npy (64^3, step 4)"""
import cv2, numpy as np
from scipy.interpolate import RBFInterpolator
ref = cv2.cvtColor(cv2.imread('assets/ref/brightness_ref.jpg'), cv2.COLOR_BGR2LAB).astype(np.float32)
def frame(f, k):
    c = cv2.VideoCapture(f); c.set(1, k); ok, fr = c.read(); return cv2.cvtColor(fr, cv2.COLOR_BGR2LAB).astype(np.float32)
F = frame('src/front.mp4', 500); S = frame('src/side.mp4', 2000)
R = {'wall': (300, 460, 480, 540), 'curtain': (880, 300, 980, 700), 'wood frame': (450, 395, 780, 425), 'slats': (500, 150, 760, 330),
     'shade': (160, 220, 300, 330), 'table': (80, 555, 380, 570), 'lamp base': (200, 420, 250, 500), 'table leg': (120, 640, 160, 780)}
OF = {'wall': (400, 690, 560, 760), 'curtain': (10, 300, 60, 800), 'wood frame': (188, 636, 548, 652), 'slats': (200, 200, 480, 420),
      'shade': (168, 440, 368, 570), 'table': (68, 786, 428, 798), 'lamp base': (228, 710, 278, 770), 'table leg': (100, 840, 140, 1000)}
def px(im, b): x0, y0, x1, y1 = b; return im[y0:y1, x0:x1].reshape(-1, 3)
X, Y, TAG = [], [], []
def pairs(src, dst, n=7):
    q = np.linspace(10, 90, n)
    for qq in q:
        ls = np.percentile(src[:, 0], qq); ld = np.percentile(dst[:, 0], qq)
        ms = np.abs(src[:, 0] - ls) < max(4, src[:, 0].std() * 0.3); md = np.abs(dst[:, 0] - ld) < max(4, dst[:, 0].std() * 0.3)
        X.append([ls, *src[ms, 1:].mean(0)]); Y.append([ld, *dst[md, 1:].mean(0)]); TAG.append(CUR[0])
CUR = ['']
for k in R:
    CUR[0] = k; d = px(ref, R[k])
    if k == 'slats': d_wood = d[d[:, 2] >= 140]; d_sky = d[d[:, 2] < 128]
    s = px(F, OF[k])
    if k == 'slats':
        s_wood = s[s[:, 0] < np.percentile(s[:, 0], 55)]; s_sky = s[s[:, 0] > np.percentile(s[:, 0], 80)]
        pairs(s_wood, d_wood); pairs(s_sky, d_sky, 4)
    else: pairs(s, d)
for v in (0, 255): X.append([v, 128, 128]); Y.append([v, 128, 128]); TAG.append('anchor')
TAG = np.array(TAG)     # black stays black, white stays white
X = np.array(X); Y = np.array(Y)
# smooth, blotch-free mapping: L by a monotone curve through the object pairs; a/b by a linear map in (a, b, L)
def pav(y, w):   # pool-adjacent-violators: best monotone fit
    blocks = [[v, wt, 1] for v, wt in zip(y, w)]; i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] > blocks[i + 1][0]:
            a, b = blocks[i], blocks[i + 1]; wt = a[1] + b[1]; blocks[i] = [(a[0] * a[1] + b[0] * b[1]) / wt, wt, a[2] + b[2]]; del blocks[i + 1]; i = max(i - 1, 0)
        else: i += 1
    return np.concatenate([[v] * n for v, _, n in blocks])
keep = TAG != 'table'   # the lit table top is the photo's lighting, not a tone rule
Xl, Yl, Tl = X[keep], Y[keep], TAG[keep]; o = np.argsort(Xl[:, 0])
wts = np.select([Tl[o] == 'anchor', Tl[o] == 'wood frame'], [20, 3], 1)
xs = np.arange(256.); Lc = np.interp(xs, Xl[o, 0], pav(Yl[o, 0], wts)); Lc = np.convolve(np.pad(Lc, 12, mode='edge'), np.ones(25) / 25, 'valid')
Lc = np.maximum.accumulate(Lc)
M = np.c_[X[:, 1] - 128, X[:, 2] - 128, X[:, 0] / 100, np.ones(len(X))]
coef = np.linalg.lstsq(M, np.c_[Y[:, 1] - 128, Y[:, 2] - 128], rcond=None)[0]
print('a/b map', coef.round(2).T.tolist())
g = np.arange(0, 256, 4, dtype=np.float32); G = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
out = np.empty_like(G); out[:, 0] = np.interp(G[:, 0], xs, Lc)
ab = np.c_[G[:, 1] - 128, G[:, 2] - 128, G[:, 0] / 100, np.ones(len(G))] @ coef
out[:, 1:] = ab + 128
wsky = np.clip((138 - G[:, 2]) / 8, 0, 1) * np.clip((G[:, 0] - 90) / 30, 0, 1)   # daylight through the blinds -> the photo's evening blue
out[:, 1] = out[:, 1] * (1 - wsky) + (G[:, 1] + 1) * wsky; out[:, 2] = out[:, 2] * (1 - wsky) + (G[:, 2] - 16) * wsky
out = np.clip(out, 0, 255).reshape(64, 64, 64, 3).astype(np.float32)
np.save('build/room_lut.npy', out)
from scipy.ndimage import map_coordinates
lut = lambda p: np.stack([map_coordinates(out[..., c], (p / 4).T, order=1, mode='nearest') for c in range(3)], -1)
for k in R:
    a = px(ref, R[k]).mean(0); b = px(F, OF[k]); print(f'{k:11s} photo {a.round()}  before {b.mean(0).round()}  after {lut(b).mean(0).round()}')

# ---- side camera -> the front camera's finished room (the owner chose the front view's look) ----
S = frame('src/side.mp4', 2000)
OS = {'wall': (150, 720, 500, 800), 'curtain': (660, 100, 800, 450), 'wood frame': (100, 650, 550, 680), 'slats': (300, 100, 590, 560),
      'shade': (1440, 460, 1650, 600), 'table': (1380, 815, 1740, 835), 'lamp base': (1510, 690, 1580, 790), 'table leg': (1430, 920, 1480, 1060)}
X, Y, TAG = [], [], []
for k in OS:
    CUR[0] = k; d = lut(px(F, OF[k])); s = px(S, OS[k])
    if k == 'slats':
        pairs(s[s[:, 0] < np.percentile(s[:, 0], 55)], d[d[:, 0] < np.percentile(d[:, 0], 55)])
        pairs(s[s[:, 0] > np.percentile(s[:, 0], 80)], d[d[:, 0] > np.percentile(d[:, 0], 80)], 4)
    else: pairs(s, d)
for v in (0, 255): X.append([v, 128, 128]); Y.append([v, 128, 128]); TAG.append('anchor')
X = np.array(X); Y = np.array(Y); TAG = np.array(TAG)
o = np.argsort(X[:, 0]); wts = np.select([TAG[o] == 'anchor', TAG[o] == 'wall'], [20, 3], 1)   # wall is the biggest area
Lc = np.interp(xs, X[o, 0], pav(Y[o, 0], wts)); Lc = np.maximum.accumulate(np.convolve(np.pad(Lc, 12, mode='edge'), np.ones(25) / 25, 'valid'))
M = np.c_[X[:, 1] - 128, X[:, 2] - 128, X[:, 0] / 100, np.ones(len(X))]
coef = np.linalg.lstsq(M, np.c_[Y[:, 1] - 128, Y[:, 2] - 128], rcond=None)[0]
outS = np.empty_like(G); outS[:, 0] = np.interp(G[:, 0], xs, Lc)
outS[:, 1:] = np.c_[G[:, 1] - 128, G[:, 2] - 128, G[:, 0] / 100, np.ones(len(G))] @ coef + 128
# window light: same blue as the front's
sl = px(S, OS['slats']); sky_s = sl[sl[:, 0] > np.percentile(sl[:, 0], 80)]; dl = lut(px(F, OF['slats'])); sky_t = dl[dl[:, 0] > np.percentile(dl[:, 0], 80)]
lin = np.c_[sky_s[:, 1] - 128, sky_s[:, 2] - 128, sky_s[:, 0] / 100, np.ones(len(sky_s))] @ coef + 128
sh = sky_t[:, 1:].mean(0) - lin.mean(0); bs = np.percentile(sky_s[:, 2], 70) + 6
wsky = np.clip((bs - G[:, 2]) / 8, 0, 1) * np.clip((G[:, 0] - 90) / 30, 0, 1)
outS[:, 1] += sh[0] * wsky; outS[:, 2] += sh[1] * wsky
outS = np.clip(outS, 0, 255).reshape(64, 64, 64, 3).astype(np.float32)
np.save('build/room_lut_side.npy', outS); np.save('build/room_lut_front.npy', out)
lutS = lambda p: np.stack([map_coordinates(outS[..., c], (p / 4).T, order=1, mode='nearest') for c in range(3)], -1)
print('side -> front, sky shift', sh.round(1))
for k in OS:
    a = lut(px(F, OF[k])).mean(0); b = px(S, OS[k]); print(f'{k:11s} front {a.round()}  side before {b.mean(0).round()}  after {lutS(b).mean(0).round()}')
