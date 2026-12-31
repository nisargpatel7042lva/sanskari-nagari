"""Kashi Vishwanath temple: a hall of carved cream pillars with wavy arches between them, a stepped roof, a little pavilion for Nandi and a tall spire."""
from kit import *
from market import ratha
from shiva import cone, egg, join, chain
from skimage.measure import marching_cubes
import fast_simplification

def sculpt(f, lo, hi, e, faces):         # a mesh from a distance field
    g = [np.arange(a, b, e) for a, b in zip(lo, hi)]; d = f(np.stack(np.meshgrid(*g, indexing='ij'), -1)); V, F, _, _ = marching_cubes(d, 0, spacing=(e, e, e)); V += lo; V, F = fast_simplification.simplify(V.astype('f4'), F.astype('i4'), target_count=faces); V = np.array(V, float); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], n)
    if (V[F[:, 0]] * n).sum() < 0: F = F[:, ::-1]; N = -N
    return V, F, N, V[:, :2]
def dancer(Q):           # the figures that hold up the roof: bent knee, one arm up
    j = join; d = chain(Q, [(0, .62, 0), (.03, .78, .01), (-.01, .96, .01)], [.085, .06, .08], .04); d = j(d, egg(Q, (0, .58, 0), (.11, .08, .085)), .04); d = j(d, egg(Q, (-.03, 1.16, .02), (.062, .075, .065)), .02); d = np.minimum(d, egg(Q, (-.035, 1.24, 0), (.075, .05, .07)))
    d = j(d, chain(Q, [(-.05, .55, 0), (-.07, .3, .05), (-.06, .04, 0)], [.062, .046, .032], .02), .02); d = j(d, chain(Q, [(.05, .55, 0), (.18, .36, .1), (.05, .16, .06)], [.062, .046, .032], .02), .02); d = j(d, chain(Q, [(-.09, 1.02, 0), (-.23, .98, .03), (-.21, 1.2, .06)], [.034, .028, .02], .02), .02); d = j(d, chain(Q, [(.08, 1.02, 0), (.2, .86, .04), (.1, .7, .07)], [.034, .028, .02], .02), .02); return d
def bull(Q):          # Nandi, lying down; he looks to -z
    j = join; d = egg(Q, (0, .34, .15), (.26, .25, .52)); d = j(d, egg(Q, (0, .55, -.12), (.13, .15, .17)), .1); d = j(d, cone(Q, (0, .46, -.25), (0, .72, -.45), .17, .11), .08); d = j(d, cone(Q, (0, .76, -.45), (0, .66, -.7), .11, .07), .04)
    for g in (-1, 1): d = j(d, cone(Q, (g * .08, .84, -.44), (g * .13, 1.0, -.42), .032, .012), .02); d = j(d, cone(Q, (g * .1, .78, -.42), (g * .23, .74, -.38), .035, .02), .02); d = j(d, chain(Q, [(g * .18, .22, -.2), (g * .22, .1, -.5), (g * .16, .07, -.28)], [.075, .055, .045], .03), .04); d = j(d, chain(Q, [(g * .22, .25, .4), (g * .32, .1, .2), (g * .28, .07, .42)], [.12, .07, .05], .03), .05)
    return np.maximum(d, .02 - Q[..., 1])
def elephant(Q):          # a standing elephant with its trunk up; it looks to +z
    j = join; d = egg(Q, (0, .78, -.05), (.27, .29, .45)); d = j(d, egg(Q, (0, .98, .42), (.19, .21, .19)), .1); d = j(d, chain(Q, [(0, .92, .58), (0, .78, .76), (0, 1.0, .9), (0, 1.3, .84)], [.085, .07, .055, .035], .03), .05)
    for g in (-1, 1): d = j(d, egg(Q, (g * .21, .98, .34), (.035, .17, .13)), .02); d = j(d, cone(Q, (g * .09, .84, .56), (g * .13, .8, .78), .03, .012), .015); d = j(d, cone(Q, (g * .15, .6, .25), (g * .15, .02, .27), .1, .085), .05); d = j(d, cone(Q, (g * .15, .6, -.33), (g * .15, .02, -.33), .11, .085), .05)
    return np.maximum(d, .01 - Q[..., 1])
