"""Bleep words in the voice with a soft synthesized 'coooo' (owner's request: we must not hear the word).
voice/First100K_voice.wav -> voice/First100K_voice_bleeped.wav.  Spans are measured from the waveform, not Whisper."""
import numpy as np, soundfile as sf
ROOT = '/home/user/Btube/first100k/'
SPANS = [(390.86, 391.31)]          # "bitch" (Munger quote, shot 97): 'bi-' starts 390.88, '-tch' ends 391.28
y, sr = sf.read(ROOT + 'voice/First100K_voice.wav'); mono = y.ndim == 1
x = y if mono else y.mean(1)
out = y.copy()
for a, b in SPANS:
    pad = 0.04; i0, i1 = int((a - pad) * sr), int((b + pad) * sr); n = i1 - i0; t = np.arange(n) / sr
    # silence the word with 15 ms fades so there is no click
    g = np.ones(n); f = int(0.015 * sr); g[:f] = np.linspace(1, 0, f); g[f:-f] = 0; g[-f:] = np.linspace(0, 1, f)
    # the 'coooo': round tone gliding 640 -> 560 Hz, soft vibrato, few harmonics (sounds like 'oo')
    f0 = 640 - 80 * (t / t[-1]); ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.015 * np.sin(2 * np.pi * 6 * t))) / sr
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    env = np.minimum(1, t / 0.03) * np.minimum(1, (t[-1] - t) / 0.07)
    lvl = np.sqrt(np.mean(x[int((a - 1.5) * sr):int((b + 1.5) * sr)] ** 2)) * 1.6   # sit at the voice's own level
    tone = tone / np.max(np.abs(tone)) * env * lvl * np.sqrt(2)
    if mono: out[i0:i1] = out[i0:i1] * g + tone
    else: out[i0:i1] = out[i0:i1] * g[:, None] + tone[:, None]
sf.write(ROOT + 'voice/First100K_voice_bleeped.wav', out, sr, subtype='PCM_16')
print('bleeped', SPANS)
