"""The land round a run, as contour lines: python3 land.py ride.json OUT.json GREY LO HI W,S,E,N [GREY LO HI W,S,E,N ...]
GREY is a picture of the elevation (USGS 3DEP, black = LO metres, white = HI) covering exactly that box of longitude and latitude; the first one that isn't
at its limit is used. OUT: everything in metres from the middle of the run (x east, z south) and above `low`."""
import sys, json, math, numpy as np, cv2
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, gaussian_filter1d
from skimage.measure import find_contours, approximate_polygon
from skimage.graph import route_through_array
R = json.load(open(sys.argv[1])); la, lo = np.array(R['lat']), np.array(R['lon']); A, O = (la.min() + la.max()) / 2, (lo.min() + lo.max()) / 2; KY = 111000; KX = 111320 * math.cos(math.radians(A))
rx, rz = (lo - O) * KX, (A - la) * KY; STEP, PAD, EVERY, LOW = 12, 1700, 20, 1560
xs, zs = np.arange(rx.min() - PAD, rx.max() + PAD, STEP), np.arange(rz.min() - PAD, rz.max() + PAD, STEP); X, Z = np.meshgrid(xs, zs); H = np.full(X.shape, np.nan)
for i in range(3, len(sys.argv) - ('-v' in sys.argv), 4):
    g = cv2.imread(sys.argv[i], 0).astype(float); lo_, hi_ = float(sys.argv[i + 1]), float(sys.argv[i + 2]); w, s, e, n = map(float, sys.argv[i + 3].split(','))
    u, v = ((X / KX + O) - w) / (e - w) * g.shape[1] - .5, (n - (A - Z / KY)) / (n - s) * g.shape[0] - .5; a = map_coordinates(g, [v, u], order=1, mode='nearest'); far = (u < 0) | (v < 0) | (u > g.shape[1] - 1) | (v > g.shape[0] - 1)
    h = lo_ + a / 255 * (hi_ - lo_); ok = np.isnan(H) & ~far & (a < 250); H[ok] = h[ok]
print('missing', np.isnan(H).mean()); H[np.isnan(H)] = np.nanmax(H); H = gaussian_filter(H, 1.6)
at = lambda x, z: map_coordinates(H, [(z - zs[0]) / STEP, (x - xs[0]) / STEP], order=1); ground = at(rx, rz); ft = np.array(R['ft']) * .3048; off = np.median(ft - ground); d = ft - off - ground
print('recording above the map: median %.1f m, middle half %.1f..%.1f' % (off, *np.percentile(ft - ground, (25, 75))))
bridge = [i for i in range(len(d)) if d[i] > 60]; print('over the gorge', len(bridge), [round(R['mile'][i], 2) for i in (bridge[:1] + bridge[-1:])], round(max(d)))
if '-v' in sys.argv: print([(round(R['mile'][i],1), round(ground[i]), round(ft[i])) for i in range(0, len(d), 16)])
y = ground.copy()
if bridge: a, b = bridge[0], bridge[-1]; a -= 1; b += 1; k = np.linspace(0, 1, b - a + 1); y[a:b + 1] = max(ft[a] - off, ft[b] - off)
y = gaussian_filter1d(np.maximum(y, ground), 1.0)
# how much of the land to show: all of it inside the loop, then it fades
m = np.zeros(H.shape, np.uint8); cv2.fillPoly(m, [np.c_[(rx - xs[0]) / STEP, (rz - zs[0]) / STEP].round().astype(np.int32)], 1); cv2.polylines(m, [np.c_[(rx - xs[0]) / STEP, (rz - zs[0]) / STEP].round().astype(np.int32)], False, 1, 3)
D = distance_transform_edt(m == 0) * STEP; t = np.clip((D - 250) / (1550 - 250), 0, 1); F = gaussian_filter(1 - t * t * (3 - 2 * t), 6)
lines = []
for level in range(LOW + EVERY, int(H.max()), EVERY):
    for c in find_contours(H, level):
        if len(c) < 14: continue
        c = approximate_polygon(gaussian_filter1d(c, 1, axis=0, mode='nearest'), .32); f = map_coordinates(F, c.T, order=1); keep = f > .02; s = 0
        for i in range(len(c) + 1):                 # cut where it has faded away
            if i == len(c) or not keep[i]:
                if i - s > 2: q = c[s:i]; lines.append([level - LOW] + [int(v) for p, w in zip(q, f[s:i]) for v in (xs[0] + p[1] * STEP, zs[0] + p[0] * STEP, w * 99)])
                s = i + 1
# the river: the lowest way through, west to east
e = 4; h = H[::e, ::e]; cost = np.exp((h - h.min(axis=0, keepdims=True)) / 9.); cost = np.minimum(cost, 1e6); p, _ = route_through_array(cost, (int(h[:, 0].argmin()), 0), (int(h[:, -1].argmin()), h.shape[1] - 1), fully_connected=True, geometric=True); p = np.array(p) * e
p = gaussian_filter1d(p.astype(float), 1.5, axis=0); river = [[int(xs[0] + b * STEP), round(float(at(np.array([xs[0] + b * STEP]), np.array([zs[0] + a * STEP]))[0]) - LOW), int(zs[0] + a * STEP), round(float(F[int(a), int(b)]) * 99)] for a, b in p]
g = 4; G = np.where(F[::g, ::g] > .02, (H[::g, ::g] - LOW).round(), -1).astype(int); G = np.diff(G, axis=1, prepend=0)      # each row as steps from one point to the next
json.dump(dict(low=LOW, every=EVERY, lines=lines, river=river, grid=dict(x=float(xs[0]), z=float(zs[0]), step=STEP * g, w=G.shape[1], h=[int(v) for v in G.ravel()]), run=[[round(a), round(b - LOW), round(c)] for a, b, c in zip(rx, y, rz)]), open(sys.argv[2], 'w'), separators=(',', ':'))
print(len(lines), 'lines', sum(len(l) // 3 for l in lines), 'points', G.shape, round(H.min()), round(H.max()))