def ganesh(Q):          # the seated figure in the middle of the front
    j = join; d = egg(Q, (0, .42, .02), (.24, .24, .2)); d = j(d, egg(Q, (0, .72, .02), (.2, .16, .15)), .06); d = j(d, egg(Q, (0, .98, .05), (.15, .16, .14)), .04); d = j(d, chain(Q, [(0, .95, .17), (.02, .78, .24), (.0, .6, .25), (-.09, .55, .25)], [.065, .05, .04, .03], .02), .03); d = np.minimum(d, cone(Q, (0, 1.1, .02), (0, 1.36, .0), .13, .03))
    for g in (-1, 1): d = j(d, egg(Q, (g * .2, .98, .0), (.11, .13, .03)), .02); d = j(d, chain(Q, [(g * .14, .24, .02), (g * .36, .16, .1), (g * .06, .1, .25)], [.11, .085, .055], .03), .04); d = j(d, chain(Q, [(g * .19, .78, 0), (g * .34, .62, .06), (g * .28, .82, .14)], [.055, .045, .03], .02), .03); d = j(d, chain(Q, [(g * .19, .72, .02), (g * .3, .48, .1), (g * .22, .34, .22)], [.055, .045, .035], .02), .03)
    return np.maximum(d, .02 - Q[..., 1])

def pillar(m, x, z, y, h, r, fig=()):       # square foot, eight-sided shaft with rings, carved bands, a wide head; fig: which sides carry a dancer
    with m.at(x, y, z):
        a = lambda y0, y1, w, s='cream', q=None: m.box(0, y0, 0, w, y1 - y0, w, s, q, q, bottom=False)
        a(0, .3, r * 3.0); a(.3, .42, r * 3.0, 'cream', r * 2.5); a(.42, 1.15, r * 2.4, 'carved'); a(1.15, 1.27, r * 2.75); k = h - .95; m.lathe(0, 0, [(r * 1.05, 1.27), (r * 1.2, 1.35), (r * 1.0, 1.45), (r * .98, k * .52), (r * 1.18, k * .54), (r * 1.18, k * .57), (r * .96, k * .59)], 'cream', 8, crease=30); a(k * .59, k * .75, r * 1.9, 'carved'); m.lathe(0, 0, [(r * .92, k * .75), (r * 1.15, k * .77), (r * .9, k * .8), (r * .88, k * .93), (r * 1.25, k * .96), (r * 1.6, k)], 'cream', 10, crease=30); a(k, k + .16, r * 3.4); a(k + .16, k + .55, r * 2.2, 'carved', r * 4.4); a(k + .55, h, r * 4.6)
        for i in fig:
            t = i * PI / 2
            with m.at(math.sin(t) * r * 1.35, k * .74, math.cos(t) * r * 1.35, t, 1.0): m.box(0, -.12, .02, .36, .12, .34, 'cream', bottom=True); m.add(*DANCER[:2], 'cream', *DANCER[2:])
def torana(m, w, y, h, lobes=7):         # a wavy arch between two pillars, with little wheels in it; the plane is z = 0
    o = affinity.scale(outline('cusped', w, w * .9, lobes), 1, h / (w * .9), origin=(0, 0)); sh = affinity.translate(o, 0, y); b = above(sh.buffer(.36).difference(sh), y + h * .28).intersection(rect2(-w / 2, 0, w / 2, 99)); m.slab(b, -.16, .16, 'cream', True)
    L = above(sh.buffer(.17), y + h * .3).exterior; n = max(5, int(w / .62)); g = []
    for i in range(n * 2):
        p = L.interpolate(i / (n * 2), normalized=True)
        if p.y > y + h * .36 and abs(p.x) < w / 2 - .2: g.append(Point(p.x, p.y).buffer(.17, 5).difference(Point(p.x, p.y).buffer(.1, 4)))
    for q in g: m.slab(q, .16, .21, 'cream'); m.slab(q, -.21, -.16, 'cream', True)
