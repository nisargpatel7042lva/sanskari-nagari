"""Central Library: the long yellow front near Mandvi, barred windows below, a deep timber gallery above, and two rooms with their own galleries on the roof."""
from kit import *
from gallery import *
from museum import words

def library():
    m = Kit('library'); S = m.skin; S('yellow', 'smooth', '#dfc27e'); S('ochre', 'smooth', '#c99838'); S('cream', 'smooth', '#e9dcb4'); S('plinth', 'stone', '#b9a98a'); S('sheet', 'smooth', '#77797a'); S('fringe', 'smooth', '#4c4a48'); S('iron', 'smooth', '#cfc6a8'); S('bar', 'smooth', '#4a3b30'); S('inside', 'smooth', '#a98f5c'); S('door', 'smooth', '#5d3c26'); S('board', 'smooth', '#23272b'); S('white', 'smooth', '#f2eee2'); S('wood', 'smooth', '#6a4a30')
    L, D, n = 37.0, 13.0, 12; q = L / n; zf = D / 2; F = 4.9; up = 3.7
    with m.at(0, 0, zf):          # below: a stone foot, yellow posts, barred windows over iron panels
        m.box(0, -.3, .1, L + .3, 1.15, .5, 'plinth'); hs = [Open(-L / 2 + q * (i + .5), .85 if i != 6 else .1, q - .62, 3.45 if i != 6 else 4.2, 'flat', .35, 'window' if i != 6 else 'door', 0, 0, 'ochre', 'bar' if i != 6 else 'door', bars=(7, 6) if i != 6 else (2, 4), sill=False) for i in range(n)]; m.wall(L, F - .2, 'yellow', hs)
        for i in range(n + 1): x = max(-L / 2 + .2, min(L / 2 - .2, -L / 2 + q * i)); m.box(x, .6, .12, .36, F - .8, .3, 'ochre'); m.box(x, .6, .14, .5, .35, .4, 'ochre'); m.box(x, F - .75, .16, .62, .22, .5, 'ochre')
        for i in range(n):
            if i == 6: continue
            with m.at(-L / 2 + q * (i + .5), .87, -.1): o = lattice(q - .7, .95, .3); m.flat(o, 0, 'iron'); m.box(0, .95, 0, q - .62, .08, .1, 'ochre')
        m.box(0, F - .55, .2, L + .2, .3, .5, 'cream'); m.box(0, F - .25, .35, L + .3, .2, .95, 'fringe'); x = -L / 2 + q * 6.5; m.box(x, F - 1.25, .32, 5.6, .55, .1, 'board'); words(m, 'CENTRAL LIBRARY BARODA', 5.2, F - 1.1, .37, 'white', .03)
    with m.at(0, 0, zf - 2.3): gallery(m, L, n, F, up, 2.4, 'inside', 'ochre', 'iron', [Open(-L / 2 + q * (i + .5), F + .05, 1.3, 2.5, 'flat', .25, 'door' if i % 3 else 'window', .1, .05, 'ochre', 'door', bars=(2, 3), sill=False) for i in range(n)], 'cream', 1.0)
    with m.at(0, 0, 0):
        for i, W in m.sides(L, D, (1, 2, 3)): m.wall(W, F + up, 'yellow', [Open(x, y, 1.4, 2.1, 'flat', .3, 'window', .12, .05, 'cream', 'bar', bars=(3, 4)) for x in np.linspace(-W / 2 + 2, W / 2 - 2, 3 if i != 2 else 9) for y in (1.4, F + .9)])
    Y = F + up; sheet(m, L, Y + .05, Y + 1.75, zf + .95, 0, 'sheet', 'fringe')
    with m.at(0, 0, 0, PI): sheet(m, L, Y + .05, Y + 1.75, zf + .6, 0, 'sheet', 'fringe')
    m.rod((-L / 2 - .5, Y + 1.78, 0), (L / 2 + .5, Y + 1.78, 0), .12, 'fringe'); [m.add([(g * L / 2, Y, zf), (g * L / 2, Y, -zf), (g * L / 2, Y + 1.7, 0)], [(0, 1, 2), (0, 2, 1)], 'yellow') for g in (-1, 1)]
    for g in (-1, 1):          # the rooms on the roof
        w = q * 3
        with m.at(g * (L / 2 - w / 2 - .2), 0, zf - 2.5):
            gallery(m, w, 3, Y + .35, 2.6, 2.2, 'yellow', 'ochre', 'iron', [Open(x, Y + .4, 1.2, 2.1, 'flat', .2, 'door', .1, .05, 'ochre', 'door', bars=(2, 3), sill=False) for x in (-w / 3, 0, w / 3)], 'cream', .9); m.box(0, Y + .1, 1.1, w + .1, .2, 2.6, 'fringe')
            with m.at(0, 0, -2.4):
                for i, W in m.sides(w, 4.8, (1, 2, 3)): m.wall(W, 3.0, 'yellow', y=Y)
            sheet(m, w, Y + 2.95, Y + 4.05, 2.9, -2.4, 'sheet', 'fringe', .6)
            with m.at(0, 0, -4.8, PI): sheet(m, w, Y + 2.95, Y + 4.05, .6, -2.4, 'sheet', 'fringe', .6)
            [m.add([(s * w / 2, Y + 2.9, 2.2), (s * w / 2, Y + 2.9, -4.8), (s * w / 2, Y + 4.0, -2.4)], [(0, 1, 2), (0, 2, 1)], 'ochre') for s in (-1, 1)]
    m.solid(-L / 2, -zf, L / 2, zf + .3, 9); return m
