"""Real Acent#1 catch-up voice, Monk 1 delivery: brisk natural speech, short even pauses
(comma ~0.28 s, sentence ~0.40 s, new paragraph/reply ~0.65 s). No extra beats before lessons or the closing:
the [pause] tag silences are trimmed to the normal gap. Seamless room tone, 20 ms crossfades, click repair, gentle clean-up."""
import json,re,difflib,subprocess,sys,numpy as np,soundfile as sf,scipy.signal as ss
B='/home/user/Btube/catchup/real1b/'; TEMPO=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
GAP={'comma':0.25,'sent':0.5,'para':1.0}   # HeyGen professional-voice break unit 0.5 s
n=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
def tokens(i):
    out=[]
    for pi,p in enumerate(open(B+f'part{i}.txt').read().strip().split('\n\n')):
        tk=[t for t in p.split() if t!='[pause]']
        for j,t in enumerate(tk): out.append(dict(t=t,par_end=j==len(tk)-1))
    return out
segs=[]  # list of (audio array, gap_after)
for i in (1,2):
    y,sr=sf.read(B+f'part{i}.wav'); y=y if y.ndim==1 else y.mean(1)
    # repair sample-level clicks
    d2=np.abs(np.diff(y,2)); w5=int(sr*0.005); loc=np.sqrt(np.convolve(d2**2,np.ones(w5)/w5,'same'))+1e-6
    for k in np.where((d2>8*loc)&(d2>0.002))[0]:
        a,b=k-24,k+26
        if a>4 and b<len(y)-4: xs=np.r_[a-4:a,b:b+4]; y[a:b]=np.polyval(np.polyfit(xs-a,y[xs],3),np.arange(a,b)-a)
    W=[w for w in json.load(open(B+f'words{i}.json')) if w['text'].lower()!='pause']; T=tokens(i)
    # HeyGen words drop punctuation and may split hyphenated tokens: align by normalized characters
    sm=difflib.SequenceMatcher(None,[n(t['t']) for t in T],[n(w['text']) for w in W],autojunk=False)
    for op,a1,a2,b1,b2 in sm.get_opcodes():
        if op=='equal':
            for k in range(a2-a1): T[a1+k]['s'],T[a1+k]['e']=W[b1+k]['start_time'],W[b1+k]['end_time']
        else:
            if b2>b1:
                for k in range(a1,a2): T[k]['s'],T[k]['e']=W[b1]['start_time'],W[b2-1]['end_time']
    assert all('s' in t for t in T),[t['t'] for t in T if 's' not in t]
    # energy-refine the end of each token into the following gap (keep tails/breath-free consonants)
    h=sr//200; env=np.sqrt(np.convolve(y**2,np.ones(h)/h,'same')); thr=10**((np.percentile(20*np.log10(env[::h]+1e-9),80)-42)/20)
    for t in T: t['s']+=0.10; t['e']+=0.17        # HeyGen word timings run early vs the audio (measured: +0.10 start, +0.17 end)
    E=lambda x: env[min(max(int(x*sr),0),len(env)-1)]
    def back(x,floor):                           # walk a start back to where sound begins, stepping over dips < 0.1 s
        q=x; last=x
        while q>floor and last-q<0.10:
            if E(q)>thr: last=q
            q-=0.005
        return max(last-0.02,floor)
    def fwd(x,lim):                              # walk an end forward past the word, over dips < 0.1 s (keeps "-ch", "-ng" releases)
        q=x; last=x
        while q<lim and q-last<0.10:
            if E(q)>thr: last=q
            q+=0.005
        return last
    a=back(T[0]['s'],0)
    for k,t in enumerate(T):
        nxt=T[k+1]['s'] if k<len(T)-1 else None; g=(nxt-t['e']) if nxt else 1; p=t['t']
        kind='para' if t['par_end'] else 'sent' if re.search(r'[.!?]["”]?$',p) else 'comma' if re.search(r'[,;:]["”]?$',p) else None
        if kind or g>0.18:
            lim=(nxt-0.04) if nxt else len(y)/sr
            e=min(fwd(t['e'],lim)+0.05,lim)
            segs.append([y[int(a*sr):int(e*sr)],GAP[kind] if kind else min(g,0.15),sr])
            if nxt: a=back(nxt,e)
# seamless room tone from both parts' quietest 10 ms frames
allq=[]
for i in (1,2):
    y,sr=sf.read(B+f'part{i}.wav'); h=sr//100; e=np.sqrt(np.convolve(y**2,np.ones(h)/h,'same'))[::h]
    q=np.where(20*np.log10(e+1e-9)<np.percentile(20*np.log10(e+1e-9),8))[0]; allq.append(np.concatenate([y[f*h:(f+1)*h] for f in q]))
qa=np.concatenate(allq); fr,P=ss.welch(qa,sr,nperseg=2048); fir=ss.firwin2(1025,fr/(sr/2),np.sqrt(P/P.max()))
nz=ss.lfilter(fir,1,np.random.default_rng(7).standard_normal(sr*60)); nz*=np.sqrt((qa**2).mean()/(nz**2).mean()); pos=[0]
def sil(d):
    m=int(d*TEMPO*sr); a=pos[0]%(len(nz)-m-1); pos[0]+=m+977; return nz[a:a+m].copy()
def ola(parts,ms=20):
    k=int(sr*ms/1000); o=parts[0].copy(); th=np.linspace(0,np.pi/2,k)
    for p in parts[1:]:
        if len(p)<2*k or len(o)<2*k: o=np.concatenate([o,p]); continue
        o[-k:]=o[-k:]*np.cos(th)+p[:k]*np.sin(th); o=np.concatenate([o,p[k:]])
    return o
parts=[sil(0.3)]
for j,(seg,gap,_) in enumerate(segs):
    parts.append(seg)
    if j==len(segs)-1: parts.append(sil(0.8))
    elif segs[j][1]==GAP['para'] and j==len(segs)//2: parts.append(sil(gap+0.02))
    else: parts.append(sil(gap+0.02))
z=ola(parts); sf.write('/tmp/claude-0/s/922843399057/scratchpad/r1_pre.wav',z,sr)
st=f'rubberband=tempo={TEMPO}:pitchq=quality:transients=mixed:detector=soft:window=short:phase=independent:formant=preserved,' if TEMPO!=1.0 else ''
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/claude-0/s/922843399057/scratchpad/r1_pre.wav','-af',st+'highpass=f=70,afftdn=nr=6:nf=-62:tn=1,deesser=i=0.25:m=0.5:f=0.5,loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',B+'Catchup_RealAcent1_natural.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'Catchup_RealAcent1_natural.wav','-b:a','192k',B+'Catchup_RealAcent1_natural.mp3'],check=True)
d=len(sf.read(B+'Catchup_RealAcent1_natural.wav')[0])/48000; print('segments',len(segs),'duration %.1f s, %.0f wpm overall'%(d,1190/d*60))
