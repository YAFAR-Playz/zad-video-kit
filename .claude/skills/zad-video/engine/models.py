"""Ready-made science drawings, built from clay pieces and clean lines. Every drawing fits a box about 2 wide and 2 tall around (0, 0).
A drawing is a list of parts. Named parts can be pointed at with a label ("cell.nucleus"), hidden, or highlighted."""
import math, numpy as np
import clay
INK, PALE = (14, 54, 40), (255, 251, 242)
def C(shape, color, x=0, y=0, s=1., rot=0, name=None, **k): return dict(k='clay', shape=shape, color=color, x=x, y=y, s=s, rot=rot, name=name, **k)
def Ln(P, w=.03, color=INK, name=None, closed=False, fill=None, a=1., smooth=False, head=False): return dict(k='line', P=[tuple(p) for p in P], w=w, color=color, name=name, closed=closed, fill=fill, a=a, smooth=smooth, head=head)
def Tx(t, x, y, s=.18, color=INK, name=None, align='centre'): return dict(k='text', t=t, x=x, y=y, s=s, color=color, name=name, align=align)
def move(parts, k=1., dx=0., dy=0.):
    for p in parts:
        if p['k'] == 'line': p['P'] = [(x * k + dx, y * k + dy) for x, y in p['P']]; p['w'] *= k
        else: p['x'], p['y'], p['s'] = p['x'] * k + dx, p['y'] * k + dy, p['s'] * k
    return parts
def circ(x, y, r, n=60, a0=0, a1=360): return [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
def oval(x, y, a, b, n=70, rot=0): c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in np.linspace(0, 2 * math.pi, n)]
GLASS, WATER, SKIN, BLOOD = (236, 246, 246), (120, 190, 226), (240, 178, 150), (208, 52, 48)
M = {}
def model(f): M[f.__name__] = f; return f
# =============================================================== CHEMISTRY
ELEM = dict(H=((240, 240, 236), .62), C=((62, 68, 70), .92), N=((66, 110, 220), .9), O=((226, 58, 46), .88), F=((130, 214, 110), .8), Cl=((64, 184, 92), 1.05), Br=((160, 72, 40), 1.12), I=((120, 66, 170), 1.2), S=((244, 206, 70), 1.05), P=((240, 140, 40), 1.05), Na=((160, 122, 222), 1.1), K=((140, 90, 210), 1.2), Li=((200, 130, 220), .95), Mg=((120, 200, 150), 1.05), Ca=((110, 180, 130), 1.15), Al=((176, 186, 194), 1.05), Si=((170, 150, 120), 1.05), Fe=((190, 110, 70), 1.1), Cu=((206, 122, 66), 1.1), Zn=((150, 160, 180), 1.1), Ag=((196, 204, 210), 1.15), Ar=((120, 200, 214), 1.), He=((214, 236, 240), .7), Ne=((150, 214, 226), .8), R=((200, 200, 190), .95), X=((90, 170, 110), 1.05))
Z = 'H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca'.split()
def _tet(n): return dict(CH4=[(0, 0), (0, -1), (-.95, .33), (.95, .33), (0, .95)])[n]
MOL = {  # element, x, y ...  bonds (from, to, order)
 'H2': ('H -.5 0 H .5 0', '01'), 'O2': ('O -.55 0 O .55 0', '012'), 'N2': ('N -.55 0 N .55 0', '013'), 'Cl2': ('Cl -.6 0 Cl .6 0', '01'), 'HCl': ('H -.65 0 Cl .4 0', '01'), 'CO': ('C -.55 0 O .55 0', '013'), 'NO': ('N -.55 0 O .55 0', '012'),
 'H2O': ('O 0 -.25 H -.78 .42 H .78 .42', '01 02'), 'CO2': ('C 0 0 O -1.05 0 O 1.05 0', '012 022'), 'SO2': ('S 0 -.25 O -.95 .4 O .95 .4', '012 022'), 'NO2': ('N 0 -.25 O -.92 .4 O .92 .4', '012 02'), 'NH3': ('N 0 -.3 H -.9 .35 H 0 .72 H .9 .35', '01 02 03'), 'CH4': ('C 0 0 H 0 -1 H -1 0 H 1 0 H 0 1', '01 02 03 04'), 'CCl4': ('C 0 0 Cl 0 -1.1 Cl -1.1 0 Cl 1.1 0 Cl 0 1.1', '01 02 03 04'), 'CH3Cl': ('C 0 0 H 0 -1 H -1 0 Cl 1.1 0 H 0 1', '01 02 03 04'), 'CH3OH': ('C -.55 0 H -.55 -1 H -1.5 0 H -.55 1 O .5 0 H 1.3 -.45', '01 02 03 04 45'),
 'C2H6': ('C -.5 0 C .5 0 H -.5 -1 H -.5 1 H -1.45 0 H .5 -1 H .5 1 H 1.45 0', '01 02 03 04 15 16 17'), 'C2H4': ('C -.5 0 C .5 0 H -1.2 -.75 H -1.2 .75 H 1.2 -.75 H 1.2 .75', '012 02 03 14 15'), 'C2H5OH': ('C -1 0 C 0 0 O 1 0 H -1 -1 H -1 1 H -1.95 0 H 0 -1 H 0 1 H 1.75 -.45', '01 12 03 04 05 16 17 28'), 'CH3COOH': ('C -.8 0 C .25 0 O .8 -.9 O 1 .75 H -.8 -1 H -.8 1 H -1.75 0 H 1.85 .75', '01 122 13 04 05 06 37'), 'C3H8': ('C -1 0 C 0 0 C 1 0 H -1 -1 H -1 1 H -1.95 0 H 0 -1 H 0 1 H 1 -1 H 1 1 H 1.95 0', '01 12 03 04 05 16 17 28 29 2-10'), 'C2H5Br': ('C -.6 0 C .4 0 Br 1.5 0 H -.6 -1 H -.6 1 H -1.55 0 H .4 -1 H .4 1', '01 12 03 04 05 16 17'), 'CH3CHO': ('C -.7 0 C .3 0 O 1.1 -.75 H 1 .75 H -.7 -1 H -.7 1 H -1.65 0', '01 122 13 04 05 06')}
def _mol(formula, atoms, bonds):
    if atoms is None: a, b = MOL[formula]; q = a.split(); atoms = [(q[i], float(q[i + 1]), float(q[i + 2])) for i in range(0, len(q), 3)]; bonds = [tuple(int(v) for v in x.split('-')) + (1,) if '-' in x else (int(x[0]), int(x[1]), int(x[2]) if len(x) > 2 else 1) for x in b.split()]
    return [(e, float(x), float(y)) for e, x, y in atoms], [tuple(b) + (1,) * (3 - len(b)) for b in bonds or []]
@model
def molecule(formula='H2O', style='ball', atoms=None, bonds=None, charges=None):
    """style: ball (clay atoms), displayed (letters and lines). Or give atoms [["C",0,0],...] and bonds [[0,1,2],...]"""
    A, B = _mol(formula, atoms, bonds); xs, ys = [a[1] for a in A], [a[2] for a in A]; cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2; sc = 1.62 / max(max(xs) - min(xs) + .7, max(ys) - min(ys) + .7, 1.7); P = [(e, (x - cx) * sc, (y - cy) * sc) for e, x, y in A]; o = []
    for i, j, n in B:
        (_, x, y), (_, X, Y) = P[i], P[j]; d = math.hypot(X - x, Y - y); ux, uy = (X - x) / d, (Y - y) / d; g = .16 * sc * 1.5 if style != 'ball' else 0
        for q in range(n): h = (q - (n - 1) / 2) * (.15 if style != 'ball' else .2) * sc; o.append(Ln([(x + ux * g - uy * h, y + uy * g + ux * h), (X - ux * g - uy * h, Y - uy * g + ux * h)], .05 if style != 'ball' else .075, INK if style != 'ball' else (120, 128, 126), name=f'bond{len([b for b in o if b["k"] == "line"])}'))
    for i, (e, x, y) in enumerate(P): col, r = ELEM.get(e, ELEM['R']); o.append(C('circle', col, x, y, r * .5 * sc, name=f'{e}{i}', text=e) if style == 'ball' else Tx(e, x, y, .30 * sc, name=f'{e}{i}'))
    for i, ch in (charges or {}).items(): e, x, y = P[int(i)]; o.append(Tx(ch, x + .33 * sc, y - .33 * sc, .24 * sc, (206, 70, 10), name=f'charge{i}'))
    return o
