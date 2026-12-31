# Loudness, music-bed and SFX evidence from work/audio16k.wav using whisper word timings.
import json, wave, numpy as np
sr = 16000
a = np.frombuffer(wave.open("work/audio16k.wav").readframes(10**10), dtype=np.int16).astype(np.float32) / 32768
T = json.load(open("work/transcript.json"))
words = [w for s in T for w in s["words"]]
ADS = [(317.7, 421.9), (667.8, 674.95), (934.85, 942.25), (1265, 1e9)]
speech = np.zeros(int(len(a) / sr * 10) + 1, bool)          # 100 ms grid
for st, en, _ in words: speech[int(st * 10):int(en * 10) + 1] = True
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
SEG = [("Hook", 0, 38.6), ("L1", 38.6, 135.5), ("L2", 135.5, 317.7), ("L3", 422.1, 552.2), ("L4", 552.2, 631.5),
       ("L5", 631.5, 798.0), ("L6", 798.0, 934.8), ("L6b", 942.3, 961.1), ("L7", 961.1, 1103.3), ("L8", 1103.3, 1207.8), ("Close", 1207.8, 1265)]
print("seg   speech dBFS | gap dBFS (n gaps>=0.4s) | gap low<200Hz / mid 200-2k / high>2k energy share")
for n, s0, s1 in SEG:
    sp = [a[int(i*sr/10):int((i+1)*sr/10)] for i in range(int(s0*10), int(s1*10)) if speech[i]]
    gp = [i for i in range(int(s0*10)+2, int(s1*10)-2) if not speech[i-2:i+3].any()]   # >=0.5s silence windows
    g = np.concatenate([a[int(i*sr/10):int((i+1)*sr/10)] for i in gp]) if gp else np.zeros(10)
    F = np.abs(np.fft.rfft(g[:sr*20] if len(g) > sr*20 else g)) ** 2; f = np.fft.rfftfreq(len(F)*2-2 if len(F)>1 else 2, 1/sr)[:len(F)]
    tot = F.sum() + 1e-12
    print(f"{n:5} {db(np.concatenate(sp)):6.1f} | {db(g):6.1f} ({len(gp)/10:5.1f}s) | {F[f<200].sum()/tot:4.2f} / {F[(f>=200)&(f<2000)].sum()/tot:4.2f} / {F[f>=2000].sum()/tot:4.2f}")
