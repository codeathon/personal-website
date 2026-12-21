# The video's grade as a function on sRGB values, written out as a 3D LUT (.cube) for ffmpeg's lut3d filter.
import numpy as np
def grade(rgb):                                   # rgb: (..., 3) floats 0..1, sRGB, channel order R, G, B
    x = np.clip(rgb, 0, 1) ** 2.2                 # to linear light
    x = x * np.array([0.90, 0.985, 1.10])         # cool the strong yellow cast (the white wall reads cream-orange)
    x = x * 0.89                                  # a little exposure back: the wall and kurtas are near clipping
    y = (x * [.2126, .7152, .0722]).sum(-1, keepdims=True)
    k = 0.72; sh = np.where(y > k, k + (1 - k) * np.tanh((y - k) / (1 - k)), y)   # soft highlight shoulder
    x = x * (sh / np.maximum(y, 1e-6))
    s = np.clip(x, 0, 1) ** (1 / 2.2)             # back to sRGB
    s = s + 0.06 * np.sin(np.pi * (s - .5)) * (1 - np.abs(2 * s - 1) ** 2) * 0 + 0.05 * (s - .5) * (1 - (2 * s - 1) ** 2)   # gentle S in the mids
    # saturation: ease the very saturated reds (the rug) and keep everything else rich
    mx, mn = s.max(-1, keepdims=True), s.min(-1, keepdims=True); sat = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = s[..., :1], s[..., 1:2], s[..., 2:]
    redness = np.clip((r - np.maximum(g, b)) / np.maximum(r, 1e-6), 0, 1)
    f = 1 - 0.22 * redness * sat + 0.06 * (1 - sat)     # less on loud reds, a touch more on muted colours
    grey = (s * [.299, .587, .114]).sum(-1, keepdims=True)
    return np.clip(grey + (s - grey) * f, 0, 1)

if __name__ == '__main__':
    import sys
    n = 33; v = np.linspace(0, 1, n)
    b, g, r = np.meshgrid(v, v, v, indexing='ij')            # .cube order: red changes fastest
    out = grade(np.stack([r, g, b], -1).reshape(-1, 3))
    with open(sys.argv[1], 'w') as fh:
        fh.write(f'TITLE "rohitainapure.com video grade"\nLUT_3D_SIZE {n}\n')
        for row in out: fh.write(f'{row[0]:.6f} {row[1]:.6f} {row[2]:.6f}\n')
