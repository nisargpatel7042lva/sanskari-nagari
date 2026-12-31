"""The central bus terminal: a long white block with small square windows, wavy white fins and a screen of cell-shaped holes."""
from kit import *
from museum import words
from shapely.geometry import LineString, MultiPoint
from shapely.ops import voronoi_diagram

def curve(P, n=14):        # a smooth line through points
    p = np.array(P, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]
        for t in np.arange(n) / n: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [p[-1]])
def ribbon(P, w0, w1): c = curve(P); k = len(c); return unary_union([Point(*c[i]).buffer(w0 + (w1 - w0) * i / k, 6).union(Point(*c[i + 1]).buffer(w0 + (w1 - w0) * (i + 1) / k, 6)).convex_hull for i in range(k - 1)])
def cells(x0, y0, x1, y1, seed, size=.62, gap=.075):     # a plate with cell-shaped holes
    r = np.random.default_rng(seed); n = int((x1 - x0) * (y1 - y0) / size ** 2); pts = [(r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(n)]; b = rect2(x0, y0, x1, y1); V = voronoi_diagram(MultiPoint(pts), envelope=b.buffer(2)); holes = [h for c in V.geoms for h in polys(c.intersection(b.buffer(-.1)).buffer(-gap * 1.9, join_style='mitre').buffer(gap * .9, 2)) if h.area > .03]; return b.difference(unary_union(holes)).simplify(.008)
def fin(m, path, top, out, thick=.22, skin='white'):         # a wavy shelf along a wall. path: [(x, z, nx, nz)...]; top(s), out(s): height and depth along it
    P = np.array(path); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; G = []
    for (x, z, nx, nz), q in zip(P, s):
        y, o = top(q), out(q); sec = [(-.05, y + .55), (o * .25, y + .30), (o * .6, y + .14), (o * .92, y + .10), (o, y), (o * .94, y - thick * .6), (o * .6, y - thick), (o * .25, y - thick - .22), (-.05, y - thick - .75)]; G.append([(x + nx * a, b, z + nz * a) for a, b in sec])
    G = np.array(G); du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); N = np.cross(dv, du); a, b = G.shape[:2]; I = [t for i in range(a - 1) for j in range(b - 1) for t in ((i * b + j, i * b + j + 1, (i + 1) * b + j + 1), (i * b + j, (i + 1) * b + j + 1, (i + 1) * b + j))]
    V = G.reshape(-1, 3); T = V[np.array(I)]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); NN = N.reshape(-1, 3); f = (n * NN[np.array(I)[:, 0]]).sum(1).sum() < 0; I = np.array(I); m.add(V, I[:, ::-1] if f else I, skin, NN)
    for e in (0, -1): m.add(G[e], [(0, k, k + 1) for k in range(1, 8)] + [(0, k + 1, k) for k in range(1, 8)], skin)
def edge(x0, x1, z, r, zb, step=1.0):       # along the front, round the right corner and down the side
    P = [(x, z, 0, 1) for x in np.arange(x0, x1 - r, step)]; P += [(x1 - r + math.sin(a) * r, z - r + math.cos(a) * r, math.sin(a), math.cos(a)) for a in np.linspace(0, PI / 2, 8)]; return P + [(x1, q, 1, 0) for q in np.arange(z - r - step, zb, -step)]

