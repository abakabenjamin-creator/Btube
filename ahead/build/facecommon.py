import cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
L_EYE=[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]; R_EYE=[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]
L_BROW=[70,63,105,66,107,55,65,52,53,46]; R_BROW=[300,293,334,296,336,285,295,282,283,276]
LIPS=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
NOSTR=[98,97,2,326,327,294,278,344,440,275,4,45,220,115,48,64]
def landmarker(video=True):
    return vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/Btube/ahead/models/face_landmarker.task'),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE, num_faces=1, min_face_detection_confidence=0.3, min_tracking_confidence=0.3))
def poly(m, pts, val, grow=0):
    pts=np.array(pts,np.float32)
    if grow: c=pts.mean(0); pts=c+(pts-c)*(1+grow)
    cv2.fillPoly(m,[pts.astype(np.int32)],val)
def skin_mask(shape, Q, gray):
    """face oval minus eyes/brows/lips/nostrils, minus dark hair (beard, brows, frames) and strong edges; hard (unfeathered)"""
    m=np.zeros(shape,np.float32); poly(m,Q[OVAL],1.0)
    for part,g in ((L_EYE,0.6),(R_EYE,0.6),(L_BROW,0.35),(R_BROW,0.35),(LIPS,0.15),(NOSTR,0.05)): poly(m,Q[part],0.0,g)
    sk=np.median(gray[m>0.5]) if (m>0.5).any() else 120
    m*=np.clip((gray-sk*0.55)/(sk*0.2),0,1)
    e=cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(gray,(0,0),2.0),cv2.CV_32F)),(0,0),3)
    m*=np.clip(1-(e-16)/14,0,1)
    return m
def bands(x, k):
    """x float32 (HxW or HxWx3) -> [b0 finest, b1, b2, low]; scales relative to a 224 px wide face (k = facew/224)"""
    s=[0.7*k,1.5*k,4.0*k]; G=[x]+[cv2.GaussianBlur(x,(0,0),v) for v in s]
    return [G[0]-G[1],G[1]-G[2],G[2]-G[3],G[3]]
