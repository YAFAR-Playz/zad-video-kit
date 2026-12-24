"""Front-view parts of the mascot, sculpted from simple outlines with the picture's own colours: a chubby star and headphones."""
import cv2, numpy as np
K = 4; CX = 180.
GREEN = [(3, 42, 26), (15, 84, 55), (58, 142, 108)]; CREAM = [(150, 112, 80), (222, 199, 168), (247, 233, 211)]; PAD = [(120, 84, 58), (188, 152, 118), (222, 192, 158)]
W, H = 440, 430
def outline(pts, soft):
    """fill, then blur and re-cut: every corner, inner and outer, comes out round"""
    m = np.zeros((H * K, W * K), 'u1'); cv2.fillPoly(m, [np.round(np.array(pts) * K).astype(np.int32)], 255); m = cv2.GaussianBlur(m.astype('f4') / 255, (0, 0), soft * K)
    return np.clip((m - .5) * soft * K * 2.2 + .5, 0, 1)
def tube(pts, w0, w1):
    m = np.zeros((H * K, W * K), 'u1'); n = len(pts)
    for i, p in enumerate(pts): cv2.circle(m, tuple(int(round(v * K)) for v in p), int((w0 + (w1 - w0) * abs(i / (n - 1) * 2 - 1)) * K), 255, -1, cv2.LINE_AA)
    return m.astype('f4') / 255
def sculpt(m, pal, R, puff=1.):
    """a soft dome over the outline, lit from above and a little to the left"""
    q = 2; s = cv2.resize(m, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA); k = K / q
    d = np.minimum(cv2.distanceTransform((s > .5).astype('u1'), cv2.DIST_L2, 5) / k / R, 1); h = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * R * puff
    h = cv2.GaussianBlur(h, (0, 0), R * k * .22); gx = cv2.Sobel(h, 5, 1, 0) * k / 8; gy = cv2.Sobel(h, 5, 0, 1) * k / 8
    z = 1 / np.sqrt(1 + gx * gx + gy * gy); l = (-.26 * -gx + -.74 * -gy + .62) * z                     # 0.62 on the flat front
    l = l + .05 * (1 - np.linspace(0, 2, l.shape[0]))[:, None].astype('f4'); D, B, G = (np.array(c, 'f4') for c in pal)
    v = ((l - .60) * 1.7).clip(-1, 1)[..., None]; c = np.where(v > 0, B + (G - B) * v, B + (B - D) * v * .72)
    c = cv2.resize(c.astype('f4'), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR); return np.dstack([c * m[..., None], m]).astype('f4')
def over(a, b): return b + a * (1 - b[..., 3:])
def shade(a, m, dx, dy, blur, amt):
    """contact shadow of m on whatever is already in a"""
    s = cv2.GaussianBlur(np.roll(m, (int(dy * K), int(dx * K)), (0, 1)), (0, 0), blur * K); a = a.copy(); a[..., :3] *= 1 - amt * s[..., None]; return a
def crop(a):
    if not (a[..., 3] > .003).any(): return a[:4, :4].copy(), np.zeros(2)
    ys, xs = np.where(a[..., 3] > .003); y0, y1, x0, x1 = max(ys.min() - 3, 0), ys.max() + 4, max(xs.min() - 3, 0), xs.max() + 4
    return a[y0:y1, x0:x1].copy(), np.array([x0, y0]) / K
FIT = dict(tilt=9, x=68, y=113, pad=(12, 31), shell=(15, 29), gap=20, band=(82, 72, 105), over=False)
def phones(fit=None):
    """headphones seen from the front. The cups press on the SIDES of his head, so we see them edge-on: a cushion, then the shell.
    Returns the part drawn behind his body and the part drawn in front of it."""
    o = {**FIT, **(fit or {})}; TILT = o['tilt']; bx, by, cy = o['band']
    t = np.linspace(np.pi, 2 * np.pi, 160); band = tube(np.stack([CX + bx * np.cos(t), cy + by * np.sin(t)], 1), 8.4, 8.4)
    def slab(c0, w, h, rot, rnd):                          # a rounded slab, tilted to lie against the head
        a = np.radians(rot); c, q = np.cos(a), np.sin(a); return outline([(c0[0] + x * c - y * q, c0[1] + x * q + y * c) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))], rnd)
    out = sculpt(band, CREAM, 8.4); top = out.copy(); a = np.radians(TILT)
    for s in (-1, 1):
        n = np.array([s * np.cos(a), -np.sin(a)]); p = np.array([CX + s * o['x'], o['y']])
        pad = slab(p, *o['pad'], -s * TILT, 8); shell = slab(p + n * o['gap'], *o['shell'], -s * TILT, 11)
        out = shade(out, shell, 0, 1, 2.5, .3); out = over(out, sculpt(shell, CREAM, 15)); out = shade(out, pad, 0, 0, 1.6, .35); out = over(out, sculpt(pad, PAD, 10))
    if o['over']: return out * 0, out
    x = np.abs(np.arange(W * K) / K - CX); top *= np.clip((44 - x) / 2, 0, 1)[None, :, None].astype('f4'); return out, top
