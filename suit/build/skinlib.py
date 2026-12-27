"""shared: face landmarks, skin mask, band decomposition scaled to face size"""
import cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
M = '/home/user/Btube/ahead/models/'
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
L_EYE = [33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]; R_EYE = [362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]
L_BROW = [70,63,105,66,107,55,65,52,53,46]; R_BROW = [300,293,334,296,336,285,295,282,283,276]
LIPS = [61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
NOSTR = [98,97,2,326,327,294,278,344,440,275,4,45,220,115,48,64]
def landmarker(video):
    return vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=M + 'face_landmarker.task'),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE, num_faces=1, min_face_detection_confidence=0.3, min_tracking_confidence=0.3))
def segmenter(video):
    return vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=M + 'selfie_multiclass.tflite'),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE, output_confidence_masks=True))
def poly(m, pts, val, grow=0):
    pts = np.array(pts, np.float32)
    if grow: c = pts.mean(0); pts = c + (pts - c) * (1 + grow)
    cv2.fillPoly(m, [pts.astype(np.int32)], val)
def skinmask(roi, Q):
    m = np.zeros(roi.shape[:2], np.float32); poly(m, Q[OVAL], 1.0)
    for part, g in ((L_EYE, 0.7), (R_EYE, 0.7), (L_BROW, 0.4), (R_BROW, 0.4), (LIPS, 0.18), (NOSTR, 0.05)): poly(m, Q[part], 0.0, g)
    gray = cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    sk = np.median(gray[m > 0.5]) if (m > 0.5).any() else 120
    m *= np.clip((gray - sk * 0.55) / (sk * 0.2), 0, 1)
    lab = cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    m *= np.clip((np.hypot(lab[..., 1] - 128, lab[..., 2] - 128) - 7) / 5, 0, 1)
    return m, sk
def bands(roi, fw):
    s1, s2, s3 = fw * 0.005, fw * 0.025, fw * 0.08
    b1 = cv2.GaussianBlur(roi, (0, 0), s1); b2 = cv2.GaussianBlur(roi, (0, 0), s2); b3 = cv2.GaussianBlur(roi, (0, 0), s3)
    return roi - b1, b1 - b2, b2 - b3, b3        # fine pores | wrinkles+marks | blotches | tone
