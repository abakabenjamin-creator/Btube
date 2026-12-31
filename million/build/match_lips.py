"""Reuse existing avatar footage instead of new HeyGen renders (owner: "time the audio with the video that we have").
The First $100,000 renders (first100k/renders/front.mp4, side.mp4) are lip-synced to that video's full voice, on both
angles. For every span this angle needs (build/<angle>_map.json from angle_cut.py), find the stretch of that footage whose
speech rhythm (syllable envelope of the voice that drove it) best matches the new voice in the span, then write
renders/<angle>.mp4 on the new full timeline (black where the angle is unused), ready for look_run.sh.
usage: match_lips.py front|side      -> renders/<angle>.mp4 + build/<angle>_lips.json"""
import json, sys, subprocess, numpy as np, soundfile as sf, scipy.signal as ss
R = '/home/user/Btube/million/'; SRC = '/home/user/Btube/first100k/'
ANG = sys.argv[1]; FPS = 25; W, H = 1920, 1080

def env(path):
    y, sr = sf.read(path); y = y if y.ndim == 1 else y.mean(1)
    y = ss.sosfilt(ss.butter(4, [250, 3000], 'band', fs=sr, output='sos'), y)
    hop = sr // FPS; n = len(y) // hop
    e = np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-9)
    e = 20 * np.log10(e); e = np.clip(e - (e.max() - 45), 0, None)          # 45 dB window, silence = 0
    return ss.savgol_filter(e, 5, 2)                                         # keep syllable rhythm, drop jitter
tgt = env(R + 'voice/StopChasing1M_voice.wav'); src = env(SRC + 'voice/First100K_voice.wav')
M = json.load(open(R + f'build/{ANG}_map.json')); DUR = M['duration']
nsrc = int(646.72 * FPS) - 2; src = src[:nsrc]
used = np.zeros(nsrc)                                                         # how often each source frame is already used
cs, cs2 = np.r_[0, np.cumsum(src)], np.r_[0, np.cumsum(src ** 2)]
picks = []
for sp in sorted(M['spans'], key=lambda s: s['t0'] - s['t1']):              # longest spans choose first
    a, b = int(round(sp['t0'] * FPS)), int(round(sp['t1'] * FPS)); L = b - a
    t = tgt[a:b]; L = len(t); t = (t - t.mean()) / (t.std() + 1e-6)   # last span can run past the audio end
    num = np.correlate(src, t, 'valid')                                       # sum(src window * t)
    mu = (cs[L:] - cs[:-L]) / L; var = (cs2[L:] - cs2[:-L]) / L - mu ** 2
    score = num / L / np.sqrt(np.maximum(var, 1e-6))
    cu = np.r_[0, np.cumsum(used)]; ov = (cu[L:] - cu[:-L]) / L
    score = score[:len(ov)] - 0.6 * ov[:len(score)]                           # avoid reusing the same footage
    s = int(np.argmax(score)); used[s:s + L] += 1
    picks.append(dict(t0=a / FPS, t1=b / FPS, src=s / FPS, score=round(float(score[s]), 3)))
picks.sort(key=lambda p: p['t0'])
json.dump(picks, open(R + f'build/{ANG}_lips.json', 'w'), indent=0)
print(ANG, len(picks), 'spans, rhythm match mean %.2f min %.2f' % (np.mean([p['score'] for p in picks]), min(p['score'] for p in picks)),
      'reused frames %.0f%%' % (100 * (used > 1).sum() / max(1, (used > 0).sum())), flush=True)
# write the full-timeline render
NT = int(round(DUR * FPS)); FS = W * H * 3; black = bytes(FS)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', R + f'renders/{ANG}.mp4'], stdin=subprocess.PIPE)
f = 0
for p in picks:
    a, b = int(round(p['t0'] * FPS)), int(round(p['t1'] * FPS))
    while f < a: wr.stdin.write(black); f += 1
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.3f' % p['src'], '-i', SRC + f'renders/{ANG}.mp4', '-frames:v', str(b - a),
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    k = 0
    while k < b - a:
        buf = rd.stdout.read(FS)
        if len(buf) < FS: break
        wr.stdin.write(buf); k += 1; f += 1
    rd.wait()
    while k < b - a: wr.stdin.write(buf if len(buf) == FS else black); k += 1; f += 1   # pad (never expected)
while f < NT: wr.stdin.write(black); f += 1
wr.stdin.close(); wr.wait(); print('wrote', R + f'renders/{ANG}.mp4', f, 'frames', flush=True)
