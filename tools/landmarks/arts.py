"""Faculty of Arts, MS University: red brick with green glazed lines, white arches with teeth, and one of the biggest domes in India."""
from kit import *

def teeth(m, x, y, w, h, t, out=.2, skin='white', back='shade', kind='pointed', z=0):       # an arch edge of three rings, the middle one with teeth
    c = affinity.translate(outline(kind, w, h), x, y); r = w / 2; R = w * .66; s = y + h - (math.sqrt(R * R - (R - r) ** 2) if kind == 'pointed' else r); f = lambda a, b: above(c.buffer(b * t, **MI).difference(c.buffer(a * t, **MI) if a else c), s)
    m.slab(f(0, .42), z, z + out, skin); m.slab(f(.42, 1.0), z, z + out * .45, back); m.slab(f(1.0, 1.35), z, z + out, skin); L = c.buffer(t * .71, **MI).exterior; k = t * .62; n = int(L.length / k); g = []
    for i in range(n):
        p, q = L.interpolate(i * k), L.interpolate(i * k + .02)
        if p.y > s + k * .3: a = math.atan2(q.y - p.y, q.x - p.x); g.append(affinity.translate(affinity.rotate(rect2(-k * .27, -t * .3, k * .27, t * .3), a, origin=(0, 0), use_radians=True), p.x, p.y))
    for q in g: m.slab(q, z + out * .4, z + out * .95, skin)
    return c, s
def leaf(m, x, y, h, z=0, skin='stone'): m.slab(Polygon([(x - h * .24, y), (x + h * .24, y), (x + h * .2, y + h * .35), (x + h * .27, y + h * .5), (x + h * .1, y + h * .78), (x, y + h), (x - h * .1, y + h * .78), (x - h * .27, y + h * .5), (x - h * .2, y + h * .35)]), z - .12, z + .14, skin, True)
def lines(a, b, step=1.9): return [(y, y + .1, 'green') for y in np.arange(a, b, step)]

def turret(m, x, z, y0, y1, w=1.2):          # a corner pier that grows out of a carved bracket and ends in a tiny pavilion
    m.lathe(x, z, [(.05, y0 - 2.0), (.24, y0 - 1.75), (.2, y0 - 1.6), (.42, y0 - 1.25), (.36, y0 - 1.1), (.62, y0 - .7), (.56, y0 - .55), (.82, y0 - .12), (.82, y0)], 'stone', 12)
    with m.at(x, 0, z):
        for i, L in m.sides(w, w): m.wall(L, y1 - y0, 'brick', y=y0, bands=[(y0 + (y1 - y0) * .5, y0 + (y1 - y0) * .5 + .3, 'stone')] + lines(y0 + .9, y1, 1.9))
        m.cornice(rect(w, w), y1 - .25, .32, 'stone', 'stone')
        for a, b in rect(w * .72, w * .72): m.column(a, b, y1 + .05, 1.25, .11, 'stone', 6)
        m.ring(rect(w * .5, w * .5), [(0, y1), (0, y1 + 1.3)], 'shade'); m.eave(rect(w, w), y1 + 1.5, .34, .16, 'stone', .07, 'stone'); m.ring(rect(w * .9, w * .9), [(0, y1 + 1.45), (0, y1 + 1.75), (-.16, y1 + 1.8), (-.16, y1 + 2.0), (-.3, y1 + 2.05)], 'stone', 'stone'); m.dome(0, 0, y1 + 1.95, w * .36, 'stone', tall=.8, n=12, top=1.0, k=5)

def crown(m, L, H, big=4.4, y=11.9, wide=True):        # the horseshoe arch at the top of a tower
    h = H - .3 - y; c, s = teeth(m, 0, y, big, h, .52, .26); o = above(c.buffer(.8, **MI), H - .1); m.slab(o, -.9, .02, 'brick', True); leaf(m, 0, y + h + .55, 1.7, .1)
    with m.at(0, 0, -.42): m.wall(big + .4, h + .1, 'brick', [Open(0, y + .35, big * .6, h - 1.3, 'pointed', .3, 'window', .3, .1, 'red', 'wood', bars=(5, 5), sill=False)], y=y)
    m.box(0, y - .28, .16, big + 1.3, .3, .62, 'stone')
