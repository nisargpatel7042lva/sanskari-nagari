"""Pratap Vilas Palace at Lalbaug: yellow stone, domed towers in pairs at both ends and a high red dome over the middle. Today it is a railway college."""
from kit import *

def pratap():
    m = Kit('pratap'); S = m.skin; S('stone', 'stone', '#ecc887'); S('trim', 'smooth', '#f0d79e'); S('carved', 'carved', '#ecca8a'); S('dome', 'smooth', '#a8894a'); S('red', 'smooth', '#b4532e'); S('roof', 'smooth', '#9c8f76'); S('wood', 'smooth', '#ece6d4'); S('shade', 'smooth', '#c2a463'); S('foot', 'stone', '#a8987a'); S('step', 'stone', '#b9ab90')
    b = .9; h1, h2 = 4.9, 4.6; T = b + h1 + h2
    w1 = lambda x, w=1.5, k='round', f='window', y=b + 1.0, h=2.9: Open(x, y, w, h, k, .4, f, .24, .1, 'trim', 'wood', bars=(2, 3))
    w2 = lambda x, w=1.4, h=2.6: Open(x, b + h1 + 1.0, w, h, 'flat', .35, 'shutter' if f2[0] else 'window', .24, .1, 'trim', 'wood', bars=(2, 3)); f2 = [0]
    def trims(path, top, cap='roof', par=True):          # mouldings that run round a block
        m.plinth(path, 0, b, .28, 'foot'); m.band(path, b + h1 - .15, .5, .2, 'trim'); m.cornice(path, top - .35, .75, 'trim', cap)
        if par:
            for i, L in m.edges(path):
                if L > 2.2: m.balustrade(L - .1, top + .4, .95, 'trim', .42, True, -.25, 2.8)
    def tower(x, z, r=3.05, lev=3, dome=True):          # an eight-sided tower with a dome
        with m.at(x, 0, z):
            p = ngon(8, r); hs = (h1, h2, 3.4)
            for i, L in m.faces(8, r):
                y = b
                for k in range(lev):
                    o = Open(0, y + .9, .95, hs[k] - 2.0, 'round' if k != 1 else 'flat', .32, 'window', .17, .08, 'trim', 'wood', bars=(2, 3)); m.wall(L, hs[k], 'stone', [o] if i % 2 == 0 or k == 2 else [], y=y)
                    if i % 2 and k < 2: m.slab(affinity.translate(outline('round', .9, hs[k] - 2.0), 0, y + .9), 0, .07, 'trim')
                    y += hs[k]
                for g in (-1, 1): m.box(g * (L / 2 - .1), b, .02, .26, y - b, .16, 'trim', bottom=False)
            m.plinth(p, 0, b, .28, 'foot'); m.band(p, b + h1 - .15, .5, .18, 'trim'); m.band(p, b + h1 + h2 - .15, .55, .28, 'trim'); m.cornice(p, y - .3, .75, 'trim', 'roof'); m.ring(ngon(8, r * .9), [(0, y + .4), (0, y + 1.0), (.12, y + 1.05), (.12, y + 1.2), (-.2, y + 1.22)], 'trim', 'trim'); m.dome(0, 0, y + 1.1, r * .82, 'dome', 'trim', .88, n=24, rib=.04, ribs=16, top=.55, k=9)
            for i, (a, c) in enumerate(p): m.finial(a * .97, c * .97, y + .4, 1.3, 'trim', 6)
        m.solid(x - r * .9, z - r * .9, x + r * .9, z + r * .9, 14)
    # ---- the two links with their arcades
    LK = 19.0; C = 7.2; E0 = C + LK; EW = 15.5; DL = 15.0; zl = DL / 2
    for g in (-1, 1):
        cx = g * (C + LK / 2); n = 6; q = LK / n; path = [(cx + a, c) for a, c in rect(LK, DL)]
        with m.at(cx, 0, zl): m.wall(LK, h1 + .01, 'stone', [Open(-LK / 2 + q * (i + .5), b, q - .75, 4.1, 'round', .45, 'open', .16, .1, 'trim', sill=False) for i in range(n)], y=b); [m.column(-LK / 2 + q * i, .16, b, 3.1, .17, 'trim', 8) for i in range(1, n)]
        f2[0] = 1
        with m.at(cx, 0, zl): m.wall(LK, h2, 'stone', [w2(-LK / 2 + q * (i + .5)) for i in range(n)], y=b + h1); [m.slab(affinity.translate(Polygon([(-1.05, 0), (1.05, 0), (0, .62)]), -LK / 2 + q * (i + .5), b + h1 + 3.9), 0, .18, 'trim') for i in range(n)]
        f2[0] = 0
        with m.at(cx, 0, zl - 3.0): m.wall(LK, h1, 'shade', [w1(-LK / 2 + q * (i + .5), 1.4, 'round', 'door' if i == 2 else 'window', b + (.02 if i == 2 else .8), 3.0) for i in range(n)], y=b)
        m.box(cx, b - .05, zl - 1.5, LK, .05, 3.2, 'step'); m.box(cx, b + h1 - .2, zl - 1.5, LK, .2, 3.0, 'shade')
        with m.at(cx, 0, -zl, PI): m.wall(LK, h1 + h2, 'stone', [w1(-LK / 2 + q * (i + .5)) for i in range(n)] + [w2(-LK / 2 + q * (i + .5)) for i in range(n)], y=b)
        trims(path, T); m.solid(cx - LK / 2, -zl, cx + LK / 2, zl - 3.0, 10); [m.solid(cx - LK / 2 + q * i - .35, zl - .5, cx - LK / 2 + q * i + .35, zl + .4, 6) for i in range(1, n)]
        # ---- the end blocks: two towers and a round balcony between them
        ex = g * (E0 + EW / 2); D = 21.0; ze = 1.6 + D / 2
        for i, W in enumerate((EW, D, EW, D)):
            if i == 0: continue
            if (i == 3 and g > 0) or (i == 1 and g < 0):
                with m.at(ex - g * EW / 2, 0, 1.6, -g * PI / 2): m.wall(D, h1 + h2, 'stone', y=b)
                continue
            with m.at(ex + math.sin(i * PI / 2) * W0(EW, D, i), 0, 1.6 + math.cos(i * PI / 2) * W0(EW, D, i), i * PI / 2): k = 4; m.wall(W, h1 + h2, 'stone', [w1(-W / 2 + W * (j + .5) / k) for j in range(k)] + [w2(-W / 2 + W * (j + .5) / k) for j in range(k)], y=b)
        with m.at(ex, 0, ze): m.wall(EW, h1 + h2, 'stone', [w1(x, 1.5, y=b + .9) for x in (-2.2, 0, 2.2)], y=b)
        trims([(ex + a, c + 1.6) for a, c in rect(EW, D)], T)
        for s in (-1, 1): tower(ex + s * (EW / 2 - .9), ze - .3)
        with m.at(ex, 0, ze - .2):          # the bay: windows below, an open round balcony above
            A = np.linspace(-PI / 2, PI / 2, 9); rb = 3.5; arc = [(math.sin(a) * rb, math.cos(a) * rb * .85) for a in A]; loop = arc + [(rb, -.3), (-rb, -.3)]
            for j in range(8):
                (xa, za), (xb, zb_) = arc[j], arc[j + 1]; L = math.hypot(xb - xa, zb_ - za)
                with m.at((xa + xb) / 2, 0, (za + zb_) / 2, math.atan2(-(zb_ - za), xb - xa)): m.wall(L, h1, 'stone', [Open(0, b + 1.0, .82, 2.6, 'round', .25, 'window', .12, .06, 'trim', 'wood', bars=(2, 3))], y=b); m.balustrade(L, b + h1 + .3, .95, 'trim', .36, False, -.15, 9)
            for a, c in arc: m.column(a * .95, c * .95, b + h1 + .3, h2 - .6, .2, 'trim', 10)
            fan = [(a, c) for a, c in arc]; m.ring(loop, [(.25, 0), (.25, b * .8), (0, b)], 'foot'); m.ring(loop, [(0, b + h1 - .2), (.25, b + h1), (.25, b + h1 + .3), (-.1, b + h1 + .3)], 'trim', 'step'); m.ring(loop, [(-.4, b + h1 + h2 - .35), (.1, b + h1 + h2 - .35), (.1, b + h1 + h2), (.4, b + h1 + h2 + .2), (.4, b + h1 + h2 + .45), (-.1, b + h1 + h2 + .5)], 'trim', 'roof', 'shade'); m.lathe(0, 0, [(3.1, T + .5), (2.9, T + 1.0), (2.1, T + 1.6), (.9, T + 1.95), (.05, T + 2.0)], 'dome', 20, squash=.85)
        m.solid(ex - EW / 2, 1.6 - D / 2, ex + EW / 2, ze + 2.4, 11)
    # ---- the middle, its porch and the tower
    CW, CD = 2 * C, 20.0; zc = 2.6; f = zc + CD / 2; h3 = 4.4; T3 = T + h3
    with m.at(0, 0, f):
        m.wall(CW, h1 + h2 + h3, 'stone', [Open(0, b, 2.6, 4.2, 'round', .6, 'door', .3, .14, 'trim', 'wood', bars=(2, 4), sill=False)] + [w1(x, 1.5) for x in (-4.6, 4.6)] + [w2(x, 1.5) for x in (-4.6, 4.6)] + [Open(0, b + h1 + .6, 2.6, 3.4, 'round', .45, 'window', .3, .14, 'trim', 'wood', bars=(4, 3))] + [Open(x, T + 1.0, 1.3, 2.4, 'round', .35, 'window', .22, .1, 'trim', 'wood', bars=(2, 3)) for x in (-4.6, -1.5, 1.5, 4.6)], y=b)
        for x in (-6.8, -2.6, 2.6, 6.8): [m.column(x, .2, y, hh, .26, 'trim', 10) for y, hh in ((b, h1 - .2), (b + h1 + .35, h2 - .6), (T + .4, h3 - .8))]
    for i in (1, 2, 3):
        W = CD if i % 2 else CW; d = W0(CW, CD, i)
        with m.at(math.sin(i * PI / 2) * d, 0, zc + math.cos(i * PI / 2) * d, i * PI / 2): m.wall(W, h1 + h2 + h3, 'stone', [Open(x, T + 1.0, 1.3, 2.4, 'round', .35, 'window', .22, .1, 'trim', 'wood', bars=(2, 3)) for x in np.linspace(-W / 2 + 3, W / 2 - 3, 4)] + ([w1(x) for x in (-4, 0, 4)] + [w2(x) for x in (-4, 0, 4)] if i == 2 else []), y=b)
    path = [(a, c + zc) for a, c in rect(CW, CD)]; m.plinth(path, 0, b, .28, 'foot'); m.band(path, b + h1 - .15, .5, .25, 'trim'); m.band(path, T - .15, .55, .3, 'trim'); m.cornice(path, T3 - .35, .9, 'trim', 'roof')
    for i, L in m.edges(path): m.balustrade(L - .1, T3 + .5, 1.0, 'trim', .42, True, -.25, 2.8)
    with m.at(0, 0, f + 2.7):          # the porch for carriages
        for x in (-3.7, 3.7): [m.column(x + s * .38, 1.9, 0, 4.9, .24, 'trim', 10) for s in (-1, 1)]; m.solid(x - .8, f + 4.2, x + .8, f + 5.0, 6)
        m.box(0, 4.9, -.2, 9.2, .8, 5.0, 'trim'); m.balustrade(9.0, 5.7, .95, 'trim', .42, True, 2.1, 3); [m.box(g * 4.4, 5.7, -.2, .3, .95, 4.6, 'trim') for g in (-1, 1)]; [m.box(0, k * .18, -1.6 - k * .35, 6.4, .18, 2.4 - k * .1, 'step') for k in range(5)]
    Y = T3 + .5; R = 4.1
    with m.at(0, 0, f - 5.6):
        m.ring(rect(9.4, 9.4), [(0, Y), (0, Y + 1.0), (.2, Y + 1.1), (.2, Y + 1.4), (-1, Y + 1.5)], 'stone', 'roof'); y = Y + 1.45
        for i, L in m.faces(8, R): m.wall(L, 5.0, 'stone', [Open(0, y + .7, 1.55, 3.5, 'round', .4, 'window' if i % 2 else 'jali', .24, .12, 'trim', 'wood', bars=(2, 4))], y=y)
        for a, c in ngon(8, R): m.column(a * 1.03, c * 1.03, y, 4.8, .26, 'trim', 10)
        m.cornice(ngon(8, R), y + 4.75, .95, 'trim', 'roof'); m.ring(ngon(16, R * .93), [(0, y + 5.6), (0, y + 6.7), (.25, y + 6.8), (.25, y + 7.1), (-.3, y + 7.15)], 'carved', 'trim'); m.dome(0, 0, y + 7.0, R * .9, 'red', 'trim', 1.05, n=32, rib=.05, ribs=16, top=.0, k=12); q = y + 7.0 + R * 1.06; m.chhatri(0, 0, q, .85, 1.3, 'trim', 'gold', 8, top=.9)
        for g in (-1, 1):
            for s in (-1, 1): m.chhatri(g * 4.1, s * 4.1, y, 1.05, 3.0, 'trim', 'dome', 8, top=.8, arches=True)
    m.solid(-C, zc - CD / 2, C, f, 16); return m
def W0(w, d, i): return d / 2 if i % 2 == 0 else w / 2
