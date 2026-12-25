"""Zad video kit.
  python kit.py ready                       say whether the tools are installed on this computer
  python kit.py setup                       install the tools (once per computer, about 300 MB, outside this folder)
  python kit.py install                     make /zad-video work in every Claude Code session, not only in this folder
  python kit.py uninstall                   undo that; lessons and videos stay
  python kit.py news                        say whether there is a newer version of the kit
  python kit.py update                      get it; lessons and videos are never touched
  python kit.py check  lessons/NAME         find mistakes in lesson.json before anything is rendered
  python kit.py stills lessons/NAME [t t]   pictures of the key moments (or the seconds you give)
  python kit.py preview lessons/NAME        quick small video with sound
  python kit.py approve lessons/NAME "..."  save the teacher's yes, in their own words, for this exact script
  python kit.py approved lessons/NAME       say whether this exact script is approved
  python kit.py voice lessons/NAME URL      save an ElevenLabs recording as voice.mp3
  python kit.py moves  lessons/NAME         which moves he makes, and on which words
  python kit.py moves  lessons/NAME new     choose different ones
  python kit.py film   NAME "what he does"  the request for Gemini, for a move the kit does not have
  python kit.py addmove NAME clip.mp4 "what he does" "words it suits"    clean the downloaded clip and add it
  python kit.py render lessons/NAME         the finished 1080p video, into videos/
  python kit.py review videos/FILE.mp4      check the finished file and make a contact sheet
"""
import os, re, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 4)); 
# The tools live outside the kit folder on purpose: iCloud and OneDrive move Desktop and Documents files to the cloud, which makes every start crawl.
DATA = os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'ZadVideoKit') if os.name == 'nt' else os.path.expanduser('~/Library/Application Support/ZadVideoKit') if sys.platform == 'darwin' else os.path.expanduser('~/.local/share/ZadVideoKit')
VENV = os.path.join(DATA, 'tools'); PY = os.path.join(VENV, 'Scripts', 'python.exe') if os.name == 'nt' else os.path.join(VENV, 'bin', 'python')
NEED = ['numpy==2.2.6', 'opencv-python-headless==4.12.0.88', 'pillow==11.3.0', 'imageio-ffmpeg==0.6.0']
DONE = os.path.join(VENV, 'finished.txt')                                      # written only when setup got to the very end
def private():
    """is this Python really the kit's own, and not a link to the computer's main one?"""
    if not os.path.exists(PY) or not os.path.exists(os.path.join(VENV, 'pyvenv.cfg')): return False
    q = subprocess.run([PY, '-c', 'import sys, pip; print(sys.prefix)'], capture_output=True, text=True); return q.returncode == 0 and os.path.realpath(q.stdout.strip()) == os.path.realpath(VENV)
def is_ready():
    try: return os.path.exists(PY) and open(DONE, encoding='utf-8').read().split() == NEED
    except OSError: return False
