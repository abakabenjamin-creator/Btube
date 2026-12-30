"""Bleep words in the voice (owner's request: we must not hear the word).
voice/First100K_voice.wav -> voice/First100K_voice_bleeped.wav.  usage: censor.py [sound] [out]
sounds: beep (classic TV 1 kHz), cuckoo (cuckoo-clock 'cu-ckoo'), hoot (deep owl/dove 'hooo'), coo (soft round 'coooo'), quack.
Spans are measured from the waveform, not Whisper."""
import sys, numpy as np, soundfile as sf
ROOT = '/home/user/Btube/first100k/'
SOUND = sys.argv[1] if len(sys.argv) > 1 else 'beep'
OUT = sys.argv[2] if len(sys.argv) > 2 else ROOT + 'voice/First100K_voice_bleeped.wav'
SPANS = [(390.86, 391.31)]          # "bitch" (Munger quote, shot 97): 'bi-' starts 390.88, '-tch' ends 391.28
y, sr = sf.read(ROOT + 'voice/First100K_voice.wav'); mono = y.ndim == 1
x = y if mono else y.mean(1); out = y.copy()
def env(t, a=0.01, r=0.03): return np.minimum(1, t / a) * np.minimum(1, (t[-1] - t) / r)
def tone(f0, t, h=(1,), vib=0.0):
    ph = 2 * np.pi * np.cumsum(f0 * (1 + vib * np.sin(2 * np.pi * 6 * t))) / sr
    return sum(a * np.sin((k + 1) * ph) for k, a in enumerate(h))
def make(n):
    t = np.arange(n) / sr; T = t[-1]
    if SOUND == 'beep': return tone(np.full(n, 1000.0), t) * env(t, 0.005, 0.01)
    if SOUND == 'coo': return tone(640 - 80 * t / T, t, (1, .22, .06), .015) * env(t, .03, .07)
    if SOUND == 'hoot': return tone(380 - 40 * t / T, t, (1, .3, .08), .02) * env(t, .04, .09)
    if SOUND == 'cuckoo':   # two notes, high then a major third lower, like a cuckoo clock
        s = np.zeros(n); m = int(n * 0.42); g = int(n * 0.10)
        t1 = t[:m]; s[:m] = tone(np.full(m, 784.0), t1, (1, .35, .1)) * env(t1, .008, .05)
        t2 = t[:n - m - g]; s[m + g:] = tone(np.full(n - m - g, 622.0), t2, (1, .35, .1)) * env(t2, .008, .08)
        return s
    if SOUND == 'quack':
        q, qs = sf.read(ROOT + 'assets/sfx/quack.wav'); q = q if q.ndim == 1 else q.mean(1)
        s = np.zeros(n); k = min(n, len(q)); s[:k] = q[:k]; s2 = np.zeros(n); off = int(0.22 * sr); k2 = min(n - off, len(q)); s2[off:off + k2] = q[:k2]
        return s + s2   # two quacks fill the word
    raise SystemExit('unknown sound ' + SOUND)
for a, b in SPANS:
    pad = 0.04; i0, i1 = int((a - pad) * sr), int((b + pad) * sr); n = i1 - i0
    g = np.ones(n); f = int(0.015 * sr); g[:f] = np.linspace(1, 0, f); g[f:-f] = 0; g[-f:] = np.linspace(0, 1, f)
    s = make(n); lvl = np.sqrt(np.mean(x[int((a - 1.5) * sr):int((b + 1.5) * sr)] ** 2)) * (1.1 if SOUND == 'beep' else 1.6)
    s = s / (np.max(np.abs(s)) + 1e-9) * lvl * np.sqrt(2)
    if mono: out[i0:i1] = out[i0:i1] * g + s
    else: out[i0:i1] = out[i0:i1] * g[:, None] + s[:, None]
sf.write(OUT, out, sr, subtype='PCM_16'); print('bleeped', SOUND, SPANS)