def big_open(L, H, big=4.4, y=11.9): return Open(0, y, big, H - .3 - y, 'pointed', .42, 'open', 0, 0, 'white', sill=False)

def small_tower(m, w, H, which):
    m.plinth(rect(w, w), 0, .9, .2, 'stone')
    for i, L in m.sides(w, w):
        B = [(6.9, 7.12, 'stone')] + lines(1.6, H, 1.85)
        if i not in which: m.wall(L, H, 'brick', [Open(0, 3.0, 1.7, 2.6, 'flat', .35, 'shutter', .3, .1, 'stone', 'gwood', bars=(2, 1)), Open(0, 9, 1.6, 3.0, 'pointed', .35, 'window', .3, .1, 'white', 'gwood')], bands=B); continue
        m.wall(L, H, 'brick', [Open(0, 3.0, 1.7, 2.6, 'flat', .35, 'shutter', .42, .14, 'stone', 'gwood', bars=(2, 1)), *[Open(g * .62, 8.0, .84, 2.9, 'cusped', .35, 'window', .13, .1, 'stone', 'gwood', bars=(1, 3), sill=False) for g in (-1, 1)], big_open(L, H)], bands=B)
        m.box(0, 6.1, .16, 3.1, .24, .5, 'stone'); m.box(0, 6.34, .1, 2.8, .14, .32, 'stone'); m.slab(rect2(-1.35, 6.98, 1.35, 7.75), 0, .12, 'carved'); m.box(0, 7.75, .16, 2.9, .2, .46, 'stone'); m.box(0, 10.95, .14, 2.8, .2, .44, 'stone')
        for x in (-1.12, 0, 1.12): m.column(x, .12, 7.95, 2.3, .1, 'stone', 8)
        crown(m, L, H)
    for a in (-1, 1):
        for b in (-1, 1): turret(m, a * (w / 2 - .25), b * (w / 2 - .25), 9.6, H - .4)
    m.box(0, H - .5, 0, w - .3, .5, w - .3, 'stone'); m.lathe(0, 0, [(4.0, H), (4.0, H + .9), (3.85, H + 1.0)], 'old', 28); m.dome(0, 0, H + .9, 3.65, 'old', 'old', 1.02, .05, 32, top=.62)

def big_tower(m, w, H, which):
    m.plinth(rect(w, w), 0, .9, .2, 'stone')
    for i, L in m.sides(w, w):
        B = [(7.0, 7.2, 'stone')] + lines(1.6, H, 1.85)
        if i not in which: m.wall(L, H, 'brick', [Open(x, y, 1.6, 2.8, 'pointed', .35, 'window', .3, .1, 'white', 'gwood') for x in (-2, 2) for y in (2.4, 8.6)], bands=B); continue
        lo = [Open(x, 1.0, 1.36, 5.3, 'cusped', .6, 'jali', .0, .0, 'stone', sill=False) for x in (-1.62, 0, 1.62)]; up = [Open(x, 8.3, 1.1, 2.9, 'round', .6, 'window', .1, .1, 'stone', 'gwood', bars=(2, 3), sill=False) for x in (-1.4, 0, 1.4)]
        m.wall(L, H, 'brick', lo + up + [big_open(L, H, 4.8, 12.1)], bands=B); f = rect2(-2.7, .95, 2.7, 6.9).difference(unary_union([affinity.translate(outline(o.kind, o.w, o.h), o.x, o.y) for o in lo])); m.slab(f, 0, .16, 'stone')
        for x in (-2.44, -.81, .81, 2.44): m.column(x, .22, .95, 4.0, .16, 'stone', 10)
        m.brackets(5.6, 6.45, 1.0, 1.15, .8, 'stone', .2); m.box(0, 7.45, .62, 5.9, .2, 1.4, 'stone')
        with m.at(0, 0, 1.14): m.panels(5.7, 7.65, .95, 'stone', 'carved', 0, 1.1)
        for g in (-1, 1): m.box(g * 2.78, 7.65, .6, .16, .95, 1.1, 'stone')
        for x in (-2.1, -.7, .7, 2.1): m.column(x, .14, 7.65, 3.0, .13, 'red', 8)
        m.box(0, 11.2, .2, 5.0, .24, .6, 'stone'); crown(m, L, H, 4.8, 12.1)
    for a in (-1, 1):
        for b in (-1, 1): turret(m, a * (w / 2 - .2), b * (w / 2 - .2), 10.0, H - .2, 1.3)
    m.box(0, H - .5, 0, w - .3, .5, w - .3, 'stone'); m.lathe(0, 0, [(4.75, H), (4.75, H + 1.3), (4.5, H + 1.4)], 'old', 32); m.dome(0, 0, H + 1.3, 4.35, 'old', 'old', 1.05, .05, 36, top=.55)
    for i in range(12): a = 2 * PI * (i + .5) / 12; n = (math.sin(a), .42, math.cos(a)); rose(m, (n[0] * 4.36, H + 3.35, n[2] * 4.36), n, .42)

