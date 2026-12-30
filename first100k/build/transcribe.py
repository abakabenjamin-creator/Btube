import json,soundfile as sf,scipy.signal as ss
from faster_whisper import WhisperModel
y,sr=sf.read('/home/user/Btube/first100k/voice/First100K_voice.wav'); y=y if y.ndim==1 else y.mean(1)
a=ss.resample_poly(y,1,3).astype('float32')
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
W=[dict(w=w.word,s=w.start,e=w.end) for s in m.transcribe(a,word_timestamps=True,beam_size=5)[0] for w in s.words]
json.dump(W,open('/home/user/Btube/first100k/build/words.json','w')); print(len(W),'words')
