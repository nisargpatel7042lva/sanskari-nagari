"""Vadodara Junction: the long white station front with two square towers and the big blue arch between them."""
from kit import *
from museum import words
import functools, glob, io

@functools.lru_cache(None)
def baloo():          # the free Baloo Bhai 2 typeface that the game already uses, for Gujarati letters
    from fontTools.ttLib import TTFont; f = TTFont(glob.glob('node_modules/@fontsource/baloo-bhai-2/files/*gujarati-700-normal.woff2')[0]); return f, f.getGlyphSet(), f.getBestCmap()
def gujarati(m, text, w, y, z, skin, d=.08):          # raised letters for words that need no joined letters
    from fontTools.pens.recordingPen import DecomposingRecordingPen; f, gs, cm = baloo(); x = 0; g = Polygon()
    for ch in text:
        pen = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(pen); cur = []; last = None
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]; last = a[0]
            elif op == 'lineTo': cur.append(a[0]); last = a[0]
            elif op == 'qCurveTo':
                pts = list(a); P = [last]
                for i in range(len(pts) - 1): c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); s = P[-1]; P += [tuple((1 - t) ** 2 * s[k] + 2 * t * (1 - t) * c[k] + t * t * e[k] for k in (0, 1)) for t in (.33, .66, 1)]
                cur += P[1:]; last = P[-1]
            elif op == 'curveTo': s, (b, c, e) = last, a; cur += [tuple((1 - t) ** 3 * s[k] + 3 * t * (1 - t) ** 2 * b[k] + 3 * t * t * (1 - t) * c[k] + t ** 3 * e[k] for k in (0, 1)) for t in (.25, .5, .75, 1)]; last = e
            elif op in ('closePath', 'endPath') and len(cur) > 2: q = affinity.translate(Polygon(cur).buffer(0), x, 0); g = g.union(q) if Polygon(cur).exterior.is_ccw == False or not g.intersects(q) else g.difference(q) if g.contains(q.buffer(-2)) else g.union(q)
        x += gs[cm[ord(ch)]].width
    a, b, c, e = g.bounds; k = w / (c - a); m.slab(affinity.translate(affinity.scale(affinity.translate(g, -(a + c) / 2, -b), k, k, origin=(0, 0)).simplify(.004), 0, y), z, z + d, skin)

