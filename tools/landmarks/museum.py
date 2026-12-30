"""Baroda Museum, Sayaji Baug: red brick, timber framing, cream tile bands, clay tile roofs."""
from kit import *

def words(m, text, w, y, z, skin, d=.08):          # raised letters, from the free DejaVu font
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    t = TextPath((0, 0), text, size=1, prop=FontProperties(family='DejaVu Sans', weight='bold')); g = Polygon()
    for q in t.to_polygons(): g = g.symmetric_difference(Polygon(q).buffer(0))
    a, b, c, e = g.bounds; k = w / (c - a); m.slab(affinity.translate(affinity.scale(affinity.translate(g, -(a + c) / 2, -b), k, k, origin=(0, 0)).simplify(.004), 0, y), z, z + d, skin)

def timber(m, w, y, h, n, rails=(), skin='wood', t=.2, proud=.07):     # posts and rails on the wall
    for i in range(n + 1): m.box(max(-w / 2 + t / 2, min(w / 2 - t / 2, -w / 2 + w * i / n)), y, proud / 2, t, h, proud, skin)
    for r in rails: m.box(0, y + r - t / 2, proud / 2 + .01, w, t, proud, skin)

def strut(m, x, y, h, out, skin='wood', t=.12):
    with m.at(x + t / 2, y, 0, -PI / 2): m.slab(Polygon([(0, 0), (out, h), (out, h + .14), (0, .22)]), 0, t, skin, True); m.slab(rect2(0, h, out, h + .14), 0, t, skin, True)

def dormer(m, w, y, h, d, over=.65):       # a tall window with its own small roof; the wall plane is its front
    with m.at(0, y, 0): m.wall(w, h, 'red', [Open(0, .35, w - .7, h - .75, 'flat', .14, 'window', .14, .06, 'wood', 'wood', bars=(3, 5))])
    for g in (-1, 1):
        with m.at(g * w / 2, y, -d / 2, g * PI / 2): m.wall(d, h, 'red'); m.box(g * -d / 2 + g * .1, 0, .03, .2, h, .07, 'wood')
        with m.fine(): strut(m, g * (w / 2 - .12), y + h - 1.0, .85, over)
    with m.at(0, 0, -d / 2): m.hip(w, d, y + h, 1.25, over=over, thick=.12)

def tower(m):
    A = 9.5; m.plinth(rect(A, A), 0, 1.1, .22, 'grey')
    for i, w in m.sides(A, A): m.wall(w, 6.0, 'brick', [Open(0, 1.7, 1.0, 3.2, 'flat', .22, 'jali', .2, .07, 'cream')]); m.brackets(w, 5.35, .5, .34, .55, 'cream')
    m.band(rect(A, A), 5.95, .4, .42, 'cream')
    for i, w in m.sides(A, A):        # cream and green glazed tiles between timbers
        hs = [Open(g * 2.35, 1.0, 1.15, 1.7, 'flat', .2, 'shutter', .12, .09, 'wood', 'shutter', bars=(2, 1)) for g in (-1, 1)]
        with m.at(0, 6.35, 0): m.wall(w, 4.75, 'brick', hs, bands=[(0, 3.0, 'tilew'), (.95, 1.1, 'green'), (2.55, 2.7, 'green'), (3.55, 4.05, 'tilew'), (3.4, 3.55, 'green')]); timber(m, w, 0, 4.75, 4, (.1, 3.12, 4.65))
    m.band(rect(A, A), 11.0, .22, .16, 'wood')
    for i, w in m.sides(A, A):
        hs = [Open(g * .72, 1.35, 1.0, 1.9, 'cusped', .2, 'window', .1, .06, 'wood', 'wood', bars=(2, 2), sill=False) for g in (-1, 1)]
        with m.at(0, 11.2, 0): m.wall(w, 4.6, 'brick', hs, bands=[(.35, .85, 'tilew')]); timber(m, w, 0, 4.6, 4, (.1, 1.15, 3.6, 4.5)); m.box(0, 1.15, .05, 3.0, .2, .16, 'wood')
        m.brackets(w, 15.0, .75, .95, .8, 'wood', .12)
    m.hip(A, A, 15.8, 3.7, over=1.15); m.finial(0, 0, 19.35, 1.5, 'cream')

