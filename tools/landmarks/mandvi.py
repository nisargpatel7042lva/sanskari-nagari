"""Mandvi Gate: the white gate in the middle of the old city."""
from kit import *

def mandvi():
    m = Kit('mandvi'); S = m.skin; S('white', 'smooth', '#efe9dc'); S('trim', 'smooth', '#f4efe4'); S('inside', 'smooth', '#d8d0c0'); S('brown', 'smooth', '#94603f'); S('lattice', 'smooth', '#8a5a40'); S('stone', 'stone', '#b7a88f'); S('dial', 'smooth', '#f8f6ee')
    A = 18.0; H = 6.95; T = 1.5; holes = lambda d: [Open(x, 0, 3.7, 5.75, 'pointed', d, 'open', 0, 0, 'inside', sill=False) for x in (-5.45, 0, 5.45)]
    for i, w in m.sides(A, A):
        m.wall(w, H, 'white', holes(T))
        with m.at(0, 0, -T, PI): m.wall(w - 2 * T, H, 'inside', holes(0))
        for x in (-5.45, 0, 5.45):          # a thin raised edge round each arch, up to the springing blocks
            c = affinity.translate(outline('pointed', 3.7, 5.75), x, 0); m.slab(c.buffer(.16, join_style='mitre', mitre_limit=1.6).difference(c).difference(rect2(-99, -9, 99, 3.3)), 0, .06, 'trim')
            for g in (-1, 1): m.box(x + g * 1.98, 3.18, .02, .34, .16, .2, 'trim')
        for x, k in ((-7.95, 1.0), (-2.72, 1.1), (2.72, 1.1), (7.95, 1.0)):       # blind niches on the piers
            for y, h in ((1.35, 1.0), (3.1, 1.25), (4.7, 1.25)):
                c = affinity.translate(outline('cusped', .62, h * .8), x, y + h * .06); f = rect2(x - k * .42, y, x + k * .42, y + h); m.slab(f.difference(c), 0, .05, 'trim'); m.slab(f.buffer(.05, join_style='mitre').difference(f), 0, .085, 'trim')
            wd = 1.75; m.box(x, 0, -T / 2, (wd if abs(x) < 5 else 1.7) + .1, 1.05, T + .1, 'stone'); m.box(x, 1.05, -T / 2, (wd if abs(x) < 5 else 1.7) + .06, .07, T + .06, 'trim')
        m.brackets(w, 6.45, .52, .42, .52, 'trim', .17)
        with m.at(0, 0, 0):        # the parapet with its long panels
            m.wall(w, 1.45, 'white', y=7.15); n = 9; q = w / n
            for k in range(n): f = rect2(-w / 2 + q * k + .3, 7.5, -w / 2 + q * (k + 1) - .3, 8.1); m.slab(f.buffer(.07, join_style='mitre').difference(f), 0, .045, 'trim'); m.box(-w / 2 + q * k, 7.15, .02, .14, 1.45, .12, 'trim')
            m.box(0, 8.58, -.12, w + .1, .1, .5, 'trim'); m.box(0, 7.4, -.42, w, 1.2, .1, 'white')
        for x in (-7.4, -2.95, 2.95, 7.4):
            hx, hz = (1 if abs(x) < 5 else .7), T / 2; c, q = round(math.cos(i * PI / 2)), round(math.sin(i * PI / 2)); X, Z = x * c + (A / 2 - hz) * q, -x * q + (A / 2 - hz) * c; a, b = (hx, hz) if c else (hz, hx); m.solid(X - a, Z - b, X + a, Z + b, 8.4)
    m.ring(rect(A, A), [(0, 6.95), (.5, 6.98), (.56, 7.05), (.56, 7.14), (0, 7.24)], 'brown')
    for x in (-3.2, 3.2):
        for z in (-3.2, 3.2):
            m.box(x, 0, z, 1.7, 1.0, 1.7, 'stone'); m.box(x, 1.0, z, 1.5, 6.4, 1.5, 'inside'); m.box(x, 3.2, z, 1.7, .16, 1.7, 'trim'); m.solid(x - .85, z - .85, x + .85, z + .85, 7)
    for i, w in m.sides(6.4, 6.4):          # arches between the pillars inside
        for z in (.6, -.6):
            with m.at(0, 0, z, 0 if z > 0 else PI): m.wall(15, 7.0, 'inside', [Open(x, 0, 4.7, 6.0, 'pointed', .6, 'open', 0, 0, 'inside', sill=False) for x in (-5.65, 0, 5.65)]) if i < 2 else None
    m.box(0, 7.0, 0, 15.6, .4, 15.6, 'inside', top='white'); m.box(0, 7.3, 0, 17.4, .1, 17.4, 'white')
    def rail(y, w):
        with m.fine():
            for i, L in m.sides(w, w):
                for h in (.35, .65, .95): m.rod((-L / 2, y + h, 0), (L / 2, y + h, 0), .025, 'iron', 4)
                for k in range(5): m.rod((-L / 2 + L * k / 4, y, 0), (-L / 2 + L * k / 4, y + .98, 0), .03, 'iron', 4)
    def tier(y, w, h, n, out, drop):
        for i, L in m.sides(w, w):
            for k in range(n + 1): m.box(-L / 2 + .17 + (L - .34) * k / n, y, -.17, .34, h, .34, 'trim')
            for k in range(n):         # wooden lattice in the upper part of each opening
                a, b = -L / 2 + .34 + (L - .34) * k / n, -L / 2 + (L - .34) * (k + 1) / n; f = rect2(a, y + h * .58, b, y + h - .12); m.flat(f, -.24, 'lattice'); r = f.difference(f.buffer(-.07)); m.slab(r, -.24, -.12, 'lattice'); u = max(3, round((b - a) / .24)); hh = f.bounds[3] - f.bounds[1]
                for j in range(1, u): m.slab(rect2(a + (b - a) * j / u - .025, f.bounds[1], a + (b - a) * j / u + .025, f.bounds[3]), -.24, -.16, 'lattice')
                for j in range(1, 6): m.flat(rect2(a, f.bounds[1] + hh * j / 6 - .025, b, f.bounds[1] + hh * j / 6 + .025), -.17, 'lattice')
            with m.at(0, 0, -1.25): m.wall(L - 2.5, h, 'white', [Open(x, y + (.1 if x == 0 else .9), .95, 2.0 if x == 0 else 1.1, 'flat', .12, 'shutter' if x == 0 else 'jali', .08, .04, 'trim', 'lattice', bars=(2, 1), sill=False) for x in ((-L * .27, 0, L * .27) if L > 7 else (0,))], y=y)
            m.box(0, y, -.17, L, .5, .12, 'white')
        m.box(0, y + h - .12, 0, w, .14, w, 'trim'); m.ring(rect(w, w), [(-.02, y + h - drop), (out, y + h), (out + .04, y + h + .14), (-.6, y + h + .5)], 'trim', 'brown'); m.ring(rect(w, w), [(out, y + h - .02), (out + .07, y + h), (out + .07, y + h + .16), (-.6, y + h + .53)], 'brown', 'brown')
    m.box(0, 7.4, 0, 9.3, .35, 9.3, 'white'); tier(7.7, 8.7, 3.5, 5, .85, 1.15); rail(11.75, 8.4); tier(11.7, 5.6, 2.9, 3, .85, 1.0); rail(15.1, 5.2)
    m.box(0, 14.9, 0, 2.5, 2.0, 2.5, 'white')
    for i, w in m.sides(2.5, 2.5): m.clock(16.0, .62, 'dial', 'dark')
    m.ring(rect(2.5, 2.5), [(0, 16.4), (.6, 16.95), (.66, 17.08), (-.4, 17.3)], 'trim', 'brown'); rail(17.25, 2.6)
    for i in range(8): a = i * PI / 4; m.box(math.sin(a) * .66, 17.2, math.cos(a) * .66, .17, 1.15, .17, 'trim')
    m.lathe(0, 0, [(.4, 18.3), (1.0, 18.35), (1.02, 18.5), (.2, 18.75)], 'brown', 8); [m.rod((math.sin(a) * .7, 18.5, math.cos(a) * .7), (0, 19.35, 0), .03, 'iron', 4) for a in np.arange(8) * PI / 4]; m.rod((0, 18.6, 0), (0, 21, 0), .035, 'iron', 6)
    for x, z in ((9, 9), (-9, -9)):         # the round corner turrets
        m.lathe(x, z, [(1.42, 0), (1.42, .9), (1.32, .98), (1.22, 6.3), (1.3, 6.35), (1.62, 6.95)], 'white', 28); m.lathe(x, z, [(1.62, 6.95), (1.75, 7.0), (1.75, 7.14), (1.5, 7.22)], 'brown', 28); m.lathe(x, z, [(1.46, 7.2), (1.46, 8.5), (1.56, 8.55), (1.56, 8.66), (.02, 8.7)], 'white', 28); m.solid(x - 1.1, z - 1.1, x + 1.1, z + 1.1, 8.5)
        for k in range(10):
            with m.at(x, 0, z, k * PI / 5):
                with m.at(0, 0, 1.24): m.brackets(.4, 6.35, .58, .34, .4, 'trim', .15)
                with m.at(0, 0, 1.44): f = rect2(-.3, 7.45, .3, 8.2); m.slab(f.buffer(.05, join_style='mitre').difference(f), 0, .06, 'trim')
        for t in (0, PI / 2, PI, -PI / 2):
            with m.at(x, 0, z, t):
                for y in (1.9, 4.2): [m.slab(rect2(e - .09, y, e + .09, y + .85), 1.1, 1.3, 'dark') for e in (-.2, .2)]
        m.chhatri(x, z, 8.68, .92, 1.0, 'iron', 'brown', 8, col=.06, over=.3, tall=1.0, top=.9)
    for x, z in ((-9, 9), (9, -9)): m.box(x * .985, 7.1, z * .985, .7, 1.6, .7, 'trim'); m.finial(x * .985, z * .985, 8.7, 1.5, 'trim')
    return m
