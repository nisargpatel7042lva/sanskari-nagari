"""Building blocks for landmarks. Every shape is real geometry: no photo is ever pasted on a wall.

Units are metres. x points right, y up and z towards the viewer (the front), as in the game.
A "skin" is a material plus a colour. Materials are shared by all landmarks: brick, ybrick, stone, smooth, carved, tiles, glass, metal.
"""
import contextlib, json, math, struct
import numpy as np, mapbox_earcut as earcut
from shapely.geometry import Point, Polygon, MultiPolygon, box as rect2
from shapely.ops import unary_union
from shapely import affinity
PI = math.pi
SIZE = dict(brick=1.6, ybrick=1.6, stone=3.6, smooth=3.0, carved=1.5, tiles=3.4, glass=2.0, metal=2.0)     # metres covered by one picture

def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def cross2(t): a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
def polys(g): return [] if g.is_empty else [g] if isinstance(g, Polygon) else [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon) and p.area > 1e-6]

# ---- outlines of openings: the middle of the bottom edge is (0, 0)
CLOSE = False          # True: small arches get as many corners as big ones
def outline(kind, w, h, lobes=9, n=9):
    r = w / 2; lobes = lobes if CLOSE or w > 1.6 else 5; n = n if CLOSE or w > 2.7 else 6 if w > 1.6 else 4; S = 7 if CLOSE else 6 if w > 3 else 4
    if kind == 'flat': return rect2(-r, 0, r, h)
    if kind == 'circle': return Polygon([(math.cos(a) * r, h / 2 + math.sin(a) * h / 2) for a in np.linspace(0, 2 * PI, 29)[:-1]])
    if kind == 'round': arc = [(math.cos(a) * r, h - r + math.sin(a) * r) for a in np.linspace(0, PI, 2 * n)]
    elif kind == 'segment': q = .17 * w; R = (r * r + q * q) / 2 / q; t = math.asin(r / R); arc = [(math.sin(a) * R, h - R + math.cos(a) * R) for a in np.linspace(t, -t, n)]
    else:       # pointed, or cusped (the same arch with round lobes)
        R = w * (.66 if kind == 'pointed' else .62); top = math.sqrt(R * R - (R - r) ** 2); t = math.asin(top / R); k = n if kind == 'pointed' else (lobes + 1) // 2 + 1
        half = [(r - R + math.cos(a) * R, h - top + math.sin(a) * R) for a in np.linspace(0, t, k)]; arc = half + [(-x, y) for x, y in half[::-1][1:]]
        if kind == 'cusped':
            q = .80; arc = [(x * q, (y - (h - top)) * q + h - top) for x, y in arc]; o = [(r, h - top)]
            for a, b in zip(arc, arc[1:]):
                a, b = np.array(a), np.array(b); m = (a + b) / 2; d = b - a; L = np.hypot(*d); nn = np.array([d[1], -d[0]]) / L
                for s in np.linspace(0, PI, S)[:-1]: o.append(tuple(m - d / 2 * math.cos(s) + nn * L * .52 * math.sin(s)))
            arc = o + [arc[-1], (-r, h - top)]
    return Polygon([(-r, 0), (r, 0), *arc]).buffer(0)

def rect(w, d): return [(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)]          # (x, z), going round so that the outside is on the right
def ngon(n, r, turn=None): t = PI / n if turn is None else turn; return [(math.sin(t + 2 * PI * i / n) * r, math.cos(t + 2 * PI * i / n) * r) for i in range(n)]

MI = dict(join_style='mitre', mitre_limit=2.2)
def above(p, y): return p.difference(rect2(-999, -999, 999, y))
@contextlib.contextmanager
def on(m, o, n):        # stand on a slope: z looks along n
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.cross((0, 1, 0), n); u /= np.linalg.norm(u); v = np.cross(n, u); M = np.eye(4); M[:3, 0] = u; M[:3, 1] = v; M[:3, 2] = n; M[:3, 3] = o; old = m.T; m.T = old @ M; yield; m.T = old

class Open:
    """An opening in a wall. x is its middle, y its sill, both measured on the wall."""
    def __init__(s, x, y, w, h, kind='round', depth=.45, fill='window', frame=.18, proud=.07, skin='trim', wood='wood', sill=None, bars=(2, 3), pane='glass', hood=None, key=False):
        s.__dict__.update(x=x, y=y, w=w, h=h, kind=kind, depth=depth, fill=fill, frame=frame, proud=proud, skin=skin, wood=wood, sill=fill not in ('door', 'open', 'dark') if sill is None else sill, bars=bars, pane=pane, hood=hood, key=key)

