# Tag sentences by content type and measure which angle carries them
# (share of spoken words per angle; a word takes the angle of the shot it falls in).
import json, re, collections
B='/home/user/Btube/monk1/angles/'
W=json.load(open(B+'data/words.json')); S=json.load(open(B+'data/shots.json')); L=json.load(open(B+'data/labels.json'))
def ang(t):
    for i,(a,b) in enumerate(S):
        if a<=t<b: return L[str(i+1)]
    return L[str(len(S))]
for w in W: w['a']=ang((w['s']+w['e'])/2)
sent=[];cur=[]
for w in W:
    cur.append(w)
    if re.search(r'[.?!]$',w['w']): sent.append(cur); cur=[]
if cur: sent.append(cur)
txt=lambda s:' '.join(w['w'] for w in s)
def find(ph):
    r=[s for s in sent if ph.lower() in txt(s).lower()]
    assert r, ph; return r
def span(a,b): return [w for w in W if a<=w['s']<b]
cats={}
cats['hook']=span(0,47.25)
cats['ending']=span(1007.9,1e9)  # "So the most important meta skill..." to the end
MAIN=["here's our first framework","I call it the proof pyramid","base of the pyramid","middle of the pyramid","top of the pyramid",
 "three cheat codes","First it's actually good","second cheat code","third cheat code","C is curiosity","A is alignment","R is reliability",
 "E for emotion","By giving three things away","Second give credit","finally give ownership","three realities about","First, money compounds",
 "Second, inflation","three challenges using AI","First, AI can fake","Second, AI is going","third, AI seeks","important skill of failing",
 "framework that I call care","How to build others","explain failure in three ways","First we say my failure","Second my failure","And third is pervasive"]
PRINC=["Life is about selling","It's about credibility","trust takes years","facts will make you nod","feelings will make you move",
 "Make them feel the future","they sell feelings","owners, not helpers","when they grow, you grow","out judge the machines","punch you in the face",
 "so you can survive being wrong","self -trust only becomes real","nothing to do with being nice","Trust it when you can get fast",
 "rarest resource anyone has","They want to buy better versions","most expensive ignorance","Some things cannot be taught"]
STORY=[(117.6,238.3),(300.3,325.2),(549.3,600.6),(600.6,645.8),(645.8,666.4),(746.5,784.5),(543.2,554.4),(459.1,473.8),(974.5,985.5),(3.0,0)]
STORY=[x for x in STORY if x[1]>x[0]]
JOKE=["teenage daughter","Maybe that's the hardest","punch you in the face","Sometimes all three","restless chickens","constantly keep chasing",
 "run away from","too dramatic","Literally he walked me out","We'll send you our things"]
TRANS=["That's where we go next","Now let's go to the second level","And that takes us to the second skill","So far we have talked",
 "let's get to the third part","Let's start by dealing with money","let's go to the sixth skill","So those are the six skills",
 "Those are the two things","So that's how you deal","So that's what selling is about","In this video I'll break"]
uniq=lambda ws:list({id(w):w for w in ws}.values())
cats['main point (framework / list item)']=uniq([w for p in MAIN for s in find(p) for w in s])
cats['principle / takeaway line']=uniq([w for p in PRINC for s in find(p) for w in s])
cats['story / example']=uniq([w for a,b in STORY for w in span(a,b)])
cats['joke / light aside']=uniq([w for p in JOKE for s in find(p) for w in s])
cats['transition']=uniq([w for p in TRANS for s in find(p) for w in s])
NUM=re.compile(r"\d|\b(one|two|three|four|five|six|ten|hundred|thousand|million|billion|percent)\b",re.I)
cats['number word']= [w for w in W if NUM.search(w['w']) and not re.match(r"^(one|One)\b",w['w'])]
cats['all speech']=W
out={}
for k,ws in cats.items():
    c=collections.Counter(w['a'] for w in ws); n=sum(c.values())
    out[k]={a:round(100*c[a]/n) for a in ['FRONT','SIDE','VOICEOVER']}; out[k]['words']=n
    print(f"{k:38s} n={n:4d}  FR {out[k]['FRONT']:3d}%  SI {out[k]['SIDE']:3d}%  VO {out[k]['VOICEOVER']:3d}%")
json.dump(out,open(B+'data/cats.json','w'),indent=1)
# first/last word of each shot: does a cut land mid-sentence?
mid=0;tot=0
for i,(a,b) in enumerate(S[:-1]):
    prev=[w for w in W if w['e']<=b+0.05 and w['s']<b]
    if not prev: continue
    tot+=1; last=prev[-1]['w']
    if not re.search(r'[.?!,]$',last): mid+=1
print('cuts landing mid-sentence (no punctuation before cut):',mid,'/',tot)
