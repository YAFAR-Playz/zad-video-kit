"""The mascot as a puppet. Units are pixels of the original picture; feet stand at (150, 392).

draw(canvas, x, y, scale, pose) puts his feet at (x, y) on a float RGB canvas (0-255).
Limbs, mouth, eyes and brows are drawn fresh every frame, so they bend instead of being slid around.
"""
import cv2, numpy as np, os, files
HERE = os.path.dirname(os.path.abspath(__file__)); K = 4
DARK, BASE, HIGH, INK = (np.array(c, 'f4') for c in ((3, 42, 26), (15, 84, 55), (52, 136, 102), (7, 15, 11)))
FOOT = np.array([150., 392.])

def _load(n):
    a = files.read(f'{HERE}/assets/rig/{n}.png')[..., [2, 1, 0, 3]].astype('f4')
    ys, xs = np.where(a[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    a = a[y0:y1, x0:x1]; a[..., 3] /= 255; a[..., :3] *= a[..., 3:]
    return cv2.copyMakeBorder(a, 4, 4, 4, 4, cv2.BORDER_CONSTANT), np.array([x0 - 4, y0 - 4]) / K
L = {n: _load(n) for n in 'body shoeB handUp'.split()}
_mip = {}
def _clean():   # his body as he looks standing free: pure greens, without the shadow the books and arm used to cast
    im, o = L['body']; a = np.maximum(im[..., 3:], 1e-3); g = im[..., 1:2] / a; h, w = g.shape[:2]
    yy = np.arange(h)[:, None, None] / h; floor = 80 - 34 * np.clip((yy - .62) / .38, 0, 1) ** 1.5
    g = np.where(g < floor, floor - (floor - g) * .22, g); g = cv2.GaussianBlur(g[..., 0], (0, 0), 5)[..., None]
    q = (g - 84) / 52; c = np.where(q > 0, BASE + (HIGH - BASE) * q, BASE + (BASE - DARK) * q * 1.25)
    L['bodyFree'] = (np.concatenate([c.clip(0, 255) * im[..., 3:], im[..., 3:]], -1).astype('f4'), o)
_clean()
CX = 180.                         # his centre line when he faces the viewer
def _front():
    '''The picture is a three-quarter view. Level each part, then mirror its best half so he truly faces front.'''
    W, H = 440 * K, 430 * K
    def level(n):
        im, o = L[n]; a = -.20; c, q = np.cos(a), np.sin(a); R = np.array([[c, -q], [q, c]]); p = np.array([184., 262.])
        t = R @ (o - p) + p; return cv2.warpAffine(im, np.array([[c, -q, t[0] * K], [q, c, t[1] * K]]), (W, H), flags=cv2.INTER_LINEAR)
    def shift(a, dx): return cv2.warpAffine(a, np.float32([[1, 0, dx * K], [0, 1, 0]]), (W, H))
    def twin(a, keep):                                    # keep = which side is copied across the centre line
        x = int(CX * K); o = a.copy(); n = min(x, W - x)
        if keep == 'L': o[:, x:x + n] = a[:, x - n:x][:, ::-1]; o[:, x + n:] = 0
        else: o[:, x - n:x] = a[:, x:x + n][:, ::-1]; o[:, :x - n] = 0
        return o
    b = level('bodyFree'); top = np.where(b[..., 3].max(1) > .5)[0][0] + 8; pk = np.where(b[top, :, 3] > .5)[0].mean() / K
    f = twin(shift(b, CX - pk), 'L'); al = f[..., 3:]; soft = cv2.GaussianBlur(f, (0, 0), 9 * K / 4)       # no seam down the middle
    m = np.exp(-((np.arange(W) / K - CX) / 14) ** 2)[None, :, None]; f[..., :3] = f[..., :3] * (1 - m) + soft[..., :3] / np.maximum(soft[..., 3:], .05) * al * m
    # bring out the star: a slimmer tip, side points that show below the headphones, a waist, wider feet corners
    ys = [35, 55, 70, 85, 100, 115, 130, 142, 150, 158, 168, 178, 190, 205, 220, 235, 250, 265, 280]
    k = [.98, .96, .95, .97, .97, .78, .73, .84, 1.03, 1.17, 1.18, 1.12, 1.01, .94, .93, .97, 1.02, 1.06, 1.06]      # the dip at 100-142 is where the cushions press in
    yy, xx = np.mgrid[0:H, 0:W].astype('f4'); sx = cv2.GaussianBlur(np.interp(np.arange(H) / K, ys, k).astype('f4')[:, None], (1, 0 | 81), 0, sigmaY=4 * K)
    f = cv2.remap(f, CX * K + (xx - CX * K) / sx, yy, cv2.INTER_LINEAR)
    import front; ph, bd = front.phones(); cups = ph[..., 3]
    ph = front.shade(ph, f[..., 3], 0, 0, 5, .55)                     # the head darkens the cushion it presses on
    f = front.shade(f, cups, 0, 0, 5, .55); f = front.shade(f, bd[..., 3], 0, 5, 3, .5)      # and the cushion and band darken him
    L['phonesF'] = front.crop(ph); L['bandF'] = front.crop(bd)
    L['bodyF'] = (f, np.zeros(2))
    for n in ('bodyF',):
        im, _ = L[n]; ys, xs = np.where(im[..., 3] > .003); y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
        L[n] = (im[max(y0, 0):y1, max(x0, 0):x1].copy(), np.array([max(x0, 0), max(y0, 0)]) / K)
    im, o = L['handUp']; x = np.arange(im.shape[1]) / K + o[0]; L['handUp'] = (im * np.clip((80 - x) / 1.5, 0, 1)[None, :, None].astype('f4'), o)
_front()

def aff(sx=1, sy=1, rot=0, shear=0, about=(0, 0), to=None):
    c, s = np.cos(rot), np.sin(rot); A = np.array([[c, -s], [s, c]]) @ np.array([[sx, shear], [0, sy]])
    a = np.array(about, 'f8'); t = (np.array(to, 'f8') if to is not None else a) - A @ a
    return np.array([[A[0, 0], A[0, 1], t[0]], [A[1, 0], A[1, 1], t[1]], [0, 0, 1.]])
def ap(M, p): p = np.atleast_2d(np.array(p, 'f8')); return p @ M[:2, :2].T + M[:2, 2]

def _box(cv, p, pad):
    H, W = cv.shape[:2]; a = np.floor(p.min(0) - pad).astype(int); b = np.ceil(p.max(0) + pad).astype(int)
    x0, y0, x1, y1 = max(a[0], 0), max(a[1], 0), min(b[0], W), min(b[1], H)
    return None if x1 - x0 < 2 or y1 - y0 < 2 else (x0, y0, x1, y1)
def sprite(cv, name, M):
    im, o = L[name]; sc = np.sqrt(abs(np.linalg.det(M[:2, :2]))) / K; k = K; lvl = 0
    while sc < .55: lvl += 1; sc *= 2; k /= 2          # pre-shrunk copies keep small sizes clean
    if (name, lvl) not in _mip: _mip[name, lvl] = cv2.resize(im, None, fx=.5 ** lvl, fy=.5 ** lvl, interpolation=cv2.INTER_AREA) if lvl else im
    im = _mip[name, lvl]; h, w = im.shape[:2]
    c = ap(M, np.array([[0, 0], [w, 0], [0, h], [w, h]]) / k + o); b = _box(cv, c, 2)
    if b is None: return
    T = np.array([[1, 0, -b[0]], [0, 1, -b[1]], [0, 0, 1.]]) @ M @ np.array([[1 / k, 0, o[0]], [0, 1 / k, o[1]], [0, 0, 1.]])
    r = cv2.warpAffine(im, T[:2], (b[2] - b[0], b[3] - b[1]), flags=cv2.INTER_LINEAR)
    v = cv[b[1]:b[3], b[0]:b[2]]; v *= 1 - r[..., 3:]; v += r[..., :3]

def smooth(p, closed=False, n=10):
    p = np.array(p, 'f8'); N = len(p); o = []
    for i in range(N if closed else N - 1):
        g = (lambda j: p[j % N]) if closed else (lambda j: p[min(max(j, 0), N - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: o.append(p[-1:])
    return np.concatenate(o)
def _mask(cv, polys, strokes, pad=4):
    """antialiased coverage of filled outlines and round strokes, in canvas pixels"""
    allp = np.concatenate([p for p in polys] + [p for p, _ in strokes]); w = max([w for _, w in strokes] + [0])
    b = _box(cv, allp, w / 2 + pad)
    if b is None: return None, None
    m = np.zeros((b[3] - b[1], b[2] - b[0]), 'u1'); f = lambda p: [np.round((p - b[:2] - .5) * 16).astype(np.int32)]
    for p in polys: cv2.fillPoly(m, f(p), 255, cv2.LINE_AA, 4)
    for p, w in strokes: cv2.polylines(m, f(p), False, 255, max(int(round(w)), 1), cv2.LINE_AA, 4)
    return m.astype('f4') / 255, b
def paint(cv, m, b, col, a=1.):
    if m is None: return
    v = cv[b[1]:b[3], b[0]:b[2]]; m = (m * a)[..., None]; v *= 1 - m; v += np.asarray(col, 'f4') * m
def clay(cv, polys, strokes, sc, rim=13, lift=0., shadow=.35):
    """green clay: bright where it faces the light (up and left), dark underneath, like the original"""
    m, b = _mask(cv, polys, strokes, 10 * sc)
    if m is None: return
    if shadow:
        s = cv2.GaussianBlur(np.roll(m, int(3 * sc), 0), (0, 0), 3 * sc) * shadow * (1 - m); v = cv[b[1]:b[3], b[0]:b[2]]
        under = 1 - s * (v.sum(-1) < 420) * 1.; v *= under[..., None]   # only darkens the body, never the backdrop
    d = cv2.distanceTransform((m > .5).astype('u1'), cv2.DIST_L2, 5) / sc; t = np.clip(1 - d / rim, 0, 1)
    d = cv2.GaussianBlur(d, (0, 0), 1.6 * sc); gx = cv2.Sobel(d, 5, 1, 0) * sc / 8; gy = cv2.Sobel(d, 5, 0, 1) * sc / 8
    q = np.clip((gx * .35 + gy * .94) * t * 1.15 + .10 + lift, -1, 1)[..., None]
    q = cv2.GaussianBlur(q, (0, 0), 1.5 * sc)[..., None]
    paint(cv, m, b, np.where(q > 0, BASE + (HIGH - BASE) * q, BASE + (BASE - DARK) * q))
def crease(cv, pts, M, w, sc, a=.8):
    m, b = _mask(cv, [], [(smooth(ap(M, pts)), w * sc)], 4 * sc)
    if m is not None: paint(cv, cv2.GaussianBlur(m, (0, 0), .8 * sc), b, DARK * .7, a)

def ell(cx, cy, rx, ry, n=48):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)

def hand(cv, kind, M, sc):
    """wrist at (0,0), fingers along +x. A thumb and three fingers."""
    A = lambda p: smooth(ap(M, p)); W = lambda w: w * sc
    if kind == 'point':
        clay(cv, [ap(M, ell(17, 1, 21, 19))], [(A([(20, -10), (40, -13), (62, -13)]), W(14)), (A([(8, -10), (16, -24), (25, -33)]), W(14))], sc)
        for y in (2, 13): clay(cv, [], [(A([(19, y), (33, y)]), W(13))], sc, rim=7, shadow=.5)
    elif kind == 'rest':
        clay(cv, [ap(M, ell(16, 0, 19, 17))], [(A([(24, -9), (38, -11), (47, -9)]), W(13.5)), (A([(25, 1), (42, 1), (52, 3)]), W(13.5)),
             (A([(22, 10), (37, 12), (46, 14)]), W(13.5)), (A([(8, -9), (18, -22), (29, -27)]), W(13))], sc)
        for y in (-4, 7): crease(cv, [(28, y), (44, y + 1)], M, 2, sc)
    else:                                                                       # open hand
        clay(cv, [ap(M, ell(16, 0, 20, 19))], [(A([(22, -11), (40, -19), (51, -25)]), W(14)), (A([(25, 0), (44, -1), (57, -2)]), W(14.5)),
             (A([(22, 10), (38, 16), (50, 20)]), W(14)), (A([(6, -9), (6, -25), (11, -37)]), W(14))], sc)
def limb(cv, a, b, bend, w, sc):
    """a soft arm or leg from a to b that bows sideways by `bend`"""
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); d = b - a; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6)
    clay(cv, [], [(smooth([a, a + d * .5 + n * bend * sc, b], n=14), w * sc)], sc)
    e = b - (a + d * .5 + n * bend * sc); return np.arctan2(e[1], e[0])

REST = dict(books=0, bob=0, lean=0, squash=0, hop=0, face=1, look=(0, 0), blink=0, brow=0, worry=0, mouth=0, wide=0, smile=1, nod=0, tilt=0,
            L=dict(a=35, r=.92, hand='rest', rot=None), R=dict(a=35, r=.92, hand='rest', rot=None), lag=0)
LEVEL = -.20                      # the picture tilts his face by about 12 degrees; standing, he faces you squarely
ARM = 112

def face(cv, M, sc, p):
    q = lambda pts: ap(M, pts); lk = np.array(p['look'], 'f8'); drift = lk * [5, 4]; bl = np.clip(p['blink'], 0, 1); bl = 1. if bl > .55 else bl
    front = not p['books']
    eyes = (((151, 151.5, 16.5, 18.3), (156.7, 152, 11.6, 16.3), (161.8, 144.6, 3.4)), ((220.5, 166.5, 14.3, 17.3), (226.5, 165, 12.8, 16.8), (231.3, 157.6, 3.6)))
    if front: eyes = tuple(((x, 161, 16, 18.4), (x + (CX - x) * .035, 161.5, 11.2, 14.2), (x + 4.4, 155.5, 3.4)) for x in (CX - 36, CX + 36))
    for (e, pu, hi) in eyes:
        off = drift * .5; c = np.array(e[:2]) + off
        if bl > .82:                                                             # closed: one curved lash line
            m, b = _mask(cv, [], [(smooth(q([c + (-e[2], 1), c + (0, 6), c + (e[2], 1)])), 4 * sc)]); paint(cv, m, b, INK); continue
        white = ell(*c, e[2], e[3]); m, b = _mask(cv, [q(white)], [])
        if m is None: continue
        lid = c[1] - e[3] + 2 * e[3] * bl; cut, _ = np.ones_like(m), 0
        if bl > .01:
            H = np.zeros_like(m, 'u1'); top = q([(c[0] - 40, lid), (c[0], lid + 4 * bl), (c[0] + 40, lid), (c[0] + 40, lid + 90), (c[0] - 40, lid + 90)]) - b[:2]
            cv2.fillPoly(H, [np.round(top * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); cut = H.astype('f4') / 255
        m0 = m; m = m * cut; paint(cv, m, b, (247, 241, 228))
        def inside(shape, col):
            k = np.zeros(m.shape, 'u1'); cv2.fillPoly(k, [np.round((q(shape) - b[:2] - .5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); paint(cv, k.astype('f4') / 255 * m, b, col)
        base = np.array(pu[:2]) + off; o = lk * [6, 5]
        inside(ell(*(base + o), pu[2], pu[3]), INK); inside(ell(*(np.array(hi[:2]) + off + o * .9), hi[2], hi[2]), (250, 248, 240))
        if bl > .05:
            k, _b = _mask(cv, [], [(smooth(q([(c[0] - 40, lid), (c[0], lid + 4 * bl), (c[0] + 40, lid)])), 3.2 * sc)])
            z = np.zeros_like(cv[..., 0]); z[_b[1]:_b[3], _b[0]:_b[2]] = k; paint(cv, z[b[1]:b[3], b[0]:b[2]] * m0, b, INK)
    bw, wo = p['brow'], p['worry']; brows = None
    if front:
        lb = np.array([(141.5, 120.5), (144.5, 113), (150, 111.5), (160, 116.5), (169.5, 125), (175.5, 132), (173, 139), (167, 140.5), (161, 136), (154, 128.5), (147, 124.5)])
        lb = ap(aff(rot=-.36, about=(158, 126), to=(CX - 34, 134)), lb); rb = lb * [-1, 1] + [2 * CX, -2.5]; brows = ((lb, (CX - 34, 134), -1), (rb, (CX + 34, 131.5), 1))
    for pts, piv, s in brows or (([(141.5, 120.5), (144.5, 113), (150, 111.5), (160, 116.5), (169.5, 125), (175.5, 132), (173, 139), (167, 140.5), (161, 136), (154, 128.5), (147, 124.5)], (158, 126), -1),
                        ([(203, 143), (215, 142), (226, 140), (232, 137), (240, 136.5), (244, 140.5), (242.5, 145.5), (237, 148), (228, 150), (215, 150.5), (205, 151), (202, 147)], (223, 144), 1)):
        B = aff(rot=s * (wo * .62 + bw * .12), about=piv, to=np.array(piv) + drift * .6 + (0, -11 * bw - 7 * wo))
        m, b = _mask(cv, [q(smooth(ap(B, pts), True, 6))], []); paint(cv, m, b, INK)
    # mouth: the smirk from the picture, opening with the voice
    o, wd = np.clip(p['mouth'], 0, 1), np.clip(p['wide'], -1, 1); f = p['smile']; w = 19 + 3 * wd - 6 * o * (1 - max(wd, 0)) * (.4 if wd >= 0 else 1) + 6 * min(wd, 0); c = np.array([CX, 187.] if front else [183., 183.]) + drift
    if o < .06:
        m, b = _mask(cv, [], [(smooth(q([c + (-w, -3.6 * f), c + (-w * .55, 3.2 * f), c + (0, 6 * f), c + (w * .55, 3.4 * f), c + (w, -4.2 * f)])), 3.7 * sc)]); paint(cv, m, b, INK)
    else:
        h = 6 + 19 * o; top = [c + (-w, -4 * f), c + (-w * .5, 0 - 1 * o), c + (0, 1.5 - 2 * o), c + (w * .5, 0 - 1 * o), c + (w, -3 * f)]
        bot = [c + (w * .82, h * .55), c + (w * .4, h * .95), c + (0, h * 1.05), c + (-w * .45, h * .92), c + (-w * .85, h * .5)]
        m, b = _mask(cv, [q(smooth(top + bot, True, 8))], []); paint(cv, m, b, (52, 14, 16))
        if m is not None and o > .2:
            k = np.zeros(m.shape, 'u1'); cv2.fillPoly(k, [np.round((q(ell(c[0], c[1] + h * 1.08, w * .72, h * .46)) - b[:2]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            paint(cv, k.astype('f4') / 255 * m, b, (214, 92, 74))
        m, b = _mask(cv, [], [(smooth(q(top + bot + top[:1]), False, 8), 2.4 * sc)]); paint(cv, m, b, INK)

def draw(cv, x, y, s, pose=None):
    p = {**REST, **(pose or {})}; s = float(s); at = np.array([x, y], 'f8'); g = p['squash']
    Wd = aff(s, s, about=FOOT, to=at)                                            # ground, never deforms
    if p['books']:
        FOOTB = Wd; B = Wd @ aff(1 + g * .35, 1 - g * .35, rot=p['tilt'] * .4, shear=-p['lean'] * .35, about=(170, 330))
    else:
        BS = Wd @ aff(1 + g * .55, 1 - g, about=(CX, 388), to=(CX, 388 - p['hop'] - p['bob']))
        B = BS @ aff(rot=p['tilt'], shear=-p['lean'], about=(CX, 262))
    sh = _box(cv, ap(Wd, [(55, 375), (290 if not p['books'] else 400, 410)]), 40 * s)      # soft contact shadow
    if sh:
        k = np.zeros((sh[3] - sh[1], sh[2] - sh[0]), 'f4'); lift = 1 / (1 + p['hop'] / 60)
        cx = 230 if p['books'] else CX; c = ap(Wd, [(cx, 391)])[0] - sh[:2]
        cv2.ellipse(k, (int(c[0]), int(c[1])), (int((180 if p['books'] else 105) * s * (.7 + .3 * lift)), int(8 * s)), 0, 0, 360, .38 * lift, -1)
        cv[sh[1]:sh[3], sh[0]:sh[2]] *= 1 - cv2.GaussianBlur(k, (0, 0), 7 * s)[..., None]
    HB = B @ aff(rot=p['lag'] * .5, about=(190, 150), to=(190, 150 - p['nod'] * 2))
    arms = [('L', (104, 192), 1)] + ([] if p['books'] == 1 else [('R', (283, 196), -1)])
    def draw_arms():
        for side, sho, flip in arms:
            a = p[side]
            if p['books']: S0 = ap(B, [sho])[0]; F0 = B
            else: S0 = ap(B, [(CX - 66, 204) if side == 'L' else (CX + 66, 204)])[0]; F0 = BS
            th = np.radians(a['a']); out = -1 if side == 'L' else 1; d = np.array([out * np.sin(th), np.cos(th)])
            T = S0 + d * ARM * a['r'] * s; n = np.array([-d[1], d[0]]); side_ = np.tanh(4 * (n @ np.array([out * .8, .6])))
            bow = (.62 if p['books'] else .46) * ARM * np.sqrt(max(1 - min(a['r'], 1) ** 2, 0)) * side_; ang = limb(cv, S0, T, bow, 27, s)
            if a['hand'] == 'up':
                sprite(cv, 'handUp', aff(s * (1 if flip > 0 else -1), s, rot=(a.get('rot') or 0), about=(72, 197), to=T))
            else:
                r = ang if a.get('rot') is None else a['rot']; f = (-1 if np.cos(r) < 0 else 1) if p['books'] else -out * (1 if a.get('hang', np.sin(r) > .8) else -1)      # thumbs always towards his body
                hand(cv, a['hand'], np.array([[np.cos(r) * s, -np.sin(r) * s * f, T[0]], [np.sin(r) * s, np.cos(r) * s * f, T[1]], [0, 0, 1.]]), s)
    if p['books']:
        sprite(cv, 'cupL', HB); sprite(cv, 'armB', B); sprite(cv, 'books', Wd); sprite(cv, 'legB', Wd); sprite(cv, 'body', B); sprite(cv, 'legF', Wd)
        sprite(cv, 'shoeA', Wd); sprite(cv, 'shoeB', Wd)
    else:
        up = p['hop']; tuck = min(up / 60, 1)                                    # feet stay planted unless he jumps
        FA = Wd @ aff(rot=.14 * tuck, about=(144, 390), to=(CX - 37, 388 - up)); FB = Wd @ aff(-1, 1, rot=-.14 * tuck, about=(144, 390), to=(CX + 37, 388 - up))
        for hip, foot, F, bd in (((CX - 34, 262), (144, 328), FA, 3), ((CX + 34, 262), (144, 328), FB, -3)): limb(cv, ap(BS, [hip])[0], ap(F, [foot])[0], bd * (1 + 5 * max(g, 0)), 30, s)
        draw_arms(); sprite(cv, 'shoeB', FA); sprite(cv, 'shoeB', FB); sprite(cv, 'phonesF', HB); sprite(cv, 'bodyF', B)
    if p['books'] == 1: sprite(cv, 'armR', B)
    face(cv, B, s, p) if p['face'] else None
    if p['books']: sprite(cv, 'cupR', HB); sprite(cv, 'band', HB)
    else: sprite(cv, 'bandF', HB)
    if p['books']: draw_arms()
