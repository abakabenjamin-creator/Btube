"""Give every shot in shots.py a start/end time on the final audio, by aligning script words to Whisper words."""
import json, re, sys, difflib
sys.path.insert(0, '/home/user/Btube/first100k'); from shots import SH
W = json.load(open('/home/user/Btube/first100k/build/words.json'))
norm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower())
hw = [norm(w['w']) for w in W]
toks, owner = [], []
for i, s in enumerate(SH):
    for t in s[2].split():
        n = norm(t)
        if n: toks.append(n); owner.append(i)
sm = difflib.SequenceMatcher(None, toks, hw, autojunk=False)
m = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): m[a + k] = b + k
first, last = {}, {}
for ti, sh in enumerate(owner):
    if ti in m: first.setdefault(sh, m[ti]); last[sh] = m[ti]
out = []
for i, s in enumerate(SH):
    out.append(dict(n=i + 1, sec=s[0], ang=s[1], text=s[2], vis=s[3],
                    t0=W[first[i]]['s'] if i in first else None, t1=W[last[i]]['e'] if i in last else None))
# fill gaps; make shots contiguous (each starts where the previous one ends)
# a shot with no matched word (e.g. all numbers, which Whisper writes as digits) fills the gap between its neighbours
for i, o in enumerate(out):
    if o['t0'] is None: o['t0'] = out[i - 1]['t1'] + 0.05 if i else max(0.0, W[0]['s'] - 0.05)
    if o['t1'] is None:
        nxt = next((x['t0'] for x in out[i + 1:] if x['t0'] is not None), None)
        o['t1'] = max(o['t0'] + 0.3, nxt - 0.05) if nxt is not None else o['t0'] + 0.5
for i in range(1, len(out)): out[i]['t0'] = max(out[i - 1]['t1'], min(out[i]['t0'], out[i]['t0']))
cut = [0.0] + [(out[i - 1]['t1'] + out[i]['t0']) / 2 for i in range(1, len(out))] + [W[-1]['e'] + 0.6]
for i, o in enumerate(out): o['c0'], o['c1'] = round(cut[i], 3), round(cut[i + 1], 3)
json.dump(out, open('/home/user/Btube/first100k/build/shots_timed.json', 'w'), indent=1)
miss = sum(1 for i in range(len(owner)) if i not in m); print('tokens', len(toks), 'unmatched', miss)
from collections import Counter; d = Counter()
for o in out: d[o['ang'][0] if o['ang'] != 'VO' else 'V'] += o['c1'] - o['c0']
T = out[-1]['c1']; print('total', round(T, 1), {k: f'{v / T:.0%}' for k, v in d.items()})
print('max shot', max(out, key=lambda o: o['c1'] - o['c0'])['n'], round(max(o['c1'] - o['c0'] for o in out), 1))
