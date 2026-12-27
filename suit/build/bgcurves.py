"""Room colour match: per-channel LAB quantile curves from our background (front + side samples, person masked out)
to the owner's reference photo (assets/ref/bg_colour_ref.jpg) -> build/bgcurves.npy (3 x 256 lookup)"""
import cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
sg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='/home/user/Btube/ahead/models/selfie_multiclass.tflite'), output_confidence_masks=True))
S = []
for f, ks in (('src/front.mp4', [200, 1500, 3000, 4500]), ('src/side.mp4', [300, 1500, 2500])):
    c = cv2.VideoCapture(f)
    for k in ks:
        c.set(1, k); ok, fr = c.read()
        bg = sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view()
        bg = cv2.resize(bg, (fr.shape[1], fr.shape[0])) > 0.9
        S.append(cv2.cvtColor(fr, cv2.COLOR_BGR2LAB)[bg][::7])
src = np.concatenate(S); ref = cv2.cvtColor(cv2.imread('assets/ref/bg_colour_ref.jpg'), cv2.COLOR_BGR2LAB).reshape(-1, 3)
q = np.linspace(0, 100, 101); L = np.zeros((3, 256), np.float32)
for ch in range(3):
    a = np.percentile(src[:, ch], q); b = np.percentile(ref[:, ch], q)
    L[ch] = np.interp(np.arange(256), a, b)
L[0] = 0.25 * np.arange(256) + 0.75 * L[0]           # brightness: mostly matched, kept close to the room's own
np.save('build/bgcurves.npy', L); print('src mean', src.mean(0), 'ref mean', ref.mean(0))
