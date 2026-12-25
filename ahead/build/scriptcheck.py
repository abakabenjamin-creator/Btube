"""Strict script check: transcribe the finished dialogue and diff it word by word against script.txt.
Every difference is reported (even one word) with its time; digits are normalised to words on both sides."""
import subprocess, json, re, difflib, sys, numpy as np
from faster_whisper import WhisperModel
exec(open('/home/user/Btube/ahead/build/edl.py').read().split('def toks')[0])   # spoken(), norm()
f = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Btube/ahead/work/dialog_clear.wav'
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m = WhisperModel('small.en', compute_type='int8')
seg, _ = m.transcribe(a, beam_size=5, word_timestamps=True, condition_on_previous_text=False)
H = []
for s in seg:
    for w in s.words:
        for part in w.word.replace('-', ' ').split():
            n = spoken(part)
            if n: H.append((n, w.start, part))
def stoks(s):
    out = []
    for x in s.replace('-', ' ').split():
        n = spoken(x)
        if n: out.append(n)
    return out
lines = open('/home/user/Btube/ahead/script.txt').read().strip().split('\n')
R = []; RL = []
for i, l in enumerate(lines):
    for t in stoks(l): R.append(t); RL.append(i)
# join number words so "fifty two" == "fiftytwo"
NW = set('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand'.split())
import re as _re
def isnum(k): return k in NW or bool(_re.fullmatch('(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)+', k))
def joinnums(seq, key):
    out = []
    for x in seq:
        k = key(x)
        if out and isnum(k) and out[-1][2]: out[-1] = (out[-1][0] + k, out[-1][1] + [x], True)
        else: out.append((k, [x], isnum(k)))
    return [(k, g) for k, g, _ in out]
RJ = joinnums(list(zip(R, RL)), key=lambda x: x[0]); HJ = joinnums(H, key=lambda x: x[0])
r = [x[0] for x in RJ]; h = [x[0] for x in HJ]
sm = difflib.SequenceMatcher(None, r, h, autojunk=False)
print(f'script {len(r)} tokens, heard {len(h)}, match {sm.ratio():.4f}')
bad = 0
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == 'equal': continue
    bad += 1
    t = HJ[j1][1][0][1] if j1 < len(HJ) else HJ[-1][1][0][1]
    para = RJ[i1][1][0][1] if i1 < len(RJ) else RJ[-1][1][0][1]
    print(f'{op:8s} @ {int(t//60)}:{t%60:05.2f}  para {para:2d} | script: {" ".join(r[i1:i2]) or "-":35s} | heard: {" ".join(h[j1:j2]) or "-"}')
print('differences:', bad)
