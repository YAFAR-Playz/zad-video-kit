"""Chooses how he moves. Every filmed move has a meaning; the lesson's cues and spoken words pick the one that fits,
and moves used in this lesson or in the last few lessons step back, so no two videos act the same.
What was picked is kept in star-moves.json in the lesson folder, so making the video again never changes it by surprise."""
import os, re, json, time, zlib, numpy as np, files
HERE = os.path.dirname(os.path.abspath(__file__)); MV = os.path.join(HERE, 'assets', 'moves', ''); ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 4)); OWN = os.path.join(ROOT, 'star moves', '')
FOOT, MID = 681, 640; SPOT = dict(left=(447., 1.13), right=(1490., 1.13), centre=(960., 1.24), center=(960., 1.24), off=(960., 1.13))
BAD = {'worried', 'sad'}; GOOD = {'happy', 'excited', 'proud'}
def M(clip, f, gest, does, words='', side=None, mood='', group=None, cut=(), once=False, walk=False): return dict(clip=clip, f=f, gest=dict(p.split(':') for p in gest.split()), does=does, words=words.split(), side=side, mood=set(mood.split()), group=group or clip, cut=cut, once=once, walk=walk)
# f = film frames: he starts to move, the move reads, last frame it can be held, back to a calm pose (numbers that run down are film played backwards, so he starts from open arms).  gest = which cues it answers, and how well (3 best)
MOVES = {
 'points':        M('point-finger', (4, 20, 64, 82), 'point:3 show:2', 'points at it', 'this here called label arrow name', 'R'),
 'presents':      M('look', (216, 200, 152, 152), 'show:3 point:2 open:1', 'shows it with an open hand', 'this here meet result product products gives called', 'R'),
 'leans-in':      M('look', (8, 32, 106, 126), 'point:2 show:2', 'bends down to look closely', 'look see watch notice inside shape site cell cells surface close closer tiny small detail structure molecule atom', 'R'),
 'monocle':       M('monocle', (8, 44, 168, 210), 'point:2 show:2 open:1', 'takes out his eyeglass to inspect it', 'look see notice inside tiny small detail microscope structure shape site cell examine evidence exact exactly', 'R', group='glass', once=True),
 'monocle-tap':   M('monocle2', (8, 34, 192, 216), 'point:1 show:2 open:2', 'inspects it, then explains with the eyeglass in his hand', 'look notice inside tiny detail structure definition means called examine', 'L', group='glass', cut=((43, 50),), once=True),
 'points-up':     M('updown', (3, 16, 27, 27), 'point_up:3', 'points up', 'up rise rises increase increases higher above top more', 'L', group='up'),
 'points-down':   M('updown', (72, 58, 40, 40), 'point_down:3', 'points down', 'down fall falls sink sinks decrease decreases lower below bottom', group='down'),
 'raises-finger': M('point-finger', (100, 118, 168, 188), 'finger:3 point_up:1', 'raises one finger', 'never always must only remember exam careful not', group='finger'),
 'counts':        M('updown', (68, 82, 146, 158), 'finger:2', 'counts one, two on his fingers', 'one two both first second twice pair', group='count'),
 'aha':           M('think', (6, 74, 92, 138), 'finger:2 point_up:2 cheer:1', 'has the idea, finger up', 'so because answer means therefore idea why that\'s rule exam never remember', group='think'),
 'thinks':        M('think', (6, 24, 92, 138), 'wide:2 open:1 rest:1', 'rubs his chin, then gets it', 'why how what which guess wonder think ?', mood='curious', group='think'),
 'ponders':       M('think2', (10, 34, 84, 104), 'wide:2 open:1 rest:1', 'thinks with a hand on his chin', 'why how what which guess wonder think if ?', mood='curious', group='think'),
 'shrugs':        M('surprise', (194, 178, 163, 163), 'wide:2 open:2 shock:1', 'shrugs, who knows', 'why how what can\'t cannot doesn\'t won\'t nothing ?', mood='curious worried', group='shrug'),
 'opens-arms':    M('monocle', (204, 220, 238, 238), 'wide:3 open:2', 'opens his arms to the viewer', 'why how what welcome everything all whole big ?', group='arms'),
 'explains':      M('talk', (8, 24, 98, 104), 'open:2 rest:2', 'explains with his hands', 'so because when then means', group='talk'),
 'explains-low':  M('talk', (162, 172, 194, 210), 'open:2 rest:2', 'explains, then opens his hands', 'so then when and', group='talk'),
 'talks-through': M('think', (136, 146, 190, 216), 'open:2 rest:2', 'talks it through with both hands', 'so because when then join together between', group='talk2'),
 'shapes-it':     M('think2', (202, 188, 144, 144), 'open:2 rest:2 show:1', 'shapes the idea with his hands', 'shape form forms makes make build around then', group='talk2'),
 'listens':       M('point-finger', (204, 222, 238, 238), 'rest:1', 'stands easy, arms down', '', group='calm'),
 'hands-behind':  M('pace2', (206, 184, 142, 142), 'rest:3 finger:2 open:1', 'explains with his hands behind his back', 'exam never remember rule law always unchanged same constant normal', group='behind'),
 'stands-proud':  M('wave', (146, 138, 88, 88), 'rest:2 thumbs:2 cheer:1', 'hands on hips, proud', 'strong unchanged works correct right done complete stable', mood='proud happy', group='proud'),
 'gasps':         M('surprise', (8, 20, 36, 50), 'shock:3', 'gasps, hands to his cheeks', 'suddenly explode breaks changes loses destroyed danger', mood='surprised worried', group='gasp'),
 'worries':       M('surprise', (56, 70, 146, 156), 'shock:2 open:2 rest:1', 'folds his arms, worried', 'wrong killed never can\'t lost loses damage problem mistake dies stops but', mood='worried sad serious', group='worry'),
 'shivers':       M('temp', (2, 16, 82, 100), 'shock:1 open:1 rest:1 show:1', 'hugs himself, shivering', 'cold cool cools cooling freeze freezing frozen ice winter', mood='worried', group='cold'),
 'feels-hot':     M('temp', (104, 122, 153, 204), 'shock:2 open:1 rest:1 show:1', 'fans himself in the heat', 'hot heat heated heating warm boil boils burning temperature sweat', mood='worried', group='hot', cut=((153, 191),)),
 'fist-pump':     M('cheer2', (4, 18, 44, 56), 'cheer:3 thumbs:1', 'pumps his fist, yes', 'faster fast works attract energy win more strong yes', mood='excited happy proud', group='pump'),
 'thumbs-up':     M('cheer2', (178, 166, 108, 108), 'thumbs:3 cheer:2', 'thumbs up, pointing at the viewer', 'correct right you say answer good', mood='proud happy excited', group='thumbs'),
 'winks':         M('cheer', (14, 32, 60, 72), 'thumbs:3 cheer:1', 'thumbs up with a wink', 'correct right easy remember trick say', mood='proud happy excited', group='thumbs'),
 'waves':         M('wave', (16, 32, 66, 74), 'wave:3', 'waves hello', 'hello hi welcome', 'R', group='wave'),
 'says-goodbye':  M('wave', (202, 190, 154, 154), 'wave:2', 'waves goodbye', 'bye goodbye next', 'R', group='wave'),
 'strolls-in':    M('pace', (100, 101, 194, 212), 'wide:2 open:1 rest:1', 'strolls in with his hands behind his back', 'why how what ?', mood='curious', group='walk', walk='in', once=True),
 'strolls-back':  M('pace2', (110, 111, 180, 208), 'wide:2 open:1 rest:1', 'strolls back in from the other side', 'why how what ?', mood='curious', group='walk', walk='in', once=True),
 'paces':         M('pace', (4, 24, 194, 212), 'wide:1 rest:1', 'paces up and down, hands behind his back', 'why how what think ?', mood='curious serious', group='walk', walk='all', once=True),
 'walks-talking': M('pace2', (6, 24, 180, 208), 'wide:1 rest:1 open:1', 'walks across while explaining, one hand behind his back', 'why how what story imagine ?', mood='curious happy', group='walk', walk='all', once=True)}
