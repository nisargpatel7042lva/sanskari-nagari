"""Khanderao Market, now the city's municipal office: two ribbed temple towers beside a great arch with a clock, and long arcades."""
from kit import *
from shiva import cone, egg, join, chain
from skimage.measure import marching_cubes
import fast_simplification

def chamfer(w, c): h = w / 2; return [(-h + c, h), (h - c, h), (h, h - c), (h, -h + c), (h - c, -h), (-h + c, -h), (-h, -h + c), (-h, h - c)]
def ratha(r, a=.36, b=.68, d1=.10, d2=.2):       # the stepped ground plan of a temple tower
    f = [(-b, 1 - d2), (-b, 1 - d1), (-a, 1 - d1), (-a, 1), (a, 1), (a, 1 - d1), (b, 1 - d1), (b, 1 - d2)]; out = []
    for i in range(4): c, s = math.cos(i * PI / 2), math.sin(i * PI / 2); out += [((x * c + z * s) * r, (-x * s + z * c) * r) for x, z in f]
    return out

def statue(m, x, y, z, k, skin):         # a standing king in a long coat and a turban, one hand on his hip and one on his sword
    def f(Q):
        X, Y, Z = np.moveaxis(Q, -1, 0); j = join; t = np.clip((1.08 - Y) / .6, 0, 1.1); a = np.arctan2(X, Z); rx, rz = .142 + .075 * t, .1 + .07 * t; coat = np.maximum((np.hypot(X / rx, Z / rz) - 1) * np.minimum(rx, rz) - .009 * t * np.sin(a * 11), np.maximum(Y - 1.12, .46 - Y))
        d = j(egg(Q, (0, 1.31, 0), (.168, .2, .112)), coat, .06)
        for g in (-1, 1): d = j(d, egg(Q, (g * .19, 1.45, 0), (.075, .062, .068)), .05); d = np.minimum(d, chain(Q, [(g * .085, .55, 0), (g * .095, .3, .01), (g * .1, .08, 0)], [.075, .058, .045], .02)); d = j(d, cone(Q, (g * .1, .045, -.03), (g * .125, .035, .13), .044, .034), .03)
        d = j(d, chain(Q, [(-.21, 1.44, 0), (-.37, 1.23, -.04), (-.18, 1.1, .075)], [.06, .05, .036], .03), .03); d = j(d, chain(Q, [(.21, 1.44, 0), (.285, 1.2, 0), (.275, 1.0, .13)], [.06, .05, .036], .03), .03); d = j(d, egg(Q, (.275, .985, .145), (.04, .045, .045)), .02); d = np.minimum(d, cone(Q, (.275, 1.04, .15), (.33, .06, .17), .015, .011)); d = np.minimum(d, cone(Q, (.21, .955, .15), (.34, .965, .15), .012, .012))
        s = np.maximum(np.abs(Y - 1.09 - .02 * np.sin(a)) - .035, np.hypot(X / .15, Z / .112) * .12 - .13); d = np.minimum(d, s); d = j(d, cone(Q, (0, 1.48, 0), (0, 1.6, .01), .055, .048), .03); h = egg(Q, (0, 1.665, .018), (.071, .098, .084)); h = j(h, egg(Q, (0, 1.655, .102), (.013, .025, .018)), .015); h = np.minimum(h, egg(Q, (0, 1.625, .098), (.042, .009, .014))); d = j(d, h, .015)
        q = egg(Q, (0, 1.745, 0), (.118, .058, .125)) + .006 * np.sin((X * .8 + Y) * 75); q = j(q, egg(Q, (0, 1.79, .01), (.06, .05, .07)), .03); return np.minimum(d, q)
    e = .0125; gx, gy, gz = np.arange(-.45, .45, e), np.arange(-.01, 1.88, e), np.arange(-.24, .28, e); d = f(np.stack(np.meshgrid(gx, gy, gz, indexing='ij'), -1)); V, F, _, _ = marching_cubes(d, 0, spacing=(e, e, e)); V += (gx[0], gy[0], gz[0]); V, F = fast_simplification.simplify(V.astype('f4'), F.astype('i4'), target_count=5200); V = np.array(V, float); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], n)
    if (N * (V - (0, .9, 0))).sum() < 0: F = F[:, ::-1]; N = -N
    with m.at(x, y, z, 0, k): m.add(V, F, skin, N, V[:, :2])

