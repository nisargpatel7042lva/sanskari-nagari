# More landmarks, built from plain shapes with the photos as reference: blender -b -P landmarks2.py -- <work dir> <out.glb> <name>
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photomodel import Model
A = sys.argv[sys.argv.index('--') + 1:]; T, OUT, NAME = A[:3]; m = Model(NAME); PI = math.pi; tex = lambda n, r=0.92: m.image(f'{T}/tex/{n}.png', rough=r)
def frame(x, y, a): c, s = math.cos(a), math.sin(a); return lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)     # u along the wall, -v towards the viewer
def quad(F, a, b, c, d, mat, uv=None, smooth=False): p = [F(*q) for q in (a, b, c, d)]; m.face(p, uv or [(0, 0)] * 4, mat, smooth)
def wall(F, u0, u1, z0, z1, mat, v=0): quad(F, (u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1), mat, [(u0 / 4, z0 / 4), (u1 / 4, z0 / 4), (u1 / 4, z1 / 4), (u0 / 4, z1 / 4)])
def arcade(F, u0, u1, z0, h, n, mat, trim, back, depth=0.7, ow=0.62, spring=0.5, rise=0.34, sill=0.0, pointed=True, band=0.16, k=10, sash=None):
    # a wall with real openings: n bays between u0 and u1
    B = (u1 - u0) / n; hw = B * ow / 2; zs = z0 + h * spring; up = h * rise; top = z0 + h; zb = z0 + h * sill
    f = (lambda t: up * max(0, 1 - abs(t) ** 1.75) ** 0.68) if pointed else (lambda t: up * math.sqrt(max(0, 1 - t * t)))
    for i in range(n):
        c = u0 + B * (i + .5); wall(F, c - B / 2, c - hw, z0, top, mat); wall(F, c + hw, c + B / 2, z0, top, mat)
        if sill: wall(F, c - hw, c + hw, z0, zb, trim, -0.04); quad(F, (c - hw, -0.04, zb), (c + hw, -0.04, zb), (c + hw, depth, zb), (c - hw, depth, zb), trim)
        for q in range(k):
            t0, t1 = -1 + 2 * q / k, -1 + 2 * (q + 1) / k; a, b = c + t0 * hw, c + t1 * hw; za, zc = zs + f(t0), zs + f(t1)
            quad(F, (a, 0, za), (b, 0, zc), (b, 0, top), (a, 0, top), mat, [(a / 4, za / 4), (b / 4, zc / 4), (b / 4, top / 4), (a / 4, top / 4)]); quad(F, (a, 0, za), (a, depth, za), (b, depth, zc), (b, 0, zc), trim)
            if band: r = lambda t, z: (c + t * (hw + band), -0.07, z + band * (1.1 - .5 * abs(t))); p0, p1 = r(t0, za), r(t1, zc); quad(F, (a, -0.07, za), (b, -0.07, zc), p1, p0, trim); quad(F, p0, p1, (p1[0], 0, p1[2]), (p0[0], 0, p0[2]), trim)
        for sg in (-1, 1):
            u = c + sg * hw; p = [(u, 0, zb), (u, depth, zb), (u, depth, zs), (u, 0, zs)]; quad(F, *(p if sg < 0 else p[::-1]), trim)
            if band: b0, b1 = sorted((u, u + sg * band)); quad(F, (b0, -0.07, zb), (b1, -0.07, zb), (b1, -0.07, zs), (b0, -0.07, zs), trim)
        quad(F, (c - hw, depth, zb), (c + hw, depth, zb), (c + hw, depth, zs + up), (c - hw, depth, zs + up), back)
        if sash is not None:
            for w in (-.33, .33): x, y, _ = F(c + w * hw, depth - .05, 0); m.box(x, y, zb, .09, .09, h * (spring + rise * .8) - (zb - z0), sash)
            x, y, _ = F(c, depth - .05, 0); d = F(1, 0, 0); e = F(0, 0, 0); m.box(x, y, zs - .1, hw * 2, .1, .12, sash, ang=math.atan2(d[1] - e[1], d[0] - e[0]))
