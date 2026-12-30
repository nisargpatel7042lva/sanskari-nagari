"""Laxmi Vilas Palace: golden stone, rows of cusped arches, domes, pavilions and the tall tower."""
from kit import *

def palace():
    m = Kit('palace'); S = m.skin; S('stone', 'stone', '#d2b78c'); S('trim', 'smooth', '#cbb088'); S('carved', 'carved', '#cfb285'); S('dome', 'stone', '#b3a081'); S('old', 'smooth', '#a39071'); S('red', 'smooth', '#a4583f'); S('white', 'smooth', '#e4dfd2'); S('wood', 'smooth', '#6d5138'); S('dark', 'smooth', '#352a1f'); S('gold', 'smooth', '#c08a34'); S('inside', 'smooth', '#4a3b2a')
    def arcade(L, y, h, n, depth=.7, rail=True, fill='dark'):          # a gallery: a row of cusped arches on columns
        q = L / n; m.wall(L, h, 'stone', [Open(-L / 2 + q * (k + .5), y, q - .62, h * .84, 'cusped', depth, fill, 0, 0, 'trim', sill=False) for k in range(n)], y=y)
        for k in range(n + 1): m.column(-L / 2 + q * k + (.15 if k == 0 else -.15 if k == n else 0), .06, y, h * .56, .135, 'trim', 6)
        if rail:
            m.box(0, y + .85, -.25, L, .14, .24, 'trim')
            for k in range(n): m.slab(rect2(-L / 2 + q * k + .3, y, -L / 2 + q * (k + 1) - .3, y + .86), -.32, -.18, 'carved')
    def plain(L, y, h, n): q = L / n; m.wall(L, h, 'stone', [Open(-L / 2 + q * (k + .5), y + h * .22, 1.4, h * .5, 'flat', .35, 'shutter', .18, .08, 'trim', 'white', bars=(2, 2)) for k in range(n)], y=y, bands=[(y + h * .12, y + h * .12 + .2, 'red')])          # the sides nobody looks at
    def windows(L, y, h, n, fill='shutter', red=True):          # tall windows in carved frames
        q = L / n; os = [Open(-L / 2 + q * (k + .5), y + h * .2, min(1.5, q * .42), h * .56, 'cusped', .4, fill, .0, 0, 'trim', 'white' if fill == 'shutter' else 'wood', bars=(2, 3), sill=False) for k in range(n)]; m.wall(L, h, 'stone', os, y=y, bands=[(y + h * .12, y + h * .12 + .2, 'red'), (y + h * .86, y + h * .86 + .2, 'red')] if red else [])
        for o in os: c = affinity.translate(outline('cusped', o.w, o.h), o.x, o.y); f = rect2(o.x - o.w * .5 - .32, o.y, o.x + o.w * .5 + .32, o.y + o.h + .55); m.slab(f.difference(c), 0, .1, 'carved'); m.box(o.x, o.y - .16, .18, o.w + .9, .16, .4, 'trim'); m.box(o.x, o.y + o.h + .55, .2, o.w + .9, .14, .5, 'trim')
    def gallery(L, y, h, n):          # the long balcony with small windows, on brackets
        m.wall(L, h, 'stone', y=y); m.brackets(L, y - .1, 1.0, 1.0, .9, 'trim', .2)
        with m.at(0, 0, 1.0):
            q = L / n; m.box(0, y + .9, -.5, L, .16, 1.1, 'trim'); os = [Open(-L / 2 + q * (k + .5), y + 2.0, min(1.1, q * .45), 1.7, 'round', .3, 'shutter', .12, .06, 'trim', 'white', bars=(2, 2), sill=False) for k in range(n)]; m.wall(L, h - 1.9, 'carved', os, y=y + 1.05)
            for g in (-1, 1):
                with m.at(g * L / 2, 0, -.5, g * PI / 2): m.wall(1.0, h - 1.9, 'carved', y=y + 1.05)
            for k in range(n + 1): m.box(-L / 2 + q * k, y + 1.05, .04, .2, h - 1.9, .16, 'trim')
            m.box(0, y + 1.75, .06, L, .12, .2, 'trim'); p = [(-L / 2, 0), (L / 2, 0), (L / 2, -1), (-L / 2, -1)]; m.eave(p, y + h - .7, .6, .28, 'trim', .1, 'old')
    KIND = dict(arc=arcade, win=windows, gal=gallery, pln=plain)
    def block(x0, x1, z0, z1, floors, sides=(0, 1, 3), crest=True, solid=True, bay=3.0, dome=None):          # floors: (kind, height), and a different kind for the short sides if wanted
        w, d = x1 - x0, z1 - z0; h = sum(f[1] for f in floors)
        if solid: m.solid(x0, z0, x1, z1, round(h, 2))
        with m.at((x0 + x1) / 2, 0, (z0 + z1) / 2):
            m.plinth(rect(w, d), 0, .7, .16, 'trim')
            for i, L in m.sides(w, d, sides):
                y = 0; n = max(1, round(L / (bay if i == 0 or L < 9.9 else max(bay, 6))))
                for kind, fh in floors:
                    if i and kind == 'gal': kind = 'win'
                    KIND['pln' if i and kind == 'win' and L > 9.9 else kind](L, y, fh, n); y += fh
            y = 0
            for kind, fh in floors: y += fh; m.band(rect(w, d), y - .32, .3, .24, 'trim') if y < h - .1 else None
            m.cornice(rect(w, d), h - .45, .75, 'trim', 'old')
            for i, L in m.sides(w, d, sides):
                m.brackets(L, h - .95, .55, .5, .9, 'trim', .18)
                if crest: m.box(0, h + .25, -.12, L, .45, .26, 'trim'); m.merlons(L, h + .7, .62, 'gold' if crest == 'gold' else 'trim', 1.3, -.12, .14)
        return h
    def grand(w, y, h, ops=3, depth=6, red=False):          # a great round arch full of carving, with a curved roof behind it
        r = w / 2 - .5; k = Polygon([(-r, 0), (r, 0), (r, h - r), *[(math.cos(a) * r, h - r + math.sin(a) * r) for a in np.linspace(0, PI, 17)], (-r, h - r)]).buffer(0); os = [affinity.translate(outline('cusped', w * (.17 if e else .2), h * (.44 if e else .6)), e * w * .25, .25) for e in ((-1, 0, 1) if ops == 3 else (0,))]; inner = k.buffer(-w * .09)
        with m.at(0, y, 0):
            m.slab(k.difference(inner), 0, .3, 'carved'); face = inner.difference(unary_union(os)); m.flat(face, .05, 'trim' if not red else 'stone'); m.skirt(k, -depth, 0, 'dome', False)
            for o in os: m.skirt(o, -.7, .05, 'trim', True); m.flat(o, -.7, 'inside'); m.slab(o.buffer(.16).difference(o).difference(rect2(-99, -9, 99, .25)), .05, .16, 'carved'); b = o.bounds; m.box((b[0] + b[2]) / 2, .2, .25, b[2] - b[0] + .5, .85, .5, 'trim')
            m.slab(k.buffer(.3, join_style='mitre').difference(k).difference(rect2(-99, -9, 99, 0)), -.5, .95, 'old', True); m.slab(k.buffer(.75, join_style='mitre').difference(k.buffer(.3, join_style='mitre')).difference(rect2(-99, -9, 99, 0)), -.5, .55, 'dome', True)
            for a in np.linspace(PI * .16, PI * .84, 5): m.finial(math.cos(a) * (r + .7), .1, h - r + math.sin(a) * (r + .7), 1.6, 'old', 8)
    def turret(x, z, y0, y, r, h, tall=1.0, top=.8, n=8):          # an eight-sided corner with an open pavilion and a dome
        with m.at(x, 0, z):
            for i, L in m.faces(n, r): m.wall(L, y - y0, 'stone', y=y0, bands=[(y - 1.6, y - 1.35, 'red')])
            for i, L in m.faces(n, r): m.brackets(L, y - .85, .8, .5, .6, 'trim', .14) if r > 1.6 else None
            m.ring(ngon(n, r), [(0, y - .1), (.5, y), (.5, y + .2), (0, y + .22)], 'trim', 'trim')
            if r > 1.6:
                for i, L in m.faces(n, r + .2): m.panels(L, y + .2, .7, 'trim', 'carved', 0, 9)
            m.chhatri(0, 0, y + .2, r * .96, h, 'trim', 'dome', n, over=.36, tall=tall, top=top, rib=.05, ribs=16)
    # ---- the long body, and the wing behind
    block(-85.5, 84.9, -58, 0, [('pln', 6.4), ('pln', 7.1)], (1, 2, 3), bay=8); block(-8.9, 58.9, -146, -58, [('pln', 7.4), ('pln', 7.9)], (1, 2, 3), bay=8.5)
    # ---- north wing
    block(-86.4, -70.0, -20, 6, [('win', 6.6), ('win', 7.4)], bay=3.2, crest='gold'); turret(-83.4, 5.2, 0, 11.8, 3.2, 3.6, .9); block(-61.4, -51.9, -20, 7.5, [('win', 6.6), ('win', 7.4)], (0,), bay=3.0, crest='gold')
    H = block(-70.8, -60.8, -8, 13, [('win', 6.6), ('win', 7.0), ('win', 5.8)], bay=3.2, crest=False)
    for x in (-69.9, -61.7):
        for z in (-7, 12.0): m.chhatri(x, z, H + .3, 1.05, 1.9, 'trim', 'dome', 4, top=.8, rib=.05, ribs=12)
    with m.at(-65.8, 0, 2.5):
        for i, L in m.faces(8, 4.9): m.wall(L, 3.4, 'stone', [Open(0, H + .8, 1.4, 2.3, 'cusped', .3, 'dark', .24, .1, 'carved', sill=False)], y=H + .2)
        m.cornice(ngon(8, 4.9), H + 3.4, .55, 'trim', 'old'); m.dome(0, 0, H + 3.9, 4.35, 'dome', 'old', 1.0, .1, 32, .04, 20, .55)
    for x in (-74.6, -55.4): turret(x, -4, 13, 18.8, 2.9, 3.5, 1.0)
    block(-52.5, -44.1, -16, 10, [('win', 6.6), ('win', 7.0), ('win', 5.8)], bay=2.9); turret(-43.6, 6.4, 0, 19.5, 1.7, 2.4)
    block(-42.6, -22.0, -30, 5.5, [('win', 6.2), ('win', 7.4), ('arc', 7.3)], (0,), bay=2.6)
    with m.at(-32.4, 0, 9):
        arcade(20, 0, 5.9, 8, .8); gallery(20, 5.9, 6.4, 8); m.box(0, 12.2, -2.0, 20.2, .3, 4.2, 'old')
        for g in (-1, 1):
            with m.at(g * 10, 0, -1.8, g * PI / 2): m.wall(3.6, 12.3, 'stone')
    m.solid(-42.46, 0, -22.5, 9, 12.52)
    # ---- the great tower
    m.solid(-36.55, -13.82, -26.92, -4.18, 48.7); y = 13
    with m.at(-31.7, 0, -9):
        for k, (w, h) in enumerate(((10.2, 5.6), (10.0, 5.6), (9.8, 5.8), (9.6, 5.8), (9.4, 6.0), (9.2, 6.6))):
            for i, L in m.sides(w, w):
                big = k in (2, 3); o = Open(0, y + 1.2, 2.5 if big else 1.0, 3.2 if big else 2.4, 'cusped' if big else 'flat', .6, 'dark' if big else 'window', .3, .12, 'carved', 'wood', sill=False)
                m.wall(L, h, 'stone', [o] if k < 5 else [Open(x, y + 1.3, 1.1, 3.0, 'cusped', .5, 'dark', .2, .1, 'carved', sill=False) for x in (-2, 0, 2)], y=y, bands=[(y + .55, y + .8, 'red'), (y + h - 1.0, y + h - .78, 'red')])
                for g in (-1, 1): m.box(g * (L / 2 - .7), y, .1, 1.5, h, .24, 'stone')
                if big: m.brackets(3.2, y + .35, .8, .8, .7, 'trim', .18); m.box(0, y + 1.1, .45, 3.6, .16, 1.0, 'trim'); m.panels(3.5, y + 1.25, .75, 'trim', 'carved', .85, 1.2); m.hood(3.5, y + 4.0, .6, 'dome', 1.3, .2)
            m.cornice(rect(w, w), y + h - .45, .7, 'trim', 'old'); y += h
        for i, L in m.sides(9.2, 9.2): m.brackets(L, y - .4, 1.4, 1.0, .8, 'trim', .24)
        m.ring(rect(9.2, 9.2), [(0, y + .9), (1.1, y + 1.0), (1.15, y + 1.3), (-2, y + 1.32)], 'trim', 'old')
        for i, L in m.sides(10.9, 10.9): m.panels(L, y + 1.3, 1.0, 'trim', 'carved', 0, 1.8)
        for a in (-1, 1):
            for b in (-1, 1): m.lathe(a * 4.7, b * 4.7, [(.3, y - 3.2), (1.3, y - 1.6), (1.3, y + 1.3)], 'trim', 8); m.chhatri(a * 4.7, b * 4.7, y + 1.3, 1.35, 2.3, 'trim', 'dome', 8, top=.8, rib=.05, ribs=12)
        for i, L in m.faces(8, 3.9): m.wall(L, 2.4, 'stone', y=y + 1.3)
        for i, L in m.faces(8, 3.9): m.panels(L, y + 3.6, .8, 'trim', 'carved', 0, 9)
        m.box(0, y + 3.5, 0, 5.4, .2, 5.4, 'old'); m.chhatri(0, 0, y + 3.7, 2.9, 3.6, 'trim', 'dome', 8, over=.4, tall=1.05, top=.9, col=.26, rib=.05, ribs=20)
    # ---- the middle: the Durbar front and its big dome
    for x0, x1 in ((-22.3, -10.0), (5.5, 19.1)):
        c = (x0 + x1) / 2; w = x1 - x0; H = block(x0, x1, -30, 10, [('arc', 5.9), ('win', 6.4), ('arc', 5.2)], bay=3.2, crest=False)
        with m.at(c, 0, 10.0): m.jharokha(4.2, 3.6, 7.2, 1.3, 'trim', roof=False); m.hood(4.8, 10.9, 1.5, 'dome', 1.7, .25); m.slab(affinity.translate(outline('round', 4.8, 1.7, n=8), 0, 10.9), 0, .2, 'carved')
        with m.at(c, 0, 9.6): grand(w - 3.4, H + .2, 8.6, 1, 22)
        for x in (x0 + 1.2, x1 - 1.2): m.box(x, H, 9.0, 2.0, 3.0, 2.0, 'stone'); m.cornice([(x + a, 9.0 + b) for a, b in rect(2, 2)], H + 2.9, .35, 'trim', 'trim'); m.chhatri(x, 9.0, H + 3.2, 1.25, 2.1, 'trim', 'dome', 8, top=.8, rib=.05, ribs=12)
    H = block(-10.3, 5.8, -30, 18, [('win', 9.2), ('win', 7.2), ('arc', 7.8)], bay=4.0, crest=False); c = -2.23
    with m.at(c, 0, 18):
        m.jharokha(9.6, 6.0, 9.4, 1.6, 'trim', roof=False, cols=4); grand(14.2, H + .1, 9.6, 3, 24)
        with m.at(0, 0, 3.6):           # the porch
            for i, L in m.sides(13.2, 7.2, (0, 1, 3)):
                with m.at(0, 0, 0): arcade(L, 0, 6.2, 3 if i == 0 else 2, .5, False, 'open')
            m.box(0, 6.2, 0, 13.4, .3, 7.4, 'trim'); m.eave(rect(13.4, 7.4), 6.5, .9, .3, 'trim', .1, 'old')
            for i, L in m.sides(12.8, 6.8, (0, 1, 3)): m.balustrade(L, 6.6, 1.0, 'trim', .45)
            for k in range(4): m.box(0, 0, 4.4 - k * .4, 9, .16 * (k + 1), .42, 'trim')
    m.solid(-8.64, 18, 4.47, 22, 6.56)
    for x in (-9.3, 4.8): m.box(x, H, 17.0, 2.2, 3.4, 2.2, 'stone'); m.chhatri(x, 17.0, H + 3.4, 1.35, 2.3, 'trim', 'dome', 8, top=.8, rib=.05, ribs=12)
    with m.at(c, 0, 1):
        y = H + .2; R = 7.4
        for i, L in m.faces(16, R): m.wall(L, 11.0, 'stone', [Open(0, y + 5.4, 1.5, 3.8, 'cusped', .45, 'dark', .3, .12, 'carved', sill=False)] if i % 2 == 0 else [], y=y, bands=[(y + 4.4, y + 4.65, 'red')])
        m.eave(ngon(16, R), y + 11.0, 1.3, .5, 'trim', .14, 'old')
        for i, L in m.faces(16, R):
            if i % 2 == 0: m.hood(2.6, y + 9.4, .8, 'dome', 1.3, .22); m.panels(2.6, y + 4.5, .8, 'trim', 'carved', .5, 1.3)
        m.ring(ngon(16, R - .2), [(0, y + 11), (0, y + 11.6), (.15, y + 11.7), (.15, y + 11.95), (-.5, y + 12)], 'trim', 'old'); m.dome(0, 0, y + 11.9, 6.9, 'dome', 'old', 1.02, .09, 48, .02, 24, .6, k=14)
    # ---- the link and the south wing
    block(18.5, 37.9, -30, 5, [('win', 6.2), ('win', 6.8), ('arc', 5.4)], (0,), bay=2.8, crest='gold')
    with m.at(27.9, 0, 9):
        arcade(19.4, 0, 6.2, 7, .8); gallery(19.4, 6.2, 6.6, 7); m.box(0, 12.7, -2, 19.6, .3, 4.2, 'old')
        for g in (-1, 1):
            with m.at(g * 9.7, 0, -1.8, g * PI / 2): m.wall(3.6, 12.8, 'stone')
    m.solid(18.18, 0, 37.7, 9, 14.75); m.chhatri(24.4, -8, 19, 3.0, 2.2, 'trim', 'dome', 8, tall=.8)
    block(35.2, 85.2, -34, 6, [('arc', 6.2), ('win', 6.4), ('win', 6.2)], (0, 1), bay=3.6, crest=False)
    for x0, x1 in ((40.7, 51.7), (67.0, 77.8)):
        H = block(x0, x1, -26, 9, [('arc', 6.2), ('win', 6.4), ('win', 6.2)], bay=3.5, crest=False)
        with m.at((x0 + x1) / 2, 0, 9): grand(x1 - x0 - .4, H - 1.0, 8.4, 1, 20, True); m.jharokha(4.4, 3.4, 7.0, 1.3, 'trim', roof=False, cols=3); m.hood(4.6, 10.5, 1.5, 'dome', 1.4, .22); m.slab(affinity.translate(outline('round', 4.6, 1.4, n=8), 0, 10.5), 0, .2, 'carved')
    H = block(49.8, 67.9, -26, 12.5, [('arc', 6.2), ('win', 6.4), ('arc', 6.2)], bay=3.6, crest=False)
    with m.at(58.8, 0, 12.6): grand(15.2, H - .6, 11.8, 3, 24, True); m.jharokha(6.4, 3.6, 7.0, 1.4, 'trim', roof=False, cols=4)
    for x, z in ((50.4, 11.6), (67.2, 11.6)): turret(x, z, 0, 21.5, 1.9, 2.6)
    for x, z, y in ((36.4, 5.2, 18.6), (81.6, 4.2, 18.8)): turret(x, z, 0, y, 2.4, 2.9)
    for x in (40.6, 77.6): m.lathe(x, 8.2, [(1.3, 18.6), (1.35, 19.6), (1.2, 21.2), (.8, 23.6), (.35, 25.0)], 'dome', 12, .1, 6); m.finial(x, 8.2, 24.9, 1.6, 'old')
    with m.at(64.4, 0, 16.4):          # the south porch
        for i, L in m.sides(8.2, 7.4, (0, 1, 3)): m.wall(L, 6.6, 'stone', [Open(0, 0, 4.4, 5.2, 'cusped', .6, 'open', .5, .14, 'carved', sill=False)])
        m.box(0, 6.4, 0, 8.4, .3, 7.6, 'trim'); m.hood(6.4, 6.2, 4.2, 'dome', 2.6, .3); m.slab(affinity.translate(outline('round', 6.4, 2.6, n=8), 0, 6.2), 0, 3.9, 'carved')
        for x, z in ((-3.7, 3.3), (3.7, 3.3)): m.chhatri(x, z, 6.6, .8, 1.3, 'trim', 'dome', 4, top=.7)
    m.solid(60.3, 12.5, 68.5, 20, 6.85); m.solid(70.18, 0, 75.24, 11.6, 11.62); m.solid(45.0, 0, 49.77, 11.6, 11.62); return m
