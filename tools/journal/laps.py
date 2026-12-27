# Turns a Strava recording of laps into journal/cheesman/ride.json.  python3 laps.py streams.json performance.json OUT.json
# streams.json and performance.json are what Strava returns for the activity (location, distance, time, altitude, heart_rate; segment efforts)
import json, sys, numpy as np
from scipy.interpolate import PchipInterpolator
s, p = (json.load(open(f)) for f in sys.argv[1:3]); PER = 96                                         # points per lap
L = np.array(s['location']); d = np.array(s['distance'], float); keep = np.r_[True, np.diff(d) > .5]; L, d = L[keep], d[keep]
t, a, h = (np.array(s[k], float)[keep] for k in ('time', 'altitude', 'heart_rate'))
c = (L.min(0) + L.max(0)) / 2; x = (L[:, 1] - c[1]) * np.cos(np.radians(c[0])) * 111320; y = (L[:, 0] - c[0]) * 110950      # metres east and north
m = np.median(np.c_[x, y], 0); w = np.unwrap(np.arctan2(y - m[1], x - m[0])); w = (w - w[0]) / 2 / np.pi; laps = int(w[-1])      # times round
first = np.maximum.accumulate(w); at = np.array([d[np.searchsorted(first, k)] if k < laps else d[-1] for k in range(laps + 1)]); at[0] = d[0]
D = np.r_[np.concatenate([np.linspace(at[k], at[k + 1], PER, endpoint=False) for k in range(laps)]), at[-1]]
X, Y = PchipInterpolator(d, x)(D), PchipInterpolator(d, y)(D)
up = np.r_[0, np.cumsum(np.maximum(0, np.diff(np.convolve(np.pad(a, 3, 'edge'), np.ones(7) / 7, 'valid'))))]
few = D[::8]; total = float(sys.argv[4]) if len(sys.argv) > 4 else up[-1] * 3.28084
stops = [(i, t[i + 1] - t[i]) for i in np.where(np.diff(t) > 600)[0]]
hh, mm = map(int, p['start_local'][11:16].split(':'))
out = dict(name=p['name'], laps=laps, per=PER, x=np.round(X * 10).astype(int).tolist(), y=np.round(Y * 10).astype(int).tolist(),       # decimetres
  every=8, mile=np.round(few / 1609.344, 2).tolist(), min=np.round(hh * 60 + mm + np.interp(few, d, t) / 60, 1).tolist(), hr=np.round(np.interp(few, d, np.convolve(np.pad(h, 7, 'edge'), np.ones(15) / 15, 'valid'))).astype(int).tolist(),
  up=np.round(np.interp(few, d, up) / up[-1] * total).astype(int).tolist(),
  time=[int(round(np.interp(at[k + 1], d, t) - np.interp(at[k], d, t) - sum(z for i, z in stops if at[k] <= d[i] < at[k + 1]))) for k in range(laps)],      # seconds for each lap, without the long stops
  stops=[[round(float(np.interp(d[i], at, np.arange(laps + 1))), 3), int(round(z / 60))] for i, z in stops])
json.dump(out, open(sys.argv[3], 'w'), separators=(',', ':')); print(laps, 'laps', out['stops'], out['mile'][-1], out['up'][-1], out['time'])
