# Join shots (scene detection), angle labels and Whisper word timestamps
# into angle_map.csv plus a stats json used for angle_pattern.md.
import json, csv, re, collections, statistics as st
B='/home/user/Btube/monk1/angles/'
S=json.load(open(B+'data/shots.json')); L=json.load(open(B+'data/labels.json'))
W=json.load(open(B+'data/words.json'))
shots=[]
for i,(a,b) in enumerate(S):
    # a word belongs to the shot that contains its midpoint
    ws=[w['w'] for w in W if a<= (w['s']+w['e'])/2 < b]
    shots.append(dict(n=i+1,start=a,end=b,len=b-a,angle=L[str(i+1)],words=' '.join(ws)))
E=json.load(open('/home/user/Btube/monk1/build/edl.json'))['segments']
def src(t):
    o=0
    for g in E:
        d=g['out']-g['in']
        if t<o+d or g is E[-1]: return g['in']+(t-o)
        o+=d
def tc(t): return f"{int(t//60)}:{t%60:05.2f}"
with open(B+'angle_map.csv','w',newline='') as f:
    c=csv.writer(f); c.writerow(['shot','start','end','length_s','angle','words_spoken','source_start_in_monk_1_mp4'])
    for s in shots: c.writerow([s['n'],tc(s['start']),tc(s['end']),f"{s['len']:.2f}",s['angle'],s['words'],tc(src(s['start']))])
# runs = consecutive shots of the same angle
runs=[]
for s in shots:
    if runs and runs[-1]['angle']==s['angle']: runs[-1]['end']=s['end']; runs[-1]['shots'].append(s['n'])
    else: runs.append(dict(angle=s['angle'],start=s['start'],end=s['end'],shots=[s['n']]))
# sentences from Whisper punctuation
sent=[];cur=[]
for w in W:
    cur.append(w)
    if re.search(r'[.?!]["”]?$',w['w']): sent.append(cur); cur=[]
if cur: sent.append(cur)
def run_at(t):
    for r in runs:
        if r['start']<=t<r['end']: return r
for r in runs:
    r['sent']=sum(1 for s in sent if r['start']<=(s[0]['s']+s[-1]['e'])/2<r['end'])
D=S[-1][1]; out={}
for a in ['FRONT','SIDE','VOICEOVER']:
    xs=[s['len'] for s in shots if s['angle']==a]; rs=[r for r in runs if r['angle']==a]
    out[a]=dict(shots=len(xs),pct=100*sum(xs)/D,avg=st.mean(xs),med=st.median(xs),runs=len(rs),
        run_avg=st.mean(r['end']-r['start'] for r in rs),sent_avg=st.mean(r['sent'] for r in rs),
        sent_med=st.median(r['sent'] for r in rs))
T=collections.Counter((x['angle'],y['angle']) for x,y in zip(runs,runs[1:]))
T3=collections.Counter((x['angle'],y['angle'],z['angle']) for x,y,z in zip(runs,runs[1:],runs[2:]))
json.dump(dict(stats=out,trans={f'{a}>{b}':n for (a,b),n in T.items()},
  tri={'>'.join(k):n for k,n in T3.most_common(8)},runs=runs,duration=D,nshots=len(shots)),open(B+'data/stats.json','w'),indent=1)
# readable labelled transcript per run
with open(B+'data/runs.txt','w') as f:
    for r in runs:
        ws=' '.join(w['w'] for w in W if r['start']<=(w['s']+w['e'])/2<r['end'])
        f.write(f"[{tc(r['start'])}-{tc(r['end'])}] {r['angle'][:2]} ({len(r['shots'])}sh, {r['sent']}sent) {ws}\n")
print(json.dumps(out,indent=1)); print(T.most_common())