def block(x, y, w, d, z, h, mat, trim, back, bays, ang=0, cap=None, solid=True, sides=(0, 1, 2, 3), **o):    # a box whose walls are arcades
    c, s = math.cos(ang), math.sin(ang)
    for i in range(4):
        L, D = (w, d) if i % 2 == 0 else (d, w); a = ang + i * PI / 2; F = frame(x + math.sin(a) * D / 2, y - math.cos(a) * D / 2, a)
        if i in sides: arcade(F, -L / 2, L / 2, z, h, max(1, round(L / bays)), mat, trim, back, **o)
        else: wall(F, -L / 2, L / 2, z, z + h, mat)
    m.box(x, y, z + h, w + .5, d + .5, .3, trim, ang=ang)
    if cap: m.box(x, y, z + h + .3, w, d, cap, mat, top=trim, ang=ang); m.box(x, y, z + h + .3 + cap, w + .25, d + .25, .14, trim, ang=ang)
def solid(x, y, w, d, top): m.solid.append([x - w / 2, -y - d / 2, x + w / 2, -y + d / 2, top])
def dome(x, y, z, r, mat, trim, tall=1.0, n=28, finial=None, rib=0.0, neck=.06):
    m.spin(x, y, [(r * 1.08, z), (r * 1.1, z + r * .08), (r * .97, z + r * .12)], trim, n); p = [(math.cos(t) * r * (1 + neck * math.sin(2 * t)) + .001, z + r * .12 + math.sin(t) ** 1.08 * r * tall) for t in [i / 12 * PI / 2 for i in range(13)]]; m.spin(x, y, p, mat, n, (0, 0, 1, 1, 6), rib=rib)
    q = z + r * .12 + r * tall; g = finial if finial is not None else trim; m.spin(x, y, [(r * .11, q - .05), (r * .15, q + r * .08), (r * .03, q + r * .16), (r * .08, q + r * .25), (r * .02, q + r * .32), (.01, q + r * .6)], g, 10)
def kiosk(x, y, z, r, mat, dm, h=1.6, n=8):
    for i in range(n): a = 2 * PI * (i + .5) / n; m.spin(x + math.sin(a) * r * .9, y - math.cos(a) * r * .9, [(r * .1, z), (r * .1, z + h * r)], mat, 6)
    m.spin(x, y, [(0.01, z + h * r), (r * 1.4, z + h * r), (r * 1.35, z + h * r + r * .12), (.01, z + h * r + r * .2)], mat, 16); dome(x, y, z + h * r + r * .1, r, dm, mat, n=16)

