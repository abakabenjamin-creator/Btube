# Whisper transcript with word timings for Monk2.mp4 (source timecodes).
import json, sys, wave, numpy as np
from faster_whisper import WhisperModel
wav, out = sys.argv[1], sys.argv[2]
a = np.frombuffer(wave.open(wav).readframes(10**10), dtype=np.int16).astype(np.float32) / 32768
m = WhisperModel("small.en", compute_type="int8", cpu_threads=3)
segs, _ = m.transcribe(a, word_timestamps=True, vad_filter=True, beam_size=5)
res = []
for s in segs:
    res.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                "words": [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in s.words]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}", flush=True)
json.dump(res, open(out, "w"))
