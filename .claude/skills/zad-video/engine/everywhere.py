"""Makes /zad-video work in every Claude Code session on this computer.
The kit stays in its own folder with everyone's lessons and videos. Claude's personal skills folder only gets a small link to it,
so an update of the kit is an update everywhere and nothing is stored twice."""
import os, sys, shutil
MARK = 'zad-video-kit link'
def spot(): return os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.join(os.path.expanduser('~'), '.claude'), 'skills', 'zad-video')
def target(d):
    """the kit folder this link points to; None when there is no link of ours"""
    try: return open(os.path.join(d, 'where.txt'), encoding='utf-8').read().split('\n')[1].strip() if MARK in open(os.path.join(d, 'where.txt'), encoding='utf-8').readline() else None
    except (OSError, IndexError): return None
def alive(root): return bool(root) and os.path.exists(os.path.join(root, '.claude', 'skills', 'zad-video', 'engine', 'kit.py'))
def rule(p):
    """a folder the way Claude's permission rules write it: //Users/me/... or //c/Users/me/..."""
    p = p.replace('\\', '/'); return '//' + p[0].lower() + p[2:] if p[1:2] == ':' else '/' + p
RUN = '''"""Starts the Zad video kit from any folder. The kit itself is in the folder named in where.txt."""
import os, sys, subprocess
root = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'where.txt'), encoding='utf-8').read().split('\\n')[1].strip()
kit = os.path.join(root, '.claude', 'skills', 'zad-video', 'engine', 'kit.py')
if not os.path.exists(kit): sys.exit(f'The kit folder is no longer at {root}. If it was moved, run "kit.py install" from the new place. If it was deleted, install the kit again from GitHub.')
sys.exit(subprocess.run([sys.executable, kit, *sys.argv[1:]]).returncode)
'''
def page(root, d):
    y = lambda t: t.replace("'", "''"); q = lambda p: p.replace('\\', '/'); py = 'py -3' if os.name == 'nt' else 'python3'; cmd = f'{py} "{q(d)}/kit.py"'; src = os.path.join(root, '.claude', 'skills', 'zad-video', 'SKILL.md'); about = next(l for l in open(src, encoding='utf-8').read().split('\n') if l.startswith('description:'))
    return f'''---
name: zad-video
{about}
allowed-tools:
  - '{y(f'Bash({cmd} *)')}'
  - '{y(f'PowerShell({cmd} *)')}'
  - '{y(f'Read({rule(root)}/**)')}'
  - '{y(f'Edit({rule(root)}/lessons/**)')}'
---

# Zad video

This is a link to the Zad video kit, so it works in any session. The kit folder is:

`{q(root)}`

1. Read `{q(root)}/.claude/skills/zad-video/SKILL.md` now and follow it completely. Do not work from memory.
2. Where it says `kit`, run `{cmd}` followed by the rest. It works from any folder.
3. `lessons/`, `videos/`, `design-system/` and `star moves/` always mean the ones **inside the kit folder**, never the folder this session is open in. Do not put lesson files in the person's project.
4. If the kit folder is missing, say so in plain words and offer to install it again from https://github.com/YAFAR-Playz/zad-video-kit.
'''
def install(root, force=True):
    """returns what to tell Claude, or None when nothing had to change"""
    d = spot(); old = target(d); same = lambda a, b: os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))
    if os.path.exists(d) and os.listdir(d) and old is None: return f'There is already a different zad-video skill in {d}. It was not changed.'
    if not force and alive(old) and not same(old, root): return None                 # another working copy of the kit is the main one
    new = {'where.txt': f'{MARK}\n{root}\n', 'kit.py': RUN, 'SKILL.md': page(root, d)}
    def has(n):
        try: return open(os.path.join(d, n), encoding='utf-8').read()
        except OSError: return None
    if all(has(n) == t for n, t in new.items()): return 'Already works in every session.' if force else None
    os.makedirs(d, exist_ok=True)
    for n, t in new.items():
        with open(os.path.join(d, n), 'w', encoding='utf-8', newline='\n') as f: f.write(t)
    return 'Installed: /zad-video now works in every Claude Code session on this computer.'
def remove():
    d = spot()
    if target(d) is None: return 'It is not installed for every session.'
    shutil.rmtree(d); return 'Removed from the other sessions. The kit folder, lessons and videos were not touched.'