def arts():   # Faculty of Arts, MS University: brick, pointed arches, and one of the biggest domes in India
    br = tex('brick'); dm = tex('dome'); tr = tex('trim'); dk = m.colour('shade', (46, 38, 36)); wd = m.colour('sash', (92, 120, 96)); hole = m.colour('hole', (40, 40, 44))
    m.box(0, 0, 0, 38, 36, 1.2, tr); m.box(0, -20, 0, 16, 6, .8, tr); m.box(0, -22, 0, 18, 6, .4, tr)
    block(0, 1, 30, 30, 1.2, 14.4, br, tr, dk, 6, cap=1.4, spring=.5, rise=.3, sill=.12, sash=wd); solid(0, 1, 30, 30, 16)
    F = frame(0, -18.2, 0); arcade(F, -11, 11, 1.2, 14.4, 3, br, tr, dk, depth=4.0, ow=.74, spring=.52, rise=.33, band=.42, k=16); m.box(0, -16, 15.6, 23, 5.4, .5, tr); m.box(0, -16, 16.1, 22, 4.6, 1.1, br, top=tr)
    for u in (-11, -3.67, 3.67, 11): m.spin(u, -18.7, [(.75, 1.2), (.75, 2.2), (.5, 2.4), (.46, 8.2), (.85, 8.9), (.85, 9.2)], tr, 12)
    for k in range(3): m.spin((k - 1) * 7.33, -18.35, [(.5, 17.2), (.6, 17.5), (.2, 18.2), (.01, 19)], tr, 8)
    for g in (-1, 1):
        for y in (-13.5, 15.5):
            block(g * 16, y, 8.4, 8.4, 0, 9.4, br, tr, dk, 8.4, ow=.34, spring=.42, rise=.2, sill=.2, band=.3, sash=wd); block(g * 16, y, 8.4, 8.4, 9.7, 8.2, br, tr, dk, 8.4, ow=.56, spring=.4, rise=.4, sill=.12, band=.5, k=14, sash=wd); m.spin(g * 16, y, [(4.2, 18.2), (4.2, 19.4)], br, 8, rot=PI / 8, smooth=False); dome(g * 16, y, 19.4, 4.05, dm, tr, 1.02); solid(g * 16, y, 8.4, 8.4, 18)
            for i in range(4): a = i * PI / 2 + PI / 4; m.spin(g * 16 + math.sin(a) * 5.3, y - math.cos(a) * 5.3, [(.55, 17.9), (.55, 19.3), (.75, 19.4), (.5, 20), (.01, 20.8)], tr, 8)
        dome(g * 8.6, -13, 16.8, 3.0, dm, tr)
        for (cx, w) in ((g * 33.5, 26), (g * 52, 11)):
            y = 6 if w > 20 else 0; d = 13 if w > 20 else 30
            for z, h in ((0, 5.6), (5.9, 5.2)): block(cx, y, w, d, z, h, br, tr, dk, 3.7, cap=1.2 if z else None, ow=.62, spring=.42 if not z else .6, rise=.36 if not z else .12, sill=0 if not z else .24, pointed=not z, k=8)
            solid(cx, y, w, d, 12.5)
        x = g * 47; block(x, -15.5, 5.4, 5.4, 0, 12, br, tr, dk, 5.4, ow=.36, spring=.55, rise=.22, sill=.1, sash=wd); block(x, -15.5, 5.0, 5.0, 12.3, 6, br, tr, dk, 5, ow=.5, spring=.4, rise=.36, sill=.1); dome(x, -15.5, 18.6, 2.5, dm, tr); solid(x, -15.5, 5.4, 5.4, 18)
    m.spin(0, 1, [(12.8, 17), (12.8, 18.2), (12.3, 18.4), (11.8, 20.6), (12.2, 20.8), (11.6, 21.2)], tr, 40); r = 11.2; prof = [(r * math.cos(t) * (1 + .07 * math.sin(2 * t)) + .001, 21.2 + math.sin(t) ** 1.05 * 13.4) for t in [i / 16 * PI / 2 for i in range(17)]]; m.spin(0, 1, prof, dm, 48, (0, 0, 1, 1, 8))
    for ring, (t, n, q) in enumerate(((.2, 16, .62), (.42, 16, .45))):
        R = r * math.cos(t) * (1 + .07 * math.sin(2 * t)); z = 21.2 + math.sin(t) ** 1.05 * 13.4
        for i in range(n):
            a = 2 * PI * (i + ring * .5) / n; nx, ny = math.sin(a) * math.cos(t), -math.cos(a) * math.cos(t); nz = math.sin(t) * .8; o = (math.sin(a) * (R + .03), 1 - math.cos(a) * (R + .03), z); ux, uy = math.cos(a), math.sin(a); vx, vy, vz = -math.sin(a) * nz, math.cos(a) * nz, math.cos(t)
            P = lambda w, e, h=.06: (o[0] + ux * math.cos(w) * e + vx * math.sin(w) * e + nx * h, o[1] + uy * math.cos(w) * e + vy * math.sin(w) * e + ny * h, o[2] + vz * math.sin(w) * e + nz * h)
            m.face([P(2 * PI * j / 12, q, .07) for j in range(12)], [(0, 0)] * 12, hole)
            for j in range(12): w0, w1 = 2 * PI * j / 12, 2 * PI * (j + 1) / 12; m.face([P(w0, q * 1.35, .02), P(w1, q * 1.35, .02), P(w1, q, .16), P(w0, q, .16)], [(0, 0)] * 4, tr)
    m.spin(0, 1, [(1.6, 34.3), (1.9, 34.7), (1.0, 35.2), (.35, 35.6), (.75, 36.3), (.2, 36.9), (.45, 37.5), (.08, 38), (.02, 40)], tr, 14)

