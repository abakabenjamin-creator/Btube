"""Sound (Monk 1 style): building suspense score under the cold open, then very low lo-fi hip hop for the rest;
music ducked under every spoken line (the voice always wins), near-drop right before the big reveals;
sparing SFX: soft whoosh on framework cards, subtle hit on principle cards, light tick on counters,
soft taps on the calculator, low thud on red numbers.  Music: Mixkit (free license, YouTube OK).
dialog_clear.wav + music + sfx -> work/mix.wav"""
import json, subprocess, numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
from scipy.io import wavfile
ROOT = '/home/user/Btube/suit'; SR = 48000
SD = json.load(open(f'{ROOT}/build/sound.json')); DUR = SD['end']; N = int(DUR * SR)
sr, d = wavfile.read(f'{ROOT}/work/dialog_clear.wav'); d = d.astype(float) / (32768 if d.dtype == np.int16 else 1)
if d.ndim > 1: d = d.mean(1)
d = np.pad(d, (0, max(0, N - len(d))))[:N]
def load(f):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    return x.reshape(-1, 2).astype(float)
def rmsnorm(x, db=-20): return x * 10 ** (db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9)
db = lambda x: 10 ** (x / 20)
mavg = lambda x, n: uniform_filter1d(x, max(1, int(n)), mode='nearest')
t = np.arange(N) / SR; CE = SD['cold_end']
# ---- suspense (cold open): the building part of the track, ending as the first framework lands
sus = rmsnorm(load(f'/home/user/Btube/ahead/assets/music/616.mp3')[int(150 * SR):]); L1 = int((CE + 1.5) * SR)
sus = sus[:L1] if len(sus) >= L1 else np.pad(sus, ((0, L1 - len(sus)), (0, 0)))
# ---- lo-fi: looped with 2 s crossfades
lo = rmsnorm(load(f'/home/user/Btube/ahead/assets/music/134.mp3')); lo = lo[:int((len(lo) / SR - 4) * SR)]   # skip the tail fade
XF = int(2 * SR); need = N - int((CE - 1.0) * SR); bed = lo.copy()
while len(bed) < need:
    r = np.linspace(0, 1, XF)[:, None]; bed = np.concatenate([bed[:-XF], bed[-XF:] * (1 - r) + lo[:XF] * r, lo[XF:]])
bed = bed[:need]
mus = np.zeros((N, 2)); a = int((CE - 1.0) * SR)
fx = np.clip((t - (CE - 1.0)) / 2.0, 0, 1)[:, None]
mus[:L1] += sus * (1 - fx[:L1])
mus[a:] += bed * fx[a:]
# ---- ducking: music ~14 dB under the voice while he speaks, a little up in the gaps
act = mavg((np.sqrt(mavg(d ** 2, 0.05 * SR)) > 0.01).astype(float), 0.5 * SR)
lvl = np.where(t < CE, -6.0, -9.0) - 6.0 * act               # dB relative to the -20 dBFS normalised track
for r in SD['reveals']:                                        # near-drop right before the reveal
    lvl += np.where((t > r - 1.0) & (t < r + 0.05), -24.0 * np.clip((t - (r - 1.0)) / 0.3, 0, 1), 0)
g = mavg(db(lvl), 0.12 * SR) * np.minimum(1, t / 1.0) * np.clip((DUR - t) / 2.0, 0, 1)
mus *= g[:, None]
# ---- SFX (synthesised, sparing)
rng = np.random.default_rng(7)
def env(n, a, dcy): k = np.arange(n) / SR; return np.minimum(1, k / a) * np.exp(-k / dcy)
def whoosh():
    n = int(0.45 * SR); x = rng.standard_normal(n); k = np.arange(n) / n; y = np.zeros(n)
    for j in range(0, n, 480):   # band sweeping up then down
        f = 400 + 2600 * np.sin(np.pi * min(1, (j + 240) / n))
        sos = butter(2, [max(80, f * 0.6), min(20000, f * 1.6)], 'bandpass', fs=SR, output='sos'); y[j:j + 480] = sosfilt(sos, x[j:j + 480])
    return y * np.sin(np.pi * k) ** 1.5 * db(-26) / (np.abs(y).max() + 1e-9) * 3
def hit():
    n = int(0.7 * SR); k = np.arange(n) / SR
    y = 0.8 * np.sin(2 * np.pi * 62 * k) * np.exp(-k / 0.16) + 0.25 * sosfilt(butter(2, 1800, 'lowpass', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-k / 0.02)
    return y / np.abs(y).max() * db(-17)
def tick(f=2400, lv=-26):
    n = int(0.03 * SR); k = np.arange(n) / SR; y = np.sin(2 * np.pi * f * k) * np.exp(-k / 0.006); return y * db(lv)
def thud():
    n = int(0.5 * SR); k = np.arange(n) / SR; y = (np.sin(2 * np.pi * 46 * k) + 0.4 * np.sin(2 * np.pi * 92 * k)) * np.exp(-k / 0.12) * np.minimum(1, k / 0.004)
    return y / np.abs(y).max() * db(-15)
BANK = {'whoosh': whoosh, 'hit': hit, 'tick': lambda: tick(), 'tap': lambda: tick(1700, -33), 'thud': thud}
fxl = np.zeros(N); cnt = {}
for kind, at in SD['sfx']:
    y = BANK[kind](); s0 = int(max(0, at - (0.18 if kind == 'whoosh' else 0)) * SR); s1 = min(N, s0 + len(y)); fxl[s0:s1] += y[:s1 - s0]; cnt[kind] = cnt.get(kind, 0) + 1
mix = np.stack([d, d], 1) + mus + fxl[:, None]
mix /= max(1, np.abs(mix).max() / 0.98)
wavfile.write(f'{ROOT}/work/mix.wav', SR, mix.astype(np.float32))
r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12); sp = act > 0.9
print(f'voice {r(d[sp]):.1f} dBFS | music under voice {r(mus[sp, 0]):.1f}, in gaps {r(mus[act < 0.1, 0]):.1f} | sfx {cnt}')
