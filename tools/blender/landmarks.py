# blender -b -P landmarks.py -- <work dir> <out.glb> <name>
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photomodel import Model
import numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; T, OUT, NAME = A[:3]; m = Model(NAME); tex = lambda n: f'{T}/tex/{n}.png'
PI = math.pi

def tower():
    t = m.image(tex('tower')); at = json.load(open(f'{T}/tower.json')); stone = m.colour('stone', (150, 132, 112)); dark = m.colour('dome', (112, 100, 86)); yel = m.colour('plaster', (206, 170, 104)); b = m.box
    b(0, 0, 0, 9.6, 9.6, 0.5, stone); b(0, 0, 0.5, 8.6, 8.6, 7.6, t, at['g'], stone, 8.1, 8.1); b(0, 0, 8.1, 8.7, 8.7, 0.45, t, at['corn'], stone); b(0, 0, 8.55, 7.8, 7.8, 7.4, t, at['l2'], stone, 7.5, 7.5); b(0, 0, 15.95, 8.2, 8.2, 0.4, t, at['corn'], stone)
    b(0, 0, 16.35, 6.5, 6.5, 5.4, t, at['l3'], stone, 6.3, 6.3); b(0, 0, 21.0, 6.6, 6.6, 1.6, t, at['bal'], stone, 8.9, 8.9); b(0, 0, 22.6, 8.9, 8.9, 1.0, t, [at['bal'][0], (at['bal'][1] + at['bal'][3]) / 2, at['bal'][2], at['bal'][3]], stone)
    b(0, 0, 23.0, 6.5, 6.5, 3.7, t, at['clock'], stone); b(0, 0, 26.7, 7.3, 7.3, 0.45, t, at['corn'], stone); m.spin(0, 0, [(3.4, 27.1), (3.35, 29.6)], yel, 8, rot=PI / 8, smooth=False)
    for i in range(4):
        a = i * PI / 2; x, y = math.sin(a) * 2.75, -math.cos(a) * 2.75; b(x, y, 27.1, 1.7, 1.3, 2.3, t, at['kiosk'], stone, ang=a); m.spin(x, y, [(1.15, 29.4), (1.2, 29.55), (0.95, 30.1), (0.4, 30.55), (0.02, 30.7)], dark, 12)
        q = a + PI / 4; x, y = math.sin(q) * 3.7, -math.cos(q) * 3.7; m.spin(x, y, [(0.4, 27.1), (0.4, 28.3), (0.62, 28.4), (0.45, 28.9), (0.02, 29.3)], stone, 8)
    m.spin(0, 0, [(3.75, 29.6), (3.8, 29.8), (3.35, 30.0), (3.25, 30.9), (2.7, 32.1), (1.7, 33.0), (0.7, 33.5), (0.5, 33.9), (0.16, 34.1), (0.3, 34.5), (0.02, 35.5)], dark, 20); m.solid.append([-4.6, -4.6, 4.6, 4.6, 26])

