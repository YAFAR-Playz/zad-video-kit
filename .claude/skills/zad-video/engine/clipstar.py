"""The star, played from his filmed moves. Each move is a short clip; the lesson says which part plays on which word,
his own mouth is put back on and follows the voice, and frames in between are worked out so he moves at 60 a second."""
import bisect, json, numpy as np, cv2, stage, files, moves
from collections import OrderedDict
from act import mouth_track, HZ
from face import fill, frame_of
F = stage.Film; _build0, _dive0 = F._build, F._dive
Y0, SC, YC, SCC, FOOT, MID = 985, 1.13, 905, 1.24, 681, 640; AIR = .46
class Clip:
    def __init__(s, n): s.name = n; p = moves.path(n); files.fetch(p + '.mp4'); s.v = cv2.VideoCapture(p + '.mp4'); j = moves.facts(n); s.n = len(j['eyes']); s.eyes = np.array(j['eyes']); s.mouth = np.array(j['mouth']); s.pace = np.r_[0, np.cumsum(np.where(np.array(j['shut'][:-1]), .30, 1.))]; s.c = OrderedDict(); s.i = 0; s.fl = OrderedDict()
    def raw(s, k):
        if k not in s.c:
            if not 0 <= k - s.i < 40: s.v.set(1, k); s.i = k
            while s.i <= k:
                ok, f = s.v.read(); s.i += 1
                if not ok: raise SystemExit(f'His move "{s.name}" could not be read. If this folder is in iCloud or OneDrive, wait for it to finish syncing and try again.')
            s.c[k] = lift(f)
            while len(s.c) > 6: s.c.popitem(last=False)
        return s.c[k]
    def at(s, x):
        """the picture between two film frames: both are pushed along the movement to the same instant"""
        x = min(max(x, 0), s.n - 1.001); k = int(x); u = x - k; e = s.eyes[k] * (1 - u) + s.eyes[k + 1] * u; m = s.mouth[k] * (1 - u) + s.mouth[k + 1] * u
        if u < .04: return s.raw(k), e, m
        if u > .96: return s.raw(k + 1), e, m
        a, b = s.raw(k), s.raw(k + 1)
        if k not in s.fl:
            s.fl[k] = flow(a, b)
            while len(s.fl) > 4: s.fl.popitem(last=False)
        return between(a, b, s.fl[k], u), e, m
def lift(f):
    """off the blue, colour multiplied by coverage; the edge is pulled in a touch so no blue or dark rim stays"""
    f = f.astype('f4'); o = f[..., 0] - np.maximum(f[..., 1], f[..., 2]); a = 1 - np.clip((o - 12) / 90, 0, 1); a = np.clip((cv2.GaussianBlur(a, (0, 0), 1.7) - .43) / .30, 0, 1); core = (cv2.erode((o < 4).astype('u1'), np.ones((5, 5)))).astype('f4')
    w = cv2.GaussianBlur(core, (0, 0), 3) + 1e-4; near = cv2.GaussianBlur(f * core[..., None], (0, 0), 3) / w[..., None]; edge = ((a > 0) & (core < .5) & (w > .02))[..., None]; c = np.where(edge, near, f); c[..., 0] = np.minimum(c[..., 0], np.maximum(c[..., 1], c[..., 2]))
    return np.dstack([c[..., ::-1] * a[..., None], a]).astype('f4')
_D = cv2.DISOpticalFlow_create(1); YY, XX = np.mgrid[0:720, 0:1280].astype('f4')
def flow(a, b):
    g = lambda q: cv2.resize((q[..., :3] @ np.float32([.3, .59, .11]) + 40 * (1 - q[..., 3])).clip(0, 255).astype('u1'), (640, 360), interpolation=cv2.INTER_AREA); p, q = g(a), g(b)
    return tuple(cv2.resize(z, (1280, 720)) * 2 for z in (_D.calc(p, q, None), _D.calc(q, p, None)))
