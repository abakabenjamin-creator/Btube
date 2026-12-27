"""Clean presenter voice: the avatar render's own soundtrack is band-limited and smeared (sounds hollow / echoey).
The same lines were re-spoken by the same HeyGen voice + settings as clean studio TTS; here each phrase of the clean
take is aligned (MFCC DTW) to the avatar's audio and time-warped (WSOLA) onto it, so every syllable lands where his
lips move.  usage: cleanvoice.py front|side  -> src/<view>_clean.wav (48k mono, same length as the avatar audio)"""
import sys, json, subprocess, difflib, re, numpy as np, librosa
from scipy.io import wavfile
ROOT = '/home/user/Btube/suit'; V = sys.argv[1]; SR = 48000; FS = 16000; HOP = 80   # 5 ms feature hop
def load(f, sr):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                                        capture_output=True).stdout, np.int16).astype(float) / 32768
X = load(f'{ROOT}/src/{V}.mp4', SR); Y = load(f'{ROOT}/src/{V}_tts.wav', SR)
x16 = load(f'{ROOT}/src/{V}.mp4', FS); y16 = load(f'{ROOT}/src/{V}_tts.wav', FS)
PW = json.load(open(f'{ROOT}/build/{V}_words.json'))
TW = [dict(w=t['text'], s=t['start_time'], e=t['end_time']) for t in json.load(open(f'{ROOT}/src/{V}_tts.json'))['original_words'] if t['text'].strip()]
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
sm = difflib.SequenceMatcher(None, [norm(w['w']) for w in TW], [norm(w['w']) for w in PW], autojunk=False)
pair = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): pair[a + k] = b + k
print(V, 'tts words', len(TW), 'avatar words', len(PW), 'matched', len(pair))
# phrases of the clean take: split where it pauses >= 0.3 s
groups = [[0]]
for i in range(1, len(TW)):
    gap_av = (PW[pair[i]]['s'] - PW[pair[i - 1]]['e']) if (i in pair and i - 1 in pair) else 0
    (groups[-1].append(i) if TW[i]['s'] - TW[i - 1]['e'] < 0.3 and gap_av < 0.3 else groups.append([i]))
def mfcc(sig, a, b):
    s = sig[max(0, int(a * FS)):int(b * FS)]
    m = librosa.feature.mfcc(y=s, sr=FS, n_mfcc=20, n_fft=512, hop_length=HOP, n_mels=40)[1:]
    return (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)
OUT = np.zeros(len(X)); WIN = int(0.030 * SR); H = WIN // 2; TOL = int(0.008 * SR); w = np.hanning(WIN + 1)[:-1]
def wsola(src, tmap, n_out):
    """src samples, tmap(output_sample)->input_sample; overlap-add with best-match search"""
    out = np.zeros(n_out + WIN); norm_ = np.zeros(n_out + WIN); prev = None
    for o in range(0, n_out, H):
        c = int(tmap(o)); best = c
        if prev is not None:
            nat = prev + H                      # natural continuation of the last grain
            lo, hi = max(0, c - TOL), min(len(src) - WIN, c + TOL)
            if hi > lo:
                ref = src[nat:nat + WIN] if nat + WIN <= len(src) else None
                if ref is not None and len(ref) == WIN:
                    seg = src[lo:hi + WIN]; cc = np.correlate(seg, ref, 'valid'); best = lo + int(np.argmax(cc))
        best = int(np.clip(best, 0, len(src) - WIN)); out[o:o + WIN] += src[best:best + WIN] * w; norm_[o:o + WIN] += w; prev = best
    return out[:n_out] / np.maximum(norm_[:n_out], 1e-3)
# ---- one continuous alignment over the whole take (block-wise subsequence DTW, 10 ms features)
HOP = 160; FPS = FS / HOP
def feats(sig):
    m = librosa.feature.mfcc(y=sig, sr=FS, n_mfcc=20, n_fft=512, hop_length=HOP, n_mels=40)[1:]
    e = librosa.feature.rms(y=sig, frame_length=512, hop_length=HOP)
    m = np.vstack([m, 3 * np.log10(e + 1e-4)])          # loudness row keeps speech-vs-pause honest
    return (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)
FA, FB = feats(y16), feats(x16)            # A = clean take, B = avatar
SS = np.array([[1, 1], [1, 2], [2, 1], [1, 3], [3, 1]])
path = []; ta = 0; off = 0; BL = int(20 * FPS); KEEP = int(14 * FPS); M = int(4 * FPS)
while ta < FA.shape[1] - 1:
    a1 = min(FA.shape[1], ta + BL); b0 = max(0, ta + off - M); b1 = min(FB.shape[1], a1 + off + M)
    if not path:
        D, wp = librosa.sequence.dtw(X=FA[:, ta:a1], Y=FB[:, b0:b1], subseq=True, step_sizes_sigma=SS)
        wp = wp[::-1]; wp[:, 0] += ta; wp[:, 1] += b0
    else:      # start pinned to where the last block stopped, end free
        la, lb = path[-1]; b0 = int(lb) + 1
        D, steps = librosa.sequence.dtw(X=FA[:, ta:a1], Y=FB[:, b0:b1], subseq=False, step_sizes_sigma=SS, return_steps=True, backtrack=False)
        last_row = D[-1] / (D.shape[0] + np.arange(D.shape[1]) + 1)
        j = int(np.nanargmin(np.where(np.isfinite(last_row), last_row, np.inf)))
        wp = np.array(librosa.sequence.dtw_backtracking(steps, step_sizes_sigma=SS, subseq=True, start=j))[::-1]
        wp[:, 0] += ta; wp[:, 1] += b0
    last = a1 >= FA.shape[1]
    keep = wp if last else wp[wp[:, 0] < ta + KEEP]
    if len(keep) == 0: keep = wp[:1]
    path += [tuple(r) for r in keep]
    if last: break
    ta = int(keep[-1][0]) + 1; off = int(keep[-1][1]) - int(keep[-1][0])
P = np.array(path, float) / FPS              # (clean t, avatar t)
pt_u, idx = np.unique(P[:, 1], return_index=True); tt_u = np.maximum.accumulate(P[idx, 0])
k = 4; tt_s = np.convolve(np.pad(tt_u, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
tt_s = np.maximum.accumulate(tt_s)
n_out = min(len(X), int(pt_u[-1] * SR))
tmap = lambda o: np.interp(o / SR, pt_u, tt_s) * SR
OUT = np.zeros(len(X)); OUT[:n_out] = wsola(Y, tmap, n_out)
OUT[:int(pt_u[0] * SR)] = 0
rate = np.diff(tt_s) / np.maximum(np.diff(pt_u), 1e-3)
print(f'  path {len(P)} pts, clean->avatar rate median {np.median(rate):.2f}')
wavfile.write(f'{ROOT}/src/{V}_clean.wav', SR, (np.clip(OUT, -1, 1) * 32767).astype(np.int16))
# check: envelope correlation of clean vs avatar audio (lip-sync proxy)
def env(s): n = int(0.01 * SR); return np.sqrt((s[:len(s) // n * n].reshape(-1, n) ** 2).mean(1))
ea, eb = env(X), env(OUT); m = min(len(ea), len(eb)); ea, eb = ea[:m], eb[:m]
lags = range(-20, 21); cs = [np.corrcoef(ea[20:m - 20], eb[20 + l:m - 20 + l])[0, 1] for l in lags]
print('  envelope corr %.3f at lag %d ms (0 = in sync)' % (max(cs), 10 * list(lags)[int(np.argmax(cs))]))