_every, _facts = {}, {}
def every():
    """the kit's moves and the ones this team filmed themselves"""
    if not _every:
        _every.update(MOVES)
        for n in sorted(os.listdir(OWN)) if os.path.isdir(OWN) else []:
            if n.endswith('.json'):
                try: j = json.load(open(OWN + n, encoding='utf-8')); m = j['move']; _every[n[:-5]] = dict(clip=n[:-5], f=tuple(m['f']), gest={k: str(v) for k, v in m.get('gest', {}).items()}, does=m['does'], words=m.get('words', []), side=m.get('side'), mood=set(), group=n[:-5], cut=tuple(map(tuple, m.get('cut', []))), once=True, walk=False, own=True)
                except (OSError, ValueError, KeyError): pass
    return _every
def path(clip): return (MV if os.path.exists(MV + clip + '.json') else OWN) + clip
def facts(clip):
    if clip not in _facts: p = files.fetch(path(clip) + '.json'); _facts[clip] = json.load(open(p, encoding='utf-8'))
    return _facts[clip]
def span(m):
    """furthest left, top and right he gets during a move, in film pixels"""
    if 'span' not in m: b = np.array(facts(m['clip'])['box'][min(m['f']):max(m['f']) + 1]); m['span'] = (int(b[:, 0].min()), int(b[:, 1].min()), int(b[:, 2].max()))
    return m['span']
