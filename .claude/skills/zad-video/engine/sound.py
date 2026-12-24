"""Original music and effects made from sines and noise, following the lesson, plus the narration. Writes a finished mix."""
import numpy as np, subprocess, re, os
import voice
SR = 48000; B = .5
def T(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(7)
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, f): X = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (w / f) ** 4), len(x))
def hp(x, f): return x - lp(x, f)
def mallet(m, d=1.1, br=1.): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-4.2 * t) + br * .32 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-16 * t) + .12 * br * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-40 * t)) * np.minimum(t / .002, 1)
def bell(m, d=2.6): t = T(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-k * t) for r, a, k in ((1, 1, 1.7), (2.76, .4, 3), (5.4, .2, 6))) * np.minimum(t / .003, 1)
def pad(ms, d, br=1.):
    t = T(d); x = sum(sum(np.sin(2 * np.pi * hz(m + det) * h * t + h * m) / h ** (2.3 / br) for h in range(1, 7)) for m in ms for det in (-.06, .05)); return x * np.minimum(t / .35, 1) * np.minimum((d - t) / .5, 1).clip(0) / len(ms)
def bass(m, d=.45): t = T(d); f = hz(m); return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t))) * np.exp(-3.2 * t) * np.minimum(t / .004, 1) * np.minimum((d - t) / .03, 1)
def kick(): t = T(.32); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-26 * t)))) * np.exp(-11 * t)
def snap(): t = T(.16); return hp(lp(noise(.16), 5200), 1100) * np.exp(-34 * t) * .9
def hat(d=.05): return hp(noise(d), 6500) * np.exp(-70 * T(d)) * .5
def sweep(d, f0, f1):
    x = noise(d); t = T(d) / d; n = 20; y = np.zeros(len(x))
    for i in range(n): f = f0 * (f1 / f0) ** (i / n); y += hp(lp(x, f), f * .45) * np.exp(-((t * n - i - .5)) ** 2)
    return y * np.sin(np.pi * t) ** 1.4