def market():   # Khanderao Market: two ribbed towers round a great arch, with long arcades
    oc = tex('ochre'); tr = tex('whiteplaster'); dm = tex('dome'); dk = m.colour('shade', (52, 40, 32)); wd = m.colour('sash', (60, 92, 76)); face = m.colour('clock', (244, 240, 228)); ink = m.colour('ink', (30, 26, 26)); st = m.colour('statue', (238, 236, 230))
    for g in (-1, 1):
        x = g * 20.5
        for z, h in ((0, 5.0), (5.3, 4.4)): block(x, 1.5, 24, 12, z, h, oc, tr, dk, 3.4, cap=1.0 if z else None, ow=.6, spring=.5, rise=.34, sill=0 if not z else .2, pointed=False, sash=wd if z else None, k=8)
        solid(x, 1.5, 24, 12, 11); x = g * 34; block(x, 1, 5.5, 14, 0, 11.6, oc, tr, dk, 5, ow=.36, spring=.6, rise=.16, sill=.12, pointed=False, cap=.8, sash=wd); kiosk(x, -3, 12.8, 1.9, tr, dm); solid(x, 1, 5.5, 14, 12)
        x = g * 6.8; rot = PI / 8; R = 3.5
        for z, h, r in ((0, 6, 3.7), (6, 5.6, 3.5), (11.6, 5, 3.3)):
            m.spin(x, -4.2, [(r, z), (r, z + h - .3)], oc, 8, (0, 0, 5, h / 4), rot=rot, smooth=False); m.spin(x, -4.2, [(r, z + h - .3), (r + .4, z + h - .15), (r + .4, z + h), (r - .1, z + h + .02)], tr, 8, rot=rot, smooth=False)
            for i in (-1, 0, 1): a = i * PI / 4; f = r * math.cos(PI / 8); F = frame(x + math.sin(a) * (f + .02), -4.2 - math.cos(a) * (f + .02), a); arcade(F, -r * .36, r * .36, z + .7, h - 1.4, 1, oc, tr, dk, depth=.05, ow=.62, spring=.55, rise=.3, pointed=False, band=.14, k=8)
        for i in range(8): a = 2 * PI * i / 8 + rot; m.spin(x + math.sin(a) * 2.5, -4.2 - math.cos(a) * 2.5, [(.26, 16.6), (.26, 19)], tr, 6)
        m.spin(x, -4.2, [(3.3, 19), (3.4, 19.2), (2.7, 19.4)], tr, 16); m.spin(x, -4.2, [(2.75, 19.4), (2.8, 20.4), (2.6, 21.8), (2.1, 23.6), (1.4, 25.2), (.75, 26.2), (.9, 26.5), (.5, 26.9), (.12, 27.3), (.3, 27.7), (.01, 28.6)], dm, 16, rib=.07)
        for i in range(8): a = 2 * PI * i / 8; m.spin(x + math.sin(a) * 2.75, -4.2 - math.cos(a) * 2.75, [(.4, 19.4), (.45, 20.2), (.3, 21), (.01, 21.8)], dm, 6)
        solid(x, 4.2 - 8.4, 7, 7, 17)
    F = frame(0, -5.2, 0); arcade(F, -4.2, 4.2, 0, 13.4, 1, oc, tr, dk, depth=9, ow=.8, spring=.5, rise=.27, pointed=False, band=.5, k=20); m.box(0, -1, 13.4, 8.6, 9, .4, tr); m.spin(0, -5.6, [(.01, 13.4)], tr, 4)
    for i in range(16):   # the half round top with the clock
        a, b = PI * i / 16, PI * (i + 1) / 16; r = 3.9; quad(F, (0, -.05, 13.8), (r * math.cos(a), -.05, 13.8 + r * math.sin(a)), (r * math.cos(b), -.05, 13.8 + r * math.sin(b)), (0, -.05, 13.8), oc); quad(F, (r * math.cos(a), -.05, 13.8 + r * math.sin(a)), (r * math.cos(a), 1.2, 13.8 + r * math.sin(a)), (r * math.cos(b), 1.2, 13.8 + r * math.sin(b)), (r * math.cos(b), -.05, 13.8 + r * math.sin(b)), tr); quad(F, (r * math.cos(b), 1.2, 13.8 + r * math.sin(b)), (r * math.cos(a), 1.2, 13.8 + r * math.sin(a)), (0, 1.2, 13.8), (0, 1.2, 13.8), oc)
    c = lambda q, r, v, z=15.6: (r * math.sin(q), v, z + r * math.cos(q)); m.face([F(*c(-2 * PI * i / 24, 1.25, -.2)) for i in range(24)], [(0, 0)] * 24, face)
    for i in range(24): a, b = 2 * PI * i / 24, 2 * PI * (i + 1) / 24; quad(F, c(b, 1.25, -.25), c(b, 1.5, -.12), c(a, 1.5, -.12), c(a, 1.25, -.25), tr)
    for a, l, w in ((.9, .7, .1), (-1.1, 1.0, .07)): quad(F, (-w * math.cos(a), -.23, 15.6 + w * math.sin(a)), (w * math.cos(a), -.23, 15.6 - w * math.sin(a)), (math.sin(a) * l, -.23, 15.6 + math.cos(a) * l), (math.sin(a) * l, -.23, 15.6 + math.cos(a) * l), ink)
    m.box(0, -14, 0, 4, 4, .5, tr); m.box(0, -14, .5, 2.4, 2.4, 2.6, tr); m.box(0, -14, 3.1, 2.8, 2.8, .25, tr); m.spin(0, -14, [(.7, 3.35), (.62, 3.6), (.42, 4.5), (.46, 5.1), (.5, 5.5), (.2, 5.72), (.17, 5.8)], st, 14); m.spin(0, -14, [(.1, 5.75), (.24, 5.95), (.24, 6.1), (.3, 6.2), (.26, 6.42), (.02, 6.6)], st, 12)
    for g in (-1, 1): m.spin(g * .5, -14.05, [(.13, 4.5), (.16, 5.4), (.02, 5.55)], st, 8)
    solid(0, -14, 2.8, 2.8, 6)