def junction():
    m = Kit('junction'); S = m.skin; S('white', 'smooth', '#ecebe6'); S('blue', 'smooth', '#3f86c2'); S('deep', 'smooth', '#1f5fa0'); S('red', 'smooth', '#b5271f'); S('cream', 'smooth', '#dcd8cc'); S('wood', 'smooth', '#dfe4e6'); S('trim', 'smooth', '#dfe3e4'); S('dark2', 'smooth', '#33363a'); S('floor', 'stone', '#9a9892'); S('leaf', 'smooth', '#4d7a35'); S('glass', 'glass', '#2b3944'); S('granite', 'stone', '#6a5148')
    win = lambda x, y, w, h, b=(3, 3), k='flat': Open(x, y, w, h, k, .3, 'window', .1, .05, 'trim', 'wood', bars=b, sill=False)
    D = 11.0; zf = D / 2; H = 16.2; A = 15.2          # A: half the gap between the towers
    # ---- the middle: three rows of windows behind tall blue fins, under the arch
    with m.at(0, 0, zf):
        xs = np.linspace(-11.8, 11.8, 7); hs = [win(x, 6.9, 2.7, 1.9, (4, 2)) for x in xs] + [win(x, 9.7, 2.7, 1.9, (4, 2)) for x in xs] + [win(x, 12.6, 2.7, 1.5, (4, 2)) for x in xs[1:-1]]; doors = [Open(x, .5, 3.5, 3.5, 'flat', 2.2, 'dark', .12, .05, 'deep', sill=False) for x in np.linspace(-11.2, 11.2, 6)]; m.wall(2 * A, H, 'white', hs + doors)
        out = [(math.cos(a) * 15.0, 5.4 + math.sin(a) * 13.0) for a in np.linspace(0, PI, 37)]; inn = [(math.cos(a) * 13.6, 5.4 + math.sin(a) * 11.7) for a in np.linspace(PI, 0, 37)]; ring = Polygon(out + inn).buffer(0); m.slab(ring, .05, 1.5, 'blue', True)
        for x in (-9.3, -5.7, 5.7, 9.3): top = 5.4 + 11.9 * math.sqrt(1 - (x / 13.6) ** 2); m.slab(rect2(x - .32, 5.3, x + .32, top), .05, 1.25, 'blue', True)
        for y in (9.05, 11.95): m.box(0, y, .22, 26, .28, .34, 'white')
        m.slab(rect2(-2.1, 14.0, 2.1, 17.9), 0, .9, 'white', True); m.clock(16.0, 1.25, 'cream', 'deep', 'dark2', .9); m.box(0, 12.15, 1.0, 9.6, 1.55, .3, 'white'); words(m, 'VADODARA', 8.8, 12.4, 1.16, 'red', .12)
    for g in (-1, 1): m.box(g * 4.5, 16.2, 0, .1, 3.6, .1, 'dark2')
    m.box(0, H, 0, 2 * A, .5, D, 'white'); m.box(0, 16.2, -1.0, 10, 3.0, 5, 'cream')
    # ---- the towers
    for g in (-1, 1):
        with m.at(g * (A + 4.6), 0, .9):
            p = [(-4.6, zf - .2), (-3.4, zf + 1.0), (3.4, zf + 1.0), (4.6, zf - .2), (4.6, -zf), (-4.6, -zf)]
            for i, L in m.edges(p):
                if i == 1:
                    m.wall(L, 18.4, 'white', [Open(0, 7.2, 2.1, 8.6, 'flat', .35, 'window', .12, .05, 'trim', 'dark2', bars=(4, 11), sill=False), Open(0, .5, 2.2, 3.0, 'flat', .35, 'window', .12, .05, 'trim', 'dark2', bars=(2, 2), sill=False)]); gujarati(m, 'વડોદરા', 5.4, 18.95, .02, 'red', .14)
                elif L > .1: m.wall(L, 18.4, 'white')
            m.ring(p, [(0, 18.4), (.16, 18.42), (.16, 18.8), (-.2, 18.82)], 'deep', 'cream'); m.box(0, 18.8, zf + .75, 6.2, 1.75, .3, 'white'); m.ring(p, [(.06, 0), (.06, 1.1), (0, 1.14)], 'granite')
        m.solid(g * (A + 4.6) - 4.6, -zf, g * (A + 4.6) + 4.6, zf + 1.9, 18)
    # ---- the canopy over the drive
    m.box(0, 4.75, zf + 4.6, 37.4, .55, 10.4, 'white'); m.box(0, 4.55, zf + 9.85, 37.9, .95, .2, 'dark2'); [m.box(g * 18.85, 4.55, zf + 4.6, .2, .95, 10.5, 'dark2') for g in (-1, 1)]
    for x in np.linspace(-17.4, 17.4, 7): m.box(x, 0, zf + 8.6, .55, 4.8, .55, 'white'); m.box(x, 0, zf + 8.6, .7, 1.1, .7, 'deep'); m.solid(x - .35, zf + 8.2, x + .35, zf + 9.0, 4.7)
    m.box(0, 4.15, zf + 9.5, 12, .9, .18, 'deep'); words(m, 'VADODARA JUNCTION', 10.8, 4.32, zf + 9.6, 'white', .05); m.box(0, 0, zf + 4.3, 38, .22, 10, 'floor'); m.box(0, .22, zf + 2.0, 37, .2, 4, 'floor')
    # ---- the two long wings
    WL = 50.0; n = 12
    for g in (-1, 1):
        cx = g * (A + 9.2 + WL / 2); q = WL / n
        with m.at(cx, 0, zf): m.wall(WL, 9.3, 'white', [Open(-WL / 2 + q * (i + .5), .9, 2.9, 2.9, 'segment', .5, 'window', .14, .06, 'trim', 'dark2', bars=(4, 3), sill=True) if i % 4 != 1 else Open(-WL / 2 + q * (i + .5), .1, 2.7, 3.7, 'segment', 1.6, 'dark', .14, .06, 'deep', sill=False) for i in range(n)] + [Open(-WL / 2 + q * (i + .5), 5.5, 2.9, 2.3, 'round', .6, 'window', .14, .06, 'trim', 'dark2', bars=(4, 3), sill=True) for i in range(n)]); m.box(0, 4.55, .35, WL, .22, .9, 'white'); m.box(0, 8.55, .1, WL, .4, .22, 'deep')
        with m.at(cx, 0, 0):
            for i, L in m.sides(WL, D, (2, 2 - g)): m.wall(L, 9.3, 'white', [win(x, y, 1.9, 1.7, (3, 2)) for x in np.linspace(-L / 2 + 2.2, L / 2 - 2.2, max(2, round(L / 4.6))) for y in (1.4, 5.8)])
            m.ring(rect(WL, D), [(0, 9.3), (.2, 9.32), (.2, 9.7), (-.2, 9.72), (-.2, 9.35), (-3, 9.3)], 'white', 'cream')
        for k in range(3): m.lathe(cx - 16 + 16 * k, -2, [(1.0, 9.3), (1.0, 11.0), (.85, 11.2), (.25, 11.3)], 'dark2', 12)
        m.solid(cx - WL / 2, -zf, cx + WL / 2, zf, 9.3)
    with m.at(0, 0, -zf, PI): m.wall(2 * A + 18, H, 'white', [win(x, y, 2.4, 1.9, (4, 2)) for x in np.linspace(-21, 21, 10) for y in (1.4, 5.6, 9.8, 13.1)])
    # ---- the paved yard in front, with riksha bays
    S('yard', 'stone', '#8f8b84'); S('line', 'smooth', '#e9e4d4'); m.box(0, 0, zf + 15.6, 92, .05, 12.6, 'yard'); m.box(0, 0, zf + 21.95, 92, .13, .2, 'white')
    for x in np.arange(-44, 44.1, 2.75):
        if abs(x) > 9: m.box(x, .05, zf + 18.6, .12, .012, 5.6, 'line')
    for x in (-8, 8): m.box(x, .05, zf + 19.5, 1.5, .6, 3.0, 'white'); [m.ball((x + dx, .95, zf + 19.5 + dz), .55, 'leaf') for dx, dz in ((0, -.9), (.1, 0), (-.1, .9))]; m.solid(x - .75, zf + 18, x + .75, zf + 21, .9)
    with m.at(-24, 0, zf + 20.5): m.box(-1.5, 0, 0, .1, 3.1, .1, 'dark2'); m.box(1.5, 0, 0, .1, 3.1, .1, 'dark2'); m.box(0, 2.3, 0, 3.6, .9, .12, 'deep'); words(m, 'PREPAID RIKSHA', 3.1, 2.6, .07, 'white', .03)
    m.solid(-A, -zf, A, zf, 16); return m
