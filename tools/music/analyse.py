# Analyse the vocal mix once, so the page can show notation perfectly in step with the video:
# pitch (YIN) every 10 ms, the tonic (Sa), notes held, meends (glides between notes), loudness, and a spectrogram ribbon.
# Run:  python analyse.py MIX.wav OFFSET_SECONDS DURATION OUTDIR
import sys, os, json, numpy as np, cv2
from scipy.io import wavfile
from scipy.signal import resample_poly, medfilt, sosfilt, butter

src, offset, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
sr, x = wavfile.read(src)
x = x.astype(np.float32); x = x.mean(1) if x.ndim > 1 else x
x /= np.abs(x).max() + 1e-9
x = x[int(offset * sr):]                                        # line the mix up with the video
x = np.pad(x, (0, max(0, int(dur * sr) - len(x))))[:int(dur * sr)]
FPS = 100; HOP = sr // FPS

# ---------- pitch: YIN on 16 kHz audio, 40 ms frames, 60-700 Hz ----------
y = resample_poly(x, 160, 441).astype(np.float32); SR = 16000; hop = SR // FPS
y = sosfilt(butter(4, 70, 'hp', fs=SR, output='sos'), y).astype(np.float32)
W = 640; tmin, tmax = SR // 700, SR // 60
nfr = len(y) // hop
f0 = np.zeros(nfr, np.float32); ap = np.ones(nfr, np.float32); rms = np.zeros(nfr, np.float32)
yp = np.pad(y, (0, W + tmax + hop))
B = 4096; L = 2048
CACHE = out + '/.yin.npz'
if os.path.exists(CACHE): z = np.load(CACHE); f0, ap, rms = z['f0'], z['ap'], z['rms']
for s in ([] if os.path.exists(CACHE) else range(0, nfr, B)):
    idx = np.arange(s, min(nfr, s + B))
    fr = np.stack([yp[i * hop:i * hop + W + tmax] for i in idx])          # frame plus room for the lags
    a = fr[:, :W]
    rms[idx] = np.sqrt((a * a).mean(1))
    # difference function d(tau) = sum (x_j - x_{j+tau})^2 via FFT cross-correlation
    F1 = np.fft.rfft(a, L); F2 = np.fft.rfft(fr, L)
    r = np.fft.irfft(np.conj(F1) * F2, L)[:, :tmax + 1]
    e0 = (a * a).sum(1, keepdims=True)
    c2 = np.cumsum(fr * fr, 1); et = c2[:, W - 1:W + tmax] - np.concatenate([np.zeros((len(idx), 1)), c2[:, :tmax]], 1)
    d = e0 + et[:, :tmax + 1] - 2 * r
    d[:, 0] = 0
    cmnd = d[:, 1:] * np.arange(1, tmax + 1) / np.maximum(np.cumsum(d[:, 1:], 1), 1e-9)
    cm = cmnd[:, tmin - 1:]
    below = cm < .15
    first = np.where(below.any(1), below.argmax(1), cm.argmin(1))
    # walk to the bottom of the dip
    for j in range(len(idx)):
        t = first[j]
        while t + 1 < cm.shape[1] and cm[j, t + 1] < cm[j, t]: t += 1
        first[j] = t
    tau = first + tmin
    j = np.arange(len(idx)); cmf = cmnd
    a0 = cmf[j, np.clip(tau - 2, 0, tmax - 1)]; a1 = cmf[j, tau - 1]; a2 = cmf[j, np.clip(tau, 0, tmax - 1)]
    den = a0 - 2 * a1 + a2; shift = np.where(np.abs(den) > 1e-9, .5 * (a0 - a2) / den, 0)
    f0[idx] = SR / (tau + np.clip(shift, -1, 1)); ap[idx] = a1
    print('pitch', min(nfr, s + B), '/', nfr, flush=True)

np.savez(CACHE, f0=f0, ap=ap, rms=rms)
db = 20 * np.log10(rms + 1e-6)
# voiced: periodic enough (YIN aperiodicity under APER) and louder than the quietest LOUD_PCT % of the performance
LOUD_PCT = float(os.environ.get('LOUD_PCT', 15)); APER = float(os.environ.get('APER', .26))
voiced = (ap < APER) & (db > np.percentile(db, LOUD_PCT)) & (f0 > 70) & (f0 < 650)
cents_abs = 1200 * np.log2(np.maximum(f0, 1) / 55.0)            # cents above A1

