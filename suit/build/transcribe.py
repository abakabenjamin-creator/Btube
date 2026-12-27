"""Word timestamps for the avatar videos (faster-whisper small.en). usage: transcribe.py front side"""
import json, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',download_root='/home/user/Btube/ahead/models')
for v in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'src/{v}.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(x,word_timestamps=True,beam_size=5,vad_filter=False)
    W=[dict(w=w.word.strip(),s=round(w.start,3),e=round(w.end,3)) for s in segs for w in s.words]
    json.dump(W,open(f'build/{v}_words.json','w')); print(v,len(W),'words',flush=True)