def tower(m, g):
    w, c = 6.6, 1.35; P = chamfer(w, c); H = 15.0; m.plinth(P, 0, 1.0, .22, 'trim')
    for i, L in m.edges(P):
        if i % 2: m.wall(L, H, 'wall', [Open(0, y, .62, 1.7, 'cusped', .25, 'dark', .12, .07, 'trim', sill=False) for y in (6.6, 10.9)]); continue
        hs = [Open(0, 1.0, 1.35, 2.7, 'flat', .4, 'door', .16, .1, 'trim', 'door', bars=(2, 4)), Open(0, 6.75, 1.15, 2.2, 'cusped', .35, 'window', .14, .1, 'trim', 'green', bars=(2, 3), sill=False), Open(0, 11.1, 1.1, 1.7, 'flat', .35, 'shutter', .14, .1, 'trim', 'green', bars=(2, 1))]; m.wall(L, H, 'wall', hs)
        for x in (-1.12, 1.12): m.column(x, .16, 1.0, 3.1, .15, 'trim', 10)
        m.box(0, 4.1, .25, 2.9, .22, .62, 'trim'); m.box(0, 4.32, .2, 2.5, .16, .46, 'trim')
        m.lathe(0, 0, [(.04, 4.95), (.2, 5.15), (.18, 5.25), (.5, 5.6), (.45, 5.7), (.95, 6.15), (.95, 6.28)], 'trim', 16); m.lathe(0, 0, [(1.08, 6.28), (1.12, 6.32), (1.12, 6.42), (1.02, 6.45), (1.02, 7.05), (1.12, 7.08), (1.12, 7.18), (.95, 7.2)], 'trim', 20)       # a round balcony
        m.brackets(1.9, 8.95, .4, .6, .6, 'trim', .14); m.box(0, 9.35, .4, 2.2, .1, .95, 'trim'); m.slab(affinity.translate(outline('round', 1.9, .96), 0, 9.45), 0, .14, 'carved')
        m.brackets(1.9, 10.2, .5, .6, .6, 'trim', .14)
        with m.at(0, 0, .55): m.panels(1.95, 10.7, .55, 'trim', 'carved', 0, 1.0)
        m.box(0, 12.95, .3, 2.0, .1, .75, 'trim')
        for x in (-L / 2 + .16, L / 2 - .16): m.box(x, 1.0, .06, .26, H - 1.4, .14, 'trim')
    m.band(P, 5.05, .26, .16, 'trim'); m.ring(P, [(0, 13.6), (.12, 13.65), (.2, 13.85), (.46, 14.1), (.52, 14.3), (.52, 14.75), (.4, 14.85), (.3, 15.15), (.3, 15.5), (.44, 15.6), (.44, 15.85), (-.2, 15.95)], 'trim', 'old')
    with m.fine():
        for i, L in m.edges(P): m.brackets(L, 13.55, .5, .42, .42, 'trim', .14)
    # the ribbed spire
    f = lambda t: max(.02, (1 - t ** 1.9)) ** .82 * .82 + .18; y0, y1 = 15.9, 26.2; R = 3.25; n = 17; lev = []
    for i in range(n): t0, t1 = i / n, (i + 1) / n; a, b = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1; k0, k1 = f(t0), f(t1); lev += [(a, k0), (b - .16, k1 + (k0 - k1) * .2), (b - .13, k1 * .95), (b, k1 * .95)]
    m.loft(ratha(R), lev, 'spire', 'old')
    for i, L in m.sides(2, 2):       # small towers climbing each side, and a shrine at its foot
        for t, s in ((.0, .5), (.34, .36), (.6, .25)):
            z = R * f(t) - R * s * .5 - 1; Y = y0 + (y1 - y0) * t; q = (y1 - y0) * s * .78
            with m.at(0, 0, z): m.loft(ratha(R * s), [(Y + q * j / 7 + (0 if e == 0 else q / 7 - .06), f((j + e) / 7) * (1 if e == 0 else .97)) for j in range(7) for e in (0, 1)], 'spire', 'old'); m.lathe(0, 0, [(R * s * .3, Y + q), (R * s * .42, Y + q + .12), (R * s * .3, Y + q + .24), (.05, Y + q + .55)], 'trim', 10)
        with m.at(0, 0, R - .72): m.box(0, y0, 0, 1.6, 2.2, .9, 'trim'); m.slab(rect2(-.42, y0 + .35, .42, y0 + 1.75), .45, .47, 'dark'); [m.column(x, .52, y0 + .2, 1.75, .09, 'trim', 6) for x in (-.6, .6)]; m.box(0, y0 + 2.2, .2, 2.0, .14, 1.4, 'trim'); m.slab(Polygon([(-.95, y0 + 2.34), (.95, y0 + 2.34), (.7, y0 + 2.7), (.42, y0 + 2.8), (.3, y0 + 3.2), (0, y0 + 3.55), (-.3, y0 + 3.2), (-.42, y0 + 2.8), (-.7, y0 + 2.7)]), .2, .62, 'trim', True)
    m.lathe(0, 0, [(.62, 26.15), (.5, 26.35), (1.0, 26.55), (1.15, 26.85), (1.0, 27.15), (.45, 27.3)], 'trim', 24, .12, 24); m.finial(0, 0, 27.25, 2.0, 'gold')

