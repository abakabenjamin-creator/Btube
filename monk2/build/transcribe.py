# Word-timed transcript of the Monk 2 reference (faster-whisper small.en).
import json, sys, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype('float32') / 32768
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4)
segs, _ = m.transcribe(a, word_timestamps=True, beam_size=5)
S = [dict(s=s.start, e=s.end, text=s.text.strip(), words=[dict(w=w.word, s=w.start, e=w.end) for w in s.words]) for s in segs]
json.dump(S, open(out, 'w')); print(len(S), 'segments', sum(len(s['words']) for s in S), 'words')