def museum():
    m = Kit('museum'); S = m.skin; S('brick', 'brick', '#cdb0a8'); S('glass', 'glass', '#3f4d54'); S('cream', 'smooth', '#cdbda6'); S('grey', 'stone', '#9b9088'); S('wood', 'smooth', '#a98873'); S('red', 'smooth', '#8c3d33'); S('tiles', 'tiles', '#ece0da'); S('sheet', 'smooth', '#7d4238'); S('tilew', 'stone', '#dcd8c4'); S('green', 'smooth', '#7f8c79'); S('shutter', 'smooth', '#a0685a'); S('white', 'smooth', '#ece9e0'); S('carved', 'carved', '#d8cdb6')
    W, D = 74, 24; m.solid(-37, -12, 37, 12, 15); m.solid(-8.5, 7, 8.5, 15, 10); m.plinth(rect(W, D), 0, .9, .2, 'grey')
    def storey(w, n, skip=()):          # one long wall: arches below, small shutters above
        q = w / n; xs = [-w / 2 + q * (i + .5) for i in range(n)]; xs = [x for x in xs if not any(a < x < b for a, b in skip)]
        m.wall(w, 6.0, 'brick', [Open(x, 1.45, min(2.7, q - 1.3), 3.3, 'segment', .4, 'window', .24, .08, 'cream', 'wood', bars=(4, 3)) for x in xs], bands=[(3.55, 3.85, 'cream')])
        for i in range(n + 1):
            x = -w / 2 + q * i
            if any(a < x < b for a, b in skip): continue
            m.box(x, 0, .1, .62, 5.2, .2, 'brick'); m.box(x, 3.5, .12, .74, .32, .26, 'cream'); m.box(x, 5.0, .12, .8, .3, .3, 'cream')
        m.brackets(w, 5.35, .5, .34, .6, 'cream')
        with m.at(0, 6.35, 0): m.wall(w, 4.4, 'brick', [Open(x, 1.5, 1.7, 1.45, 'flat', .18, 'shutter', .13, .08, 'wood', 'shutter', bars=(4, 1)) for x in xs]); timber(m, w, 0, 4.4, 2 * n, (.1, 1.2, 3.3))
        with m.fine():
            for x in xs: strut(m, x - q / 2 + .1, 9.4, 1.0, 1.1)
    for i, w in m.sides(W, D): storey(w - 7.4 if i % 2 == 0 else 8.8, 14 if i % 2 == 0 else 2, [(-8.6, 8.6)] if i == 0 else [])
    m.band(rect(W, D), 5.95, .4, .42, 'cream'); m.ring(rect(W, D), [(0, 10.6), (1.45, 10.45), (1.5, 10.62), (0, 11.6)], 'sheet')
    with m.fine():       # seams of the sheet-metal roof
        for i, w in m.sides(W + .1, D + .1, (0, 2)):
            for k in range(int(w / 1.3)): x = -w / 2 + .6 + k * 1.3; m.rod((x, 10.63, 1.44), (x, 11.6, -.02), .035, 'sheet', 4)
    m.hip(W, D, 11.5, 6.6, over=-.1, flat=9.5)
    for g in (0, 1):
        for k in range(14):
            x = -32.25 + 64.5 * (k + .5) / 14
            if g == 0 and abs(x) < 9: continue
            with m.at(x if g == 0 else -x, 0, 0, g * PI):
                with m.at(0, 0, D / 2 - .5): dormer(m, 2.7, 11.5, 3.5, 5.2)
    for g in (-1, 1):
        with m.at(0, 0, 0, g * PI / 2):
            with m.at(0, 0, W / 2 - .5): dormer(m, 2.9, 11.5, 3.5, 5.2)
    for X in (-38, 38):
        for Z in (-9, 9):
            with m.at(X, 0, Z): tower(m)
            m.solid(X - 4.75, Z - 4.75, X + 4.75, Z + 4.75, 16)
    # the entrance
    with m.at(0, 0, 11):
        w, d = 17, 8.4; m.plinth(rect(w, d), 0, .9, .2, 'grey')
        for i, L in m.sides(w, d, (0, 1, 3)):
            xs = (-5.2, 0, 5.2) if i == 0 else (0,)
            m.wall(L, 6.4, 'brick', [Open(x, 1.05 if i == 0 else 1.45, 3.3 if i == 0 else 2.7, 4.1 if i == 0 else 3.5, 'segment', .55, 'door' if x == 0 and i == 0 else 'window', .3, .1, 'cream', 'shutter' if x == 0 and i == 0 else 'wood', bars=(4, 3)) for x in xs], bands=[(3.7, 4.0, 'cream')])
            for x in ((-7.9, -2.6, 2.6, 7.9) if i == 0 else (-3.7, 3.7)): m.box(x, 0, .16, .95, 5.5, .32, 'brick'); m.box(x, 3.65, .2, 1.1, .38, .42, 'cream'); m.box(x, 5.35, .2, 1.1, .34, .42, 'cream')
            m.brackets(L, 5.85, .55, .42, .55, 'cream')
            with m.at(0, 6.8, 0): m.wall(L, 3.0, 'brick', [Open(x + e, 1.75, .85, .8, 'flat', .15, 'shutter', .12, .07, 'wood', 'shutter', bars=(2, 1)) for x in xs for e in (-1.3, 1.3)]); timber(m, L, 0, 3.0, 9 if i == 0 else 4, (.1, 1.55, 2.9))
            with m.fine():
                for x in np.linspace(-L / 2 + .5, L / 2 - .5, 9 if i == 0 else 4): strut(m, x, 8.7, .8, 1.2)
            if i == 0: words(m, 'BARODA MUSEUM & PICTURE GALLERY', 12.4, 7.5, .16, 'white')
        m.band(rect(w, d), 6.38, .44, .5, 'cream'); m.ring(rect(w, d), [(0, 9.75), (1.6, 9.5), (1.65, 9.68), (0, 10.9)], 'sheet')
        with m.fine():
            for i, L in m.sides(w + .1, d + .1, (0, 1, 3)):
                for k in range(int(L / 1.1)): x = -L / 2 + .6 + k * 1.1; m.rod((x, 9.69, 1.58), (x, 10.9, -.02), .035, 'sheet', 4)
        m.hip(w, d + 2, 10.7, 3.6, over=-.1, flat=4)
        for x in (-5.4, 0, 5.4):
            with m.at(x, 0, d / 2 - .3): dormer(m, 3.3, 10.6, 3.9, 4.6, .8)
        for k in range(5): m.box(0, .0, d / 2 + 2.3 - k * .42, 9 - k * .1, .2 * (k + 1), .42 if k < 4 else 1.4, 'grey')
        for g in (-1, 1): m.box(g * 5.1, 0, d / 2 + 1.5, .9, 1.25, 2.4, 'grey'); m.box(g * 5.1, 1.25, d / 2 + 1.5, 1.1, .16, 2.6, 'cream')
    # the gable with two brick turrets behind it
    with m.at(0, 0, 4.6):
        w, d, y = 13.0, 4.4, 11.5
        for i, L in m.sides(w, d):
            with m.at(0, y, 0): m.wall(L, 8.6, 'brick', [Open(0, 3.6, 2.4, 3.2, 'cusped', .4, 'window', .34, .12, 'cream', 'wood', bars=(2, 3))] if i % 2 == 0 else [], bands=[(3.0, 3.35, 'cream'), (7.3, 7.6, 'cream')])
            if i % 2 == 0:
                for x in (-3.3, 3.3): m.box(x, y, .12, .7, 8.6, .26, 'cream')
                with m.at(0, y + 8.6, 0): c = outline('round', 5.0, 4.3, n=12); m.slab(c, -.5, .06, 'carved'); m.slab(c.buffer(.42, join_style='mitre').difference(c).difference(rect2(-9, -9, 9, 0)), -.6, .22, 'cream', True)
        m.cornice(rect(w, d), y + 8.5, .5, 'cream', 'cream'); m.finial(0, d / 2 - .2, y + 13.2, 1.5, 'cream')
        for g in (-1, 1):
            m.finial(g * 5.6, d / 2 - .4, y + 9.0, 2.0, 'cream')
            with m.at(g * 4.0, 0, -.4):
                a = 2.0
                for i, L in m.sides(a, a):
                    with m.at(0, y + 8, 0): m.wall(L, 6.4, 'brick', [], bands=[(1.6, 1.8, 'cream')])
                m.cornice(rect(a, a), y + 14.2, .5, 'cream', 'cream'); m.eave(rect(a, a), y + 14.9, .75, .3, 'sheet', cap='sheet'); Y = y + 14.95
                for p in rect(1.5, 1.5): m.column(p[0], p[1], Y, 2.3, .17, 'cream', 8)
                m.box(0, Y + 2.3, 0, 1.9, .2, 1.9, 'cream'); m.eave(rect(1.9, 1.9), Y + 2.65, .6, .25, 'cream', cap='cream'); m.dome(0, 0, Y + 2.7, .85, 'cream', tall=.8, n=16, top=.9, k=6)
    return m