@model
def atom(symbol='Na', shells=None, charge='', nucleus=True, electron_color='blue'):
    """shells such as [2,8,1]; worked out for you for the first 20 elements"""
    if shells is None: n = Z.index(symbol) + 1; shells = []; [shells.append(min(n, c)) or None for c in (2, 8, 8, 2) if (n := n - (shells[-1] if shells else 0)) > 0]
    o = []; k = len(shells); rs = [.36 + (.6 / max(k, 1)) * (i + 1) * 1.0 for i in range(k)]; m = max(rs); rs = [r / m * .92 for r in rs]
    for i, (n, r) in enumerate(zip(shells, rs)):
        o.append(Ln(circ(0, 0, r), .022, name=f'shell{i + 1}')); slots = 8 if n > 2 else 2
        for q in range(n): p = (q // 2) if slots == 8 else 0; a = (-90 + 90 * p + (-7 if q % 2 == 0 else 7) * (.7 / r)) if slots == 8 else (-90 + 180 * q); o.append(C('circle', electron_color, r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), .062, name=f'e{i + 1}_{q + 1}'))
    if nucleus: o.append(C('circle', ELEM.get(symbol, ELEM['R'])[0], 0, 0, .27 if k < 4 else .22, name='nucleus', text=symbol))
    if charge: o += [Ln([(-.9, -1), (-1.05, -1), (-1.05, 1), (-.9, 1)], .03), Ln([(.9, -1), (1.05, -1), (1.05, 1), (.9, 1)], .03), Tx(charge, 1.2, -.9, .2, (206, 70, 10), name='charge')]
    return o
@model
def nucleus(protons=6, neutrons=6):
    rng = np.random.default_rng(protons * 31 + neutrons); n = protons + neutrons; r = .92 / max(math.sqrt(n), 1.5); L = ['p'] * protons + ['n'] * neutrons; rng.shuffle(L); return [C('circle', 'red' if q == 'p' else 'grey', .82 * math.sqrt((i + .5) / n) * math.cos(i * 2.4), .82 * math.sqrt((i + .5) / n) * math.sin(i * 2.4), r * 1.12, name=f'{"proton" if q == "p" else "neutron"}{i}', text='+' if q == 'p' and n < 24 else None) for i, q in enumerate(L)]
@model
def ionic_lattice(rows=4, cols=5, pos='Na⁺', neg='Cl⁻', shift=0):
    """shift 0 to 1 slides the top half one ion along, to show why it shatters"""
    r = 1.9 / max(rows, cols); return [C('circle', 'purple' if (i + j) % 2 == 0 else 'green', (j - (cols - 1) / 2) * r + (shift * r if i < rows / 2 else 0), (i - (rows - 1) / 2) * r, r * (.40 if (i + j) % 2 == 0 else .50), name=f'ion{i}_{j}', text=pos if (i + j) % 2 == 0 else neg) for i in range(rows) for j in range(cols)]
@model
def metal_lattice(rows=4, cols=5, ion='+', electrons=14, t=0, color='grey'):
    r = 1.9 / max(rows, cols); o = [C('circle', color, (j - (cols - 1) / 2) * r, (i - (rows - 1) / 2) * r, r * .40, name=f'ion{i}_{j}', text=ion) for i in range(rows) for j in range(cols)]
    for i in range(electrons): a = i * 2.399 + 1; x = ((math.cos(a) * .5 + .5 + t * (.10 + .05 * (i % 3)) * 1.6) % 1 - .5) * cols * r; y = ((i + .5) / electrons - .5) * rows * r + .05 * math.sin(t * 6 + i); o.append(C('circle', 'yellow', x, y, r * .12, name=f'e{i}'))
    return o
@model
def alloy(rows=4, cols=5, every=4):
    r = 1.9 / max(rows, cols); return [C('circle', 'orange' if (i * cols + j) % every == 2 else 'grey', (j - (cols - 1) / 2) * r, (i - (rows - 1) / 2) * r, r * (.62 if (i * cols + j) % every == 2 else .46), name=f'atom{i}_{j}') for i in range(rows) for j in range(cols)]
@model
def diamond(): 
    P = [(0, -.9), (0, -.38), (-.62, -.05), (.62, -.05), (0, .15), (-.62, .5), (.62, .5), (0, .78), (-.95, -.32), (.95, -.32), (-.95, .85), (.95, .85)]; B = [(0, 1), (1, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 7), (2, 8), (3, 9), (5, 7), (6, 7), (5, 10), (6, 11)]; return [Ln([P[a], P[b]], .06, (120, 128, 126), name=f'bond{i}') for i, (a, b) in enumerate(B)] + [C('circle', ELEM['C'][0], x, y, .15, name=f'C{i}', text='C') for i, (x, y) in enumerate(P)]
@model
def graphite(layers=3, slide=0):
    o = []
    for l in range(layers):
        y0 = (l - (layers - 1) / 2) * .66; dx = slide * .35 * (1 if l == 0 else 0); H = []
        for q in range(4): x0 = -.78 + q * .52 + dx; H.append([(x0 - .26, y0), (x0 - .13, y0 - .15), (x0 + .13, y0 - .15), (x0 + .26, y0), (x0 + .13, y0 + .15), (x0 - .13, y0 + .15)])
        for h in H: o.append(Ln(h, .035, (120, 128, 126), closed=True, name=f'layer{l + 1}'))
        for h in H: o += [C('circle', ELEM['C'][0], x, y, .062) for x, y in h]
        if l: o += [Ln([(x + dx * 0, y0 - .50), (x, y0 - .17)], .016, (206, 70, 10), name=f'force{l}') for x in (-.65, 0, .65)]
    return o
@model
def giant_covalent():
    G = [((j - 1) * .72, (i - 1) * .72, i, j) for i in range(3) for j in range(3)]; o = [Ln([(x - .36, y), (x + .36, y)], .05, (120, 128, 126), name='bond') for x, y, *_ in G] + [Ln([(x, y - .36), (x, y + .36)], .05, (120, 128, 126)) for x, y, *_ in G]
    return o + [C('circle', 'red', x + dx, y + dy, .12, text='O', name='oxygen') for x, y, *_ in G for dx, dy in ((.36, 0), (0, .36))] + [C('circle', ELEM['Si'][0], x, y, .19, name=f'Si{i}{j}', text='Si') for x, y, i, j in G]
@model
def benzene(style='ring', groups=None):
    """style: ring or kekule; groups such as {"0":"NO₂"}"""
    P = [(.62 * math.cos(math.radians(a)), .62 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]; o = [Ln(P, .05, closed=True, name='ring')]
    if style == 'ring': o.append(Ln(circ(0, 0, .40), .045, (206, 70, 10), name='delocalised'))
    else: o += [Ln([(P[i][0] * .80, P[i][1] * .80), (P[(i + 1) % 6][0] * .80, P[(i + 1) % 6][1] * .80)], .045, name=f'double{i}') for i in (0, 2, 4)]
    for i, g in (groups or {}).items(): x, y = P[int(i)]; o += [Ln([(x, y), (x * 1.38, y * 1.38)], .05), Tx(g, x * 1.72, y * 1.66, .24, (206, 70, 10), name=f'group{i}')]
    return o
@model
def skeletal(chain=4, double=None, group='', at_end=True):
    n = chain; P = [((i - (n - 1) / 2) * 1.7 / max(n - 1, 1), (.18 if i % 2 else -.18)) for i in range(n)]; o = [Ln(P, .05, name='chain')]
    if double is not None: (a, b), (c, d) = P[double], P[double + 1]; s = .13 if double % 2 == 0 else -.13; o.append(Ln([(a + .05, b + abs(s)), (c - .02, d + abs(s))], .05, (206, 70, 10), name='double'))
    if group: x, y = P[-1]; o += [Ln([(x, y), (x + .22, y - .16 if n % 2 == 0 else y + .16)], .05), Tx(group, x + .42, y - .22 if n % 2 == 0 else y + .24, .24, (206, 70, 10), name='group')]
    return o
@model
def polymer(units=4, kind='addition', label='n'):
    o = [Ln([(-1.05, 0), (1.05, 0)], .055, name='backbone')]; w = 1.9 / units
    for i in range(units): x = (i - (units - 1) / 2) * w; o += [C('pill' if kind == 'condensation' else 'circle', ('teal', 'orange')[i % 2] if kind == 'condensation' else 'purple', x, 0, w * .36, name=f'unit{i + 1}')]
    return o
@model
def tetrahedral(centre='C', groups=('H', 'H', 'H', 'H'), lone_pairs=0):
    """3D shape with wedge and dash bonds; groups: 4 labels, last positions become lone pairs"""
    P = [(0, -.82), (-.8, .34), (.36, .74), (.84, .22)]; o = []; g = list(groups) + [''] * 4
    for i, (x, y) in enumerate(P):
        if i < lone_pairs: o += [C('drop', 'cream', x * .5, y * .5, .24, rot=math.degrees(math.atan2(y, x)) - 90 + 180, name=f'lone{i + 1}'), C('circle', 'blue', x * .5 - .05, y * .52, .045), C('circle', 'blue', x * .5 + .05, y * .52, .045)]; continue
        L = math.hypot(x, y); nx, ny = -y / L, x / L
        if i == 2: o.append(Ln([(x * .2, y * .2), (x * .84 + nx * .09, y * .84 + ny * .09), (x * .84 - nx * .09, y * .84 - ny * .09)], .01, closed=True, fill=INK, name='wedge'))
        elif i == 3: o += [Ln([(x * q + nx * .09 * q, y * q + ny * .09 * q), (x * q - nx * .09 * q, y * q - ny * .09 * q)], .026, name='dash') for q in np.linspace(.28, .82, 7)]
        else: o.append(Ln([(x * .2, y * .2), (x * .82, y * .82)], .045))
        o.append(Tx(g[i], x * 1.05, y * 1.05, .24, name=f'group{i + 1}'))
    return o + [C('circle', ELEM.get(centre, ELEM['C'])[0], 0, 0, .21, name='centre', text=centre)]
@model
def complex_ion(metal='Cu²⁺', ligand='H₂O', n=6, color='blue'):
    A = {6: [(0, -.86), (0, .86), (-.86, -.24), (.86, -.24), (-.62, .42), (.62, .42)], 4: [(0, -.84), (-.8, .3), (.8, .3), (0, .78)], 2: [(-.86, 0), (.86, 0)]}[n]; return [Ln([(x * .86, y * .86), (x * .30, y * .30)], .04, (206, 70, 10), head=True, name=f'bond{i + 1}') for i, (x, y) in enumerate(A)] + [C('circle', 'cream', x, y, .20, name=f'ligand{i + 1}', text=ligand, text_scale=1.0) for i, (x, y) in enumerate(A)] + [C('circle', color, 0, 0, .27, name='metal', text=metal)]
@model
def orbital(kind='s'):
    if kind == 's': return [C('circle', 'teal', 0, 0, .8, name='s')]
    if kind == 'p': return [C('drop', 'teal', 0, -.46, .47, rot=180, name='lobe1'), C('drop', 'orange', 0, .46, .47, name='lobe2')]
    if kind == 'pi': return [Ln([(-.5, 0), (.5, 0)], .06), C('pill', 'teal', 0, -.55, .42, name='above'), C('pill', 'teal', 0, .55, .42, name='below'), C('circle', ELEM['C'][0], -.5, 0, .2, text='C'), C('circle', ELEM['C'][0], .5, 0, .2, text='C')]
    return [Ln([(-.5, 0), (.5, 0)], .06), C('pill', 'teal', 0, 0, .36, name='sigma'), C('circle', ELEM['C'][0], -.72, 0, .2, text='C'), C('circle', ELEM['C'][0], .72, 0, .2, text='C')]
@model
def electron_boxes(levels=(('1s', 2), ('2s', 2), ('2p', 4))):
    """energy level boxes with arrows; each level is [name, electrons]"""
    o = []; n = len(levels); nb = dict(s=1, p=3, d=5)
    for i, (nm, e) in enumerate(levels):
        y = .85 - i * 1.7 / max(n - 1, 1); b = nb[nm[-1]]; w = .27; o.append(Tx(nm, -.95, y, .2, name=nm)); fill = [0] * b
        for q in range(e): fill[q % b] += 1
        for q in range(b):
            x = -.55 + q * w; o.append(Ln([(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)], .02, closed=True, fill=PALE, name=f'{nm}_{q + 1}'))
            if fill[q] > 0: o.append(Ln([(x - (.045 if fill[q] > 1 else 0), y + .09), (x - (.045 if fill[q] > 1 else 0), y - .07)], .022, (206, 70, 10), head=True))
            if fill[q] > 1: o.append(Ln([(x + .045, y - .09), (x + .045, y + .07)], .022, (50, 110, 200), head=True))
    return o
def _vessel(P, level, col, w=.035, name='glass'):
    return ([Ln(level, .01, col, closed=True, fill=col, name='liquid', a=.85)] if level else []) + [Ln(P, w, (92, 128, 128), name=name)]
@model
def beaker(fill=.55, liquid=WATER, label=''):
    y = .82 - 1.45 * fill; return _vessel([(-.72, -.8), (-.62, -.72), (-.62, .84), (.62, .84), (.62, -.8)], [(-.60, y), (.60, y), (.60, .82), (-.60, .82)] if fill > .01 else None, liquid) + ([Tx(label, 0, .1, .2, name='label')] if label else [])
@model
def flask(fill=.4, liquid=WATER, label=''):
    f = lambda y: .15 + (y + .2) / 1.05 * .68 if y > -.2 else .15; y = .82 - 1. * fill; return _vessel([(-.20, -.92), (-.15, -.86), (-.15, -.2), (-.83, .85), (.83, .85), (.15, -.2), (.15, -.86), (.20, -.92)], [(-f(y) + .02, y), (f(y) - .02, y), (f(.82) - .03, .82), (-f(.82) + .03, .82)] if fill > .01 else None, liquid) + ([Tx(label, 0, .55, .2)] if label else [])
@model
def test_tube(fill=.5, liquid=WATER, bubbles=0, solid=''):
    y = .75 - 1.4 * fill; o = _vessel([(-.27, -.95), (-.22, -.9), (-.22, .72)] + circ(0, .72, .22, 20, 180, 0) + [(.22, -.9), (.27, -.95)], [(-.21, y), (.21, y), (.21, .72)] + circ(0, .72, .21, 16, 0, 180) if fill > .01 else None, liquid)
    if solid: o.append(C('blob', solid, 0, .78, .13, name='solid'))
    return o + [C('circle', 'white', .11 * math.sin(i * 2.1), .7 - (i + .5) / bubbles * 1.3 * fill, .035 + .012 * (i % 3), name='bubbles') for i in range(bubbles)]
@model
def burette(fill=.7, liquid=WATER): y = -.9 + (1 - fill) * 1.3; return [Ln([(-.07, y), (.07, y), (.07, .52), (-.07, .52)], .005, liquid, closed=True, fill=liquid, name='liquid', a=.9), Ln([(-.08, -.98), (-.08, .55), (-.02, .66), (-.02, .95)], .025, (92, 128, 128), name='glass'), Ln([(.08, -.98), (.08, .55), (.02, .66), (.02, .95)], .025, (92, 128, 128)), Ln([(-.12, .68), (.12, .68)], .05, (206, 70, 10), name='tap')] + [Ln([(.03, -.85 + i * .13), (.08, -.85 + i * .13)], .012) for i in range(11)]
@model
def bunsen(flame=1.): return [C('square', 'grey', 0, .84, .20, aspect=2.4, name='base'), C('square', 'grey', 0, .42, .36, aspect=.34, name='barrel'), Ln([(.1, .72), (.75, .72)], .07, (206, 90, 40), name='gas')] + ([C('flame', 'blue', 0, -.32 * flame + .04 * (1 - flame), .42 * flame, name='flame'), C('flame', (170, 214, 246), 0, -.16 * flame, .22 * flame)] if flame > .05 else [])
@model
def electrolysis(liquid=WATER, anode_bubbles=5, cathode_bubbles=5, coat=''):
    o = _vessel([(-.95, -.25), (-.95, .92), (.95, .92), (.95, -.25)], [(-.93, .02), (.93, .02), (.93, .9), (-.93, .9)], liquid) + [C('square', (90, 96, 98), -.48, .22, .46, aspect=.24, name='anode'), C('square', (90, 96, 98), .48, .22, .46, aspect=.24, name='cathode'), Ln([(-.48, -.22), (-.48, -.78), (-.13, -.78)], .035, name='wire'), Ln([(.48, -.22), (.48, -.78), (.10, -.78)], .035), Ln([(-.12, -.95), (-.12, -.61)], .04, name='battery'), Ln([(.09, -.87), (.09, -.69)], .07), Tx('+', -.28, -.90, .2, (206, 70, 10), name='plus'), Tx('−', .27, -.90, .2, (50, 110, 200), name='minus')]
    if coat: o.append(C('square', coat, .48, .32, .36, aspect=.42, name='coat'))
    return o + [C('circle', 'white', -.67 + .05 * (i % 2), .72 - i * .13, .04, name='anode_bubbles') for i in range(anode_bubbles)] + [C('circle', 'white', .67 + .05 * (i % 2), .72 - i * .13, .04, name='cathode_bubbles') for i in range(cathode_bubbles)]
@model
def voltaic_cell(left='Zn', right='Cu', volts='1.10 V'):
    o = []
    for x, m, col, liq in ((-.62, left, 'grey', (190, 214, 220)), (.62, right, 'orange', (110, 176, 226))): o += _vessel([(x - .36, .05), (x - .36, .92), (x + .36, .92), (x + .36, .05)], [(x - .34, .28), (x + .34, .28), (x + .34, .9), (x - .34, .9)], liq) + [C('square', col, x + (.10 if x > 0 else -.10), .28, .38, aspect=.36, name=m), Tx(m, x + (.10 if x > 0 else -.10), 1.08, .17)]
    return o + [Ln([(-.40, .55), (-.40, -.12), (.40, -.12), (.40, .55)], .10, (240, 226, 190), name='salt_bridge'), Ln([(-.72, -.1), (-.72, -.72), (-.24, -.72)], .035, name='wire'), Ln([(.72, -.1), (.72, -.72), (.24, -.72)], .035), C('circle', 'cream', 0, -.72, .23, name='voltmeter', text='V'), Tx(volts, 0, -.38, .15)]
@model
def distillation(): return _vessel([(-.98, .1)] + circ(-.72, .42, .30, 40, -115, 245) + [(-.62, -.55)], [(-1.0, .45), (-.44, .45)] + circ(-.72, .42, .28, 24, 5, 175), (240, 180, 90)) [:-1] + [Ln([(-.84, .15), (-.84, -.62), (-.60, -.62)], .03, (92, 128, 128), name='flask'), Ln(circ(-.72, .42, .30, 40, -66, 246), .03, (92, 128, 128)), Ln([(-.60, .15), (-.60, -.50), (.55, .16)], .03, (92, 128, 128), name='condenser'), Ln([(-.60, -.62), (.62, .06)], .03, (92, 128, 128)), Ln([(-.28, -.56), (.48, -.12)], .03, (120, 190, 226)), Ln([(-.40, -.26), (.34, .17)], .03, (120, 190, 226), name='cooling_water'), C('flame', 'orange', -.72, .88, .14, name='heat')] + _vessel([(.44, .35), (.44, .92), (.9, .92), (.9, .35)], [(.46, .7), (.88, .7), (.88, .9), (.46, .9)], WATER, name='distillate')
@model
def fractionating_column(): return [C('square', 'grey', 0, 0, .95, aspect=.52, name='column')] + [Ln([(-.46, -.62 + i * .3), (.46, -.62 + i * .3)], .02, PALE) for i in range(5)] + [x for i, (n, c) in enumerate((('gases', (250, 226, 150)), ('petrol', (246, 204, 100)), ('kerosene', (240, 176, 70)), ('diesel', (214, 130, 50)), ('fuel oil', (150, 84, 44)), ('bitumen', (70, 56, 50)))) for x in (Ln([(.48, -.76 + i * .3), (.82, -.76 + i * .3)], .07, c, name=n.replace(' ', '_')), Tx(n, 1.12, -.76 + i * .3, .13))] + [Ln([(-1., .78), (-.5, .78)], .08, (60, 50, 46), head=True, name='crude_oil')]
@model
def chromatography(spots=(('red', .35), ('blue', .6), ('yellow', .8)), front=.88, run=1.): return [Ln([(-.5, -.95), (.5, -.95), (.5, .95), (-.5, .95)], .02, closed=True, fill=PALE, name='paper'), Ln([(-.5, .72), (.5, .72)], .015, (120, 128, 126), name='baseline'), Ln([(-.5, .72 - 1.55 * front * run), (.5, .72 - 1.55 * front * run)], .015, (50, 110, 200), name='solvent_front')] + [C('circle', c, -.26 + .0 * i, .72 - 1.55 * r * run, .085, name=f'spot{i + 1}') for i, (c, r) in enumerate(spots)] + [C('circle', c, .22, .72 - 1.55 * r * run, .085, name=f'match{i + 1}') for i, (c, r) in enumerate(spots[:1])]
@model
def gas_syringe(volume=.5): return [Ln([(-.98, 0), (-.7, 0)], .07, (92, 128, 128)), Ln([(-.7, -.24), (.5, -.24), (.5, .24), (-.7, .24)], .035, (92, 128, 128), closed=True, fill=(226, 240, 242), name='barrel'), C('square', 'grey', -.62 + 1.05 * volume, 0, .21, aspect=.3, name='plunger'), Ln([(-.58 + 1.05 * volume, 0), (.35 + 1.05 * volume * .6, 0)], .05), Ln([(.35 + .63 * volume, -.16), (.35 + .63 * volume, .16)], .06)] + [Ln([(-.6 + i * .13, -.24), (-.6 + i * .13, -.13)], .014) for i in range(9)]
@model
def mass_spectrometer(): return [C('square', 'grey', -.78, .3, .2, name='ionisation'), Ln([(-.56, .3), (-.2, .3)], .3, (214, 226, 228), name='acceleration'), Ln(circ(-.2, .78, .48, 30, -90, -8), .22, (214, 226, 228), name='deflection'), C('square', 'orange', .29, .92, .14, name='detector'), Ln([(-.56, .3), (-.2, .3)] + circ(-.2, .78, .48, 24, -90, -14), .03, (206, 70, 10), name='ions', head=True), C('circle', 'blue', -.02, .06, .13, name='magnet', text='M')]
@model
def ph_scale(value=7, mark=True):
    col = [(214, 40, 40), (228, 80, 40), (240, 120, 40), (246, 160, 50), (248, 200, 60), (226, 214, 70), (160, 204, 80), (80, 176, 90), (60, 160, 130), (50, 140, 170), (50, 110, 190), (60, 80, 180), (80, 60, 170), (90, 50, 150), (90, 40, 130)]; w = 2 / 15; return [Ln([(-1 + i * w, -.12), (-1 + (i + 1) * w, -.12), (-1 + (i + 1) * w, .12), (-1 + i * w, .12)], .002, c, closed=True, fill=c, name=f'ph{i}') for i, c in enumerate(col)] + [Tx(str(i), -1 + (i + .5) * w, 0, .085, PALE) for i in range(15)] + ([C('triangle', 'cream', -1 + (value + .5) * w, -.26, .09, rot=180, name='pointer'), Tx(f'pH {value:g}', -1 + (value + .5) * w, -.46, .13, (206, 70, 10))] if mark else [])
@model
def periodic_table(highlight=(), color='orange'):
    """highlight: group1 group2 group7 group0 transition period2 period3 metals nonmetals, or symbols"""
    R = ['H' + ' ' * 0] ; T = {}; rows = ['H 1 . He 18', 'Li Be B:13 C N O F Ne', 'Na Mg Al:13 Si P S Cl Ar', 'K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr', 'Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe', 'Cs Ba La Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn']; T['H'] = (1, 1); T['He'] = (18, 1)
    for p, r in enumerate(rows[1:], 2):
        g = 0
        for q in r.split(): g = int(q.split(':')[1]) if ':' in q else g + 1; T[q.split(':')[0]] = (g, p)
    nm = {'He', 'Ne', 'Ar', 'Kr', 'Xe', 'Rn', 'H', 'C', 'N', 'O', 'F', 'P', 'S', 'Cl', 'Se', 'Br', 'I', 'At', 'Si', 'Te', 'As', 'B'}; w = 2.3 / 18; o = []; hl = [highlight] if isinstance(highlight, str) else list(highlight)
    for s, (g, p) in T.items():
        on = s in hl or (f'group{g}' in hl if g < 3 else f'group{g - 10}' in hl or (g == 18 and ('group0' in hl or 'group18' in hl))) or f'period{p}' in hl or ('transition' in hl and 3 <= g <= 12) or ('metals' in hl and s not in nm) or ('nonmetals' in hl and s in nm); x, y = -1.15 + (g - .5) * w, -.42 + (p - 1) * w; c = clay.COLORS[color] if on else (246, 243, 236); o += [Ln([(x - w * .46, y - w * .46), (x + w * .46, y - w * .46), (x + w * .46, y + w * .46), (x - w * .46, y + w * .46)], .003, c, closed=True, fill=c, name=s), Tx(s, x, y, .062, PALE if on else INK)]
    return o
@model
def ozone_layer(): return [C('circle', 'blue', 0, 1.6, 1.2, name='earth'), Ln(circ(0, 1.6, 1.72, 60, 215, 325), .13, (150, 206, 236), name='ozone'), C('spiky', 'yellow', -.7, -.75, .22, name='sun')] + [Ln([(-.5 + i * .25, -.6 + .03 * i), (-.3 + i * .28, -.2)], .03, (150, 80, 200), head=True, name='uv') for i in range(3)]
# =============================================================== BIOLOGY: cells
@model
def animal_cell(): return [C('cell', (244, 196, 170), 0, 0, .98, name='cytoplasm'), Ln([(c[0] * .965, c[1] * .965) for c in clay.pts('cell')[::4]], .03, (206, 120, 90), closed=True, name='membrane'), C('circle', 'purple', -.10, -.05, .34, name='nucleus'), C('circle', (110, 74, 170), -.02, .03, .12, name='nucleolus')] + [q for x, y, r in ((.55, -.35, 25), (.45, .48, -30), (-.55, .50, 15)) for q in mitochondrion_small(x, y, .17, r)] + [C('circle', (90, 110, 120), x, y, .035, name='ribosome') for x, y in ((-.62, -.2), (-.55, -.42), (-.38, -.6), (.1, -.62), (.68, .08), (.12, .62), (-.2, .72))]
def mitochondrion_small(x, y, s, r): return [C('bean', 'orange', x, y, s, rot=r, name='mitochondrion', aspect=1.25)]
@model
def plant_cell(water=.7):
    """water 1 = turgid, 0.5 = flaccid, 0 = plasmolysed (the membrane pulls away from the wall); animate it with move"""
    w = min(max(water, 0), 1); bulge = 1 + .035 * max(w - .5, 0) * 2; g = min(w * 2, 1); in_s = .60 + .26 * g; u = 1 - g; dx, dy = -.06 * u, .05 * u; k = in_s / .86; vac = .22 + .20 * g + .16 * max(w - .5, 0) * 2
    corner = [(-1.02, -.86), (1.02, -.86), (1.02, .86), (-1.02, .86)]; ring = [(x * (1 - .16 * u * (i % 2)) , y) for i, (x, y) in enumerate(corner)]
    o = [C('square', (120, 176, 84), 0, 0, .98 * bulge, name='cell_wall', aspect=1.15)] + ([C('square', (214, 232, 236), 0, 0, .87 * bulge, name='gap', aspect=1.17)] if u > .02 else [])
    o += [C('square', (206, 90, 60), dx, dy, (in_s + .035) * bulge, name='cell_membrane', aspect=1.18), C('square', (206, 232, 160), dx, dy, in_s * bulge, name='cytoplasm', aspect=1.18), C('blob', (150, 200, 232), .12 * k + dx, .04 * k + dy, vac * bulge, name='vacuole', aspect=1.2), C('circle', 'purple', -.70 * k + dx, -.44 * k + dy, .19 * (.8 + .2 * k), name='nucleus')]
    return o + [C('pill', (56, 146, 66), x * k + dx, y * k + dy, .14 * (.75 + .25 * k), rot=r, name='chloroplast') for x, y, r in ((-.74, .28, 80), (-.45, .62, 20), (.30, .64, 0), (.80, .36, 85), (.80, -.35, 95), (.25, -.62, 0), (-.22, -.62, 10))] + [C('bean', 'orange', .62 * k + dx, .60 * k + dy, .09, name='mitochondrion')]
@model
def red_cell_in_water(water=.5):
    """an animal cell with no wall: water 0.5 = normal, 1 = burst, 0 = shrunken"""
    w = min(max(water, 0), 1)
    if w > .96: return [C('leaf', BLOOD, .62 * math.cos(a), .62 * math.sin(a), .24, rot=math.degrees(a), name='cell') for a in (.3, 1.4, 2.5, 3.7, 5.0)] + [C('circle', BLOOD, .28 * math.cos(a), .28 * math.sin(a), .07, name='haemoglobin') for a in (.8, 2., 3.2, 4.4, 5.6)]
    s = .45 + .5 * w; return [C('spiky' if w < .25 else 'circle', BLOOD, 0, 0, s, name='cell'), C('circle', (236, 110, 100), 0, 0, s * (.5 - .4 * max(w - .5, 0) * 2 * .9), name='dimple')]
@model
def osmosis(net=0., t=0., left=4, right=11):
    """a partially permeable membrane, more solute on the right. net 0 to 1 moves water across: more to the right than to the left"""
    o = [Ln([(0, -.95 + i * .24), (0, -.95 + i * .24 + .15)], .06, (206, 90, 60), name='membrane') for i in range(9)] + [Ln([(-1.15, -1.), (-1.15, 1.), (1.15, 1.), (1.15, -1.)], .035, (92, 128, 128), name='tank'), Ln([(-1.13, -.72 + .22 * net), (-.04, -.72 + .22 * net)], .03, (110, 176, 226), name='level_left'), Ln([(.04, -.72 - .22 * net), (1.13, -.72 - .22 * net)], .03, (110, 176, 226), name='level_right')]
    G = lambda n, q: [(((i * .618 + q) % 1), ((i + .5) / n)) for i in range(n)]; top = -.40
    o += [C('square', 'white', (-1 if side else 1) * (.14 + .88 * a), top + .04 + (.86 - top) * b, .085, rot=i * 25, name='solute') for side, n in ((1, left), (0, right)) for i, (a, b) in enumerate(G(n, .3 if side else .1))]
    W = G(22, .55); mv = 9; back = 3
    for i, (a, b) in enumerate(W):
        s = -1 if i < 14 else 1; x, y = s * (.14 + .88 * a), top + (.86 - top) * b; x += .02 * math.sin(t * 5 + i); y += .02 * math.cos(t * 6 + i * 2)
        if s < 0 and i < mv: e = min(max(net * 1.6 - i * .065, 0), 1); x += (abs(x) + .16 + .8 * ((i * .37) % 1)) * e
        if s > 0 and i - 14 < back: e = min(max(net * 1.6 - (i - 14) * .25, 0), 1); x -= (abs(x) + .2 + .5 * ((i * .41) % 1)) * e
        o.append(C('circle', 'blue', x, y, .05, name='water'))
    return o
@model
def bacterium(plasmid=True, flagellum=True, color='teal'): return ([Ln([(.8, 0), (.95, .12), (1.08, -.1), (1.22, .1), (1.36, -.06)], .035, smooth=True, name='flagellum')] if flagellum else []) + [C('pill', color, -.08, 0, .98, aspect=1., name='cell_wall'), C('pill', (214, 240, 232), -.08, 0, .82, name='cytoplasm'), Ln([(-.55, -.02), (-.35, -.18), (-.2, .10), (0, -.14), (.18, .12), (.32, -.08), (.12, -.02), (-.15, .16), (-.4, .14), (-.55, -.02)], .035, (206, 70, 10), smooth=True, name='dna')] + ([Ln(circ(.50, .10, .09, 24), .03, (110, 74, 200), name='plasmid')] if plasmid else []) + [C('circle', (90, 110, 120), x, y, .03, name='ribosome') for x, y in ((-.65, .12), (-.3, -.26), (.1, .24), (.4, -.2))]
@model
def virus(color='purple'): return [q for i in range(12) for q in (Ln([(.62 * math.cos(i * .5236), .62 * math.sin(i * .5236)), (.88 * math.cos(i * .5236), .88 * math.sin(i * .5236))], .05, (120, 90, 180)), C('circle', 'orange', .92 * math.cos(i * .5236), .92 * math.sin(i * .5236), .08, name='protein'))] + [C('hexagon', color, 0, 0, .68, name='capsid'), C('hexagon', (226, 214, 246), 0, 0, .50), Ln([(-.25, .15), (-.12, -.18), (.02, .15), (.14, -.18), (.27, .12)], .05, (206, 70, 10), smooth=True, name='genetic_material')]
@model
def yeast(): return [C('blob', 'cream', -.15, .1, .75, name='cell_wall'), C('circle', 'cream', .55, -.5, .34, name='bud'), C('circle', 'purple', -.25, .05, .24, name='nucleus'), C('circle', (176, 216, 236), .12, .32, .2, name='vacuole')]
@model
def mitochondrion(): return move([C('pill', 'orange', 0, 0, 1.55, name='outer_membrane'), C('pill', (252, 216, 170), 0, 0, 1.34, name='matrix'), Ln([(-1.0, 0)] + [(-.86 + i * .115, (.40 if i % 2 else -.40) * (1 if 1 < i < 14 else .6)) for i in range(16)] + [(1.0, 0)], .055, (200, 84, 30), smooth=True, name='cristae')], .68)
@model
def chloroplast():
    o = [C('pill', (56, 146, 66), 0, 0, 1.55, name='envelope'), C('pill', (196, 230, 150), 0, 0, 1.36, name='stroma')]
    for x, n in ((-.62, 4), (-.12, 6), (.42, 5)): o += [C('pill', (40, 122, 54), x, (i - (n - 1) / 2) * .105, .19, name='granum') for i in range(n)]
    return move(o + [Ln([(-.45, .05), (-.28, .05)], .035, (40, 122, 54), name='lamella'), Ln([(.06, -.05), (.24, -.05)], .035, (40, 122, 54)), C('circle', 'white', .82, .05, .10, name='starch_grain')], .68)
@model
def cell_membrane(n=11, protein=True, channel=True, cholesterol=False):
    o = []; w = 2.2 / n
    for i in range(n):
        x = (i - (n - 1) / 2) * w
        if channel and i in (n // 2, ): continue
        if protein and i == 2: continue
        for s in (-1, 1): o += [Ln([(x - .035, s * .36), (x - .05, s * .20), (x - .03, s * .05)], .028, (214, 170, 90), smooth=True, name='tails'), Ln([(x + .035, s * .36), (x + .05, s * .20), (x + .03, s * .05)], .028, (214, 170, 90), smooth=True), C('circle', 'orange', x, s * .42, .085, name='heads')]
        if cholesterol and i % 3 == 0: o.append(C('pill', 'yellow', x + w / 2, .2, .1, rot=90, name='cholesterol'))
    if channel: x = (n // 2 - (n - 1) / 2) * w; o += [C('pill', 'purple', x - .10, 0, .52, rot=90, name='channel_protein'), C('pill', 'purple', x + .10, 0, .52, rot=90)]
    if protein: x = (2 - (n - 1) / 2) * w; o.append(C('blob', 'teal', x, 0, .5, aspect=.42, name='carrier_protein'))
    return o
@model
def specialised_cell(kind='red_blood'):
    """red_blood white_blood sperm egg root_hair palisade guard ciliated nerve muscle goblet xylem phloem"""
    k = kind
    if k == 'red_blood': return [C('circle', BLOOD, 0, 0, .9, name='cell'), C('circle', (236, 110, 100), 0, 0, .46, name='dimple')]
    if k == 'white_blood': return [C('blob', 'cream', 0, 0, .92, name='cytoplasm')] + [C('circle', 'purple', x, y, .28, name='nucleus') for x, y in ((-.28, -.12), (.05, .18), (.34, -.14))]
    if k == 'sperm': return [Ln([(-.35, 0), (0, .12), (.35, -.12), (.7, .10), (1.05, 0)], .05, (120, 150, 200), smooth=True, name='tail'), C('pill', 'orange', -.30, 0, .24, name='mitochondria'), C('leaf', 'blue', -.72, 0, .38, name='head'), C('circle', 'purple', -.70, 0, .13, name='nucleus')]
    if k == 'egg': return [C('circle', (250, 220, 226), 0, 0, .98, name='jelly_coat'), C('circle', 'pink', 0, 0, .82, name='cytoplasm'), C('circle', 'purple', .1, -.05, .26, name='nucleus')]
    if k == 'root_hair': return [C('square', (150, 190, 100), -.55, 0, .62, aspect=.75, name='cell_wall'), C('pill', (150, 190, 100), .30, .1, .72, name='hair', aspect=1.25), C('square', (216, 236, 176), -.55, 0, .5, aspect=.75), C('pill', (216, 236, 176), .28, .1, .60, aspect=1.35), C('blob', (176, 216, 236), -.45, .16, .28, name='vacuole'), C('circle', 'purple', -.65, -.28, .15, name='nucleus')]
    if k == 'palisade': return [C('square', (120, 176, 84), 0, 0, .98, aspect=.5, name='cell_wall'), C('square', (206, 232, 160), 0, 0, .90, aspect=.46, name='cytoplasm'), C('blob', (176, 216, 236), 0, .05, .5, aspect=.42, name='vacuole')] + [C('pill', (56, 146, 66), s * .31, -.7 + i * .28, .12, rot=90, name='chloroplast') for i in range(6) for s in (-1, 1)] + [C('circle', 'purple', 0, -.68, .13, name='nucleus')]
    if k == 'guard': return [C('bean', (120, 186, 90), -.34, 0, .8, rot=90, aspect=1.15, name='guard_cell'), C('bean', (120, 186, 90), .34, 0, .8, rot=-90, aspect=1.15), C('leaf', (40, 70, 50), 0, 0, .46, rot=90, name='stoma')] + [C('circle', (40, 122, 54), s * .46, y, .07, name='chloroplast') for s in (-1, 1) for y in (-.45, -.15, .15, .45)]
    if k == 'ciliated': return [C('square', (246, 190, 176), 0, .22, .74, aspect=.6, name='cell'), C('circle', 'purple', 0, .4, .2, name='nucleus')] + [Ln([(-.38 + i * .109, -.48), (-.34 + i * .109, -.70), (-.26 + i * .109, -.90)], .03, (206, 120, 90), smooth=True, name='cilia') for i in range(8)]
    if k == 'goblet': return [C('tube', (246, 206, 176), 0, 0, .95, aspect=1.1, name='cell'), C('blob', 'yellow', 0, -.35, .36, name='mucus'), C('circle', 'purple', 0, .55, .15, name='nucleus')]
    if k == 'muscle': return [C('pill', BLOOD, 0, 0, 1.1, name='fibre')] + [Ln([(-.7 + i * .2, -.42), (-.7 + i * .2, .42)], .05, (150, 34, 34), name='bands') for i in range(8)] + [C('pill', 'purple', x, -.48, .12, name='nucleus') for x in (-.5, .4)]
    if k == 'xylem': return [C('square', (190, 140, 90), 0, 0, 1., aspect=.46, name='wall'), C('square', (216, 236, 246), 0, 0, 1.02, aspect=.28, name='lumen')] + [Ln([(-.40, -.75 + i * .3), (.40, -.6 + i * .3)], .05, (150, 92, 56), name='lignin') for i in range(6)]
    if k == 'phloem': return [C('square', (170, 206, 120), 0, 0, 1., aspect=.46, name='wall'), C('square', (240, 246, 210), 0, 0, 1.02, aspect=.34, name='lumen')] + [Ln([(-.34 + q * .17, y), (-.27 + q * .17, y)], .06, (120, 160, 80), name='sieve_plate') for y in (-.33, .33) for q in range(5)] + [C('square', (150, 190, 100), .62, 0, .34, aspect=.5, name='companion_cell'), C('circle', 'purple', .62, 0, .12, name='nucleus')]
    return neuron()
@model
def neuron(): return [Ln([(-.62, 0), (.88, 0)], .07, 'yellow', name='axon')] + [C('pill', 'cream', -.22 + i * .30, 0, .21, aspect=.62, name='myelin_sheath') for i in range(4)] + [Ln([(-.72, 0), (-.72 + .42 * math.cos(math.radians(a)), .42 * math.sin(math.radians(a))), (-.72 + .56 * math.cos(math.radians(a + 14)), .56 * math.sin(math.radians(a + 14)))], .045, 'yellow', name='dendrites') for a in (100, 145, 190, 235, 280)] + [Ln([(.85, 0), (1.05, y)], .045, 'yellow', name='axon_terminal') for y in (-.24, 0, .24)] + [C('circle', 'orange', 1.06, y, .06) for y in (-.24, 0, .24)] + [C('spiky', 'yellow', -.72, 0, .27, name='cell_body'), C('circle', 'purple', -.72, 0, .11, name='nucleus')]
@model
def synapse(release=.5, bound=0): return [C('tube', 'yellow', 0, -.62, .55, aspect=1.7, name='presynaptic'), C('square', 'orange', 0, .80, .26, aspect=2.9, name='postsynaptic')] + [C('circle', 'cream', x, y, .10, name='vesicle') for x, y in ((-.2, -.72), (.05, -.6), (.24, -.78), (-.05, -.88))] + [C('circle', 'red', -.28 + (i % 5) * .14, -.08 + release * (.42 + .05 * (i % 3)) - .06 * (i // 5), .035, name='neurotransmitter') for i in range(10)] + [C('square', 'purple', -.45 + i * .3, .53, .07, name='receptor') for i in range(4)] + [C('bean', (200, 84, 30), .30, -1.0, .1, name='mitochondrion')]
# ---- molecules of life
@model
def dna(turns=2, unzip=0, pairs=True):
    o = []; n = 46; X = np.linspace(-1, 1, n); w = turns * 2 * math.pi; sp = .34; g = lambda x: max(0, unzip - (1 - x) / 2) * 1.2 * (unzip > 0); a = [(x, sp * math.sin(w * (x + 1) / 2) - g(x) * .7) for x in X]; b = [(x, -sp * math.sin(w * (x + 1) / 2) + g(x) * .7) for x in X]; cols = [('red', 'blue'), ('blue', 'red'), ('yellow', 'green'), ('green', 'yellow')]
    if pairs:
        for i in range(2, n - 1, 3):
            (x, y), (_, Y) = a[i], b[i]
            if abs(y - Y) > .14: m = (y + Y) / 2; c = cols[(i * 7) % 4]; e = g(x) * .55; s = 1 if Y > y else -1; o += [Ln([(x, y), (x, m - s * e)], .05, clay.COLORS[c[0]], name='bases'), Ln([(x, Y), (x, m + s * e)], .05, clay.COLORS[c[1]])]
    return o + [Ln(a, .075, (30, 118, 82), smooth=True, name='strand1'), Ln(b, .075, (247, 106, 38), smooth=True, name='strand2')]
@model
def base_pairs(sequence='ATGC', show='dna'):
    """ladder with letters; show: dna (both strands), rna (template and mRNA)"""
    c = dict(A='red', T='blue', U='pink', G='yellow', C='green'); m = dict(A='U' if show == 'rna' else 'T', T='A', G='C', C='G', U='A'); n = len(sequence); w = 2 / n; o = [Ln([(-1, -.52), (1, -.52)], .10, (30, 118, 82), name='strand1'), Ln([(-1, .52), (1, .52)], .10, (247, 106, 38), name='strand2')]
    for i, b in enumerate(sequence): x = -1 + (i + .5) * w; o += [C('square', c[b], x, -.25, .22, aspect=min(w * 3.4, 1.), name=f'base{i + 1}', text=b), C('square', c[m[b]], x, .25, .22, aspect=min(w * 3.4, 1.), name=f'pair{i + 1}', text=m[b])] + [Ln([(x + (q - (2 if b in 'GC' else 1) / 2) * .05, -.03), (x + (q - (2 if b in 'GC' else 1) / 2) * .05, .03)], .014) for q in range(3 if b in 'GC' else 2)]
    return o
@model
def chromosome(color='purple', color2=None, crossed=False):
    k = color2 or color; o = []
    for s, c in ((-1, color), (1, k)): o += [C('pill', c, s * .22, -.45, .52, rot=90 + s * 14, name='chromatid'), C('pill', c, s * .24, .48, .56, rot=90 - s * 14)]
    if crossed: o += [C('circle', k, -.30, -.78, .13), C('circle', color, .30, -.78, .13)]
    return o + [C('circle', (90, 70, 130), 0, 0, .13, name='centromere')]
@model
def mitosis(stage='metaphase'):
    """prophase metaphase anaphase telophase meiosis1 meiosis2"""
    X = lambda x, y, c, s=.2, r=0: [C('pill', c, x, y, s, rot=62 + r, name='chromosome'), C('pill', c, x, y, s, rot=118 + r), C('circle', (90, 70, 130), x, y, s * .22)]; V = lambda x, y, c, d: [C('pill', c, x - .06, y, .15, rot=90 + d * 35, name='chromatid'), C('pill', c, x + .06, y, .15, rot=90 - d * 35)]; cell = [C('cell', (250, 224, 210), 0, 0, .98, name='cell')]; sp = [Ln([(0, -.92), (x, 0), (0, .92)], .016, (150, 160, 160), smooth=True, name='spindle') for x in (-.6, -.3, 0, .3, .6)]; cc = ('purple', 'orange', 'purple', 'orange')
    if stage == 'prophase': return cell + [q for (x, y, r), c in zip(((-.35, -.25, 20), (.3, -.3, -30), (-.2, .35, 60), (.38, .28, 10)), cc) for q in X(x, y, c, .22, r)]
    if stage == 'metaphase': return cell + sp + [q for x, c in zip((-.54, -.18, .18, .54), cc) for q in X(x, 0, c)]
    if stage == 'anaphase': return cell + sp + [q for x, c in zip((-.45, -.15, .15, .45), cc) for q in V(x, -.42, c, 1) + V(x, .42, c, -1)]
    if stage == 'meiosis1': return cell + sp + [q for x, a, b in ((-.3, 'purple', 'orange'), (.3, 'orange', 'purple')) for q in X(x, -.22, a, .19) + X(x, .22, b, .19)]
    if stage == 'meiosis2': return [q for x in (-.5, .5) for y in (-.5, .5) for q in (C('circle', (250, 224, 210), x, y, .46, name='gamete'), C('pill', 'purple' if x * y > 0 else 'orange', x - .1, y, .18, rot=80), C('pill', 'orange' if y > 0 else 'purple', x + .1, y, .18, rot=100))]
    return [C('circle', (250, 224, 210), 0, -.48, .52, name='daughter1'), C('circle', (250, 224, 210), 0, .48, .52, name='daughter2')] + [C('circle', (236, 200, 224), 0, s * .48, .30, name='nucleus') for s in (-1, 1)] + [C('pill', c, x, s * .48, .11, rot=90, name='chromosome') for s in (-1, 1) for x, c in ((-.13, 'purple'), (-.04, 'orange'), (.05, 'purple'), (.14, 'orange'))]
@model
def protein_chain(n=9, fold=0, bonds=False):
    o = []; P = [((i - (n - 1) / 2) * 2 / n * (1 - fold) + fold * .55 * math.cos(i * 1.15) * (.5 + .5 * i / n), .10 * math.sin(i * 1.7) * (1 - fold) + fold * .55 * math.sin(i * 1.15) * (.5 + .5 * i / n)) for i in range(n)]; cc = ('orange', 'teal', 'purple', 'yellow', 'pink'); return [Ln(P, .05, (120, 128, 126), smooth=True, name='peptide_bonds')] + [C('circle', cc[(i * 3) % 5], x, y, .95 / n + .02, name=f'aa{i + 1}') for i, (x, y) in enumerate(P)]
@model
def polysaccharide(kind='starch', n=8):
    """starch glycogen cellulose"""
    H = lambda x, y, r=.11, c='yellow': C('hexagon', c, x, y, r, name='glucose')
    if kind == 'cellulose': return [q for l in range(3) for q in [Ln([(-1, (l - 1) * .42), (1, (l - 1) * .42)], .04, name='chain')] + [H(-.9 + i * .26, (l - 1) * .42, .11, 'green' if i % 2 else 'yellow') for i in range(8)]] + [Ln([(-.8 + i * .5, y), (-.8 + i * .5, y + .14)], .02, (206, 70, 10), name='hydrogen_bonds') for i in range(4) for y in (-.28, .14)]
    P = [(-.95 + i * .27, .15 * math.sin(i * 1.1)) for i in range(n)]; o = [Ln(P, .035, name='chain')]; br = [(2, -1), (4, 1), (6, -1)] if kind == 'starch' else [(1, -1), (2, 1), (3, -1), (4, 1), (5, -1), (6, 1)]
    for i, s in br: x, y = P[i]; q = [(x + .13 * (j + 1), y + s * .22 * (j + 1)) for j in range(3 if kind == 'starch' else 2)]; o += [Ln([(x, y)] + q, .035, (206, 70, 10), name='branch')] + [H(*p, c='orange') for p in q]
    return o + [H(*p) for p in P]
@model
def triglyceride(unsaturated=True): return [C('square', 'orange', -.82, 0, .72, aspect=.3, name='glycerol')] + [Ln([(-.6, y)] + [(-.45 + i * .15, y + (.05 if i % 2 else -.05) + (max(0, i - 5) * .055 if (unsaturated and q == 2) else 0)) for i in range(10)], .055, (214, 170, 60), name=('unsaturated_tail' if unsaturated and q == 2 else 'fatty_acid')) for q, y in enumerate((-.5, 0, .45))]
@model
def antibody(antigen=False): return [C('pill', 'blue', 0, .45, .52, rot=90, name='constant_region'), C('pill', 'blue', -.34, -.22, .46, rot=48, name='heavy_chain'), C('pill', 'blue', .34, -.22, .46, rot=-48), C('pill', 'teal', -.58, -.20, .30, rot=48, name='light_chain'), C('pill', 'teal', .58, -.20, .30, rot=-48), C('circle', 'orange', -.66, -.62, .12, name='binding_site'), C('circle', 'orange', .66, -.62, .12)] + ([C('triangle', 'red', -.74, -.84, .16, rot=-40, name='antigen'), C('triangle', 'red', .74, -.84, .16, rot=40)] if antigen else [])
@model
def enzyme(substrate='star', bound=False, bend=0., color='orange'): return [C('blob', color, 0, .22, .78, name='enzyme', bend=bend, cut=(substrate, 0, -.5, .5, 180 if substrate == 'star' else 0))] + ([C(substrate, 'green', 0, -.17, .39, rot=180 if substrate == 'star' else 0, name='substrate')] if bound else [])
@model
def atp(charged=True): return [C('pentagon', 'orange', -.18, .12, .24, name='ribose'), C('hexagon', 'teal', -.62, -.12, .28, name='adenine'), Ln([(-.05, .1), (.95 if charged else .55, .1)], .05)] + [C('circle', 'yellow', .22 + i * .33, .1, .15, name=f'phosphate{i + 1}', text='P') for i in range(3 if charged else 2)]
@model
def ribosome(codons=('AUG', 'GCU', 'UAC'), chain=2): return [C('blob', 'purple', 0, -.18, .62, aspect=1.35, name='large_subunit'), C('blob', (190, 160, 236), 0, .46, .34, aspect=2.1, name='small_subunit'), Ln([(-1.15, .36), (1.15, .36)], .06, (206, 70, 10), name='mrna')] + [Tx(c, -.62 + i * .62, .52, .16, name=f'codon{i + 1}') for i, c in enumerate(codons)] + [C('plus', 'yellow', -.22 + i * .44, -.05, .24, name=f'trna{i + 1}') for i in range(2)] + [C('circle', ('orange', 'teal', 'pink', 'green')[i % 4], -.22 - i * .20, -.62 - i * .10, .12, name=f'amino_acid{i + 1}') for i in range(chain + 1)]
# ---- organs and body
@model
def heart(blood=True): return [Ln([(.10, -.55), (.12, -.98)], .24, BLOOD, name='aorta'), Ln([(-.14, -.50), (-.30, -.95)], .20, (80, 110, 200), name='pulmonary_artery'), Ln([(-.55, -.95), (-.52, -.45)], .18, (80, 110, 200), name='vena_cava'), Ln([(.92, -.52), (.55, -.42)], .15, BLOOD, name='pulmonary_vein'), C('heart', (196, 60, 60), 0, .12, .92, name='wall'), C('blob', (90, 120, 206) if blood else 'cream', -.36, -.24, .27, name='right_atrium'), C('drop', (90, 120, 206) if blood else 'cream', -.27, .30, .36, rot=160, name='right_ventricle'), C('blob', (236, 100, 90) if blood else 'cream', .36, -.24, .25, name='left_atrium'), C('drop', (236, 100, 90) if blood else 'cream', .22, .30, .34, rot=-160, name='left_ventricle'), Ln([(-.44, .02), (-.32, .08), (-.20, .02)], .04, PALE, name='tricuspid_valve'), Ln([(.18, .02), (.29, .08), (.42, .02)], .04, PALE, name='bicuspid_valve')]
@model
def lungs(inflated=.5): s = .9 + .12 * inflated; return [Ln([(0, -.98), (0, -.42)], .12, (240, 200, 180), name='trachea'), Ln([(0, -.42), (-.32, -.12)], .08, (240, 200, 180), name='bronchus'), Ln([(0, -.42), (.32, -.12)], .08, (240, 200, 180)), C('bean', 'pink', -.50 * s, .12, .66 * s, rot=80, aspect=.95, name='lung'), C('bean', 'pink', .50 * s, .12, .66 * s, rot=-80, aspect=.95), Ln([(-.30, -.12), (-.42, .10), (-.36, .42)], .04, (206, 110, 110), smooth=True, name='bronchioles'), Ln([(-.40, .06), (-.62, .22)], .035, (206, 110, 110)), Ln([(.30, -.12), (.42, .10), (.36, .42)], .04, (206, 110, 110), smooth=True), Ln([(.40, .06), (.62, .22)], .035, (206, 110, 110)), Ln([(-.98, .92 + .06 * inflated), (0, .72 + .16 * inflated), (.98, .92 + .06 * inflated)], .07, BLOOD, smooth=True, name='diaphragm')]
@model
def alveolus(): return [Ln([(-.24, -.98), (-.2, -.40)], .05, (206, 120, 110), name='bronchiole'), Ln([(.04, -.98), (.0, -.40)], .05, (206, 120, 110))] + [C('circle', (250, 206, 200), .52 * math.cos(math.radians(a)) - .1, .42 * math.sin(math.radians(a)) + .02, .33, name='alveolus') for a in range(-40, 230, 45)] + [C('circle', (254, 236, 232), -.1, -.02, .42, name='air_space'), Ln(circ(-.1, .02, .92, 40, -20, 160), .16, BLOOD, name='capillary')] + [C('circle', (150, 30, 30), -.1 + .92 * math.cos(math.radians(a)), .02 + .92 * math.sin(math.radians(a)), .07, name='red_blood_cell') for a in (0, 35, 70, 105, 140)]
@model
def digestive_system(): return [Ln([(0, -.98), (0, -.42)], .08, (236, 170, 150), name='oesophagus'), C('bean', (226, 110, 100), .28, -.28, .30, rot=30, name='stomach'), C('leaf', (150, 72, 56), -.34, -.34, .46, name='liver'), C('pill', 'yellow', .05, -.02, .20, name='pancreas'), C('drop', 'green', -.22, -.10, .11, name='gall_bladder'), Ln([(-.52, .62), (-.52, .10), (.52, .10), (.52, .66), (.16, .74)], .15, (206, 120, 90), smooth=True, name='large_intestine'), Ln([(.05, .10), (.32, .22), (-.30, .32), (.32, .42), (-.30, .52), (.30, .60), (-.40, .66)], .09, (246, 170, 150), smooth=True, name='small_intestine'), Ln([(.14, .74), (.02, .98)], .12, (206, 120, 90), name='rectum')]
@model
def villus(): return [C('tube', (250, 190, 176), 0, .02, .98, rot=180, aspect=.95, name='epithelium'), C('tube', (254, 228, 216), 0, .10, .84, rot=180, aspect=.80), Ln([(-.14, .95), (-.18, -.2), (0, -.52), (.18, -.2), (.14, .95)], .07, BLOOD, smooth=True, name='capillary'), Ln([(0, .95), (0, -.25)], .09, (246, 206, 90), name='lacteal')] + [Ln([(s * .40, -.55 + i * .18), (s * .50, -.57 + i * .18)], .025, (206, 110, 100), name='microvilli') for i in range(8) for s in (-1, 1)]
@model
def kidney(): return [C('bean', (176, 62, 56), .12, 0, .95, rot=90, aspect=1.05, name='cortex'), C('bean', (226, 120, 104), .10, 0, .70, rot=90, aspect=1.05, name='medulla'), C('leaf', 'cream', -.18, .05, .34, rot=90, name='pelvis'), Ln([(-.22, .10), (-.62, .30), (-.66, .95)], .09, (240, 206, 130), smooth=True, name='ureter'), Ln([(-.98, -.18), (-.30, -.10)], .09, BLOOD, name='renal_artery'), Ln([(-.98, .06), (-.30, .02)], .09, (80, 110, 200), name='renal_vein')]
@model
def nephron(): return [Ln([(-.98, -.86), (-.72, -.72)], .08, BLOOD, name='afferent_arteriole'), Ln([(-.42, -.78), (-.10, -.92)], .05, BLOOD, name='efferent_arteriole'), Ln(circ(-.58, -.60, .30, 40, -30, 300), .06, (214, 160, 70), name='bowmans_capsule'), Ln([(-.70, -.66), (-.56, -.80), (-.46, -.62), (-.62, -.52), (-.70, -.66), (-.52, -.70), (-.60, -.46)], .06, BLOOD, smooth=True, name='glomerulus'), Ln([(-.34, -.44), (-.16, -.62), (.02, -.40), (-.14, -.22), (.04, -.08)], .08, (236, 186, 90), smooth=True, name='proximal_tubule'), Ln([(.04, -.08), (.06, .72), (.20, .88), (.34, .72), (.36, -.16)], .07, (236, 186, 90), smooth=True, name='loop_of_henle'), Ln([(.36, -.16), (.24, -.42), (.46, -.60), (.62, -.40), (.80, -.42)], .08, (236, 186, 90), smooth=True, name='distal_tubule'), Ln([(.82, -.86), (.82, .96)], .12, (214, 140, 60), name='collecting_duct')]
@model
def eye(): return [C('circle', 'white', .05, 0, .90, name='sclera'), C('circle', (200, 226, 240), .10, 0, .78, name='vitreous'), Ln(circ(.05, 0, .84, 40, -115, 115), .05, (226, 120, 70), name='retina'), Ln(circ(-.56, 0, .42, 24, 128, 232), .06, (150, 200, 226), name='cornea'), Ln([(-.68, -.46), (-.62, -.14)], .09, (90, 140, 90), name='iris'), Ln([(-.68, .46), (-.62, .14)], .09, (90, 140, 90)), C('leaf', 'cream', -.48, 0, .34, rot=90, name='lens'), Ln([(-.48, -.34), (-.40, -.62)], .03, (180, 120, 90), name='suspensory_ligament'), Ln([(-.48, .34), (-.40, .62)], .03, (180, 120, 90)), C('circle', (206, 90, 80), -.36, -.68, .09, name='ciliary_muscle'), C('circle', (206, 90, 80), -.36, .68, .09), Ln([(.86, .18), (1.15, .28)], .16, 'yellow', name='optic_nerve'), C('circle', 'yellow', .86, -.02, .05, name='fovea')]
@model
def brain(): return [C('cloud', 'pink', -.05, -.15, .92, name='cerebrum'), C('blob', (206, 120, 140), .48, .42, .26, name='cerebellum'), Ln([(.18, .32), (.26, .92)], .16, (226, 150, 160), name='medulla'), C('circle', 'orange', .0, .28, .10, name='hypothalamus'), C('drop', 'yellow', -.06, .50, .10, name='pituitary')] + [Ln([(-.6 + i * .25, -.42 + .1 * (i % 2)), (-.48 + i * .25, -.22), (-.62 + i * .25, -.02)], .035, (206, 100, 124), smooth=True) for i in range(5)]
@model
def skin(hot=0): return [C('square', (246, 196, 170), 0, 0, .98, name='dermis', aspect=1.1), Ln([(-1.05, -.72), (1.05, -.72)], .20, (226, 160, 130), name='epidermis'), Ln([(-.40, .35), (-.30, -.98)], .05, (110, 70, 50), name='hair'), Ln([(-.40, .30), (-.62, .02)], .06, BLOOD, name='hair_erector_muscle'), Ln([(.62, -.84), (.62, .30), (.48, .44), (.70, .52), (.50, .62)], .06, (90, 150, 210), smooth=True, name='sweat_gland'), Ln([(-1., .12), (-.2, -.30 - .14 * hot), (.35, -.30 - .14 * hot), (1., .12)], .05 + .06 * hot, BLOOD, smooth=True, name='capillary'), Ln([(-1.05, .82), (1.05, .82)], .22, (250, 224, 140), name='fat')] + ([C('drop', WATER, .62, -1.02, .09, name='sweat')] if hot > .3 else [])
@model
def blood_vessel(kind='artery'): w = dict(artery=(.92, .42), vein=(.86, .60), capillary=(.50, .42))[kind]; return [C('circle', (206, 90, 80) if kind != 'vein' else (120, 120, 200), 0, 0, w[0], name='wall')] + ([C('circle', (236, 150, 130), 0, 0, (w[0] + w[1]) / 2, name='muscle')] if kind != 'capillary' else []) + [C('circle' if kind != 'vein' else 'blob', (130, 24, 24), 0, 0, w[1], name='lumen')] + [C('circle', (226, 60, 56), x * w[1], y * w[1], .10, name='red_blood_cell') for x, y in ((-.3, -.2), (.25, .3), (.3, -.35), (-.2, .4))]
@model
def joint(): return [C('pill', 'cream', 0, -.55, .50, rot=90, name='bone'), C('pill', 'cream', 0, .55, .50, rot=90), Ln([(-.19, -.14), (0, -.04), (.19, -.14)], .08, (150, 206, 226), smooth=True, name='cartilage'), Ln([(-.19, .15), (0, .05), (.19, .15)], .08, (150, 206, 226), smooth=True), Ln([(-.36, -.35), (-.50, 0), (-.36, .35)], .06, (226, 150, 130), smooth=True, name='ligament'), Ln([(.36, -.35), (.50, 0), (.36, .35)], .06, (226, 150, 130), smooth=True)]
@model
def arm(bent=.5):
    a = math.radians(10 - 95 * bent); ex, ey = -.45, .55; hx, hy = ex + 1.25 * math.cos(a), ey + 1.25 * math.sin(a); return [Ln([(-.45, -.85), (ex, ey)], .17, 'cream', name='humerus'), Ln([(ex, ey), (hx, hy)], .15, 'cream', name='radius'), Ln([(-.40, -.75), (-.18 + .10 * bent, -.10), (ex + .35 * math.cos(a), ey + .35 * math.sin(a))], .17 + .12 * bent, BLOOD, smooth=True, name='biceps'), Ln([(-.52, -.75), (-.74 + .04 * bent, -.10), (ex - .10, ey + .08)], .24 - .10 * bent, (226, 110, 100), smooth=True, name='triceps'), C('circle', 'cream', ex, ey, .13, name='elbow'), C('circle', SKIN, hx, hy, .13, name='hand')]
@model
def sarcomere(contracted=0.): c = .30 * contracted; return [Ln([(-.98 + c, -.7), (-.98 + c, .7)], .06, name='z_line'), Ln([(.98 - c, -.7), (.98 - c, .7)], .06)] + [Ln([(s * (.96 - c), y), (s * (.28 - c), y)], .05, (247, 106, 38), name='actin') for s in (-1, 1) for y in (-.6, -.2, .2, .6)] + [Ln([(-.55, y), (.55, y)], .10, (110, 74, 200), name='myosin') for y in (-.4, 0, .4)]
@model
def body(): return [Ln([(0, -.70), (0, -.45)], .14, SKIN), C('circle', SKIN, 0, -.78, .20, name='head'), C('tube', SKIN, 0, -.08, .44, aspect=1.25, name='torso'), Ln([(-.20, -.42), (-.46, .05), (-.44, .30)], .12, SKIN, smooth=True, name='arm'), Ln([(.20, -.42), (.46, .05), (.44, .30)], .12, SKIN, smooth=True), Ln([(-.12, .28), (-.16, .95)], .16, SKIN, name='leg'), Ln([(.12, .28), (.16, .95)], .16, SKIN)]
@model
def female_reproductive(): return [C('drop', 'pink', 0, .10, .52, rot=180, aspect=1.15, name='uterus'), Ln([(-.30, -.22), (-.68, -.46), (-.86, -.12)], .08, (226, 130, 150), smooth=True, name='oviduct'), Ln([(.30, -.22), (.68, -.46), (.86, -.12)], .08, (226, 130, 150), smooth=True), C('circle', 'cream', -.80, .06, .15, name='ovary'), C('circle', 'cream', .80, .06, .15), Ln([(0, .52), (0, .95)], .16, (226, 130, 150), name='vagina'), Ln([(-.10, .52), (.10, .52)], .05, (150, 60, 80), name='cervix')]
@model
def male_reproductive(): return [C('circle', (240, 206, 130), .05, -.55, .28, name='bladder'), C('circle', 'orange', .05, -.18, .14, name='prostate'), Ln([(.05, -.05), (-.10, .20), (-.45, .50)], .12, SKIN, smooth=True, name='urethra'), Ln([(.35, .46), (.52, -.10), (.30, -.50), (.10, -.20)], .05, (90, 130, 210), smooth=True, name='sperm_duct'), C('circle', 'pink', .35, .62, .22, name='testis')]
@model
def foetus(): return [C('circle', (240, 190, 190), 0, 0, .98, name='uterus'), C('circle', (206, 230, 242), .02, .04, .82, name='amniotic_fluid'), C('blob', (176, 60, 70), -.62, -.36, .32, name='placenta'), Ln([(-.42, -.24), (-.18, -.02), (-.22, .20), (.02, .22)], .06, (120, 110, 210), smooth=True, name='umbilical_cord'), C('circle', SKIN, .20, -.26, .24, name='head'), C('bean', SKIN, .14, .20, .34, rot=70, name='body')]
# ---- plants and ecology
@model
def leaf_section():
    o = [Ln([(-1.05, -.88), (1.05, -.88)], .05, (190, 220, 130), name='waxy_cuticle')] + [C('square', (206, 230, 170), -.88 + i * .35, -.74, .11, aspect=1.5, name='upper_epidermis') for i in range(6)] + [C('square', (110, 180, 80), -.90 + i * .26, -.30, .30, aspect=.40, name='palisade') for i in range(8)] + [C('circle', (40, 122, 54), -.90 + i * .26 + s * .05, -.48 + q * .18, .035, name='chloroplast') for i in range(8) for q in range(3) for s in (-1, 1)] + [C('blob', (150, 206, 110), x, y, .15, name='spongy') for x, y in ((-.85, .15), (-.52, .30), (-.80, .48), (.10, .22), (.42, .14), (.30, .46), (.72, .32), (.90, .06), (.86, .54), (-.10, .50))]
    return o + [C('circle', (240, 226, 190), -.22, .14, .17, name='vascular_bundle'), C('circle', (90, 130, 210), -.22, .08, .07, name='xylem'), C('circle', (240, 160, 60), -.22, .22, .06, name='phloem')] + [C('square', (206, 230, 170), x, .78, .11, aspect=1.4, name='lower_epidermis') for x in (-.88, -.53, -.18, .52, .88)] + [C('bean', (110, 180, 80), .10, .80, .10, rot=90, name='guard_cell'), C('bean', (110, 180, 80), .26, .80, .10, rot=-90)]
@model
def flower(): return [Ln([(0, .30), (0, .98)], .08, (80, 150, 80), name='stem')] + [C('leaf', 'pink', .52 * math.cos(math.radians(a)), .52 * math.sin(math.radians(a)) - .05, .46, rot=a, name='petal') for a in (200, 235, 305, 340)] + [C('leaf', (90, 170, 90), .30 * math.cos(math.radians(a)), .30 * math.sin(math.radians(a)) + .15, .28, rot=a, name='sepal') for a in (20, 160)] + [q for s in (-1, 1) for q in (Ln([(s * .08, .12), (s * .26, -.42)], .03, (200, 200, 120), name='filament'), C('pill', 'yellow', s * .27, -.48, .10, rot=90, name='anther'))] + [Ln([(0, .10), (0, -.45)], .06, (130, 190, 90), name='style'), C('circle', (160, 210, 100), 0, -.50, .08, name='stigma'), C('drop', (110, 180, 80), 0, .14, .24, name='ovary'), C('circle', 'white', 0, .20, .07, name='ovule')]
@model
def seedling(): return [Ln([(-1.05, .22), (1.05, .22)], .05, (150, 92, 56), name='soil'), C('bean', (190, 140, 90), 0, .42, .20, name='seed'), Ln([(0, .40), (.03, .05), (0, -.45)], .06, (110, 180, 80), smooth=True, name='shoot'), C('leaf', (110, 190, 90), -.24, -.52, .26, rot=20, name='leaf'), C('leaf', (110, 190, 90), .24, -.52, .26, rot=-20), Ln([(0, .50), (-.03, .95)], .05, (226, 206, 160), name='root')] + [Ln([(-.02, .62 + i * .12), (s * .22, .72 + i * .10)], .025, (226, 206, 160), name='root_hairs') for i in range(2) for s in (-1, 1)]
@model
def stem_section(root=False):
    o = [C('circle', (170, 206, 120), 0, 0, .98, name='epidermis'), C('circle', (222, 238, 186), 0, 0, .88, name='cortex')]
    if root: return o + [C('circle', (240, 226, 190), 0, 0, .42, name='endodermis'), C('plus', (90, 130, 210), 0, 0, .30, name='xylem')] + [C('circle', (240, 160, 60), .26 * math.cos(a), .26 * math.sin(a), .08, name='phloem') for a in (.785, 2.356, 3.927, 5.498)]
    return o + [q for i in range(8) for a in (i * .7854,) for q in (C('drop', (240, 160, 60), .66 * math.cos(a), .66 * math.sin(a), .13, rot=math.degrees(a) + 90, name='phloem'), C('circle', (90, 130, 210), .50 * math.cos(a), .50 * math.sin(a), .10, name='xylem'))]
@model
def food_chain(names=('grass', 'grasshopper', 'frog', 'snake')): n = len(names); w = 2.2 / n; cc = ('green', 'yellow', 'teal', 'orange', 'red'); return [q for i, nm in enumerate(names) for q in ([C('circle', cc[i % 5], -1.1 + (i + .5) * w, 0, w * .33, name=nm.replace(' ', '_')), Tx(nm, -1.1 + (i + .5) * w, .30, .12)] + ([Ln([(-1.1 + (i + .5) * w + w * .36, 0), (-1.1 + (i + 1.5) * w - w * .42, 0)], .04, head=True, name=f'arrow{i + 1}')] if i < n - 1 else []))]
@model
def pyramid(levels=('producer', 'primary consumer', 'secondary consumer', 'tertiary consumer')): n = len(levels); h = 1.7 / n; cc = ('green', 'yellow', 'orange', 'red', 'purple'); return [q for i, l in enumerate(levels) for q in (C('square', cc[i % 5], 0, .85 - (i + .5) * h, h * .56, aspect=(1.02 - i / n * .74) / (h * .56) / .86, name=l.replace(' ', '_')), Tx(l, 0, .85 - (i + .5) * h, .12, PALE if i != 1 else INK) if i < 2 else Tx(l, 1.02 - i / n * .74 + .06, .85 - (i + .5) * h, .12, align='left'))]
@model
def dish(clear=.4, colonies=26): rng = np.random.default_rng(4); P = [(r * math.cos(a), r * math.sin(a)) for r, a in zip(.86 * np.sqrt(rng.uniform(0, 1, colonies)), rng.uniform(0, 6.28, colonies))]; return [C('circle', (232, 240, 236), 0, 0, .98, name='dish'), C('circle', (250, 236, 190), 0, 0, .90, name='agar')] + [C('circle', 'orange', x, y, .05, name='bacteria') for x, y in P if math.hypot(x, y) > clear + .05] + ([Ln(circ(0, 0, clear), .02, (206, 70, 10), name='zone'), C('circle', 'white', 0, 0, .13, name='antibiotic')] if clear > .05 else [])
@model
def tooth(): return [C('square', 'white', 0, -.42, .50, aspect=1.12, name='enamel'), C('drop', (246, 226, 176), -.28, .40, .56, rot=180, aspect=.8, name='cementum'), C('drop', (246, 226, 176), .28, .40, .56, rot=180, aspect=.8), C('square', (246, 226, 176), 0, -.22, .42, aspect=1.05, name='dentine'), C('blob', (232, 96, 96), 0, -.14, .23, aspect=1.2, name='pulp'), Ln([(-.14, -.05), (-.28, .75)], .05, (90, 110, 210), name='nerve'), Ln([(.14, -.05), (.28, .75)], .05, BLOOD, name='blood_vessel'), Ln([(-1., .16), (-.58, .10)], .16, 'pink', name='gum'), Ln([(1., .16), (.58, .10)], .16, 'pink')]
@model
def ear(): return [C('bean', SKIN, -.86, -.02, .52, rot=90, aspect=.8, name='pinna'), Ln([(-.70, 0), (-.18, 0)], .20, (250, 214, 196), name='ear_canal'), Ln([(-.14, -.20), (-.10, .20)], .05, (206, 70, 10), name='eardrum'), C('drop', 'cream', .02, -.10, .11, rot=100, name='ossicles'), C('circle', 'cream', .15, -.12, .06), C('triangle', 'cream', .27, -.08, .07, rot=90), Ln(circ(.50, -.38, .22, 40), .055, 'purple', name='semicircular_canals'), Ln(oval(.56, -.36, .10, .24), .055, 'purple'), Ln([(.62 + .30 * (1 - i / 40) * math.cos(i * .36), .20 + .28 * (1 - i / 40) * math.sin(i * .36)) for i in range(38)], .06, 'orange', smooth=True, name='cochlea'), Ln([(.86, .02), (1.12, -.12)], .11, 'yellow', name='auditory_nerve'), Ln([(.05, .22), (-.02, .85)], .07, SKIN, name='eustachian_tube')]
@model
def gill(): return [Ln([(-.75, -.9), (-.75, .9)], .20, 'cream', name='gill_arch')] + [q for i in range(6) for y in (-.72 + i * .29,) for q in ([Ln([(-.66, y), (.75, y + .06)], .09, (226, 90, 90), name='filament')] + [Ln([(-.45 + j * .17, y - .09), (-.45 + j * .17, y + .13)], .035, (246, 150, 150), name='lamellae') for j in range(7)])]
@model
def insect_trachea(): return [Ln([(-1., -.35), (-1., .35)], .10, (150, 92, 56), name='exoskeleton'), C('circle', (60, 50, 46), -.97, 0, .11, name='spiracle'), Ln([(-.92, 0), (-.25, 0)], .16, (150, 206, 236), name='trachea')] + [Ln([(-.25, 0), (.15, y * .6), (.55, y)], .055, (150, 206, 236), smooth=True, name='tracheole') for y in (-.55, 0, .55)] + [C('blob', 'pink', .78, y, .20, name='muscle_cell') for y in (-.55, 0, .55)]
@model
def cycle(names=('A', 'B', 'C', 'D'), active=-1, shown=99, center=''):
    n = len(names); R = .80; o = []; cc = ('green', 'orange', 'purple', 'teal', 'yellow', 'pink', 'blue')
    for i in range(n):
        a = -90 + 360 * i / n; b = a + 360 / n; g = 24 if n < 6 else 18
        if i < shown: o.append(Ln(circ(0, 0, R, 24, a + g, b - g - 3), .045, (206, 70, 10) if active == i else INK, head=True, name=f'arrow{i + 1}'))
    for i, t in enumerate(names):
        a = math.radians(-90 + 360 * i / n); x, y = R * math.cos(a), R * math.sin(a)
        if i <= shown: o += [C('circle', cc[i % 7], x, y, .21 if n < 7 else .17, name=f'step{i + 1}'), Tx(t, x, y + (-.30 if y < -.3 else .31), .125)] if len(t) > 5 else [C('circle', cc[i % 7], x, y, .24 if n < 7 else .19, name=f'step{i + 1}', text=t)]
    return o + ([Tx(center, 0, 0, .16)] if center else [])
@model
def pathway(steps=('stimulus', 'receptor', 'response'), shown=99, active=-1, vertical=False):
    n = len(steps); o = []; cc = ('green', 'orange', 'purple', 'teal', 'yellow', 'pink', 'blue'); w = 2.7 / n; h = 1.9 / n
    for i, t in enumerate(steps):
        if i > shown: break
        x, y = ((0, -.95 + (i + .5) * h) if vertical else (-1.35 + (i + .5) * w, 0)); hw, hh = ((.80, h * .33) if vertical else (w * .40, .20)); c = clay.COLORS[cc[i % 7]] if active in (-1, i) else (206, 214, 208); o += [C('square', c, x, y, hh * 1.16, aspect=hw / hh, name=f'step{i + 1}'), Tx(t, x, y, min(.15, hw * 2 / max(len(t), 1) * 1.65, hh * .95), PALE if (active in (-1, i) and cc[i % 7] != 'yellow') else INK)]
        if i < min(n - 1, shown): o.append(Ln([(0, y + h * .36), (0, y + h * .56)] if vertical else [(x + w * .42, 0), (x + w * .54, 0)], .035, head=True, name=f'arrow{i + 1}'))
    return o
@model
def pedigree(rows=((('m', 0), ('f', 1)), (('f', 0), ('m', 1), ('f', 0)))):
    """each person is [m or f, affected 0 or 1]; row 1 is a couple, row 2 their children"""
    o = [Ln([(-.42, -.55), (.42, -.55)], .03), Ln([(0, -.55), (0, 0)], .03)]; k = len(rows[1]); X = [(i - (k - 1) / 2) * 1.8 / k for i in range(k)]; o += [Ln([(X[0], 0), (X[-1], 0)], .03)] + [Ln([(x, 0), (x, .35)], .03) for x in X]
    for y, xs, r in ((-.55, (-.42, .42), rows[0]), (.55, X, rows[1])): o += [C('square' if s == 'm' else 'circle', 'orange' if a else 'cream', x, y, .21, name=f'person{i + 1}_{1 if y < 0 else 2}') for i, (x, (s, a)) in enumerate(zip(xs, r))]
    return o
@model
def gel(lanes=((.2, .5, .8), (.35, .8), (.2, .65)), run=1.): n = len(lanes); return [C('square', (196, 224, 236), 0, 0, 1., aspect=.95, name='gel')] + [q for i, l in enumerate(lanes) for x in (-.62 + i * 1.24 / max(n - 1, 1),) for q in [Ln([(x - .13, -.74), (x + .13, -.74)], .05, (110, 140, 150), name='well')] + [Ln([(x - .13, -.70 + 1.45 * b * run), (x + .13, -.70 + 1.45 * b * run)], .07, (110, 74, 200), name=f'lane{i + 1}') for b in l]] + [Tx('−', 0, -1.02, .2, (50, 110, 200), name='negative'), Tx('+', 0, 1.02, .2, (206, 70, 10), name='positive')]
@model
def plasmid(gene=True, cut=0): g = 14 * cut; return [Ln(circ(0, 0, .70, 60, -90 + 22 + g, 270 - 22 - g), .13, 'teal', name='plasmid')] + ([Ln(circ(0, -.30 * cut, .70, 14, -90 - 20, -90 + 20), .13, 'orange', name='gene')] if gene else []) + [C('triangle', 'yellow', s * (.30 + .06 * cut), -.66, .07, name='restriction_site') for s in (-1, 1)] + [Ln(circ(0, 0, .70, 12, 60, 100), .13, 'purple', name='marker_gene')]
@model
def pcr(stage=1):
    o = []; y = .16 + .30 * (stage >= 1); o += [Ln([(-.95, -y), (.95, -y)], .08, (30, 118, 82), name='strand1'), Ln([(-.95, y), (.95, y)], .08, (247, 106, 38), name='strand2')]
    if stage < 1: o += [Ln([(-.85 + i * .19, -y), (-.85 + i * .19, y)], .03, (150, 160, 160), name='bases') for i in range(10)]
    if stage >= 2: o += [Ln([(-.95, -y + .18), (-.55 if stage == 2 else .90, -y + .18)], .08, 'blue', name='primer1'), Ln([(.95, y - .18), (.55 if stage == 2 else -.90, y - .18)], .08, 'blue', name='primer2')]
    if stage >= 3: o += [C('blob', 'purple', .62, -y + .14, .17, name='polymerase'), C('blob', 'purple', -.62, y - .14, .17)]
    return o
@model
def tree(tips=('A', 'B', 'C', 'D')): n = len(tips); X = [-.9 + 1.8 * i / (n - 1) for i in range(n)]; return [q for i in range(1, n) for y in (.75 - .0 - (n - 1 - i) * 0 - i * 0,) for q in ()] + [Ln([(X[-1], -.6), ((X[0] + X[-1]) / 2, .85)], .035, name='branch')] + [Ln([(X[i], -.6), ((X[i] + X[-1]) / 2 if i else (X[0] + X[-1]) / 2, -.6 + 1.45 * (X[-1] - X[i]) / (X[-1] - X[0]))], .035) for i in range(n - 1)] + [Tx(t, x, -.76, .14, name=t.replace(' ', '_')) for t, x in zip(tips, X)] + [C('circle', 'orange', (X[0] + X[-1]) / 2, .85, .06, name='common_ancestor')]
@model
def potometer(bubble=.5): return [C('leaf', 'green', -.62 + dx, -.62 + dy, .28, rot=r, name='leaf') for dx, dy, r in ((-.2, 0, 200), (.2, 0, -20), (-.16, -.25, 220), (.16, -.25, -40))] + [Ln([(-.62, -.80), (-.62, .10)], .06, (110, 150, 80), name='shoot'), Ln([(-.62, -.05), (-.62, .45), (.95, .45), (.95, .85)], .09, (190, 220, 232), name='capillary_tube'), C('pill', 'white', .80 - 1.1 * bubble, .45, .08, name='air_bubble')] + [Ln([(-.35 + i * .14, .54), (-.35 + i * .14, .64)], .018) for i in range(9)] + _vessel([(.70, .70), (.70, .98), (1.18, .98), (1.18, .70)], [(.72, .78), (1.16, .78), (1.16, .96), (.72, .96)], WATER)
# --------------------------------------------------------------- more chemistry
@model
def titration(fill=.6, colour='pink'): return move(burette(fill), .72, 0, -.42) + move(flask(.38, clay.COLORS.get(colour, WATER) if isinstance(colour, str) else colour), .50, 0, .68)
@model
def energy_levels(levels=(('Na(s) + ½Cl₂(g)', 0.), ('Na⁺(g) + Cl⁻(g)', .8), ('NaCl(s)', -.8)), arrows=((0, 1), (1, 2)), shown=99):
    """horizontal levels with heights -1 to 1, and arrows between them: Born-Haber, Hess and enthalpy diagrams"""
    n = len(levels); o = []
    for i, (t, h) in enumerate(levels):
        if i <= shown: o += [Ln([(-.95, -h * .85), (.55, -h * .85)], .035, name=f'level{i + 1}'), Tx(t, -.90, -h * .85 - .10, .115, align='left')]
    for i, (a, b) in enumerate(arrows):
        if max(a, b) <= shown: x = -.05 + i * .5 / max(len(arrows), 1); y0, y1 = -levels[a][1] * .85, -levels[b][1] * .85; s = 1 if y1 > y0 else -1; o.append(Ln([(x, y0 + s * .02), (x, y1 - s * .08)], .035, (206, 70, 10) if s < 0 else (50, 110, 200), head=True, name=f'arrow{i + 1}'))
    return o
@model
def formula_triangle(top='m', left='n', right='M', cover=''):
    o = [Ln([(0, -.85), (.98, .80), (-.98, .80)], .045, closed=True, fill=PALE, name='triangle'), Ln([(-.49, -.02), (.49, -.02)], .035), Ln([(0, -.02), (0, .80)], .035)]
    for t, x, y, n in ((top, 0, -.28, 'top'), (left, -.42, .44, 'left'), (right, .42, .44, 'right')): o.append(Tx(t, x, y, min(.32, .9 / max(len(t), 1)), (206, 70, 10) if cover == n else INK, name=n)) if cover != n else o.append(C('circle', 'orange', x, y, .20, name=n, text='?'))
    return o
@model
def cis_trans(kind='cis', group='CH₃'): t = 1 if kind == 'trans' else -1; return [Ln([(-.30, -.05), (.30, -.05)], .05, name='double_bond'), Ln([(-.30, .05), (.30, .05)], .05)] + [q for x, y, g in ((-.72, -.55, group), (-.72, .55, 'H'), (.72, -.55 * -t, group), (.72, .55 * -t, 'H')) for q in (Ln([(math.copysign(.48, x), y * .22), (x * .86, y * .74)], .045), Tx(g, x * 1.12, y * 1.12, .22, (206, 70, 10) if g != 'H' else INK, name='group' if g != 'H' else 'hydrogen'))] + [Tx('C', -.40, 0, .24), Tx('C', .40, 0, .24)]
@model
def optical_isomers(centre='C', groups=('H', 'CH₃', 'OH', 'COOH')): a = move(tetrahedral(centre, groups), .50, -.74, 0); b = move(tetrahedral(centre, groups), .50, -.74, 0); [(p.update(P=[(-x, y) for x, y in p['P']]) if p['k'] == 'line' else p.update(x=-p['x'])) for p in b]; return a + b + [Ln([(0, -.8 + i * .18), (0, -.72 + i * .18)], .022, (50, 110, 200), name='mirror') for i in range(10)]
@model
def hydrogen_bonds(): return move(molecule('H2O'), .46, -.52, -.30) + move(molecule('H2O'), .46, .52, .36) + [Ln([(-.16 + i * .085, -.10 + i * .055), (-.12 + i * .085, -.075 + i * .055)], .028, (206, 70, 10), name='hydrogen_bond') for i in range(5)] + [Tx('δ+', -.06, -.30, .13, (206, 70, 10), name='delta_plus'), Tx('δ−', .52, -.02, .13, (50, 110, 200), name='delta_minus')]
@model
def blast_furnace(): return [Ln([(-.34, -.86), (-.62, .34), (-.42, .90), (.42, .90), (.62, .34), (.34, -.86)], .06, (110, 90, 80), closed=True, fill=(236, 214, 196), name='furnace'), C('flame', 'orange', 0, .22, .42, name='hot_zone'), Ln([(-.45, .76), (.45, .76)], .16, (246, 130, 40), name='molten_iron'), Ln([(-.48, .60), (.48, .60)], .09, (150, 140, 130), name='slag'), Ln([(-1.05, .46), (-.66, .46)], .08, (90, 140, 210), head=True, name='hot_air'), Ln([(1.05, .46), (.66, .46)], .08, (90, 140, 210), head=True), Ln([(0, -1.25), (0, -.95)], .07, (110, 74, 50), head=True, name='ore_coke_limestone'), Ln([(.50, .80), (.95, .86)], .07, (246, 130, 40), head=True, name='iron_out')]
@model
def fuel_cell(): return [C('square', 'grey', -.36, 0, .62, aspect=.26, name='anode'), C('square', 'grey', .36, 0, .62, aspect=.26, name='cathode'), Ln([(-.16, -.5), (.16, -.5), (.16, .5), (-.16, .5)], .02, (190, 220, 236), closed=True, fill=(206, 230, 242), name='membrane'), Ln([(-1.1, -.25), (-.62, -.25)], .06, (120, 170, 226), head=True, name='hydrogen_in'), Ln([(1.1, -.25), (.62, -.25)], .06, (226, 90, 70), head=True, name='oxygen_in'), Ln([(.62, .30), (1.1, .42)], .06, WATER, head=True, name='water_out'), Ln([(-.36, -.60), (-.36, -.92), (.36, -.92), (.36, -.60)], .035, name='circuit'), C('circle', 'yellow', 0, -.92, .13, name='lamp')] + [C('circle', 'orange', -.08 + .08 * i, -.2 + .2 * i, .05, name='hydrogen_ions', text='+') for i in range(3)]
@model
def calorimeter(): return move(_vessel([(-.5, -.8), (-.5, .5), (.5, .5), (.5, -.8)], [(-.48, -.35), (.48, -.35), (.48, .48), (-.48, .48)], WATER) + [Ln([(.18, -1.15), (.18, .25)], .05, (206, 70, 10), name='thermometer'), C('flame', 'orange', 0, .82, .22, name='flame'), C('square', 'purple', 0, 1.22, .20, aspect=1.2, name='spirit_burner')], .82, 0, -.08)
@model
def filtration(): return [Ln([(-.62, -.80), (-.08, -.12), (-.08, .30)], .035, (92, 128, 128), name='funnel'), Ln([(.62, -.80), (.08, -.12), (.08, .30)], .035, (92, 128, 128)), Ln([(-.46, -.66), (0, -.16), (.46, -.66)], .035, PALE, closed=True, fill=(236, 226, 196), name='filter_paper'), C('blob', 'brown', 0, -.42, .17, name='residue'), C('drop', WATER, 0, .42, .07)] + move(beaker(.35), .48, 0, .82)[:]
# =============================================================== TABLES AND CHARTS
@model
def punnett(mother=('B', 'b'), father=('B', 'b'), shown=4, dominant_color='green', recessive_color='cream'):
    o = []; w = .62; X, Y = (-.10, .52), (-.08, .54)
    for i, a in enumerate(mother): o.append(C('circle', 'pink', X[i], -.72, .20, name=f'mother{i + 1}', text=a))
    for j, b in enumerate(father): o.append(C('circle', 'blue', -.72, Y[j], .20, name=f'father{j + 1}', text=b))
    for q in range(4):
        i, j = q % 2, q // 2; g = ''.join(sorted((mother[i], father[j]), key=lambda s: (s.lower(), s.islower()))); x, y = X[i], Y[j]; o.append(Ln([(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)], .025, closed=True, fill=PALE))
        if q < shown: o.append(C('circle', dominant_color if any(s.isupper() for s in g) else recessive_color, x, y, .25, name=f'child{q + 1}', text=g))
    return o
@model
def table(rows=(('Feature', 'Artery', 'Vein'), ('Wall', 'thick', 'thin')), shown=99, highlight=None):
    R, K = len(rows), len(rows[0]); w, h = 2.5 / K, min(.34, 1.9 / R); o = []
    for i, r in enumerate(rows):
        if i > shown: break
        for j, t in enumerate(r): x, y = -1.25 + (j + .5) * w, (i - (R - 1) / 2) * h; col = (14, 84, 60) if i == 0 else (250, 226, 200) if highlight == i else (252, 250, 244) if i % 2 else (240, 244, 238); o += [Ln([(x - w * .49, y - h * .46), (x + w * .49, y - h * .46), (x + w * .49, y + h * .46), (x - w * .49, y + h * .46)], .004, col, closed=True, fill=col, name=f'cell{i}_{j}'), Tx(str(t), x, y, min(.135, h * .42, w / max(len(str(t)), 1) * 1.55), PALE if i == 0 else INK)]
    return o
@model
def bars(values=(('A', .4), ('B', .9)), grow=1., unit='', colors=('teal', 'orange', 'purple', 'yellow', 'green')):
    n = len(values); w = 1.9 / n; m = max(v for _, v in values); return [Ln([(-1, -.85), (-1, .75), (1.02, .75)], .025)] + [q for i, (nm, v) in enumerate(values) for h in (1.45 * v / m * grow,) for q in ((C('square', colors[i % 5], -.95 + (i + .5) * w, .74 - h / 2, max(h / 2 * 1.16, .02), aspect=min(w * .32 / max(h / 2, .02), 60), name=f'bar{i + 1}'),) if h > .03 else ()) + (Tx(nm, -.95 + (i + .5) * w, .89, .12), Tx(f'{v:g}{unit}', -.95 + (i + .5) * w, .66 - h, .12) if grow > .95 else Tx('', 0, 0, .1))]
def build(name, params):
    f = M[name]; import inspect; ok = set(inspect.signature(f).parameters); return f(**{k: (tuple(map(tuple, v)) if isinstance(v, list) and v and isinstance(v[0], list) else v) for k, v in params.items() if k in ok})
def options(name): import inspect; return list(inspect.signature(M[name]).parameters)
def anchors(parts): return sorted({p['name'] for p in parts if p.get('name')})
