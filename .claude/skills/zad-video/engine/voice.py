"""The narration: load it, find the quiet gaps between lines, and measure how loud it is for his mouth."""
import numpy as np, subprocess
SR = 48000
def ffmpeg():
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def load(p): return np.frombuffer(subprocess.run([ffmpeg(), '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
def rms(x, h=480): n = len(x) // h; return np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12)
def quiet(x, a, b):
    """the calmest moment between two words"""
    if b - a < .04: return (a + b) / 2
    e = np.convolve(rms(x), np.ones(5) / 5, 'same'); i, j = int(a * 100), max(int(b * 100), int(a * 100) + 2); return (i + int(np.argmin(e[i:j])) + .5) / 100
def track(x, lines, dur):
    e = rms(x); e = e / np.percentile(e, 95); o = np.zeros(int(dur * 100) + 200, 'f4')
    for l in lines: a, b = (int(v * 100) for v in l['cut']); s = int(l['at'] * 100); q = e[a:b]; o[s:s + len(q)] = q[:max(len(o) - s, 0)]
    return o
