import soundfile as sf,sys,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
a,sr=sf.read(sys.argv[1]); a=a.mean(1) if a.ndim>1 else a; a=resample_poly(a,160,441).astype("float32")
m=WhisperModel("base.en",compute_type="int8",cpu_threads=2)
for s in m.transcribe(a,beam_size=2)[0]: print(f"{s.start:.0f}",s.text.strip())
