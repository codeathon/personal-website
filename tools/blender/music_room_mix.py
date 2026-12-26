# After music_room.py: mixes its layers of light into the pictures the page uses.
#   base.jpg      the room as you find it        dim.jpg       while the music plays: the curtain's light almost out, the rest lower
#   spill.jpg     the screen's own light (the page tints it by the video and adds it)      floor.jpg, curtain.jpg     for the flight down
# Run:  python music_room_mix.py OUTDIR     (needs opencv and numpy)
import cv2, numpy as np, json, sys, os
D = sys.argv[1]; load = lambda n: np.maximum(np.load(f'{D}/{n}.npy'), 0); rng = np.random.default_rng(1)
def save(name, a, q=90, dither=1.0):
    m = a.max(-1, keepdims=True) + 1e-6; a = a / m * (1 - np.exp(-m * 1.15)); a = np.where(a < .0031308, a * 12.92, 1.055 * a ** (1/2.4) - .055) * 255      # soft highlights, keeping the hue
    a = a + rng.uniform(-dither, dither, a.shape[:2])[..., None]                             # so the dark gradients don't band
    cv2.imwrite(f'{D}/{name}.jpg', np.clip(a, 0, 255).astype(np.uint8), [1, q, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
if os.path.exists(f'{D}/door.npy'): save('door', load('door') * 2.2, 94); sys.exit()      # its own folder, see courtyard.py
room, back = load('room'), load('back')
save('base', room + back); save('dim', room * .45 + back * .07)
v = load('video') * .35; h, w = v.shape[:2]; q = np.int32([[x * w, y * h] for x, y in json.load(open(f'{D}/room.json'))['screen']])
m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [q], 1); v[cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0] = 0; save('spill', v, 86, .5)          # not the screen itself: the video is there
save('floor', load('floor'), 86); save('curtain', load('curtain'), 86)
