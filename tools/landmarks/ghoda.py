"""Kala Ghoda: the black bronze horse and its rider at the gate of Sayaji Baug, on a tall stone base with a fence.
Sculpted with distance fields, like the Shiva statue. The horse is made about life size and scaled up; it looks along z."""
from kit import *
from shiva import A, cone, egg, join, carve, chain, mesh

def flatx(Q, k): q = Q.copy(); q[..., 0] = q[..., 0] * k; return q          # squeezes a shape from the sides

def horse(Q):
    j = join; d = egg(Q, (0, 1.30, -.02), (.285, .335, .62)); d = j(d, egg(Q, (0, 1.30, .50), (.235, .315, .29)), .16); d = j(d, egg(Q, (0, 1.37, -.58), (.275, .30, .35)), .16)
    d = j(d, egg(Q, (0, 1.55, .36), (.085, .12, .26)), .14)                                    # withers
    for g in (-1, 1): d = j(d, egg(Q, (g * .115, 1.22, .68), (.115, .15, .11)), .07); d = j(d, egg(Q, (g * .135, 1.40, -.62), (.15, .2, .27)), .08)          # chest, buttocks
    d = carve(d, cone(Q, (0, 1.05, .84), (0, 1.38, .83), .012, .012), .05); d = carve(d, cone(Q, (0, 1.72, -.56), (0, 1.5, -.95), .006, .012), .05)
    N = flatx(Q, 1.38); d = j(d, chain(N, [(0, 1.34, .60), (0, 1.66, .86), (0, 1.93, .985), (0, 2.055, 1.05)], [.285, .205, .150, .120], .10), .12)          # neck
    # legs: near front one lifted, the others walking
    def leg(P, R, hoof): l = chain(Q, P, R, .05); e, t = A(*P[-1]), A(*hoof); u = (t - e) / np.linalg.norm(t - e); l = j(l, egg(Q, P[-1], (.055, .06, .06)), .03); h = cone(Q, e + u * .07, t, .05, .078); return j(l, np.maximum(h, (Q - t) @ u - .004), .018)
    d = j(d, leg([(-.145, 1.18, .55), (-.15, .93, .55), (-.15, .665, .575), (-.15, .43, .555), (-.15, .205, .545)], [.145, .098, .066, .043, .044], (-.15, .0, .625)), .07)
    d = j(d, egg(Q, (-.15, .655, .58), (.062, .075, .066)), .03)
    d = j(d, leg([(.145, 1.18, .58), (.15, 1.03, .80), (.15, .905, .985), (.15, .68, .965), (.15, .49, .905)], [.145, .105, .068, .043, .044], (.15, .32, .80)), .07); d = j(d, egg(Q, (.15, .90, .99), (.062, .07, .07)), .03)
    for g, P, h in ((1, [(.15, 1.28, -.60), (.17, .97, -.47), (.155, .72, -.62), (.15, .565, -.74), (.15, .36, -.665), (.15, .20, -.61)], (.15, .0, -.50)), (-1, [(-.15, 1.28, -.64), (-.17, .97, -.62), (-.155, .74, -.84), (-.15, .60, -1.02), (-.15, .39, -1.03), (-.15, .215, -1.045)], (-.15, .0, -.975))):
        d = j(d, leg(P, [.20, .145, .088, .060, .045, .045], h), .08); k = P[3]; d = j(d, egg(Q, (k[0], k[1] + .03, k[2] - .025), (.046, .078, .055)), .03)
    return d