def frieze(m, L, y, h, z=0):           # a band of flower wheels
    m.box(0, y, z - .12, L, h, .24, 'cream'); n = max(2, round(L / (h * 1.25)))
    for i in range(n): c = Point(-L / 2 + L * (i + .5) / n, y + h / 2); m.slab(c.buffer(h * .36, 5).difference(c.buffer(h * .26, 5)), z, z + .05, 'cream'); m.slab(c.buffer(h * .13, 3), z, z + .06, 'cream')
    m.box(0, y + h, z - .1, L + .12, .1, .4, 'cream'); m.box(0, y - .08, z - .1, L + .08, .08, .34, 'cream')

def spire(m, R, y0, y1, n=20, f=None, skin='shik'):
    f = f or (lambda t: max(.02, 1 - t ** 1.75) ** .86 * .8 + .2); lev = []
    for i in range(n): a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; k0, k1 = f(i / n), f((i + 1) / n); d = (b - a); lev += [(a, k0), (a + d * .62, k0 * .55 + k1 * .45), (a + d * .66, k0 * .5 + k1 * .45), (b - .001, k1 * .95)]
    m.loft(ratha(R), lev, skin, 'old'); r = R * f(1); h = R * .28; m.lathe(0, 0, [(r * .8, y1 - .05), (r * .7, y1 + h * .3), (r * 1.25, y1 + h * .5), (r * 1.5, y1 + h * .95), (r * 1.25, y1 + h * 1.4), (r * .5, y1 + h * 1.6)], 'cream', 20 if R > 2 else 12, .1, 20 if R > 2 else 12); return f, y1 + h * 1.55