class Kit:
    def __init__(s, name):
        s.name = name; s.parts = {}; s.T = np.eye(4); s.small = False; s.solids = []; s.skins = {}
        s.skin('dark', 'smooth', '#14110f'); s.skin('glass', 'glass', '#26323a'); s.skin('gold', 'metal', '#c9983a'); s.skin('iron', 'smooth', '#2b2b2e'); s.skin('wood', 'smooth', '#6d4a30')
    def skin(s, name, mat, colour): s.skins[name] = (mat, lin(colour))
    # ---- moving things about
    @contextlib.contextmanager
    def at(s, x=0, y=0, z=0, turn=0, scale=1):
        c, q = math.cos(turn), math.sin(turn); old = s.T; s.T = old @ np.array([[c * scale, 0, q * scale, x], [0, scale, 0, y], [-q * scale, 0, c * scale, z], [0, 0, 0, 1.]]); yield; s.T = old
    @contextlib.contextmanager
    def fine(s): old = s.small; s.small = True; yield; s.small = old          # small things: left out when far away
    def sides(s, w, d, which=(0, 1, 2, 3)):      # for i, width in m.sides(w, d): the wall plane is z = 0 and faces +z
        for i in which:
            W, D = (w, d) if i % 2 == 0 else (d, w)
            with s.at(math.sin(i * PI / 2) * D / 2, 0, math.cos(i * PI / 2) * D / 2, i * PI / 2): yield i, W
    def faces(s, n, r, turn=None):       # the sides of a regular tower with corner radius r
        t = PI / n if turn is None else turn; w = 2 * r * math.sin(PI / n); a = r * math.cos(PI / n)
        for i in range(n):
            q = t + (2 * i + 1) * PI / n
            with s.at(math.sin(q) * a, 0, math.cos(q) * a, q): yield i, w
    def edges(s, path):       # each side of any outline
        for i, (a, b) in enumerate(zip(path, path[1:] + path[:1])):
            dx, dz = b[0] - a[0], b[1] - a[1]
            with s.at((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, math.atan2(-dz, dx)): yield i, math.hypot(dx, dz)
    def clock(s, y, r, face='white', ring='trim', hand='dark', z=0):
        o = [affinity.translate(Point(0, 0).buffer(q, 10), 0, y) for q in (r, r * 1.2, r * .1)]; s.slab(o[1].difference(o[0]), z, z + .16, ring); s.flat(o[0], z + .05, face); s.slab(o[2], z + .05, z + .13, hand)
        bar = lambda a, r0, r1, t: affinity.rotate(rect2(-t, y + r0, t, y + r1), -a, origin=(0, y)); g = [bar(i * 30, r * .7, r * .92, r * (.055 if i % 3 == 0 else .03)) for i in range(12)]; s.flat(unary_union(g), z + .07, hand); s.slab(bar(305, -r * .12, r * .5, r * .045), z + .08, z + .11, hand); s.slab(bar(60, -r * .15, r * .78, r * .03), z + .11, z + .13, hand)
    def hood(s, w, y, out, skin, h=None, t=.16):       # a curved roof edge (bangla) over a window or door
        c = outline('round', w, h or w / 2 + .01, n=8); s.slab(affinity.translate(c.buffer(t, join_style='mitre').difference(c).difference(rect2(-99, -99, 99, 0)), 0, y), -.05, out, skin, True)
    def jharokha(s, w, h, y, out, skin, trim=None, dark='dark', roof=True, cols=2, carved='carved', base=True, wood='wood'):       # a balcony window on brackets
        trim = trim or skin; k = min(.75, h * .22)
        if base: s.brackets(w - .2, y - k, k, out * .9, .7, trim, .16); s.box(0, y, out / 2, w + .16, .16, out + .1, trim)
        s.box(0, y + .16, out - .1, w, h * .27, .16, skin); s.slab(rect2(-w / 2 + .14, y + .26, w / 2 - .14, y + .12 + h * .27), out - .02, out + .03, carved)
        for g in (-1, 1): s.box(g * (w / 2 - .07), y + .16, out / 2, .14, h * .27, out, skin)
        c = y + .16 + h * .27; H = h * .73 - .16
        for i in range(cols): s.column(-w / 2 + .14 + (w - .28) * i / (cols - 1), out - .14, c, H, .1, trim, 8)
        p = [(-w / 2, out), (w / 2, out), (w / 2, 0), (-w / 2, 0)]; s.ring(p, [(-.3, y + h), (.04, y + h), (.04, y + h + .14), (-.3, y + h + .14)], trim, trim, trim); s.eave(p, y + h + .16, .42, .2, trim, .07, skin)
        if roof: s.ring(p, [(-.02, y + h + .16), (-.1, y + h + .34), (-w * .2, y + h + .34 + w * .13), (-w * .46, y + h + .3 + w * .2)], skin, skin)
    def solid(s, x0, z0, x1, z1, top): s.solids.append([x0, z0, x1, z1, top])
    # ---- raw triangles
    def add(s, P, I, skin, N=None, UV=None):
        P = np.asarray(P, float).reshape(-1, 3); I = np.asarray(I, int).reshape(-1, 3)
        if not len(I): return
        P = P @ s.T[:3, :3].T + s.T[:3, 3]; mat, col = s.skins[skin]
        if N is None: P = P[I].reshape(-1, 3); UV = None if UV is None else np.asarray(UV, float)[I].reshape(-1, 2); n = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); L = np.linalg.norm(n, axis=1); ok = L > 1e-9; k = np.repeat(ok, 3); P = P[k]; n = n[ok] / L[ok][:, None]; N = np.repeat(n, 3, 0); UV = None if UV is None else UV[k]; I = np.arange(len(P)).reshape(-1, 3)
        else: N = np.asarray(N, float) @ s.T[:3, :3].T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        if not len(P): return
        if UV is None:       # lay the picture flat on the face, in metres
            h = np.hypot(N[:, 0], N[:, 2]); up = h < .35; tx = np.where(up, 1, N[:, 2] / np.maximum(h, 1e-6)); tz = np.where(up, 0, -N[:, 0] / np.maximum(h, 1e-6)); u = P[:, 0] * tx + P[:, 2] * tz; slope = np.where(up, -P[:, 2], P[:, 1] / np.maximum(h, .35)); UV = np.stack([u, slope], 1)
        s.parts.setdefault((mat, s.small), []).append((P, N, np.asarray(UV, float) / SIZE[mat], np.repeat(col[None], len(P), 0), I))
    def flat(s, poly, z, skin, back=False):        # a flat shape in the wall plane
        for p in polys(poly):
            rings = [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]; v = np.vstack(rings); I = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3); a = v[I]; c = cross2(a); I = np.where((c > 0)[:, None] ^ back, I, I[:, ::-1]); s.add(np.c_[v, np.full(len(v), z)], I, skin)
    def tiled(s, poly, z, skin, step=1.5):       # the same in small squares, so that soft shadows on a big wall come out smooth
        a, b, c, d = poly.bounds
        for x in np.arange(a, c, step):
            for y in np.arange(b, d, step): s.flat(poly.intersection(rect2(x, y, x + step, y + step)), z, skin)
    def skirt(s, poly, z0, z1, skin, inward=False, sill=None):  # the edge of a shape between z0 (back) and z1 (front). sill: leave out the flat bottom edge at this height
        for p in polys(poly):
            for q, r in enumerate((p.exterior, *p.interiors)):
                v = np.array(r.coords)
                if r.is_ccw ^ (q == 0): v = v[::-1]
                if inward: v = v[::-1]
                a, b = v[:-1], v[1:]
                if sill is not None: k = np.maximum(a[:, 1], b[:, 1]) > sill + 1e-3; a, b = a[k], b[k]
                n = len(a); P = np.stack([np.c_[a, np.full(n, z1)], np.c_[a, np.full(n, z0)], np.c_[b, np.full(n, z0)], np.c_[b, np.full(n, z1)]], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4; s.add(P, np.vstack([i + [0, 1, 2], i + [0, 2, 3]]), skin)
    def slab(s, poly, z0, z1, skin, back=False): s.flat(poly, z1, skin); s.skirt(poly, z0, z1, skin); back and s.flat(poly, z0, skin, True)
    # ---- solids
    def box(s, x, y, z, w, h, d, skin, wt=None, dt=None, top=None, bottom=True):         # x, z: the middle; y: the underside
        wt = w if wt is None else wt; dt = d if dt is None else dt
        L = [(a * w, 0, b * d) for a, b in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]; H = [(a * wt, h, b * dt) for a, b in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]; P = [(a + x, b + y, c + z) for a, b, c in L + H]
        I = [t for i in range(4) for t in ((i, (i + 1) % 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, i + 4))]; s.add(P, I, skin); s.add(P, [(4, 5, 6), (4, 6, 7)], top or skin); bottom and s.add(P, [(3, 2, 1), (3, 1, 0)], skin)
    def ring(s, path, prof, skin, cap=None, base=None, smooth=False):      # a moulding: prof [(outwards, height)...] from bottom to top, taken round a closed path
        v = np.array(path, float); n = len(v); e = np.roll(v, -1, 0) - v; e /= np.linalg.norm(e, axis=1, keepdims=True); o = np.stack([-e[:, 1], e[:, 0]], 1); p = np.roll(o, 1, 0); m = (o + p) / np.maximum((1 + (o * p).sum(1))[:, None], .2); k = len(prof); G = np.array([[(*(v[i] + m[i] * a), h) for i in range(n)] for a, h in prof]); P = G[..., [0, 2, 1]].reshape(-1, 3)
        I = [t for j in range(k - 1) for i in range(n) for t in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))]; s.add(P, I, skin)
        for c, j, rev in ((cap, k - 1, False), (base, 0, True)):
            if c: g = Polygon([(a, -b) for a, b, _ in G[j]]); q = np.array(g.exterior.coords)[:-1]; t = earcut.triangulate_float64(q, np.array([len(q)], np.uint32)).reshape(-1, 3); w = q[t]; cr = cross2(w); t = np.where((cr > 0)[:, None] ^ rev, t, t[:, ::-1]); s.add(np.c_[q[:, 0], np.full(len(q), G[j][0][2]), -q[:, 1]], t, c)
    def lathe(s, x, z, prof, skin, n=16, rib=0, ribs=0, crease=38, squash=1):       # prof [(radius, height)...] from bottom to top
        p = np.array(prof, float); d = np.diff(p, axis=0); L = np.maximum(np.hypot(*d.T), 1e-9); nr = np.stack([d[:, 1], -d[:, 0]], 1) / L[:, None]; arc = np.r_[0, np.cumsum(L)]; R = p[:, 0].max(); rows = []; seg = []
        for j in range(len(d)):       # keep hard edges hard
            for e in (j, j + 1): o = j - 1 if e == j else j + 1; q = nr[j]; q = q + nr[o] if 0 <= o < len(d) and nr[o] @ nr[j] > math.cos(math.radians(crease)) else q; q = q / np.linalg.norm(q); rows.append((*p[e], *q, arc[e]))
            seg.append((2 * j, 2 * j + 1))
        a = np.linspace(0, 2 * PI, n + 1); w = 1 + (rib * (np.abs(np.sin(a * ribs / 2)) - .5) if ribs else 0 * a); rw = np.array(rows); r = rw[:, 0:1] * w; X = np.sin(a) * r + x; Z = np.cos(a) * r * squash + z; Y = np.repeat(rw[:, 1:2], n + 1, 1); P = np.stack([X, Y, Z], -1).reshape(-1, 3)
        g = (rib * ribs / 2 * np.cos(a * ribs / 2) * np.sign(np.sin(a * ribs / 2 + 1e-6)) if ribs else 0 * a); na = np.stack([np.sin(a) - g * np.cos(a), np.cos(a) + g * np.sin(a)], 1); N = np.stack([rw[:, 2:3] * na[:, 0], np.repeat(rw[:, 3:4], n + 1, 1), rw[:, 2:3] * na[:, 1]], -1).reshape(-1, 3); U = np.stack([np.repeat((a * max(.3, R * .8))[None], len(rw), 0), np.repeat(rw[:, 4:5], n + 1, 1)], -1).reshape(-1, 2); m = n + 1
        s.add(P, [t for lo, hi in seg for i in range(n) for t in ((lo * m + i, lo * m + i + 1, hi * m + i + 1), (lo * m + i, hi * m + i + 1, hi * m + i))], skin, N, U)
    def loft(s, path, lev, skin, cap=None):       # one outline taken upwards: lev [(height, scale)...]
        v = np.array(path, float); n = len(v); P = [(x * k, y, z * k) for y, k in lev for x, z in v]; s.add(P, [t for j in range(len(lev) - 1) for i in range(n) for t in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))], skin)
        if cap: q = lev[-1]; g = Polygon([(x * q[1], -z * q[1]) for x, z in v]); m = np.array(g.exterior.coords)[:-1]; t = earcut.triangulate_float64(m, np.array([len(m)], np.uint32)).reshape(-1, 3); t = np.where((cross2(m[t]) > 0)[:, None], t, t[:, ::-1]); s.add(np.c_[m[:, 0], np.full(len(m), q[0]), -m[:, 1]], t, cap)
    def tube(s, pts, rad, skin, n=8, step=6, flat=1):       # a smooth hose through points; rad: one number or one per point
        p = np.array(pts, float); r = np.broadcast_to(np.array(rad, float), (len(p),)); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); C = []; R = []
        for i in range(len(p) - 1):
            a, b, c, d = q[i:i + 4]
            for t in np.linspace(0, 1, step, endpoint=i == len(p) - 2) if i == len(p) - 2 else np.arange(step) / step: C.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); R.append(r[i] * (1 - t) + r[i + 1] * t)
        C = np.array(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); a = np.linspace(0, 2 * PI, n + 1); P = []; N = []
        for c, t, k in zip(C, T, R): u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); o = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v * flat; P.append(c + o * k); N.append(np.cos(a)[:, None] * u * flat + np.sin(a)[:, None] * v)
        m = n + 1; k = len(C); I = [q for j in range(k - 1) for i in range(n) for q in ((j * m + i, j * m + i + 1, (j + 1) * m + i + 1), (j * m + i, (j + 1) * m + i + 1, (j + 1) * m + i))]; s.add(np.vstack(P), I, skin, np.vstack(N)); return C
    def ball(s, c, r, skin, n=6): s.lathe(c[0], c[2], [(max(.02 * r, math.cos(t) * r), c[1] + math.sin(t) * r) for t in np.linspace(-PI / 2, PI / 2, n)], skin, n + 2, crease=180)
    def rod(s, a, b, r, skin, n=6):         # a bar between two points
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); t = np.linspace(0, 2 * PI, n + 1); c = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v; s.add(np.vstack([a + c * r, b + c * r]), [q for i in range(n) for q in ((i, i + n + 1, i + n + 2), (i, i + n + 2, i + 1))], skin, np.vstack([c, c]))
    # ---- walls with openings
    def wall(s, w, h, skin, holes=(), y=0, x=0, bands=()):          # y: where the wall starts (the openings and bands always count from 0). bands: [(from, to, skin)...], stripes of another skin
        cut = [affinity.translate(outline(o.kind, o.w, o.h), o.x, o.y) for o in holes]; face = rect2(x - w / 2, y, x + w / 2, y + h); face = face.difference(unary_union(cut)) if cut else face
        for a, b, k in bands: st = rect2(x - w, a, x + w, b); s.flat(face.intersection(st), 0, k); face = face.difference(st)
        s.flat(face, 0, skin)
        for o, c in zip(holes, cut): s.opening(o, c)
    def opening(s, o, c):
        s.skirt(c, -o.depth, 0, o.skin, inward=True); f = o.fill; d = -o.depth
        if o.frame:
            b = c.buffer(o.frame, join_style='mitre', mitre_limit=1.6) if o.kind != 'cusped' else unary_union([c.convex_hull, c]).buffer(o.frame, join_style='mitre', mitre_limit=1.6); b = b.difference(c)
            if not o.sill: b = b.difference(rect2(-1e3, o.y - 9, 1e3, o.y))
            s.slab(b, 0, o.proud, o.skin)
        if o.sill: s.box(o.x, o.y - .16, o.proud / 2 + .04, o.w + 2 * o.frame + .24, .16, o.proud + .26, o.skin)
        if f == 'open': return
        if f == 'dark': return s.flat(c, d, 'dark')
        if f == 'jali':     # pierced stone screen
            s.flat(c, d, 'dark'); e = o.w / max(3, round(o.w / .2)); k = .03; g = [(rect2(o.x - o.w / 2 + i * e - k, o.y, o.x - o.w / 2 + i * e + k, o.y + o.h), .08) for i in range(1, round(o.w / e))] + [(rect2(o.x - o.w, o.y + i * e - k, o.x + o.w, o.y + i * e + k), .075) for i in range(1, int(o.h / e) + 1)]
            for q, f in g: s.flat(q.intersection(c), d + f, o.skin)
            with s.fine():
                for q, f in g: s.skirt(q.intersection(c), d + .02, d + f, o.skin)
            return
        pane = o.wood if f in ('door', 'shutter') else o.pane; mat, col = s.skins[pane]
        if mat == 'glass': s.lit = (getattr(s, 'lit', .3) + .618034) % 1; pane = 'pane'; s.skins[pane] = (mat, np.array([col[0], col[1], .04 + s.lit * .01]))      # the blue tells the game which windows are lit at night
        s.flat(c, d, pane); rim = c.difference(c.buffer(-.08, join_style='mitre')); bars = [rim]; nx, ny = o.bars; X0, Y0 = o.x - o.w / 2, o.y
        for i in range(1, nx): t = .06 if i * 2 == nx else .035; bars.append(rect2(X0 + o.w * i / nx - t, Y0, X0 + o.w * i / nx + t, Y0 + o.h))
        for i in range(1, ny): bars.append(rect2(X0, Y0 + o.h * i / ny - .035, X0 + o.w, Y0 + o.h * i / ny + .035))
        b = unary_union(bars).intersection(c); s.flat(b, d + .07, o.wood)
        with s.fine(): s.skirt(b, d, d + .07, o.wood)
        if f == 'shutter':
            k = max(3, int((o.h - (0 if o.kind == 'flat' else o.w * .45)) / .2)); H = (o.h - (0 if o.kind == 'flat' else o.w * .45)) / k      # tilted slats
            with s.fine(): s.add([p for i in range(k) for p in ((X0 + .06, Y0 + i * H, d + .06), (X0 + o.w - .06, Y0 + i * H, d + .06), (X0 + o.w - .06, Y0 + (i + 1) * H, d + .005), (X0 + .06, Y0 + (i + 1) * H, d + .005))], [t for i in range(k) for t in ((i * 4, i * 4 + 1, i * 4 + 2), (i * 4, i * 4 + 2, i * 4 + 3))], o.wood)
        if f == 'door':
            with s.fine():
                for i in range(nx):
                    for j in range(ny): q = rect2(X0 + o.w * (i + .5) / nx - o.w / nx * .3, Y0 + o.h * (j + .5) / ny - o.h / ny * .32, X0 + o.w * (i + .5) / nx + o.w / nx * .3, Y0 + o.h * (j + .5) / ny + o.h / ny * .32).intersection(c.buffer(-.1)); s.slab(q, d, d + .045, o.wood)
    # ---- classical parts
    def cornice(s, path, y, size, skin, cap=None): z = size; s.ring(path, [(0, y), (z * .14, y), (z * .14, y + z * .16), (z * .26, y + z * .2), (z * .42, y + z * .42), (z * .74, y + z * .56), (z * .8, y + z * .6), (z * .8, y + z * .82), (z * .9, y + z * .86), (z * .9, y + z), (0, y + z * 1.02)], skin, cap)
    def plinth(s, path, y, h, out, skin): s.ring(path, [(out, y), (out, y + h * .72), (out * .55, y + h * .86), (out * .5, y + h * .97), (0, y + h)], skin)
    def band(s, path, y, h, out, skin): s.ring(path, [(0, y), (out, y + h * .12), (out, y + h * .88), (0, y + h)], skin)
    def eave(s, path, y, out, drop, skin, thick=.1, cap=None): s.ring(path, [(0, y - .02), (out, y - drop), (out, y - drop + thick), (0, y + thick * 1.6)], skin, cap)        # a sloping stone chajja
    def brackets(s, w, y, h, out, step, skin, t=.16):       # a row of S-shaped brackets on a wall
        n = max(2, round(w / step)); p = Polygon([(0, 0), (.16 * out, .03 * h), (.3 * out, .22 * h), (.34 * out, .45 * h), (.62 * out, .55 * h), (.94 * out, .74 * h), (out, h), (0, h)]); p = p if h > .7 else Polygon([(0, 0), (.32 * out, .4 * h), (.95 * out, .7 * h), (out, h), (0, h)])
        for i in range(n):
            with s.at(-w / 2 + w * (i + .5) / n + t / 2, y, 0, -PI / 2): s.slab(p, 0, t, skin, True)
    def column(s, x, z, y, h, r, skin, n=12, square=True):
        b, c = h * .1, h * .12; n = min(n, 6) if r < .14 else n; s.box(x, y, z, r * 2.7, b * .5, r * 2.7, skin); s.lathe(x, z, [(r * 1.28, y + b * .5), (r * 1.05, y + b), (r, y + b * 1.2), (r * .86, y + h - c), (r * 1.35, y + h - c * .42)] if r < .14 else [(r * 1.28, y + b * .5), (r * 1.32, y + b * .75), (r * 1.05, y + b), (r, y + b * 1.2), (r * .86, y + h - c * 1.5), (r * 1.02, y + h - c * 1.42), (r * 1.02, y + h - c * 1.25), (r * .86, y + h - c * 1.18), (r * .95, y + h - c), (r * 1.35, y + h - c * .42)], skin, n); s.box(x, y + h - c * .42, z, r * 2.6, c * .42, r * 2.6, skin, r * 3, r * 3)
    def baluster(s, x, z, y, h, r, skin): s.lathe(x, z, [(r, y), (r * .5, y + h * .16), (r * 1.05, y + h * .42), (r * .45, y + h * .78), (r, y + h)], skin, 6, crease=90)
    def balustrade(s, w, y, h, skin, step=.42, ends=True, z=0, posts=3.2):      # along a wall, standing at z
        s.box(0, y, z, w, h * .14, .24, skin); s.box(0, y + h * .84, z, w, h * .16, .28, skin); n = max(1, round(w / posts)); q = w / n
        for i in range(n + 1):
            if ends or 0 < i < n: s.box(-w / 2 + i * q, y, z, .3, h * 1.06, .32, skin)
        with s.fine():
            for i in range(n):
                k = max(1, round((q - .3) / step))
                for j in range(k): s.baluster(-w / 2 + i * q + .15 + (q - .3) * (j + .5) / k, z, y + h * .14, h * .7, .085, skin)
    def panels(s, w, y, h, skin, carved='carved', z=0, step=2.2):       # a parapet of framed carved panels
        s.box(0, y, z, w, h, .22, skin); s.box(0, y + h, z, w + .1, h * .12, .34, skin); n = max(1, round(w / step)); q = w / n
        for i in range(n): s.slab(rect2(-w / 2 + i * q + .16, y + h * .16, -w / 2 + (i + 1) * q - .16, y + h * .86), z + .08, z + .15, carved)
    def merlons(s, w, y, h, skin, step=.62, z=0, t=.16):       # a leaf-shaped parapet crest
        n = max(1, round(w / step)); q = w / n; p = Polygon([(-.44 * q, 0), (.44 * q, 0), (.44 * q, h * .42), (.3 * q, h * .62), (.1 * q, h * .8), (0, h), (-.1 * q, h * .8), (-.3 * q, h * .62), (-.44 * q, h * .42)])
        for i in range(n): s.slab(affinity.translate(p, -w / 2 + q * (i + .5), y), z - t / 2, z + t / 2, skin)
    def finial(s, x, z, y, h, skin, n=10): r = h * .16; n = 6 if h < 1.4 else n; s.lathe(x, z, [(r * 1.5, y), (r * 1.6, y + h * .05), (r * .7, y + h * .11), (r * .5, y + h * .16), (r * 1.15, y + h * .26), (r * 1.2, y + h * .32), (r * .4, y + h * .42), (r * .75, y + h * .5), (r * .3, y + h * .58), (r * .5, y + h * .64), (r * .16, y + h * .72), (.004, y + h)], skin, n, crease=50)
    def dome(s, x, z, y, r, skin, trim=None, tall=1.0, bulge=.06, n=32, rib=0, ribs=0, top=.55, petals=True, k=11):
        trim = trim or skin; s.lathe(x, z, [(r * 1.0, y - .02), (r * 1.1, y + r * .03), (r * 1.1, y + r * .09), (r * 1.0, y + r * .13)], trim, n); y += r * .12
        p = [(math.cos(t) * r * (1 + bulge * math.sin(2 * t)) + .001, y + math.sin(t) ** 1.05 * r * tall) for t in np.linspace(0, PI / 2 * .97, k)]; s.lathe(x, z, p, skin, n, rib, ribs, crease=60); q = p[-1][1]
        if petals: s.lathe(x, z, [(r * .34, q - r * .055 * tall), (r * .3, q + r * .03), (r * .15, q + r * .08), (.01, q + r * .1)], trim, max(12, n // 2), .22, 12, crease=60)
        if top: s.finial(x, z, q + r * .06, r * top * 1.5, trim)
    def chhatri(s, x, z, y, r, h, skin, dome=None, n=8, trim=None, turn=None, base=.0, over=.42, tall=.95, col=None, rib=0, ribs=0, top=.6, arches=False):      # a little pavilion with a dome
        trim = trim or skin; path = [(a + x, b + z) for a, b in ngon(n, r, turn)]; c = col or r * .11
        if base: s.ring(path, [(.0, y), (.0, y + base), (-r, y + base)], skin); y += base
        if arches:
            with s.at(x, y, z):
                for i, w in s.faces(n, r, turn): s.wall(w, h, skin, [Open(0, 0, w - 2 * c, h * .86, 'cusped', .16, 'open', 0, 0, skin, sill=False)])
        else:
            for a, b in path: s.column(x + (a - x) * .9, z + (b - z) * .9, y, h, c, trim, 8)
        s.ring(path, [(-r * .22, y + h), (.02, y + h), (.02, y + h + r * .14), (-r * .22, y + h + r * .15)], skin, skin, skin); s.eave(path, y + h + r * .15, r * over, r * .16, trim, .06, skin); s.ring(path, [(-r * .02, y + h + r * .15), (-r * .04, y + h + r * .36), (-r * .1, y + h + r * .4)], skin, skin); s.dome(x, z, y + h + r * .38, r * .86, dome or skin, trim, tall, n=20 if r < 2.2 else 28, rib=rib, ribs=ribs, top=top, k=8 if r < 2.2 else 11)
    def hip(s, w, d, y, h, skin='tiles', over=.8, ridge='tiles', wood='wood', thick=.16, flat=None):       # a tiled roof sloping on four sides
        W, D = w / 2 + over, d / 2 + over; k = min(W, D) if flat is None else flat; lo = [(-W, D), (W, D), (W, -D), (-W, -D)]; hi = [(-W + k, D - k), (W - k, D - k), (W - k, -D + k), (-W + k, -D + k)]; sl = math.hypot(k, h)
        for i in range(4):
            j = (i + 1) % 4; L = (2 * W, 2 * D)[i % 2]; P = [(lo[i][0], y, lo[i][1]), (lo[j][0], y, lo[j][1]), (hi[j][0], y + h, hi[j][1]), (hi[i][0], y + h, hi[i][1])]; s.add(P, [(0, 1, 2), (0, 2, 3)], skin, UV=[(0, 0), (L, 0), (L - k, sl), (k, sl)])
            s.rod(P[0], P[3], .13, ridge, 7)
        if flat is None and abs(W - D) > .1: s.rod((hi[0][0], y + h, hi[0][1]), (hi[2][0], y + h, hi[2][1]), .15, ridge, 7)
        if flat is not None: s.add([(a, y + h, b) for a, b in hi], [(0, 1, 2), (0, 2, 3)], skin)
        s.ring(rect(2 * W, 2 * D), [(-over - .1, y - .02), (0, y - thick), (.03, y - thick), (.03, y + .02), (0, y + .02)], wood)
    # ---- finishing: weld, split long edges, shade the corners, write the file
    def build(s, out, edge=3.2, rays=48, reach=5.0):
        import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; G = {}
        for key, L in s.parts.items():
            o = np.cumsum([0] + [len(q[0]) for q in L]); P, N, U, C = (np.vstack([q[i] for q in L]) for i in range(4)); I = np.vstack([q[4] + b for q, b in zip(L, o)])
            for _ in range(7):        # split edges that are too long, the same way on both sides
                E = np.stack([np.linalg.norm(P[I[:, (i + 1) % 3]] - P[I[:, i]], axis=1) for i in range(3)], 1); ar = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1); lim = np.where(ar / E.max(1) < .45, 2.6, 1) * edge * (2.2 if key[0] == 'tiles' else 1); f = E.max(1) > lim
                if not f.any(): break
                keep = I[~f]; t = I[f]; k = E[f].argmax(1); r = np.arange(len(t)); a, b, c = t[r, k], t[r, (k + 1) % 3], t[r, (k + 2) % 3]; m = len(P) + r; P = np.vstack([P, (P[a] + P[b]) / 2]); N = np.vstack([N, (N[a] + N[b]) / 2]); U = np.vstack([U, (U[a] + U[b]) / 2]); C = np.vstack([C, C[a]]); I = np.vstack([keep, np.c_[a, m, c], np.c_[m, b, c]])
            K = np.c_[np.round(P * 500), np.round(N * 50), np.round(U * 400), np.round(C * 999)].astype(np.int64); _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1)[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; G[key] = [P[first], N[first], U[first], C[first], I]
        V = np.vstack([g[0] for g in G.values()]); b = np.cumsum([0] + [len(g[0]) for g in G.values()]); F = np.vstack([g[4] + q for g, q in zip(G.values(), b)]); ground = max(np.abs(V[:, [0, 2]]).max() * 2, 50); V2 = np.vstack([V, [(-ground, 0, ground), (ground, 0, ground), (ground, 0, -ground), (-ground, 0, -ground)]]); k = len(V); F2 = np.vstack([F, [(k, k + 1, k + 2), (k, k + 2, k + 3)]]); ray = RayMeshIntersector(trimesh.Trimesh(V2, F2, process=False))
        i = np.arange(rays) + .5; ph = PI * (1 + 5 ** .5) * i; ct = np.sqrt(1 - i / rays); H = np.stack([np.cos(ph) * np.sqrt(1 - ct * ct), np.sin(ph) * np.sqrt(1 - ct * ct), ct], 1); rng = np.random.default_rng(1)
        for g in G.values():
            P, N = g[0], g[1]; t = np.cross(N, np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]])); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(N, t); D = (t[:, None] * H[None, :, 0:1] + u[:, None] * H[None, :, 1:2] + N[:, None] * H[None, :, 2:3]).reshape(-1, 3); ct1 = P[g[4]].mean(1); to = np.zeros_like(P); to[g[4].reshape(-1)] = np.repeat(ct1, 3, 0); to -= P; q = np.linalg.norm(to, axis=1, keepdims=True); S0 = P + N * .15 + to * np.minimum(.12 / np.maximum(q, 1e-6), .3); O = np.repeat(S0, rays, 0); dist = np.full(len(O), 1e3); tri = np.full(len(O), -1)
            for q in range(0, len(O), 2000000): e = slice(q, q + 2000000); w, rr, ti = ray.intersects_location(O[e], D[e], multiple_hits=False); dist[q + rr] = np.linalg.norm(w - O[e][rr], axis=1)
            g.append(np.clip(np.minimum(dist / reach, 1) ** .7, 0, 1).reshape(-1, rays).mean(1))
        cut = 0
        def fan(k): j = np.arange(k) + .5; c = 1 - j / k; f = PI * (1 + 5 ** .5) * j; r = np.sqrt(1 - c * c); return np.stack([np.cos(f) * r, np.sin(f) * r, c], 1)
        for key, g in G.items():         # drop what is buried inside other parts: from there no ray gets out into the open. First a quick look, then a careful one at what is left
            P, N, _, _, I, AO = g; c = np.flatnonzero(AO[I].max(1) < .4)
            for k, near in ((32, .3), (256, .15)):
                if not len(c): break
                T = P[I[c]]; mid = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); u = np.cross(n, np.where(np.abs(n[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]])); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12); w = np.cross(n, u); H2 = fan(k); seen = np.zeros(len(c), bool)
                for q in (mid, *(T[:, i] * (1 - near) + mid * near for i in range(3))):
                    j = np.flatnonzero(~seen); D = (u[j][:, None] * H2[None, :, 0:1] + w[j][:, None] * H2[None, :, 1:2] + n[j][:, None] * H2[None, :, 2:3]).reshape(-1, 3)
                    if len(j): hit = ray.intersects_first(np.repeat(q[j] + n[j] * .004, k, 0), D).reshape(-1, k); seen[j] = ((hit < 0) | (hit >= len(F))).any(1)
                c = c[~seen]
            if not len(c): continue
            keep = np.ones(len(I), bool); keep[c] = False; cut += len(c); I = I[keep]; used, inv = np.unique(I, return_inverse=True); G[key] = [q[used] for q in g[:4]] + [inv.reshape(-1, 3), AO[used]]
        G = {k: g for k, g in G.items() if len(g[4])}; print('hidden triangles dropped:', cut); s.write(out, G); json.dump([[round(float(v), 2) for v in r] for r in s.solids], open(out.replace('.glb', '.solid.json'), 'w'), separators=(',', ':')); V = np.vstack([g[0] for g in G.values()]); print(s.name, sum(len(g[4]) for g in G.values()), 'triangles,', sum(len(g[4]) for q, g in G.items() if q[1]), 'small,', len(V), 'points, size', np.round(V.max(0) - V.min(0), 1), [f'{q[0]}{"*" if q[1] else ""}' for q in G])
    def write(s, out, G):
        blob = b''; views = []; acc = []; meshes = []; nodes = []; mats = sorted({k[0] for k in G})
        def put(a, typ, comp, target, norm=False, mm=False):
            nonlocal blob; blob += b'\0' * (-len(blob) % 4); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob += a.tobytes(); d = dict(bufferView=len(views) - 1, componentType=comp, count=len(a) if typ != 'SCALAR' else a.size, type=typ); norm and d.update(normalized=True); mm and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); acc.append(d); return len(acc) - 1
        for small in (False, True):
            pr = []
            for (mat, sm), (P, N, U, C, I, A) in G.items():
                if sm != small: continue
                U = U * [1, -1]; at = dict(POSITION=put(P.astype('f4'), 'VEC3', 5126, 34962, mm=True), NORMAL=put(N.astype('f4'), 'VEC3', 5126, 34962), TEXCOORD_0=put(U.astype('f4'), 'VEC2', 5126, 34962), COLOR_0=put(np.round(np.c_[C, A] * 65535).astype('u2'), 'VEC4', 5123, 34962, True)); pr.append(dict(attributes=at, indices=put(I.reshape(-1).astype('u4'), 'SCALAR', 5125, 34963), material=mats.index(mat)))
            if pr: meshes.append(dict(primitives=pr, name='small' if small else 'main')); nodes.append(dict(mesh=len(meshes) - 1, name='small' if small else 'main'))
        j = json.dumps(dict(asset=dict(version='2.0', generator='sanskari-nagari kit'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=[dict(name=q) for q in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))]), separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); blob += b'\0' * (-len(blob) % 4)
        open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