def church():   # Centenary Methodist Church, the Red Church of Fatehgunj
    rd = tex('red'); tr = m.colour('cream', (240, 226, 190)); dk = m.colour('glass', (44, 50, 66), .3); rf = m.colour('roof', (120, 52, 44)); dr = m.colour('door', (112, 66, 40)); O = dict(ow=.42, spring=.45, rise=.26, sill=.2, band=.18)
    def gable(x, y, w, d, h, rise, ang=0, bays=3.4):
        block(x, y, w, d, 0, h, rd, tr, dk, bays, ang=ang, sash=tr, **O); solid(x, y, *((w, d) if not ang else (d, w)), h); F = frame(x, y, ang)
        for v in (-d / 2, d / 2): p = [(-w / 2, v, h + .3), (w / 2, v, h + .3), (0, v, h + rise)]; p = p if v < 0 else p[::-1]; m.face([F(*q) for q in p], [(0, 0), (w / 4, 0), (w / 8, rise / 4)], rd)
        e = .5
        for s in (-1, 1): p = [(s * (w / 2 + e), -d / 2 - e, h + .05), (s * (w / 2 + e), d / 2 + e, h + .05), (0, d / 2 + e, h + rise + .25), (0, -d / 2 - e, h + rise + .25)]; m.face([F(*q) for q in (p if s > 0 else p[::-1])], [(0, 0), (d / 3, 0), (d / 3, 2), (0, 2)], rf); q = [(s * (w / 2 + e), -d / 2 - e, h - .35), (0, -d / 2 - e, h + rise - .15), (0, -d / 2 - e, h + rise + .25), (s * (w / 2 + e), -d / 2 - e, h + .05)]; m.face([F(*k) for k in (q[::-1] if s > 0 else q)], [(0, 0)] * 4, tr)
        for u in range(int(w / 3.4) + 1): U = -w / 2 + u * w / int(w / 3.4); X, Y, _ = F(U, -d / 2 - .25, 0); m.box(X, Y, 0, .55, .7, h * .92, tr, ang=ang, wt=.45, dt=.3)
    gable(0, 4, 11, 30, 7.4, 6.2); gable(0, 5, 11, 24, 7.4, 6.2, PI / 2)
    F = frame(0, -11, 0)
    for i in range(20): a, b = 2 * PI * i / 20, 2 * PI * (i + 1) / 20; c = lambda q, r, v: (r * math.sin(q), v, 9.4 + r * math.cos(q)); quad(F, c(b, 1.1, -.18), c(b, 1.5, -.05), c(a, 1.5, -.05), c(a, 1.1, -.18), tr); quad(F, (0, -.06, 9.4), c(b, 1.1, -.06), c(a, 1.1, -.06), (0, -.06, 9.4), dk)
    for i in range(6): a = PI * i / 3; quad(F, (-.05 * math.cos(a), -.12, 9.4 + .05 * math.sin(a)), (.05 * math.cos(a), -.12, 9.4 - .05 * math.sin(a)), (math.sin(a) * 1.15 + .05 * math.cos(a), -.12, 9.4 + math.cos(a) * 1.15), (math.sin(a) * 1.15 - .05 * math.cos(a), -.12, 9.4 + math.cos(a) * 1.15), tr)
    arcade(frame(0, -11.6, 0), -2.2, 2.2, 0, 5.4, 1, rd, tr, dr, depth=.6, ow=.62, spring=.5, rise=.34, band=.3); x, y = -9.2, -7.6
    for z, h in ((0, 6.4), (6.7, 5.4), (12.4, 5.2)): block(x, y, 5.6, 5.6, z, h, rd, tr, dk, 5.6 if z < 12 else 2.8, ow=.34 if z < 12 else .55, spring=.45, rise=.26, sill=.2, band=.2, sash=tr)
    solid(x, y, 5.6, 5.6, 18)
    for a in (-1, 1):
        for b in (-1, 1): m.box(x + a * 2.7, y + b * 2.7, 0, .9, .9, 18.6, tr, wt=.6, dt=.6); m.spin(x + a * 2.7, y + b * 2.7, [(.42, 18.6), (.5, 18.8), (.3, 19.6), (.01, 21)], tr, 8)
    for i in range(4):
        a = i * PI / 2
        for u in (-1.6, -.8, 0, .8, 1.6): X, Y, _ = frame(x + math.sin(a) * 2.8, y - math.cos(a) * 2.8, a)(u, 0, 0); m.box(X, Y, 17.9, .45, .3, .7, tr, ang=a)
    m.box(0, -11.2, 13.8, .14, .14, 1.6, tr); m.box(0, -11.2, 14.7, .8, .14, .14, tr)

