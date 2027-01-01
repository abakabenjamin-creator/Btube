"""Reorder two adjacent shots on the finished timeline without new renders (owner: chapter title first).
Moves block B (shot NB) in front of block A (shot NA); everything outside [A.c0, B.c1] is untouched.
Remaps voice wav, words.json and shots_timed.json; the moved presenter shot keeps its old render time in 'src'."""
import json, sys, subprocess
R = '/home/user/Btube/penny/'; NA, NB = 81, 82
S = json.load(open(R + 'work/pre_swap/shots_timed.json')); W = json.load(open(R + 'work/pre_swap/words.json'))
ia = next(i for i, o in enumerate(S) if o['n'] == NA); A, B = S[ia], S[ia + 1]; assert B['n'] == NB
a0, m, b1 = A['c0'], A['c1'], B['c1']; assert abs(B['c0'] - m) < 1e-6
LB = b1 - m
def new(t):  # old time -> new time
    if a0 <= t < m: return t + LB            # A moves later
    if m <= t < b1: return t - (m - a0)      # B moves earlier
    return t
for o, sh in ((A, LB), (B, -(m - a0))):
    o['src'] = o['t0'] - o['c0']             # placeholder, replaced below
    old_c0 = o['c0']
    for k in ('t0', 't1', 'c0', 'c1'): o[k] = round(o[k] + sh, 3)
    o['src'] = round(old_c0, 3)              # base.py reads the presenter look at the old time
A['sec'] = B['sec']                          # after the chapter card, shot 81 belongs to chapter 3
S[ia], S[ia + 1] = B, A
for w in W: w['s'], w['e'] = round(new(w['s']), 3), round(new(w['e']), 3)
W.sort(key=lambda w: w['s'])
json.dump(S, open(R + 'build/shots_timed.json', 'w'), indent=1); json.dump(W, open(R + 'build/words.json', 'w'))
v = R + 'work/pre_swap/PennyCompound_voice.wav'
fc = (f"[0:a]atrim=0:{a0},asetpts=N/SR/TB[p];[0:a]atrim={m}:{b1},asetpts=N/SR/TB,afade=t=in:d=0.01,afade=t=out:st={LB-0.01}:d=0.01[b];"
      f"[0:a]atrim={a0}:{m},asetpts=N/SR/TB,afade=t=in:d=0.01,afade=t=out:st={m-a0-0.01}:d=0.01[a];[0:a]atrim={b1},asetpts=N/SR/TB[q];"
      "[p][b][a][q]concat=n=4:v=0:a=1[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-filter_complex', fc, '-map', '[o]', R + 'voice/PennyCompound_voice.wav'], check=True)
print('A', a0, m, '-> after B; B', m, b1, '-> at', a0)
