# Find the meends: the unbroken glides from one note to another, long and short. Works on the pitch that analyse.py wrote, so it runs in a
# second and its result, music/meends.json, travels with the page (the rest of the analysis is with the recording).
# A meend here: the voice rests on a note, moves one way without a break for at least MIN_T seconds, and comes to rest on another
# note at least MIN_SPAN cents away. Passing slowly through a note in between does not end it. The leaps between
# notes and the scoop into a phrase are left out. MIN_SPAN is under a semitone, so that Ma# - Pa and Ni - Sa count.
# Run:  python meends.py ANALYSIS_DIR OUT.json
import sys, json, numpy as np
D, OUT = sys.argv[1], sys.argv[2]; A = json.load(open(f'{D}/analysis.json')); F = A['fps']; SW = A['swaras']['cents']
MIN_T, MIN_SPAN, MAX_SPEED, MOVING, STALL = .11, 85, 2400, 200, .11          # seconds, cents, cents a second (2), seconds
c = np.fromfile(f'{D}/{A["pitch"]["file"]}', np.int16).astype(float); c[c == -32768] = np.nan
notes = [(s + 1200 * o, i, o) for o in range(-2, 3) for i, s in enumerate(SW)]
near = lambda v: min(notes, key=lambda n: abs(n[0] - v))
def runs(m):
    e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return zip(e[::2], e[1::2])
k = np.isnan(c)
for a, b in runs(k):                                                 # bridge tiny gaps in the tracking
    if 0 < a and b < len(c) and b - a <= 4 and abs(c[b] - c[a - 1]) < 150: c[a:b] = np.interp(np.arange(a, b), [a - 1, b], [c[a - 1], c[b]])
found, w = [], np.hanning(13); w /= w.sum()
for a, b in runs(~np.isnan(c)):
    cuts = np.r_[a, a + 1 + np.flatnonzero(np.abs(np.diff(c[a:b])) > 80), b]           # a leap is a new attack (or a slip of the tracker)
    for u, v in zip(cuts, cuts[1:]):
        if v - u < (MIN_T + .06) * F: continue
        z = np.convolve(np.pad(c[u:v], 6, 'edge'), w, 'valid'); s = np.gradient(z) * F
        for way in (1, -1):
            G = [list(g) for g in runs(s * way > MOVING)]; j = 0
            while j + 1 < len(G):                                    # a short stall on the way belongs to the same glide
                p, q = G[j][1], G[j + 1][0]
                if q - p <= STALL * F and np.ptp(z[p:q + 1]) < 60 and abs(z[p] - z[G[j][0]]) > 50: G[j][1] = G[j + 1][1]; del G[j + 1]
                else: j += 1
            for p, q in G:
                q = min(q, len(z) - 1)
                while p > 0 and s[p - 1] * way > 90: p -= 1          # out to where it really leaves and arrives
                while q < len(z) - 1 and s[q] * way > 90: q += 1
                t, span = (q - p) / F, abs(z[q] - z[p])
                if t < MIN_T or span < MIN_SPAN or span / t > MAX_SPEED: continue
                rest = lambda x: len(x) >= 2 and np.ptp(x) < 140      # settled before and after
                if not rest(z[max(0, p - 9):p + 1]) or not rest(z[q:q + 10]): continue
                n0, n1 = near(np.median(z[max(0, p - 6):p + 1])), near(np.median(z[q:q + 7]))
                if n0 == n1 or max(abs(n0[0] - z[p]), abs(n1[0] - z[q])) > 75: continue
                found.append(dict(t0=round((u + p) / F, 2), t1=round((u + q) / F, 2), **{'from': n0[1:]}, to=n1[1:], path=[int(round(x)) for x in z[p:q + 1:2]]))
found.sort(key=lambda m: m['t0']); json.dump(dict(meends=found), open(OUT, 'w'), separators=(',', ':'))
T = np.array([m['t1'] - m['t0'] for m in found]); S = np.array([abs(m['path'][-1] - m['path'][0]) for m in found])
print(len(found), 'meends; seconds', np.percentile(T, [0, 50, 90, 100]).round(2), 'cents', np.percentile(S, [0, 50, 90, 100]).round())
