"""A special move, filmed by Gemini from the star's own picture: writes the request, then cleans the clip and adds it to the kit.
Team moves live in the "star moves" folder, which updates never touch."""
import json, os, re, shutil, subprocess, cv2, numpy as np
import files, moves, voice
from face import fill, frame_of
ASK = """Animate this exact character as a friendly 3D animated teacher. Use this image as the first frame. Locked camera, no zoom, no pan, no cuts, his whole body always in frame with empty space above his headphones. The background stays completely flat solid blue the whole time, with no shadow and no floor. He faces the camera and his feet stay planted. {what}, and then he returns exactly to the starting pose with open arms. Smooth, natural, weighty character animation. His mouth never shows teeth, only a dark inside and a pink tongue, and his hands never cover his mouth. When he blinks, his eyes close fully and quickly. His shape, colours, headphones, hands with three fingers and a thumb, and orange shoes never change. No text, no music, no extra lines or effects around him."""
def name_ok(n):
    n = re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')
    if not n or n in moves.MOVES or n in moves.GEST: raise SystemExit('Give this move a short new name, for example "umbrella".')
    return n
def request(name, what):
    n = name_ok(name); what = what.strip().rstrip('.')
    if len(what) < 8: raise SystemExit('Say what he does, for example: "He opens a small yellow umbrella and looks up at the rain".')
    os.makedirs(moves.OWN, exist_ok=True); p = moves.OWN + 'first picture.jpeg'; shutil.copyfile(moves.MV + 'first-picture.jpeg', p); print('Picture to attach:', p, '\nMove name:', n, '\n\nRequest for Gemini:\n' + ASK.format(what=what[0].upper() + what[1:]))
def blobs(f):
    """dark round things that could be a pupil"""
    s = f.astype(int); b, g, r = s[..., 0], s[..., 1], s[..., 2]; m = ((s.max(-1) < 75) & (r >= b - 4) & (g < 62)).astype('u1'); n, l, st, c = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3))))
    return [(c[i][0], c[i][1]) for i in range(1, n) if st[i][4] > 380 and st[i][3] > 40 and 12 < st[i][2] < 48]
def step(g0, g1, e):
    """how the face moved between two frames, from fine detail around it (blinks and gestures are outvoted)"""
    c = np.array(e).reshape(2, 2); o = c.mean(0); w = max(np.hypot(*(c[1] - c[0])), 60); m = np.zeros(g0.shape, 'u1'); cv2.ellipse(m, (int(o[0]), int(o[1] - .3 * w)), (int(1.5 * w), int(1.2 * w)), 0, 0, 360, 255, -1)
    for p in c: cv2.circle(m, (int(p[0]), int(p[1])), int(.36 * w), 0, -1)
    p = cv2.goodFeaturesToTrack(g0, 160, .004, 4, mask=m)
    if p is None or len(p) < 6: return np.float64([[1, 0, 0], [0, 1, 0]])
    q, ok, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p, None, winSize=(31, 31), maxLevel=4); ok = ok[:, 0] > 0
    A = cv2.estimateAffinePartial2D(p[ok], q[ok], ransacReprojThreshold=2.5)[0] if ok.sum() > 5 else None
    return A if A is not None and .85 < np.hypot(A[0, 0], A[0, 1]) < 1.18 else np.float64([[1, 0, 0], [0, 1, 0]])
def track(F):
    """eye centres in every frame: seen where the eyes are open, carried by the face's own movement where they are not"""
    G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]; mv = lambda A, e: (np.array(e).reshape(2, 2) @ A[:, :2].T + A[:, 2]).ravel(); e = np.array([586., 291, 691, 291]); T = []; ok = []
    for k, f in enumerate(F):
        if k: e = mv(step(G[k - 1], G[k], e), e)
        B = blobs(f); best = None                                               # both eyes must have moved together: a mouth or a brow never fits that
        for p in B:
            for q in B:
                if not 28 < q[0] - p[0] < 135 or abs(q[1] - p[1]) > 45: continue
                u, v = np.array(p) - e[:2], np.array(q) - e[2:]; far = np.hypot(*(u + v)) / 2; apart = np.hypot(*(u - v))
                front = 98 < q[0] - p[0] < 114 and abs(q[1] - p[1]) < 14                     # a plain front view of both eyes is trusted even after drifting
                if far < 75 and (apart < 16 or front) and (best is None or far + 3 * apart < best[0]): best = (far + 3 * apart, p, q)
        if best: e = np.array([*best[1], *best[2]], float)
        ok.append(best is not None)
        T.append(e.copy())
    T = np.array(T); seen = np.flatnonzero(ok)
    for a, b in zip(seen, seen[1:]):                                              # a gap is closed from both ends, so it never jumps when the eyes open again
        if b - a > 1:
            q = mv(step(G[b - 1], G[b], T[b - 1]), T[b - 1]); T[a + 1:b] += (T[b] - q) * (np.arange(1, b - a) / (b - a))[:, None]
    return T, ok
