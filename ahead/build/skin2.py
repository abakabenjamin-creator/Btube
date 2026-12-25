"""Reference-matched skin: global colour LUT (camera -> reference), then inside the skin mask each texture band
(pores / fine creases / blotches) is scaled per frame to the reference avatar's measured level, and skin tone is
pulled to the reference's. Eyes, brows, lips, beard, glasses untouched. usage: skin2.py in.mp4 lut.cube out.mp4 [f0 f1]"""
import sys, json, subprocess; sys.path.insert(0, '/home/user/Btube/ahead/build'); from facecommon import *
src, lut, dst = sys.argv[1:4]; F0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0; F1 = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9
T = json.load(open('/home/user/Btube/ahead/work/skin_targets.json'))['ref']; TB = np.array(T[:3]); TLAB = np.array(T[3:6])
c = cv2.VideoCapture(src); W, H, fps = int(c.get(3)), int(c.get(4)), c.get(5); c.release()
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'lut3d={lut}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', src,
                       '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', dst], stdin=subprocess.PIPE)
fl = landmarker(); n = 0; last = None; G = None; D = None; log = []
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3 or n >= F1: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    if n < F0: n += 1; continue
    r = fl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), int(n * 1000 / fps))
    if r.face_landmarks: last = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
    if last is not None:
        P = last; k = (P[:, 0].max() - P[:, 0].min()) / 224
        x0, y0 = np.maximum(P.min(0) - 50, 0).astype(int); x1, y1 = np.minimum(P.max(0) + 50, [W, H]).astype(int)
        roi = f[y0:y1, x0:x1]; Q = P - [x0, y0]
        lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB).astype(np.float32); g = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).astype(np.float32)
        m = skin_mask(g.shape, Q, g); core = m > 0.9
        if core.sum() > 500:
            B = bands(lab[..., 0], k)
            gain = np.clip(TB / np.array([B[i][core].std() + 1e-6 for i in range(3)]), 0.45, 1.5)
            d = np.clip((TLAB - lab[core].mean(0)) * 1.0, [-14, -6, -6], [14, 6, 6])
            G = gain if G is None else 0.85 * G + 0.15 * gain; D = d if D is None else 0.9 * D + 0.1 * d   # smoothed: no flicker
            new = lab.copy(); new[..., 0] = B[3] + G[0] * B[0] + G[1] * B[1] + G[2] * B[2]; new += D
            mf = cv2.GaussianBlur(m, (0, 0), 3 * k)[..., None]
            lab = lab * (1 - mf) + new * mf
            f[y0:y1, x0:x1] = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
            if n % 250 == 0: log.append((n, np.round(G, 2).tolist(), np.round(D, 1).tolist()))
    wr.stdin.write(f.tobytes()); n += 1
wr.stdin.close(); wr.wait(); print('frames', n - F0); [print(*l) for l in log[:6]]