def wing(m, x0, x1, d, H, n, z=0, kiosks=False):
    L, D = x1 - x0, d; m.solid(x0, z - D / 2, x1, z + D / 2, H + .6)
    with m.at((x0 + x1) / 2, 0, z):
        m.plinth(rect(L, D), 0, .5, .12, 'trim')
        for i, w in m.sides(L, D):
            k = n if i % 2 == 0 else max(2, round(w / (L / n))); q = w / k; xs = [-w / 2 + q * (j + .5) for j in range(k)]; front = i == 0
            lo = [Open(x, .3, q * .72, 3.7, 'segment', .5, 'open' if front else 'shutter', .16, .1, 'trim', 'green', sill=False) for x in xs]; up = [Open(x, 5.5, q * .72, 4.0, 'cusped', .5, 'open' if front else 'window', .14, .1, 'trim', 'green', bars=(4, 3), sill=False) for x in xs]
            m.wall(w, H, 'wall', lo + up); m.box(0, 4.62, .16, w, .16, .42, 'trim'); m.box(0, 4.78, .22, w, .12, .56, 'trim')
            for x in xs:
                with m.at(x, 0, -.14): m.balustrade(q * .72, 5.4, .95, 'trim', .34, False, posts=9)
            for j in range(k + 1): x = max(-w / 2 + .26, min(w / 2 - .26, -w / 2 + q * j)); m.box(x, .3, .12, .46, H - .9, .24, 'trim'); m.box(x, 4.3, .16, .62, .3, .36, 'trim'); m.box(x, H - 1.5, .16, .62, .3, .36, 'trim')
            m.brackets(w, H - .85, .6, .7, q / 2, 'trim', .2)
            if front:
                with m.at(0, 0, -2.6):
                    m.wall(w, H, 'inner', [Open(x, .3, q * .66, 3.0, 'flat', .12, 'shutter', .1, .06, 'trim', ('blue', 'green', 'rust')[j % 3], bars=(1, 1), sill=False) for j, x in enumerate(xs)] + [Open(x, 5.5, 1.3, 2.8, 'flat', .15, 'window' if j % 2 else 'door', .12, .06, 'trim', 'green', bars=(2, 4), sill=False) for j, x in enumerate(xs)])
                m.box(0, 4.5, -1.55, w, .8, 2.1, 'inner'); m.box(0, H - .5, -1.55, w, .3, 2.1, 'inner'); m.box(0, 0, -1.3, w, .3, 2.6, 'grey')
        m.eave(rect(L, D), H - .1, 1.0, .32, 'trim', .1, 'old')
        for i, w in m.sides(L, D):
            with m.at(0, 0, -.12): m.balustrade(w, H + .05, 1.05, 'trim', .36, posts=q)
            for j in range(n + 1 if i % 2 == 0 else 3): k = n if i % 2 == 0 else 2; m.finial(-w / 2 + w * j / k, -.12, H + 1.1, .9, 'trim')
        if kiosks:
            for a, b in rect(L - 2.6, D - 2.6): m.chhatri(a, b, H + .1, 1.25, 1.9, 'trim', 'old', 8, over=.45, tall=.95, top=.9, base=.5, rib=.06, ribs=16)

