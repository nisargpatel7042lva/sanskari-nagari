"""The Shiva statue in Sursagar lake, sculpted with distance fields (solid shapes that melt into each other), then turned into a mesh.
The figure is made 2 units tall and scaled up. His right hand (left in the picture) blesses, his left holds the trident."""
from kit import *
from skimage.measure import marching_cubes
import fast_simplification
A = lambda *v: np.array(v, float)

# ---- distance fields; Q is a list of points
def cone(Q, a, b, r0, r1):          # a limb: a rod that gets thinner
    a, b = A(*a), A(*b); d = b - a; t = np.clip(((Q - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(Q - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)
def egg(Q, c, r, turn=0): V = Q - A(*c); V = V if not turn else np.stack([V[..., 0] * math.cos(turn) + V[..., 1] * math.sin(turn), -V[..., 0] * math.sin(turn) + V[..., 1] * math.cos(turn), V[..., 2]], -1); r = A(*r); k = np.linalg.norm(V / r, axis=-1); return k * (k - 1) / np.maximum(np.linalg.norm(V / r ** 2, axis=-1), 1e-6)
def join(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4
def carve(a, b, k): return -join(-a, b, k)
def chain(Q, P, R, k=.01):
    d = cone(Q, P[0], P[1], R[0], R[1])
    for i in range(1, len(P) - 1): d = join(d, cone(Q, P[i], P[i + 1], R[i], R[i + 1]), k)
    return d
def noise(Q, f, seed=0): s = np.sin; x, y, z = (Q * f).T if Q.ndim == 2 else np.moveaxis(Q * f, -1, 0); return (s(x + 1.7 * s(y * 1.3 + seed)) * s(y * 1.1 + 1.3 * s(z * .9 + seed)) * s(z + 1.1 * s(x * 1.2 + 2))).T if Q.ndim == 2 else s(x + 1.7 * s(y * 1.3 + seed)) * s(y * 1.1 + 1.3 * s(z * .9 + seed)) * s(z + 1.1 * s(x * 1.2 + 2))

def skirt(Q):
    x, y, z = np.moveaxis(Q, -1, 0); t = np.clip((1.04 - y) / .66, 0, 1.1); a = np.arctan2(x, z + .02)
    def layer(grow, fold): rx = .152 + .05 * np.sin(t * 1.9) + grow; rz = .118 + .038 * np.sin(t * 1.9) + grow; w = fold * t * (np.sin(a * 13 + 3 * np.sin(t * 2 + a)) * .6 + np.sin(a * 7 + 1.5) * .5); return (np.hypot(x / rx, (z - .01 - .012 * t) / rz) - 1) * np.minimum(rx, rz) - w
    fur = .0022 * noise(Q, 95.) + .002 * noise(Q, 60., 2)
    d = np.maximum(layer(0, .009), np.maximum(y - 1.03, .385 + .03 * np.sin(a * 2 + .6) - y)); over = np.maximum(layer(.013, .011) - fur, np.maximum(y - 1.035, (.60 - .9 * x + .015 * np.sin(a * 9)) - y)); return np.minimum(d - fur, over)

def body(Q):
    j = join; d = egg(Q, (0, 1.32, -.005), (.166, .19, .106)); d = j(d, egg(Q, (0, 1.12, .004), (.13, .16, .088)), .09); d = j(d, egg(Q, (0, .98, 0), (.148, .1, .108)), .08)
    for g in (-1, 1):
        d = j(d, egg(Q, (g * .068, 1.392, .066), (.084, .05, .036), g * -.18), .045); d = j(d, egg(Q, (g * .192, 1.448, -.006), (.066, .07, .062)), .06); d = j(d, cone(Q, (g * .045, 1.54, -.02), (g * .165, 1.475, -.015), .042, .046), .05)
        d = carve(d, cone(Q, (g * .012, 1.30, .125), (g * .035, 1.08, .12), .008, .006), .05)           # stomach
        d = j(d, cone(Q, (g * .02, 1.478, .07), (g * .16, 1.492, .035), .010, .012), .03)       # collar bones
        d = carve(d, egg(Q, (0, 1.40, .135), (.008, .08, .02)), .035)
    d = carve(d, egg(Q, (0, 1.085, .098), (.007, .012, .014)), .012); d = j(d, cone(Q, (0, 1.48, -.02), (0, 1.60, -.004), .058, .05), .035)
    r = chain(Q, [(-.205, 1.445, -.004), (-.262, 1.28, -.012), (-.283, 1.165, .012)], [.056, .049, .040], .03); r = j(r, egg(Q, (-.236, 1.31, .012), (.044, .082, .046), -.3), .03); r = j(r, chain(Q, [(-.283, 1.165, .012), (-.285, 1.19, .10), (-.278, 1.255, .195)], [.041, .040, .025], .03), .03)
    l = chain(Q, [(.205, 1.445, -.004), (.268, 1.28, -.02), (.29, 1.155, .012)], [.056, .049, .040], .03); l = j(l, egg(Q, (.24, 1.31, .008), (.044, .082, .046), .3), .03); l = j(l, chain(Q, [(.29, 1.155, .012), (.245, 1.165, .11), (.178, 1.21, .205)], [.041, .040, .026], .03), .03)
    d = j(j(d, r, .035), l, .035)
    for g, k, n, f in ((-1, (-.083, .50, .035), (-.088, .085, -.012), (-.112, .024, .115)), (1, (.10, .50, .06), (.112, .085, .02), (.158, .024, .14))):
        d = np.minimum(d, 9); leg = chain(Q, [(g * .08, .92, 0), k, n], [.085, .052, .031], .03); leg = j(leg, egg(Q, (k[0] + g * .006, .335, k[2] - .032), (.044, .11, .048)), .03); foot = cone(Q, (n[0], .035, n[2] - .03), (n[0], .034, n[2] + .02), .034, .036); foot = j(foot, egg(Q, ((n[0] + f[0]) / 2, .026, (n[2] + f[2]) / 2 + .01), (.041, .032, .085), 0), .03); leg = j(leg, foot, .035)
        for q in range(5): u = (q - 2) * .0165; leg = j(leg, cone(Q, (f[0] + u * 1.0, .018, f[2] - .03), (f[0] + u * 1.1 , .012, f[2] + .012 - abs(q - (3 if g < 0 else 1)) * .006), .0125, .0095), .008)
        d = j(d, leg, .03)
    return d

def palm(Q):          # the open, blessing hand
    c = A(-.274, 1.315, .222); d = egg(Q, c, (.038, .05, .0165)); d = join(d, cone(Q, (-.277, 1.25, .19), (-.275, 1.285, .212), .025, .026), .02); d = carve(d, egg(Q, c + A(.002, -.004, .021), (.018, .026, .009)), .012)
    for i, (x, h, a) in enumerate(((-.027, .066, -.10), (-.009, .078, -.03), (.009, .083, .02), (.026, .073, .08))): b = c + A(x, .036, 0); m = b + A(a * h * .5, h * .52, .003); e = b + A(a * h, h, .012); d = join(d, np.minimum(cone(Q, b, m, .0103, .0095), cone(Q, m, e, .0098, .0072)), .006)
    t = c + A(.032, -.018, .008); d = join(d, np.minimum(cone(Q, t, t + A(.022, .026, .008), .0125, .0105), cone(Q, t + A(.022, .026, .008), t + A(.027, .058, .008), .0108, .008)), .01); return d
def fist(Q):          # the hand round the staff at STAFF
    c = A(STAFF[0], 1.225, STAFF[1]); d = egg(Q, c + A(.027, 0, -.016), (.026, .043, .035)); d = join(d, cone(Q, (.178, 1.21, .205), c + A(.032, -.004, -.02), .026, .027), .025); V = Q - c
    for i in range(4): y = .031 - i * .0205; k = np.hypot(V[..., 0], V[..., 2]); ring = np.hypot(k - .0245, V[..., 1] - y) - .0112; d = join(d, np.maximum(ring, -V[..., 2] * .35 - .012 + np.minimum(V[..., 0], 0) * .25), .006)
    return join(d, np.minimum(cone(Q, c + A(.03, .03, -.01), c + A(.004, .05, .022), .0125, .0115), cone(Q, c + A(.004, .05, .022), c + A(-.022, .044, .022), .0115, .009)), .008)

HC = A(0, 1.668, .012)
def head(Q):
    q = Q - HC; j = join; mir = q.copy(); mir[..., 0] = np.abs(mir[..., 0]); E = lambda c, r: egg(mir, c, r); K = lambda a, b, r0, r1: cone(mir, a, b, r0, r1)
    d = egg(q, (0, .022, -.004), (.078, .1, .092)); d = j(d, egg(q, (0, -.05, .016), (.061, .062, .068)), .04); d = j(d, E((.037, -.022, .052), (.03, .026, .026)), .03); d = j(d, egg(q, (0, -.097, .058), (.021, .015, .018)), .025)
    d = carve(d, E((.034, .012, .098), (.024, .0125, .017)), .016); d = j(d, K((.010, .029, .086), (.03, .036, .081), .0052, .0055), .012); d = j(d, K((.03, .036, .081), (.058, .026, .058), .0055, .003), .012)
    d = j(d, K((.0, .026, .082), (0, -.018, .1035), .0062, .0105), .012); d = j(d, E((.0105, -.0235, .0955), (.0075, .0065, .009)), .006); d = j(d, E((.0335, .0095, .0715), (.0205, .0125, .0175)), .004); lid = K((.0165, .004, .0875), (.034, .0005, .0895), .0013, .0014); lid = np.minimum(lid, K((.034, .0005, .0895), (.052, .005, .079), .0014, .001)); d = carve(d, lid, .003)
    d = j(d, K((0, -.0475, .0885), (.024, -.0495, .076), .0055, .002), .006); d = j(d, K((0, -.0595, .0868), (.018, -.056, .078), .0066, .002), .006); d = carve(d, K((0, -.0533, .0955), (.027, -.0495, .078), .0011, .0012), .004); d = carve(d, egg(q, (0, -.0365, .099), (.003, .007, .004)), .006); d = carve(d, egg(q, (0, -.0755, .087), (.014, .005, .006)), .012)
    d = j(d, egg(q, (0, .052, .0868), (.0038, .010, .0035)), .003)
    for y in (.041, .066, .075): d = j(d, K((0, y, .0905 - (y - .04) * .28), (.033, y, .0805 - (y - .04) * .3), .0016, .0014), .003) if y != .041 else d
    ear = E((.079, .0, -.004), (.0095, .031, .017)); ear = carve(ear, E((.087, .004, .002), (.005, .018, .009)), .006); ear = j(ear, K((.08, -.028, .002), (.081, -.05, .004), .008, .0085), .01); d = j(d, ear, .01); d = j(d, cone(q, (0, -.17, -.012), (0, -.07, -.012), .055, .05), .03)
    # hair: a cap with combed strands, a coiled bun and locks on the shoulders
    a = np.arctan2(q[..., 0], q[..., 2]); st = .0022 * np.sin(a * 34 + 5 * np.sin(q[..., 1] * 16)); cap = egg(q, (0, .034, -.014), (.0885, .105, .1)) - st; front = .074 + .012 * np.cos(q[..., 0] * 42) ; cap = np.maximum(cap, -np.maximum(np.maximum(q[..., 1] - front, .016 - q[..., 2]), np.abs(q[..., 0]) - .0795)); d = np.minimum(d, cap)
    y = q[..., 1]; tw = .0042 * np.abs(np.sin(y * 78 + a * 1.0 + 1.2 * np.sin(a))) ; bun = j(egg(q, (0, .150, -.012), (.052, .036, .052)), egg(q, (0, .196, -.012), (.041, .038, .041)), .014); bun = j(bun, egg(q, (0, .243, -.010), (.026, .042, .026)), .016) + tw - .002; d = np.minimum(d, bun); d = np.minimum(d, cone(q, (-.0, .122, -.012), (0, .13, -.012), .05, .046))
    return d
def locks(Q):
    d = np.full(Q.shape[:-1], 9.)
    for g in (-1, 1):
        for k, (x, z, w) in enumerate(((.078, -.03, .02), (.066, -.062, .024), (.092, -.05, .016), (.035, -.085, .026), (.0, -.09, .026))): o = .012 * k; d = np.minimum(d, chain(Q, [(g * x, 1.69, z), (g * (x + .012), 1.60, z - .004), (g * (x * 1.35 + .02), 1.51, z - .03), (g * (x * 1.45 + .035 + o * .3), 1.42 + o, -.085 - o * .4), (g * (x * 1.4 + .045), 1.33 + o, -.10), (g * (x * 1.5 + .02), 1.26 + 2 * o, -.105)], [w, w, w * .95, w * .9, w * .7, w * .25], .012))
    x, y, z = np.moveaxis(Q, -1, 0); return d - .0022 * np.sin((x + z * .6) * 420 + 6 * np.sin(y * 22))
def waves(Q):          # the river curling up behind his feet
    d = egg(Q, (0, .0, -.0), (.30, .035, .21))
    for g, s in ((-1, 1.0), (1, .8)):
        for k in range(5): o = (k - 2) * .021; q = 1 - .07 * k; d = join(d, chain(Q, [(g * (.10 + o), -.01, -.11), (g * (.19 + o), .10 * s, -.125), (g * (.235 + o * 1.1), .23 * s, -.12), (g * (.235 + o * 1.25), .36 * s * q, -.10), (g * (.255 + o * 1.5), .46 * s * q, -.085), (g * (.285 + o * 1.4), .52 * s * q, -.08)], [.03, .026, .022, .019, .015, .006], .02), .012)
        c = (g * .175, .085, -.045); V = Q - A(*c); r = np.hypot(V[..., 0], V[..., 1]); d = np.minimum(d, np.maximum(np.abs(((r + .0125 * g * np.arctan2(V[..., 1], V[..., 0]) / PI) % .025) - .0125) - .0085, np.maximum(r - .078, np.abs(V[..., 2]) - .03)))
    return d

STAFF = (.138, .232); SC = 14.45

def mesh(f, lo, hi, h, faces):
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]; D = np.empty([len(a) for a in ax], np.float32)
    for i in range(0, len(ax[0]), 24): D[i:i + 24] = f(np.stack(np.meshgrid(ax[0][i:i + 24], ax[1], ax[2], indexing='ij'), -1))
    D[[0, -1]] = np.maximum(D[[0, -1]], h); D[:, [0, -1]] = np.maximum(D[:, [0, -1]], h); D[:, :, [0, -1]] = np.maximum(D[:, :, [0, -1]], h); v, t, _, _ = marching_cubes(D, 0, spacing=(h,) * 3); v = v + A(*lo); full = len(t)
    if len(t) > faces: v, t = fast_simplification.simplify(v.astype('f4'), t.astype('i4'), 1 - faces / len(t))
    e = h * .5; N = np.stack([f(v + A(*(e * (i == k) for i in range(3)))) - f(v - A(*(e * (i == k) for i in range(3)))) for k in range(3)], -1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); a = v[t]; g = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); flip = (g * N[t].mean(1)).sum(1) < 0; t = np.where(flip[:, None], t[:, ::-1], t); print(f'  {f.__name__}: {full} -> {len(t)}'); return v, t, N

def figure(m):
    g = 'gold'; add = lambda q: m.add(q[0], q[1], g, q[2])
    add(mesh(lambda Q: body(Q), (-.36, -.01, -.2), (.36, 1.62, .3), .0075, 17000)); add(mesh(skirt, (-.26, .34, -.2), (.26, 1.06, .24), .005, 15000)); add(mesh(head, HC + A(-.105, -.13, -.13), HC + A(.105, .30, .125), .0024, 17000)); add(mesh(locks, (-.26, 1.2, -.19), (.26, 1.74, .02), .0055, 7000)); add(mesh(palm, (-.35, 1.22, .15), (-.18, 1.46, .27), .0028, 4500)); add(mesh(fist, (.09, 1.15, .17), (.23, 1.31, .28), .0028, 4500)); add(mesh(waves, (-.42, -.012, -.25), (.42, .56, .24), .0075, 9000))
    X, Z = STAFF; m.lathe(X, Z, [(.012, .0), (.026, .012), (.03, .03), (.02, .055), (.012, .062), (.022, .072), (.022, .08), (.0125, .09), (.0115, 2.0), (.02, 2.005), (.024, 2.02), (.014, 2.035), (.02, 2.05), (.012, 2.06)], g, 12)
    m.tube([(X - .058, 2.21, Z), (X - .062, 2.15, Z), (X - .05, 2.09, Z), (X, 2.065, Z), (X + .05, 2.09, Z), (X + .062, 2.15, Z), (X + .058, 2.21, Z)], [.003, .010, .011, .013, .011, .010, .003], g, 8); c = [(0, 2.29), (.017, 2.19), (.009, 2.06), (-.009, 2.06), (-.017, 2.19)]; [m.add([(X + c[0][0], c[0][1], Z), *[(X + q[0], q[1], Z) for q in c[1:]], (X, 2.17, Z + s * .009)], [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)][:: 1] if s < 0 else [(1, 0, 5), (2, 1, 5), (3, 2, 5), (4, 3, 5), (0, 4, 5)], g) for s in (-1, 1)]
    # the damaru (small drum) tied to the staff, with its cloth
    for s in (-1, 1): m.lathe(X + .055, Z - .01, [(.012, .955), (.036, .955 + s * .042)][::s], g, 14); m.lathe(X + .055, Z - .01, [(.038, .955 + s * .042 - .004), (.04, .955 + s * .042), (.038, .955 + s * .042 + .004), (.002, .955 + s * .042 + s * .004)][:4 if s > 0 else 3], g, 14)
    m.tube([(X, 1.06, Z), (X + .03, 1.03, Z), (X + .055, .97, Z - .01)], .005, g, 6); m.tube([(X + .005, 1.90, Z), (X + .045, 1.86, Z - .03), (X + .06, 1.76, Z - .06), (X + .035, 1.66, Z - .10), (X + .055, 1.56, Z - .15)], [.012, .024, .03, .026, .008], g, 10, flat=.35)
    # the cobra: round the neck, over the shoulder, hood up beside the face
    co = [(.10, 1.31, .125), (.085, 1.37, .13), (.105, 1.44, .09), (.10, 1.51, .02), (.03, 1.545, -.07), (-.06, 1.535, -.065), (-.105, 1.50, .01), (-.08, 1.455, .085), (-.01, 1.435, .115), (.045, 1.455, .105), (.07, 1.49, .075), (.055, 1.535, .055), (-.03, 1.55, .06), (-.10, 1.535, .04), (-.15, 1.525, .03), (-.165, 1.56, .035), (-.135, 1.60, .045), (-.14, 1.65, .05)]; m.tube(co, [.004, .009, .012, .014, .015, .015, .015, .0155, .0155, .0155, .0155, .0155, .0155, .016, .0165, .017, .018, .017], g, 8, 5)
    add(mesh(lambda Q: np.minimum(join(egg(Q, (-.142, 1.69, .05), (.042, .058, .0105)), egg(Q, (-.142, 1.737, .064), (.015, .013, .026)), .014), egg(Q, (-.142, 1.688, .058), (.02, .036, .007))) - .0008 * np.sin(Q[..., 1] * 500), (-.2, 1.62, .025), (-.085, 1.765, .1), .003, 1800))
    # beads, ornaments, sash, crescent moon
    def beads(P, r, n, rest=None):
        P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for t in np.linspace(0, L[-1], n):
            b = [np.interp(t, L, P[:, i]) for i in range(3)]
            if b[2] > .02:          # lay it on the skin
                z = np.linspace(.22, -.05, 271); d = body(np.stack([np.full(271, b[0]), np.full(271, b[1]), z], -1)); h = np.argmax(d < r * .55); b[2] = z[h] if d[h] < r * .55 else b[2]
            m.ball(b, r, g, 5)
    drop = lambda w, y, z, n=30: [(w * math.sin(a), 1.505 - (1.505 - y) * (math.cos(a) * .5 + .5) ** .8 if abs(a) < PI / 2 * 1.25 else 1.52, z * max(.1, math.cos(a * .62))) for a in np.linspace(-PI * .62, PI * .62, n)]
    beads(drop(.088, 1.215, .128), .0085, 46); beads(drop(.075, 1.345, .134), .007, 34); beads([(0, 1.197, .1), (.0005, 1.1971, .1)], .015, 1)
    for s in (-1, 1):
        a = A(s * .238, 1.345, -.008); m.tube([a + A(math.cos(t) * .058, math.sin(t) * .016 * -s, math.sin(t) * .06) for t in np.linspace(0, 2 * PI, 13)], .0085, g, 6, 2); m.tube([a + A(s * .055, -.01, .02), a + A(s * .075, .02, .02), a + A(s * .088, .05, .012), a + A(s * .078, .066, .008)], [.011, .011, .007, .002], g, 6, 4)
        w = A(-.279, 1.24, .178) if s < 0 else A(.196, 1.198, .185); [m.tube([w + A(math.cos(t) * .031, o + math.sin(t) * (.02 if s > 0 else .024), -o + math.sin(t) * (-.022 if s < 0 else -.012)) for t in np.linspace(0, 2 * PI, 11)], .006, g, 6, 2) for o in (-.007, .006)]
        n = A(-.088, .1, -.01) if s < 0 else A(.112, .1, .022); m.tube([n + A(math.cos(t) * .039, 0, math.sin(t) * .041) for t in np.linspace(0, 2 * PI, 11)], .0075, g, 6, 2); e = HC + A(s * .083, -.068, .006); m.tube([e + A(0, math.cos(t) * .017, math.sin(t) * .017) for t in np.linspace(0, 2 * PI, 11)], .0045, g, 6, 2)
    for k in range(3): m.tube([(math.sin(t) * (.157 + .004 * k), 1.055 - k * .021 + .007 * math.sin(t * 2 + k), math.cos(t) * (.12 + .003 * k) + .004) for t in np.linspace(0, 2 * PI, 21)], .0145, g, 7, 2)
    for x, y, w in ((-.045, .70, .02), (-.015, .62, .024), (-.075, .78, .016)): m.tube([(x * .3, 1.045, .125), (x * .6, .98, .152), (x * .9, .87, .163), (x, y + .05, .178), (x * 1.15, y, .178)], [.012, w * .8, w, w * 1.15, w * .9], g, 9, 4, flat=.4)
    m.ball((-.012, 1.045, .135), .024, g, 6); mo = Point(0, 0).buffer(.038, 10).difference(Point(.010, .013).buffer(.0345, 10))
    with m.at(-.058, HC[1] + .148, .028): m.slab(mo, -.005, .005, g, True)
    m.tube([(-.05, HC[1] + .115, .03), (-.066, HC[1] + .135, .028)], .006, g, 6); m.tube([HC + A(0, .118, .03), HC + A(0, .125, .05), HC + A(-.02, .16, .046), HC + A(-.015, .2, .035)], [.008, .008, .006, .003], g, 6)

def shiva():
    m = Kit('shiva'); S = m.skin; S('gold', 'metal', '#c2923f'); S('red', 'stone', '#b4573b'); S('trim', 'smooth', '#a34a32'); S('cream', 'smooth', '#cdb592'); S('carved', 'carved', '#d9b061'); S('deck', 'stone', '#b9a07e'); m.solid(-4.8, -4.8, 4.8, 4.8, 30); base = 5.6
    with m.at(0, base - .02, .2, 0, SC): figure(m)
    oct2 = lambda w, c: [(-w / 2 + c, w / 2), (w / 2 - c, w / 2), (w / 2, w / 2 - c), (w / 2, -w / 2 + c), (w / 2 - c, -w / 2), (-w / 2 + c, -w / 2), (-w / 2, -w / 2 + c), (-w / 2, w / 2 - c)]
    lo, hi = oct2(10.2, 1.9), rect(8.0, 8.0); m.ring(lo, [(.12, 1.2), (.12, 1.42), (0, 1.5), (0, 3.45), (.16, 3.5), (.16, 3.72), (-.2, 3.74)], 'red', 'trim'); m.ring(hi, [(.1, 3.7), (.1, 3.9), (0, 3.95), (0, 5.3), (.14, 5.36), (.14, 5.58), (-1, 5.6)], 'red', 'trim')
    for i, L in m.edges(lo):          # carved gold panels between small columns
        w = L - .9 if L > 4 else L - .7; o = affinity.translate(outline('cusped', min(w, 2.6), 1.62), 0, 1.6)
        for x in ((-w * .27, w * .27) if L > 4 else (0,)): q = affinity.translate(outline('cusped', 1.9 if L > 4 else 1.6, 1.66), x, 1.62); m.slab(q, 0, .12, 'carved'); m.slab(q.buffer(.12, join_style='mitre', mitre_limit=1.6).difference(q), 0, .22, 'trim')
        for g in (-1, 1): m.column(g * (L / 2 - .2), .1, 1.5, 1.95, .1, 'cream', 8)
    # the platform on posts in the water, its railing and the steps
    R = 9.6; P = ngon(16, R); m.ring(P, [(-1.2, .35), (-.1, .4), (-.1, .62), (.12, .7), (.12, 1.0), (0, 1.08), (0, 1.2), (-4, 1.21)], 'trim', 'deck', 'deck')
    for i in range(16):
        a = 2 * PI * (i + .5) / 16; m.lathe(math.sin(a) * 8.7, math.cos(a) * 8.7, [(.42, -3.5), (.42, .1), (.62, .25), (.62, .42)], 'cream', 10)
    for i, L in m.faces(16, R - .15):
        if abs((i + .5) * 22.5 - 360) < 20: continue
        with m.at(0, 0, 0): m.balustrade(L, 1.2, .95, 'cream', .4, posts=9)
    for k in range(6): m.box(0, -.35 + k * .26, 11.6 - k * .34, 4.2, .26, .5 if k < 5 else 2.2, 'deck')
    for i in range(8):          # stone lamps standing in the water
        a = 2 * PI * (i + .5) / 8; x, z = math.sin(a) * 14.5, math.cos(a) * 14.5; m.lathe(x, z, [(.4, -3.5), (.34, .5), (1.0, .62), (1.0, .74), (.32, .86), (.28, 1.7), (.75, 1.8), (.75, 1.9), (.26, 2.0), (.24, 2.6), (.3, 2.65), (.85, 3.0), (.9, 3.12), (.8, 3.1), (.05, 2.9)], 'cream', 12)
    return m