def between(a, b, fl, u):
    ab, ba = fl; A = cv2.remap(a, XX - u * ab[..., 0], YY - u * ab[..., 1], 1); B = cv2.remap(b, XX - (1 - u) * ba[..., 0], YY - (1 - u) * ba[..., 1], 1)
    d = np.maximum(np.abs(A[..., 3] - B[..., 3]), np.abs(A[..., :3] - B[..., :3]).max(-1) / 255); d = np.clip(cv2.GaussianBlur(d, (0, 0), 2) * 6 - .5, 0, 1); w = (u + (float(u >= .5) - u) * d)[..., None]      # where the two disagree, show one, never a ghost of both
    return A * (1 - w) + B * w
_c = {}; _use = []
def clip(n):
    if n not in _c: _c[n] = Clip(n)
    if n in _use: _use.remove(n)
    _use.append(n)
    while len(_use) > 2: q = _c[_use.pop(0)]; q.c.clear(); q.fl.clear()          # only the two moves in play keep their pictures in memory
    return _c[n]
def master():
    """his own open smile from the master picture, kept as light and dark compared with the skin around it"""
    if 'm' not in _c:
        q = 4; im = files.read(moves.MV + 'first-picture.jpeg'); M = np.float32([[2.1 / q, 0, 2.1 * (638.5 - 62)], [0, 2.1 / q, 2.1 * (291 + 20)]]); p = cv2.warpAffine(im, M, (124 * q, 70 * q), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_CUBIC).astype('f4')[..., ::-1]
        x = np.arange(124 * q) / q - 62; y = np.arange(70 * q) / q + 20; X, Y = np.meshgrid(x, y); hole = (np.abs(X / 53) ** 4 + np.abs((Y - 55) / 32) ** 4 < 1) & (((np.abs(X) - 53) / 32) ** 2 + (Y / 36) ** 2 > 1)
        base = fill(p, hole.astype('u1')); r = np.where(hole[..., None], p / np.maximum(base, 1), 1); skin = (p[..., 1] > p[..., 0] + 25) & (p[..., 1] > 78); d = hole & ~skin; d = cv2.morphologyEx(d.astype('u1'), cv2.MORPH_OPEN, np.ones((5, 5))) > 0
        cols = np.where(d.any(0))[0]; l, h = cols[0], cols[-1]; T = np.interp(np.arange(124 * q), cols, [y[d[:, c]][0] for c in cols]); B = np.interp(np.arange(124 * q), cols, [y[d[:, c]][-1] for c in cols]); T, B = (cv2.GaussianBlur(np.float32(v)[None], (0, 0), 3)[0] for v in (T, B)); dist = cv2.distanceTransform((~d).astype('u1'), cv2.DIST_L2, 5) / q; keep = np.clip(1 - (dist - 1.2) / 2.2, 0, 1)[..., None]; r = 1 + (r - 1) * keep; _c['m'] = (r.astype('f4'), T, B, q)
    return _c['m']
def mouth(op, wide):
    r, T, B, q = master(); h, w = r.shape[:2]; ws = 1 + (.10 * wide if wide > 0 else .42 * wide) * min(op * 3, 1); k = .10 + .90 * min(max(op, 0), 1); x = np.arange(w) / q - 62; xs = np.clip((x / ws + 62) * q, 0, w - 1); t = np.interp(xs, np.arange(w), T); d = np.maximum(np.interp(xs, np.arange(w), B) - t, .01)
    Y = (np.arange(h) / q + 20)[:, None]; S = np.where(Y < t, Y, np.where(Y < t + d * k, t + (Y - t) / k, Y + d * (1 - k))); return cv2.remap(r, np.broadcast_to(np.float32(xs), (h, w)).copy(), np.float32((S - 20) * q), 1, borderMode=cv2.BORDER_REPLICATE), q
def spring(t, keys, w, z, first):
    g = np.full(len(t), float(first))
    for a, v in sorted(keys): g[int(max(a, 0) * HZ):] = v
    p, v = float(first), 0.; o = np.empty(len(t))
    for i, q in enumerate(g.tolist()): v += (w * w * (q - p) - 2 * z * w * v) / HZ; p += v / HZ; o[i] = p
    return o
