"""Raopura Tower: the brick clock tower."""
from kit import *

def cham(w, c): h = w / 2; return [(-h + c, h), (h - c, h), (h, h - c), (h, -h + c), (h - c, -h), (-h + c, -h), (-h, -h + c), (-h, h - c)]

def tower():
    m = Kit('tower'); S = m.skin; S('brick', 'brick', '#dcb8ac'); S('trim', 'smooth', '#a59680'); S('carved', 'carved', '#b3a48c'); S('dome', 'stone', '#7f7060'); S('yellow', 'smooth', '#c9a765'); S('white', 'smooth', '#f2f0e8'); S('green', 'smooth', '#7f9a86'); S('door', 'smooth', '#7b6250'); S('wood', 'smooth', '#4e3c30')
    m.solid(-4.6, -4.6, 4.6, 4.6, 26); m.ring(cham(9.8, 1.3), [(0, 0), (0, .3), (-.25, .32), (-.25, .55), (-.6, .57)], 'trim', 'trim'); m.plinth(cham(8.6, 1.2), .5, 1.0, .3, 'trim')
    def stage(w, c, y, h, hole, panel, bands, door=False):
        o = hole; P = rect2(-panel[0] / 2, panel[1], panel[0] / 2, panel[2])
        for i, L in m.edges(cham(w, c)):
            with m.at(0, y, 0):
                m.wall(L, h, 'brick', [o] if i % 2 == 0 else [])
                if i % 2 == 0:
                    cut = affinity.translate(outline(o.kind, o.w, o.h), 0, o.y); m.slab(P.difference(cut), 0, .16, 'carved'); m.slab(P.buffer(.14, join_style='mitre').difference(P), 0, .24, 'trim')
                    if door: m.slab(P.buffer(.02).difference(cut).intersection(rect2(-9, 0, 9, .7)), .1, .26, 'trim')
                    else: m.slab(rect2(-o.w / 2, o.y - 1.15, o.w / 2, o.y - .15), .16, .22, 'trim')
        for b in bands:
            for i, L in m.edges(cham(w, c)):
                if i % 2: m.box(0, y + b, .03, L + .06, .26, .12, 'trim')
                else: q = (L - panel[0]) / 2 - .14; [m.box(g * (L / 2 - q / 2), y + b, .03, q, .26, .12, 'trim') for g in (-1, 1)]
    F = dict(frame=0, sill=False, skin='trim')
    stage(8.4, 1.2, .55, 7.6, Open(0, 0, 3.1, 5.4, 'cusped', .6, 'door', wood='door', bars=(4, 5), **F), (4.5, 0, 6.3), (3.0, 6.55), True); m.cornice(cham(8.4, 1.2), 8.05, .62, 'trim', 'trim')
    stage(7.7, 1.15, 8.6, 7.4, Open(0, 1.75, 2.3, 4.2, 'cusped', .5, 'window', bars=(2, 4), **F), (3.5, .35, 6.6), (2.7, 5.9)); m.cornice(cham(7.7, 1.15), 15.95, .6, 'trim', 'trim')
    stage(6.7, 1.3, 16.45, 5.2, Open(0, 1.2, 1.8, 3.3, 'cusped', .45, 'window', bars=(2, 4), **F), (2.7, .15, 4.8), (1.2, 3.0))
    P = cham(9.0, 2.0)
    for i, L in m.edges(cham(6.7, 1.3)): m.brackets(L + (.3 if i % 2 == 0 else .5), 20.6, 1.95, 1.2, .62, 'trim', .2)
    m.ring(P, [(-1.2, 22.5), (0, 22.5), (.1, 22.62), (.1, 22.74), (-1.4, 22.76)], 'trim', None)
    for i, L in m.edges(P):
        with m.at(0, 0, -.12):
            m.box(0, 22.75, 0, L, .16, .2, 'trim'); m.box(0, 23.6, 0, L, .14, .26, 'trim'); n = max(2, round(L / 1.25)); [m.box(-L / 2 + L * k / n, 22.75, 0, .2, 1.1, .3, 'trim') for k in range(n)]
            for k in range(n): m.slab(rect2(-L / 2 + L * k / n + .1, 22.9, -L / 2 + L * (k + 1) / n - .1, 23.6), -.05, .04, 'carved', True)
    for i, L in m.edges(cham(6.4, 1.2)):
        with m.at(0, 22.7, 0):
            m.wall(L, 4.35, 'brick', bands=[(3.7, 3.95, 'trim')])
            if i % 2 == 0: m.clock(2.25, 1.32, 'white', 'green')
            else: m.box(0, 0, .15, 1.0, 1.5, .5, 'trim'); m.finial(0, .15, 1.5, .8, 'trim')
    m.cornice(cham(6.4, 1.2), 27.0, .75, 'trim', 'trim')
    m.lathe(0, 0, [(3.05, 27.6), (3.05, 30.1)], 'yellow', 8, crease=1)
    for i, L in m.sides(5.7, 5.7):          # little balcony windows under curved roofs
        m.wall(2.6, 2.7, 'yellow', [Open(0, 28.6, .9, 1.3, 'cusped', .4, 'dark', .16, .1, 'trim', sill=False)], y=27.6); m.box(0, 27.6, -.35, 2.6, 2.7, .7, 'yellow')
        with m.at(0, 0, .02): m.jharokha(1.35, 1.75, 28.2, .5, 'trim', roof=False)
        m.hood(2.7, 29.15, .62, 'dome', 1.5, .18); m.slab(affinity.translate(outline('round', 2.7, 1.5, n=8), 0, 29.15), -.7, .02, 'yellow')
    for x, z in rect(5.6, 5.6): m.chhatri(x * .92, z * .92, 27.65, .62, 1.0, 'trim', 'dome', 4, over=.3, tall=.8, top=.8)
    m.dome(0, 0, 30.0, 3.15, 'dome', 'dome', 1.02, .07, 32, .05, 16, .42); return m