def mandvi():
    w = m.image(tex('mandvi_wall')); t = m.image(tex('mandvi_top')); white = m.colour('white', (232, 226, 214)); shade = m.colour('inside', (196, 188, 174)); brown = m.colour('eaves', (132, 84, 60)); iron = m.colour('iron', (62, 44, 38)); s = 18 / 2336; PW = 1168; GY = 2300
    arch = lambda c, hw, x: 1545 + 40 * abs(x - c) / hw + (1 - math.sqrt(max(0, 1 - ((x - c) / hw) ** 2))) * 262
    def side(turn):
        c, q = math.cos(turn), math.sin(turn); R = lambda x, y, z: (x * c - y * q, x * q + y * c, z); H = 9.0; D = 1.5
        for sg in (1, -1):
            xs = sorted({0, *[252 * i / 9 for i in range(10)], 380, 517, *[517 + 470 * i / 16 for i in range(17)], 1168})
            for a, b in zip(xs, xs[1:]):
                mid = (a + b) / 2; op = (0, 252) if mid < 252 else (752, 235) if 517 < mid < 987 else None; za = zb = 0
                if op: za, zb = [(GY - arch(op[0], op[1], x)) * s for x in (a, b)]
                Zt = (GY - 1205) * s; v = lambda z: 1 - ((GY - z / s) - 1205) / 955; z0 = 1.08
                P = [(sg * a * s, -H, za or z0), (sg * b * s, -H, zb or z0), (sg * b * s, -H, Zt), (sg * a * s, -H, Zt)]; U = [(a / PW, max(0.01, v(P[0][2]))), (b / PW, max(0.01, v(P[1][2]))), (b / PW, 0.995), (a / PW, 0.995)]
                if sg < 0: P.reverse(); U.reverse()
                m.face([R(*p) for p in P], U, w)
                if op:
                    p = [(sg * a * s, -H, za), (sg * a * s, -H + D, za), (sg * b * s, -H + D, zb), (sg * b * s, -H, zb)]; p = p if sg > 0 else p[::-1]; m.face([R(*e) for e in p], [(0, 0)] * 4, shade, True)
                p = [(sg * a * s, -H + D, za), (sg * a * s, -H + D, Zt), (sg * b * s, -H + D, Zt), (sg * b * s, -H + D, zb)]; p = p if sg > 0 else p[::-1]; m.face([R(*e) for e in p], [(0, 0)] * 4, shade)
        for x in (-7.4, -2.95, 2.95, 7.4):
            wd = 2.0 if abs(x) < 5 else 1.4; X, Y, _ = R(x, -H + D / 2, 0); m.box(X, Y, 0, wd + 0.1, D + 0.12, 1.08, shade, ang=turn)
            for e in (-wd / 2, wd / 2): p = [(x + e, -H, 1.08), (x + e, -H + D, 1.08), (x + e, -H + D, 3.6), (x + e, -H, 3.6)]; p = p if e < 0 else p[::-1]; m.face([R(*k) for k in p[::-1]], [(0, 0)] * 4, shade)
            hx, hy = (wd / 2, D / 2) if abs(c) > 0.5 else (D / 2, wd / 2); m.solid.append([X - hx, -Y - hy, X + hx, -Y + hy, 8.4])
        X, Y, _ = R(0, -H - 0.18, 0); m.box(X, Y, (GY - 1385) * s, 18.3, 0.5, 0.22, brown, ang=turn)
    for i in range(4): side(i * PI / 2)
    for x in (-3.2, 3.2):
        for y in (-3.2, 3.2): m.box(x, y, 0, 1.7, 1.7, 7.0, shade); m.solid.append([x - 0.85, -y - 0.85, x + 0.85, -y + 0.85, 7])
    m.box(0, 0, 6.9, 15.2, 15.2, 0.5, shade, top=white)
    def eave(z, w0, w1, h): m.box(0, 0, z - h, w0, w0, h, white, wt=w1, dt=w1); m.box(0, 0, z, w1, w1, 0.12, brown); m.box(0, 0, z + 0.12, w1, w1, 0.3, brown, wt=w1 * 0.8, dt=w1 * 0.8)
    def rail(z, w):
        for i in range(4):
            a = i * PI / 2
            for h in (0.3, 0.6, 0.85): m.box(math.sin(a) * w / 2, -math.cos(a) * w / 2, z + h, w, 0.04, 0.04, iron, ang=a)
    m.box(0, 0, 7.4, 8.7, 8.7, 3.8, t, (0.004, 0.712, 0.996, 0.995), white); eave(11.3, 8.7, 10.1, 1.1); rail(11.7, 8.6)
    m.box(0, 0, 11.6, 5.5, 5.5, 2.9, t, (0.004, 0.318, 0.996, 0.704), white); eave(14.6, 5.5, 6.9, 0.9); rail(15.0, 5.3)
    m.box(0, 0, 14.9, 2.4, 2.4, 1.9, t, (0.01, 0.02, 0.49, 0.312), white); eave(16.9, 2.4, 3.6, 0.6)
    for i in range(8): a = i * PI / 4; m.spin(math.sin(a) * 0.62, -math.cos(a) * 0.62, [(0.09, 17.2), (0.09, 18.3)], white, 6)
    m.spin(0, 0, [(0.95, 18.2), (1.0, 18.35), (0.3, 18.6)], brown, 8); m.spin(0, 0, [(0.6, 18.6), (0.55, 18.95), (0.3, 19.2), (0.03, 19.3), (0.03, 20.6)], iron, 10)
    for x, y in ((9, -9), (-9, 9)):
        m.spin(x, y, [(1.3, 0), (1.18, 6.6)], t, 20, (0.505, 0.01, 0.995, 0.185, 2)); m.spin(x, y, [(1.18, 6.6), (1.55, 7.2), (1.6, 7.35)], white, 20); m.spin(x, y, [(1.62, 7.35), (1.5, 7.5)], brown, 20); m.spin(x, y, [(1.42, 7.5), (1.42, 8.5), (0.0, 8.52)], t, 20, (0.505, 0.19, 0.995, 0.312, 2)); m.solid.append([x - 1.1, -y - 1.1, x + 1.1, -y + 1.1, 8.5])
        for i in range(8): a = i * PI / 4; m.spin(x + math.sin(a) * 0.72, y - math.cos(a) * 0.72, [(0.06, 8.5), (0.06, 9.5)], iron, 5)
        m.spin(x, y, [(0.7, 9.15), (1.15, 9.3), (1.12, 9.42), (0.8, 9.5), (0.78, 9.75), (0.6, 10.1), (0.25, 10.35), (0.08, 10.45), (0.12, 10.7), (0.02, 11.2)], iron, 14)
    for x, y in ((-9, -9), (9, 9)): m.spin(x * 0.985, y * 0.985, [(0.35, 8.4), (0.12, 8.6), (0.3, 8.9), (0.02, 9.6)], white, 8)

