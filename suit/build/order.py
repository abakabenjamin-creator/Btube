"""Interleave the three line lists into script order by matching each against script/full.txt -> build/order.json"""
import json, re
B='/home/user/Btube/suit/'
full=open(B+'script/full.txt').read()
norm=lambda s: re.sub(r'\s+',' ',s).strip()
F=norm(full)
src={k:[l.strip() for l in open(B+f'script/{f}.txt') if l.strip()] for k,f in [('F','front'),('S','side'),('V','voiceover')]}
idx={k:0 for k in src}; pos=0; order=[]
while pos<len(F):
    while F[pos]==' ': pos+=1
    hit=None
    for k in src:
        if idx[k]<len(src[k]) and F.startswith(src[k][idx[k]],pos):
            l=src[k][idx[k]]
            if hit is None or len(l)>len(hit[1]): hit=(k,l)
    if not hit: raise SystemExit('no line matches at: '+F[pos:pos+80])
    k,l=hit; order.append(dict(n=len(order),view=k,k=idx[k],text=l)); idx[k]+=1; pos+=len(l)
    if pos>=len(F): break
assert all(idx[k]==len(src[k]) for k in src), idx
json.dump(order,open(B+'build/order.json','w'),indent=1)
from collections import Counter; print(len(order),'lines in order',Counter(o['view'] for o in order))