def rose(m, o, n, r):          # a round window with a scalloped edge, let into a dome
    with on(m, o, n):
        ring = lambda q: Point(0, 0).buffer(q, 7); pet = unary_union([ring(r * .74), *[affinity.translate(Point(0, 0).buffer(r * .15, 3), math.cos(a) * r * .78, math.sin(a) * r * .78) for a in np.linspace(0, 2 * PI, 13)[:-1]]]); m.slab(ring(r * 1.3).difference(ring(r)), -.35, .16, 'stone'); m.flat(ring(r).difference(pet), .1, 'white'); m.flat(ring(r), .04, 'dark')

def wing(m, w, d, n, H=11.4, which=(0, 2), ends=()):             # two floors of verandah: pointed arches below, square bays with carved screens above
    m.plinth(rect(w, d), 0, .5, .15, 'stone')
    for i, L in m.sides(w, d):
        if i not in which and i not in ends: m.wall(L, H, 'brick', bands=lines(1.6, H, 1.85)); continue
        k = n if i % 2 == 0 else max(2, round(L / (w / n))); q = L / k; xs = [-L / 2 + q * (j + .5) for j in range(k)]; deep = 2.4 if i == 0 else .8; f = 'open' if i == 0 else 'dark'
        m.wall(L, H, 'brick', [Open(x, .5, q * .6, 4.5, 'pointed', .55, f, .24, .1, 'white', sill=False) for x in xs] + [Open(x, 6.4, q * .74, 3.3, 'flat', .55, f, .0, .0, 'stone', sill=False) for x in xs], bands=[(5.6, 5.8, 'stone')] + lines(1.6, 5.4, 1.85))
        for x in xs: m.slab(affinity.translate(rect2(-q * .37, 6.4, q * .37, 7.35), x, 0), -.3, -.12, 'carved', True); m.box(x, 7.35, -.2, q * .74, .14, .3, 'stone'); m.box(x, 6.2, .1, q * .8, .2, .3, 'stone')
        for j in range(k + 1): x = -L / 2 + q * j; x = max(-L / 2 + .2, min(L / 2 - .2, x)); m.column(x, .06, 6.4, 3.3, .2, 'stone', 8)
        if i == 0:
            with m.at(0, 0, -deep): m.wall(L, H, 'red', [Open(x, y, 1.25, 2.9, 'flat', .15, 'door', .14, .06, 'white', 'gwood', bars=(2, 3)) for x in xs for y in (.5, 6.4)])
            m.box(0, 5.4, -deep / 2 - .25, L, .9, deep - .5, 'white'); m.box(0, H - 1.2, -deep / 2 - .25, L, .4, deep - .5, 'white'); m.box(0, 0, -deep / 2, L, .5, deep, 'stone')
        m.box(0, 9.75, .08, L, .25, .34, 'stone'); m.brackets(L, H - .85, .5, .42, .9, 'stone', .2)
    m.cornice(rect(w, d), H - .35, .5, 'stone', 'old')
    for i, L in m.sides(w, d, which + tuple(ends)):
        with m.at(0, 0, -.1): m.balustrade(L, H + .15, .95, 'stone', .45, posts=3.6)