def nyay():
    m.photo(tex('nyay'), f'{T}/nyay.json', 0.092, 638, 418); w = m.image(tex('nyay_wing')); R = m.colour('roof', (176, 150, 116)); tile = m.colour('tiles', (138, 66, 48)); stone = m.colour('stone', (206, 184, 150)); B = 416; s = m.slab; L = m.lathe
    s(536, 736, B, 0, 22, clip=123, flat=True, roof=R); s(584, 692, B, 0.6, 3, clip=52, roof=R)
    for a, b, cx in ((463, 540, 505), (732, 806, 758)):
        s(a, b, B, 1.7, 7.5, clip=122, flat=True, roof=R); L(cx + 2, 1, 122, 27, -2, 16)
        for x in (a + 10, b - 10):
            for d in (0.8, -6.3): p = (x - 638) * 0.092; m.box(p, -d, (418 - 122) * 0.092, 1.5, 1.5, 2.0, w, (0.55, 0.05, 0.65, 0.2), stone); m.spin(p, -d, [(0.55, 29.2), (0.55, 30.6), (1.25, 30.7), (0.9, 31.1), (0.4, 31.6), (0.05, 32.4)], stone, 8)
    arc = (0.004, 0.503, 0.996, 0.997); inn = (0.004, 0.004, 0.497, 0.497); H = 13.5
    def wing(x, y, W, D, h=H, e=None):
        m.box(x, y, 0, W, D, h, w, arc, stone, each=e); m.solid.append([x - W / 2, -y - D / 2, x + W / 2, -y + D / 2, h]); m.box(x, y, h, W + 0.5, D + 0.5, 0.35, stone); k = min(W, D) * 0.33; o = 1.2; lo = [(x - W / 2 + o, y - D / 2 + o), (x + W / 2 - o, y - D / 2 + o), (x + W / 2 - o, y + D / 2 - o), (x - W / 2 + o, y + D / 2 - o)]
        i = min(W, D) / 2 - o - 0.3; hi = [(x - W / 2 + o + i, y - D / 2 + o + i), (x + W / 2 - o - i, y - D / 2 + o + i), (x + W / 2 - o - i, y + D / 2 - o - i), (x - W / 2 + o + i, y + D / 2 - o - i)]
        for q in range(4): r = (q + 1) % 4; m.face([(*lo[q], h + 0.35), (*lo[r], h + 0.35), (*hi[r], h + k), (*hi[q], h + k)], [(0, 0), (4, 0), (4, 2), (0, 2)], tile)
        for a in (-1, 1):
            for b in (-1, 1): X, Y = x + a * (W / 2 - 0.9), y + b * (D / 2 - 0.9); m.box(X, Y, h, 1.8, 1.8, 2.6, w, (0.02, 0.1, 0.1, 0.3), stone); m.spin(X, Y, [(0.7, h + 2.6), (0.7, h + 4.2), (1.7, h + 4.3), (1.2, h + 4.9), (0.5, h + 5.5), (0.05, h + 6.6)], stone, 8)
    for g in (-1, 1): wing(g * 40, 10, 40, 40, e={0: arc, 1: arc, 2: arc, 3: arc}); wing(g * 18.5, 8, 9, 20, 12.5, {0: inn, 2: inn})
    wing(0, 28, 62, 26, 13.0)

