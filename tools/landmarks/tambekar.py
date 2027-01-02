"""Tambekar Wada: the house of Bhau Tambekar, minister of Baroda, with its blue-grey timber galleries and the wall paintings inside."""
from kit import *
from gallery import *
from museum import words

def tambekar():
    m = Kit('tambekar'); S = m.skin; S('yellow', 'smooth', '#ecd798'); S('blue', 'smooth', '#8a979b'); S('pale', 'smooth', '#aebcc0'); S('plinth', 'stone', '#9c9688'); S('cream', 'smooth', '#ece4c4'); S('sheet', 'smooth', '#7b7a74'); S('fringe', 'smooth', '#4f5457'); S('door', 'smooth', '#5f6d74'); S('board', 'smooth', '#1f3f74'); S('white', 'smooth', '#f2eee2'); S('red', 'smooth', '#a8392c'); S('wood', 'smooth', '#57402e')
    L, D, n = 25.0, 17.0, 8; q = L / n; zf = D / 2; h0, h1, h2 = 3.8, 3.5, 3.4
    m.box(0, -.3, 0, L + 1.0, .85, D + 1.0, 'plinth'); b = .5; out = 1.7; zb = zf - out
    with m.at(0, 0, zb):
        gallery(m, L, n, b, h0, out, 'yellow', 'blue', 'pale', [Open(-L / 2 + q * (i + .5), b + (.02 if i in (3, 4) else .9), 1.7, 2.7 if i in (3, 4) else 1.8, 'flat', .3, 'door' if i in (3, 4) else 'shutter', .12, .05, 'blue', 'door', bars=(2, 3), sill=False) for i in range(n)], None, 0, .28)
        gallery(m, L, n, b + h0, h1, out, 'yellow', 'blue', 'pale', [Open(-L / 2 + q * (i + .5), b + h0 + .05, 1.5, 2.5, 'flat', .25, 'shutter' if i % 2 else 'door', .1, .05, 'blue', 'door', bars=(2, 3), sill=False) for i in range(n)], 'blue', 1.0, .26)
        gallery(m, L, n, b + h0 + h1, h2, out, 'yellow', 'blue', 'pale', [Open(-L / 2 + q * (i + .5), b + h0 + h1 + .05, 1.5, 2.4, 'flat', .25, 'door' if i % 2 else 'shutter', .1, .05, 'blue', 'door', bars=(2, 3), sill=False) for i in range(n)], 'blue', 1.0, .26)
        for y in (b + h0, b + h0 + h1):          # the ends of the floor beams
            with m.fine(): [m.box(x, y - .42, out + .2, .14, .2, .5, 'blue') for x in np.arange(-L / 2 + .3, L / 2, .62)]
            m.box(0, y - .2, out + .35, L + .2, .1, .5, 'fringe')
    Y = b + h0 + h1 + h2
    for i, W in m.sides(L, D, (1, 2, 3)):
        for y0, hh in ((0, b + h0), (b + h0, h1), (b + h0 + h1, h2)):
            k = 5 if i == 2 else 3; q2 = W / k
            for j in range(k): m.wall(q2, hh, 'yellow', [Open(-W / 2 + q2 * (j + .5), y0 + (1.5 if y0 == 0 else .9), 1.1, 1.7, 'flat', .25, 'shutter', .1, .05, 'blue', 'door', bars=(2, 3))], y=y0, x=-W / 2 + q2 * (j + .5))
    m.ring(rect(L, D), [(0, Y - .05), (.45, Y), (.45, Y + .14), (0, Y + .2), (0, Y + .95), (.08, Y + .98), (.08, Y + 1.1), (-.25, Y + 1.1), (-.25, Y + .2), (-3, Y + .2)], 'cream', 'plinth')
    with m.at(0, 0, zf - .1): m.panels(L - .6, Y + .24, .6, 'cream', 'yellow', 0, q)
    w = q * 2          # the small open room on the roof
    with m.at(-q * 1.5, 0, zf - 3.4): gallery(m, w, 2, Y + .2, 2.7, 1.9, 'yellow', 'blue', 'pale', [Open(g * q / 2, Y + .25, 1.2, 2.1, 'flat', .2, 'door', .1, .05, 'blue', 'door', bars=(2, 3), sill=False) for g in (-1, 1)], 'blue', .9, .2); [m.wall(W, 3.0, 'yellow', y=Y) for z in (0,) for _ in (0,) for W in ()]
    with m.at(-q * 1.5, 0, zf - 5.4):
        for i, W in m.sides(w, 4.0, (1, 2, 3)): m.wall(W, 2.9, 'yellow', y=Y)
        sheet(m, w, Y + 2.85, Y + 3.7, 4.5, 0, 'sheet', 'fringe', .45)
        with m.at(0, 0, 0, PI): sheet(m, w, Y + 2.85, Y + 3.7, 2.4, 0, 'sheet', 'fringe', .45)
    # the railing to the street and the board of the Archaeological Survey
    with m.at(0, 0, zf + 2.6):
        for g in (-1, 1):
            a = L / 2 - 1.6; cx = g * (1.6 + a / 2); m.box(cx, 0, 0, a, .5, .3, 'plinth'); m.box(cx, 1.45, 0, a, .05, .05, 'blue'); m.box(cx, .62, 0, a, .05, .05, 'blue')
            with m.fine(): [m.box(x, .5, 0, .03, 1.15, .03, 'blue') for x in np.arange(cx - a / 2 + .1, cx + a / 2, .17)]
        [m.box(g * 1.6, 0, 0, .3, 1.7, .3, 'cream') for g in (-1, 1)]; m.box(3.7, .9, .12, 2.3, 1.5, .08, 'board'); [m.box(3.7 + g * 1.05, 0, .1, .08, 2.4, .08, 'board') for g in (-1, 1)]; words(m, 'TAMBEKAR WADA', 1.9, 1.9, .165, 'white', .02)
        with m.fine(): [m.box(3.7, 1.7 - .13 * k, .17, 1.9 - .25 * (k % 3), .05, .01, 'white') for k in range(5)]
    m.solid(-L / 2, -zf, L / 2, zb + .1, 12); [m.solid(x - .2, zf - .2, x + .2, zf + .2, 4) for x in np.linspace(-L / 2 + .15, L / 2 - .15, n + 1)]; return m
