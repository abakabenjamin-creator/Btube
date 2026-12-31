"""Soundtrack: one music cue per story section (crossfaded), ducked under the voice,
plus SFX: soft whoosh on every card entrance, cash chime on the big money reveals. Chapter cards get the whoosh as the paper tears.
Writes work/mix.wav (voice + music + sfx)."""
import json, subprocess
C = '/home/user/Btube/penny/'; M = C + 'assets/music/'
S = json.load(open(C + 'build/shots_timed.json')); D = S[-1]['c1']
EC = json.load(open(C + 'build/scenes.json')).get('endcard'); D += EC['dur'] if EC else 0   # music plays out under the end card
sec = []
for o in S:
    if not sec or o['sec'] != sec[-1][0]: sec.append([o['sec'], o['c0']])
start = {k: t for k, t in sec}
# section -> cue, gain (dB, before ducking). Mood follows the story.
CUES = [('HOOK', 'hook', 4), ('BRIDGE', 'story', -2), ('1 DOUBLING', 'explain1', -3), ('2 EARLY', 'build', -3),
        ('3 SIDE', 'caution', 0), ('4 ALONE', 'explain2', -1), ('5 PRICE', 'munger', -5), ('6 PEOPLE', 'story', -2), ('CLOSE', 'close', -5)]
# Monk 2: one cue per chapter; the heavy chapter (5) sits lower under him. PENNY set-up rides on the BRIDGE cue.
XF = 1.5
ins, fl = [], []
for i, (k, cue, g) in enumerate(CUES):
    t0 = start[k]; t1 = start[CUES[i + 1][0]] if i + 1 < len(CUES) else D
    a = max(0, t0 - XF / 2); b = min(D, t1 + XF / 2); L = b - a
    ins += ['-stream_loop', '-1', '-i', M + cue + '.wav']; j = len(ins) // 4 - 1
    fo = 4.0 if i == len(CUES) - 1 else XF
    fl.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{L:.3f},asetpts=PTS-STARTPTS,'
              f'volume={g}dB,afade=t=in:d={XF}:curve=qsin,afade=t=out:st={L - fo:.3f}:d={fo}:curve=qsin,adelay={int(a * 1000)}:all=1[m{i}]')
n = len(CUES)
fl.append(''.join(f'[m{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0,atrim=0:{D:.3f},volume=-9dB[mus]')
# SFX
sc = json.load(open(C + 'build/scenes.json'))
def wt(n, w):
    o = next(x for x in S if x['n'] == n); W = json.load(open(C + 'build/words.json'))
    return next(x['s'] for x in W if x['s'] >= o['t0'] - 0.1 and x['w'].strip().lower().startswith(w))
hits = [(c['t0'], 'whoosh', -15) for c in sc['cards']] + ([(EC['t0'], 'whoosh', -13)] if EC else [])
nums = {e['to']: e['at'] for c in sc['cards'] for e in c['els'] if e.get('type') == 'num'}
for v in (5368709, 8000000): hits.append((nums[v] - 0.05, 'cash', -17))     # day 30 penny, Ronald Read's estate
hits.append((next(x['t0'] for x in S if x['n'] == 71) + 0.15, 'cash', -17))  # Freedom's $400,000
if sc.get('bell') is not None:   # subscribe + bell prompt: click on Subscribe, click + ding on the bell (Mixkit #1113, #933)
    b = sc['bell']; hits += [(b + 1.05, 'click', -10), (b + 2.35, 'click', -10), (b + 2.38, 'bell', -14)]
base = len(ins) // 4
names = [f for f in ('whoosh', 'cash', 'stamp', 'click', 'bell') if any(h[1] == f for h in hits)]
for f in names: ins += ['-i', M + f'sfx_{f}.mp3']
fx = {f: base + i for i, f in enumerate(names)}
cnt = {k: sum(1 for h in hits if h[1] == k) for k in fx}
for k, j in fx.items(): fl.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={cnt[k]}' + ''.join(f'[{k}{q}]' for q in range(cnt[k])))
used = {k: 0 for k in fx}; tags = []
for i, (t, k, g) in enumerate(hits):
    q = used[k]; used[k] += 1
    fl.append(f'[{k}{q}]volume={g}dB,adelay={int(max(0, t) * 1000)}:all=1[h{i}]'); tags.append(f'[h{i}]')
fl.append(''.join(tags) + f'amix=inputs={len(tags)}:normalize=0,atrim=0:{D:.3f}[sfx]')
# voice, sidechain-duck the music under it
v = len(ins) // 2  # placeholder (index computed below)
import os; VB = C + 'voice/PennyCompound_voice_bleeped.wav'   # bleeped voice only exists when the script has curse words (censor.py)
ins += ['-i', VB if os.path.exists(VB) else C + 'voice/PennyCompound_voice.wav']; vi = base + len(names)
fl.append(f'[{vi}:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={D:.3f},asplit=2[v][vk]')
fl.append('[mus][vk]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=450:makeup=1[duck]')
fl.append('[duck]asplit=2[duck1][duckm]')
fl.append('[v][duck1][sfx]amix=inputs=3:normalize=0,alimiter=limit=0.95[out]')
cmd = ['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', C + 'work/mix.wav', '-map', '[duckm]', '-ac', '1', '-ar', '16000', C + 'work/bed.wav']
subprocess.run(cmd, check=True)
print('mix ok', len(hits), 'sfx')