def kashi():
    global DANCER; m = Kit('kashi'); S = m.skin; S('cream', 'smooth', '#dccda6'); S('carved', 'carved', '#dccca4'); S('shik', 'carved', '#d8c9a6'); S('old', 'smooth', '#b5a78a'); S('roofs', 'smooth', '#c0b192'); S('marble', 'stone', '#bfc0bb'); S('floor', 'smooth', '#a99c88'); S('dgrey', 'smooth', '#6f7572'); S('black', 'smooth', '#2c2826'); S('saffron', 'smooth', '#e0701e'); S('red', 'smooth', '#a83a30'); S('stone', 'smooth', '#cdbd97'); S('brass', 'metal', '#b98a35')
    DANCER = sculpt(dancer, (-.34, -.02, -.14), (.32, 1.34, .24), .022, 420); H0 = 1.05
    # ---- three steps and the floor
    for k, g in enumerate((1.3, .85, .4, 0)): m.box(0, k * .27, 4.6, 15.8 + 2 * g, .27 if k < 3 else H0 - .81, 15.6 + 2 * g, 'marble' if k < 3 else 'cream', top='dgrey' if k < 3 else 'floor', bottom=False); m.box(0, k * .27, 6.6, 20.4 + 2 * g, .27 if k < 3 else H0 - .81, 8.4 + 2 * g, 'marble' if k < 3 else 'cream', top='dgrey' if k < 3 else 'floor', bottom=False)
    X, Zs = (-7.1, -2.45, 2.45, 7.1), (11.6, 8.6, 4.4, .2); h = 4.7
    for x in X:
        for z in Zs:
            fg = ([0] if z == Zs[0] else []) + ([1] if x == X[3] and z in Zs[1:3] else []) + ([3] if x == X[0] and z in Zs[1:3] else []); pillar(m, x, z, H0, h, .3, fg); m.solids.append([x - .45, z - .45, x + .45, z + .45, 6])
    for g in (-1, 1):
        for z in (9.6, 3.6): pillar(m, g * 9.5, z, H0, h - .5, .27, [0, 2 - g] if z > 5 else [2 - g, 2]); m.solids.append([g * 9.5 - .4, z - .4, g * 9.5 + .4, z + .4, 6])
    y = H0 + h - 2.05
    for z in Zs:
        for x, w in ((-4.775, 3.9), (0, 4.15), (4.775, 3.9)):
            with m.at(x, 0, z): torana(m, w, y, 1.75)
    for x in X:
        for z, w in ((10.1, 2.3), (6.5, 3.5), (2.3, 3.5)):
            with m.at(x, 0, z, PI / 2): torana(m, w, y + (.3 if w < 3 else 0), 1.75 if w > 3 else 1.4, 7 if w > 3 else 5)
    for g in (-1, 1):
        with m.at(g * 9.5, 0, 6.6, PI / 2): torana(m, 5.3, y - .5, 1.7, 9)
        for z in (9.6, 3.6):
            with m.at(g * 8.3, 0, z): torana(m, 1.8, y - .35, 1.3, 5)
        with m.at(g * 8.3, 0, 6.6): m.box(0, H0 + h - .5, 0, 3.6, .3, 7.4, 'cream'); m.eave([(a, b) for a, b in rect(3.9, 7.6)], H0 + h - .2, 1.0, .35, 'old', .1, 'cream'); [frieze(m, L, H0 + h - .05, .55, -.25) for i, L in m.sides(3.8, 7.6, (0, 2 - g, 2))]; m.box(0, H0 + h - .2, 0, 3.4, .5, 7.2, 'roofs')
    # ---- the roof
    Y = H0 + h; W, D, cz = 15.8, 13.2, 5.9
    with m.at(0, 0, cz):
        m.box(0, Y, 0, W, .34, D, 'cream'); m.eave(rect(W, D), Y + .52, 1.35, .42, 'old', .13, 'cream')
        with m.fine(): [m.brackets(L - .4, Y + .02, .34, .9, .7, 'cream', .16) for i, L in m.sides(W, D)]
        for i, L in m.sides(W, D): frieze(m, L, Y + .75, .72, -.15)
        m.box(0, Y + .5, 0, W - .5, 1.0, D - .5, 'cream', top='roofs'); w, d = 13.2, 11.0; yy = Y + 1.45
        for k in range(8):      # the stepped roof with its rows of small bells
            t = k / 8; a, b = w * (1 - t * .86), d * (1 - t * .86); m.box(0, yy, 0, a, .34, b, 'cream', a - .3, b - .3, bottom=False); m.box(0, yy + .34, 0, a - .25, .1, b - .25, 'old', bottom=False)
            for i, L in m.sides(a - .5, b - .5):
                n = max(2, int(L / .95))
                for q in range(n): m.lathe(-L / 2 + L * (q + .5) / n, 0, [(.24, yy + .4), (.25, yy + .52), (.15, yy + .66), (.02, yy + .8)], 'old', 6, crease=70)
            yy += .47
        m.box(0, yy, 0, 1.7, .3, 1.7, 'cream'); m.lathe(0, 0, [(.7, yy + .3), (.62, yy + .45), (1.0, yy + .6), (1.15, yy + .85), (1.0, yy + 1.1), (.4, yy + 1.2)], 'cream', 18, .12, 18); m.finial(0, 0, yy + 1.15, 1.7, 'gold')
        for a, b in rect(W - 1.4, D - 1.4):       # little lions sit at the corners: a simple crouching shape
            m.box(a, Y + 1.5, b, .8, .16, .5, 'cream'); m.lathe(a, b, [(.24, Y + 1.66), (.27, Y + 1.85), (.17, Y + 2.1), (.2, Y + 2.25), (.15, Y + 2.42), (.02, Y + 2.52)], 'cream', 8)
        with m.at(0, Y + .75, D / 2 + .1):          # the group over the entrance
            c = Polygon([(-4.1, 0), (4.1, 0), (4.0, .75), (3.2, 1.1), (2.5, 1.45), (1.9, 1.9), (1.45, 2.5), (-1.45, 2.5), (-1.9, 1.9), (-2.5, 1.45), (-3.2, 1.1), (-4.0, .75)]); m.slab(c, -.8, -.1, 'carved', True); m.slab(c.difference(c.buffer(-.14, **MI)), -.1, .1, 'cream'); m.box(0, -.12, .2, 8.4, .14, .8, 'cream')
            gn = sculpt(ganesh, (-.52, -.01, -.26), (.52, 1.42, .4), .026, 2600); el = sculpt(elephant, (-.34, -.01, -.62), (.34, 1.42, 1.02), .034, 1300)
            with m.at(0, .1, .12, 0, 1.55): m.add(*gn[:2], 'cream', *gn[2:])
            for g in (-1, 1):
                m.column(g * 1.15, .15, .0, 2.35, .14, 'cream', 8)
                for x, k in ((1.62, 1.2), (2.05, 1.05)):
                    with m.at(g * x, .02, .1, 0, k): m.add(*DANCER[:2], 'cream', *DANCER[2:])
                with m.at(g * 3.0, 0, .08, -g * PI / 2, .82): m.add(*el[:2], 'cream', *el[2:])
            m.box(0, 2.35, -.1, 3.0, .16, 1.1, 'cream'); m.box(0, 2.51, -.1, 2.7, .3, .9, 'cream', 1.6, .6); m.box(0, 2.81, -.1, 1.5, .3, .6, 'cream', .7, .4); m.finial(0, -.1, 3.1, .9, 'cream')
        m.box(0, Y - .02, 0, W - .8, .05, D - .8, 'old')
    m.lathe(0, 5.9, [(.02, H0 + h - 1.0), (.08, H0 + h - .95), (.22, H0 + h - .55), (.24, H0 + h - .4), (.05, H0 + h - .35), (.03, H0 + h)], 'brass', 10)      # the bell
    # ---- the shrine and its spire
    cz = -7.6; R = 4.7; P = ratha(R)
    with m.at(0, 0, cz):
        m.solid(-R, cz - R, R, cz + R, 14); m.ring(P, [(.7, 0), (.7, .35), (.5, .45), (.5, .75), (.75, .85), (.75, 1.05), (.25, 1.2), (.25, 1.5), (.42, 1.6), (.42, 1.75), (.0, 1.9)], 'cream', None); m.loft(P, [(1.8, 1), (6.3, 1)], 'carved'); [m.ring(P, [(0, q), (.16, q + .05), (.16, q + .2), (0, q + .26)], 'cream') for q in (2.6, 4.5)]
        for i, L in m.sides(2 * R, 2 * R):
            if i == 0: continue
            m.box(0, 2.3, .14, 2.1, 3.0, .5, 'cream'); m.slab(affinity.translate(outline('cusped', 1.2, 2.1), 0, 2.6), .39, .4, 'dark'); m.eave([(a, b + .2) for a, b in rect(2.3, .9)], 5.4, .4, .18, 'cream', .07, 'cream'); m.box(0, 5.4, .15, 1.8, .5, .6, 'cream', .7, .3)
            with m.at(0, 2.62, .42, 0, 1.2): m.add(*DANCER[:2], 'cream', *DANCER[2:])
            for x in (-3.9, 3.9):
                with m.at(x * .62, 3.0, -.42, 0, 1.15): m.add(*DANCER[:2], 'cream', *DANCER[2:])
        m.eave(P, 6.55, .75, .28, 'old', .1, 'cream'); m.ring(P, [(0, 6.4), (.2, 6.6), (.2, 6.95), (-.1, 7.05), (-.9, 7.1)], 'cream', 'old'); f, top = spire(m, R * .93, 7.0, 20.0, 22)
        for i, L in m.sides(2, 2):
            for t, s, k in ((.0, .52, .56), (.16, .4, .46), (.37, .3, .34)):       # smaller spires climb each face
                with m.at(0, 0, R * .93 * f(t) - R * s * .52 - 1): spire(m, R * s, 7.0 + 13 * t, 7.0 + 13 * t + 13 * k, 11)
            with m.at(R * .66 * f(.0), 0, R * .66 * f(.0) - 1): spire(m, R * .2, 7.0, 10.6, 8)
        m.finial(0, 0, top - .1, 2.4, 'gold', 14); m.rod((0, top, -.9), (0, top + 4.6, -.9), .05, 'brass'); c = LineString([(0, 0), (.7, .1), (1.4, -.05), (2.2, .12)])
        fl = Polygon([(0, 0), (.6, -.12), (1.3, -.05), (2.3, -.45), (1.3, -.78), (.6, -.95), (0, -1.1)]); m.flat(affinity.translate(fl, 0, top + 4.5), -.9, 'saffron'); m.flat(affinity.translate(fl, 0, top + 4.5), -.9, 'saffron', True)
    m.solid(-3.6, -3.4, 3.6, -1.4, 7); m.box(0, H0, -2.12, 7.2, 5.6, 3.0, 'carved'); m.box(0, H0 + 5.6, -1.9, 7.0, 1.0, 3.2, 'cream', 5.4, 3.0)        # the room between hall and shrine
    with m.at(0, 0, -.18): m.wall(7.2, h, 'cream', [Open(0, H0, 2.3, 3.2, 'flat', .4, 'door', .5, .22, 'carved', 'brass', bars=(2, 4), sill=False)], y=H0); [m.box(g * 2.6, H0 + .5, .12, 1.3, 2.7, .24, 'carved') for g in (-1, 1)]; m.box(0, H0 + 3.8, .2, 3.6, .3, .6, 'cream')
    # ---- Nandi's pavilion in front, on carved stone wheels
    with m.at(0, 0, 18.4):
        m.box(0, 0, 0, 2.9, .16, 2.9, 'cream'); m.box(0, .16, 0, 2.6, .45, 2.6, 'carved', 2.4, 2.4); m.box(0, .61, 0, 2.75, .14, 2.75, 'cream'); m.box(0, .75, 0, 2.4, .35, 2.4, 'carved', 2.55, 2.55); m.box(0, 1.1, 0, 2.75, .12, 2.75, 'cream', top='floor')
        for g in (-1, 1):
            with m.at(g * 1.42, .62, .55, PI / 2): m.slab(Point(0, 0).buffer(.55, 8), -.08, .08, 'cream', True); m.slab(Point(0, 0).buffer(.42, 8).difference(Point(0, 0).buffer(.3, 8)), -.12, .12, 'cream', True)
        for a, b in rect(2.0, 2.0): pillar(m, a, b, 1.22, 2.6, .13)
        for i, L in m.sides(2.0, 2.0):
            if i != 2:
                with m.at(0, 0, 0): m.box(0, 1.92, 0, 1.75, .12, .16, 'cream'); [m.baluster(x, 0, 1.24, .68, .07, 'cream') for x in np.linspace(-.7, .7, 6)]
        m.box(0, 3.75, 0, 2.6, .2, 2.6, 'cream'); m.eave(rect(2.5, 2.5), 4.0, .5, .2, 'old', .08, 'cream'); [m.box(0, 4.0 + k * .32, 0, 2.5 * (1 - k * .155), .24, 2.5 * (1 - k * .155), 'cream', 2.5 * (1 - k * .155) - .28, 2.5 * (1 - k * .155) - .28) for k in range(6)]; m.box(0, 4.0, 0, 1.4, 1.7, 1.4, 'cream', .4, .4); m.finial(0, 0, 5.85, .9, 'cream')
        nb = sculpt(bull, (-.44, 0, -.84), (.44, 1.08, .76), .03, 1500)
        with m.at(0, 1.22, .05, 0, .92): m.add(*nb[:2], 'black', *nb[2:])
        m.solid(-1.4, 17.0, 1.4, 19.8, 5)
    for g in (-1, 1):           # two black elephants with red cloths beside the steps
        with m.at(g * 8.6, 0, 14.6): m.box(0, 0, 0, 1.3, .55, 2.0, 'marble'); m.box(0, .55, 0, 1.45, .1, 2.15, 'cream')
        with m.at(g * 8.6, .65, 14.5, 0, 1.15): m.add(*el[:2], 'black', *el[2:]); m.lathe(0, -.05, [(.3, .72), (.315, .9), (.25, 1.05), (.12, 1.1)], 'red', 12, squash=1.05)
        m.solid(g * 8.6 - .7, 13.5, g * 8.6 + .7, 15.6, 2.4)
    return m
from shapely.geometry import LineString