def hhead(Q):
    c = A(0, 2.05, 1.07); u = A(0, -.80, .60); u /= np.linalg.norm(u); w = A(0, .60, .80); w /= np.linalg.norm(w); V = Q - c; q = np.stack([np.abs(V[..., 0]), V @ u, V @ w], -1)          # x side, y down the face, z out of the forehead
    j = join; E = lambda c, r: egg(q, c, r); K = lambda a, b, r0, r1: cone(q, a, b, r0, r1)
    d = E((0, .06, -.02), (.098, .15, .125)); d = j(d, cone(q, (0, .05, .0), (0, .46, -.015), .100, .066), .06); d = j(d, E((.028, .15, -.095), (.052, .135, .085)), .05); d = j(d, E((0, .485, -.022), (.066, .07, .068)), .04); d = j(d, K((0, .05, .085), (0, .42, .045), .022, .02), .05)
    d = carve(d, E((.095, .33, -.03), (.03, .12, .035)), .05); d = j(d, K((.066, .22, -.01), (.05, .36, -.01), .009, .006), .03)          # cheek bone
    d = carve(d, E((.092, .115, .05), (.022, .032, .022)), .025); d = j(d, E((.082, .115, .045), (.019, .025, .02)), .006); d = j(d, K((.066, .085, .078), (.092, .10, .055), .009, .008), .012)
    d = carve(d, E((.05, .505, .022), (.016, .028, .016)), .012); d = carve(d, K((0, .545, -.05), (.06, .46, -.062), .004, .004), .012); d = j(d, E((0, .515, -.072), (.04, .035, .028)), .025)
    ear = K((.052, -.05, .03), (.066, -.215, .055), .034, .006); ear = carve(ear, K((.062, -.07, .062), (.07, -.18, .072), .018, .005), .008); return j(d, ear, .02)

def hair(Q):          # mane, forelock and tail, combed into strands
    x, y, z = np.moveaxis(Q, -1, 0); P = [(0, 1.62, .46), (0, 1.80, .70), (0, 1.99, .845), (0, 2.13, .93), (0, 2.19, 1.03)]; d = np.full(Q.shape[:-1], 9.)
    for i, (p, q) in enumerate(zip(P, P[1:])):
        for t in np.arange(0, 1, .25): c = A(*p) * (1 - t) + A(*q) * t; o = .05 * math.sin(i * 7 + t * 9); d = join(d, chain(Q, [c, c + A(-.085, -.05, -.005), c + A(-.145, -.17 - o, .01 + o * .5), c + A(-.155, -.27 - o * 2, .03 + o * .6)], [.036, .04, .032, .008], .02), .018)
    for s in (-.028, .0, .03): d = join(d, chain(Q, [(s * .5, 2.17, 1.06), (s, 2.12, 1.175), (s * 1.6, 1.99, 1.235)], [.03, .026, .006], .02), .012)
    T = chain(Q, [(0, 1.57, -.86), (0, 1.60, -.99), (0, 1.46, -1.13), (0, 1.20, -1.20), (0, .94, -1.235), (0, .72, -1.33)], [.06, .068, .088, .105, .088, .015], .05)
    a = np.arctan2(x, z + 1.2 - .1 * (y - 1)); d = np.minimum(d, T - .007 * np.sin(a * 11 + 5 * np.sin(y * 5)) * np.clip((1.62 - y) * 4, 0, 1)); return d - .004 * np.sin(y * 62 + x * 90 + 3 * np.sin(z * 14)) * (z > 0)

