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
# seamless room tone: noise shaped to the spectrum and level of the quietest frames (no splices -> no clicks)
import scipy.signal as ss
q=np.where(e<np.percentile(e,8))[0]; qa=np.concatenate([y[f*h:(f+1)*h] for f in q])
fr,P=ss.welch(qa,sr,nperseg=2048); fir=ss.firwin2(1025,fr/(sr/2),np.sqrt(P/P.max()))
rng=np.random.default_rng(7); nz=ss.lfilter(fir,1,rng.standard_normal(sr*60)); nz*=np.sqrt((qa**2).mean()/(nz**2).mean())
_pos=[0]
def sil(d):                                                # pre-stretch length, so after the 1.06 stretch it is exactly d
    n=int(d*G*sr); a=_pos[0]%(len(nz)-n-1); _pos[0]+=n+977; return nz[a:a+n].copy()
# repair the few sample-level clicks already in the HeyGen take (cubic interpolation over 1 ms)
d2=np.abs(np.diff(y,2)); w5=int(sr*0.005); loc=np.sqrt(np.convolve(d2**2,np.ones(w5)/w5,'same'))+1e-6
for i in np.where((d2>8*loc)&(d2>0.002))[0]:
    a,b=i-24,i+26
    if a>4 and b<len(y)-4:
        xs=np.r_[a-4:a,b:b+4]; y[a:b]=np.polyval(np.polyfit(xs-a,y[xs],3),np.arange(a,b)-a)
fade=lambda x: x
def ola(parts,ms=20):                                      # equal-power 20 ms crossfades at every join
    k=int(sr*ms/1000); outp=parts[0].copy(); th=np.linspace(0,np.pi/2,k)
    for p in parts[1:]:
        if len(p)<2*k or len(outp)<2*k: outp=np.concatenate([outp,p]); continue
        outp[-k:]=outp[-k:]*np.cos(th)+p[:k]*np.sin(th); outp=np.concatenate([outp,p[k:]])
    return outp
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
            pieces.append(y[max(0,int((a-0.04)*sr)):int((g0+0.05)*sr)])
            comma=re.search(r'[,;:—-]["”]?$',toks[ti]['t']) is not None
            pieces.append(sil(min(max(g1-g0,0.15),0.3)/G if comma else min(g1-g0,0.15)/G)); a=g1
    pieces.append(y[max(0,int((a-0.04)*sr)):int((toks[ids[-1]]['ge']+0.06)*sr)])
    t0=sum(len(o) for o in out)/sr/G
    out.append(ola(pieces)); g=end_gap(i); out.append(sil(g+0.04))
    log.append(dict(txt=s['txt'],gap_after=g,t=round(t0,2)))
out.append(sil(0.8))
z=ola(out); sf.write(T+'pre.wav',z,sr)
subprocess.run(['ffmpeg','-v','error','-y','-i',T+'pre.wav','-af',f'rubberband=tempo={G}:pitchq=quality:transients=mixed:detector=soft:window=short:phase=independent:formant=preserved,highpass=f=70,afftdn=nr=6:nf=-62:tn=1,deesser=i=0.25:m=0.5:f=0.5,loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',B+'Catchup_RawVoice_final.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'Catchup_RawVoice_final.wav','-b:a','192k',B+'Catchup_RawVoice_final.mp3'],check=True)
json.dump(log,open(B+'build/pauses_log.json','w'),indent=0)
from collections import Counter
print('kept sentences',len(KS),'cut',len(cut),'| breaks after sentences:',dict(Counter(l['gap_after'] for l in log)))
