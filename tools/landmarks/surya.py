"""Suryanarayan temple: a salmon pink temple of the sun in its garden, with a spire, two domes and the blue elephant beside it."""
from kit import *
from kashi import spire, sculpt, elephant

def surya():
    m = Kit('surya'); S = m.skin; S('cream', 'smooth', '#dd8f77'); S('pink', 'smooth', '#e0937b'); S('shik', 'carved', '#dd8d74'); S('old', 'smooth', '#c97862'); S('carved', 'carved', '#dc8b72'); S('floor', 'stone', '#b9b0a2'); S('red', 'smooth', '#c6573f'); S('saffron', 'smooth', '#ee6a1c'); S('blue', 'smooth', '#2f6fa8'); S('cloth', 'smooth', '#dfe6e6'); S('tile', 'stone', '#b9bcb6'); S('white', 'smooth', '#ece8de'); S('wood', 'smooth', '#6a3b2a')
    # the front looks to +z: steps, porch, hall with a dome, shrine with the spire
    b = 1.3
    for k in range(4): m.box(0, k * .325, .6 + .0, 13.0 - k * .5, .325, 20.0 - k * .7, 'floor' if k < 3 else 'pink', bottom=False)
    for k in range(4): m.box(0, 0, 11.2 - k * .42, 4.2, .325 * (k + 1), .44, 'floor', bottom=False)
    def frame(w, d, z, h, n):          # an open hall on pillars
        with m.at(0, 0, z):
            xs = np.linspace(-w / 2 + .35, w / 2 - .35, n)
            for x in xs:
                for g in (-1, 1): m.column(x, g * (d / 2 - .35), b, h, .24, 'pink', 10); m.solid(x - .3, z + g * (d / 2 - .35) - .3, x + .3, z + g * (d / 2 - .35) + .3, b + h)
            for i, L in m.sides(w, d):
                k = n - 1 if i % 2 == 0 else 1; q = (L - .7) / k
                with m.at(0, 0, -.35):
                    for j in range(k): x = -L / 2 + .35 + q * (j + .5); o = affinity.translate(outline('cusped', q - .5, min(h * .5, (q - .5) * .7)), x, b + h * .5); m.slab(rect2(x - q / 2, b + h * .62, x + q / 2, b + h).difference(o), -.14, .14, 'pink', True)
            m.box(0, b + h, 0, w, .3, d, 'pink'); m.eave(rect(w, d), b + h + .45, .95, .34, 'old', .1, 'pink')
            for i, L in m.sides(w, d): m.panels(L - .2, b + h + .5, .5, 'pink', 'carved', -.25, 1.1)
            with m.fine(): [m.merlons(L - .2, b + h + 1.08, .34, 'pink', .5, -.25) for i, L in m.sides(w, d)]
            [m.finial(x * (w / 2 - .3), z2 * (d / 2 - .3), b + h + 1.05, 1.0, 'pink') for x in (-1, 1) for z2 in (-1, 1)]
    frame(9.2, 6.4, 4.6, 3.5, 4); frame(4.6, 2.6, 9.0, 3.2, 2); Y = b + 3.5 + .5
    with m.at(0, 0, 4.6): m.ring(ngon(16, 3.1), [(.1, Y), (.1, Y + .5), (0, Y + .6), (-.1, Y + .9)], 'pink', 'pink'); m.dome(0, 0, Y + .8, 2.85, 'pink', 'pink', .78, rib=.03, ribs=24, top=.5)
    m.dome(0, 9.0, b + 3.7, 1.25, 'pink', 'pink', .8, rib=.03, ribs=16, top=.6)
    for x in (-3.7, 3.7): m.dome(x, 4.6, Y + .25, .72, 'pink', 'pink', .95, n=16, top=.7)
    with m.at(0, 0, -3.4):          # the shrine
        w = 6.4; m.ring(rect(w, w), [(.35, b - .1), (.35, b + .4), (.16, b + .5), (.16, b + .8), (0, b + .9), (0, b + 2.1), (.14, b + 2.2), (.14, b + 2.45), (0, b + 2.55), (0, b + 3.9), (.3, b + 4.1), (.3, b + 4.35), (-.3, b + 4.4)], 'pink', 'pink')
        for i, L in m.sides(w, w, (1, 2, 3)): m.slab(affinity.translate(outline('cusped', 1.5, 2.0), 0, b + 1.0), -.05, .12, 'old'); m.slab(affinity.translate(outline('cusped', 1.9, 2.4), 0, b + .95).difference(affinity.translate(outline('cusped', 1.5, 2.0), 0, b + 1.0)), 0, .24, 'pink'); [m.slab(rect2(g * 2.1 - .5, b + 1.0, g * 2.1 + .5, b + 3.6), 0, .1, 'carved') for g in (-1, 1)]
        m.solid(-3.5, -6.9, 3.5, .1, 12)
        for g in (-1, 1):
            for z in (-1, 1):
                with m.at(g * 2.35, 0, z * 2.35): spire(m, 1.0, b + 4.35, b + 7.3, 9)
        f, t = spire(m, 2.75, b + 4.35, b + 12.2, 18); m.finial(0, 0, t, 1.9, 'gold'); m.rod((.35, t - .4, 0), (.35, t + 3.2, 0), .045, 'wood', 5); m.add([(.35, t + 3.1, 0), (.35, t + 2.1, 0), (1.9, t + 2.5, .15)], [(0, 1, 2), (0, 2, 1)], 'saffron')
    with m.at(0, 0, 1.45): m.wall(4.6, 3.4, 'pink', [Open(0, b, 2.0, 2.7, 'cusped', .5, 'door', .2, .1, 'carved', 'wood', bars=(2, 3), sill=False)], y=b)
    for x, z in ((0, 9.0), (-3.7, 4.6), (3.7, 4.6)): t = 8.0 if z > 8 else 8.4; m.rod((x, t - 1.4, z), (x, t + 1.0, z), .03, 'wood', 5); m.add([(x, t + .95, z), (x, t + .35, z), (x + .95, t + .6, z + .1)], [(0, 1, 2), (0, 2, 1)], 'red')
    # the blue elephant on its tiled stand, turned to the path
    with m.at(9.6, 0, 7.5, -.5):
        m.box(0, 0, 0, 3.4, 1.15, 5.4, 'tile', .92, .94); m.box(0, 1.15, 0, 3.1, .5, 5.0, 'tile', .5, .55)
        k = 2.15
        with m.at(0, 1.6, 0, 0, k):
            def eleph(Q):
                j = lambda a, b, r: np.minimum(a, b) - np.maximum(r - np.abs(a - b), 0) ** 2 / (4 * r); from shiva import cone, egg, chain
                d = egg(Q, (0, .80, -.05), (.29, .30, .46)); d = j(d, egg(Q, (0, 1.0, .44), (.19, .22, .2)), .1); d = j(d, egg(Q, (0, 1.16, .42), (.13, .09, .13)), .04); d = j(d, chain(Q, [(0, .92, .60), (0, .66, .70), (0, .36, .70), (.02, .14, .76), (.04, .16, .88)], [.09, .075, .058, .045, .03], .03), .05); d = np.minimum(d, chain(Q, [(0, .95, -.5), (.01, .7, -.56), (.0, .48, -.53)], [.022, .016, .03], .01))
                for g in (-1, 1): d = j(d, egg(Q, (g * .215, .95, .36), (.032, .21, .15)), .02); d = j(d, chain(Q, [(g * .09, .82, .58), (g * .13, .70, .74), (g * .12, .72, .88)], [.032, .026, .010], .01), .015); d = j(d, cone(Q, (g * .16, .62, .25), (g * .16, .02, .27), .11, .095), .05); d = j(d, cone(Q, (g * .16, .62, -.33), (g * .16, .02, -.33), .12, .095), .05)
                return np.maximum(d, .01 - Q[..., 1])
            V, F, N, _ = sculpt(eleph, (-.36, 0, -.64), (.36, 1.32, .96), .021, 5200); ce = V[F].mean(1); on = (np.abs(ce[:, 2] + .06) < .31) & (ce[:, 1] > .62) & (np.abs(ce[:, 0]) < .33); m.add(V, F[~on], 'blue', N); m.add(V + N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9) * .012, F[on], 'cloth', N)
            for g in (-1, 1): m.ball((g * .145, 1.02, .58), .018, 'white', 4)
    m.solid(7.3, 4.6, 11.9, 10.4, 4); return m
