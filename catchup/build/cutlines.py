"""The 8:04 (6% faster) version with the lines marked on the user's sheets cut out completely.
Built from HeyGen's original parts (gently dereverbed), cuts made in silence, then ONE speech-tuned 1.06x stretch."""
import json,subprocess,numpy as np,soundfile as sf
B='/home/user/Btube/catchup/'; G=1.06
M=json.load(open(B+'build/map.json')); S=M['sents']
CUT=['Not the "I\'m fine" answer.',"That's the thing I've been learning.","Seriously, that takes courage.","Eventually, I learned",'Can you show me?"',
     "But then I remind myself","Everyone is fighting something","Small progress.","One percent better.",'He used to say, "Slowly',"The hardest part wasn't","There's never a perfect time."]
ks=sorted(next(s['k'] for s in S if s['txt'].startswith(c)) for c in CUT)
y,sr=sf.read(B+'build/orig_dry.wav'); y=y if y.ndim==1 else y.mean(1)
# remove each cut sentence plus the pause after it: [start of sentence, start of next sentence)
cuts=[(S[k]['a']*G, S[k+1]['a']*G) for k in ks]
keep=[];t=0.0
for a,b in cuts:
    keep.append((t,a)); t=b
keep.append((t,len(y)/sr))
X=int(0.012*sr); parts=[]
for a,b in keep:
    seg=y[int(a*sr):int(b*sr)].copy()
    if len(seg)>2*X: w=np.linspace(0,1,X); seg[:X]*=w; seg[-X:]*=w[::-1]
    parts.append(seg)
z=np.concatenate(parts); sf.write(B+'build/cut_orig.wav',z,sr)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'build/cut_orig.wav','-af',f'rubberband=tempo={G}:pitchq=quality:transients=mixed:detector=soft:window=short:phase=independent:formant=preserved,loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',B+'Catchup_RawVoice_cut.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'Catchup_RawVoice_cut.wav','-b:a','192k',B+'Catchup_RawVoice_cut.mp3'],check=True)
print('cut',len(ks),'lines; removed %.1f s of source'%sum(b-a for a,b in cuts))
