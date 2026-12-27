"""Split the voiceover TTS into script lines using HeyGen's character timestamps -> build/vo_lines.json"""
import json
B='/home/user/Btube/suit/'
d=json.load(open(B+'src/voiceover_tts.json')); C=d['original_characters']
txt=''.join(c['text'] for c in C)
lines=[l for l in open(B+'script/voiceover.txt').read().split('\n') if l.strip()]
out=[];pos=0
for i,l in enumerate(lines):
    a=txt.index(l,pos); b=a+len(l); pos=b
    out.append(dict(i=i,text=l,start=round(C[a]['start_time'],3),end=round(C[b-1]['end_time'],3)))
for x,y in zip(out,out[1:]): x['gap_after']=round(y['start']-x['end'],3)
json.dump(out,open(B+'build/vo_lines.json','w'),indent=1)
print(len(out),'lines; total speech',round(sum(o['end']-o['start'] for o in out),1),'s')
for o in out[:6]: print(o)
