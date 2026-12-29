"""Final cut: the 6%-faster take minus the lines the user crossed out, with pauses set by HeyGen's professional-voice guidance:
 the unit is a 0.5 s break; one break after a sentence, two where the friend answers or an important line must land,
 short natural breaks at commas, dead air trimmed, a spaced closing. Built from the dereverbed original, one 1.06x speech-tuned stretch."""
import json,re,subprocess,numpy as np,soundfile as sf,os
B='/home/user/Btube/catchup/'; T='/tmp/claude-0/s/922843399057/scratchpad/ps/'; os.makedirs(T,exist_ok=True); G=1.06; BR=0.5
M=json.load(open(B+'build/map.json')); toks=M['toks']; S=M['sents']
CUT=['Not the "I\'m fine" answer.',"That's the thing I've been learning.","Seriously, that takes courage.","Eventually, I learned",'Can you show me?"',
     "But then I remind myself","Everyone is fighting something","Small progress.","One percent better.",'He used to say, "Slowly',"The hardest part wasn't","There's never a perfect time."]
cut={next(s['k'] for s in S if s['txt'].startswith(c)) for c in CUT}
KS=[s for s in S if s['k'] not in cut]
LAND=["Most of the stuff that feels","People actually respect that more.","and I think the missing ingredient","We only see the highlights.","It's not exciting, but it adds up.","Now I think he was the smartest",
      "\"I'm listening to the day","I think I understand it","And I pressed it.","Waiting for the perfect time is a trap.","There's just now","Start small.","Start ugly.","Just start.","You can fix it as you go.","this is what life is about."]
CLOSE=next(i for i,s in enumerate(KS) if s['txt'].startswith('You know, this is nice.'))
has=lambda s,L: any(x in s['txt'] for x in L)
y,sr=sf.read(B+'build/orig_dry.wav'); y=y if y.ndim==1 else y.mean(1)
for t in toks:
    for kk in ('s','e','gs','ge'): t[kk]*=G
h=sr//100; e=20*np.log10(np.sqrt(np.convolve(y**2,np.ones(h)/h,'same')[::h])+1e-9)
q=np.where(e<np.percentile(e,8))[0]; tone=np.concatenate([y[f*h:(f+1)*h] for f in q])[:sr*3]
sil=lambda d: np.resize(tone,int(d*G*sr)).copy()           # pre-stretch length, so after the 1.06 stretch it is exactly d
def fade(x,ms=8):
    k=min(len(x)//2,int(sr*ms/1000)); w=np.linspace(0,1,k); x=x.copy(); x[:k]*=w; x[-k:]*=w[::-1]; return x
def end_gap(i):
    s=KS[i]; nxt=KS[i+1] if i+1<len(KS) else None; t=s['txt']
    if nxt is None: return 0
    if i>=CLOSE: return 3*BR if s['par_end'] else 2*BR          # closing: slow and spaced
    if s['par_end'] or has(s,LAND) or has(nxt,LAND) and not has(s,LAND): return 2*BR   # friend answers / a line lands
    return BR
out=[sil(0.3)]; log=[]
for i,s in enumerate(KS):
    ids=s['tok']; a=toks[ids[0]]['gs']; pieces=[]
    for j,ti in enumerate(ids[:-1]):
        g0,g1=toks[ti]['ge'],toks[ids[j+1]]['gs']
        if g1-g0>0.12:
            pieces.append(fade(y[max(0,int((a-0.02)*sr)):int((g0+0.03)*sr)]))
            comma=re.search(r'[,;:—-]["”]?$',toks[ti]['t']) is not None
            pieces.append(sil(min(max(g1-g0,0.15),0.3)/G if comma else min(g1-g0,0.15)/G)); a=g1
    pieces.append(fade(y[max(0,int((a-0.02)*sr)):int((toks[ids[-1]]['ge']+0.04)*sr)]))
    t0=sum(len(o) for o in out)/sr/G
    out.append(np.concatenate(pieces)); g=end_gap(i); out.append(sil(g))
    log.append(dict(txt=s['txt'],gap_after=g,t=round(t0,2)))
out.append(sil(0.8))
z=np.concatenate(out); sf.write(T+'pre.wav',z,sr)
subprocess.run(['ffmpeg','-v','error','-y','-i',T+'pre.wav','-af',f'rubberband=tempo={G}:pitchq=quality:transients=mixed:detector=soft:window=short:phase=independent:formant=preserved,loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',B+'Catchup_RawVoice_final.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'Catchup_RawVoice_final.wav','-b:a','192k',B+'Catchup_RawVoice_final.mp3'],check=True)
json.dump(log,open(B+'build/pauses_log.json','w'),indent=0)
from collections import Counter
print('kept sentences',len(KS),'cut',len(cut),'| breaks after sentences:',dict(Counter(l['gap_after'] for l in log)))