def setup():
    if sys.version_info < (3, 10) or sys.version_info >= (3, 14): sys.exit(f'This needs Python 3.10 to 3.13; this one is {sys.version.split()[0]}.')
    if os.path.exists(DONE): os.remove(DONE)
    if not private():      # missing, or left half made by an interrupted setup
        os.makedirs(DATA, exist_ok=True); print('Making a private folder for the tools...', flush=True); subprocess.run([sys.executable, '-m', 'venv', '--clear', VENV], check=True)
        if not private(): sys.exit('The private folder for the tools could not be made. Nothing was installed.')      # never install into the computer's main Python
    print('Installing the drawing and video tools...'); subprocess.run([PY, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', *NEED], check=True)
    print('First start: the computer security-checks the new tools. This can take a few minutes, only once.', flush=True)
    subprocess.run([PY, '-c', 'import sys, subprocess; sys.path.insert(0, sys.argv[1]); import stage, sound, models, imageio_ffmpeg as f; subprocess.run([f.get_ffmpeg_exe(), "-version"], stdout=subprocess.DEVNULL, check=True); print("Ready.")', HERE], check=True)
    open(DONE, 'w', encoding='utf-8').write('\n'.join(NEED))
def link(force=False):
    """keep /zad-video working in every session; the maintainer's copy only when asked"""
    if not force and os.path.exists(os.path.join(ROOT, '.git')): return
    sys.path.insert(0, HERE); import everywhere
    try: m = everywhere.install(ROOT, force)
    except OSError as e: m = f'Could not install for every session ({e}). It still works when the kit folder is open.'
    if m: print(m)
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    if len(sys.argv) > 2 and sys.argv[1] != 'film' and re.match(r'(lessons|videos)[/\\\\]', sys.argv[2]): sys.argv[2] = os.path.join(ROOT, *re.split(r'[/\\\\]+', sys.argv[2]))      # always the kit's own, whichever folder the session is in
    if sys.argv[1] == 'install': link(True); sys.exit()
    if sys.argv[1] == 'uninstall': sys.path.insert(0, HERE); import everywhere; print(everywhere.remove()); sys.exit()
    if sys.argv[1] == 'setup': setup(); link(); sys.exit()
    if sys.argv[1] == 'ready': link(); print('ready' if is_ready() else 'not installed'); sys.exit()
    if sys.argv[1] in ('news', 'update'):
        sys.path.insert(0, HERE); import update
        if sys.argv[1] == 'update': update.update(ROOT, DATA); sys.exit()
        n = update.look(ROOT, DATA); print('Could not check for a new version. Carry on.' if n == 'offline' else 'This is the newest version.' if n is None else f'NEW VERSION {n[0]}: {n[1]}'); sys.exit()
    if os.path.abspath(sys.prefix) != os.path.abspath(VENV):
        if not is_ready(): sys.exit('Run "setup" first.')
        if os.environ.get('ZAD_KIT_INSIDE'): sys.exit('The kit\'s tools are not set up correctly. Run "setup" again.')      # never start itself in a loop
        sys.exit(subprocess.run([PY, os.path.abspath(__file__), *sys.argv[1:]], env={**os.environ, 'ZAD_KIT_INSIDE': '1'}).returncode)
    sys.path.insert(0, HERE)
import json, re, numpy as np, cv2
import stage, sound, voice, files, clipstar, moves
def lesson(p): p = p if p.endswith('.json') else os.path.join(p, 'lesson.json'); return p if os.path.exists(p) else sys.exit(f'Cannot find {p}')
def check(f, quiet=False):
    E, Wn = list(f.err), list(f.warn); W, H = stage.W, stage.H
    if f.dur > 75: Wn.append(f'The film is {f.dur:.0f} s. Aim for 30 to 60 s: one idea per video')
    if not f.has_voice: Wn.append('No narration yet: timings are estimates and the film has no voice')
    for b in f.titles:
        w = stage.width(b['text'].replace('*', ''), b['size']); lim = 1560 if f._place(b['t0']) != 'centre' else 1700
        if w > lim: E.append(f'Title "{b["text"]}" is too long for one line. Shorten it to about {int(len(b["text"]) * lim / w)} characters')
        elif len(b['text'].split()) > (10 if '?' in b['text'] else 7): Wn.append(f'Title "{b["text"]}" is long. Aim for 2 to 6 words')
        if b['t1'] - b['T'][-1] < .7 and b['t1'] < f.logo - .5: Wn.append(f'Title "{b["text"]}" is gone {b["t1"] - b["T"][-1]:.1f} s after its last word: give it time to be read')
    ev = sorted([0.] + [t for t, k, a in f.acts] + [f.logo])
    for a, b in zip(ev, ev[1:]):
        if b - a > 3.2: Wn.append(f'Nothing changes from {a:.1f} to {b:.1f} s: add a visual step')
    dark = 0
    for t in np.arange(1.5, f.logo - .4, .1):
        full = any(o.t0 <= t < o.t1 for o in f.things) or any(b['t0'] <= t < b['t1'] for b in f.titles); dark = 0 if full else dark + .1
        if abs(dark - 1.8) < .05: Wn.append(f'Only the star is on screen for nearly two seconds around {t:.1f} s: show something sooner')
    seen = set()
    def box(o, t):
        p = o.at(t); x, y = p['at']; k = o.kind; s = p['size'] / 2
        if k == 'clay' and not isinstance(p.get('shape', ''), str): return None      # hand-made outlines can sit anywhere around their point
        if k == 'clay': return x - s * p['aspect'], y - s, x + s * p['aspect'], y + s
        if k == 'text': w = stage.width(str(p['text']).replace('*', ''), int(p.get('text_size', 76))) / 2; h = p.get('text_size', 76) / 2; return x - w, y - h * 1.3, x + w, y + h * .4
        if k == 'label': w = stage.width(str(p['text']), int(p.get('text_size', 44))) + 12; q = f.pos(p['to'], t)[0]; left = p.get('align', 'left' if x >= q[0] else 'right') == 'left'; return (x, y - 24, x + w, y + 22) if left else (x - w, y - 24, x, y + 22)
        if k == 'model': r = s * 1.02; return x - r, y - r, x + r, y + r
        if k == 'orbit': r = p['size'] / 2 + p.get('dot_size', 50) / 2; q = f.pos(p['around'], t)[0] if 'around' in p else p['at']; return q[0] - r, q[1] - r, q[0] + r, q[1] + r
        if k == 'graph': return x, y - p['h'], x + p['w'], y + 70
        if k == 'meter': return x - 70, y - 200, x + 70, y + 170
        if k == 'particles': return tuple(p.get('box', (860, 280, 1720, 900)))
    def say(l, m, key):
        if key not in seen: seen.add(key); l.append(m)
    for t in np.arange(.5, f.logo - .6, .25):
        c, z = f.camera(t); wide = abs(z - 1) < .02
        if any(abs(t - T[0]) < .7 for T in f.through) or any(a <= t <= a + d + .05 for a, d, _ in f.cam): continue
        Q = lambda b: tuple((np.array([(b[0], b[1]), (b[2], b[3])]) - c).dot(z).__add__([960, 540]).ravel())
        L = [(o, box(o, t)) for o in f.things if o.t0 + .6 < t < o.t1 - .05 and not any(k[0] <= t <= k[0] + k[1] + .05 for k in o.keys)]; L = [(o, Q(b)) for o, b in L if b]; pl = f._place(t); star = f.reach(t); tb = [b for b in f.titles if b['t0'] < t < b['t1']]
        for o, b in L:
            if wide and (b[0] < 20 or b[1] < 10 or b[2] > W - 20 or b[3] > H - 10): say(Wn, f'At {t:.1f} s "{o.id}" goes off the edge of the screen', ('edge', o.id))
            if wide and star and b[0] < star[2] and b[2] > star[0] and b[1] < star[3] and b[3] > star[1] and o.kind != 'particles': say(Wn, f'At {t:.1f} s "{o.id}" is on top of the star', ('star', o.id))
            for q in tb:
                w = stage.width(q['text'].replace('*', ''), q['size']); r = (92, 90, 92 + w, 170) if pl != 'centre' else (960 - w / 2, 940, 960 + w / 2, 1020)
                if b[0] < r[2] and b[2] > r[0] and b[1] < r[3] and b[3] > r[1]: say(Wn, f'At {t:.1f} s "{o.id}" covers the title "{q["text"]}"', ('title', o.id))
            if o.kind in ('text', 'label'):
                for o2, b2 in L:
                    if o2 is not o and o2.kind in ('text', 'label', 'meter') and b[0] < b2[2] and b[2] > b2[0] and b[1] < b2[3] and b[3] > b2[1]: say(Wn, f'At {t:.1f} s the words "{o.id}" and "{o2.id}" overlap', tuple(sorted((o.id, o2.id))))
    if not quiet:
        print(f'{f.L.get("title")}: {f.dur:.1f} s, {len(f.lines)} lines, voice: {"yes" if f.has_voice else "not yet"}')
        for i, l in enumerate(f.lines): print(f'  {l["start"]:5.1f}-{l["end"]:5.1f}  {stage.L_(f, i)}')
        for e in E: print('MUST FIX:', e)
        for e in Wn: print('look at:', e)
        if not E and not Wn: print('No problems found.')
    return E
def sheet(ims, cols=3):
    ims = [cv2.resize(i, (640, 360), interpolation=cv2.INTER_AREA) for i in ims]
    while len(ims) % cols: ims.append(np.full((360, 640, 3), 255, ims[0].dtype))
    return np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])
