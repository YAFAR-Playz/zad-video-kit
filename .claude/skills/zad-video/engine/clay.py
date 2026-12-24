"""Clay objects: any outline becomes a soft, lit, slightly bumpy piece of clay, matching the star. No graphics card needed."""
import cv2, numpy as np
COLORS = dict(green=(30, 118, 82), orange=(247, 106, 38), red=(236, 62, 38), yellow=(248, 204, 62), purple=(160, 122, 222), blue=(62, 140, 214), teal=(18, 160, 156),
              pink=(240, 130, 160), cream=(238, 216, 186), white=(246, 243, 236), grey=(150, 160, 160), brown=(150, 92, 56), black=(44, 50, 50))
def rgb(c): return np.array(COLORS[c] if isinstance(c, str) else c, 'f4')
def _poly(n, r=1., turn=-90): a = np.radians(np.arange(n) * 360 / n + turn); return np.stack([r * np.cos(a), r * np.sin(a)], 1)
def _polar(f, n=240): a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = f(a); return np.stack([r * np.cos(a), r * np.sin(a)], 1)
def _star(k=5, inner=.52): a = np.radians(np.arange(2 * k) * 180 / k - 90); r = np.where(np.arange(2 * k) % 2 == 0, 1.08, 1.08 * inner); return np.stack([r * np.cos(a), r * np.sin(a) + .06], 1)
def _heart(): t = np.linspace(0, 2 * np.pi, 200, endpoint=False); return np.stack([16 * np.sin(t) ** 3, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], 1) / 16.5
def _drop(): t = np.linspace(0, 2 * np.pi, 200, endpoint=False); return np.stack([.72 * np.sin(t) * np.sin(t / 2) ** 1.4 * 1.15, -np.cos(t)], 1)
SHAPES = dict(circle=lambda: _polar(lambda a: a * 0 + 1), square=lambda: np.array([(-.86, -.86), (.86, -.86), (.86, .86), (-.86, .86)]), triangle=lambda: _poly(3, 1.1) + [0, .2], diamond=lambda: _poly(4), hexagon=lambda: _poly(6), pentagon=lambda: _poly(5),
    star=_star, blob=lambda: _polar(lambda a: .93 + .06 * np.sin(3 * a + .6) + .035 * np.sin(5 * a + 2)), cell=lambda: _polar(lambda a: .95 + .03 * np.sin(4 * a + 1) + .025 * np.sin(7 * a)), bean=lambda: _polar(lambda a: .86 + .13 * np.cos(2 * a) - .10 * np.sin(a)),
    pill=lambda: np.concatenate([_polar(lambda a: a * 0 + .42)[180:] + [.56, 0], _polar(lambda a: a * 0 + .42)[:60] + [.56, 0], _polar(lambda a: a * 0 + .42)[60:180] - [.56, 0]]), heart=_heart, drop=_drop,
    leaf=lambda: np.stack([np.r_[np.linspace(-1, 1, 60), np.linspace(1, -1, 60)], np.r_[-.52 * np.sin(np.linspace(0, np.pi, 60)) ** .8, .52 * np.sin(np.linspace(0, np.pi, 60)) ** .8]], 1),
    cloud=lambda: _polar(lambda a: .80 + .12 * np.abs(np.sin(2.5 * a + .4))) * [1.1, .8], gear=lambda: _polar(lambda a: .86 + .13 * np.tanh(5 * np.sin(9 * a))), spiky=lambda: _polar(lambda a: .82 + .18 * np.abs(np.cos(6 * a)) ** 3),
    bolt=lambda: np.array([(.2, -1), (-.62, .14), (-.08, .14), (-.24, 1), (.62, -.2), (.08, -.2), (.42, -1)]), flame=lambda: np.array([(0, -1.05), (.3, -.55), (.62, -.1), (.68, .4), (.4, .85), (0, 1), (-.4, .85), (-.68, .4), (-.5, -.05), (-.3, .08), (-.22, -.4)]),
    arrow=lambda: np.array([(-1, -.26), (.2, -.26), (.2, -.66), (1, 0), (.2, .66), (.2, .26), (-1, .26)]), plus=lambda: np.array([(-.3, -1), (.3, -1), (.3, -.3), (1, -.3), (1, .3), (.3, .3), (.3, 1), (-.3, 1), (-.3, .3), (-1, .3), (-1, -.3), (-.3, -.3)]),
    minus=lambda: np.array([(-1, -.3), (1, -.3), (1, .3), (-1, .3)]), tick=lambda: np.array([(-.95, .05), (-.6, -.3), (-.25, .1), (.62, -.75), (.95, -.42), (-.24, .78)]), cross=lambda: SHAPES['plus']() @ np.array([[.707, .707], [-.707, .707]]),
    ring=lambda: _polar(lambda a: a * 0 + 1), tube=lambda: np.array([(-.42, -1), (.42, -1), (.42, .6), (.3, .9), (0, 1), (-.3, .9), (-.42, .6)]))