stage.Act = lambda *a, **k: None                                               # the drawn star's acting is not needed any more
def build(f):
    stage.GEST.update({n: {} for n in moves.every() if n not in stage.GEST}); _build0(f); f.sound = [s for s in f.sound if s[1] != 'hop']; L = f.logo; Q = []; cut = f.place[-1][0]; cut = cut if abs(cut - (L - .30)) < .01 else L - .10
    if 'star_moves' in f.L:                                                     # every move written out by hand
        for i, m in enumerate(f.L['star_moves']):
            a = -9. if i == 0 else f.cue(*m['when']); Q.append(dict(a=a, x=float(m['x']), flip=m.get('flip', False), place=m['place'], clip=m['clip'], keys=[(f.cue(*k[0]) if isinstance(k[0], list) else max(a, 0.) + k[0], k[1]) for k in m['play']]))
        cut = L - .10
    else: Q = moves.plan(f, cut)
    Q.append(dict(a=cut, x=447., flip=False, place='left', clip='monocle', keys=[(L - .10, 200), (L + 1.6, 238)], w=16)); f.seq = Q
    if 'star_moves' in f.L: f.place = [(max(q['a'], -1.), q['place']) for q in Q]
    N = int((f.dur + .6) * HZ); t = np.arange(N) / HZ; T = [q[0] for q in f.through]; X = np.full(N, Q[0]['x']); hop = np.zeros(N); sq = []; f.jump = []
    def leap(s0, air, h, x0, x1):
        u = (t - s0) / air; sq.extend([(s0 - .17, .085), (s0, -.03), (s0 + air, .085), (s0 + air + .09, 0)]); f.sound.extend([(s0, 'hop', x0), (s0 + air, 'click', x1)]); return u, np.where((u >= 0) & (u <= 1), 4 * h * u * (1 - u), hop)
    for p, q in zip(Q, Q[1:]):
        a, x0, x1 = q['a'], p['x'], q['x']
        if any(abs(a - v) < .05 for v in T) or (abs(a - L) < .5 and abs(x1 - x0) > 60): X[t >= a] = x1; f.jump.append(a); continue
        if abs(x1 - x0) < 60: X[t >= a] = x1; continue
        far = abs(x1 - x0); air = AIR + .16 * min(far / 1000, 1); s0 = a - air * .42; u, hop = leap(s0, air, 62 + far * .13, x0, x1); v = np.clip(u, 0, 1); v = v * v * (3 - 2 * v); X = np.where(u >= 0, x0 + (x1 - x0) * v, X)
    for a, k, m in f.acts:
        if m.get('jump') and a > .2: i = min(int(a * HZ), N - 1); _, hop = leap(a, .40, 58, X[i], X[i])
    o, wi = mouth_track(f.W, f.env, f.dur + .6); o, wi = o[:N], wi[:N]; joy = np.zeros(N); joy[int((L + .1) * HZ):int((L + 1.) * HZ)] = .8; ch = lambda g: [(i / HZ, g[i]) for i in np.r_[0, np.nonzero(np.diff(g))[0] + 1]]
    f.sd = dict(x=X, hop=hop, sq=spring(t, sq, 22, .6, 0), mouth=spring(t, ch(np.maximum(o, joy)), 55, 1, 0), wide=spring(t, ch(wi * (o > .03)), 28, 1, 0))
def reach(f, t):
    """the box he fills on screen at this moment, or None"""
    q = f.seq[now(f, t)]
    if q['place'] == 'off': return None
    b = moves.facts(q['clip'])['box'][int(min(max(frame(q, t), 0), clip(q['clip']).n - 1))]; y, s = base(q['place']); x = at(f, t)['x']; l, r = (b[0] - MID) * s, (b[2] - MID) * s; l, r = (-r, -l) if q['flip'] else (l, r); return x + l, y + (b[1] - FOOT) * s, x + r, y
F.reach = reach
F._build = build
def now(f, t): return bisect.bisect_right([q['a'] for q in f.seq], t) - 1
def frame(q, t):
    """which film frame plays now; after the last one he sways gently back and forth instead of freezing"""
    T, K = zip(*q['keys'])
    if t <= T[-1]: c = clip(q['clip']).pace; n = np.arange(len(c)); return float(np.interp(np.interp(t, T, np.interp(K, n, c)), c, n))      # blinks stay quick even when a move is slowed down
    w = q.get('w', 16); u = (t - T[-1]) * (9 if w > 8 else 6); u = u % (2 * w); return K[-1] - (u if u < w else 2 * w - u)