def thunk(p=1.): t = T(.3); return np.sin(2 * np.pi * (95 * p * t + 7 * (1 - np.exp(-40 * t)))) * np.exp(-17 * t) + .25 * lp(noise(.3), 1800) * np.exp(-70 * t)
def click(p=1.): t = T(.12); return (np.sin(2 * np.pi * 1900 * p * t) * .5 + hp(noise(.12), 2500) * .5) * np.exp(-60 * t)
def popn(p=1.): t = T(.12); return np.sin(2 * np.pi * np.cumsum(p * (420 + 900 * t / .12)) / SR) * np.exp(-26 * t)
def boing(p=1.): t = T(.42); return np.sin(2 * np.pi * np.cumsum(p * (190 + 130 * np.exp(-6 * t) * np.cos(2 * np.pi * 11 * t))) / SR) * np.exp(-8 * t) * np.minimum(t / .003, 1)
def bend(): t = T(1.3); return (np.sin(2 * np.pi * np.cumsum(62 + 26 * np.sin(2 * np.pi * 3.1 * t) * t) / SR) + .5 * lp(noise(1.3), 420)) * np.sin(np.pi * t / 1.3)
def climb(d): t = T(max(d, .3)); return np.sin(2 * np.pi * np.cumsum(330 * 2 ** (1.3 * (t / t[-1]) ** 1.6)) / SR) * np.minimum(t / .1, 1) * np.minimum((t[-1] - t) / .08, 1).clip(0) * .5
EFFECTS = 'pop thunk whoosh dive boing ding wrong bend climb strike draw hop click'.split()
def mix(film, out):
    D = film.dur; N = int(D * SR)
    def buf(): return np.zeros((N, 2))
    def add(b, x, t, g=1., pan=0.):
        i = int(t * SR); j = max(-i, 0); i = max(i, 0); x = np.asarray(x)[j:j + max(N - i, 0)]; b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414; b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414
    mus, dr, fx, vo = buf(), buf(), buf(), buf(); happy = [(48, (60, 64, 67, 71)), (45, (60, 64, 67, 69)), (41, (60, 65, 69, 72)), (43, (59, 62, 67, 71))]; seq = [0, 2, 1, 3, 2, 1, 3, 2]
    first = film.lines[0]['start']; end = film.logo - .9; hook = [t for t, k, *_ in film.sound if t < first]; add(mus, pad((48, 60, 67), max(first, .8) + .4), 0, .2)
    for i, m in enumerate((67, 72, 76, 79, 84)): add(mus, mallet(m), .18 + i * .125, .24, -.4 + .2 * i)
    marks = [(a, n) for a, n in film.wname] + [(end, 'stop')]; marks = [(max(a, max(first - .1, 0)), n) for a, n in marks]; bar = 0
    for (a, n), (b, _) in zip(marks, marks[1:]):
        if b - a < .3 or a >= end: continue
        t, i0 = a, 0
        while t < b - .05:
            i = i0 % 8; L = .25 + .55 * (t / max(end, 1)) ** 1.5
            if n == 'hot':
                r, ch = ((29, (53, 56, 60, 67)), (25, (49, 56, 60, 65)))[(i0 // 10) % 2]
                if i0 % 10 == 0: d = min(2.8, b - t + .3); add(mus, pad(ch, d, 1.25) * (1 + .35 * np.sin(2 * np.pi * 6 * T(d))), t, .22); add(dr, kick(), t, .8)
                add(mus, bass(r + 12, .2), t, .26); add(dr, hat(.03), t, .4)
            elif n == 'cold':
                if i0 % 6 == 0: ch = ((62, 69, 74), (60, 67, 74))[(i0 // 6) % 2]; add(mus, pad([c - 12 for c in ch], min(1.9, b - t + .3), .8), t, .17); [add(mus, bell(c + 12), t + .25 * q, .10, .5 * (q - 1)) for q, c in enumerate(ch)]
            else:
                root, ch = happy[(i0 // 8) % 4]
                if i == 0: add(mus, pad(ch, min(2.3, b - t + .3)), t, .16 + .05 * L)
                if i in (0, 3, 6): add(mus, bass(root - 12 if root > 44 else root, .42), t, .34 + .10 * L)
                if i % 2 == 0 or L > .4 or i == 3: add(mus, mallet(ch[seq[i]] + 12, .9), t, .17 + .07 * L, .35 * (-1) ** i)
                if i % 4 == 0: add(dr, kick(), t, .55 + .15 * L)
                if i == 4: add(dr, snap(), t, .5)
                if i % 2 == 1: add(dr, hat(), t, .35 + .3 * L, .2)
                if L > .6: add(dr, hat(.03), t + .125, .3 * L, -.2)
            t += .25; i0 += 1
    add(mus, pad((48, 55, 60, 64, 67), 1.6), end, .22); add(mus, bass(36, .8), end, .45); [add(mus, mallet(m, .8), film.logo + .07 + .125 * i, .16, -.3 + .3 * i) for i, m in enumerate((67, 72, 74))]
    c = film.logo + .9; add(mus, pad((48, 55, 64, 67, 74), 2.5), c, .26); add(mus, bass(36, 1.2), c, .5); add(dr, kick(), c, .8); [add(mus, bell(m, 2.4), c + .08 * i, .13, -.4 + .27 * i) for i, m in enumerate((79, 84, 88, 91))]
    pan = lambda x: float(np.clip((x - 960) / 960, -1, 1) * .7); last = {}
    for k, s in enumerate(sorted(film.sound, key=lambda s: s[0])):
        t, n, x = s[:3]
        if t - last.get(n, -9) < .05: continue
        last[n] = t; p = pan(x); v = 1 + .05 * (k % 5)
        if n == 'pop': add(fx, popn(v), t, .30, p)
        elif n == 'thunk': add(fx, thunk(v), t, .58, p); add(fx, click(v), t, .13, p)
        elif n == 'whoosh': add(fx, sweep(.38, 900, 3000), t, .22, p)
        elif n == 'dive': add(fx, sweep(.8, 300, 2600), t, .85); add(fx, thunk(.6), t + .34, .5)
        elif n in ('boing', 'wrong'): add(fx, boing(.75), t, .5, p); add(fx, thunk(.8), t, .3, p)
        elif n == 'ding': add(fx, bell(88, 1.4), t, .16, p)
        elif n == 'bend': add(fx, bend(), t, .42, p)
        elif n == 'climb': add(fx, climb(s[3]), t, .10, .2)
        elif n == 'strike': add(fx, sweep(.2, 1500, 3500), t, .3, p); add(fx, click(.7), t + .04, .35, p)
        elif n == 'draw': add(fx, sweep(.5, 700, 2400), t, .16, p)
        elif n == 'hop': add(fx, popn(.6), t, .16, p)
        elif n == 'click': add(fx, click(), t, .3, p)
    L = film.logo; add(fx, sweep(.85, 700, 3000), L, .34, .3); add(fx, thunk(1.1), L + .85, .45, .3); [add(fx, popn(1.2 + .15 * i), L + .95 + .07 * i, .16, .3) for i in range(3)]
    irs = [lp(hp(noise(1.3) * np.exp(-4.6 * T(1.3)), 250), 5200) for _ in 'LR']; n = 1 << int(np.ceil(np.log2(N + len(irs[0]))))
    def room(b, w):
        o = b.copy()
        for q in (0, 1): y = np.fft.irfft(np.fft.rfft(b[:, q], n) * np.fft.rfft(irs[q], n), n)[:N]; o[:, q] += y * w * np.sqrt((b[:, q] ** 2).mean() / ((y ** 2).mean() + 1e-12))
        return o
    mus, fx, dr = room(mus, .5), room(fx, .22), room(dr, .12); sp = np.zeros((N, 1))
    if film.has_voice:
        x = voice.load(film.voice_path).astype('f8')
        for l in film.lines: a, b = l['cut']; q = x[int(a * SR):int(b * SR)].copy(); f = min(int(.012 * SR), len(q) // 2); q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f); add(vo, q, l['at'])
        e = np.sqrt(np.convolve((vo ** 2).mean(1), np.ones(4800) / 4800, 'same')); lev = np.percentile(e[e > e.max() * .05], 60); vo *= np.clip((lev / np.maximum(e, lev * .35)) ** .35, .7, 1.45)[:, None] * (.125 / lev); sp = np.clip(e / (lev * .4), 0, 1); k = int(.16 * SR); sp = np.convolve(np.convolve(sp, np.ones(k) / k, 'same'), np.ones(k) / k, 'same')[:, None]
    nm = lambda b, r: b * r / np.sqrt((b ** 2).mean() + 1e-12); mus, dr, fx = nm(mus, .060), nm(dr, .034), nm(fx, .034); m = vo + fx * (1 - .30 * sp) + (mus + dr) * (1 - .52 * sp); m *= np.clip((D - .05 - np.arange(N) / SR) / 1.0, 0, 1)[:, None] ** 1.5
    raw = out + '.raw.wav'; ff = voice.ffmpeg(); subprocess.run([ff, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', raw], input=m.astype('f4').tobytes(), check=True); g = 0.
    for i in range(3):
        g += -14.6 - loud(raw if i == 0 else out)[0]; subprocess.run([ff, '-v', 'error', '-y', '-i', raw, '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000', '-c:a', 'pcm_s24le', out], check=True)
    os.remove(raw); return loud(out)
def loud(p):
    o = subprocess.run([voice.ffmpeg(), '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=framelog=quiet:peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='ignore').stderr
    return float(re.findall(r'I:\s+(-?[\d.]+)', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+)', o)[-1])
