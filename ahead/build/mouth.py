"""Side camera: lip centre + face box per 0.2 s of the source -> build/mouth.json (source pixels, 1920x1080)."""
import sys, json, cv2, numpy as np, mediapipe as mp
sys.path.insert(0, '/home/user/Btube/ahead/build'); from facecommon import landmarker
cap = cv2.VideoCapture('/home/user/Btube/ahead/src/side_final.mp4'); fps = cap.get(5); lm = landmarker(True)
out = []; k = 0; step = max(1, round(fps / 5))
while True:
    ok, fr = cap.read()
    if not ok: break
    if k % step == 0:
        r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(k * 1000 / fps))
        if r.face_landmarks:
            Q = np.array([[p.x * 1920, p.y * 1080] for p in r.face_landmarks[0]])
            m = (Q[13] + Q[14]) / 2
            out.append([round(k / fps, 2), round(m[0], 1), round(m[1], 1), round(Q[:, 0].min(), 1), round(Q[:, 0].max(), 1), round(Q[:, 1].min(), 1), round(Q[:, 1].max(), 1)])
    k += 1
json.dump(out, open('/home/user/Btube/ahead/build/mouth.json', 'w'))
a = np.array(out); print(len(out), 'mouth x', np.percentile(a[:, 1], [5, 50, 95]), 'y', np.percentile(a[:, 2], [5, 50, 95]), 'face xmax', np.percentile(a[:, 4], [50, 95]), 'ymin', np.percentile(a[:, 5], [5, 50]))
