"""The Red Church of Fatehgunj: red plaster, cream edges, brown lancet windows with white leading and a tall square tower."""
from kit import *

def lancet(m, x, y, w, h, wall_holes, door=False, hood=True): wall_holes.append(Open(x, y, w, h, 'pointed', .32, 'door' if door else 'window', .0, .0, 'red', 'wood', bars=(2, 4) if w > .8 else (1, 3), sill=False)); return (x, y, w, h, door, hood)
def dress(m, L):          # white leading in the panes and a cream line over each arch
    for x, y, w, h, door, hood in L:
        c = affinity.translate(outline('pointed', w, h), x, y); R = .66 * w; s = y + h - math.sqrt(R * R - (R - w / 2) ** 2); g = []; e = max(.34, w / 3)
        for k in range(-14, 24): g += [LineString([(x - w / 2 + k * e, y), (x - w / 2 + k * e + h, y + h)]).buffer(.022), LineString([(x + w / 2 - k * e, y), (x + w / 2 - k * e - h, y + h)]).buffer(.022)]
        p = c.buffer(-.09); p = above(p, s - .1) if door else p; m.flat(unary_union(g).intersection(p), -.31, 'white')
        if door: m.box(x, s - .16, -.24, w, .14, .16, 'wood')
        if hood: q = above(c.buffer(.42, **MI).difference(c.buffer(.27, **MI)), s - .12); m.slab(q, 0, .1, 'cream'); [m.box(x + g * (w / 2 + .42), s - .24, .06, .36, .14, .14, 'cream') for g in (-1, 1)]
def pinnacle(m, x, z, y, r, h): m.lathe(x, z, [(r * .9, y), (r * 1.35, y + h * .08), (r * 1.35, y + h * .13), (r, y + h * .17), (r, y + h * .5), (r * 1.3, y + h * .56), (r * 1.3, y + h * .62), (r * .8, y + h * .68), (r * .55, y + h * .8), (r * .75, y + h * .84), (.02, y + h)], 'cream', 12, crease=30)
def gable(w, y0, y1, y2): return Polygon([(-w / 2, y0), (w / 2, y0), (w / 2, y1), (0, y2), (-w / 2, y1)])