def rider(Q):
    j = join; x, y, z = np.moveaxis(Q, -1, 0); d = egg(Q, (0, 2.10, .035), (.215, .29, .155)); d = j(d, egg(Q, (0, 2.24, .03), (.225, .12, .135)), .08); d = j(d, egg(Q, (0, 1.86, .02), (.205, .20, .165)), .09); d = j(d, cone(Q, (0, 2.3, .03), (0, 2.44, .045), .072, .066), .04); d = j(d, cone(Q, (0, 2.385, .035), (0, 2.43, .042), .078, .074), .008)          # body and stand-up collar
    for g in (-1, 1):
        d = j(d, chain(Q, [(g * .10, 1.76, .04), (g * .25, 1.66, .22), (g * .325, 1.43, .36)], [.125, .112, .082], .05), .07); boot = chain(Q, [(g * .325, 1.43, .36), (g * .345, 1.2, .26), (g * .35, .99, .20)], [.084, .078, .052], .04); boot = np.minimum(boot, np.maximum(cone(Q, (g * .328, 1.40, .345), (g * .334, 1.33, .315), .095, .092), 0 * y + .0 - 9)); foot = cone(Q, (g * .35, .95, .19), (g * .362, .93, .385), .048, .034); d = j(j(d, boot, .02), foot, .03)
        d = j(d, egg(Q, (g * .205, 2.285, .03), (.078, .05, .075), g * -.25), .03)          # shoulder boards
    t = np.clip((1.96 - y) / .5, 0, 1); a = np.arctan2(x, z + .03); bell = (np.hypot(x / (.205 + .215 * t), (z + .05 * t) / (.16 + .24 * t)) - 1) * (.16 + .2 * t) - .014 * t * np.sin(a * 11); coat = np.maximum(bell, np.maximum(y - 1.96, 1.50 - .10 * np.abs(x) * 2 - y)); d = j(d, coat, .03)
    for q in range(5): d = j(d, egg(Q, (0, 2.0 + q * .075, .192 - .012 * abs(q - 1.5)), (.013, .013, .012)), .004)          # buttons
    for g in (-1, 1): d = j(d, cone(Q, (g * .19, 2.27, .12), (g * -.02, 2.02, .195), .011, .011), .006)
    fold = .006 * np.sin(y * 48 + 7 * np.abs(x)) * np.clip(np.abs(x) * 6 - .8, 0, 1)
    r = chain(Q, [(-.215, 2.25, .03), (-.305, 2.02, -.02), (-.15, 1.90, .30)], [.088, .076, .054], .03); l = chain(Q, [(.215, 2.25, .03), (.30, 2.02, .0), (.07, 1.92, .36)], [.088, .076, .054], .03); d = j(d, np.minimum(r, l) - fold, .025)
    for c in ((-.125, 1.895, .345), (.045, 1.915, .40)): d = j(d, egg(Q, c, (.045, .042, .052)), .012)
    return j(d, np.hypot(np.hypot(x / 1.0, (z - .025) / .74) - .222, (y - 1.95) * .7) - .018, .01)          # belt

RC = A(0, 2.535, .055)
def rhead(Q):
    q = Q - RC; j = join; mir = q.copy(); mir[..., 0] = np.abs(mir[..., 0]); E = lambda c, r: egg(mir, c, r); K = lambda a, b, r0, r1: cone(mir, a, b, r0, r1)
    d = egg(q, (0, .02, -.005), (.08, .1, .095)); d = j(d, egg(q, (0, -.055, .018), (.062, .062, .07)), .04); d = carve(d, E((.034, .010, .098), (.022, .013, .016)), .014); d = j(d, K((.010, .030, .088), (.056, .027, .066), .007, .006), .012); d = j(d, E((.032, .008, .074), (.018, .011, .016)), .005); d = j(d, K((0, .022, .086), (0, -.022, .108), .008, .012), .012)
    d = j(d, K((0, -.040, .098), (.030, -.046, .086), .010, .009), .008); d = j(d, K((.030, -.046, .086), (.058, -.030, .066), .009, .003), .008); d = j(d, K((0, -.066, .088), (.018, -.064, .08), .008, .004), .008); d = j(d, E((.082, -.005, -.005), (.012, .03, .018)), .01)
    x, y, z = np.moveaxis(q, -1, 0); turn = lambda c, r, f: egg(q, c, r) - .007 * np.sin((y + x * f) * 120); wrap = np.minimum(turn((-.01, .088, -.012), (.148, .072, .152), .6), turn((.012, .125, -.015), (.128, .07, .13), -.6)); wrap = np.minimum(wrap, egg(q, (0, .165, -.02), (.07, .045, .07))); d = np.minimum(d, np.maximum(wrap, .034 - y - np.maximum(-z, 0) * .25))
    tail = chain(q, [(0, .07, -.13), (.01, -.05, -.15), (.0, -.17, -.145)], [.034, .038, .03], .03); d = np.minimum(d, flat2(tail, x)); return j(d, cone(q, (.0, .13, .115), (.0, .255, .085), .018, .006), .01)          # turban, its short end, plume
