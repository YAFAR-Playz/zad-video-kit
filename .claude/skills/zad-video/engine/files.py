"""Reading and saving pictures safely: works with any language in folder names, and waits if iCloud or OneDrive is still fetching a file."""
import time, numpy as np, cv2
def read(path):
    for i in range(20):
        try:
            with open(path, 'rb') as f: b = f.read()
            im = cv2.imdecode(np.frombuffer(b, 'u1'), cv2.IMREAD_UNCHANGED) if b else None
            if im is not None: return im
        except OSError as e:
            if isinstance(e, FileNotFoundError): raise
        time.sleep(.5)
    raise SystemExit(f'Could not read {path}. If this folder is in iCloud or OneDrive, wait for it to finish syncing and try again.')
def fetch(path):
    """make sure the whole file is on this computer before a video reader opens it"""
    for i in range(20):
        try:
            with open(path, 'rb') as f:
                while f.read(1 << 20): pass
            return path
        except OSError as e:
            if isinstance(e, FileNotFoundError): raise
        time.sleep(.5)
    raise SystemExit(f'Could not read {path}. If this folder is in iCloud or OneDrive, wait for it to finish syncing and try again.')
def save(path, im):
    ok, b = cv2.imencode('.png', im)
    with open(path, 'wb') as f: f.write(b.tobytes())