def kashi():   # Kashi Vishwanath: a carved pillared hall in cream stone, then the spire
    cv = tex('carved'); tr = tex('trim'); dk = m.colour('shade', (92, 70, 52)); red = m.colour('flag', (214, 96, 28)); fl = m.colour('floor', (196, 190, 180), .35)
    for i, (w, d) in enumerate(((22, 34), (20.6, 32.6), (19.2, 31.2))): m.box(0, 2, i * .4, w, d, .4, tr, top=fl)
    solid(0, 6.5, 9.5, 21, 14)
    for x in (-7, -2.6, 2.6, 7):
        for y in (-11.5, -7, -2.5, 2): m.box(x, y, 1.2, 1.0, 1.0, .7, cv); m.spin(x, y, [(.42, 1.9), (.36, 2.2), (.4, 3), (.32, 3.1), (.34, 4.1), (.42, 4.2), (.38, 4.6)], cv, 10); m.box(x, y, 4.6, .9, .9, .35, cv, wt=1.5, dt=1.5)
    F = lambda y, a: frame(0, y, a)
    for y in (-11.9, 2.4): arcade(frame(0, y, 0), -7, 7, 3.3, 1.9, 3, cv, tr, dk, depth=.5, ow=.8, spring=.1, rise=.62, band=0, k=12)
    m.box(0, -4.75, 5.2, 17.6, 16.5, .3, tr); m.box(0, -4.75, 5.5, 16, 15, 1.0, cv); m.box(0, -4.75, 6.5, 17, 16, .3, tr)
    for i in range(5): m.box(0, -4.75, 6.8 + i * .55, 13 - i * 2.3, 12.5 - i * 2.3, .55, cv, wt=12.2 - i * 2.3, dt=11.7 - i * 2.3)
    m.spin(0, -4.75, [(.9, 9.5), (1.0, 9.8), (.4, 10.1), (.5, 10.5), (.05, 11.2)], tr, 14)
    for i in range(5): w = 7 * (1 - i / 5.4); m.box(0, -12.6, 6.8 + i * .42, w, .5, .42, cv)
    X, Y = 0, 10; W = 9; m.box(X, Y, 1.2, W, W, 5, cv); m.box(X, Y, 6.2, W + 1, W + 1, .35, tr); H = 15; n = 15
    for i in range(n): t = i / n; w = W * (1 - t ** 1.8 * .8); w2 = W * (1 - ((i + 1) / n) ** 1.8 * .8); m.box(X, Y, 6.5 + H * t, w, w, H / n * .8, cv, wt=w2, dt=w2); m.box(X, Y, 6.5 + H * t, w * .55, w * 1.12, H / n * .8, cv, wt=w2 * .55, dt=w2 * 1.12); m.box(X, Y, 6.5 + H * t, w * 1.12, w * .55, H / n * .8, cv, wt=w2 * 1.12, dt=w2 * .55); m.box(X, Y, 6.5 + H * t + H / n * .8, w2 * 1.02, w2 * 1.02, H / n * .2, tr)
    for a in range(4): q = a * PI / 2; [m.box(X + math.sin(q) * (W / 2 + .1), Y - math.cos(q) * (W / 2 + .1), 6.5 + k * .8, 2.6 * (1 - k * .13), 2.6 * (1 - k * .13), .8, cv, ang=q) for k in range(6)]
    m.spin(X, Y, [(.8, 21.3), (1.5, 21.6), (1.6, 21.9), (1.5, 22.2), (.7, 22.4), (.3, 22.6), (.7, 23.1), (.6, 23.6), (.15, 23.9), (.25, 24.2), (.01, 24.8)], tr, 18, rib=.0); m.box(X, Y, 24.6, .07, .07, 3.4, dk); m.face([(X + .04, Y, 27.8), (X + .04, Y, 26.6), (X + 2.2, Y, 27.0)], [(0, 0)] * 3, red); m.face([(X + .04, Y, 26.6), (X + .04, Y, 27.8), (X + 2.2, Y, 27.0)], [(0, 0)] * 3, red)
    m.box(0, -18.6, 0, 3, 3, .7, tr)
    for a in (-1, 1):
        for b in (-1, 1): m.spin(a * 1.05, -18.6 + b * 1.05, [(.17, .7), (.13, 1.2), (.16, 2.7)], cv, 8)
    m.box(0, -18.6, 2.7, 2.9, 2.9, .25, tr); m.box(0, -18.6, 2.95, 2.4, 2.4, .5, cv, wt=1.6, dt=1.6); m.box(0, -18.6, 3.45, 1.5, 1.5, .5, cv, wt=.6, dt=.6); m.spin(0, -18.6, [(.3, 3.95), (.35, 4.1), (.02, 4.7)], tr, 10); solid(0, -18.6, 2.6, 2.6, 4); m.spin(0, -18.6, [(.55, .7), (.6, .95), (.35, 1.3), (.2, 1.6), (.02, 1.7)], dk, 10)