def flat2(d, x): return d - .003 * np.sin(x * 260)

def cloth(Q):          # saddle cloth, straps and girth: a skin lying on the horse
    x, y, z = np.moveaxis(Q, -1, 0); h = horse(Q); band = lambda p, w: np.maximum(h - .016, np.abs(p) - w); s = np.maximum(h - .022, np.maximum(np.maximum(z - .31 - .1 * (y - 1.3), -z - .36 + .15 * (y - 1.3)), 1.12 - y)); s = np.minimum(s, band(z - .16, .028)); return np.minimum(s, np.maximum(band(y - 1.37 + .25 * (z - .5), .024), .15 - z))

def statue(m):
    g = 'bronze'; add = lambda q: m.add(q[0], q[1], g, q[2])
    add(mesh(horse, (-.42, -.03, -1.3), (.42, 2.2, 1.2), .0125, 22000)); add(mesh(hhead, (-.14, 1.5, .92), (.14, 2.36, 1.55), .0055, 9000)); add(mesh(hair, (-.26, .6, -1.42), (.13, 2.32, 1.3), .0085, 12000)); add(mesh(rider, (-.5, .86, -.42), (.5, 2.52, .5), .0085, 14000)); add(mesh(rhead, RC + A(-.17, -.22, -.2), RC + A(.17, .28, .16), .0042, 9000)); add(mesh(cloth, (-.4, .85, -.5), (.4, 1.75, .95), .0105, 8000))
    c = A(0, 2.05, 1.07); u = A(0, -.80, .60); w = A(0, .60, .80); F = lambda x, y, z: tuple(c + A(x, 0, 0) + u * y + w * z)
    for s in (-1, 1):          # bridle and reins, stirrups
        m.tube([F(s * .078, .43, -.02), F(s * .088, .25, .0), F(s * .108, .06, -.03), F(s * .10, -.04, .0), F(0, -.07, .06)], .009, g, 6); m.tube([F(s * .074, .43, -.03), (s * .17, 1.72, 1.16), (s * .20, 1.72, .84), (s * .12, 1.86, .52), (s * .05, 1.90, .38)], .009, g, 6)
        m.tube([(s * .33, 1.42, .2), (s * .395, 1.15, .24), (s * .36, 1.0, .25)], .010, g, 6, flat=.5); m.tube([(s * (.36 + .06 * math.cos(t)), .965 + .065 * math.sin(t), .27) for t in np.linspace(0, 2 * PI, 11)], .009, g, 6, 2)
    for y, z, r in ((.30, .055, .088), (.43, .0, .078)): m.tube([F(math.sin(t) * r, y, -.02 + math.cos(t) * (r + .012)) for t in np.linspace(0, 2 * PI, 17)], .009, g, 6, 2)
    m.tube([(.25, 1.93, .10), (.31, 1.78, .02), (.39, 1.45, -.14), (.42, 1.05, -.40), (.415, .86, -.56)], [.016, .020, .019, .016, .008], g, 8, 5); m.tube([(.20, 1.97, .17), (.25, 1.93, .10)], .02, g, 8); m.tube([(.20, 1.91, .08), (.30, 1.95, .12)], .011, g, 6)          # sword
    m.box(0, -.10, -.18, .72, .1, 2.15, 'bronze')

