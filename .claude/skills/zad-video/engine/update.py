"""Get the newest kit from GitHub. Replaces only the kit's own files. Lessons and videos people made are never touched."""
import os, sys, shutil, subprocess, tarfile
REPO = 'YAFAR-Playz/zad-video-kit'
OWN = ['.claude/skills/zad-video', '.claude/settings.json', 'design-system', 'lessons/examples', 'CLAUDE.md', 'MASTER PROMPT.md', 'START HERE.html', 'README.md', 'NOTICE.md', 'VERSION']
def get(url, out, wait): return subprocess.run(['curl', '-fsSL', '--connect-timeout', '6', '--max-time', str(wait), '-o', out, url], capture_output=True).returncode == 0
def parse(p):
    a = open(p, encoding='utf-8').read().strip().split('\n', 1); return a[0].strip(), (a[1].strip() if len(a) > 1 else '')
def num(v): return tuple(int(x) for x in v.split('.'))
def mine(root):
    p = os.path.join(root, 'VERSION'); return parse(p)[0] if os.path.exists(p) else '0'
def look(root, data):
    """the newer version and what changed, or None"""
    os.makedirs(data, exist_ok=True); p = os.path.join(data, 'newest.txt'); base = os.environ.get('ZAD_KIT_VERSION_URL') or f'https://raw.githubusercontent.com/{REPO}/main/VERSION'
    if not get(base, p, 10): return 'offline'
    try: v, note = parse(p); return (v, note) if num(v) > num(mine(root)) else None
    except ValueError: return 'offline'
def update(root, data):
    if os.path.exists(os.path.join(root, '.git')): sys.exit('This is the maintainer copy. Change it here and push it to GitHub instead.')
    n = look(root, data)
    if n == 'offline': sys.exit('Could not reach GitHub. Nothing was changed.')
    if n is None: print(f'Already the newest version ({mine(root)}).'); return
    tmp = os.path.join(data, 'update'); shutil.rmtree(tmp, ignore_errors=True); new, old = os.path.join(tmp, 'new'), os.path.join(tmp, 'old'); os.makedirs(new); os.makedirs(old); z = os.path.join(tmp, 'kit.tar.gz')
    if not get(os.environ.get('ZAD_KIT_URL') or f'https://github.com/{REPO}/archive/refs/heads/main.tar.gz', z, 300): sys.exit('The download did not finish. Nothing was changed.')
    try:
        with tarfile.open(z) as t:
            for m in t.getmembers():
                q = m.name.split('/')[1:]                                       # GitHub puts everything in one top folder
                if not m.isfile() or not q or '..' in q or any('\\' in x or ':' in x for x in q): continue      # plain files only, inside the kit only
                o = os.path.join(new, *q); os.makedirs(os.path.dirname(o), exist_ok=True)
                with t.extractfile(m) as a, open(o, 'wb') as b: shutil.copyfileobj(a, b)
    except (tarfile.TarError, EOFError, OSError): sys.exit('The download was cut short. Nothing was changed. Try again in a few minutes.')
    miss = [p for p in OWN if not os.path.exists(os.path.join(new, *p.split('/')))]
    if miss or parse(os.path.join(new, 'VERSION'))[0] != n[0]: sys.exit('The download was not complete. Nothing was changed. Try again in a few minutes.')
    done = []
    try:
        for p in OWN:
            a, b, k = (os.path.join(r, *p.split('/')) for r in (new, root, old)); os.makedirs(os.path.dirname(k), exist_ok=True); os.makedirs(os.path.dirname(b), exist_ok=True); done.append((b, k))
            if os.path.exists(b): shutil.move(b, k)
            shutil.move(a, b)
    except OSError as e:
        for b, k in reversed(done):                                         # put everything back the way it was
            if os.path.exists(k):
                if os.path.isdir(b): shutil.rmtree(b, ignore_errors=True)
                elif os.path.exists(b): os.remove(b)
                shutil.move(k, b)
        sys.exit(f'The update could not finish, so the old version was put back. ({e})')
    shutil.rmtree(tmp, ignore_errors=True); print(f'Updated to version {n[0]}. {n[1]}\nLessons and videos were not touched. Now run ready, and setup if it says not installed. That also makes /zad-video work in every session.')