def tidy(f, over=26):
    """loose marks floating beside him (shiver lines) go back to plain blue"""
    q = f.astype(int); bg = np.median(np.concatenate([q[:40, :40].reshape(-1, 3), q[:40, -40:].reshape(-1, 3)]), 0); on = (np.abs(q - bg).sum(-1) > over).astype('u1')
    _, l, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(on, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (13, 13)))); him = cv2.dilate((l == 1 + int(np.argmax(st[1:, 4]))).astype('u1'), np.ones((5, 5))) > 0
    n, l, st, _ = cv2.connectedComponentsWithStats((on > 0).astype('u1') * (~him).astype('u1')); bits = np.isin(l, [i for i in range(1, n) if 6 < st[i][4] < 3000 and np.median(q[l == i][:, 0]) > 150 and q[l == i][:, 2].max() > 60])   # pale lines only: fingers are green, a monocle is gold
    if not bits.any(): return f
    f = f.copy(); f[(cv2.dilate(bits.astype('u1'), np.ones((9, 9))) > 0) & ~him] = bg; return f
def add(name, clip, does, words, gest):
    """checks it is really him, wipes the generated mouth (his own is put back when he speaks), finds when the move reads"""
    n = name_ok(name); files.fetch(clip); v = cv2.VideoCapture(clip); fps = v.get(5) or 24; F = []
    while len(F) < 600:
        ok, f = v.read()
        if not ok: break
        F.append(f if f.shape[:2] == (720, 1280) else cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA) if abs(f.shape[1] / f.shape[0] - 16 / 9) < .02 else None)
        if F[-1] is None: raise SystemExit('The clip must be wide (landscape), like the picture. Ask Gemini again with a wide video.')
    if len(F) < 48: raise SystemExit('That file is not a video, or it is shorter than two seconds.')
    F = [F[min(int(round(i * fps / 24)), len(F) - 1)] for i in range(min(int(len(F) * 24 / fps), 240))]; ref = cv2.resize(files.read(moves.MV + 'first-picture.jpeg'), (1280, 720), interpolation=cv2.INTER_AREA).astype(int)
    if np.abs(F[0].astype(int) - ref).mean() > 12: raise SystemExit('The clip does not start from his picture, so he would not look the same. Ask Gemini again with the picture attached and used as the first frame.')
    F = [tidy(tidy(f), 90) for f in F]
    T, have = track(F)
    K = np.array([1, 2, 1.]) / 4; T = np.stack([np.convolve(np.pad(T[:, k], 1, 'edge'), K, 'valid') for k in range(4)], 1)
    side = []                                                                    # while turned, the mouth sits off the middle: measured from the generated mouth
    for f, e in zip(F, T):
        M = frame_of(e, f.shape); s = f.astype(int); b, g, r = s[..., 0], s[..., 1], s[..., 2]; pk = (((r > g + 12) & (r > b)) | (s.max(-1) < 70)).astype('u1'); P = cv2.warpAffine(pk, M, (150, 90), flags=cv2.WARP_INVERSE_MAP) if False else cv2.warpAffine(pk, np.float32(M @ np.array([[1, 0, -75], [0, 1, 26], [0, 0, 1.]])), (150, 60), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_NEAREST)
        P[:, :18] = P[:, -18:] = 0; ys, xs = np.where(P[8:] > 0); side.append((np.median(xs) - 75, np.min(ys) + 34) if len(xs) > 60 else (np.nan, np.nan))
    S = np.array(side); ix = np.arange(len(S)); good = np.isfinite(S[:, 0]); S = np.stack([np.interp(ix, ix[good], S[good, k]) for k in (0, 1)], 1); G = np.exp(-np.linspace(-2, 2, 13) ** 2); G /= G.sum(); S = np.stack([np.convolve(np.pad(S[:, k], 6, 'edge'), G, 'valid') for k in (0, 1)], 1)
    if sum(have) < .5 * len(F): raise SystemExit('His face could not be followed: he turns away or covers it for too long. Ask Gemini again and say that he keeps facing the camera.')
    os.makedirs(moves.OWN, exist_ok=True); p = subprocess.Popen([voice.ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1280x720', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-g', '24', '-pix_fmt', 'yuv420p', moves.OWN + n + '.mp4'], stdin=subprocess.PIPE); C = []; B = []
    for i, (f, e) in enumerate(zip(F, T)):
        M = frame_of(e, f.shape); I = cv2.invertAffineTransform(M); yy, xx = np.mgrid[0:720, 0:1280].astype('f4'); fx, fy = I[0, 0] * xx + I[0, 1] * yy + I[0, 2], I[1, 0] * xx + I[1, 1] * yy + I[1, 2]; s = f.astype(int)
        m = (np.abs((fx - S[i, 0]) / 53) ** 4 + np.abs((fy - 61) / 40) ** 4 < 1) & (((np.abs(fx) - 53) / 32) ** 2 + (fy / 36) ** 2 > 1); gold = (s[..., 2] > 130) & (s[..., 1] > 90) & (s[..., 0] < 110) & (s[..., 1] - s[..., 0] > 35) & (s[..., 2] - s[..., 1] < 90)
        cup = (s[..., 2] > 190) & (s[..., 1] > 165) & (s[..., 0] > 130) & (fy < 44); blue = s[..., 0] - np.maximum(s[..., 1], s[..., 2]) > 20; gn, gl, gs, _ = cv2.connectedComponentsWithStats(cv2.dilate(gold.astype('u1'), np.ones((5, 5)))); ring = np.isin(gl, [j for j in range(1, gn) if gs[j][2] > 38 and gs[j][3] > 38 and gs[j][4] < .7 * gs[j][2] * gs[j][3]])   # a monocle: big, thin and hollow
        odd = ((s[..., 1] < s[..., 2] + 14) | (s[..., 1] < 58)) & (s[..., 0] - s[..., 2] < 60) & ~ring; nn, ll, ss, cc = cv2.connectedComponentsWithStats(odd.astype('u1')); hit = np.unique(ll[odd & (np.abs(fx - S[i, 0]) < 40) & (fy > 36) & (fy < 84)])
        hit = [h for h in hit if h and ss[h][4] < 5200 and 26 < I[1, 0] * cc[h][0] + I[1, 1] * cc[h][1] + I[1, 2] < 95]; real = np.isin(ll, hit) & (fy > 14) & (((np.abs(fx) - 53) / 23) ** 2 + (fy / 29) ** 2 > 1); m = m | (cv2.dilate(real.astype('u1'), np.ones((9, 9))) > 0)
        no, lab, st, _ = cv2.connectedComponentsWithStats(gold.astype('u1')); out = np.unique(lab[gold & ~m])                          # real gold carries on outside the mouth, a warm bit of tongue does not
        gold = (np.isin(lab, out[out > 0]) | ring) & gold; other = cv2.dilate((gold | blue | cup).astype('u1'), np.ones((7, 7))) > 0; m = (m & ~(cv2.dilate((gold | blue).astype('u1'), np.ones((5, 5))) > 0)).astype('u1')
        g = np.where(m[..., None] > 0, fill(f, m, other), f).clip(0, 255).astype('u1'); p.stdin.write(g.tobytes()); C.append(cv2.resize(g, (320, 180), interpolation=cv2.INTER_AREA)); q = g.astype('i2'); on = cv2.morphologyEx((q[..., 0] - np.maximum(q[..., 1], q[..., 2]) < 40).astype('u1'), cv2.MORPH_OPEN, np.ones((5, 5))); x = np.flatnonzero(on.any(0)); y = np.flatnonzero(on.any(1)); B.append([int(x[0]), int(y[0]), int(x[-1]), int(y[-1])])
    o = []
    for f, e in zip(F, T): o.append(max(((f[max(int(y) - 34, 0):int(y) + 34, max(int(x) - 6, 0):int(x) + 7].max(-1) < 85)).any(1).sum() for x, y in (e[:2], e[2:])))
    o = np.array(o); shut = np.convolve(o < .8 * np.median(o), [1, 1, 1], 'same') > 0                       # blinks, so they can stay quick
    p.stdin.close(); p.wait(); o = np.array([max(((f[max(int(y) - 34, 0):int(y) + 34, max(int(x) - 6, 0):int(x) + 7].max(-1) < 85)).any(1).sum() for x, y in (e[:2], e[2:])) for f, e in zip(F, T)]); shut = np.convolve(o < .8 * np.median(o), [1, 1, 1], 'same') > 0
    D = np.array([np.abs(c.astype(int) - C[0]).mean() for c in C]); D = np.convolve(np.pad(D, 3, 'edge'), np.ones(7) / 7, 'valid'); far = np.flatnonzero(D > .45 * D.max()); calm = D < .22 * D.max(); hit, hold = int(far[0]), int(far[-1])      # away from the starting pose = the move
    a = max([k for k in range(hit) if calm[k]], default=0); b = min([k for k in range(hold, len(C)) if calm[k]], default=len(C) - 1); w = [q.lower() for q in re.findall(r"[^\W_][\w']*", words)]; g = {q: 2 for q in gest if q in moves.GEST} or dict(show=1, open=1, rest=1)
    json.dump(dict(move=dict(f=[a, hit, hold, b], does=does or n, words=w, gest=g), shut=shut.astype(int).tolist(), eyes=T.round(2).tolist(), mouth=S.round(2).tolist(), box=B), open(moves.OWN + n + '.json', 'w', encoding='utf-8')); I = []
    for k in np.linspace(0, len(C) - 1, 20).astype(int): q = C[k].copy(); cv2.putText(q, str(k), (6, 18), 0, .55, (255, 255, 255), 2); I.append(q)
    files.save(moves.OWN + n + '.png', np.vstack([np.hstack(I[i:i + 5]) for i in range(0, 20, 5)])); print(f'Added "{n}". Use it with "star": "{n}". It reads from picture {hit} to {hold}. Look at this before using it:', moves.OWN + n + '.png')
