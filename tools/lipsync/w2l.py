"""Re-draw the mouth of existing avatar footage to new audio with Wav2Lip (GAN weights), on CPU.
Only frames inside the given spans are changed; only the mouth/jaw area is replaced (feathered), so the head,
eyes and room stay the original footage.
usage: w2l.py <video in> <audio wav> <spans json: [{t0,t1},...]> <video out> [--t0 A --t1 B]   (A/B: limit to a test range)"""
import sys, json, subprocess, numpy as np, cv2, torch, librosa, scipy.signal as ss, mediapipe as mp
sys.path.insert(0, '/home/user/Btube/tools/dl_wav2lip'); sys.path.insert(0, '/home/user/Btube/suit/build')
from models.wav2lip import Wav2Lip
from skinlib import landmarker
torch.set_num_threads(4)
vin, ain, spj, vout = sys.argv[1:5]
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
LIM0, LIM1 = arg('--t0', 0.0), arg('--t1', 1e9)
FPS, W, H, B = 25, 1920, 1080, 16
net = Wav2Lip(); net.load_state_dict(torch.load('/home/user/Btube/tools/dl_wav2lip/checkpoints/wav2lip_gan_sd.pt', weights_only=True)); net.eval()

# mel spectrogram exactly as Wav2Lip's audio.py / hparams.py
y, _ = librosa.load(ain, sr=16000)
y = ss.lfilter([1, -0.97], [1], y)
S = np.abs(librosa.stft(y=y, n_fft=800, hop_length=200, win_length=800))
S = 20 * np.log10(np.maximum(1e-5, librosa.filters.mel(sr=16000, n_fft=800, n_mels=80, fmin=55, fmax=7600) @ S)) - 20
mel = np.clip(8 * ((S + 100) / 100) - 4, -4, 4)
def melchunk(i):
    s = int(80.0 * i / FPS); s = min(s, mel.shape[1] - 16); return mel[:, s:s + 16]

spans = [(p['t0'], p['t1']) for p in json.load(open(spj))]
inside = lambda t: LIM0 <= t < LIM1 and any(a <= t < b for a, b in spans)
fl = landmarker(True)
JAW = [132, 58, 172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397, 288, 361]   # lower face outline
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', vin, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', vout], stdin=subprocess.PIPE)
FS = W * H * 3; n = 0; pend = []; box = None; done = 0

def flush():
    global pend
    if not pend: return
    faces = np.stack([p[2] for p in pend]); m = faces.copy(); m[:, 48:] = 0
    x = torch.from_numpy(np.concatenate([m, faces], 3).transpose(0, 3, 1, 2).astype(np.float32) / 255.)
    a = torch.from_numpy(np.stack([melchunk(p[1]) for p in pend])[:, None].astype(np.float32))
    with torch.no_grad(): out = (net(a, x).numpy().transpose(0, 2, 3, 1) * 255.).astype(np.uint8)
    for (f, i, _, bx, mask), o in zip(pend, out):
        x1, y1, x2, y2 = bx
        o = cv2.resize(o, (x2 - x1, y2 - y1), interpolation=cv2.INTER_LANCZOS4)
        reg = f[y1:y2, x1:x2].astype(np.float32)
        f[y1:y2, x1:x2] = (reg * (1 - mask) + o.astype(np.float32) * mask).astype(np.uint8)
        wr.stdin.write(f.tobytes())
    pend = []

while True:
    buf = rd.stdout.read(FS)
    if len(buf) < FS: break
    t = n / FPS
    if inside(t):
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        r = fl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), int(t * 1000))
        if r.face_landmarks:
            P = np.array([(l.x * W, l.y * H) for l in r.face_landmarks[0]])
            x1, x2 = P[:, 0].min(), P[:, 0].max(); y1, y2 = P[:, 1].min(), P[:, 1].max() + 10   # Wav2Lip pads 10 px below the chin
            b = np.array([x1, y1, x2, y2]); box = b if box is None else 0.6 * box + 0.4 * b     # steady box
            x1, y1, x2, y2 = [int(v) for v in box]
            face = cv2.resize(f[y1:y2, x1:x2], (96, 96), interpolation=cv2.INTER_AREA)
            # replace only the mouth/jaw area: polygon nose-bottom -> jaw, feathered
            mask = np.zeros((y2 - y1, x2 - x1), np.float32)
            poly = np.r_[P[JAW], [[P[454, 0], P[2, 1]], [P[234, 0], P[2, 1]]]] - [x1, y1]
            cv2.fillPoly(mask, [poly.astype(np.int32)], 1.0)
            k = max(3, int((x2 - x1) * 0.06) | 1); mask = cv2.GaussianBlur(cv2.erode(mask, np.ones((k, k))), (0, 0), k * 0.6)[..., None]
            pend.append((f, n, face, (x1, y1, x2, y2), mask)); done += 1
            if len(pend) == B: flush()
            n += 1; continue
    flush(); wr.stdin.write(buf); n += 1
    if n % 1000 == 0: print('frame', n, 'synced', done, flush=True)
flush(); wr.stdin.close(); wr.wait(); rd.kill(); print('done', n, 'synced', done, flush=True)