# ---------- tonic: fold to one octave, fit the notes of Yaman (Sa Re Ga Ma# Pa Dha Ni) ----------
SW = [0, 200, 400, 600, 700, 900, 1100]; WT = [1.6, .8, 1.1, .8, 1.3, .8, 1.0]
h = np.bincount(np.round(cents_abs[voiced]).astype(int) % 1200, minlength=1200).astype(float)
h = np.convolve(np.concatenate([h, h, h]), np.ones(25) / 25, 'same')[1200:2400]
score = [sum(w * h[(t + s) % 1200] for s, w in zip(SW, WT)) for t in range(1200)]
sa_c = int(np.argmax(score))
# which octave of Sa: the one the voice sits on most (middle octave starts at Sa)
med = np.median(cents_abs[voiced])
oct0 = np.floor((med - sa_c) / 1200)
sa_abs = sa_c + oct0 * 1200; tonic_hz = 55.0 * 2 ** (sa_abs / 1200)
cents = np.where(voiced, cents_abs - sa_abs, np.nan).astype(np.float32)   # cents above middle Sa
# clean up: remove octave jumps and isolated blips, then smooth lightly
c = cents.copy()
v = ~np.isnan(c)
cm = medfilt(np.where(v, c, 0), 7); jump = v & (np.abs(c - cm) > 600); c[jump] = np.nan
v = ~np.isnan(c)
runs = np.diff(np.concatenate([[0], v.astype(int), [0]])); st = np.where(runs == 1)[0]; en = np.where(runs == -1)[0]
for a_, b_ in zip(st, en):
    if b_ - a_ < 6: c[a_:b_] = np.nan                             # voiced for under 60 ms: not singing
    else: c[a_:b_] = medfilt(c[a_:b_], 5)
v = ~np.isnan(c)
# octave errors: a short stretch (under 250 ms) more than 5 semitones away from the singing on both sides
ok = np.where(v)[0]
d = np.abs(np.diff(c[ok])); brk = np.where(d > 500)[0]
pieces = np.split(ok, brk + 1)
for k_ in range(1, len(pieces) - 1):
    pc_ = pieces[k_]
    if len(pc_) < 25:
        before, after = c[pieces[k_ - 1][-1]], c[pieces[k_ + 1][0]]
        if abs(np.median(c[pc_]) - before) > 500 and abs(np.median(c[pc_]) - after) > 500: c[pc_] = np.nan
v = ~np.isnan(c)

# ---------- notes and meends ----------
NAMES = ['Sa', 'Re', 'Ga', 'Ma', 'Pa', 'Dha', 'Ni']               # Ma is tivra (sharp) in Yaman
def nearest(cv):                                                   # swara index and octave for a cents value
    k = np.round(cv / 100).astype(int)
    best = None
    for o in (-2, -1, 0, 1, 2):
        for i, s in enumerate(SW):
            d = abs(cv - (s + 1200 * o))
            if best is None or d < best[0]: best = (d, i, o)
    return best
held = []                                                           # (start, end, swara, octave) for steady notes
i = 0; n = len(c)
while i < n:
    if not v[i]: i += 1; continue
    d, sw, o = nearest(c[i]); j = i
    while j + 1 < n and v[j + 1] and abs(c[j + 1] - (SW[sw] + 1200 * o)) < 45: j += 1
    if d < 45 and j - i >= 7: held.append([i, j, sw, o]); i = j + 1         # held for at least 80 ms
    else: i += 1
