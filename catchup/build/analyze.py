"""Map script words onto the voice track (Whisper timings refined by energy) -> sentence chunks with pace and gaps."""
import json,re,difflib,numpy as np,soundfile as sf
B='/home/user/Btube/catchup/'
raw=open(B+'script_raw.txt').read()
W=json.load(open('/tmp/claude-0/s/922843399057/scratchpad/cf_words.json'))
y,sr=sf.read(B+'Catchup_RawVoice_fast.wav'); y=y if y.ndim==1 else y.mean(1)
hop=sr//100; e=np.sqrt(np.convolve(y**2,np.ones(hop*2)/(hop*2),'same')[::hop]); db=20*np.log10(e+1e-7)
thr=np.percentile(db,15)+14
n=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
# script tokens with punctuation + paragraph ends
toks=[]
for pi,para in enumerate(raw.strip().split('\n\n')):
    ws=para.split()
    for j,w in enumerate(ws): toks.append(dict(t=w,par_end=j==len(ws)-1,pi=pi))
num={'six':'6','thirty':'30','eight':'8','forty':'40','two':'2','one':'1','five':'5','twelve':'12'}
ref=[n(t['t']) for t in toks]
hyp=[n(w['w']) for w in W]
sm=difflib.SequenceMatcher(None,ref,hyp,autojunk=False)
mp={}
for a,b,k in sm.get_matching_blocks():
    for i in range(k): mp[a+i]=b+i
# fill unmatched by interpolation over opcodes
for op,a1,a2,b1,b2 in sm.get_opcodes():
    if op in('replace',) and b2>b1:
        for i in range(a1,a2): mp[i]=min(b2-1,b1+int((i-a1)*(b2-b1)/(a2-a1)))
for i,t in enumerate(toks):
    if i in mp: t['s']=W[mp[i]]['s']; t['e']=W[mp[i]]['e']
for i,t in enumerate(toks):   # any left: interpolate
    if 's' not in t:
        p=next(toks[j] for j in range(i-1,-1,-1) if 's' in toks[j]); q=next((toks[j] for j in range(i+1,len(toks)) if 's' in toks[j]),p)
        t['s']=p['e']; t['e']=max(p['e'],q['s'])
sp=lambda f: 0<=f<len(db) and db[f]>thr
# refine each boundary between word i and i+1: find silent run in [e_i-0.15, s_{i+1}+0.15]
for i in range(len(toks)-1):
    a,b=toks[i],toks[i+1]
    lo=int(min(a['e'],b['s'])*100)-15; hi=int(max(a['e'],b['s'])*100)+15
    best=None;run=None
    for f in range(max(lo,0),min(hi,len(db))):
        if not sp(f):
            run=f if run is None else run
            if best is None or f-run>best[1]-best[0]: best=(run,f)
        else: run=None
    if best and best[1]-best[0]>=3: a['ge']=best[0]/100; b['gs']=(best[1]+1)/100
    else: a['ge']=b['gs']=(a['e']+b['s'])/2
toks[0]['gs']=max(0,toks[0]['s']-0.05)
f=len(db)-1
while f>0 and not sp(f): f-=1
toks[-1]['ge']=f/100+0.05
# sentences
sents=[];cur=[]
for i,t in enumerate(toks):
    cur.append(i)
    if re.search(r'[.?!]["”]?$',t['t']) or t['par_end']: sents.append(cur);cur=[]
def syl(w):
    w=re.sub(r'[^a-z]','',w.lower()); v=len(re.findall(r'[aeiouy]+',w)); v-= w.endswith('e') and v>1; return max(1,v)
out=[]
for k,s in enumerate(sents):
    a=toks[s[0]]['gs']; b=toks[s[-1]]['ge']
    inner=sum(max(0,toks[i+1]['gs']-toks[i]['ge']) for i in s[:-1])
    speech=b-a-inner; sy=sum(syl(toks[i]['t']) for i in s)
    out.append(dict(k=k,a=round(a,3),b=round(b,3),speech=round(speech,2),sps=round(sy/max(speech,.1),2),words=len(s),txt=' '.join(toks[i]['t'] for i in s),par_end=toks[s[-1]]['par_end'],
                    gaps=[round(toks[i+1]['gs']-toks[i]['ge'],2) for i in s[:-1]],tok=s))
json.dump(dict(toks=toks,sents=out),open(B+'build/map.json','w'))
r=np.array([o['sps'] for o in out if o['words']>=3]); med=np.median(r)
print('sentences',len(out),'median syl/s %.2f'%med)
print('== slowest')
for o in sorted([o for o in out if o['words']>=3],key=lambda o:o['sps'])[:22]: print('%6.1f %.2f (%.0f%%) | %s'%(o['a'],o['sps'],100*o['sps']/med,o['txt'][:90]))
print('== long gaps inside sentences')
for o in out:
    for i,g in enumerate(o['gaps']):
        if g>0.45: print('%6.1f gap %.2f | %s'%(o['a'],g,o['txt'][:90]))
