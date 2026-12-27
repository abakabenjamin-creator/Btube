"""Lay the 195 script lines out in order.  F/S lines come from the avatar videos (Whisper word times, matched to the
known line text with a diff), V lines from voiceover.wav (HeyGen character times).  -> build/edl.json
Gaps: 0.12 s after a mid-sentence line, 0.32 s after a sentence, 0.60 s at a paragraph end."""
import json, re, difflib
B='/home/user/Btube/suit/'
norm=lambda s: re.sub(r'[^a-z0-9]','',s.lower())
_O='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
_T='_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
def n2w(n):
    if n<20: return _O[n]
    if n<100: return _T[n//10]+('' if n%10==0 else ' '+_O[n%10])
    if n<1000: return _O[n//100]+' hundred'+('' if n%100==0 else ' '+n2w(n%100))
    if n<10**6: return n2w(n//1000)+' thousand'+('' if n%1000==0 else ' '+n2w(n%1000))
    return n2w(n//10**6)+' million'+('' if n%10**6==0 else ' '+n2w(n%10**6))
def wtoks(w):
    x=w.lower().replace(',','').replace('%',' percent')
    out=[]
    for p in re.split(r'[\s-]+',x):
        m=re.fullmatch(r'[^0-9]*?(\$?)([0-9]+)(s?)[^0-9a-z]*(percent)?',p)
        if m:
            t=n2w(int(m.group(2)))
            out+= [norm(y) for y in t.split()]+(['dollars'] if m.group(1) else [])+(['percent'] if m.group(4) else [])
        elif norm(p): out.append(norm(p))
    return out
order=json.load(open(B+'build/order.json'))
full=open(B+'script/full.txt').read()
paras=[re.sub(r'\s+',' ',p).strip() for p in full.split('\n') if p.strip()]
pend=set(); i=0
for p in paras:  # which order lines close a paragraph
    acc=''
    while True:
        acc=(acc+' '+order[i]['text']).strip(); i+=1
        if len(acc)>=len(p): pend.add(i-1); break
def align(view,src):
    W=json.load(open(B+f'build/{src}_words.json'))
    wt=[];wi=[]
    for j,w in enumerate(W):
        for t in wtoks(w['w']): wt.append(t); wi.append(j)
    L=[o for o in order if o['view']==view]
    st=[];si=[]
    for o in L:
        for t in wtoks(o['text']): st.append(t); si.append(o['n'])
    sm=difflib.SequenceMatcher(None,st,wt,autojunk=False); mp={}
    for a,b,n in sm.get_matching_blocks():
        for k in range(n): mp[a+k]=wi[b+k]
    res={}
    for o in L:
        ks=[k for k in range(len(st)) if si[k]==o['n']]
        hit=[mp[k] for k in ks if k in mp]
        cov=len(hit)/len(ks)
        res[o['n']]=dict(s=W[min(hit)]['s'],e=W[max(hit)]['e'],cov=round(cov,2),heard=' '.join(w['w'] for w in W[min(hit):max(hit)+1]))
    # cut points: never past halfway into the pause before/after (in the source)
    ns=sorted(res,key=lambda n:res[n]['s'])
    for a,b in zip(ns,ns[1:]):
        mid=(res[a]['e']+res[b]['s'])/2
        res[a]['out']=min(res[a]['e']+0.14,mid); res[b]['in']=max(res[b]['s']-0.08,mid)
    res[ns[0]]['in']=max(0,res[ns[0]]['s']-0.08); res[ns[-1]]['out']=res[ns[-1]]['e']+0.2
    # Whisper often marks a line's first word late (or last word early): follow the real speech energy so no word is clipped
    import numpy as np, soundfile as sf
    y,sr=sf.read(B+f'src/{src}_clean.wav'); y=y if y.ndim==1 else y.mean(1); hop=sr//100
    db=20*np.log10(np.sqrt(np.convolve(y**2,np.ones(hop*2)/(hop*2),'same')[::hop])+1e-7); thr=np.percentile(db,20)+18
    sp=lambda t: db[min(len(db)-1,max(0,int(t*100)))]>thr
    for k,n in enumerate(ns):
        r=res[n]; lo=res[ns[k-1]]['e']+0.06 if k else 0.0; t=r['s']
        while t-0.01>lo and t>r['s']-0.6 and (sp(t-0.01) or sp(t-0.04)): t-=0.01
        if t<r['s']-0.03: r['in']=min(r['in'],max(lo,t-0.12)); r['fixin']=round(r['s']-t,2)
        hi=res[ns[k+1]]['s']-0.06 if k+1<len(ns) else len(db)/100; t=r['e']
        while t+0.01<hi and t<r['e']+0.5 and (sp(t+0.01) or sp(t+0.04)): t+=0.01
        if t>r['e']+0.03: r['out']=max(r['out'],min(hi,t+0.1)); r['fixout']=round(t-r['e'],2)
    return res
R={}
R.update(align('F','front')); R.update(align('S','side'))
for v in json.load(open(B+'build/vo_lines.json')):
    o=[x for x in order if x['view']=='V' and x['k']==v['i']][0]
    R[o['n']]=dict(s=v['start'],e=v['end'],cov=1.0,heard=v['text'],**{'in':v['start']-0.06,'out':v['end']+0.1})
T=0.35; pieces=[]
for o in order:
    r=R[o['n']]; d=r['out']-r['in']
    pieces.append(dict(n=o['n'],view=o['view'],text=o['text'],src_in=round(r['in'],3),src_out=round(r['out'],3),
        start=round(T,3),speech=round(T+(r["s"]-r["in"]),3),end=round(T+d,3),cov=r['cov'],heard=r['heard'],para_end=o['n'] in pend))
    g=0.60 if o['n'] in pend else (0.32 if re.search(r'[.?!]["”]?$|\.\.\.$',o['text']) else 0.12)
    T+=d+g
json.dump(dict(pieces=pieces,duration=round(T+0.6,3)),open(B+'build/edl.json','w'),indent=0)
bad=[p for p in pieces if p['cov']<0.9]
fx=[(n,R[n].get('fixin'),R[n].get('fixout')) for n in R if R[n].get('fixin') or R[n].get('fixout')]
print('energy-extended cuts:',fx)
print('pieces',len(pieces),'duration',round(T,1),'s; low coverage:',len(bad))
for p in bad: print(p['n'],p['view'],p['cov'],'| script:',p['text'],'| heard:',p['heard'])
# ---- word timings on the timeline, spelled as the script (graphics + side-view text use these)
TTS=json.load(open(B+'src/voiceover_tts.json'))['original_words']
WS={'F':json.load(open(B+'build/front_words.json')),'S':json.load(open(B+'build/side_words.json'))}
def script_tokens(t): return [w for w in t.split() if norm(w)]
for p in pieces:
    toks=script_tokens(p['text']); off=p['start']-p['src_in']
    if p['view']=='V':
        src=[dict(w=w['text'],s=w['start_time'],e=w['end_time']) for w in TTS if p['src_in']-0.01<=w['start_time']<=p['src_out']]
    else:
        src=[w for w in WS[p['view']] if p['src_in']-0.05<=w['s'] and w['e']<=p['src_out']+0.05]
    # expand both sides to normalized sub-tokens and match
    st=[];si=[]
    for k,t in enumerate(toks):
        for x in wtoks(t): st.append(x); si.append(k)
    wt_=[];wi=[]
    for k,w in enumerate(src):
        for x in wtoks(w['w']): wt_.append(x); wi.append(k)
    sm=difflib.SequenceMatcher(None,st,wt_,autojunk=False); tmap={}
    for a,b,n in sm.get_matching_blocks():
        for j in range(n):
            k=si[a+j]; w=src[wi[b+j]]
            s0,e0=tmap.get(k,(w['s'],w['e'])); tmap[k]=(min(s0,w['s']),max(e0,w['e']))
    out=[]
    for k,t in enumerate(toks):
        if k in tmap: s,e=tmap[k]
        else:   # interpolate between neighbours
            pk=max([j for j in tmap if j<k],default=None); nk=min([j for j in tmap if j>k],default=None)
            s=tmap[pk][1] if pk is not None else (tmap[nk][0]-0.2 if nk is not None else p['src_in'])
            e=tmap[nk][0] if nk is not None else s+0.25
            if e<=s: e=s+0.15
        out.append(dict(w=t,t=round(s+off,3),e=round(e+off,3)))
    p['words']=out
json.dump(dict(pieces=pieces,duration=round(T+0.6,3)),open(B+'build/edl.json','w'),indent=0)
print('words attached', sum(len(p['words']) for p in pieces))