def kirti():
    m.photo(tex('kirti'), f'{T}/kirti.json', 0.021, 625, 1545); R = m.colour('roof', (150, 138, 118)); B = 1540; s = m.slab; L = m.lathe; u = lambda a, b, c, d: (m.U(a), m.V(d), m.U(c), m.V(b)); V = 0.021
    s(66, 1165, B, 10.5, 10.5, clip=875, flat=True, roof=R); s(28, 1212, 893, 11.4, 11.4, clip=868, flat=True, roof=R, solid=False); s(62, 390, B, 11.5, 0, clip=893, flat=True, roof=R); s(850, 1165, B, 11.5, 0, clip=893, flat=True, roof=R)
    for g in (-1, 1): m.box(g * 7.9, 0, 0, 6.6, 23.0, 13.7, 0, u(76, 893, 380, 1535), R)
    s(385, 850, 872, 7, 7, clip=700, flat=True, roof=R, solid=False); L(637, 252, 712, 248, 0, 36, step=9); m.spin(0.25, 0, [(1.55, 27.1), (1.7, 27.5), (1.4, 27.9), (0.3, 28.0), (0.46, 28.4), (0.46, 28.8), (0.15, 29.2), (0.05, 29.4), (0.05, 30.2)], R, 16)
    gold = m.colour('sun', (150, 118, 60), 0.5, 0.6)
    for i in range(20): a = i * PI / 10; x, z = 0.25 + math.cos(a) * 0.45, 30.75 + math.sin(a) * 0.45; m.box(x, 0, z - 0.09, 0.18, 0.1, 0.18, gold)
    for x in (-7.8, 7.8):
        for y in (-7.8, 7.8):
            m.box(x, y, 13.9, 6.2, 6.2, 1.5, 0, u(92, 812, 382, 868), R); m.box(x, y, 15.4, 5.6, 5.6, 2.7, 0, u(108, 682, 382, 810), R); m.box(x, y, 18.0, 7.9, 7.9, 0.4, R, wt=7.2, dt=7.2); m.box(x, y, 18.4, 5.6, 5.6, 0.7, 0, u(140, 590, 370, 640), R, 5.2, 5.2); m.spin(x, y, [(2.7, 19.0), (2.5, 19.5), (1.9, 20.2), (1.0, 20.8), (0.5, 20.9), (0.62, 21.2), (0.2, 21.5), (0.3, 22.0), (0.12, 22.4), (0.2, 22.7), (0.02, 23.4)], 0, 8, (m.U(890), m.V(590), m.U(1050), m.V(530)), rot=PI / 8)