ROUND = dict(square=.13, triangle=.11, diamond=.10, hexagon=.08, pentagon=.09, star=.13, bolt=.05, flame=.10, arrow=.06, plus=.06, minus=.08, tick=.06, cross=.06, tube=.07)
def pts(shape): return np.array(shape, float) if not isinstance(shape, str) else SHAPES[shape]()
def names(): return sorted(SHAPES)
def _res(p, n=240):
    q = np.vstack([p, p[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, d[-1], n, endpoint=False); o = np.stack([np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])], 1)
    return np.roll(o, -int(np.argmin(np.arctan2(o[:, 1], o[:, 0]) ** 2)), 0)
PAD = 1.32                                                              # a unit shape spans -1..1 inside a canvas of -1.32..1.32
def _pad(aspect): return max(PAD, aspect * 1.12 + .12)
def _mask(shape, n, aspect=1., rnd=None, to=None, u=0., P=PAD):
    p = pts(shape)
    if to is not None and u > 0: p = _res(p) * (1 - u) + _res(pts(to)) * u
    r = rnd if rnd is not None else (ROUND.get(shape, .03) if isinstance(shape, str) else .05); m = np.zeros((n, n), 'u1'); k = n / 2 / P
    cv2.fillPoly(m, [np.round((p * [aspect, 1] * k + n / 2) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m.astype('f4') / 255; s = max(r * k * .8, .8); m = cv2.GaussianBlur(m, (0, 0), s); m = np.clip((m - .5) * s * 2.2 + .5, 0, 1)
    if shape == 'ring': g = np.zeros((n, n), 'u1'); cv2.circle(g, (n // 2, n // 2), int(.62 * k), 255, -1, cv2.LINE_AA); m = m * (1 - g / 255.)
    return m.astype('f4')
_noise = None
def _span(a):
    """the part of a picture that has something in it: left, top, right, bottom"""
    y, x = np.where(a.max(1) > .002)[0], np.where(a.max(0) > .002)[0]; return (x[0] - 1, y[0] - 1, x[-1] + 2, y[-1] + 2) if len(x) and len(y) else (0, 0, 1, 1)
def _bump(n):
    global _noise
    if _noise is None: g = np.random.default_rng(3); _noise = sum(a * cv2.resize(g.standard_normal((s, s)).astype('f4'), (1400, 1400), interpolation=cv2.INTER_CUBIC) for s, a in ((70, 1.), (190, .6)))
    return _noise[:n, :n] if n <= 1400 else cv2.resize(_noise, (n, n))
_kept, _bytes = {}, 0
def make(*a, **k):
    """keeps finished pieces, up to about 260 MB, dropping the oldest first"""
    global _bytes
    key = (a, tuple(sorted(k.items()))); r = _kept.pop(key, None)
    if r is None:
        r = _make(*a, **k); _bytes += r[0].nbytes + r[1].nbytes
        while _bytes > 260e6 and _kept: o = _kept.pop(next(iter(_kept))); _bytes -= o[0].nbytes + o[1].nbytes
    _kept[key] = r; return r
def _make(shape, color, px, aspect=1., bend=0., half='', cut=None, to=None, u=0., inner=None, turn=0):
    """px = height of the finished piece. Returns premultiplied RGBA and a wall shadow, both on the same square canvas."""
    ss = 2 if px < 420 else 1; P = _pad(aspect); n = int(px / 2 * P * 2 * ss); m = _mask(shape, n, aspect, None, to, u, P); k = n / 2 / P
    yy, xx = np.mgrid[0:n, 0:n].astype('f4'); ux, uy = (xx - n / 2) / k, (yy - n / 2) / k
    if cut:                                                             # a pocket in the shape of something else: (shape, x, y, size, turn)
        cs, cx, cy, cz, cr = cut; c = _mask(cs, n, P=P); a = np.radians(cr); co, si = np.cos(a), np.sin(a); X, Y = (ux - cx) / cz, (uy - cy) / cz
        hole = cv2.remap(c, ((X * co + Y * si) * k + n / 2).astype('f4'), ((-X * si + Y * co) * k + n / 2).astype('f4'), cv2.INTER_LINEAR); slot = np.clip((cz * .74 - np.abs(ux - cx)) * k + .5, 0, 1) * (uy < cy - cz * .18); e = max(.035 * k, 1); hole = cv2.GaussianBlur(np.maximum(hole, slot).astype('f4'), (0, 0), e); m = m * (1 - np.clip((hole - .5) * e * 2.2 + .5, 0, 1))
    if half: m = m * np.clip((ux if half == 'right' else -ux) * k - .02 * k + .5, 0, 1)
    if bend: b = bend; m = cv2.remap(m, ((ux + b * (.20 * np.sin(uy * 3.1 + .5) + .10 * np.sin(uy * 6.5 + 1))) * k + n / 2).astype('f4'), ((uy + b * .17 * np.sin(ux * 3.3 + 1.1)) * k + n / 2).astype('f4'), cv2.INTER_LINEAR)
    if turn: m = cv2.warpAffine(m.astype('f4'), cv2.getRotationMatrix2D((n / 2, n / 2), -turn, 1), (n, n))      # turned before it is lit, so the light always comes from above
    m = m.astype('f4'); R = .34 * k; d = np.minimum(cv2.distanceTransform((np.pad(m, 1) > .5).astype('u1'), cv2.DIST_L2, 5)[1:-1, 1:-1] / R, 1); h = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * R
    h = cv2.GaussianBlur(h, (0, 0), max(R * .16, 1)) + _bump(n) * min(.0028 * k, .30); gx = cv2.Sobel(h, 5, 1, 0) / 8; gy = cv2.Sobel(h, 5, 0, 1) / 8; z = 1 / np.sqrt(1 + gx * gx + gy * gy)
    l = (.30 * gx + .66 * gy + .66) * z + .05 * -uy; v = ((l - .64) * 1.55).clip(-1, 1)[..., None]; B = rgb(color); D, G = B * .36, B + (255 - B) * .42
    c = np.where(v > 0, B + (G - B) * v, B + (B - D) * v); im = np.dstack([c * m[..., None], m]).astype('f4')
    if inner is not None:                                               # a smaller piece inside, such as a nucleus: (shape, colour, x, y, size)
        s, col, x, y, sz = inner; q = make(s, col, max(int(px * sz), 8)); w = cv2.resize(q[0], None, fx=ss, fy=ss) if q[0].shape[0] * ss < n and px * sz < 420 and ss == 2 else q[0]
        w = cv2.resize(q[0], (int(n * sz), int(n * sz)), interpolation=cv2.INTER_AREA); X, Y = int(n / 2 + x * k - w.shape[1] / 2), int(n / 2 + y * k - w.shape[0] / 2); sl = np.s_[max(Y, 0):Y + w.shape[0], max(X, 0):X + w.shape[1]]; w = w[max(-Y, 0):, max(-X, 0):][:n, :n]; o = im[sl]; w = w[:o.shape[0], :o.shape[1]]; o[:] = o * (1 - w[..., 3:]) + w
    if ss == 2: im = cv2.resize(im, (n // 2, n // 2), interpolation=cv2.INTER_AREA)
    pad = 60; sh = cv2.GaussianBlur(np.pad(im[..., 3], pad), (0, 0), max(px * .055, 6)); return im, sh, pad, _span(im[..., 3]), _span(sh)
