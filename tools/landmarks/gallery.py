"""Timber galleries: the open wooden verandahs on the fronts of Vadodara's old city houses."""
from kit import *

def lattice(w, h, step=.34, t=.028):          # crossed cast iron bars in a frame, the middle of the bottom edge at (0, 0)
    f = rect2(-w / 2, 0, w / 2, h); n = max(1, round(w / step)); q = w / n; k = [f.difference(rect2(-w / 2 + .05, .06, w / 2 - .05, h - .06))]
    for i in range(n): a = -w / 2 + q * i; b = rect2(a, 0, a + q, h); k += [Polygon([(a - t, .03), (a + t, .03), (a + q + t, h - .03), (a + q - t, h - .03)]).intersection(b), Polygon([(a + q - t, .03), (a + q + t, .03), (a + t, h - .03), (a - t, h - .03)]).intersection(b), Point(a + q / 2, h / 2).buffer(q * .22, 3)]
    return unary_union(k)
def post(m, x, y, h, z, t, skin):          # a square timber post with a moulded foot and a wide carved head
    m.box(x, y, z, t * 1.35, .3, t * 1.35, skin); m.box(x, y + .3, z, t, h - .3, t, skin); m.box(x, y + h * .62, z, t * 1.25, .1, t * 1.25, skin); k = .55; m.slab(Polygon([(-t / 2, 0), (t / 2, 0), (t / 2 + k * .3, k * .55), (t / 2 + k, k * .8), (t / 2 + k, k), (-t / 2 - k, k), (-t / 2 - k, k * .8), (-t / 2 - k * .3, k * .55)]).buffer(0) if False else affinity.translate(Polygon([(-t / 2, 0), (t / 2, 0), (t / 2 + k * .3, k * .55), (t / 2 + k, k * .8), (t / 2 + k, k), (-t / 2 - k, k), (-t / 2 - k, k * .8), (-t / 2 - k * .3, k * .55)]), x, y + h - k), z - t * .32, z + t * .32, skin, True)
def gallery(m, L, n, y, h, out, wall, wood, rail, holes, deck=None, railing=.95, t=.24, eave=None):          # one storey of it: the back wall is z = 0, the posts stand at z = out
    q = L / n; m.wall(L, h, wall, holes, y=y); deck and m.box(0, y - .2, out / 2, L, .2, out + .3, deck); m.box(0, y + h - .3, out, L, .3, t * 1.1, wood); m.box(0, y + h - .03, out / 2, L, .03, out, wood)
    for i in range(n + 1): post(m, max(-L / 2 + t / 2, min(L / 2 - t / 2, -L / 2 + q * i)), y, h - .3, out, t, wood)
    if railing:
        m.box(0, y + railing, out, L, .09, .14, rail)
        for i in range(n):
            with m.at(-L / 2 + q * (i + .5), y + .06, out): o = lattice(q - t, railing - .04); m.flat(o, .02, rail); m.flat(o, -.02, rail, True)
def sheet(m, L, y0, y1, z0, z1, skin, edge, over=.5):          # a sloping roof of sheets, from the low edge at z0 up to z1, with its ribs
    a = L / 2 + over; m.add([(-a, y0, z0), (a, y0, z0), (a, y1, z1), (-a, y1, z1)], [(0, 1, 2), (0, 2, 3)], skin); m.add([(-a, y0 - .07, z0), (a, y0 - .07, z0), (a, y1 - .07, z1), (-a, y1 - .07, z1)], [(0, 2, 1), (0, 3, 2)], edge); m.box(0, y0 - .2, z0 - .04, 2 * a, .26, .07, edge)
    with m.fine():
        for x in np.arange(-a + .3, a, .75): m.rod((x, y0 + .02, z0), (x, y1 + .02, z1), .035, skin, 4)