def ghoda():
    m = Kit('ghoda'); S = m.skin; S('bronze', 'metal', '#5a5148'); S('cream', 'stone', '#d8ccb0'); S('trim', 'smooth', '#dccfb2'); S('carved', 'carved', '#d3c4a2'); S('black', 'smooth', '#1c1b1c'); S('gold', 'metal', '#d9a43c'); S('ochre', 'smooth', '#cf9a4e'); k = 1.5; top = 4.5; W, D = 2.5, 4.5
    with m.at(0, top + .15, .2, 0, k): statue(m)
    P = rect(W, D); m.ring(rect(W + 1.5, D + 1.5), [(0, -.3), (0, .3), (-.34, .32), (-.34, .6), (-.7, .62), (-.7, .8), (-1.2, .82)], 'cream', 'trim')
    m.ring(P, [(.14, .6), (.14, 1.05), (.02, 1.2), (0, 3.55), (.06, 3.6), (.06, 3.74), (.26, 3.86), (.34, 3.98), (.34, 4.12), (.1, 4.16), (.04, 4.3), (-.12, 4.34), (-.12, 4.5), (-1.3, 4.5)], 'cream', 'trim', 'cream')
    for i, L in m.edges(P):          # a raised panel with the crest and hanging garlands
        w = L - .7; o = rect2(-w / 2, 1.5, w / 2, 3.3); m.slab(o.buffer(.09, join_style='mitre').difference(o), 0, .07, 'trim')
        m.slab(affinity.translate(affinity.scale(Point(0, 0).buffer(.3, 8), .8, 1.1), 0, 2.85), .0, .1, 'carved'); m.slab(affinity.translate(affinity.scale(Point(0, 0).buffer(.17, 8), .8, 1.1), 0, 2.85), .1, .15, 'trim')
        for g in (-1, 1): e = w / 2 - .12; m.tube([(g * (.24 + (e - .24) * t), 3.1 - .42 * math.sin(PI * t) ** 1.1, .05) for t in np.linspace(0, 1, 9)], [.03, .045, .06, .07, .075, .07, .06, .045, .03], 'carved', 7); m.tube([(g * e, 3.1, .05), (g * e, 2.75, .05), (g * e, 2.5, .05)], [.045, .05, .01], 'carved', 6)
    # the fence: low wall, black bars, gold shields, carved posts
    R = 8.2; n = 12; F = ngon(n, R); m.ring(F, [(.2, -.3), (.2, .5), (.24, .52), (.24, .62), (-.24, .62), (-.24, .52), (-.2, .5), (-.2, -.3)], 'ochre', 'ochre', 'ochre')
    for i, L in m.faces(n, R):
        with m.fine():
            for y in (.78, 1.3, 1.85): m.box(0, y, 0, L - .4, .05, .05, 'black')
            b = int((L - .5) / .3)
            for q in range(b): m.box((q - (b - 1) / 2) * (L - .5) / b, .62, 0, .045, 1.5 if q % 2 else 1.34, .045, 'black')
            for q in (-.27, 0, .27):
                for s in (0, PI):
                    with m.at(q * L, 1.3, 0, s): m.slab(Point(0, 0).buffer(.19, 6), .02, .08, 'gold')
    for x, z in F: m.lathe(x, z, [(.24, .5), (.24, .95), (.19, 1.0), (.17, 2.0), (.23, 2.06), (.23, 2.2), (.14, 2.26), (.12, 2.42), (.01, 2.62)], 'ochre', 8)
    m.solid(-2, -3, 2, 3, 9)
    for i in range(n): a = 2 * PI * i / n; c = R * math.cos(PI / n); x, z = math.sin(a) * c, math.cos(a) * c; h = 2.1; w = abs(math.cos(a)) * h + .25; e = abs(math.sin(a)) * h + .25; [m.solid(x + math.cos(a) * t * 1.45 - .62, z - math.sin(a) * t * 1.45 - .62, x + math.cos(a) * t * 1.45 + .62, z - math.sin(a) * t * 1.45 + .62, 2.1) for t in (-1, 0, 1)]
    return m
