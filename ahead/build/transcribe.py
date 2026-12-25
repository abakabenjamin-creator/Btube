import json,sys,subprocess,numpy as np
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
from faster_whisper import WhisperModel
m=WhisperModel('small.en',compute_type='int8')
for name,path in [('front','src/front.mp4'),('side','src/side.mp4'),('vo','src/vo.wav')]:
    segs,_=m.transcribe(load(path),word_timestamps=True,beam_size=5,vad_filter=False)
    W=[dict(w=w.word.strip(),s=round(w.start,2),e=round(w.end,2)) for s in segs for w in s.words]
    json.dump(W,open(f'src/{name}_words.json','w')); print(name,len(W),' '.join(x['w'] for x in W)[:300],flush=True)