def shiva():
    import bpy, bmesh
    d = np.load(f'{T}/shiva.npz'); D, M, q = d['D'], d['M'], int(d['q']); H, W = D.shape; t = m.image(tex('shiva'), rough=0.42); s = 33.0 / (H * q); base = 5.6; I, J = np.nonzero(M[:-1, :-1] & M[1:, :-1] & M[:-1, 1:] & M[1:, 1:]); cx = 0.47 * W
    P = lambda i, j, f: ((j - cx) * q * s, (-0.62 if f else 0.5) * D[i, j] * s, base + (H - 2 - i) * q * s); UV = lambda i, j: (float(np.clip((j - 0.5) / (W - 2), 0, 1)), float(np.clip(1 - (i - 0.5) / (H - 2), 0, 1))); E = M & ~(np.roll(M, 1, 0) & np.roll(M, -1, 0) & np.roll(M, 1, 1) & np.roll(M, -1, 1)); D = np.where(E, 0, D)
    cells = set(zip(I.tolist(), J.tolist()))
    for i, j in cells:
        for f in (True, False): c = [(i + 1, j), (i + 1, j + 1), (i, j + 1), (i, j)]; c = c if f else c[::-1]; m.face([P(a, b, f) for a, b in c], [UV(a, b) for a, b in c], t, True)
        for (di, dj, c) in ((1, 0, ((i + 1, j + 1), (i + 1, j))), (-1, 0, ((i, j), (i, j + 1))), (0, 1, ((i, j + 1), (i + 1, j + 1))), (0, -1, ((i + 1, j), (i, j)))):
            if (i + di, j + dj) not in cells: a, b = c; m.face([P(*a, True), P(*b, True), P(*b, False), P(*a, False)][::-1], [UV(*a), UV(*b), UV(*b), UV(*a)], t, True)
    p1 = m.image(tex('plinth')); p2 = m.image(tex('plinth2')); st = m.colour('platform', (206, 184, 150)); m.box(0, 0, 3.6, 7.6, 7.6, 2.0, p1, (0, 0, 1, 1), st); m.box(0, 0, 1.2, 9.6, 9.6, 2.4, p2, (0, 0, 1, 1), st); m.spin(0, 0, [(9.5, 0.4), (9.5, 1.2), (0, 1.22)], st, 28, smooth=False); m.spin(0, 0, [(9.2, 0.4), (0, 0.38)][::-1], st, 28)
    for i in range(14): a = i * 2 * PI / 14; m.spin(math.sin(a) * 8.6, -math.cos(a) * 8.6, [(0.45, -3.5), (0.45, 0.5)], st, 8); m.spin(math.sin(a) * 9.2, -math.cos(a) * 9.2, [(0.12, 1.2), (0.12, 2.1)], st, 6)
    m.solid.append([-4.8, -4.8, 4.8, 4.8, 30])

