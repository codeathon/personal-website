# How far into a mix the video's first frame falls: cross-correlates loudness envelopes (100 Hz) of the video's own
# audio and the mix. Prints the offset to pass to encode.sh / analyse.py (positive: trim that much off the mix).
# Run:  python align.py VIDEO MIX.wav [MIX2.wav ...]
import numpy as np, subprocess, sys
def env(path):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', '4000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); n = len(x) // 40
    e = np.log(np.sqrt((x[:n * 40].reshape(n, 40) ** 2).mean(1) + 1e-9)); return e - e.mean()
ref = env(sys.argv[1])
for p in sys.argv[2:]:
    e = env(p); L = 1 << int(np.ceil(np.log2(len(ref) + len(e))))
    c = np.fft.irfft(np.fft.rfft(ref, L) * np.conj(np.fft.rfft(e, L)), L)
    k = int(np.argmax(c)); lag = k if k < L // 2 else k - L
    print(f'{p}: offset {-lag / 100:.2f} s (match {c[k] / (np.linalg.norm(ref) * np.linalg.norm(e)):.2f})')
