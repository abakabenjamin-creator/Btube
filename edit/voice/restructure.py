"""Restructure Ben's voice sample to the Monk-style delivery guide:
~156 wpm overall, fast transitions, slow lessons, short frequent pauses,
growing pauses into the close, one emphasised word per key line.
Voice is untouched apart from tempo (pitch preserved, formants preserved)."""
import json, subprocess, sys, numpy as np, soundfile as sf
src, words, out = sys.argv[1:4]
x, sr = sf.read(src); W = json.load(open(words))
fr = int(sr * .005)
env = np.sqrt(np.convolve(x ** 2, np.ones(fr) / fr, 'same'))
db = lambda a, b: 20 * np.log10(env[int(a * sr):int(b * sr)] + 1e-9)

def cut(i):  # quietest point between word i and i+1
    a, b = W[i]['e'] - .06, W[i + 1]['s'] + .06
    if b <= a: a, b = (a + b) / 2 - .05, (a + b) / 2 + .05
    seg = db(a, b); return a + np.argmin(seg) * (b - a) / len(seg)

def bounds(i, j):
    a = 0.0 if i == 0 else cut(i - 1)
    b = len(x) / sr if j == len(W) - 1 else cut(j)
    d = db(a, b); thr = d.max() - 42; k = np.where(d > thr)[0]
    step = (b - a) / len(d)
    return max(a, a + k[0] * step - .025), min(b, a + k[-1] * step + .04)

# phrase plan: (first, last, target speaking wpm or None=keep, pause after, {word: (semitones, dB, stretch)})
N, T, L, C = 178, 250, 118, 112          # normal, transition, lesson, closing
P = [
 (0, 10, 185, .30, {}), (11, 18, 185, .38, {16: (0, 1.5, 1.3)}),
 (19, 22, 170, .40, {20: (1.5, 2.5, 1.0)}),
 (23, 25, 150, .40, {}), (26, 28, 150, .40, {}), (29, 31, 140, .45, {29: (2.0, 3.0, 1.8)}),   # list of three
 (32, 35, 135, .45, {32: (2.0, 3.0, 1.2)}),
 (36, 39, L, .60, {38: (1.0, 2.0, 1.5)}),                                                     # lesson
 (40, 55, N, .35, {50: (2.0, 3.0, 1.3)}),
 (56, 64, N, .45, {}),
 (65, 69, 190, .25, {}), (70, 73, 185, .30, {}), (74, 75, 175, .35, {75: (1.5, 2.0, 1.2)}),
 (76, 81, 185, .25, {}), (82, 86, 185, .25, {}), (87, 93, 180, .50, {91: (1.5, 2.0, 1.6)}),
 (94, 99, T, .35, {}),                                                                        # transition
 (100, 103, 170, .25, {}), (104, 106, 165, .35, {}),
 (107, 109, 190, .30, {109: (1.0, 1.5, 1.0)}), (110, 113, 190, .40, {}),
 (114, 119, N, .25, {}), (120, 122, 165, .25, {122: (1.0, 1.5, 1.6)}), (123, 129, N, .60, {}),
 (130, 135, L, .40, {135: (1.5, 2.0, 1.0)}), (136, 138, L, .35, {138: (1.5, 2.0, 1.0)}),
 (139, 144, L, .65, {140: (0.5, 1.5, 1.2)}),                                                  # lesson punch
 (145, 151, 230, .30, {}),                                                                    # transition
 (152, 155, 160, .50, {154: (1.0, 2.0, 2.2)}),
 (156, 161, T, .40, {}),                                                                      # transition
 (162, 165, 150, .30, {}), (166, 167, 140, .50, {167: (2.0, 3.0, 1.3)}),
 (168, 171, C, .80, {170: (2.0, 3.0, 1.2)}), (172, 176, C, .90, {}),                          # closing, growing pauses
 (177, 177, C - 8, .60, {177: (0.5, 1.0, 1.0)}), (178, 179, C - 12, 2.4, {}),
]
assert [p[0] for p in P] == [0] + [p[1] + 1 for p in P[:-1]] and P[-1][1] == len(W) - 1

def rb(seg, tempo, semis=0.0):
    pad = int(.08 * sr); y = np.concatenate([np.zeros(pad), seg, np.zeros(pad)])
    if abs(tempo - 1) < 1e-3 and semis == 0: return seg
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f64le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af',
        f'rubberband=tempo={tempo:.4f}:pitch={2 ** (semis / 12):.5f}:formant=preserved:pitchq=quality:transients=mixed:window=standard:smoothing=on',
        '-f', 'f64le', '-'], input=y.astype(np.float64).tobytes(), capture_output=True)
    z = np.frombuffer(p.stdout, np.float64); k = int(round(pad / tempo))
    return z[k:len(z) - k]

def xjoin(a, b, n=int(.006 * sr)):
    if len(a) < n or len(b) < n: return np.concatenate([a, b])
    r = np.linspace(0, 1, n); return np.concatenate([a[:-n], a[-n:] * (1 - r) + b[:n] * r, b[n:]])

def fade(s, n=int(.008 * sr)):
    s = s.copy(); n = min(n, len(s) // 2); r = np.linspace(0, 1, n); s[:n] *= r; s[-n:] *= r[::-1]; return s

out_parts, log, spk = [], [], 0.0
LIST={25,28}
for (i, j, tgt, pause, em) in P:
    if tgt not in (L, C, C - 8, C - 12, T) and tgt and tgt >= 150: tgt = tgt * 1.12
    if W[j]['w'].endswith(',') and j not in LIST: pause = min(pause, .12)
    elif W[j]['w'][-1] in '.?!' and pause <= .45: pause = .30
    a, b = bounds(i, j); n = j - i + 1
    wpm = n / (b - a) * 60
    tempo = 1.0 if tgt is None else float(np.clip(tgt / wpm, .62, 1.35))
    if tgt == T and wpm > tgt: tempo = 1.0     # already a quick bridge: leave it
    # split around emphasised words
    edges = [a]; kinds = []
    for k in range(i, j + 1):
        if k in em:
            s0 = a if k == i else cut(k - 1); s1 = b if k == j else cut(k)
            if s0 > edges[-1] + 1e-3: edges.append(s0); kinds.append(None)
            edges.append(s1); kinds.append(k)
    if b > edges[-1] + 1e-3: edges.append(b); kinds.append(None)
    seg = np.zeros(0)
    for (s0, s1), k in zip(zip(edges[:-1], edges[1:]), kinds):
        piece = x[int(s0 * sr):int(s1 * sr)]
        if k is None: y = rb(piece, tempo)
        else:
            st, g, stretch = em[k]; y = rb(piece, tempo / stretch, st) * 10 ** (g / 20)
        seg = xjoin(seg, y) if len(seg) else y
    seg = fade(seg); spk += len(seg) / sr
    out_parts += [seg, np.zeros(int(pause * sr))]
    log.append(f"{i:3d}-{j:3d} {wpm:4.0f}->{n / (len(seg) / sr) * 60:4.0f} wpm  pause {pause:.2f}  " + " ".join(W[q]['w'] for q in range(i, j + 1)))
y = np.concatenate([np.zeros(int(.1 * sr))] + out_parts[:-1] + [np.zeros(int(.05 * sr))])
y *= 10 ** ((-1.0) / 20) / max(1e-9, np.abs(y).max())
sf.write(out, y, sr, subtype='PCM_24')
print("\n".join(log))
print(f"total {len(y) / sr:.1f}s  overall {len(W) / (len(y) / sr) * 60:.0f} wpm  speaking-only {len(W) / spk * 60:.0f} wpm")