def bus():
    m = Kit('bus'); S = m.skin; S('white', 'smooth', '#e9e9e6'); S('soft', 'smooth', '#dcdcd8'); S('glass', 'glass', '#2b3b46'); S('frame', 'smooth', '#4a5054'); S('floor', 'stone', '#8f8f8c'); S('dim', 'smooth', '#8d8c86'); S('blue', 'smooth', '#1f5fa0'); S('red', 'smooth', '#b8382c'); S('yellow', 'smooth', '#e3b62c'); S('steel', 'metal', '#a9adb0'); S('wood', 'smooth', '#4a5054'); S('board', 'smooth', '#17191b'); S('amber', 'smooth', '#f0a020')
    x0, x1, zf, zb = -30.0, 46.0, 5.0, -20.0; G = 6.9; m.solid(-46, zb, x0, 8.0, 21); m.solid(x0, zb, x1, -5.5, 21)
    win = lambda x, y, w=1.35, h=1.35: Open(x, y, w, h, 'flat', .28, 'window', 0, 0, 'white', 'frame', bars=(2, 1), sill=False)
    # ---- the main block over the open hall
    L = x1 - x0; cx = (x0 + x1) / 2; n = 18
    with m.at(cx, 0, zf):
        xs = np.linspace(-L / 2 + 2.6, L / 2 - 17.5, n); hs = [win(x, 8.4, 1.3, 1.5) for i, x in enumerate(xs) if i % 4 != 2] + [win(x, y) for x in xs for y in (14.6, 17.4)] + [win(x, y, 1.5, 1.5) for x in (L / 2 - 11, L / 2 - 6) for y in (8.4, 14.6, 17.6, 20.6)] ; f = unary_union([rect2(-L / 2, G, L / 2, 19.8), rect2(L / 2 - 14.5, G, L / 2, 24.0)]); cut = [affinity.translate(outline(o.kind, o.w, o.h), o.x, o.y) for o in hs]; m.flat(f.difference(unary_union(cut)), 0, 'white'); [m.opening(o, c) for o, c in zip(hs, cut)]
        R = [ribbon([(-L / 2 - .4, 9.6), (-24, 10.4), (-12, 13.4), (2, 12.6), (14, 13.8), (20.5, 17.4), (23.4, 22.0), (28, 24.6)], .5, 1.5), ribbon([(19, 14.8), (26, 13.6), (31, 15.6), (34.6, 19.4), (38.6, 22.2)], .5, 1.3), ribbon([(-30.5, 20.2), (-27.4, 16.4), (-23.0, 13.0), (-17, 12.6)], .7, .5)]
        rel = unary_union(R).intersection(f).difference(unary_union([c.buffer(.3, join_style='mitre') for c in cut])); m.slab(rel.buffer(-.15).buffer(.15), 0, .4, 'white')
    for i, (w, d, X, Z) in enumerate(((L, zf - zb, cx, (zf + zb) / 2),)):
        with m.at(X, 0, Z):
            for q, LL in m.sides(w, d, (1, 2)): k = max(3, round(LL / 4.6)); m.wall(LL, 24.0 - G if q == 1 else 19.8 - G, 'white', [win(-LL / 2 + LL * (j + .5) / k, y) for j in range(k) for y in ((8.4, 14.6, 17.6) if q == 2 else (14.6, 17.6, 20.6))], y=G)
    m.box(cx - 7.25, 19.8, -7.5, L - 14.5, .1, 25, 'soft'); m.box(cx - 7.25, 19.8, 4.86, L - 14.5, .8, .26, 'white'); m.box(cx - 7.25, 19.8, zb + .14, L - 14.5, .8, .26, 'white'); m.box(x1 - 7.25, 23.9, -7.5, 14.5, .1, 25, 'soft'); m.add([(x1 - 14.5, 19.8, zf), (x1 - 14.5, 19.8, zb), (x1 - 14.5, 24, zb), (x1 - 14.5, 24, zf)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], 'white')
    with m.at(x1 - 7.25, 0, -7.5): [m.box(0, 24, -.13, q, .9, .26, 'white') for i, q in m.sides(14.5, 25)]; m.box(-2, 24, -4, 5, 2.6, 6, 'soft'); [m.lathe(4 , z, [(1.1, 24), (1.1, 25.9), (.9, 26.1), (.3, 26.2)], 'board', 14) for z in (-7, -4, 5)]
    m.box(-12, 19.8, -9, 6, 2.6, 5, 'soft'); [m.lathe(-2 + 3 * k, -10, [(1.1, 19.9), (1.1, 21.7), (.9, 21.9), (.3, 22)], 'board', 14) for k in range(3)]
    # ---- the open hall: pillars, cell screens, ticket windows, benches
    m.box(cx, 0, -.4, L, .3, 11.2, 'floor'); m.box(cx, 0, 5.3, L, .28, .4, 'yellow'); m.box(cx, G - .25, (zf + zb) / 2, L - .1, .3, zf - zb - .1, 'soft'); N = 15; q = L / N
    for i in range(N + 1):
        x = max(x0 + .45, min(x1 - .45, x0 + q * i)); m.box(x, .3, 4.45, .9, G - .4, .9, 'white'); m.solid(x - .45, 4.0, x + .45, 4.9, 7); m.box(x, .3, -1.2, .7, G - .4, .7, 'soft'); m.solid(x - .35, -1.55, x + .35, -.85, 7)
        if i < N:
            w = q - .9 if 0 < i < N - 1 else q - 1.1; X = x0 + q * (i + .5)
            with m.at(X, 0, 4.72): m.slab(cells(-w / 2 - .05, 4.0, w / 2 + .05, G, i), -.14, .06, 'white', True); m.box(0, 3.85, -.04, w + .1, .18, .3, 'white')
            m.box(X, G - .32, 1.6, q * .6, .08, .3, 'white')
            with m.at(X, 0, -5.5):
                if i % 3 == 1: m.wall(q, G, 'dim', [Open(0, .3, 3.2, 2.8, 'flat', .3, 'dark', .12, .06, 'white', sill=False)]); words(m, 'PLATFORM %d' % (i // 3 + 1), 2.6, 3.7, .02, 'yellow', .05)
                else: m.wall(q, G, 'dim', [Open(g * 1.15, 1.35, 1.7, 1.35, 'flat', .25, 'window', .08, .05, 'white', 'frame', bars=(2, 1)) for g in (-1, 1)]); m.box(0, 1.2, .3, q - .6, .1, .6, 'white'); m.box(0, 3.0, .12, q - .8, .55, .16, 'blue'); m.box(0, 4.2, .1, 2.6, .8, .14, 'board'); m.box(0, 4.65, .18, 2.2, .1, .02, 'amber'); m.box(0, 4.4, .18, 1.8, .1, .02, 'amber')
            with m.fine():
                for z in (1.2, 2.3):
                    for k in range(4): g = (k - 1.5) * .62; m.box(X + g, .72, z, .5, .06, .46, 'steel'); m.box(X + g, .8, z - .24, .5, .5, .05, 'steel')
                    m.box(X, .3, z, .08, .42, .3, 'frame'); m.box(X, .64, z, 2.4, .08, .1, 'frame')
    with m.at(x1, 0, -.4, PI / 2):       # the hall's right end
        for k in range(2): w = 4.6; m.slab(affinity.translate(cells(-w / 2, 4.0, w / 2, G, 40 + k), -2.45 + k * 4.9, 0), -.3, -.08, 'white', True)
    with m.at(x1, 0, (zb - 5.5) / 2, PI / 2): m.wall(-5.5 - zb, G, 'white', [win(x, 2.2, 1.6, 1.6) for x in (-4, 0, 4)])
    with m.at(cx, 0, zb, PI):
        m.wall(L, G, 'white', [Open(x, .1, 3.4, 4.2, 'flat', .4, 'shutter', .1, .05, 'soft', 'frame', bars=(1, 1), sill=False) for x in np.linspace(-L / 2 + 4, L / 2 - 4, 13)])
    # ---- the block on the left, with slanting dark windows between white branches
    W = 16.0; zz = 8.0; X = -38.0
    with m.at(X, 0, (zz + zb) / 2):
        for i, LL in m.sides(W, zz - zb):
            if i == 0:
                hs = [win(x, y, 1.15, 1.15) for y in (13.0, 15.7, 18.4) for x in (-5.8, -3.2, -.6, 2.0, 4.6)]; cut = [affinity.translate(outline('flat', o.w, o.h), o.x, o.y) for o in hs]; gl = Polygon([(-7.2, 4.6), (7.2, 4.6), (7.2, 11.4), (4.6, 12.3), (-1.4, 11.7), (-7.2, 9.3)]); br = unary_union([ribbon(P, a, b) for P, a, b in (([(-7.4, 4.4), (-5.4, 7.0), (-1.8, 9.6), (3.0, 12.6)], .5, .28), ([(-4.8, 4.4), (-2.4, 6.6), (2.2, 7.8), (7.4, 10.8)], .45, .25), ([(-1.8, 4.4), (-.2, 7.2), (2.4, 9.8), (5.2, 12.6)], .4, .22), ([(7.5, 5.4), (4.4, 6.0), (.8, 6.9), (-3.0, 9.0), (-7.5, 11.2)], .4, .22), ([(4.0, 4.4), (4.4, 6.0), (5.8, 8.8), (7.4, 9.2)], .35, .25), ([(-7.5, 7.6), (-4.6, 7.7), (-2.6, 11.6)], .3, .2))]); hole = gl.difference(br); g = [p for p in polys(hole) if p.area > .25]; hole = MultiPolygon(g); door = [Open(-3.6, .3, 4.6, 3.2, 'flat', .5, 'window', .1, .06, 'white', 'frame', bars=(4, 2), sill=False), Open(3.6, .3, 4.6, 3.2, 'flat', .5, 'window', .1, .06, 'white', 'frame', bars=(4, 2), sill=False)]; cd = [affinity.translate(outline('flat', o.w, o.h), o.x, o.y) for o in door]
                m.flat(rect2(-W / 2, 0, W / 2, 21.0).difference(unary_union(cut + cd + [hole])), 0, 'white'); [m.opening(o, c) for o, c in zip(hs + door, cut + cd)]; m.skirt(hole, -.5, 0, 'white', inward=True)
                for k, p in enumerate(g): S('pane', 'glass', '#2b3b46'); mat, col = m.skins['pane']; m.skins['pane'] = (mat, np.array([col[0], col[1], .04 + ((k * .618) % 1) * .01])); m.flat(p, -.45, 'pane')
                m.slab(br.buffer(-.12).intersection(rect2(-W / 2, 4, W / 2, 21)), 0, .22, 'white'); tr = [ribbon([(3.0, 12.4), (3.4, 15.0), (3.2, 18.0), (4.0, 21)], .24, .3), ribbon([(-7.6, 11.4), (-7.0, 15), (-7.3, 18.5), (-6.8, 21)], .2, .3), ribbon([(5.2, 12.4), (6.6, 15), (6.4, 18), (7.2, 21)], .2, .32)]; m.slab(unary_union(tr).difference(unary_union([c.buffer(.1) for c in cut])).intersection(rect2(-W / 2, 0, W / 2, 21)), 0, .22, 'white')
            else: k = 3 if i == 2 else 6; m.wall(LL, 21.0, 'white', [win(-LL / 2 + LL * (j + .5) / k, y, 1.2, 1.2) for j in range(k) for y in (2.4, 6.4, 9.7, 13.0, 15.7, 18.4)])
        m.box(0, 20.9, 0, W, .1, zz - zb, 'soft'); [m.box(0, 21, -.13, q, .85, .26, 'white') for i, q in m.sides(W, zz - zb)]; m.box(2, 21, -5, 5, 2.4, 5, 'soft')
    # ---- the fins
    s_ = np.sin; E = edge(x0, x1 + .02, zf, 2.5, zb + 5); sm = lambda s, a, b: np.clip((s - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((s - a) / (b - a), 0, 1)); hump = lambda s, c, w: math.exp(-((s - c) / w) ** 2)
    fin(m, E, lambda s: 7.15 + .28 * s_(s * .21) + .16 * s_(s * .53 + 1), lambda s: 2.7 + .75 * s_(s * .17 + .6) + .3 * s_(s * .47)); fin(m, E, lambda s: 11.6 + .75 * s_(s * .115 + 2.2) + .25 * s_(s * .37) + 1.0 * hump(s, 66, 9), lambda s: .7 + 1.5 * sm(s, 4, 30) + .5 * s_(s * .23) + 2.0 * hump(s, 72, 12), .3)
    with m.at(5.5, 0, zf): m.box(0, 20.7, -.2, 27, .14, .14, 'frame'); words(m, 'VADODARA CENTRAL BUS STATION', 26, 20.95, -.25, 'blue', .2); [m.box(x, 19.9, -.6, .1, 2.2, .1, 'frame') for x in np.linspace(-12.5, 12.5, 8)]
    for g in range(8):          # low walls between the bus bays
        x = -24 + g * 9.2; m.box(x, 0, 11.6, .4, .32, 7.0, 'yellow', bottom=False)
    return m