def flip_of(m, place, k): return {'R': place == 'right', 'L': place != 'right'}.get(m['side'], bool(k % 2) if m['walk'] else place == 'right')
def lead(m): return min(max(abs(m['f'][1] - m['f'][0]) / 36, .36), 1.75)              # seconds from starting to move until it reads
def fits(f, m, place, t, first, room, before=9.):
    if lead(m) > 1 and before < lead(m) + .75: return False                     # needs a run-up before the word
    if m['group'] == 'glass' and room < 2.6: return False                       # time to take it out and look through it
    if m['walk'] and (place not in ('centre', 'center') or (m['walk'] == 'in' and not first) or (m['walk'] == 'all' and room < 5.2)): return False      # a stroll starts off to one side, so only at the very start
    x, s = SPOT[place]; l, _, r = span(m); l, r = (l - MID) * s, (r - MID) * s; l, r = (-r, -l) if flip_of(m, place, 0) else (l, r); l, r = x + l, x + r
    if place == 'left': return r <= 850 and l > 0
    if place == 'right': return l >= 1070 and r < 1920
    busy = any(o.t0 < t + min(room, 9) and o.t1 > t - .3 for o in f.things); return r - l < 850 or not busy
def words_near(f, line, t):
    out = []; W = f.lines[line]['words']
    for w, a, b in W: out.append((re.sub(r"[^\w']", '', w.lower().replace('’', "'")), a))
    if W and W[-1][0].rstrip().endswith('?'): out.append(('?', W[-1][1]))
    return out
def meaning(m, near, t):
    """how strongly the spoken words around this moment ask for this move"""
    s = 0.
    for w, a in near:
        if w and w in m['words']: s += (1.6 if w != '?' else .8) * float(np.exp(-abs(a - t) / 1.6)) + .25
    return min(s, 2.6)
def folder_picks(d):
    try: return json.load(open(os.path.join(d, 'star-moves.json'), encoding='utf-8'))
    except (OSError, ValueError): return {}
def recent(me):
    """moves in the last six lessons made in this folder, newest first"""
    L = os.path.join(ROOT, 'lessons'); o = []
    for n in os.listdir(L) if os.path.isdir(L) else []:
        d = os.path.join(L, n)
        if n != 'examples' and os.path.isdir(d) and os.path.realpath(d) != os.path.realpath(me): j = folder_picks(d); o += [(j.get('when', ''), set(j['picked'].values()))] if j.get('picked') else []
    return [s for _, s in sorted(o, key=lambda q: q[0], reverse=True)[:6]]
