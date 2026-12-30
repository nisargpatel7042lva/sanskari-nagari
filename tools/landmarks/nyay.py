"""Nyay Mandir: the old court, cream brick with red stripes, white arches and domed turrets."""
from kit import *

def nyay():
    m = Kit('nyay'); S = m.skin; S('y', 'ybrick', '#fff0d8'); S('red', 'brick', '#d8a898'); S('white', 'smooth', '#e9dfcb'); S('stone', 'smooth', '#b9a587'); S('trim', 'smooth', '#cdb999'); S('carved', 'carved', '#c0ab8c'); S('tiles', 'tiles', '#c8a698'); S('wood', 'smooth', '#6b5a49'); S('shutter', 'smooth', '#8a7a66'); S('grey', 'stone', '#93897b'); S('inside', 'smooth', '#ddd0b8'); S('door', 'smooth', '#5d3f30')
    st = lambda *y: [(a, a + .42, 'red') for a in y]
    def parapet(w, y, n=None):
        m.panels(w, y, .95, 'trim', 'carved', -.25, 2.4)
    # ---- the middle, with the great arch
    W, D, H = 18.4, 22, 25.2; m.solid(-9.38, -22, 9.02, 0, 27.14); m.solid(-16.1, -7.5, -9.02, 1.7, 27.23); m.solid(8.65, -7.5, 15.46, 1.7, 27.23)
    big = Open(0, 0, 9.6, 13.6, 'pointed', 3.2, 'open', .9, .14, 'white', sill=False)
    with m.at(0, 0, -.0):
        side = [Open(g * 7.0, y, 1.5, h, k, .35, f, .24, .08, 'white', 'wood', bars=(2, 3)) for g in (-1, 1) for y, h, k, f in ((17.9, 3.4, 'pointed', 'window'),)]
        m.wall(W, H, 'y', [big, Open(0, 20.6, 2.6, 2.6, 'circle', .4, 'window', .3, .12, 'white', bars=(4, 4), sill=False), Open(0, 15.0, 4.2, 2.0, 'flat', .9, 'dark', 0, 0, 'stone', sill=False), *side], bands=st(1.6, 4.4, 7.4, 10.4, 13.9, 15.2, 16.6, 19.6, 22.8))
        m.brackets(5.6, 16.0, 1.2, 1.3, .8, 'trim', .24)
        with m.at(0, 0, 0): m.box(0, 17.15, .65, 6.0, .2, 1.4, 'trim'); m.panels(6.0, 17.3, 1.0, 'trim', 'carved', 1.22, 1.5); [m.box(g * 2.95, 17.3, .6, .16, 1.0, 1.2, 'trim') for g in (-1, 1)]; [m.column(x, .3, 15.0, 2.0, .16, 'trim', 8) for x in (-.75, .75)]
        for g in (-1, 1): m.lathe(g * 3.05, .05, [(.02, 18.9), (.75, 19.7), (.8, 19.8), (.62, 19.85), (.62, 22.6), (.85, 22.7), (.85, 22.85), (.1, 23.6)], 'white', 14); m.finial(g * 3.05, .05, 23.5, 1.0, 'trim')
    with m.at(0, 0, -3.2):            # inside the arch: two doors, a balcony, three arches
        m.wall(12, 14, 'white', [Open(g * 2.5, 0, 3.5, 4.9, 'round', .5, 'jali', .5, .16, 'white', sill=False) for g in (-1, 1)] + [Open(x, 7.0, 2.0, 3.6, 'round', .5, 'shutter', .22, .12, 'white', 'door', bars=(2, 2), sill=False) for x in (-2.7, 0, 2.7)]); m.brackets(9.4, 5.6, .85, 1.4, .72, 'red', .2); m.box(0, 6.4, .8, 9.8, .22, 1.7, 'white'); m.balustrade(9.6, 6.6, 1.0, 'white', .36, z=1.5)
        for x in (-1.35, 1.35): m.column(x, .2, 7.0, 2.7, .17, 'white', 10)
    m.box(0, 0, 1.3, 11, .3, 2.6, 'grey'); m.box(0, 0, .8, 10, .6, 1.8, 'grey'); m.box(0, .3, -1.6, 9.6, .3, 3.2, 'grey')
    with m.at(0, 0, -D / 2):
        for i, w in m.sides(W, D, (1, 2, 3)): m.wall(w, H, 'y', [Open(x, 17.9, 1.5, 3.4, 'pointed', .35, 'window', .24, .08, 'white', 'wood', bars=(2, 3)) for x in np.linspace(-w / 2 + 2.5, w / 2 - 2.5, 5)], bands=st(13.9, 16.6, 19.6, 22.8))
        m.cornice(rect(W, D), H - .3, .9, 'trim', 'stone')
        with m.at(0, H + .5, 0): [parapet(w, 0) for i, w in m.sides(W, D)]
        m.dome(0, 1, H + .6, 5.0, 'stone', 'trim', .7, .05, 32, top=.35)
    # the stone gable over the arch
    with m.at(0, H + .4, -.5):
        c = Polygon([(-5, 0), (5, 0), (5, 3.4), (3.6, 4.2), (2.9, 5.4), (2.7, 6.2), (-2.7, 6.2), (-2.9, 5.4), (-3.6, 4.2), (-5, 3.4)]); o = affinity.translate(outline('cusped', 2.6, 3.9), 0, .5); m.slab(c.difference(o), -.9, .35, 'stone', True); m.skirt(o, -.9, .35, 'stone', True); m.flat(o, -.7, 'dark'); f = rect2(-2.1, .3, 2.1, 5.4).difference(o); m.slab(f, .35, .5, 'carved'); m.slab(c.buffer(.22, join_style='mitre').difference(c).difference(rect2(-9, -9, 9, 0)), -1, .6, 'trim', True)
        r = affinity.translate(outline('round', 4.2, 2.11, n=10), 0, 6.2); m.slab(r, -.8, .3, 'carved', True); m.slab(r.buffer(.24, join_style='mitre').difference(r).difference(rect2(-9, 0, 9, 6.2)), -.9, .55, 'trim', True); m.finial(0, -.2, 8.5, 1.3, 'trim')
        for x, h in ((-4.8, 3.6), (4.8, 3.6), (-2.7, 6.2), (2.7, 6.2)): m.lathe(x, -.1, [(.42, 0), (.42, h + .6), (.55, h + .7), (.55, h + .85), (.38, h + 1.0), (.38, h + 1.9), (.6, h + 2.0), (.45, h + 2.5), (.05, h + 3.1)], 'trim', 10)
    for cx in (-12.5, 12.1):          # two square towers with domed turrets
        with m.at(cx, 0, -2.9):
            w = 7.0; D2 = 9.2
            for i, L in m.sides(w, D2):
                m.wall(L, H, 'y', [Open(0, .9, 1.3, 2.4, 'flat', .3, 'shutter', .3, .1, 'trim', 'shutter', bars=(2, 1)), Open(0, 7.0, 1.5, 2.8, 'cusped', .3, 'shutter', .3, .1, 'trim', 'shutter', bars=(2, 1)), *[Open(x, 13.2, .42, 1.9, 'round', .25, 'dark', .3, .08, 'white', sill=False) for x in (-1.0, 0, 1.0)], Open(0, 19.5, 1.7, 3.1, 'pointed', .4, 'window', .3, .12, 'trim', bars=(2, 3))], bands=st(1.6, 4.4, 6.0, 10.4, 12.2, 16.2, 17.4, 21.4, 23.4))
                for g in (-1, 1): m.box(g * (L / 2 - .55), 12.0, .12, 1.25, H - 12, .3, 'y'); [m.box(g * (L / 2 - .55), y, .16, 1.32, .3, .36, 'trim') for y in (12.0, 16.0, 19.0, 22.5)]
                m.brackets(4.2, 18.0, .9, .85, .7, 'trim', .2); m.box(0, 18.85, .42, 4.4, .18, .95, 'trim'); m.panels(4.3, 19.0, .85, 'trim', 'carved', .8, 1.4)
                m.slab(unary_union([rect2(-1.5, 15.2 + k * .22, 1.5, 15.32 + k * .22) for k in range(4)]), 0, .08, 'trim')
            m.cornice(rect(w, D2), 11.2, .55, 'trim'); m.cornice(rect(w + .5, D2 + .5), H - .3, .85, 'trim', 'stone')
            for i, L in m.sides(w, D2): m.panels(L - 1.6, H + .5, .9, 'trim', 'carved', -.05, 1.6)
            for a in (-1, 1):
                for b in (-1, 1): X, Z = a * (w / 2 - .5), b * (D2 / 2 - .5); m.box(X, H + .5, Z, 1.3, 1.9, 1.3, 'y'); m.box(X, H + 1.7, Z, 1.36, .22, 1.36, 'red'); m.chhatri(X, Z, H + 2.4, .82, 1.35, 'trim', 'stone', 4, over=.36, tall=.7, top=.8, col=.1)
            y = H + .5; O = ngon(8, 2.35)
            for i, L in m.faces(8, 2.35): m.wall(L, 3.9, 'trim', [Open(0, y + 1.0, .95, 2.1, 'cusped', .16, 'dark', .16, .08, 'carved', sill=False)], y=y)
            for i, L in m.faces(8, 2.35): m.brackets(L, y + 3.0, 1.1, .75, .55, 'white', .16)
            m.ring(ngon(8, 3.1), [(-.9, y + 4.1), (0, y + 4.1), (.06, y + 4.2), (.06, y + 4.34), (-1.2, y + 4.36)], 'trim', 'trim')
            for i, L in m.faces(8, 3.05): m.panels(L, y + 4.3, .85, 'trim', 'carved', 0, 1.2)
            m.chhatri(0, 0, y + 4.35, 2.1, 2.9, 'trim', 'stone', 8, over=.42, tall=.86, top=.7, col=.15, rib=.05, ribs=16)
    # ---- the long wings
    def wing(x0, z0, x1, z1, h, sides, front=(), roof=True):
        w, d = x1 - x0, z1 - z0; m.solid(x0, z0, x1, z1, h)
        with m.at((x0 + x1) / 2, 0, (z0 + z1) / 2):
            for i, L in m.sides(w, d):
                if i not in sides: m.wall(L, h, 'y'); continue
                n = max(2, round(L / 4.0)); q = L / n; xs = [-L / 2 + q * (k + .5) for k in range(n)]; lo = [Open(x, 1.3, 2.0, 3.6, 'round', .4, 'window', .36, .1, 'white', 'wood', bars=(2, 4)) for x in xs]; up = []; mid = h - 6.0
                for x in xs: up += [Open(x + g * .72, mid, .98, 2.7, 'round', .4, 'window', .1, .1, 'white', 'wood', bars=(2, 3)) for g in (-1, 1)]
                m.wall(L, h, 'y', lo + up, bands=[(0, .75, 'grey')] + st(1.5, 3.2, 5.4) + st(mid - .9, mid + 1.2, mid + 3.6))
                for x in xs: c = affinity.translate(outline('round', 3.0, 3.6, n=8), x, mid); r = c.buffer(.32, join_style='mitre').difference(c); m.slab(r.difference(rect2(-99, 0, 99, mid + 1.6)), 0, .13, 'white'); m.slab(c.difference(unary_union([affinity.translate(outline('round', .98, 2.7), x + g * .72, mid).buffer(.12) for g in (-1, 1)])).difference(rect2(-99, 0, 99, mid + 1.7)), 0, .05, 'white'); m.box(x, mid - .3, .16, 3.2, .16, .3, 'white')
                for k in range(n + 1): m.box(-L / 2 + q * k, 5.9, .06, .3, h - 6.6, .16, 'trim')
                m.box(0, 5.75, .1, L + .3, .22, .3, 'trim'); m.brackets(L, h - .75, .55, .5, .8, 'trim', .2)
                if roof:
                    for x in xs[1:-1:2]:          # small stone gables along the edge
                        with m.at(x, h + .3, -.1): c = outline('round', 1.7, 2.6, n=6); o = rect2(-.4, .6, .4, 1.6); m.slab(c.difference(o), -.3, .2, 'stone', True); m.flat(o, -.05, 'dark'); m.slab(c.buffer(.16, join_style='mitre').difference(c).difference(rect2(-9, -9, 9, 0)), -.4, .32, 'trim', True); m.finial(0, 0, 2.7, .8, 'trim')
            m.cornice(rect(w, d), h - .25, .65, 'trim', 'stone')
            for i, L in m.sides(w, d, sides):
                with m.at(0, h + .38, 0): m.panels(L, 0, .8, 'trim', 'carved', -.25, 2.0)
            if roof:
                m.hip(w - 5, d - 5, h + .4, min(w, d) * .2, over=1.2)
                for a in (-1, 1):
                    for b in (-1, 1):
                        X, Z = a * (w / 2 - 1.0), b * (d / 2 - 1.0)
                        with m.at(X, 0, Z):
                            for i, L in m.sides(2.1, 2.1): m.wall(L, 3.2, 'y', [Open(g * .45, h + 1.2, .5, 1.3, 'round', .15, 'dark', .1, .06, 'white', sill=False) for g in (-1, 1)], y=h + .3, bands=st(h + .5, h + 2.6))
                            m.cornice(rect(2.1, 2.1), h + 3.4, .35, 'trim', 'trim'); m.chhatri(0, 0, h + 3.7, 1.2, 1.9, 'trim', 'stone', 4, over=.5, tall=.7, top=.8, col=.13)
    for g in (-1, 1):
        a, b = sorted((g * 20, g * 60)); wing(a, -30, b, 10, 13.5, (0, 2, 2 - g))
        with m.at(g * 18.4, 0, -8):             # the link with a carved door
            w, d, h = 9.2, 20, 12.5; m.solid(g * 18.5 - 4.5, -18, g * 18.5 + 4.5, 2, h)
            for i, L in m.sides(w, d): m.wall(L, h, 'y', [Open(0, .4, 3.0, 4.6, 'pointed', .6, 'door' , .5, .14, 'carved', 'door', bars=(4, 5)), Open(0, 7.2, 1.6, 2.9, 'cusped', .3, 'shutter', .3, .1, 'trim', 'shutter', bars=(2, 1))] if i == 0 else [], bands=[(0, .4, 'grey')] + st(1.5, 3.2, 5.4, 7.0, 9.6))
            for i, L in m.sides(w, d, (0,)): m.brackets(L, h - .75, .55, .5, .8, 'trim', .2)
            m.cornice(rect(w, d), h - .25, .65, 'trim', 'stone'); m.hip(w - 2, d - 2, h + .4, 2.4, over=.4)
            with m.at(0, h + .4, d / 2 - .2): c = outline('round', 2.8, 3.4, n=8); o = affinity.translate(outline('round', .8, 1.7), 0, .7); m.slab(c.difference(o), -.3, .1, 'stone', True); m.flat(o, -.15, 'dark'); m.slab(c.buffer(.25, join_style='mitre').difference(c).difference(rect2(-9, -9, 9, 0)), -.4, .3, 'trim', True); m.finial(0, 0, 3.5, 1.1, 'trim')
    wing(-31, -41, 31, -15, 13.0, (2,)); return m