def arts():
    m = Kit('arts'); S = m.skin; S('brick', 'brick', '#bcb4b0'); S('red', 'smooth', '#8e4f40'); S('green', 'smooth', '#7d8f72'); S('white', 'smooth', '#e2d9c6'); S('stone', 'smooth', '#c3b498'); S('carved', 'carved', '#cbbda0'); S('old', 'smooth', '#a89f91'); S('dome', 'smooth', '#cbc4b6'); S('shade', 'smooth', '#5d3a30'); S('gwood', 'smooth', '#47705c'); S('wood', 'smooth', '#4a4a44')
    # ---- the hall under the dome
    W, H, Z = 29.0, 16.8, 3.0; m.solid(-14.5, -11.5, 14.5, 17.6, 17.5)
    with m.at(0, 0, Z):
        m.plinth(rect(W, W), 0, .9, .25, 'stone')
        for i, L in m.sides(W, W, (1, 2, 3)):
            xs = (-9, 0, 9); m.wall(L, H, 'brick', [Open(x, 6.2, 3.6, 7.6, 'pointed', .6, 'window', .1, .1, 'white', 'gwood', bars=(4, 7)) for x in xs] + [Open(x, 1.0, 1.9, 3.2, 'flat', .4, 'door', .3, .1, 'stone', 'gwood', bars=(2, 4)) for x in xs], bands=[(5.2, 5.45, 'stone')] + lines(1.6, H, 1.85))
            for x in xs: teeth(m, x, 6.2, 3.6, 7.6, .4, .2)
            for x in (-13.2, -4.5, 4.5, 13.2): m.box(x, 0, .3, 1.5, H - 1.5, .6, 'brick'); m.box(x, 5.2, .34, 1.62, .3, .74, 'stone'); m.box(x, H - 1.6, .34, 1.62, .3, .74, 'stone')
            m.brackets(L, H - 1.1, .6, .5, .85, 'stone', .24)
        m.cornice(rect(W, W), H - .5, .7, 'stone', 'old')
        for i, L in m.sides(W, W, (1, 2, 3)):
            with m.at(0, H + .2, -.1): m.merlons(L, 0, .9, 'stone', .8)
    # ---- the porch: three great arches on two pillars
    F = 19.6; top = 16.2; sp = 9.3; A = [(0, 7.5), (-8.05, 6.7), (8.05, 6.7)]; hh = lambda w: math.sqrt((.66 * w) ** 2 - (.16 * w) ** 2); P = rect2(-11.6, sp, 11.6, top); arcs = [affinity.translate(outline('pointed', w, hh(w) + .01), x, sp) for x, w in A]
    with m.at(0, 0, F):
        face = P.difference(unary_union(arcs)); m.tiled(face, 0, 'brick', 1.2); m.flat(face, -1.0, 'brick', True)
        for (x, w), c in zip(A, arcs): m.skirt(c, -1.0, .01, 'white', inward=True, sill=sp); teeth(m, x, sp - .02, w, hh(w) + .03, .52, .24); leaf(m, x, sp + hh(w) + .62, 1.7, .12)
        for x in (-4.22, 4.22):
            m.box(x, .9, -.5, 1.5, .5, 1.5, 'stone'); m.box(x, 1.4, -.5, 1.24, .9, 1.24, 'carved'); m.box(x, 2.3, -.5, 1.36, .2, 1.36, 'stone'); m.lathe(x, -.5, [(.55, 2.5), (.6, 2.6), (.48, 2.75), (.46, 4.9), (.54, 4.95), (.54, 5.15), (.45, 5.2), (.43, 7.0), (.5, 7.05), (.5, 7.2), (.45, 7.3), (.62, 7.75), (.62, 7.85)], 'stone', 16, crease=30); m.box(x, 7.85, -.5, .98, .5, .98, 'carved', 1.5, 1.35); m.box(x, 8.35, -.5, 1.6, .16, 1.44, 'stone'); m.box(x, 8.5, -.5, 1.2, .55, 1.15, 'carved', 1.8, 1.3); m.box(x, 9.05, -.5, 1.9, .25, 1.4, 'stone')
        for g in (-1, 1): m.box(g * 11.6, 8.3, -.5, .9, .5, 1.1, 'carved', 1.5, 1.35); m.box(g * 11.6, 8.8, -.5, 1.5, .5, 1.35, 'stone')
        m.brackets(23, top - .15, .55, .42, .8, 'stone', .26); m.box(0, top + .4, -.4, 23.2, .24, 1.8, 'stone'); m.box(0, top + .64, -.5, 23.2, .7, .5, 'brick'); m.box(0, top + 1.3, -.5, 23.2, .16, .7, 'stone')
        with m.at(0, 0, -2.9):     # the wall behind: doors, carved panels and tall green windows
            m.wall(23.2, 15.6, 'brick', [o for x, w in A for o in (Open(x, .9, 2.7, 3.7, 'flat', .4, 'door', .3, .1, 'stone', 'gwood', bars=(4, 4)), Open(x, 6.5, 3.2, 6.9, 'pointed', .45, 'window', .34, .12, 'red', 'gwood', bars=(4, 7)))], bands=[(9.2, 9.5, 'stone')] + lines(1.6, 15, 1.85))
            for x, w in A: m.slab(rect2(x - 1.6, 5.1, x + 1.6, 6.1), 0, .14, 'carved'); m.box(x, 4.75, .12, 3.6, .2, .4, 'stone')
        m.box(0, 15.0, -2.2, 23.2, .5, 2.6, 'white'); m.box(0, 0, -1.4, 23.2, .9, 3.4, 'stone')
        for k in range(5): m.box(0, 0, .3 + .38 * (4 - k) + .19, 22.8, .18 * (k + 1), .38, 'stone')
    m.solid(-5, F - 1, -3.5, F, 9); m.solid(3.5, F - 1, 5, F, 9); m.box(0, H - .2, 16.5, 23.2, .4, 4.6, 'old')
    # ---- the great dome
    y0 = 20.2; R = 11.7; T = 16.4; prof = lambda t: (R * math.cos(t) ** .62, y0 + T * math.sin(t))
    with m.at(0, 0, Z):
        m.lathe(0, 0, [(13.9, H - .2), (13.9, H + 1.1), (13.6, H + 1.25), (12.7, H + 1.4), (12.7, H + 2.5), (12.3, H + 2.65), (12.3, y0 - .15), (11.9, y0), (11.7, y0 + .02)], 'dome', 64); m.lathe(0, 0, [prof(t) for t in np.linspace(0, 1.44, 22)], 'dome', 72, crease=70)
        rx, ry = prof(1.44); m.lathe(0, 0, [(rx + .1, ry - .25), (rx + .5, ry - .1), (rx + .5, ry + .15), (rx - .3, ry + .4), (1.4, ry + .8), (.7, ry + 1.2)], 'dome', 40); m.finial(0, 0, ry + 1.0, 4.2, 'old', 14)
        with m.at(0, ry + 5.3, 0): c = Point(0, 0); g = unary_union([c.buffer(.62, 10).difference(c.buffer(.5, 10)), c.buffer(.16), *[affinity.rotate(rect2(-.035, 0, .035, .85), a, origin=(0, 0)) for a in range(0, 360, 45)]]); m.slab(g, -.05, .05, 'old', True)
        for t, r, k, o in ((.33, 1.02, 16, 0), (.86, .56, 16, .5)):
            a, b = prof(t - .02), prof(t + .02); n = (b[1] - a[1], a[0] - b[0]); x, y = prof(t)
            for i in range(k): q = 2 * PI * (i + o) / k; rose(m, (math.sin(q) * x, y, math.cos(q) * x), (math.sin(q) * n[0], n[1], math.cos(q) * n[0]), r)
        for a in (-1, 1):
            for b in (-1, 1): m.lathe(a * 10.2, b * 10.2, [(3.5, H), (3.5, H + .8), (3.3, H + .9)], 'dome', 28); m.dome(a * 10.2, b * 10.2, H + .8, 3.2, 'dome', 'dome', .95, .03, 32, top=0, petals=False)
    # ---- towers, links and wings
    for g in (-1, 1):
        with m.at(g * 15.6, 0, 16.0): small_tower(m, 8.2, 16.9, (0, 1, 3))
        m.solid(g * 15.6 - 4.2, 11.8, g * 15.6 + 4.2, 20.2, 17)
        with m.at(g * 23.0, 0, 12.0):           # the link, with an archway below
            w, d, h = 7.0, 12.0, 12.6; m.solid(g * 23 - 3.5, 6, g * 23 + 3.5, 18, 12.6)
            for i, L in m.sides(w, d, (0, 2)): m.wall(L, h, 'brick', [Open(0, .4, 3.1, 5.0, 'pointed', 1.2, 'door', .36, .14, 'white', 'gwood', bars=(4, 4), sill=False), *[Open(x, 7.9, .8, 2.5, 'cusped', .4, 'window', .1, .1, 'stone', 'gwood', bars=(1, 3), sill=False) for x in (-1.0, 0, 1.0)]], bands=lines(1.6, h, 1.85)); m.box(0, 7.65, .16, 3.6, .25, .5, 'stone'); m.box(0, 10.6, .3, 3.9, .16, .8, 'stone'); m.box(0, h - .5, .1, L, .3, .4, 'stone'); m.merlons(L, h, .85, 'stone', .75, -.1)
            m.box(0, h - .4, 0, w, .4, d, 'old')
        with m.at(g * 31.2, 0, 14.0): big_tower(m, 9.8, 17.4, (0, 1, 3))
        m.solid(g * 31.2 - 5, 9, g * 31.2 + 5, 19, 17.4)
        with m.at(g * 43.4, 0, 12.0): wing(m, 15.0, 10.4, 4)
        m.solid(g * 43.4 - 7.6, 6.8, g * 43.4 + 7.6, 17.2, 11.6)
        with m.at(g * 56.6, 0, 1.6): wing(m, 11.6, 31.0, 3, which=(0, 2, 1, 3))
        m.solid(g * 56.6 - 5.8, -13.9, g * 56.6 + 5.8, 17.1, 11.6)
        for z in (-10.8, 14.0):             # an open turret with a dome at both ends
            with m.at(g * 56.6, 11.6, z):
                for i, L in m.sides(4.6, 4.6):
                    m.wall(L, 5.4, 'brick', [Open(0, .9, 2.5, 3.9, 'pointed', .4, 'open', .3, .12, 'white', sill=False)], bands=lines(.6, 5, 1.85)); m.panels(2.6, .9, .8, 'stone', 'carved', -.2, 1.2); m.brackets(L, 4.85, .5, .4, .8, 'stone', .18)
                m.box(0, .2, 0, 4.4, .3, 4.4, 'old'); m.cornice(rect(4.6, 4.6), 5.2, .5, 'stone', 'old'); m.lathe(0, 0, [(2.1, 5.6), (2.1, 6.5), (2.0, 6.6)], 'old', 24); m.dome(0, 0, 6.5, 1.95, 'old', 'old', 1.0, .05, 24, top=.75)
                for a, b in rect(4.0, 4.0): m.finial(a, b, 5.65, 1.3, 'stone')
    return m