# a meend: the voice leaves one held note and glides, without a break, to another
meends = []
for (a0_, a1_, s0, o0), (b0_, b1_, s1, o1) in zip(held, held[1:]):
    gap = b0_ - a1_
    if not (4 <= gap <= 160): continue                              # 40 ms to 1.6 s of glide
    seg = c[a1_:b0_ + 1].copy()
    nan = np.isnan(seg)
    if nan.sum() > 4 or nan[:1].any() or nan[-1:].any(): continue   # a real break: a new attack, not a meend
    if nan.any(): seg[nan] = np.interp(np.where(nan)[0], np.where(~nan)[0], seg[~nan])
    p0, p1 = SW[s0] + 1200 * o0, SW[s1] + 1200 * o1
    if abs(p1 - p0) < 100 or (s0, o0) == (s1, o1): continue
    # monotonic-ish travel from one note towards the other
    prog = (seg - p0) / (p1 - p0)
    if prog.min() < -.5 or prog.max() > 1.5: continue
    over = sorted({(i_, o_) for x_ in seg for (_, i_, o_) in [nearest(x_)]}, key=lambda t: (t[1], SW[t[0]]))
    meends.append(dict(t0=round(a1_ / FPS, 2), t1=round(b0_ / FPS, 2), from_=[s0, o0], to=[s1, o1],
                       path=[round(float(x_), 1) for x_ in seg[::2]]))
print('held notes', len(held), 'meends', len(meends), flush=True)

# ---------- loudness: short-term level (400 ms), 0-1 over the performance's own range ----------
xx = x[:nfr * HOP].reshape(nfr, HOP); e = (xx * xx).mean(1)
k = np.ones(40) / 40; st_ = 10 * np.log10(np.convolve(e, k, 'same') + 1e-10)
lo, hi = np.percentile(st_, 5), np.percentile(st_, 99.5)
loud = np.clip((st_ - lo) / (hi - lo), 0, 1)

# ---------- spectrogram ribbon: 25 columns a second, 112 log-spaced bands 70 Hz - 6 kHz ----------
SFPS = 25; sh = sr // SFPS; NF = 4096
win = np.hanning(NF).astype(np.float32)
fr_hz = np.fft.rfftfreq(NF, 1 / sr); edges = np.geomspace(70, 6000, 113)
band = np.digitize(fr_hz, edges) - 1
ncol = len(x) // sh; xp = np.pad(x, (NF // 2, NF))
S = np.zeros((112, ncol), np.float32)
for s0 in range(0, ncol, 2000):
    cols = np.arange(s0, min(ncol, s0 + 2000))
    F = np.abs(np.fft.rfft(np.stack([xp[k_ * sh:k_ * sh + NF] for k_ in cols]) * win, axis=1)) ** 2
    for b_ in range(112):
        m = band == b_
        if m.any(): S[b_, cols] = F[:, m].mean(1)
S = 10 * np.log10(S + 1e-10); top = np.percentile(S, 99.7)
S = np.clip((S - (top - 60)) / 60, 0, 1)[::-1]                    # 60 dB range, high frequencies at the top
TILE = 2048
tiles = []
for t0 in range(0, ncol, TILE):
    im = (S[:, t0:t0 + TILE] * 255).astype(np.uint8)
    name = f'spec{t0 // TILE:02d}.png'; cv2.imwrite(f'{out}/{name}', im); tiles.append(name)

# ---------- write ----------
pc = np.where(v, np.round(c), -32768).astype('<i2'); pc.tofile(f'{out}/pitch.i16')
(np.round(loud * 255).astype(np.uint8)).tofile(f'{out}/loud.u8')
json.dump(dict(
    offset=float(os.environ.get('OFFSET', 0)),   # where the analysis clock sits against the stream's: analysis time = playback time - offset
    fps=FPS, frames=int(nfr), duration=dur, tonic_hz=round(float(tonic_hz), 2), raga='Yaman',
    swaras=dict(names=NAMES, cents=SW, display=['Sa', 'Re', 'Ga', 'Ma♯', 'Pa', 'Dha', 'Ni']),
    pitch=dict(file='pitch.i16', unit='cents above middle Sa, int16, -32768 = silence'),
    loudness=dict(file='loud.u8', unit='0-255, short-term level over the performance range'),
    spectrogram=dict(fps=SFPS, bands=112, low_hz=70, high_hz=6000, tiles=tiles, tile_cols=TILE),
    notes=[[round(a / FPS, 2), round((b + 1) / FPS, 2), s, o] for a, b, s, o in held],
    meends=[{k_.rstrip('_'): v_ for k_, v_ in m.items()} for m in meends],
), open(f'{out}/analysis.json', 'w'))
print('tonic', round(float(tonic_hz), 1), 'Hz; voiced', round(float(v.mean()) * 100, 1), '%; notes', len(held), 'meends', len(meends), flush=True)
