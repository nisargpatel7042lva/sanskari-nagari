"""Kirti Mandir: the memorial of the Gaekwads, pale dressed stone under a tall ribbed spire."""
from kit import *

def kirti():
    m = Kit('kirti'); S = m.skin; S('ash', 'stone', '#d3c5a8'); S('trim', 'smooth', '#cfc0a2'); S('spire', 'stone', '#b3a68c'); S('carved', 'carved', '#d2c3a5'); S('door', 'smooth', '#8a4326'); S('wood', 'smooth', '#7c3f28'); S('red', 'smooth', '#a05a42'); S('bronze', 'metal', '#8a7a4a'); S('old', 'smooth', '#9c917b')
    m.solid(-11.74, -10.5, 11.34, 10.5, 14.07); m.solid(-11.82, 0, -4.94, 11.5, 13.69); m.solid(4.73, 0, 11.34, 11.5, 13.69)
    W, D, H = 14.0, 21.0, 12.9; F = dict(frame=0, sill=False)
    def bays(L, y):          # two storeys of small balcony windows
        m.jharokha(2.5, 2.7, y + 1.6, .75, 'ash', 'trim', roof=False); m.jharokha(2.5, 2.7, y + 6.4, .75, 'ash', 'trim', roof=False); m.box(0, y + 9.35, .5, 2.6, .5, .9, 'trim')
        with m.fine(): m.merlons(2.6, y + 9.85, .45, 'trim', .4, .85, .1)
    def windows(): return [Open(0, y, 1.6, 2.1, 'flat', .35, 'window', 0, 0, 'trim', 'wood', bars=(2, 4), sill=False) for y in (2.5, 7.3)]
    for i, L in m.sides(W, D):
        if i in (0, 2):
            m.wall(L, H, 'ash', [Open(0, 1.2, 4.4, 8.6, 'cusped', .75, 'window', wood='wood', skin='trim', bars=(8, 10), **F)]); P = rect2(-4.0, 1.2, 4.0, 11.6); q = rect2(-2.95, 1.2, 2.95, 10.6); m.slab(P.difference(q), 0, .16, 'carved'); m.slab(P.buffer(.14, join_style='mitre').difference(P).difference(rect2(-9, 0, 9, 1.2)), 0, .24, 'trim'); m.slab(q.buffer(.0).difference(q.buffer(-.12, join_style='mitre')).difference(rect2(-2.8, 1.2, 2.8, 1.4)), .0, .22, 'trim')
            for g in (-1, 1): m.slab(affinity.translate(Point(0, 0).buffer(.42, 6), g * 2.1, 9.55), 0, .12, 'carved')
            m.box(0, 5.75, -.5, 4.4, .5, .6, 'carved')
            with m.at(0, 1.2, -.62): m.box(0, 0, .06, 3.1, 4.6, .12, 'door'); [m.box(x, 0, .12, .16, 4.6, .3, 'trim') for x in (-1.6, 1.6, -2.1, 2.1)]; [m.box((c - 2.5) * .5, .12 + r * .56, .15, .36, .4, .08, 'door') for c in range(6) for r in range(8)]
        else: m.wall(L, H, 'ash', [Open(x, y, 1.5, 2.6, 'flat', .4, 'window', .16, .08, 'trim', 'wood', bars=(2, 4)) for x in (-1.9, 0, 1.9) for y in (2.2, 7.2)])
    with m.at(0, 0, 0):
        m.ring(rect(W, D), [(0, 11.95), (.5, 12.2), (.5, 12.35), (0, 12.5)], 'trim', None)
    for a in (-1, 1):
        for b in (-1, 1):           # four corner blocks, each with an open pavilion on top
            with m.at(a * 8.3, 0, b * 8.0):
                w = 6.9; m.plinth(rect(w, w), 0, 1.6, .28, 'ash')
                for i, L in m.sides(w, w): m.wall(L, H, 'ash', windows()); bays(L, 0)
                m.band(rect(w, w), 5.75, .22, .08, 'trim'); m.eave(rect(w, w), 12.92, 1.25, .45, 'trim', .14, 'ash'); m.ring(rect(w - .4, w - .4), [(0, 12.9), (0, 14.3), (.1, 14.35), (.1, 14.55), (-.3, 14.6)], 'ash', 'ash'); y = 14.55
                for i, L in m.sides(w - 1.0, w - 1.0):
                    for x in (-L / 2, -L / 2 + 1.45, L / 2 - 1.45): m.column(x, 0, y, 3.3, .27, 'trim', 8)
                m.box(0, y + 3.3, 0, w - .5, .4, w - .5, 'trim'); m.eave(rect(w - .5, w - .5), y + 3.72, 1.1, .42, 'trim', .13, 'ash'); m.ring(rect(w - .8, w - .8), [(0, y + 3.7), (0, y + 4.35), (-.25, y + 4.4)], 'trim', 'spire'); Y = y + 4.4
                for p in rect(w - 1.5, w - 1.5): m.box(p[0], Y, p[1], .8, .22, .8, 'trim'); m.lathe(p[0], p[1], [(.4, Y + .2), (.36, Y + .45), (.05, Y + .85)], 'old', 8)
                m.ring(ngon(8, 2.75), [(0, Y), (0, Y + .45), (-.12, Y + .5), (-.6, Y + 1.15), (-1.35, Y + 1.7), (-1.75, Y + 1.85), (-1.75, Y + 2.0), (-1.6, Y + 2.05)], 'spire', 'old'); m.finial(0, 0, Y + 2.0, 2.5, 'old')
    m.box(0, 12.6, 0, 16, .5, 21, 'ash')
    for i, L in m.sides(W, D):
        with m.at(0, 0, -.1): m.balustrade(9.6 if i % 2 == 0 else 9.2, 13.1, 1.15, 'trim', .4, z=.0)
    # ---- the spire
    m.box(0, 13, 0, 12.2, 3.6, 12.2, 'ash')
    for i, L in m.sides(12.2, 12.2):
        m.wall(3.2, 3.5, 'ash', [Open(0, 13.1, 2.1, 2.9, 'round', .5, 'window', .22, .1, 'trim', 'wood', bars=(4, 4), sill=False)], y=13.1)
        for x in (-1.75, 1.75): m.column(x, .5, 13.0, 3.6, .24, 'trim', 10)
        m.box(0, 16.5, .4, 4.3, .3, 1.0, 'trim')
    m.cornice(rect(12.2, 12.2), 16.5, .5, 'trim', 'spire')
    for i, L in m.sides(11.6, 11.6): m.panels(L, 16.95, .7, 'trim', 'carved', 0, 1.3)
    R = lambda t: 1.75 + (5.75 - 1.75) * max(0, 1 - t ** 1.75) ** .92; y0, y1 = 17.0, 27.2; pr = [(R(t), y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 15)]; m.lathe(0, 0, pr, 'spire', 16, crease=60)
    for i in range(16):           # ribs of small carved blocks
        a = 2 * PI * i / 16; big = i % 2 == 0
        with m.at(0, 0, 0, a):
            m.add(*(lambda V: (V, [t for j in range(len(pr) - 1) for t in ((j * 4, j * 4 + 1, j * 4 + 5), (j * 4, j * 4 + 5, j * 4 + 4), (j * 4 + 1, j * 4 + 2, j * 4 + 6), (j * 4 + 1, j * 4 + 6, j * 4 + 5), (j * 4 + 2, j * 4 + 3, j * 4 + 7), (j * 4 + 2, j * 4 + 7, j * 4 + 6))]))([(x, y, r + o) for r, y in pr for x, o in ((-.17, -.2), (-.17, .12), (.17, .12), (.17, -.2))]), 'trim')
            for t in np.linspace(.01, .97, 34): m.box(0, y0 + (y1 - y0) * t, R(t) + .12, .36, .17, .26, 'old', .26, .2)
    for i, L in m.sides(2, 2):            # small shrines climbing each face
        for t, w, h in ((.02, 2.2, 3.6), (.47, 1.5, 1.6)):
            z = R(t) - .9 + (.25 if t > .1 else .1); y = y0 + (y1 - y0) * t; m.box(0, y, z, w, h, 1.7, 'spire'); m.box(0, y + h * .25, z + .86, w * .5, h * .5, .06, 'dark'); [m.column(g * w * .36, z + .95, y + h * .12, h * .8, w * .06, 'trim', 6) for g in (-1, 1)]; p = [(x, q + z) for x, q in rect(w, 1.9)]; m.eave(p, y + h + .12, .35, .14, 'trim', .08, 'trim'); m.ring(p, [(-.1, y + h + .1), (-.12, y + h + .5), (-.4, y + h + .9), (-.62, y + h + 1.05)], 'spire', 'old'); m.finial(0, z, y + h + 1.0, 1.0, 'old')
    m.ring(ngon(16, 1.8, PI / 16), [(0, 27.1), (.18, 27.2), (.18, 27.55), (.3, 27.6), (.3, 27.8), (-1.4, 27.9)], 'trim', 'trim')
    m.lathe(0, 0, [(.5, 27.85), (.3, 28.0), (.55, 28.15), (.72, 28.55), (.55, 28.95), (.2, 29.1), (.12, 29.2), (.12, 30.2)], 'bronze', 16)
    c = Point(0, 0).buffer(.62, 12).difference(Point(0, .28).buffer(.58, 12)); m.slab(affinity.translate(c, 0, 29.85), -.07, .07, 'bronze', True); s = Point(0, 0).buffer(.5, 12).difference(Point(0, 0).buffer(.34, 12)); s = unary_union([s] + [affinity.rotate(Polygon([(-.06, .45), (.06, .45), (0, .85)]), k * 20, origin=(0, 0)) for k in range(18)]); m.slab(affinity.translate(s, 0, 31.0), -.06, .06, 'bronze', True)
    # ---- steps with a red pierced railing
    for k in range(6): m.box(0, 0, 13.6 - k * .38, 4.6, .2 * (k + 1), .38 if k < 5 else 3.2, 'ash')
    m.box(0, 0, 11.4, 6.2, 1.2, 2.0, 'ash')
    for g in (-1, 1):
        for x, z, h in ((2.75, 12.4, 1.2), (2.75, 14.0, .1)): m.box(g * x, 0, z, .42, h + 1.1, .42, 'ash'); m.finial(g * x, z, h + 1.1, .7, 'old')
        m.box(g * 2.75, .1, 13.2, .16, 1.0, 1.3, 'red')
    return m