def museum():
    t = m.image(tex('museum')); at = json.load(open(f'{T}/museum.json')); tile = m.colour('tiles', (146, 78, 62)); wood = m.colour('wood', (176, 142, 126)); stone = m.colour('stone', (206, 190, 176)); brick = (at['ground'][0] + 0.002, 0, 0, 0); b = m.box
    def rep(x, y, z, W, D, h, part, each=6.0, top=None):   # the same bay again and again round the walls
        for i in range(4):
            a = i * PI / 2; L = W if i % 2 == 0 else D; o = D / 2 if i % 2 == 0 else W / 2; n = max(1, round(L / each)); r = at[part]
            for k in range(n):
                u0, u1 = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n; P = lambda u, zz: (x + u * math.cos(a) + o * math.sin(a), y + u * math.sin(a) - o * math.cos(a), zz); m.face([P(u0, z), P(u1, z), P(u1, z + h), P(u0, z + h)], [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], t)
        m.face([(x - W / 2, y - D / 2, z + h), (x + W / 2, y - D / 2, z + h), (x + W / 2, y + D / 2, z + h), (x - W / 2, y + D / 2, z + h)], [(0, 0)] * 4, top if top is not None else tile)
    def hip(x, y, z, W, D, h, e=0.9, cut=None):
        W += 2 * e; D += 2 * e; i = min(W, D) / 2 * (cut or 0.98); lo = [(x - W / 2, y - D / 2), (x + W / 2, y - D / 2), (x + W / 2, y + D / 2), (x - W / 2, y + D / 2)]; hi = [(x - W / 2 + i, y - D / 2 + i), (x + W / 2 - i, y - D / 2 + i), (x + W / 2 - i, y + D / 2 - i), (x - W / 2 + i, y + D / 2 - i)]
        for q in range(4): r = (q + 1) % 4; L = (W, D)[q % 2]; m.face([(*lo[q], z), (*lo[r], z), (*hi[r], z + h), (*hi[q], z + h)], [(0, 0), (L / 2, 0), (L / 2, 2), (0, 2)], tile)
        m.face([(*p, z + h) for p in hi], [(0, 0)] * 4, tile); m.box(x, y, z - 0.18, W, D, 0.18, wood)
    rep(0, 0, 0, 74, 24, 6.2, 'ground', 9); m.solid.append([-37, -12, 37, 12, 15]); hip(0, 0, 6.3, 74, 24, 1.5, 1.1, 0.2); rep(0, 0, 6.3, 71, 21, 4.6, 'band', 12); hip(0, 0, 11, 71, 21, 5.5, 1.0, 0.7)
    for k in range(-4, 5):
        if abs(k) < 1: continue
        for g in (-1, 1): X, Y = k * 6.6, g * 9.3; b(X, Y, 10.4, 3.2, 3.6, 3.3, t, at['dormer'], tile); hip(X, Y, 13.8, 3.2, 3.6, 1.7, 0.7)
    for X in (-38, 38):
        for Y in (-9, 9): b(X, Y, 0, 9.5, 9.5, 5.2, t, at['low'], wood); b(X, Y, 5.2, 9.5, 9.5, 5.2, t, at['tile'], wood); b(X, Y, 10.4, 9.8, 9.8, 5.2, t, at['high'], wood); hip(X, Y, 15.7, 9.8, 9.8, 3.6, 1.2); m.solid.append([X - 4.75, -Y - 4.75, X + 4.75, -Y + 4.75, 16])
    b(0, -11, 0, 17, 8, 9.5, t, at['arch'], stone); b(0, -11, 9.5, 17.6, 8.6, 0.5, stone); b(0, -10.5, 10, 10, 6, 8.5, t, at['side'], stone, each={0: [at['gable'][0] + 0.03, at['gable'][1], at['gable'][2] - 0.06, at['gable'][3] - 0.05]}); m.spin(0, -10.5, [(0.1, 18.5), (2.6, 18.6), (2.3, 20.2), (1.2, 21.4), (0.3, 21.8), (0.05, 22.8)], stone, 16); m.solid.append([-8.5, 7, 8.5, 15, 10])
    for X in (-6.6, 6.6): b(X, -12.4, 9.5, 2.7, 2.7, 12, t, [at['low'][0] + 0.17, at['low'][1], at['low'][2], at['low'][3]], stone); hip(X, -12.4, 21.5, 2.7, 2.7, 0.8, 0.6, 0.5); [b(X + i * 0.8, -12.4 + j * 0.8, 22.2, 0.22, 0.22, 2.4, stone) for i in (-1, 1) for j in (-1, 1)]; hip(X, -12.4, 24.6, 1.9, 1.9, 0.6, 0.7, 0.5); m.spin(X, -12.4, [(0.95, 25.1), (0.9, 25.7), (0.4, 26.5), (0.15, 26.7), (0.3, 27.1), (0.02, 27.7)], stone, 12)
globals()[NAME](); m.finish(OUT, keep=0.28 if NAME == 'shiva' else None)
