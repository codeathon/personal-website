# After hall.py: the glow round the lanterns (what a lens and a little haze would add), on base.jpg and on the single lantern the page
# flies past. The lantern becomes a 1.7 m square picture, black outside, to be added onto the room.
# Run:  python hall_glow.py OUTDIR     (needs opencv and numpy)
import cv2, numpy as np, json, sys, os
D = sys.argv[1]; J = json.load(open(f'{D}/room.json')); R = J['room']
TONE, HALO = np.float32([.55, .85, 1]), np.float32([.45, .75, 1])          # blue, green, red
def glow(a, k, near, far):          # k: the bright parts; near and far: the two halos' sizes in pixels
    a = a.astype(np.float32); g = a * k[..., None] * HALO; f = cv2.resize(g, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    return np.clip(np.where(k[..., None], a * TONE, a) + cv2.GaussianBlur(g, (0, 0), near) * .6 + cv2.resize(cv2.GaussianBlur(f, (0, 0), far / 4), a.shape[1::-1]) * .75, 0, 255).astype(np.uint8)
if not os.path.exists(f'{D}/base-raw.jpg'): os.rename(f'{D}/base.jpg', f'{D}/base-raw.jpg')
a = cv2.imread(f'{D}/base-raw.jpg'); h, w = a.shape[:2]
s, l = np.array(R['seat']), np.array(R['look']); f = (l - s) / np.linalg.norm(l - s); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
m = np.zeros((h, w), np.uint8)
for p in R['lanterns']:
    v = np.array(p) - s; z = v @ f; k = R['lens'] * w / z; cv2.circle(m, (int(w/2 + v @ r * k), int(h/2 - v @ u * k)), int(R['lantern'] * 1.3 * k), 1, -1)
cv2.imwrite(f'{D}/base.jpg', glow(a, (a[..., 2] > 150) & (m > 0), w * .004, w * .02), [1, 88, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
raw = f'{D}/lantern-raw.png'
if not os.path.exists(raw): os.rename(f'{D}/lantern.png', raw)
b = cv2.imread(raw)[..., :3]; P = 300; q = np.zeros((510, 510, 3), np.uint8); b = cv2.resize(b, (120, 120), interpolation=cv2.INTER_AREA); q[195:315, 195:315] = b      # 300 px to the metre
g = glow(q, q[..., 2] > 150, .047 * P, .236 * P).astype(np.float32); y, x = np.mgrid[-1:1:510j, -1:1:510j]; g *= np.clip((1 - np.hypot(x, y)) / .25, 0, 1)[..., None]
cv2.imwrite(f'{D}/lantern.jpg', g, [1, 90])
for n, q in (('floor', 84), ('curtain', 84), ('spill', 86)):
    if os.path.exists(f'{D}/{n}.jpg') and not os.path.exists(f'{D}/{n}-raw.jpg'): os.rename(f'{D}/{n}.jpg', f'{D}/{n}-raw.jpg')
    if not os.path.exists(f'{D}/{n}-raw.jpg'): continue
    a = cv2.imread(f'{D}/{n}-raw.jpg')
    if n == 'spill':        # deeper and richer, so the carpet keeps its colour under the screen's light
        a = a.astype(np.float32) / 255; g = a @ np.float32([.11, .59, .30]); a = np.clip(g[..., None] + (a - g[..., None]) * 2.1, 0, 1) ** 1.35; a = (a * 255).astype(np.uint8)
    cv2.imwrite(f'{D}/{n}.jpg', a, [1, q, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