def bus():   # Vadodara central bus terminal: a long white block with wavy fins
    w = tex('whiteplaster', .7); dk = m.colour('glass', (34, 46, 58), .25); gr = m.colour('grey', (150, 152, 154)); b = m.box; L = 96
    b(0, 8, 4.6, L, 30, .6, w); b(0, 8, 0, L - 4, 26, 4.6, dk); solid(0, 8, L - 4, 26, 24)
    for i in range(25): b(-L / 2 + 2 + i * (L - 4) / 24, -6.4, 0, .7, .7, 4.6, w)
    F = frame(0, -7, 0)
    for z, h, W, y, d in ((5.2, 4.2, L, 8, 29), (9.4, 13, L - 16, 11, 20)): b(0, y, z, W, d, h, w); b(0, y, z + h, W + .5, d + .5, .5, w)
    for fl in range(4):
        for i in range(24):
            if (i * 7 + fl * 5) % 11 != 0:
                for y, s in ((.94, -1), (21.06, 1)): b(-37 + i * 3.2, y, 10.6 + fl * 3.05, 1.3, .16, 1.3, dk)
    for i in range(30): b(-L / 2 + 2 + i * 3.18, -6.6, 6.0, 1.9 if i % 3 else 1.2, .16, 2.2, dk)
    b(41, 9, 5, 15, 27, 23, w); b(41, 9, 28, 15.6, 27.6, .6, w)
    for fl in range(6):
        for i in range(3): b(36.6 + i * 4.3, -4.55, 9 + fl * 3, 1.5, .16, 1.5, dk)
    b(-41, 9, 5, 14, 27, 16, w); [b(-45 + i * 2.8, -4.55, 9 + abs(i - 1.5) * .8, 1.3, .16, 9, dk) for i in range(4)]
    for k, (z, a, o, f, ph) in enumerate(((9.2, .9, 2.6, 2.1, 0), (12.4, 1.3, 1.7, 1.6, 1.3), (5.2, .7, 3.4, 2.6, 2.2))):   # the fins
        n = 72; q = lambda i: (-L / 2 + L * i / n, z + a * math.sin(i / n * 2 * PI * f + ph) + .5 * a * math.sin(i / n * 2 * PI * f * 2.3 + ph), o * (.65 + .35 * math.sin(i / n * 2 * PI * f * .8 + ph + 1)) + (1.4 if z > 10 else 0))
        for i in range(n):
            (x0, z0, d0), (x1, z1, d1) = q(i), q(i + 1); Y = 2.2 if z > 10 else 1; t = .5; P = [(x0, Y, z0), (x1, Y, z1), (x1, -d1, z1 - .5), (x0, -d0, z0 - .5)]
            quad(F, *[(x, y, e + t) for x, y, e in P[::-1]], w, smooth=True); quad(F, *P, w, smooth=True); quad(F, P[3], P[2], (P[2][0], P[2][1], P[2][2] + t), (P[3][0], P[3][1], P[3][2] + t), w, smooth=True)