def plan(f, end):
    ALL = every(); old = folder_picks(f.dir); keep = old.get('picked', {}); turn = old.get('turn', 0); avoid = set(old.get('avoid', [])); hist = recent(f.dir); used = []; picked = {}; Q = []; seed = json.dumps([l['say'] for l in f.L['lines']]) + str(turn); f.story = []
    P = [(max(t, 0.), p) for t, p in f.place if t < end - .05]; P = [q for i, q in enumerate(P) if i + 1 == len(P) or P[i + 1][0] > q[0]]
    cues = []; mood = 'happy'
    for t, k, a in f.acts:
        mood = a.get('mood', mood)
        if a.get('star') in stage_names(ALL): cues.append(dict(t=t, line=k, ask=a['star'], mood=mood, key=f'{k}|{a["star"]}|{a.get("at_word", a.get("when", 0))}'))
    for k, l in enumerate(f.lines):                                              # a line with no cue of its own: its words decide
        if any(c['line'] == k for c in cues): continue
        near = words_near(f, k, l['start']); best = max(((meaning(m, near, a), a, n) for n, m in ALL.items() for w, a in near if w in m['words'] and not m['walk']), default=(0, 0, ''))
        cues.append(dict(t=best[1] if best[0] > 1 else l['start'] + .1, line=k, ask='any' if best[0] > 1 else 'rest', mood='', key=f'{k}|words'))
    cues.sort(key=lambda c: c['t'])
    def choose(c, place, first, room, ask=None, before=9.):
        ask = ask or c['ask']; near = words_near(f, c['line'], c['t'])
        if ask in ALL and ask not in GEST: return ask                             # the lesson asks for this exact move
        o = []; last = used[-1] if used else None
        for n, m in ALL.items():
            g = 1.5 if ask == 'any' else float(m['gest'].get(ask, 0))
            if not g or not fits(f, m, place, c['t'], first, room, before): continue
            w = meaning(m, near, c['t'])
            if (m.get('own') or ask == 'any') and w < .5: continue                 # with no cue from the lesson, only the words can ask for a move
            if m['group'] in ('cold', 'hot', 'count') and w < .5: continue          # never shivers unless the words are about cold, never counts without a number
            if c['mood'] in BAD and m['mood'] and not m['mood'] & (BAD | {'surprised', 'serious'}) or c['mood'] in GOOD and m['mood'] & BAD: continue
            same = [ALL[u] for u in used]; s = g + 1.3 * w + (.8 if c['mood'] in m['mood'] else 0) - 2.4 * used.count(n) - 1.0 * sum(u['group'] == m['group'] for u in same) - (5 if last and ALL[last]['group'] == m['group'] else 0) - (4 if ask == 'rest' and any(q.get('move') and ALL[q['move']]['group'] == m['group'] and abs(q['t'] - c['t']) < 5 for q in cues) else 0)
            if m['once'] and any(u['group'] == m['group'] for u in same): continue
            s -= sum(2.6 * .72 ** i for i, h in enumerate(hist) if n in h) + (2.2 if n in avoid else 0); s += 1.1 * (zlib.crc32(f'{seed}|{c["key"]}|{n}'.encode()) % 1000) / 1000; o.append((s, n))
        return max(o)[1] if o else None
    def take(c, place, first, room, ask=None, key=None, before=9.):
        key = key or c['key']; n = keep.get(key); m = ALL.get(n)
        if not (m and fits(f, m, place, c['t'], first, room, before)) or c['ask'] in ALL and c['ask'] not in GEST and ask is None: n = choose(c, place, first, room, ask, before) or choose(c, place, first, room, 'rest', before) or 'explains'
        used.append(n); picked[key] = n; return n
    def put(n, place, a, hit, until, tail, c):
        """lay one move on the timeline: in by hit, held while there is time, out again if there is room.  returns when he is calm again"""
        m = ALL[n]; sg = 1 if m['f'][1] >= m['f'][0] else -1; s, h, e, b = (sg * k for k in m['f']); v = lambda k: k - sum(y - x for x, y in m['cut'] if k >= y); hit = max(hit, a + (.02 if m['walk'] == 'in' else min((v(h) - s) / 42, 1.65))); K = [(a, max(s, v(h) - 43 * (hit - a))), (hit, v(h))]; t = K[-1][0]; av = until - t; hold = v(e) - v(h); out = v(b) - v(e)
        back = (av - .10 - (v(h) - s) / 42) / (1 / 24 + 1 / 42)                    # film he can hold and still lower the pose the way it came up
        if not tail and not m['walk'] and av < (hold / 34 + out / 30 if out else hold / 24 + (v(e) - s) / 38 + .05) and back >= 0: x = v(h) + min(back, hold); K += [(t + (x - v(h)) / 24 + .001, x), (max(until - (x - s) / 42, t + (x - v(h)) / 24 + .002), x + .5), (until, s)]
        elif not tail and not m['walk'] and back < 0 and av > (v(h) - s) / 62 + .04: K += [(t + .04, v(h)), (until, s)]                # hardly any time: straight up and down
        elif not out and not tail: d = (v(e) - s) / 38; z = max(min(until, t + 1.8), t + hold / 24 + d + .02); K += [(t + hold / 24, v(e)), (z - d, v(e) - .5), (z, s)]      # no way down in the film: lower it backwards
        elif av < out / 30 + .35 or tail and av < hold / 34 + out / 30: k = min(v(h) + av * 26, v(b)); K.append((until, k))       # the next move takes over from here
        elif av <= hold / 20 + out / 28: k = av - out / 30; q = min(hold, k * 34); K += [(t + k, v(h) + q), (until, v(b) if q >= hold else v(h) + q + 4)]
        else: K += [(t + hold / 22, v(e)), (t + hold / 22 + out / 28, v(b))]
        done = K[-1][0]; x, _ = SPOT[place]; fl = flip_of(m, place, zlib.crc32(seed.encode())); T, V = zip(*K); lo = a
        for x0, x1 in [*m['cut'], (None, None)]:                                   # a skipped piece of film: melt across it
            off = sum(q - p for p, q in m['cut'] if x0 is None or p < x0); hi = 1e9 if x0 is None else float(np.interp(x0 - off, V, T)) if V[-1] > x0 - off else 1e9; R = [(tt, vv + off) for tt, vv in K if lo < tt < hi]; R = [(lo, float(np.interp(lo, T, V)) + off), *R] + ([(hi, x0)] if hi < 1e9 else [])
            Q.append(dict(a=lo, x=x, flip=fl, place=place, clip=m['clip'], keys=[(tt, sg * vv) for tt, vv in R], w=5, name=n)); lo = hi
            if hi >= 1e9: break
        f.story.append((a, hit, n, c['line'])); return done
    for i, (p0, place) in enumerate(P):
        p1 = P[i + 1][0] if i + 1 < len(P) else end; C = [c for c in cues if p0 - .1 <= c['t'] < p1 - .25]
        if place == 'off': Q.append(dict(a=p0, x=960., flip=False, place='off', clip='talk', keys=[(p0, 0)], w=5)); continue
        if not C or C[0]['t'] - p0 > 1.1: k = max([c for c in cues if c['t'] <= p0] or cues[:1], key=lambda c: c['t'], default=dict(line=0, mood='')); line = next((j for j, l in enumerate(f.lines) if l['end'] > p0), 0); C.insert(0, dict(t=p0, line=line, ask='open', mood=k['mood'], key=f'{line}|arrives {i}'))
        C = [c for j, c in enumerate(C) if j + 1 == len(C) or C[j + 1]['t'] - c['t'] >= .55]      # two cues on top of each other: the later one wins
        for j, c in enumerate(C): c['move'] = take(c, place, i == 0 and j == 0, (C[j + 1]['t'] if j + 1 < len(C) else p1) - c['t'], before=c['t'] - (C[j - 1]['t'] if j else p0))
        came = p0
        for j, c in enumerate(C):
            tail = j + 1 == len(C); first = i == 0 and j == 0; n = c['move']; m = ALL[n]; hit = c['t'] + .06; a = max(hit - lead(m), came)
            if first and m['walk'] == 'in': a = 0.; hit = .02
            go = C[j + 1]['t'] + .06 - lead(ALL[C[j + 1]['move']]) if not tail else 0; until = p1 if tail else max(go, hit + .45, min(go + .3, max(hit, a + .4) + .2 + abs(m['f'][1] - m['f'][0]) / 42)); done = put(n, place, a, hit, until, tail, c); z = 0
            while until - done > 1.5 and z < 6:                                       # a long stretch with no cue: he keeps explaining instead of standing still
                z += 1; line = next((q for q, l in enumerate(f.lines) if l['end'] > done), len(f.lines) - 1); k = dict(t=done + .2, line=line, ask='rest', mood=c['mood'], key=f'{c["key"]}+{z}'); n = take(k, place, False, until - done, 'rest', k['key'], before=0); m = ALL[n]; done = put(n, place, done, done + abs(m['f'][1] - m['f'][0]) / 34, until, tail, k)
            came = until - .02 if done >= until - .02 else done
    Q.sort(key=lambda q: q['a']); Q[0]['a'] = -9.; new = dict(when=old.get('when') if picked == keep and old.get('when') else time.strftime('%Y-%m-%d %H:%M:%S'), turn=turn, avoid=sorted(avoid), picked=picked)
    if new != old:
        try:
            p = os.path.join(f.dir, f'star-moves.{os.getpid()}.tmp'); json.dump(new, open(p, 'w', encoding='utf-8'), indent=1); os.replace(p, os.path.join(f.dir, 'star-moves.json'))
        except OSError: pass
    return Q
GEST = 'rest open wide point point_up point_down show finger thumbs cheer shock wave'.split()
def stage_names(ALL): return set(GEST) | set(ALL)
def again(d):
    """forget what was picked for this lesson, and lean away from it next time"""
    j = folder_picks(d); json.dump(dict(when='', turn=j.get('turn', 0) + 1, avoid=sorted(set(j.get('picked', {}).values())), picked={}), open(os.path.join(d, 'star-moves.json'), 'w', encoding='utf-8'), indent=1)
