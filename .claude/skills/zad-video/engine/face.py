"""His face: smooth skin where a mouth was, and the axes everything on it is measured in."""
import cv2, numpy as np
def fill(img, m, bad=None):
    """smooth skin across the hole: solved on a small copy, so it joins its surroundings without a seam"""
    o = img.astype('f4'); M = m > 0; ys, xs = np.where(M); y0, y1, x0, x1 = ys.min() - 3, ys.max() + 4, xs.min() - 3, xs.max() + 4; p = o[y0:y1, x0:x1].copy(); q = M[y0:y1, x0:x1]; q = q if bad is None else q | bad[y0:y1, x0:x1]; p[q] = p[~q].mean(0)
    for s in (8, 4, 2, 1):
        h, w = p.shape[:2]; a = cv2.resize(p, (max(w // s, 4), max(h // s, 4)), interpolation=cv2.INTER_AREA); k = cv2.resize(q.astype('f4'), a.shape[1::-1], interpolation=cv2.INTER_AREA) > 0
        for _ in range(220 if s > 1 else 60): z = (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 4; a[k] = z[k]
        u = cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR) if s > 1 else a; p[q] = u[q]
    o[y0:y1, x0:x1] = p; return o
def frame_of(e, shape):
    """the face's own axes: origin between the eyes, x across, y down; unit = front-view pixels"""
    a, b = np.array(e[:2]), np.array(e[2:]); d = b - a; t = np.arctan2(d[1], d[0]); w = np.hypot(*d) / 105.; o = (a + b) / 2; c, s = np.cos(t), np.sin(t); return np.float32([[c * w, -s, o[0]], [s * w, c, o[1]]])
