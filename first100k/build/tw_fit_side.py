"""Side camera -> 'True wisdom' colours. The side view can't be pixel-aligned to the front reference, so match statistics:
room pixels (segmenter background class) Lab mean/std -> reference room Lab mean/std; skin Lab mean/std -> reference skin.
Adds 'side' entry to build/tw_look.json."""
import sys, cv2, json, subprocess, numpy as np, mediapipe as mp
sys.path.insert(0, '/home/user/Btube/suit/build'); from skinlib import segmenter
R = '/home/user/Btube/first100k/'; sg = segmenter(False)
def grab(src, t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', 'scale=1920:1080:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(1080, 1920, 3).copy()
def stats(src, ts):
    bg, sk = [], []
    for t in ts:
        f = grab(src, t); cm = sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB))).confidence_masks
        lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
        b = cv2.resize(cm[0].numpy_view(), (1920, 1080)) > 0.95; s = cv2.resize(cm[3].numpy_view(), (1920, 1080)) > 0.9   # 3 = face skin
        bg.append(lab[b][::5]); sk.append(lab[s])
    bg = np.concatenate(bg); sk = np.concatenate(sk); return bg.mean(0), bg.std(0), sk.mean(0), sk.std(0)
rb, rbs, rs, rss = stats(R + 'assets/dl_truewisdom/true_wisdom.mp4', (3, 8, 12, 17, 22, 27))
sb, sbs, ss_, sss = stats(R + 'renders/side.mp4', (30, 60, 150, 300, 420, 500, 600))
J = json.load(open(R + 'build/tw_look.json'))
J['side'] = dict(bg_src=[sb.tolist(), sbs.tolist()], bg_ref=[rb.tolist(), rbs.tolist()], skin_src=[ss_.tolist(), sss.tolist()], skin_ref=[rs.tolist(), rss.tolist()])
json.dump(J, open(R + 'build/tw_look.json', 'w'), indent=1)
for k, a, b in (('room', (sb, sbs), (rb, rbs)), ('skin', (ss_, sss), (rs, rss))):
    print(f'{k}: side mean {np.round(a[0],1)} std {np.round(a[1],1)}  ->  ref mean {np.round(b[0],1)} std {np.round(b[1],1)}')