def church():
    m = Kit('church'); S = m.skin; S('red', 'smooth', '#c4423a'); S('cream', 'smooth', '#ecdfa8'); S('wood', 'smooth', '#5d3b24'); S('white', 'smooth', '#f0ede2'); S('roof', 'smooth', '#a8483f'); S('grey', 'stone', '#8f8a82'); S('glass', 'glass', '#30363c'); S('pink', 'smooth', '#e08a96')
    LW = 5.4; H = 17.6          # ---- the tower
    with m.at(-10.4, 0, 4.4):
        m.plinth(rect(LW, LW), 0, .5, .12, 'red')
        for i, L in m.sides(LW, LW):
            hs = []; d = [lancet(m, 0, 1.1, 1.5, 3.0, hs), lancet(m, 0, 6.4, 1.25, 2.6, hs), lancet(m, 0, 11.3, 1.05, 2.2, hs)]
            bell = [Open(x, 14.65, .86, 2.1, 'pointed', .4, 'jali', .0, .0, 'wood', sill=False) for x in (-1.12, 0, 1.12)]; m.wall(L, H, 'red', hs + bell); dress(m, d)
            for x in (-1.12, 0, 1.12): c = affinity.translate(outline('pointed', .86, 2.1), x, 14.65); m.slab(above(c.buffer(.26, **MI).difference(c.buffer(.12, **MI)), 16.1), 0, .1, 'cream')
            for x in (-.56, .56): m.column(x, .02, 14.6, 1.6, .1, 'cream', 8)
            m.slab(unary_union([rect2(-.05, 15.2, .05, 16.0), rect2(-.24, 15.65, .24, 15.75)]), -.25, -.2, 'pink')
            for y, t in ((5.15, .16), (10.5, .2), (14.1, .22), (17.0, .2)): m.box(0, y, .08, L + .2, t, .22, 'cream')
            m.slab(rect2(-L / 2, 17.6, L / 2, 18.8).difference(unary_union([affinity.translate(outline('round', .24, .58), x, 17.95) for x in np.linspace(-1.9, 1.9, 9)])), -.24, 0, 'red', True); m.box(0, 18.8, -.12, L, .16, .4, 'cream'); m.box(0, 17.55, .05, L, .12, .2, 'cream')
        m.box(0, 17.5, 0, LW, .1, LW, 'grey')
        for a, b in rect(LW, LW): m.lathe(a, b, [(.02, 16.4), (.2, 16.6), (.42, 17.1), (.42, 17.3)], 'cream', 12); pinnacle(m, a, b, 17.3, .36, 4.1)
        m.lathe(-LW / 2, LW / 2, [(.52, 0), (.52, .5), (.42, .6), (.36, 8.7), (.5, 8.85), (.5, 9.05), (.36, 9.2), (.05, 9.6)], 'cream', 14); m.box(LW / 2 - .1, 0, LW / 2 - .02, .9, 8.0, .7, 'cream', .7, .5); m.box(LW / 2 - .1, 8.0, LW / 2 - .1, .7, .35, .5, 'cream', .2, .1)
        m.box(-LW / 2 + .1, 0, -LW / 2 + .02, .9, 8.0, .7, 'cream', .7, .5)
    m.solid(-13.1, 1.7, -7.7, 7.1, 19)
    # ---- the porch on the left: open arches
    with m.at(-15.4, 0, 3.8):
        w, d, h = 4.7, 5.4, 5.0; q = Open(0, 0, 3.6, 3.95, 'round', .5, 'open', 0, 0, 'red', sill=False)
        for i, L in m.sides(w, d, (0, 2, 3)):
            m.wall(L, h, 'red', [q]); c = outline('round', 3.6, 3.95); m.slab(above(c.buffer(.38).difference(c.buffer(.16)), 2.15), 0, .1, 'cream'); m.box(0, h - .75, .06, L, .14, .16, 'cream'); m.box(0, h, -.1, L + .1, .16, .5, 'cream')
            m.flat(rect2(-L / 2, 0, L / 2, h).difference(c), -.5, 'red', True)
        m.box(0, h - .3, 0, w - .2, .25, d - .2, 'red'); m.box(0, 0, 0, w, .3, d, 'grey'); m.box(0, 0, d / 2 + .3, 3.4, .15, .6, 'grey')
        for a, b in rect(w - .5, d - .5): m.box(a, 0, b, .5, h - .2, .5, 'red')
        m.solid(-15.4 - 2.35, 6.0, -15.4 - 1.75, 6.5, 5)
    # ---- the nave: aisle in front, clerestory and roof behind
    x0, x1 = -7.7, 5.0; zf = 6.2; zc = 2.9; zb = -5.4; zr = (zc + zb) / 2; cx = (x0 + x1) / 2; m.solid(x0, zb - 3.2, 14.2, zf, 9.5)
    for z, t in ((zf, 0), (zb - 3.2, PI)):
        with m.at((x0 + 1.6) / 2, 0, z, t):
            L = 1.6 - x0; xs = np.linspace(-L / 2 + 1.35, L / 2 - 1.35, 4); hs = []; d = [lancet(m, x, .15 if j % 2 == 0 else 1.0, 1.3, 3.6 if j % 2 == 0 else 2.75, hs, door=j % 2 == 0) for j, x in enumerate(xs)]; m.wall(L, 5.9, 'red', hs); dress(m, d)
            m.box(0, 4.85, .08, L, .16, .22, 'cream'); m.box(0, 5.9, -.1, L, .2, .46, 'cream'); m.box(0, .0, .06, L, .5, .12, 'red')
            for x in (-L / 2 + .1, 0, L / 2 - .1): m.box(x, 0, .1, .42, 6.1, .3, 'cream')
            with m.fine():
                for x in xs[::2]: [m.box(x + g * 1.05, 0, .34, .26, .32, .5, 'red') for g in (-1, 1)]
    m.box(cx + .1, 5.3, (zf + zc) / 2 - .2, x1 - x0 - .2, .3, zf - zc - .4, 'grey'); m.box(cx + .1, 5.3, zb - 1.4, x1 - x0 - .2, .3, 2.8, 'grey')
    for z, t in ((zc, 0), (zb, PI)):
        with m.at(cx, 0, z, t):
            L = x1 - x0; hs = []; d = [lancet(m, x + g * .5, 6.5, .62, 1.95, hs) for x in (-4.2, 0, 4.2) for g in (-1, 1)]; m.wall(L, 4.4, 'red', hs, y=5.2); dress(m, d); m.box(0, 8.75, .06, L, .14, .18, 'cream'); m.box(0, 9.5, .12, L, .2, .36, 'cream')
            m.add([(-L / 2, 9.62, .5), (L / 2, 9.62, .5), (L / 2, 12.2, -(zc - zr)), (-L / 2, 12.2, -(zc - zr))], [(0, 1, 2), (0, 2, 3)], 'roof')
            with m.fine():
                for k in range(26): x = -L / 2 + L * (k + .5) / 26; m.rod((x, 9.66, .48), (x, 12.24, -(zc - zr)), .04, 'roof', 4)
    with m.at(x0, 0, zr, -PI / 2): w = zc - zb; e = gable(w, 0, 9.9, 12.25); m.tiled(e, 0, 'red'); m.slab(above(e.difference(affinity.translate(e, 0, -.26)), 9.4), -.12, .1, 'cream', True); m.box(0, 5.3, .05, w, .15, .16, 'cream')
    with m.at(x0, 0, zb - 1.6, -PI / 2): m.wall(3.2, 5.9, 'red')
    # ---- the front with the rose window
    X = 9.6; w = 9.8; Z = 7.6
    for z, t in ((Z, 0), (-9.4, PI)):
        with m.at(X, 0, z, t):
            hs = []; d = [lancet(m, x, 1.0, 1.25, 2.8, hs) for x in (-2.95, 2.95)] + [lancet(m, x, 7.0, .68, 2.1, hs) for x in (-3.05, 3.05)] + [lancet(m, 0, .15, 2.0, 4.75, hs, door=True, hood=False)]; rose = Point(0, 10.6).buffer(1.2, 10); cut = unary_union([affinity.translate(outline(o.kind, o.w, o.h), o.x, o.y) for o in hs] + [rose]); face = gable(w, 0, 10.8, 15.2); m.tiled(face.difference(cut), 0, 'red')
            for o in hs: m.opening(o, affinity.translate(outline(o.kind, o.w, o.h), o.x, o.y))
            dress(m, d); c = affinity.translate(outline('pointed', 2.0, 4.75), 0, .15); m.slab(above(c.buffer(.62, **MI).difference(c), .15), 0, .16, 'cream'); m.slab(above(c.buffer(.42, **MI).difference(c.buffer(.2, **MI)), .15), .16, .22, 'cream')
            m.skirt(rose, -.35, 0, 'cream', inward=True); m.flat(rose, -.33, 'glass'); m.slab(rose.buffer(.42).difference(rose), 0, .14, 'cream'); m.slab(rose.buffer(.3).difference(rose.buffer(.14)), .14, .2, 'cream'); sp = unary_union([affinity.rotate(rect2(-.05, 10.6, .05, 11.85), a, origin=(0, 10.6)) for a in range(0, 360, 30)] + [Point(0, 10.6).buffer(.3)] + [affinity.rotate(Point(0, 11.45).buffer(.27, 5).difference(Point(0, 11.45).buffer(.2, 5)), a, origin=(0, 10.6)) for a in range(15, 375, 30)]); m.slab(sp.intersection(rose), -.33, -.22, 'white')
            for off, th, out in ((0, .24, .36), (.62, .12, .14)): e = gable(w, -9, 10.8, 15.2).buffer(-off, **MI); r = e.difference(affinity.translate(e, 0, -th * 1.15)); r = above(r, 10.4 - off); m.slab(r, 0, out, 'cream')
            for g in (-1, 1): m.box(g * (w / 2 - .12), 0, .05, .86, 11.6, .76, 'cream', .7, .56); pinnacle(m, g * (w / 2 - .12), .05, 11.6, .36, 2.5)
            m.box(0, 0, .5, 2.8, .15, 1.0, 'grey')
        for g in (-1, 1):       # side aisles with a sloping top
            with m.at(X + g * (w / 2 + 1.75), 0, z - (1.0 if t == 0 else -1.0), t):
                s = g if t == 0 else -g; aw = 3.5; hs = []; d = [lancet(m, 0, .15, 1.25, 3.5, hs, door=True)]; f = Polygon([(-1.75, 0), (1.75, 0), (1.75, 6.1 if s > 0 else 7.4), (-1.75, 7.4 if s > 0 else 6.1)]); m.flat(f.difference(affinity.translate(outline('pointed', 1.25, 3.5), 0, .15)), 0, 'red'); m.opening(hs[0], affinity.translate(outline('pointed', 1.25, 3.5), 0, .15)); dress(m, d)
                e = f.difference(affinity.translate(f, 0, -.22)).difference(rect2(-9, -9, 9, 1)); m.slab(e, -.4, .22, 'cream', True); m.slab(affinity.translate(e, 0, -.75), 0, .1, 'cream'); m.box(s * 1.65, 0, .0, .66, 6.6, .66, 'cream', .56, .5); pinnacle(m, s * 1.65, 0, 6.6, .28, 1.9)
    zz = (Z - 9.4) / 2; D = Z + 9.4
    for g in (-1, 1):
        with m.at(X + g * w / 2, 0, zz, g * PI / 2):          # upper side walls and the roof
            hs = []; d = [lancet(m, x + e * .5, 7.9, .62, 1.9, hs) for x in (-6, -2.0, 2.0, 6) for e in (-1, 1)]; m.wall(D, 10.8, 'red', hs); dress(m, d); m.box(0, 10.6, .1, D, .2, .32, 'cream'); m.add([(-D / 2, 10.75, .35), (D / 2, 10.75, .35), (D / 2, 15.0, -w / 2), (-D / 2, 15.0, -w / 2)], [(0, 1, 2), (0, 2, 3)], 'roof')
            with m.fine():
                for k in range(34): x = -D / 2 + D * (k + .5) / 34; m.rod((x, 10.79, .33), (x, 15.04, -w / 2), .04, 'roof', 4)
        with m.at(X + g * (w / 2 + 3.4), 0, zz, g * PI / 2):
            q = D - 2.0; hs = []; d = [lancet(m, x, 1.0, 1.25, 2.75, hs) for x in np.linspace(-q / 2 + 1.8, q / 2 - 1.8, 4)]; m.wall(q, 6.1, 'red', hs); dress(m, d); m.box(0, 5.2, .06, q, .14, .18, 'cream'); m.box(0, 6.1, -.1, q, .2, .4, 'cream'); m.add([(-q / 2, 6.15, 0), (q / 2, 6.15, 0), (q / 2, 7.3, -3.4), (-q / 2, 7.3, -3.4)], [(0, 1, 2), (0, 2, 3)], 'roof'); [m.box(x, 0, .1, .4, 5.9, .3, 'cream') for x in np.linspace(-q / 2, q / 2, 5)]
    m.solid(X - w / 2 - 3.4, -8.4, X + w / 2 + 3.4, 6.6, 9); m.solid(X - w / 2, -9.4, X + w / 2, Z, 12)
    m.box(X, 14.9, Z - .2, .14, 1.9, .14, 'cream'); m.box(X, 16.0, Z - .2, .9, .14, .14, 'cream'); return m
from shapely.geometry import LineString
