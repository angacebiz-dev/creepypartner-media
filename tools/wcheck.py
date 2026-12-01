import sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
a, sr = sf.read(sys.argv[1]); a = a.mean(1) if a.ndim > 1 else a
a = resample_poly(a, 16000, sr).astype(np.float32)
m = WhisperModel(sys.argv[2] if len(sys.argv) > 2 else "base.en", device="cpu", compute_type="int8", cpu_threads=1)
segs, _ = m.transcribe(a, beam_size=1)
print(" ".join(s.text.strip() for s in segs))
