"""Fix the dragging lines and set every pause deliberately (HeyGen Script Tips + Monk 1 delivery):
 comma = short break, period = longer break, paragraph / friend's reply = a full beat, key lessons framed by pauses, slow spaced closing."""
import json,re,subprocess,numpy as np,soundfile as sf,os
B='/home/user/Btube/catchup/'; T='/tmp/claude-0/s/922843399057/scratchpad/rt/'; os.makedirs(T,exist_ok=True)
M=json.load(open(B+'build/map.json')); toks=M['toks']; sents=M['sents']
# source: HeyGen's original parts, gently dereverbed (build/dereverb.py). The map is on the 6%-faster timeline,
# so source time = map time x 1.06, and every sentence is stretched once by 1.06 x its own fix (no double processing).
G=1.06
y,sr=sf.read(B+'build/orig_dry.wav'); y=y if y.ndim==1 else y.mean(1)
for t in toks:
    for kk in ('s','e','gs','ge'):
        if kk in t: t[kk]*=G
med=float(np.median([s['sps'] for s in sents if s['words']>=3]))
LESSON=["That's the thing I've been learning.","Most of the stuff that feels","Seriously, that takes courage.","Eventually, I learned","and I think the missing ingredient","But then I remind myself","We only see the highlights.","Everyone is fighting something","Small progress.","One percent better.","It's not exciting, but it adds up.",
        "He used to say, \"Slowly","Now I think he was the smartest","And he said, \"I'm listening","I didn't understand it then.","I think I understand it","The hardest part wasn't","And I pressed it.","Waiting for the perfect time is a trap.","There's never a perfect time.","There's just now","Start small.","Start ugly.","Just start.","You can fix it as you go."]
CHUCKLE=["Okay, I'll go first","Okay, let's order.","Some of them did well"]
CLOSE_FROM=[i for i,s in enumerate(sents) if s['txt'].startswith('You know, this is nice.')][0]
has=lambda s,L: any(s['txt'].startswith(x) or x in s['txt'] for x in L)
# room tone from the quietest stretches
h=sr//100; e=20*np.log10(np.sqrt(np.convolve(y**2,np.ones(h)/h,'same')[::h])+1e-9)
q=np.where(e<np.percentile(e,8))[0]; tone=np.concatenate([y[f*h:(f+1)*h] for f in q])[:sr*3]
def sil(d):
    n=int(d*sr); r=np.resize(tone,n).copy()
    return r
def fade(x,ms=8):
    k=min(len(x)//2,int(sr*ms/1000)); w=np.linspace(0,1,k); x=x.copy(); x[:k]*=w; x[-k:]*=w[::-1]; return x
def stretch(x,f,name):
    sf.write(T+name+'_i.wav',x,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i',T+name+'_i.wav','-af',f'rubberband=tempo={f:.4f}:pitchq=quality:transients=mixed:detector=soft:window=short:phase=independent:formant=preserved','-ar',str(sr),T+name+'_o.wav'],check=True)
    return sf.read(T+name+'_o.wav')[0]
def gap_after(ti, s, k):
    t=toks[ti]['t']; close=k>=CLOSE_FROM
    if ti==s['tok'][-1]:   # end of sentence
        nxt=sents[k+1] if k+1<len(sents) else None
        if nxt is None: return 0.0
        if nxt['txt'].startswith('Deal.'): return 0.9
        if nxt['txt'].startswith('Same time next month?'): return 1.3
        if close: return 1.5 if s['par_end'] else 0.95
        if s['par_end']:
            base=0.9 if t.endswith('?') or t.endswith('?"') else 0.75   # friend's reply / new topic
            if has(s,LESSON): base=1.0
            return base
        if has(nxt,LESSON) and not has(s,LESSON): return 0.7      # beat before the lesson
        if has(s,LESSON): return 0.75                               # let it land
        for b in ('Big mistake.','Nobody told me.','An hour and forty minutes!','I had not seen the quarterly report.'):
            if nxt['txt'].startswith(b): return 0.6
        return 0.38
    if re.search(r'[,;:—-]["”]?$',t): return 0.32 if close else 0.24
    return None   # mid-phrase: keep natural, clamped
out=[sil(0.35)]; log=[]
for k,s in enumerate(sents):
    # sentence audio with inner gaps reset
    pieces=[]; ids=s['tok']
    f0=1.0
    if s['words']>=4 and s['sps']<0.72*med: f0=min(med*(0.72 if k>=CLOSE_FROM else 0.80 if has(s,LESSON) else 0.85)/s['sps'],1.75)
    elif 2<=s['words']<=3 and (s['sps']<0.5*med or s['txt'].startswith('The real one.')): f0=min((0.85 if s['txt'].startswith('The real one.') else 0.66)*med/s['sps'],1.5)
    if has(s,CHUCKLE): f0=min(f0,1.2)
    a=toks[ids[0]]['gs']
    for j,ti in enumerate(ids[:-1]):
        g0,g1=toks[ti]['ge'],toks[ids[j+1]]['gs']
        if g1-g0>0.12:
            pieces.append(fade(y[max(0,int((a-0.02)*sr)):int((g0+0.03)*sr)])); want=gap_after(ti,s,k)
            pieces.append(sil((min(g1-g0,0.15*G) if want is None else want*G*f0))); a=g1
    pieces.append(fade(y[max(0,int((a-0.02)*sr)):int((toks[ids[-1]]['ge']+0.04)*sr)]))
    x=np.concatenate(pieces)
    # pace fix
    # only lines that really drag: long lines under 72% of normal pace, short ones under 50%
    f=1.0
    if s['words']>=4 and s['sps']<0.72*med:
        tgt=med*(0.72 if k>=CLOSE_FROM else 0.80 if has(s,LESSON) else 0.85); f=min(tgt/s['sps'],1.75)
    elif 2<=s['words']<=3 and (s['sps']<0.5*med or s['txt'].startswith('The real one.')):
        f=min((0.85 if s['txt'].startswith('The real one.') else 0.66)*med/s['sps'],1.5)
    if has(s,CHUCKLE): f=min(f,1.2)
    x=stretch(x,G*f,f's{k}')
    t0=sum(len(o) for o in out)/sr
    out.append(x); g=gap_after(ids[-1],s,k); out.append(sil(g))
    log.append((round(s['a'],1),s['sps'],round(f,2),g,s['txt'][:60],round(t0,3),round(t0+len(x)/sr,3)))
out.append(sil(0.8))
z=np.concatenate(out)
sf.write(B+'build/retimed_raw.wav',z,sr)
json.dump(log,open(B+'build/retime_log.json','w'),indent=0)
print('duration %.1f s (was %.1f)'%(len(z)/sr,len(y)/sr)); print('sped up:',sum(1 for l in log if l[2]>1.02))
for l in log:
    if l[2]>1.02: print(l)
