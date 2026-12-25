"""Reads lesson.json and draws any moment of the film. Screen is 1920 x 1080; every action is tied to a spoken word."""
import json, os, re, sys, math, bisect, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import star as S, clay, voice, models, files
from act import Act
HERE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1920, 1080, 60
INK, KEY = (14, 54, 40), (206, 70, 10); GREEN = np.array([24, 92, 65], 'f4')
WORLDS = dict(calm=(203, 223, 214), hot=(238, 194, 128), cold=(178, 209, 229), sunny=(244, 226, 170), violet=(214, 206, 232), pink=(240, 212, 212), sand=(234, 222, 202))
SPOT = dict(left=(447, 985, 1.72), right=(1473, 985, 1.72), centre=(960, 850, 1.95), off=(-900, 985, 1.72)); SPOT['center'] = SPOT['centre']
def cl(x, a=0., b=1.): return min(max(x, a), b)
def smooth(u): u = cl(u); return u * u * u * (u * (6 * u - 15) + 10)
EASE = dict(smooth=smooth, out=lambda u: (1 - math.exp(-5.5 * cl(u))) / (1 - math.exp(-5.5)), fall=lambda u: cl(u) ** 1.7, linear=cl, pop=lambda u: 0. if u <= 0 else 1. if u >= 1 else 1 - math.exp(-6.2 * u) * math.cos(11 * u) * (1 - u ** 4))
def norm(w): return re.sub(r"[^a-z0-9%°]+", '', w.lower().replace('’', "'").replace("'", ''))
# ------------------------------------------------------------------ lettering
def _fonts():
    if sys.platform == 'darwin': return [('/System/Library/Fonts/Avenir Next.ttc', 'Demi Bold'), ('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', None), ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', None)]
    w = os.environ.get('WINDIR', 'C:/Windows') + '/Fonts/'; c = [w + 'seguisb.ttf', w + 'segoeuib.ttf', w + 'arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']; f = [w + 'seguisym.ttf', w + 'arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
    return [(next(p for p in c if os.path.exists(p)), None), (next(p for p in f if os.path.exists(p)), None), (next(p for p in c[2:] + c[:2] if os.path.exists(p)), None)]
_f, _g, _have = {}, {}, {}
def font(sz, alt=0):
    if (sz, alt) not in _f:
        p, name = _fonts()[alt]; f = ImageFont.truetype(p, sz)
        for i in range(12 if name else 0):
            f = ImageFont.truetype(p, sz, index=i)
            if f.getname()[1] == name: break
        _f[sz, alt] = f
    return _f[sz, alt]
def _alt(ch):
    if ch in 'πθλΔΣ√∞≈≤≥≠±∫∠∝': return 2                                # Greek and maths signs in a clear classic drawing
    if ch not in _have:
        f = font(40); a = f.getmask(ch); b = f.getmask('\uffff'); _have[ch] = int(ch not in ' \u00a0' and (a.size == b.size and bytes(a) == bytes(b)))
    return _have[ch]
def _runs(tx):
    o = []
    for ch in tx:
        k = _alt(ch)
        if o and o[-1][1] == k: o[-1][0] += ch
        else: o.append([ch, k])
    return o
def width(tx, sz): return sum(font(sz, k).getlength(s) for s, k in _runs(tx))
def glyphs(tx, sz, blur=0):
    k = (tx, sz, blur)
    if k not in _g:
        im = Image.new('L', (int(width(tx, sz)) + 60, int(sz * 1.6) + 60), 0); x = 30; d = ImageDraw.Draw(im); base = font(sz).getmetrics()[0]
        for s, a in _runs(tx): f = font(sz, a); d.text((x, 30 + base - f.getmetrics()[0]), s, font=f, fill=255); x += f.getlength(s)
        _g[k] = np.asarray(im.filter(ImageFilter.GaussianBlur(blur)) if blur else im, 'f4') / 255
    return _g[k]
def blit(c, g, x, y, col, a=1.):
    x, y = x - 30, y - 30; fx, fy = math.floor(x), math.floor(y); m = cv2.warpAffine(g, np.float32([[1, 0, x - fx], [0, 1, y - fy]]), (g.shape[1] + 1, g.shape[0] + 1)); x0, y0, x1, y1 = max(fx, 0), max(fy, 0), min(fx + m.shape[1], c.shape[1]), min(fy + m.shape[0], c.shape[0])
    if x1 > x0 and y1 > y0 and a > .004: m = m[y0 - fy:y1 - fy, x0 - fx:x1 - fx, None] * a; c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - m) + np.array(col, 'f4') * m
def markup(tx):
    """'Only *one shape* fits' -> [(word, is_key)]"""
    o, key = [], False
    for w in tx.split():
        a = w.startswith('*'); key = key or a; o.append((w.strip('*') if '*' in w else w, key)); key = key and not re.search(r'\*[.,?!:;]?$', w[1:] if a else w)
        if '*' in w: o[-1] = (w.replace('*', ''), o[-1][1])
    return o
def words(c, tx, x, y, sz, a=1., align='centre', col=INK, strike=0., key=KEY):
    p = markup(tx); sp = width(' ', sz); tot = sum(width(w, sz) for w, _ in p) + sp * (len(p) - 1); X = x - tot / 2 if align == 'centre' else x - tot if align == 'right' else x
    if strike > .01: x0 = X - 8
    for w, k in p: blit(c, glyphs(w, sz), X, y - sz * .68, key if k else col, a); X += width(w, sz) + sp
    if strike > .01: stroke(c, [(x0, y + sz * .06), (x0 + (tot + 16) * strike, y + sz * .06)], max(sz // 10, 4), KEY, a)
def stroke(c, P, w, col, a=1.):
    P = np.asarray(P, float); r = w + 4; x0, y0 = np.floor(P.min(0) - r).astype(int); x1, y1 = np.ceil(P.max(0) + r).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, c.shape[1]), min(y1, c.shape[0])
    if x1 <= x0 or y1 <= y0 or a < .01: return
    m = np.zeros((y1 - y0, x1 - x0), 'u1'); cv2.polylines(m, [np.round((P - [x0, y0]) * 16).astype(np.int32)], False, 255, max(int(round(w)), 1), cv2.LINE_AA, 4); m = m[..., None] / 255. * a; c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - m) + np.asarray(col, 'f4') * m
def fillp(c, P, col, a=1.):
    P = np.asarray(P, float); x0, y0 = np.maximum(np.floor(P.min(0) - 2).astype(int), 0); x1, y1 = np.ceil(P.max(0) + 2).astype(int); x1, y1 = min(x1, c.shape[1]), min(y1, c.shape[0])
    if x1 <= x0 or y1 <= y0: return
    m = np.zeros((y1 - y0, x1 - x0), 'u1'); cv2.fillPoly(m, [np.round((P - [x0, y0]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m[..., None] / 255. * a; c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - m) + np.asarray(col, 'f4') * m
def part(P, u):
    """the first u of a path"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; e = cl(u) * d[-1]; n = int(np.searchsorted(d, e)); return np.vstack([P[:max(n, 1)], [np.interp(e, d, P[:, 0]), np.interp(e, d, P[:, 1])]])
# ------------------------------------------------------------------ the star's acting
A = lambda a, r=.92, h='rest', rot=None: dict(a=a, r=r, hand=h, rot=rot); O = A(103, .84, 'open'); N = A(35)
GEST = dict(rest=dict(), open=dict(L=O, R=O), point=dict(R=A(104, .93, 'point')), point_up=dict(R=A(120, .93, 'point')), point_down=dict(R=A(84, .93, 'point')), finger=dict(R=A(140, .75, 'point', -1.5)), thumbs=dict(R=A(108, .84, 'up', 0)), show=dict(R=A(106, .92, 'open')),
            cheer=dict(L=A(128, .82, 'open'), R=A(128, .82, 'open')), shock=dict(L=A(120, .66, 'open'), R=A(120, .66, 'open')), wave=dict(R=A(134, .84, 'open')), wide=dict(L=A(92, .95, 'open'), R=A(92, .95, 'open')))
MOOD = dict(happy=dict(brow=.4), excited=dict(brow=1.1), serious=dict(brow=.1, smile=.4), curious=dict(brow=.8, tilt=.05), worried=dict(worry=1, smile=-.7), sad=dict(worry=.9, smile=-1), surprised=dict(brow=1.3, worry=.4, smile=.2), proud=dict(brow=.25, tilt=.04))
def pose(g, m, look, flip, i):
    p = {k: (dict(v) if isinstance(v, dict) else v) for k, v in GEST[g].items()}; p.update(MOOD[m]); p.setdefault('tilt', .028 * (-1) ** i); p['look'] = dict(viewer=(0, 0), content=(.9, 0), up=(.6, -.6), down=(.6, .5)).get(look, look if isinstance(look, (list, tuple)) else (0, 0))
    if flip:
        l, r = p.get('L'), p.get('R'); p.pop('L', 0); p.pop('R', 0)
        if r: p['L'] = {**r, 'rot': (None if r['rot'] is None else (math.pi - r['rot']) if r['hand'] == 'point' else -r['rot'])}
        if l: p['R'] = l
        p['look'] = (-p['look'][0], p['look'][1]); p['tilt'] = -p['tilt']
    p['look'] = tuple(p['look']); return p
# ------------------------------------------------------------------ things on the stage
NUM = dict(size=220., rot=0., alpha=1., bend=0., amount=1., value=0., speed=1., gather=0., jitter=0., zoom=1., strike=0., aspect=1., mark=0., curve=0., w=900., h=560., arc=0., count=12., squash=0.)
MDEF = dict(water=.7, net=0., fill=.5, release=.5, bent=.5, inflated=.5, volume=.5, run=1., grow=1., flame=1., clear=.4, bubbles=0)
MNUM = 'water net unzip release fill bubbles fold slide shift grow run volume contracted bent inflated hot clear flame'.split()
class Thing:
    def __init__(s, id, spec, t0): s.id, s.t0, s.t1, s.spec, s.keys = id, t0, 1e9, dict(spec), []; s.kind = spec.get('kind', 'clay'); s.exit = 'pop'; s.enter = spec.get('enter', 'pop'); s.hits = []
    def at(s, t):
        p = {**NUM, **s.spec}; p = p | ({k: v for k, v in s.spec.get('params', {}).items() if k in MNUM} if s.kind == 'model' else {}); p['at'] = np.array(p.get('at', (1290, 580)), float); p['_rgb'] = clay.rgb(p.get('color', 'orange')) if s.kind in ('clay', 'particles') else None; p['_m'] = None
        for t0, d, e, ch in s.keys:
            if t < t0: break
            u = EASE[e]((t - t0) / d) if d > 0 else 1.
            for k, v in ch.items():
                if k == 'at': a = p['at']; p['at'] = a + (np.array(v, float) - a) * u; p['at'][1] -= ch.get('arc', 0) * math.sin(math.pi * cl((t - t0) / d)) if d > 0 else 0
                elif k == 'color' and s.kind in ('clay', 'particles'): p['_rgb'] = p['_rgb'] + (clay.rgb(v) - p['_rgb']) * cl(u)
                elif k == 'shape': p['_m'] = (p['shape'], v, cl(u)) if u < 1 else None; p['shape'] = p['shape'] if u < 1 else v
                elif k in MNUM: p[k] = float(p.get(k, p.get('params', {}).get(k, MDEF.get(k, 0)))); p[k] += (float(v) - p[k]) * u
                elif k in NUM and k != 'arc': p[k] = p[k] + (float(v) - p[k]) * u
                elif k not in ('arc',): p[k] = v
        return p
class Film:
    def __init__(f, path):
        f.dir = os.path.dirname(os.path.abspath(path)); f.L = json.load(open(path, encoding='utf-8')); f.warn = []; f.err = []; f._schedule(); f._build()
    # -- when each line is spoken
    def _schedule(f):
        L = f.L['lines']; f.says = [re.sub(r'\[[^\]]*\]', '', l['say']).split() for l in L]; vp = os.path.join(f.dir, f.L.get('voice', 'voice.mp3')); wp = os.path.join(f.dir, f.L.get('words', 'words.txt'))
        f.has_voice = os.path.exists(vp) and os.path.exists(wp); f.voice_path = vp; f.cut = []
        if f.has_voice:
            V = [(a, float(b), float(c)) for a, b, c in (x.rsplit(None, 2) for x in open(wp, encoding='utf-8').read().splitlines() if x.strip()) if not re.match(r'^\[.*\]$', a)]; n = sum(map(len, f.says))
            if len(V) != n:
                i = next((i for i, (a, b) in enumerate(zip([v[0] for v in V], sum(f.says, []))) if norm(a) != norm(b)), min(len(V), n)); f.err.append(f'words.txt has {len(V)} words but the script has {n}. They first differ at word {i + 1}: ' + repr([v[0] for v in V][i:i + 3]) + ' against ' + repr(sum(f.says, [])[i:i + 3])); V = None
        else: V = None
        if V is None:
            f.has_voice = f.has_voice and False; V = []; t = .1
            for s in f.says:
                for w in s: d = .07 + .043 * len(norm(w)); V.append((w, t, t + d)); t += d + .07 + (.22 if w[-1:] in ',:;' else .3 if w[-1:] in '.?!' else 0)
                t += .3
        x = voice.load(vp) if f.has_voice else None; i = 0; seg = []
        for s in f.says: seg.append(V[i:i + len(s)]); i += len(s)
        cuts = [0.]
        for a, b in zip(seg, seg[1:]): cuts.append(voice.quiet(x, a[-1][2], b[0][1]) if x is not None else (a[-1][2] + b[0][1]) / 2)
        cuts.append(min(seg[-1][-1][2] + .35, len(x) / voice.SR if x is not None else 1e9)); t = float(f.L.get('lead_in', 1.0)); f.lines = []; f.W = []
        for k, (l, s) in enumerate(zip(L, seg)):
            t += float(l.get('wait', 0)); o = t - cuts[k]; w = [(a, b + o, c + o) for a, b, c in s]; f.lines.append(dict(start=w[0][1], end=w[-1][2], words=w, cut=(cuts[k], cuts[k + 1]), at=t)); f.W += w; t += cuts[k + 1] - cuts[k] + float(l.get('pause', .35))
        f.talk_end = f.lines[-1]['end']; f.logo = f.talk_end + float(f.L.get('hold', 1.3)) + .35; f.dur = round(f.logo + 3.45, 2)
        f.env = voice.track(x, f.lines, f.dur) if x is not None else np.ones(int(f.dur * 100) + 200) * .7
    def cue(f, k, v):
        l = f.lines[k]
        if isinstance(v, (int, float)): return l['start'] + float(v)
        m = re.match(r"^(.*?)(#\d+)?([+-]\d*\.?\d+)?$", v.strip()); w, n, d = m.group(1), int((m.group(2) or '#1')[1:]), float(m.group(3) or 0)
        if w in ('start', 'end'): return l[w] + d
        q = [x for x in l['words'] if norm(x[0]) == norm(w)]
        if len(q) > 1 and '#' not in v: f.warn.append(f'Line {k + 1}: the word "{w}" is spoken {len(q)} times (capitals do not matter), so "{v}" means the first. Write "{w}#2" for the second')
        if len(q) < n: f.err.append(f'Line {k + 1}: the cue "{v}" is not spoken in "{L_(f, k)}"'); return l['start']
        return q[n - 1][1] + d
    # -- turn actions into things, gestures, titles, camera and world changes
    def _build(f):
        f.things, f.titles, f.sound, f.cam, f.through = [], [], [], [], []; f.world = [(-1, 0, WORLDS['calm'])]; f.wname = [(-1, 'calm')]; f.place = [(-1., f.L.get('star_starts', 'centre'))]; g = []; live = {}; acts = []
        for k, l in enumerate(f.L['lines']):
            for a in l.get('do', []): acts.append((f.cue(k, a.get('at_word', a.get('when', 0))), k, a))
        acts.sort(key=lambda a: a[0]); f.acts = acts; jumps = []
        for t, k, a in acts:
            if 'title' in a: f._title(t, k, a)
            if 'world' in a: f.world.append((t, .9, WORLDS[a['world']])); f.wname.append((t, a['world']))
            if 'camera' in a: f.cam.append((t, a.get('take', .7), a['camera']))
            if 'show' in a:
                i = a['show']; sp = {q: v for q, v in a.items() if q not in ('show', 'when', 'at_word')}
                if i in live: f.warn.append(f'Line {k + 1}: "{i}" is shown twice without being hidden'); live[i].t1 = t
                if sp.get('kind', 'clay') == 'clay' and isinstance(sp.get('shape'), str) and sp['shape'] not in clay.SHAPES: f.err.append(f'Line {k + 1}: unknown shape "{sp["shape"]}". Use one of {", ".join(clay.names())} or a list of points'); continue
                if sp.get('kind') == 'model' and sp.get('model') not in models.M: f.err.append(f'Line {k + 1}: there is no drawing called "{sp.get("model")}". See drawings.md'); continue
                if sp.get('kind') == 'model': sp = {'size': 620, **sp}
                live[i] = o = Thing(i, sp, t); f.things.append(o); e = o.enter
                if e == 'fall': o.keys.append((t, a.get('take', .42), 'fall', {'at': list(sp['at'])})); o.spec['at'] = [sp['at'][0] + a.get('from_side', -60), -260]; o.hits.append(t + a.get('take', .42)); f.sound.append((t + a.get('take', .42), 'thunk', sp['at'][0]))
                elif e == 'pop': f.sound.append((t, 'pop', sp.get('at', (1290, 0))[0]))
                elif e == 'draw': o.spec['amount'] = 0.; o.keys.append((t, a.get('take', .8), 'smooth', {'amount': 1.})); f.sound.append((t, 'draw', 1290))
            if a.get('kind') == 'label' and isinstance(a.get('to'), str) and '.' in a['to']:
                i, n = a['to'].split('.', 1); o = live.get(i)
                if o is None or o.kind != 'model': f.err.append(f'Line {k + 1}: the label points at "{a["to"]}" but "{i}" is not a drawing on screen')
                elif n not in models.anchors(f.parts(o.at(t))): f.err.append(f'Line {k + 1}: "{i}" has no part "{n}". It has: {", ".join(models.anchors(f.parts(o.at(t))))}')
            if 'move' in a:
                for i in ([a['move']] if isinstance(a['move'], str) else a['move']):
                    if i not in live: f.err.append(f'Line {k + 1}: "{i}" is moved but is not on screen'); continue
                    o = live[i]; ch = {q: v for q, v in a.items() if q not in ('move', 'when', 'at_word', 'take', 'ease', 'sound')}
                    if 'by' in ch: d = ch.pop('by'); ch['at'] = [float(v) for v in o.at(t + 20)['at'] + d]
                    if isinstance(ch.get('shape'), str) and ch['shape'] not in clay.SHAPES: f.err.append(f'Line {k + 1}: unknown shape "{ch["shape"]}"'); continue
                    if isinstance(ch.get('shape'), str) is False and 'shape' in ch: ch['shape'] = tuple(map(tuple, ch['shape']))
                    e = a.get('ease', 'pop' if set(ch) <= {'size', 'rot', 'squash'} else 'smooth'); d = a.get('take', .55); o.keys.append((t, d, e, ch)); x = o.at(t + d)['at'][0]
                    if e == 'fall': o.hits.append(t + d); f.sound.append((t + d, 'thunk', x))
                    elif 'bend' in ch: f.sound.append((t, 'bend', x))
                    elif 'mark' in ch: f.sound.append((t, 'ding', x))
                    elif 'amount' in ch and o.kind == 'graph': f.sound.append((t, 'climb', x, d))
                    elif 'strike' in ch: f.sound.append((t, 'strike', x))
                    elif 'at' in ch and 'sound' not in a and d < 1.2: f.sound.append((t, 'whoosh', x))
            if 'sound' in a: f.sound.append((t, a['sound'], 960))
            for i in ([a['hide']] if isinstance(a.get('hide'), str) else a.get('hide', [])):
                for j in (list(live) if i == 'all' else [i]):
                    if j not in live: f.err.append(f'Line {k + 1}: "{j}" is hidden but is not on screen'); continue
                    live[j].t1 = t; live[j].exit = a.get('exit', 'pop'); live.pop(j)
            if 'through' in a:                                          # dive into a colour and come out somewhere else
                p = a.get('place', f.place[-1][1]); f.through.append((t, a['through'], a.get('into'), p)); f.place.append((t, p)); f.sound.append((t - .34, 'dive', 960))
                for j in [j for j in live if j not in a.get('keep', []) and live[j].t0 < t - .001]: live[j].t1 = t; live[j].exit = 'cut'; live.pop(j)
                if 'world' in a: f.world[-1] = (t - .02, .001, WORLDS[a['world']])
                f.titles = [(b if b['t1'] < t - .3 or b['t0'] > t else {**b, 't1': t - .42}) for b in f.titles]
            if a.get('place') and 'through' not in a:                            # he hops to the other side
                if a['place'] in SPOT: f.place.append((t, a['place']))
                else: f.err.append(f'Line {k + 1}: there is no place "{a["place"]}". Use left, right, centre or off')
            if 'star' in a or 'mood' in a or 'look' in a: g.append((t, a.get('star'), a.get('mood'), a.get('look'), k))
            if a.get('jump'): jumps.append((t + .2, 34)); f.sound.append((t + .2, 'hop', 400))
        for o in f.things:
            if o.t1 > 1e8: o.t1 = f.logo - .30
        for b in f.titles: b['t1'] = min(b['t1'], f.logo - .35)
        if f.place[-1][1] != 'left': f.through.append((f.logo - .30, 'star', None, 'left')); f.place.append((f.logo - .30, 'left')); f.sound.append((f.logo - .64, 'dive', 960)); [setattr(o, 't1', f.logo - .30) or setattr(o, 'exit', 'cut') for o in f.things if o.t1 >= f.logo - .31]
        f.world.append((f.logo - .5, .5, WORLDS['calm'])); f.wname.append((f.logo - .5, 'calm'))
        K, G, m, gs, lk = [(0., pose('rest', 'happy', 'viewer', False, 0))], 'rest', 'happy', None, 'viewer'
        for i, (t, a, b, c, k) in enumerate(sorted(g, key=lambda q: q[0])):
            if a and a not in GEST: f.err.append(f'Line {k + 1}: the star has no gesture "{a}". Use one of {", ".join(GEST)}'); continue
            if b and b not in MOOD: f.err.append(f'Line {k + 1}: the star has no mood "{b}". Use one of {", ".join(MOOD)}'); continue
            G = a or G; m = b or m; lk = c or ('content' if a and a.startswith(('point', 'show')) else 'viewer'); fl = f._place(t + .05) == 'right'; K.append((max(t - .06, .01), pose(G, m, lk, fl, i)))
            if a == 'wave': K += [(t + .22 * (q + 1), (lambda p: p)({**pose(G, m, lk, fl, i), ('L' if fl else 'R'): A(148 if q % 2 == 0 else 128, .84, 'open')})) for q in range(4)]
            if lk == 'content' and (i + 1 >= len(g) or sorted(g, key=lambda q: q[0])[i + 1][0] - t > 1.3): K.append((t + .95, pose(G, m, 'viewer', fl, i)))      # a glance, then back to the viewer
        for T, *_ in f.through:                                          # a fresh start after every change of place
            if not any(T - .1 <= q[0] <= T + .45 for q in g) and T < f.logo - .35: K.append((T, pose('rest', 'happy', 'viewer', f._place(T + .05) == 'right', 0)))
        K += [(f.logo - .10, pose('show', 'excited', 'content', False, 1)), (f.logo + 1.2, pose('thumbs', 'proud', 'viewer', False, 0))]; jumps.append((f.logo + .87, 30)); K.sort(key=lambda q: q[0])
        K = [q for i, q in enumerate(K) if i == 0 or q[0] - K[i - 1][0] > .02]; keys = {norm(w) for b in f.titles for w, y in markup(b['text']) if y}
        acc = [a for w, a, b in f.W if norm(w) in keys] or [l['start'] for l in f.lines]; bl = [l['end'] + .05 for l in f.lines]; bl += [a + 2.6 for a, b in zip(bl, bl[1:] + [f.dur]) if b - a > 4.4]; f.act = Act(K, f.dur + .5, f.W, f.env, accents=acc, blinks=sorted(bl), jumps=jumps); f._bg = {}
    def _title(f, t, k, a):
        for b in f.titles: b['t1'] = min(b['t1'], t - .22)
        p = markup(a['title']); l = f.lines[k]['words']; T = []; j = 0; last = t
        for w, _ in p:                                                  # each word appears as it is spoken; unspoken ones follow closely
            q = next((i for i in range(j, len(l)) if norm(l[i][0]) == norm(w) and l[i][1] >= t - .15), None)
            if q is not None and l[q][1] - last < 2.5: last = max(l[q][1], t); j = q + 1
            else: last = last + (.10 if T else 0)
            T.append(last)
        early = [w for w, _ in p if next((x for x in l if norm(x[0]) == norm(w) and x[1] < t - 1.), None) and not next((x for x in l if norm(x[0]) == norm(w) and x[1] >= t - .15), None)]
        if early: f.warn.append(f'Line {k + 1}: the title "{a["title"]}" starts after "{early[0]}" is already spoken. Start it on or before its first word')
        un = a.get('until'); f.titles.append(dict(text=a['title'], t0=t, t1=f.cue(k, un) if un is not None else 1e9 if a.get('stay') else f.lines[k]['end'] + .30, T=T, size=a.get('size', 66)))
    def _place(f, t): return f.place[bisect.bisect_right([p[0] for p in f.place], t) - 1][1]
    # -- camera: zoom and the point it looks at
    def _focus(f, tgt, t, z=None):
        if tgt == 'wide': return np.array([960., 540.]), 1.
        if isinstance(tgt, dict): on = tgt.get('on', [960, 540]); z = tgt.get('zoom', 1.5)
        else: on, z = tgt, z or 1.5
        if isinstance(on, str): o = next((o for o in reversed(f.things) if o.id == on and o.t0 <= t + 1), None); on = o.at(t)['at'] if o else (960, 540)
        h = np.array([960 / z, 540 / z]); return np.clip(np.array(on, float), h, np.array([W, H]) - h), float(z)
    def camera(f, t):
        c, z = np.array([960., 540.]), 1.
        T0 = max([a for a, *_ in f.through if a <= t], default=-1)
        for a, d, tgt in f.cam:
            if a <= t and a >= T0 - .01: u = smooth((t - a) / d); c1, z1 = f._focus(tgt, a + d); z2 = math.exp(math.log(z) + (math.log(z1) - math.log(z)) * u); q = (1 / z - 1 / z2) / (1 / z - 1 / z1) if abs(z - z1) > .01 else u; c, z = c + (c1 - c) * q, z2
        for a, who, into, pl in f.through:
            if a - .34 <= t < a: fc, fz = f._dive(who, a - .01, f._place(a - .01)); u = 1 - (1 - math.exp(-5 * (a - t) / .34)) / (1 - math.exp(-5)); c, z = c + (fc - c) * u ** .5, math.exp(math.log(z) + (math.log(fz) - math.log(z)) * u)
            elif a <= t < a + .56: fc, fz = f._dive(into or 'star', a + .3, pl); u = 1 - EASE['out']((t - a) / .56); c, z = c + (fc - c) * u ** .5, math.exp(math.log(z) + (math.log(fz) - math.log(z)) * u)
        return c, z
    def _dive(f, who, t, pl):
        if who == 'star': x, y, s = SPOT[pl]; return np.array([x, y - 164 * s], float), 18 / s
        o = next((o for o in reversed(f.things) if o.id == who and o.t0 <= t + .01), None); p = o.at(t) if o else dict(at=np.array([960., 540.]), size=300.); return np.array(p['at'], float), 2700 / max(p['size'], 60)
    def _tint(f, who, t):
        if who in ('star', None): return GREEN
        o = next((o for o in reversed(f.things) if o.id == who and o.t0 <= t + .01), None); return o.at(t)['_rgb'] * .86 if o is not None and o.at(t)['_rgb'] is not None else GREEN
    # -- drawing
    def bg(f, t):
        c = np.array(WORLDS['calm'], 'f4')
        for a, d, q in f.world: c = c + (np.array(q, 'f4') - c) * smooth((t - a) / max(d, .001))
        k = tuple(np.round(c * 4).astype(int))
        if k not in f._bg:
            if len(f._bg) > 6: f._bg.clear()
            y, x = np.mgrid[0:H, 0:W].astype('f4'); r = np.hypot(x - 820, (y - 380) * 1.15) / 900; f._bg[k] = c * (1.028 - .05 * np.clip(r, 0, 1.25) ** 1.5)[..., None]
        return f._bg[k].copy()
    def appear(f, o, t):
        """how big and how solid something is while it arrives or leaves"""
        s = a = 1.
        if o.enter == 'pop': s = EASE['pop']((t - o.t0) / .5)
        elif o.enter == 'fade': a = smooth((t - o.t0) / .3)
        if t > o.t1:
            u = (t - o.t1) / .24
            if o.exit == 'cut': return 0, 0
            if o.exit == 'fade' or o.kind in ('text', 'label', 'arrow', 'graph', 'frac', 'path', 'meter'): a *= 1 - smooth(u)
            else: s *= max(1 - cl(u) ** 2 * 1.0, 0)
        return s, a
    def parts(f, p):
        a = {q: v for q, v in p.items() if q not in NUM and q not in ('at', 'kind', 'model', 'id', '_rgb', '_m', 'enter', 'only', 'without', 'focus', 'params', 'layer')}; a.update({q: round(float(v), 3) if isinstance(v, (int, float)) and not isinstance(v, bool) else v for q, v in p.get('params', {}).items()}); a.update({q: round(p[q], 3) for q in p if q in MNUM and q in p}); k = p['model'] + json.dumps(a, sort_keys=True, default=str, ensure_ascii=False)
        if k not in _parts:
            if len(_parts) > 400: _parts.clear()
            _parts[k] = models.build(p['model'], a)
        return _parts[k]
    def spot(f, t):
        p = f._place(t); return SPOT[p]
    def draw(f, t, final=True):
        c, z = f.camera(t); P = lambda p: (np.asarray(p, float) - c) * z + [960, 540]; a = f.bg(t); live = [o for o in f.things if o.t0 <= t < o.t1 + .25]; order = sorted(live, key=lambda o: o.spec.get('layer', dict(clay=2, particles=1, graph=1, arrow=4, path=3, orbit=1, model=2, text=5, label=6, frac=5, meter=6).get(o.kind, 3)))
        for o in [o for o in order if o.spec.get('layer', 2) < 5 and o.kind not in ('text', 'label', 'frac', 'meter')]: f.thing(a, o, t, P, z)
        f.presenter(a, t, P, z)
        for o in [o for o in order if not (o.spec.get('layer', 2) < 5 and o.kind not in ('text', 'label', 'frac', 'meter'))]: f.thing(a, o, t, P, z)
        for T, who, into, pl in f.through:
            u = 1 - abs(t - T) / .075
            if u > 0: a = a * (1 - u * .92) + f._tint(who if t < T else into, T - .01 if t < T else T + .3) * u * .92
        for b in f.titles: f.title(a, b, t)
        if final: f.brand(a, t)
        return a
    def title(f, c, b, t):
        if not b['t0'] - .1 < t < b['t1'] + .25: return
        o = 1 - smooth((t - b['t1']) / .22); sz = b['size']; pl = f._place(max(t, b['t0'])); p = markup(b['text']); sp = width(' ', sz); tot = sum(width(w, sz) for w, _ in p) + sp * (len(p) - 1); x, y = (960 - tot / 2, 1000) if pl in ('centre', 'center') else (92, 148) if pl != 'right' else (92, 148)
        for (w, k), a in zip(p, b['T']):
            u = EASE['out']((t - a + .08) / .32)
            if t >= a - .08: blit(c, glyphs(w, sz, 0 if u > .8 else 3 if u > .45 else 7), x, y - sz * .68 + 26 * (1 - u) - 10 * (1 - o), KEY if k else INK, u * o)
            x += width(w, sz) + sp
    def presenter(f, c, t, P, z):
        a = f.act; h = .25 / FPS
        if f._place(t) == 'off': return
        x, y, s = f.spot(t); (X, Y) = P((x, y)); s1 = s * z
        out = max(-(X + 118 * s1), X - 118 * s1 - W); keep = 1 - cl((out + 170) / 80)      # in a close-up he fades before only a hand is left at the edge
        if keep <= .01 or Y - 380 * s1 > H: return
        behind = c.copy() if keep < .99 else None
        def cam(u): cc, zz = f.camera(u); q = (np.array([x, y]) - cc) * zz + [960, 540]; return q[0], q[1], s * zz
        p0, p1 = cam(t - h), cam(t + h); same = f._place(t - h) == f._place(t + h); A0, A1 = a.at(t - h), a.at(t + h); v = max(max(abs(A0[q]['a'] - A1[q]['a']) for q in 'LR') * 1.5, abs(A0['hop'] - A1['hop']) * .5, (abs(p0[0] - p1[0]) * .12 if same else 0), (abs(p0[2] / p1[2] - 1) * 170 if same else 0)); n = int(np.clip(math.ceil(v), 1, 12)); mid = a.at(t); acc = 0
        for j in range(n):
            u = t + ((j + .5) / n - .5) * .5 / FPS; p = a.at(u); q = cam(u) if same else (X, Y, s1)
            for k in 'LR': p[k]['hand'] = mid[k]['hand']; p[k]['rot'] = mid[k]['rot']; p[k]['hang'] = mid[k]['a'] < 62
            d = c.copy() if n > 1 else c; S.draw(d, q[0] - 30 * q[2], q[1], q[2], p); acc = acc + d if n > 1 else 0
        if n > 1: c[:] = acc / n
        if behind is not None: c[:] = behind + (c - behind) * keep
    def piece(f, c, shape, col, size, x, y, rot=0., alpha=1., sx=1., sy=1., shadow=1., **k):
        if size < 3 or alpha < .01 or x + size < 0 or x - size > W or y + size < -80 or y - size > H + 80: return
        px = min(max(int(math.ceil(size / 24) * 24), 24), 1100); q = clay.make(shape, tuple(int(round(v / 3) * 3) for v in col), px, **k); im, sh, pad, bi, bs = q; g = size / px; ca, sa = math.cos(rot), math.sin(rot)
        def warp(m, cx, cy, off, span):                                 # only touches the part of the screen the piece really covers
            n = m.shape[0] / 2; M = np.float32([[ca * g * sx, -sa * g * sx, 0], [sa * g * sy, ca * g * sy, 0]]); l, t, r, b = span; K = np.array([(l, t), (r, t), (l, b), (r, b)], float) - n; K = K @ M[:, :2].T + [cx + off[0], cy + off[1]]
            (x0, y0), (x1, y1) = np.floor(K.min(0)).astype(int) - 1, np.ceil(K.max(0)).astype(int) + 1; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, c.shape[1]), min(y1, c.shape[0])
            if x1 <= x0 or y1 <= y0: return None, None
            M[:, 2] = np.array([cx + off[0] - x0, cy + off[1] - y0]) - M[:, :2] @ [n, n]; return cv2.warpAffine(m, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR), np.s_[y0:y1, x0:x1]
        if shadow > 0:
            m, b = warp(sh, x, y, (size * .16 + 12, size * .22 + 16), bs)
            if m is not None: c[b] *= 1 - m[..., None] * .24 * alpha * shadow * np.array([1., .86, .84], 'f4')
        m, b = warp(im, x, y, (0, 0), bi)
        if m is not None: c[b] = c[b] * (1 - m[..., 3:] * alpha) + m[..., :3] * alpha
    def pos(f, v, t, near=None):
        if isinstance(v, str) and '.' in v:                              # a named part of a drawing, such as "cell.nucleus"
            i, n = v.split('.', 1); o = next((o for o in reversed(f.things) if o.id == i and o.t0 <= t + .5), None)
            if o and o.kind == 'model':
                p = o.at(t); Q = [q for q in f.parts(p) if q.get('name') == n]; w = (np.asarray(near, float) - p['at']) / (p['size'] / 2) if near is not None else np.zeros(2); q = min(Q, key=lambda q: math.hypot(models_centre(q)[0] - w[0], models_centre(q)[1] - w[1])) if Q else None
                if q: x, y, r = models_centre(q); k = p['size'] / 2; g = math.radians(p['rot']); return p['at'] + k * np.array([x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g)]), (r * k * .6 if q['k'] == 'clay' else 6)
        if isinstance(v, str): o = next((o for o in reversed(f.things) if o.id == v and o.t0 <= t + .5), None); return (o.at(t)['at'], o.at(t)['size'] / 2 if o.kind == 'clay' else 10) if o else (np.array([1290., 580.]), 0)
        return np.array(v, float), 0
    def thing(f, c, o, t, P, z):
        s, al = f.appear(o, t); p = o.at(t); k = o.kind; al *= p['alpha']
        if s <= .01 or al <= .01: return
        x, y = P(p['at'])
        if k == 'clay':
            hit = sum(-.11 * math.exp(-9 * (t - h)) * math.cos(24 * (t - h)) for h in o.hits if 0 <= t - h < .8) + p['squash']; p['size'] = p['size'] / .86 if p.get('shape') == 'square' else p['size']; e = dict(aspect=round(p['aspect'], 2), bend=round(p['bend'], 2), half=p.get('half', ''))
            sh = p['shape'] if isinstance(p.get('shape', 'circle'), str) else tuple(map(tuple, p['shape'])); sh = p.get('shape', 'circle') if isinstance(sh, str) else sh
            if p.get('pocket'): q = p['pocket']; e['cut'] = (q.get('shape', 'star'), q.get('x', 0), q.get('y', -.5), q.get('size', .5), q.get('turn', 180))
            if p.get('inside'): q = p['inside']; e['inner'] = (q.get('shape', 'circle'), q.get('color', 'purple'), q.get('x', 0), q.get('y', 0), q.get('size', .36))
            if p['_m']: sh, to, u = p['_m']; sh = sh if isinstance(sh, str) else tuple(map(tuple, sh)); e['to'] = to; e['u'] = round(u, 2)
            tn = int(round(p['rot'] / 3) * 3); e['turn'] = tn % 360; f.piece(c, sh, p['_rgb'], p['size'] * s * z, x, y, math.radians(p['rot'] - tn), al, 1 - hit * .6, 1 + hit, **e)      # turned first, lit after
            if p.get('text'): L = str(p['text']); sz = int(cl(p.get('text_size', p['size'] * min(.36, 1.15 / max(len(L), 1) * 1.15)) * z * s, 8, 400)); words(c, L, x, y + sz * .23, sz, al, col=(255, 251, 242) if p['_rgb'] @ [.3, .59, .11] < 190 else INK, key=(255, 251, 242))
        elif k == 'model':
            g = math.radians(p['rot']); ca, sa = math.cos(g), math.sin(g); K = p['size'] / 2 * z * s; only, hide, glow = p.get('only'), p.get('without', []), p.get('focus'); T = lambda X, Y: np.array([x + K * (X * ca - Y * sa), y + K * (X * sa + Y * ca)]); fade = p.get('fade', .28)
            for q in f.parts(p):
                n = q.get('name'); b = al
                if n and (n in hide or any(h.endswith('*') and n.startswith(h[:-1]) for h in hide)) or (only and n not in only): continue
                if glow: b *= 1. if n in glow or any(h.endswith('*') and n and n.startswith(h[:-1]) for h in glow) else fade
                if q['k'] == 'clay':
                    X, Y = T(q['x'], q['y']); e = {v: q[v] for v in ('aspect', 'bend', 'cut') if q.get(v)}; f.piece(c, q['shape'], clay.rgb(q['color']), 2 * q['s'] * K, X, Y, g, b, turn=int(round(q['rot'])) % 360, shadow=.55 if q['s'] > .3 else .3, **e)
                    if q.get('text'): L = str(q['text']); sz = int(cl(2 * q['s'] * K * min(.52, 1.05 / max(len(L), 1)) * q.get('text_scale', 1.6 if len(L) > 2 else 1), 7, 300)); words(c, L, X, Y + sz * .23, sz, b, col=(255, 251, 242) if clay.rgb(q['color']) @ [.3, .59, .11] < 185 else INK)
                elif q['k'] == 'line':
                    P2 = np.array(q['P'], float); P2 = S.smooth(P2, False, 10) if q['smooth'] else P2; Q = np.array([T(*v) for v in P2]); Q2 = np.vstack([Q, Q[:1]]) if q['closed'] else Q
                    if q['fill']: fillp(c, Q, clay.rgb(q['fill']), b * q['a'])
                    if q['w'] > .006: stroke(c, Q2, max(q['w'] * K, 1.6), clay.rgb(q['color']), b * q['a'])
                    if q['w'] >= .07 and not q['fill'] and q['a'] == 1: stroke(c, Q2 - [q['w'] * K * .12, q['w'] * K * .16], q['w'] * K * .34, clay.rgb(q['color']) * .72 + 71, b * .75)      # a soft shine makes tubes look round
                    if q['head']: v = Q[-1] - Q[-2]; v = v / (np.hypot(*v) + 1e-6); m = np.array([-v[1], v[0]]); h = max(q['w'] * K * 2.4, 9); fillp(c, [Q[-1] + v * h * .8, Q[-1] - v * h * .4 + m * h * .7, Q[-1] - v * h * .4 - m * h * .7], clay.rgb(q['color']), b)
                elif q['k'] == 'text' and q['t']: X, Y = T(q['x'], q['y']); sz = int(cl(q['s'] * K, 7, 300)); words(c, q['t'], X, Y + sz * .23, sz, b, col=q['color'], align=q.get('align', 'centre'))
        elif k == 'text': words(c, str(p['text']), x, y, int(p.get('text_size', 76) * z * (.6 + .4 * s)), al, p.get('align', 'centre'), strike=p['strike'])
        elif k == 'frac':
            sz = int(p.get('text_size', 76) * z); w = max(width(p['top'].replace('*', ''), sz), width(p['bottom'].replace('*', ''), sz)) + 30; words(c, p['top'], x, y - sz * .62, sz, al); words(c, p['bottom'], x, y + sz * .98, sz, al); stroke(c, [(x - w / 2, y - sz * .1), (x + w / 2, y - sz * .1)], 6 * z, INK, al)
        elif k == 'label':
            q, r = f.pos(p['to'], t, p['at']); q = q + np.array(p.get('offset', (0, 0))); b = P(q); u = EASE['out']((t - o.t0) / .3); v = EASE['out']((t - o.t0 - .16) / .3); left = p.get('align', 'left' if x >= b[0] else 'right') == 'left'; stroke(c, [b, b + (np.array([x, y]) - b) * u], 3, INK, .85 * al)
            if u > .2: fillp(c, b + clay._poly(24) * 6, INK, al)
            words(c, str(p['text']), x + (16 if left else -16), y + 14, int(p.get('text_size', 44)), v * al, 'left' if left else 'right')
        elif k == 'orbit':                                                  # a shell or orbit around something, with evenly spaced dots
            q = f.pos(p['around'], t)[0] if 'around' in p else p['at']; X, Y = P(q); r = p['size'] / 2 * z * s; n = 90; u = p['amount']; stroke(c, np.array([X, Y]) + clay._poly(n)[np.arange(int(n * u) + 1) % n] * r, p.get('width', 5) * z, INK, al)
            D = p.get('dots', 0); D = list(range(D)) if isinstance(D, int) else D; sl = int(p.get('slots', max(len(D), 1))); hide = p.get('without', [])
            for i in D:
                g = math.radians(p.get('start', 0) + p['rot'] + 360 * i / sl); e = EASE['pop']((t - o.t0 - .25 - .06 * i) / .45)
                if i not in hide: f.piece(c, 'circle', clay.rgb(p.get('dot_color', 'blue')), p.get('dot_size', 50) * z * e * s, X + r * math.cos(g), Y + r * math.sin(g), 0, al, shadow=.8)
        elif k in ('arrow', 'path'):
            if k == 'arrow': (a, ra), (b, rb) = f.pos(p['from'], t), f.pos(p['to'], t); d = b - a; n = np.hypot(*d) + 1e-6; q = np.array([-d[1], d[0]]) / n; m = (a + b) / 2 + q * p['curve'] * 1.; U = np.linspace(0, 1, 40)[:, None]; B = (1 - U) ** 2 * a + 2 * U * (1 - U) * (2 * m - (a + b) / 2) + U ** 2 * b; dd = np.hypot(*(B - a).T); de = np.hypot(*(B - b).T); B = B[(dd > ra * .95 + 16) & (de > rb * .95 + 22)]
            elif 'circle' in p: q = p['circle']; B = np.array(q[:2], float) + clay._poly(90) * q[2]; B = np.vstack([B, B[:1]])
            else: B = np.array(p['points'], float); B = S.smooth(B, bool(p.get('closed')), 14) if p.get('smooth') else (np.vstack([B, B[:1]]) if p.get('closed') else B)
            if len(B) < 2 or p['amount'] <= .01: return
            Q = P(part(B, p['amount'])); w = p.get('width', 8) * z; col = clay.rgb(p['color']) if 'color' in p else INK
            if p.get('fill') and p['amount'] > .98: fillp(c, Q, clay.rgb(p['fill']), .85 * al)
            stroke(c, Q, w, col, al)
            if k == 'arrow' or p.get('head'):
                v = Q[-1] - Q[max(-4, -len(Q))]; v = v / (np.hypot(*v) + 1e-6); n = np.array([-v[1], v[0]]); h = 13 + 2.0 * w; fillp(c, [Q[-1] + v * h * .9, Q[-1] - v * h * .35 + n * h * .72, Q[-1] - v * h * .35 - n * h * .72], col, al)
        elif k == 'particles':
            if not hasattr(o, 'ph'): T = np.arange(o.t0, o.t1 + .3, 1 / 60); o.ph = (T, np.cumsum([o.at(v)['speed'] for v in T]) / 60)
            ph = float(np.interp(t, *o.ph)); n = int(p['count']); b = np.array(p.get('box', (860, 280, 1720, 900)), float); rng = np.random.default_rng(len(o.id) * 7 + 5); r = p['size'] / 2; lo, sp = b[:2] + r, np.maximum(b[2:] - b[:2] - 2 * r, 1); cols = max(int(math.ceil(math.sqrt(n * 1.3))), 1)
            for i in range(n):
                th = rng.uniform(0, 6.283); v = np.array([math.cos(th), math.sin(th)]) * rng.uniform(150, 230); w = (rng.uniform(0, 1, 2) * sp + v * ph) / sp; w = 1 - np.abs(w % 2 - 1); q = lo + w * sp; hx, hy = i % cols, i // cols; rows = math.ceil(n / cols)
                gd = np.array([(b[0] + b[2]) / 2 + (hx - (cols - 1) / 2 + (hy % 2) * .5 - .25) * p['size'] * 1.04, b[3] - r - (rows - 1 - hy) * p['size'] * .92]); q = q + (gd - q) * cl(p['gather']); q = q + p['jitter'] * np.array([math.sin(ph * 21 + i * 2.1), math.cos(ph * 24 + i * 3.7)]); X, Y = P(q); pp = EASE['pop']((t - o.t0 - .02 * i) / .5) if o.enter == 'pop' else 1; f.piece(c, p.get('shape', 'circle'), p['_rgb'], p['size'] * z * pp * (s if t > o.t1 else 1), X, Y, i + ph * .5 * (p.get('shape', 'circle') != 'circle'), al, shadow=.8)
        elif k == 'graph':
            X0, Y0 = P(p['at']); w, h = p['w'] * z, p['h'] * z; u = EASE['out']((t - o.t0) / .5); stroke(c, [(X0, Y0), (X0 + w * u, Y0)], 5, INK, al); stroke(c, [(X0, Y0), (X0, Y0 - h * u)], 5, INK, al); v = al * EASE['out']((t - o.t0 - .3) / .3); words(c, p.get('x_label', ''), X0 + w, Y0 + 56, 42, v, 'right'); words(c, p.get('y_label', ''), X0 + 18, Y0 - h + 4, 42, v, 'left')
            C = np.array(p['curve_points'], float); D = S.smooth(C, False, 16) if p.get('smooth', True) else C; D = np.clip(D, 0, 1.05); xs = D[:, 0]; G = lambda q: np.stack([X0 + q[:, 0] * w * .96, Y0 - 8 - q[:, 1] * h * .86], 1); Q = G(D); keep = xs <= p['amount'] + 1e-6 if p['amount'] < 1 else xs > -1; tip = np.array([[min(p['amount'], xs[-1]), np.interp(p['amount'], xs, D[:, 1])]]); Q = np.vstack([Q[keep], G(tip)])
            if p['amount'] > .005: stroke(c, Q + [0, 4], 17, (196, 150, 104), al); stroke(c, Q, 15, (246, 222, 190), al); stroke(c, Q - [0, 3], 5, (255, 243, 224), al * .8)
            for m in p.get('marks', []):
                e = cl(p['mark'] - p['marks'].index(m)) * al
                if e > .01:
                    mx, my = G(np.array([[m['x'], np.interp(m['x'], xs, D[:, 1])]]))[0]
                    for i in range(12):
                        ya = my + 40 + (Y0 - my - 40) * i / 12
                        if i / 12 < e and Y0 - my > 60: stroke(c, [(mx, ya), (mx, ya + (Y0 - my - 40) / 24)], 4, KEY, al)
                    words(c, '*' + m.get('text', '') + '*', mx, my - 104, 46, e); words(c, '*' + m['under'] + '*', mx, Y0 + 56, 42, e) if m.get('under') else None
            if p.get('marker') and p['amount'] > .005: f.piece(c, p['marker'] if isinstance(p['marker'], str) else 'star', clay.rgb(p.get('marker_color', 'green')), 118 * z, *G(tip)[0], 0., al, turn=int(round(-p['amount'] * 290 / 3) * 3) % 360)
        elif k == 'meter':
            v = p['value']; lo, hi = p.get('min', 0), p.get('max', 100); u = cl((v - lo) / (hi - lo)); h = p.get('h_px', 250); y0, y1 = y - h / 2, y + h / 2; hot = cl((u - .5) / .4); col = np.array([48, 120, 176]) * (1 - cl(u / .5)) + np.array([40, 128, 92]) * cl(u / .5) if u < .5 else np.array([40, 128, 92]) * (1 - hot) + np.array([214, 48, 14]) * hot
            stroke(c, [(x, y0), (x, y1)], 38, (250, 246, 238), al); fillp(c, [x, y1] + clay._poly(48) * 34, (250, 246, 238), al); stroke(c, [(x, y1 - h * (.04 + .92 * u)), (x, y1)], 20, col, al); fillp(c, [x, y1] + clay._poly(48) * 24, col, al); words(c, f"{v:.{p.get('decimals', 0)}f} {p.get('unit', '')}".strip(), x, y0 - 44, 46, al); words(c, p['name'], x, y1 + 82, 36, al) if p.get('name') else None
    # -- the Zad watermark and ending
    def brand(f, c, t):
        L = f.logo; on = .55 * smooth((t - .15) / .4) * (1 - smooth((t - L + .25) / .2))
        def art(w):
            if w not in _logo: q = cv2.cvtColor(files.read(HERE + '/assets/zad-logo.png'), cv2.COLOR_BGRA2RGBA).astype('f4'); q[..., 3] /= 255; q[..., :3] *= q[..., 3:]; _logo[w] = cv2.resize(q, (w, round(w * 397 / 1111)), interpolation=cv2.INTER_AREA)
            return _logo[w]
        def paste(q, x, y, a): b = np.s_[y:y + q.shape[0], x:x + q.shape[1]]; c[b] = c[b] * (1 - q[..., 3:] * a) + q[..., :3] * a
        if on > .01: paste(art(186), W - 234, 44, on)
        if t < L: return
        w = 720; q = art(w); h = q.shape[0]; X, Y = 1335 - w // 2, 520 - h // 2; k = w / 1111; cut = int(178 * k); m = np.zeros((397, 1111), 'u1')
        for path, a, b, l0, l1 in ((LEFT, 0, .70, 0, 508), (RIGHT, .10, .80, 602, 1111), (STEM, .65, .89, 508, 602)):
            u = smooth((t - L - a) / (b - a))
            if u > 0: e = np.zeros_like(m); cv2.polylines(e, [np.round(part(path, u) * 16).astype(np.int32)], False, 255, 84, cv2.LINE_AA, 4); m[:, l0:l1] = e[:, l0:l1]
        if t >= L + .9: m[:] = 255
        paste(q[cut:] * cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)[cut:, :, None].astype('f4') / 255, X, Y + cut, 1)
        for i, (a, b) in enumerate(((236, 430), (430, 680), (680, 870))):
            v = EASE['out']((t - L - .87 - .07 * i) / .44); o = 0 if v > .995 else int(round((1 - v) * cut))
            if v > .01: paste(q[:cut - o, int(a * k):int(b * k)], X + int(a * k), Y + o, 1)
_logo = {}; _parts = {}
def models_centre(q):
    if q['k'] == 'line': P = np.array(q['P'], float); m = P[len(P) // 2] if not q['closed'] else P.mean(0); return m[0], m[1], .05
    return q['x'], q['y'], q['s']
def L_(f, k): return ' '.join(f.says[k])
def _arc(cx, cy, r, a, b): z = np.radians(np.linspace(a, b, 24)); return [(cx + r * np.cos(v), cy + r * np.sin(v)) for v in z]
LEFT = np.array([(308, 364)] + _arc(105, 295, 69, 90, 270) + [(459, 226), (459, 400)], float); RIGHT = np.array([(616, 364)] + _arc(1005, 295, 69, 90, -90) + [(616, 226)], float); STEM = np.array([(555, 190), (555, 400)], float)