def at(f, t): i = min(max(int(t * HZ), 0), len(f.sd['x']) - 1); return {k: float(v[i]) for k, v in f.sd.items()}
def base(w): return (YC, SCC) if w in ('centre', 'center') else (Y0, SC)
def dive(f, who, t, pl):
    if who != 'star': return _dive0(f, who, t, pl)
    q = f.seq[now(f, t)]; y, s = base(q['place']); return np.array([q['x'], y + (425 - FOOT) * s]), min(1100 / (62 * s), 16.)
F._dive = dive
def mirror(g, e, m): return np.ascontiguousarray(np.roll(g[:, ::-1], 1, 1)), np.array([2 * MID - e[2], e[3], 2 * MID - e[0], e[1]]), np.array([-m[0], *m[1:]])
def figure(q, t):
    g, e, m = clip(q['clip']).at(frame(q, t)); return g, e, m
def presenter(f, c, t, P, z):
    i = now(f, t); q = f.seq[i]
    if q['place'] == 'off': return
    y, s = base(q['place']); d = at(f, t); X, Y = P((d['x'], y)); s *= z
    if X + 430 * s < 0 or X - 430 * s > 1920 or Y - 660 * s > 1080: return
    g, e, m = figure(q, t); fl = q['flip']; v = t - q['a']
    if i and v < .20 and q['a'] not in f.jump:                             # two moves that meet in the same pose melt together
        u = v / .20; u = u * u * (3 - 2 * u); g0, e0, m0 = figure(f.seq[i - 1], t); g0, e0, m0 = (g0, e0, m0) if f.seq[i - 1]['flip'] == fl else mirror(g0, e0, m0); g = between(g0, g, flow(g0, g), u); e = e0 * (1 - u) + e * u; m = m0 * (1 - u) + m * u
    k = -1 if fl else 1; sy = 1 - d['sq']; sx = 1 + d['sq'] * .6; A = np.float32([[k * s * sx, 0, X - k * s * sx * MID], [0, s * sy, Y - s * sy * FOOT - d['hop'] * z]]); h, w = c.shape[:2]
    G = cv2.warpAffine(g, A, (w, h), flags=cv2.INTER_CUBIC if s > .9 else cv2.INTER_AREA); G = G.clip(0, 255); G[..., 3] = G[..., 3].clip(0, 1)
    if s > 1: b = cv2.GaussianBlur(G, (0, 0), 1.3); G[..., :3] = np.clip(G[..., :3] + .35 * (G[..., :3] - b[..., :3]) * (b[..., 3:] > .995), 0, 255)      # crisper inside, never along his outline
    r, n = mouth(d['mouth'], min(max(d['wide'], -1), 1)); H = lambda a: np.vstack([a, [0, 0, 1]]); B = (H(A) @ H(frame_of(e, None)) @ np.array([[1 / n, 0, -62 + m[0]], [0, 1 / n, 20], [0, 0, 1.]]))[:2]
    R = cv2.warpAffine(r, np.float32(B), (w, h), flags=cv2.INTER_AREA, borderValue=(1, 1, 1)); G[..., :3] = np.minimum(G[..., :3] * R, 255 * G[..., 3:])
    foot = np.where((g[640:FOOT, :, 3] > .5).any(0))[0]; fx = X + k * s * ((foot[0] + foot[-1]) / 2 - MID) if len(foot) else X; fw = ((foot[-1] - foot[0]) / 2 + 28) * s if len(foot) else 150 * s; lift_ = 1 / (1 + d['hop'] / 70)
    y0, y1 = max(int(Y - 45 * s), 0), min(int(Y + 45 * s), h)
    if y1 > y0: yy, xx = np.mgrid[y0:y1, 0:w].astype('f4'); c[y0:y1] *= 1 - (.30 * lift_ * np.exp(-1.6 * ((xx - fx) / fw) ** 2 - ((yy - Y) / (11 * s)) ** 2))[..., None] * np.float32([.8, .86, .9])
    c *= 1 - G[..., 3:]; c += G[..., :3]
F.presenter = presenter