def u8(a): return a.clip(0, 255).astype('u1')
def stills(f, d, times):
    if not times:
        times = sorted({round(min(t + .75, f.logo - .4), 2) for t, k, a in f.acts if any(q in a for q in ('show', 'move', 'title', 'through', 'camera'))} | {round(min(b['T'][-1] + .35, b['t1'] - .05), 2) for b in f.titles} | {round(f.logo + 2.2, 2)}); keep = []
        for t in times:
            if not keep or t - keep[-1] > .55: keep.append(t)
        times = keep if len(keep) <= 30 else [keep[int(i)] for i in np.linspace(0, len(keep) - 1, 30)]
    for q in os.listdir(d):
        if re.match(r'stills-\d+\.png$', q): os.remove(os.path.join(d, q))
    out = []
    for n in range(0, len(times), 9):
        ims = []
        for t in times[n:n + 9]: a = u8(f.draw(float(t))); a = np.ascontiguousarray(a); cv2.putText(a, f'{t:.1f}s', (40, 1050), 0, 1.3, (120, 130, 128), 3, cv2.LINE_AA); ims.append(a)
        p = os.path.join(d, f'stills-{n // 9 + 1}.png'); files.save(p, sheet(ims)[..., ::-1]); out.append(p)
    print('Pictures:', *out, sep='\n  ')
