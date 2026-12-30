"""The carved wooden window (zarokha) and the wooden verandah on old houses: modelled with the kit, then drawn straight from the front into public/tex/parts.webp.
The plaster and metal in that picture come from tools/blender/prep_parts.py; the roof tiles are the shared ones. Run it like build.py."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
kit.CLOSE = True
import cv2, trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
rd = lambda n: cv2.imread(f'public/tex/{n}.webp').astype(np.float32) / 255; TEX = {k: rd('b_' + k) for k in ('smooth', 'carved', 'stone')}

def draw(m, w, h, W, H, rays=40):          # looks along -z at the rectangle w x h standing on (0, 0)
    P, N, U, C, I, T = [], [], [], [], [], []; base = 0; names = []
    for (mat, _), L in m.parts.items():
        names.append(mat)
        for p, n, u, c, i in L: P.append(p); N.append(n); U.append(u); C.append(c); I.append(i + base); T.append(np.full(len(i), len(names) - 1)); base += len(p)
    P, N, U, C, I, T = map(np.concatenate, (P, N, U, C, I, T)); ray = RayMeshIntersector(trimesh.Trimesh(P, I, process=False)); k = 2; W *= k; H *= k
    x = (np.arange(W) + .5) / W * w - w / 2; y = h - (np.arange(H) + .5) / H * h; O = np.stack([*np.meshgrid(x, y), np.full((H, W), 6.)], -1).reshape(-1, 3); D = np.tile([0, 0, -1.], (len(O), 1)); loc, r, t = ray.intersects_location(O, D, multiple_hits=False); v = I[t]; e0, e1, q = P[v[:, 1]] - P[v[:, 0]], P[v[:, 2]] - P[v[:, 0]], loc - P[v[:, 0]]; dot = lambda a, b: (a * b).sum(1); a, b, c = dot(e0, e0), dot(e0, e1), dot(e1, e1); d, e = dot(q, e0), dot(q, e1); den = a * c - b * b + 1e-12; f = (c * d - b * e) / den; g = (a * e - b * d) / den; bar = np.stack([1 - f - g, f, g], 1)[..., None]
    n = (N[v] * bar).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); u = (U[v] * bar).sum(1); col = (C[v] * bar).sum(1); mt = T[t]; tone = np.ones(len(r)); z = loc
    for i, nm in enumerate(names):
        s = mt == i; im = TEX.get(nm)
        if im is not None: px = im[(-u[s, 1] % 1 * 1023).astype(int), (u[s, 0] % 1 * 1023).astype(int)].mean(1); tone[s] = (px / im.mean()) ** 1.4
    grain = .86 + .14 * np.sin(z[:, 0] * 90 + 3 * np.sin(z[:, 1] * 2.3 + z[:, 0] * 11)) * np.sin(z[:, 0] * 37 + z[:, 1] * 1.7); gi = np.arange(rays) + .5; ph = PI * (1 + 5 ** .5) * gi; ct = np.sqrt(1 - gi / rays); ao = np.zeros(len(r)); tt = np.cross(n, np.where(np.abs(n[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]])); tt /= np.linalg.norm(tt, axis=1, keepdims=True); bb = np.cross(n, tt); start = loc + n * .004; rng = np.random.default_rng(2).random(len(r)) * 6.28
    for j in range(rays):
        s = math.sqrt(1 - ct[j] ** 2); q = tt * (np.cos(ph[j] + rng) * s)[:, None] + bb * (np.sin(ph[j] + rng) * s)[:, None] + n * ct[j]; ao += ~ray.intersects_any(start, q)
    ao = (ao / rays) ** .8; sun = np.array([-.35, .62, .7]); sun /= np.linalg.norm(sun); lit = np.clip(n @ sun, 0, 1) * ~ray.intersects_any(start, np.tile(sun, (len(r), 1))); L = .16 + .85 * ao + .42 * lit; out = np.zeros((H * W, 3)); lit = col * (tone * grain * L)[:, None]; out[r] = np.where(lit < .0031308, lit * 12.92, 1.055 * np.clip(lit, 1e-6, 1) ** (1 / 2.4) - .055)
    return cv2.resize((np.clip(out.reshape(H, W, 3), 0, 1)[..., ::-1] * 255).astype(np.uint8), (W // k, H // k), interpolation=cv2.INTER_AREA)

def new(): m = Kit('parts'); S = m.skin; S('teak', 'smooth', '#68442b'); S('light', 'smooth', '#7f5533'); S('carved', 'carved', '#7b5334'); S('shut', 'smooth', '#5e7f73'); S('dark', 'smooth', '#1b1410'); S('wall', 'smooth', '#cdb792'); S('cream', 'smooth', '#d9c6a0'); return m

def zarokha():
    m = new(); w, h = 2.7, 2.7; m.box(0, -.5, -.4, w + 1, h + 1, .1, 'dark'); m.box(0, 0, .02, w + .4, .2, .3, 'teak'); m.slab(rect2(-1.4, .2, 1.4, .62), 0, .1, 'carved'); m.box(0, .62, .1, w + .2, .1, .34, 'light')
    m.wall(w, 1.6, 'teak', [Open(x, .72, .98, 1.44, 'cusped', .26, 'dark', .07, .05, 'light', sill=False) for x in (-.62, .62)], y=.72); m.box(0, .72, -.12, 2.4, .02, .2, 'teak')
    for x in (-.62, .62):
        for g in (-1, 1):
            with m.at(x + g * .25, .72, -.14): m.slab(rect2(-.235, 0, .235, 1.44), 0, .04, 'shut'); [m.slab(rect2(-.17, a, .17, b).difference(rect2(-.13, a + .04, .13, b - .04)), .04, .065, 'shut') for a, b in ((.07, .5), (.56, .98), (1.04, 1.36))]; [m.slab(rect2(-.11, a, .11, b), .04, .06, 'shut') for a, b in ((.13, .44), (.62, .92))]
        with m.at(x, .72, .0): [m.lathe(-.42 + k * .105, .05, [(.022, 0), (.034, .05), (.016, .09), (.036, .2), (.016, .3), (.03, .34)], 'light', 10, crease=70) for k in range(9)]; m.box(0, .34, .05, .98, .055, .1, 'light')
    for x in (-1.24, 0, 1.24): m.column(x, .13, .72, 1.6, .078, 'light', 14)
    m.slab(rect2(-1.4, 2.32, 1.4, 2.62), 0, .16, 'carved'); m.box(0, 2.6, .14, w + .3, .14, .42, 'light')
    for k in range(9): m.slab(affinity.translate(Point(0, 0).buffer(.07, 8), -1.2 + k * .3, 2.27), .02, .12, 'light')
    return m, w, h

def verandah():
    m = new(); w, h = 3.4, 3.2
    with m.at(0, 0, -1.1): m.wall(w + 1, h + 1, 'wall', [Open(0, 0, 1.05, 2.25, 'flat', .12, 'door', .13, .05, 'light', 'shut', bars=(2, 3)), Open(-1.2, .95, .75, 1.15, 'flat', .12, 'window', .1, .05, 'light', 'shut', bars=(2, 3), pane='dark'), Open(1.2, .95, .75, 1.15, 'flat', .12, 'window', .1, .05, 'light', 'shut', bars=(2, 3), pane='dark')], y=-.0)
    m.box(0, -.02, -.5, w + 1, .06, 1.3, 'teak'); m.box(0, h - .16, -.5, w + 1, .5, 1.4, 'teak')
    for x in (-1.7, -.567, .567, 1.7):
        m.column(x, 0, .02, 2.55, .088, 'light', 14)
        with m.at(x):
            for g in (-1, 1): m.slab(Polygon([(0, 2.2), (g * .10, 2.22), (g * .16, 2.36), (g * .3, 2.42), (g * .42, 2.56), (g * .42, 2.66), (0, 2.66)]) if g > 0 else Polygon([(0, 2.2), (0, 2.66), (-.42, 2.66), (-.42, 2.56), (-.3, 2.42), (-.16, 2.36), (-.10, 2.22)]), -.05, .05, 'light')
    m.box(0, 2.57, 0, w + .4, .13, .24, 'light'); m.slab(rect2(-1.8, 2.7, 1.8, 3.02), -.1, .1, 'carved'); m.box(0, 3.02, .05, w + .4, .12, .4, 'light')
    for a in (-1.7, -.567, .567): m.box(a + .567, .86, 0, 1.0, .07, .13, 'light'); m.box(a + .567, .1, 0, 1.0, .06, .1, 'light'); [m.lathe(a + .15 + k * .119, 0, [(.02, .16), (.036, .24), (.017, .3), (.04, .5), (.017, .7), (.032, .78), (.02, .86)], 'light', 10, crease=70) for k in range(8)]
    return m, w, h

A = cv2.imread(sys.argv[1] if len(sys.argv) > 1 else 'public/tex/parts.webp'); A[:512, 512:] = draw(*zarokha(), 512, 512); A[512:, :512] = draw(*verandah(), 512, 512); t = cv2.imread('public/tex/b_tiles.webp'); A[768:, 768:] = cv2.resize(t[:420, :420], (256, 256), interpolation=cv2.INTER_AREA); cv2.imwrite('public/tex/parts.webp', A, [cv2.IMWRITE_WEBP_QUALITY, 86])
