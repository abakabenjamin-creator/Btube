import json, subprocess, numpy as np
from faster_whisper import WhisperModel
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','work/clean.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
m = WhisperModel('small.en', device='cpu', compute_type='int8', download_root='/home/user/Btube/ahead/models')
segs, _ = m.transcribe(x, word_timestamps=True, beam_size=5, vad_filter=False)
W = [dict(w=w.word.strip(), s=round(w.start,2), e=round(w.end,2)) for s in segs for w in s.words]
json.dump(W, open('work/words.json','w')); print(len(W), 'words')