def loco():   # the Joy Train engine; the front looks to -y
    bk = m.colour('black', (26, 26, 30), .35, .3); rd = m.colour('red', (190, 28, 30), .4); br = m.colour('brass', (214, 168, 60), .3, .8); gy = m.colour('steel', (150, 156, 160), .35, .6); wh = m.colour('lamp', (255, 246, 210), .3); b = m.box
    b(0, .1, .35, 1.0, 3.6, .22, bk); n = 18; prof = lambda r, y: [(r * math.cos(2 * PI * i / n), y, .98 + r * math.sin(2 * PI * i / n)) for i in range(n)]
    for y0, y1, r, mt in ((-1.55, .5, .4, bk), (-1.62, -1.5, .43, rd), (-.75, -.65, .42, br), (-.1, 0, .42, br)):
        A, B = prof(r, y0), prof(r, y1); [m.face([A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]][::-1], [(0, 0)] * 4, mt, True) for i in range(n)]; m.face(A, [(0, 0)] * n, gy if y0 < -1.6 else mt)
    m.spin(0, -1.2, [(.12, 1.35), (.12, 1.7), (.3, 2.0), (.3, 2.08), (.2, 2.1)], bk, 14); m.spin(0, -.35, [(.17, 1.33), (.17, 1.5), (.1, 1.62), (.01, 1.68)], br, 12); b(0, -1.75, 1.35, .26, .2, .26, bk); b(0, -1.86, 1.4, .18, .03, .18, wh); m.spin(0, -1.66, [(.1, .9), (.1, .92)], br, 5)
    b(0, 1.15, .55, 1.1, 1.2, .55, rd); [b(x, y, 1.1, .07, .07, .8, rd) for x in (-.5, .5) for y in (.6, 1.7)]; b(0, 1.15, 1.9, 1.35, 1.5, .1, rd); b(0, 1.15, 2.0, 1.0, 1.1, .08, bk); b(0, -1.75, .3, 1.1, .12, .2, rd)
    for i in range(-4, 5): b(i * .11, -1.98 - (.45 - abs(i) * .09) * .5, .08, .04, .5 - abs(i) * .08, .05, rd)
    for x in (-.45, .45):
        for y, r in ((-1.1, .24), (-.45, .24), (.3, .3), (1.05, .3)): c = [(x, y + r * math.cos(2 * PI * i / 14), r + .02 + r * math.sin(2 * PI * i / 14)) for i in range(14)]; m.face(c if x > 0 else c[::-1], [(0, 0)] * 14, rd); d = [(p[0] - math.copysign(.12, x), p[1], p[2]) for p in c]; [m.face([c[i], c[(i + 1) % 14], d[(i + 1) % 14], d[i]] if x < 0 else [d[i], d[(i + 1) % 14], c[(i + 1) % 14], c[i]], [(0, 0)] * 4, gy) for i in range(14)]
def coach():
    gn = m.colour('green', (44, 116, 92), .45); cr = m.colour('cream', (238, 226, 196), .5); bk = m.colour('black', (30, 30, 34), .5); wd = m.colour('seat', (150, 96, 54), .7); b = m.box
    b(0, 0, .3, 1.0, 2.9, .12, bk); b(0, 0, .42, 1.3, 3.1, .08, gn)
    for s in (-1, 1): b(0, s * 1.5, .5, 1.3, .06, .8, gn); [b(s * .62, y, .5, .06, .06, 1.35, cr) for y in (-1.5, -.75, 0, .75, 1.5)]; b(s * .62, 0, .5, .05, 3.0, .32, gn)
    for y in (-1.1, -.35, .4, 1.15): b(0, y, .5, 1.1, .34, .3, wd); b(0, y + .17, .8, 1.1, .05, .36, wd)
    b(0, 0, 1.85, 1.5, 3.3, .08, gn); b(0, 0, 1.93, 1.1, 3.1, .08, gn)
    for x in (-.4, .4):
        for y in (-1, 1): m.box(x, y, 0, .08, .4, .4, bk)
globals()[NAME](); m.finish(OUT, quality=80)
