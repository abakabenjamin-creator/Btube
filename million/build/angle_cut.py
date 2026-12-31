"""RULE: never render the full voice on an avatar angle. Each angle gets its own short audio with ONLY its own lines.
usage: angle_cut.py front|side
  front = FRONT + FRONT close-up shots (look 76), side = SIDE shots (look 77). VO lines are rendered on neither.
Writes voice/<angle>_cut.wav/.mp3 (that angle's shots, cut points +-PAD, overlaps merged, joined by GAP s of silence)
and build/<angle>_map.json {duration, fps, spans:[{t0, t1, r0}]}: timeline span t0..t1 sits at r0 in that render.
Upload voice/<angle>_cut.mp3 and render the look from it, then angle_expand.py <angle>.
Needs build/shots_timed.json (stage 5 word timing), so word timing comes before the avatar renders."""
import sys, json, subprocess, numpy as np, soundfile as sf
ROOT = '/home/user/Btube/million/'; PAD, GAP = 0.8, 0.6
ANG = sys.argv[1]; KEEP = {'front': ('F', 'FC'), 'side': ('S',)}[ANG]
S = json.load(open(ROOT + 'build/shots_timed.json'))
y, sr = sf.read(ROOT + 'voice/StopChasing1M_voice.wav'); D = len(y) / sr
spans = []
for o in S:
    if o['ang'] not in KEEP: continue
    a, b = max(0.0, o['c0'] - PAD), min(D, o['c1'] + PAD)
    if spans and a <= spans[-1][1] + GAP: spans[-1][1] = max(spans[-1][1], b)
    else: spans.append([a, b])
gap = np.zeros((int(GAP * sr),) + y.shape[1:]); parts, M, r = [], [], 0.0
ramp = lambda n, up: (np.linspace(0, 1, n) if up else np.linspace(1, 0, n))[(slice(None),) + (None,) * (y.ndim - 1)]
for i, (a, b) in enumerate(spans):
    if i: parts.append(gap); r += GAP
    seg = y[int(a * sr):int(b * sr)].copy(); f = int(0.01 * sr); seg[:f] *= ramp(f, 1); seg[-f:] *= ramp(f, 0)
    parts.append(seg); M.append(dict(t0=round(a, 3), t1=round(a + len(seg) / sr, 3), r0=round(r, 3))); r += len(seg) / sr
out = np.concatenate(parts); sf.write(ROOT + f'voice/{ANG}_cut.wav', out, sr)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ROOT + f'voice/{ANG}_cut.wav', '-b:a', '192k', ROOT + f'voice/{ANG}_cut.mp3'], check=True)
json.dump(dict(duration=round(D, 3), fps=25, spans=M), open(ROOT + f'build/{ANG}_map.json', 'w'), indent=1)
L = len(out) / sr / 60
print(f'{ANG}: {sum(1 for o in S if o["ang"] in KEEP)} shots -> {len(M)} spans, render {L:.2f} min instead of {D / 60:.2f} min '
      f'(~{L * 20:.0f} credits instead of ~{D / 60 * 20:.0f} at ~20 credits/min)')