def part(f, k, n, out, draft):
    N = int(f.dur * 60); a, b = N * k // n, N * (k + 1) // n; st = 2 if draft else 1; a += a % st; ow, oh = (960, 540) if draft else (1920, 1080); rng = np.random.default_rng(k); cv2.setNumThreads(2)
    q = subprocess.Popen([voice.ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(60 // st), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast' if draft else 'medium', '-crf', '24' if draft else '16', '-aq-mode', '3', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-threads', '3', out], stdin=subprocess.PIPE)
    for i in range(a, b, st): im = f.draw(i / 60); im = cv2.resize(im, (ow, oh), interpolation=cv2.INTER_AREA) if draft else im; q.stdin.write(u8(im + rng.random((oh, ow, 1), 'f4')).tobytes()); print('.', end='', flush=True) if i % 60 < st else None
    q.stdin.close(); q.wait()
def script_of(d):
    """every word he says and every word on screen, in order"""
    L = json.load(open(os.path.join(d, 'lesson.json'), encoding='utf-8')); o = [L.get('title', '')]
    for l in L['lines']:
        o.append(l['say'])
        for a in l.get('do', []): o += [str(a[q]) for q in ('title', 'text', 'top', 'bottom', 'unit', 'x_label', 'y_label') if a.get(q)] + [str(m.get('text', '')) + str(m.get('under', '')) for m in a.get('marks', [])]
    return '\n'.join(re.sub(r'\s+', ' ', w).strip() for w in o)
def stamp(d): import hashlib; return hashlib.sha256(script_of(d).encode()).hexdigest()[:16]
def approve(d, words):
    if len(words.strip()) < 2: sys.exit('Give the exact words the teacher used to say yes.')
    json.dump({'approved_script': stamp(d), 'teacher_said': words.strip(), 'when': time.strftime('%Y-%m-%d %H:%M'), 'script': script_of(d).split('\n')}, open(os.path.join(d, 'approved.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('Approval saved for this exact script.')
def need_approval(d):
    """nothing is recorded or made until a teacher has said yes to these exact words"""
    p = os.path.join(d, 'approved.json')
    if not os.path.exists(p): sys.exit('STOP: the teacher has not approved this script. Show them every spoken line and every word on screen, and wait for their clear yes. Do not record a voice or make a video before that.')
    if json.load(open(p, encoding='utf-8')).get('approved_script') != stamp(d): sys.exit('STOP: words were changed after the teacher approved. Show them exactly what changed and wait for a new yes.')
def getvoice(d, url):
    need_approval(d)
    import urllib.parse
    h = urllib.parse.urlsplit(url); ok = h.scheme == 'https' and (h.hostname or '').endswith(('.elevenlabs.io', 'elevenlabsusercontent.com')) or h.hostname == 'storage.googleapis.com'
    if not ok: sys.exit('Only recordings from ElevenLabs can be downloaded here.')
    out = os.path.join(d, 'voice.mp3'); r = subprocess.run(['curl', '-fsSL', '--max-time', '60', '-o', out, url], capture_output=True, text=True)
    if r.returncode: sys.exit('The recording could not be downloaded (the link may have expired, ask for it again). ' + r.stderr.strip()[:200])
    n = len(voice.load(out)) / voice.SR; sys.exit('That link did not contain a recording.') if n < 1 else print(f'Saved voice.mp3, {n:.1f} s')
def align(p):
    """match each script line to the speech between the longest silences, then share the time by word length"""
    d = os.path.dirname(os.path.abspath(p)); L = json.load(open(p, encoding='utf-8'))['lines']; S = [re.sub(r'\[[^\]]*\]', '', l['say']).split() for l in L]; x = voice.load(os.path.join(d, 'voice.mp3')); r = voice.rms(x); on = r > max(np.percentile(r, 92) * .06, 1e-4); i = np.where(on)[0]; a0, b0 = i[0], i[-1]; q = []; j = a0
    while j < b0:
        if not on[j]:
            k = j
            while not on[k]: k += 1
            if k - j >= 12: q.append((j, k))
            j = k
        j += 1
    wt = lambda w: .08 + .048 * len(stage.norm(w)) + (.10 if w[-1:] in ',;:' else .16 if w[-1:] in '.?!' else 0); T = [sum(map(wt, s)) for s in S]; tot = sum(T); cut = []; c = 0; last = a0
    for n, v in enumerate(T[:-1]):
        c += v; e = a0 + (b0 - a0) * c / tot; f = [g for g in q if g[0] > last]
        if not f: sys.exit('Could not hear a pause between every line. Record it again with a short pause after each line.')
        g = max(f, key=lambda g: min(g[1] - g[0], 60) / 60 - abs((g[0] + g[1]) / 2 - e) / 170); cut.append(g); last = g[1]
    B = [a0] + [g[1] for g in cut]; Z = [g[0] for g in cut] + [b0]; out = []
    for s, a, b in zip(S, B, Z):
        t = a / 100; k = (b - a) / 100 / sum(map(wt, s))
        for w in s: e = t + wt(w) * k; out.append(f'{w} {t:.2f} {e - .03 * k:.2f}'); t = e
    open(os.path.join(d, 'words.txt'), 'w', encoding='utf-8').write('\n'.join(out)); print(f'Wrote words.txt: {len(out)} words over {b0 / 100:.1f} s. These timings are estimates, so check the preview.')
def render(p, draft):
    need_approval(os.path.dirname(os.path.abspath(p)))
    f = stage.Film(p); d = os.path.dirname(os.path.abspath(p))
    if check(f): sys.exit('Fix these first, nothing was rendered.')
    name = os.path.basename(d); tmp = os.path.join(DATA, 'work-' + os.path.basename(d)); os.makedirs(tmp, exist_ok=True); vd = d if draft else os.path.join(ROOT, 'videos'); os.makedirs(vd, exist_ok=True); out = os.path.join(vd, name + ('-preview' if draft else '') + '.mp4'); n = max(min((os.cpu_count() or 4) // 2, 4), 1); t0 = time.time()
    P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '_part', p, str(k), str(n), os.path.join(tmp, f'{k}.mp4'), str(int(draft))]) for k in range(n)]; m = sound.mix(f, os.path.join(tmp, 'mix.wav')); bad = [q.wait() for q in P]; print()
    if any(bad): sys.exit('Rendering stopped with an error, see above.')
    open(os.path.join(tmp, 'list.txt'), 'w').write(''.join(f"file '{k}.mp4'\n" for k in range(n))); subprocess.run([voice.ffmpeg(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'list.txt'), '-i', os.path.join(tmp, 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', str(f.dur), out], check=True)
    for q in os.listdir(tmp): os.remove(os.path.join(tmp, q))
    os.rmdir(tmp); print(f'Done in {(time.time() - t0) / 60:.1f} minutes: {out}'); review(out, f.dur)
def review(p, dur=None):
    c = cv2.VideoCapture(p); fps = c.get(5); n = int(c.get(7)); d = n / fps; ims, blank = [], 0
    for t in np.linspace(.4, d - .2, 24): c.set(1, int(t * fps)); ok, a = c.read(); (ims.append(a) if ok else None); blank += (not ok) or a.std() < 1.5
    s = os.path.splitext(p)[0] + '-sheet.png'; files.save(s, sheet(ims, 4)); I, pk = sound.loud(p); print(f'{int(c.get(3))}x{int(c.get(4))}, {fps:.0f} frames a second, {d:.1f} s, loudness {I} LUFS, peak {pk} dB')
    ok = abs(I + 14.6) < 1.2 and pk < -.9 and (dur is None or abs(d - dur) < .1); print('File check:', 'good' if ok else 'PROBLEM: length, loudness or peak is off', '| contact sheet:', s)
if __name__ == '__main__':
    c, a = sys.argv[1], sys.argv[2:]
    if c == '_part': part(stage.Film(a[0]), int(a[1]), int(a[2]), a[3], a[4] == '1')
    elif c == 'check': sys.exit(1 if check(stage.Film(lesson(a[0]))) else 0)
    elif c == 'stills': p = lesson(a[0]); f = stage.Film(p); check(f); stills(f, os.path.dirname(os.path.abspath(p)), [float(v) for v in a[1:]])
    elif c in ('preview', 'render'): render(lesson(a[0]), c == 'preview')
    elif c == 'review': review(a[0])
    elif c == 'voice': getvoice(os.path.dirname(os.path.abspath(lesson(a[0]))), a[1])
    elif c == 'moves':
        p = lesson(a[0]); d = os.path.dirname(os.path.abspath(p))
        if a[1:] == ['new']: moves.again(d)
        f = stage.Film(p); W = lambda t: ' '.join(w for w, x, y in f.W if t - .35 < y and x < t + .9) or '(silent)'; [print(f'  {h:5.1f} s  {n:14} {moves.every()[n]["does"]}, on "{W(h)}"') for q, h, n, k in getattr(f, 'story', [])]; print(f'{len({n for *_, n, k in f.story})} different moves' if getattr(f, 'story', None) else 'This lesson has its moves written out by hand.')
    elif c == 'film': import newmove; newmove.request(a[0], ' '.join(a[1:]))
    elif c == 'addmove': import newmove; newmove.add(a[0], a[1], a[2] if len(a) > 2 else '', a[3] if len(a) > 3 else '', a[4:])
    elif c == 'approve': approve(os.path.dirname(os.path.abspath(lesson(a[0]))), ' '.join(a[1:]))
    elif c == 'approved': need_approval(os.path.dirname(os.path.abspath(lesson(a[0])))); print('Approved.')
    elif c == 'align': align(lesson(a[0]))
    elif c == 'catalogue':                                                  # pictures of every shape and drawing
        import models; f = stage.Film.__new__(stage.Film); f.things = []; f._bg = {}; f.world = []; f.through = []; out = a[0] if a else '.'; names = a[1:] or sorted(models.M); tiles = []
        for n in names:
            big = np.full((1080, 1920, 3), stage.WORLDS['calm'], 'f4'); o = stage.Thing('x', dict(kind='model', model=n, at=[720, 540], size=760, enter='cut'), 0); f.thing(big, o, 5., lambda p: np.asarray(p, float), 1.); stage.words(big, n.replace('_', ' '), 720, 1050, 66); tiles.append(u8(cv2.resize(big[:, :1440], (480, 360), interpolation=cv2.INTER_AREA)))
        for q in range(0, len(tiles), 20): T = tiles[q:q + 20]; T += [np.full((360, 480, 3), 255, 'u1')] * (-len(T) % 5); files.save(os.path.join(out, f'catalogue-{q // 20 + 1}.png'), np.vstack([np.hstack(T[i:i + 5]) for i in range(0, len(T), 5)])[..., ::-1])
        print(len(names), 'drawings')
    else: sys.exit(__doc__)