def market():
    m = Kit('market'); S = m.skin; S('wall', 'smooth', '#dfcca4'); S('trim', 'smooth', '#efe5cf'); S('inner', 'smooth', '#cbb78f'); S('carved', 'carved', '#e6d8b8'); S('spire', 'stone', '#d3c19c'); S('old', 'smooth', '#b8ab92'); S('grey', 'stone', '#9d968a'); S('green', 'smooth', '#4d7a66'); S('blue', 'smooth', '#4f7391'); S('rust', 'smooth', '#8a4a36'); S('door', 'smooth', '#6e4a30'); S('wood', 'smooth', '#5b6e60'); S('white', 'smooth', '#f4f0e6'); S('marble', 'smooth', '#f6f3ea'); S('ped', 'smooth', '#e2c766'); S('red', 'smooth', '#9b2f27')
    for g in (-1, 1):
        with m.at(g * 7.0, 0, 4.7): tower(m, g)
        m.solid(g * 7 - 3.3, 1.4, g * 7 + 3.3, 8.0, 17); m.solid(g * 7 - 3.3, -7.2, g * 7 + 3.3, 1.4, 14)
        a, b = sorted((g * 10.2, g * 28.6)); wing(m, a, b, 12.6, 10.6, 5, -.4); a, b = sorted((g * 28.6, g * 41.0)); wing(m, a, b, 15.2, 11.4, 3, 0, True)
    # ---- the great arch
    W = 7.6; o = outline('cusped', 6.2, 10.4, 11); r = affinity.translate(outline('round', W, W / 2 + .01, n=16), 0, 14.2); f = unary_union([rect2(-W / 2, 0, W / 2, 14.3), r])
    for z, back in ((5.6, False), (-7.0, True)):
        with m.at(0, 0, z, PI if back else 0):
            if back: m.flat(f.difference(o), 0, 'wall')
            else:
                m.tiled(f.difference(o), 0, 'wall', 1.3); hull = unary_union([o, outline('pointed', 6.2, 10.4)]); m.slab(hull.buffer(.62, **MI).difference(o).intersection(rect2(-W / 2, 0, W / 2, 99)), 0, .2, 'trim'); m.slab(hull.buffer(.42, **MI).difference(hull.buffer(.16, **MI)).intersection(rect2(-W / 2, 0, W / 2, 99)), .2, .28, 'carved')
            m.slab(above(r.buffer(.42).difference(r), 14.2), -1.2, .5, 'trim', True); m.slab(above(r.buffer(-.18).difference(r.buffer(-.42)), 14.2), 0, .12, 'trim'); m.clock(16.1, .72, 'white', 'trim')
            for g in (-1, 1): m.box(g * 1.5, 14.7, .15, .8, 1.5, .3, 'trim'); m.slab(affinity.translate(outline('cusped', .42, 1.05), g * 1.5, 14.9), .3, .31, 'dark'); m.ring([(x + g * 1.5, z) for x, z in rect(.8, .5)], [(0, 16.2), (.08, 16.25), (-.1, 16.6), (-.24, 17.0), (-.24, 17.1), (-.38, 17.5)], 'trim', 'trim')
            m.box(0, 12.0, .5, 4.6, .16, 1.0, 'trim'); m.brackets(4.3, 11.3, .7, .85, .7, 'trim', .18)
            with m.at(0, 0, .95): m.panels(4.5, 12.16, .7, 'trim', 'carved', 0, 1.1)
            for i in range(5): x = -1.9 + i * .95; m.slab(affinity.translate(outline('cusped', .62, 1.2), x, 12.9), .0, .02, 'dark')
            for i in range(6): m.column(-2.35 + i * .94, .3, 12.86, 1.3, .08, 'trim', 6)
            m.box(0, 14.16, .3, 5.2, .16, .8, 'trim')
    m.skirt(o, -7.0, 5.6, 'inner', inward=True); m.add([(-W / 2, 14.2, 5.6), (W / 2, 14.2, 5.6), (W / 2, 14.2, -7), (-W / 2, 14.2, -7)], [(0, 1, 2), (0, 2, 3)], 'old'); m.skirt(above(r, 14.3), -7.0, 5.6, 'old')
    m.box(0, 4.7, 3.2, 6.3, .3, 2.6, 'trim');           # the bridge inside the arch
    with m.at(0, 0, 4.4): m.balustrade(6.2, 5.0, 1.0, 'trim', .34, posts=3.1)
    with m.at(0, 0, 4.5): m.slab(rect2(-3.1, 2.6, 3.1, 4.7).difference(outline('segment', 5.6, 4.3)), -.35, 0, 'trim', True)
    m.box(0, 0, -.7, 6.4, .12, 13, 'grey')
    # ---- the king on his pedestal, with a small railed garden
    m.box(0, 0, 15, 5.4, .4, 5.4, 'grey'); m.box(0, .4, 15, 3.2, .4, 3.2, 'ped'); m.box(0, .8, 15, 2.3, .3, 2.3, 'ped', 2.0, 2.0); m.box(0, 1.1, 15, 1.9, 2.3, 1.9, 'ped')
    with m.at(0, 0, 15):
        for i, L in m.sides(1.9, 1.9): m.slab(rect2(-.65, 1.4, .65, 3.1).difference(rect2(-.57, 1.48, .57, 3.02)), 0, .05, 'trim'); m.flat(rect2(-.4, 1.9, .4, 2.6), .02, 'marble')
        m.cornice(rect(1.9, 1.9), 3.3, .4, 'ped', 'ped')
    m.box(0, 3.68, 15, 1.5, .14, 1.5, 'marble'); statue(m, 0, 3.8, 15, 1.95, 'marble'); m.solid(-1.3, 13.7, 1.3, 16.3, 7)
    with m.at(0, .4, 15):
        for i, L in m.sides(5.2, 5.2):
            m.box(0, .75, 0, L, .07, .07, 'white'); m.box(0, .2, 0, L, .07, .07, 'white')
            with m.fine():
                for k in range(14): x = -L / 2 + L * k / 13; m.box(x, 0, 0, .05, .95, .05, 'white'); m.ball((x, .98, 0), .05, 'white', 4)
    return m
