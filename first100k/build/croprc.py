"""Crop each source screenshot to its content (non-white area), padded to 16:9, so the quoted text fills the frame."""
import sys, numpy as np
from PIL import Image
D = '/home/user/Btube/first100k/assets/receipts/'
for n in sys.argv[1:]:
    im = Image.open(D + n + '.png').convert('RGB'); a = np.asarray(im).astype(int)
    m = (a.min(2) < 235); ys, xs = np.where(m)
    x0, x1 = np.percentile(xs, 1), np.percentile(xs, 99); y0, y1 = np.percentile(ys, 1), np.percentile(ys, 99)
    pad = 50; x0 -= pad; x1 += pad; y0 -= pad; y1 += pad
    w, h = x1 - x0, y1 - y0
    if w / h > 16 / 9: h = w * 9 / 16
    else: w = h * 16 / 9
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w = min(w, 1920); h = min(h, 1080)
    cx = min(max(cx, w / 2), 1920 - w / 2); cy = min(max(cy, h / 2), 1080 - h / 2)
    im.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((1920, 1080), Image.LANCZOS).save(D + n + '.png')
    print(n, int(w), int(h))
