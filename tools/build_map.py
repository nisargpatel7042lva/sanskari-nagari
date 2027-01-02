"""Turns OpenStreetMap + Overture data for Vadodara into the compact files the game loads.
Run:  npm run map        (reads map-src/, writes public/data/)"""
import json, math, random, struct, heapq, collections, io
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely.strtree import STRtree
from shapely import make_valid, prepare
from scipy import ndimage
from PIL import Image, ImageDraw
from bridges import rebuild

random.seed(7); rng = np.random.default_rng(7)
LA0, LO0 = 22.3055, 73.1875
KX = 111320 * math.cos(math.radians(LA0)); KZ = 110700
X0, X1, Z0, Z1 = -3000, 3000, -2680, 2680
def P(la, lo): return ((lo - LO0) * KX, -(la - LA0) * KZ)
W = box(X0, Z0, X1, Z1)

osm = json.load(open('map-src/osm.json', encoding='utf8'))['elements']
tag = lambda e: e.get('tags', {})
line = lambda e: [P(g['lat'], g['lon']) for g in e['geometry'] if g]

# ---------------------------------------------------------------- roads
CLS = ['trunk', 'primary', 'secondary', 'tertiary', 'residential', 'service', 'foot']
def klass(h):
    h = h.replace('_link', '')
    if h in ('unclassified', 'living_street', 'road'): return 'residential'
    if h == 'track': return 'service'
    if h in ('footway', 'path', 'pedestrian', 'steps', 'cycleway'): return 'foot'
    return h if h in CLS else None
WID1 = dict(trunk=10, primary=9.5, secondary=8, tertiary=7, residential=5.5, service=4.2, foot=2.4)   # one way
WID2 = dict(trunk=14, primary=13, secondary=11, tertiary=8.5, residential=6, service=4.4, foot=2.4)     # two way
river = [LineString(line(e)) for e in osm if tag(e).get('waterway') == 'river' and 'ishwamitri' in tag(e).get('name', '')]
riverU = unary_union(river)

ways = []
for e in osm:
    t = tag(e)
    if e['type'] != 'way' or 'highway' not in t: continue
    c = klass(t['highway'])
    if not c or t['highway'] == 'construction' or t.get('area') == 'yes': continue
    pts = line(e); ids = e['nodes']
    link = t['highway'].endswith('_link')
    one = t.get('oneway') == 'yes' or t.get('junction') == 'roundabout'
    w = (WID1 if one else WID2)[c]
    if link: w = 6.5
    n = t.get('name', '')
    fly = 'lyover' in n or (t.get('bridge') == 'yes' and c in ('trunk', 'primary', 'secondary', 'tertiary') and LineString(pts).distance(riverU) > 60 and LineString(pts).length > 60)
    if 'Akota Bridge' in n or 'Vishwamitri Bridge' in n: fly = False
    ways.append(dict(id=e['id'], c=CLS.index(c), pts=pts, ids=ids, one=one, w=w, name=n if n not in ('Flyover', 'Underpass') else '', fly=fly, link=link, bridge=t.get('bridge') == 'yes'))

use = collections.Counter(i for w in ways for i in w['ids'])
ends = collections.Counter(i for w in ways for i in (w['ids'][0], w['ids'][-1]))
pos = {i: p for w in ways for i, p in zip(w['ids'], w['pts'])}
# height of flyovers: distance along the flyover to where it touches a normal road
onfly, onflat = set(), set()
adj = collections.defaultdict(list)
for w in ways:
    (onfly if w['fly'] else onflat).update(w['ids'])
    if w['fly']:
        for a, b in zip(w['ids'], w['ids'][1:]):
            d = math.dist(pos[a], pos[b]); adj[a].append((b, d)); adj[b].append((a, d))
dist = {i: 0 for i in onfly if i in onflat or len(adj[i]) == 1 or not W.contains(Point(pos[i]))}
h = [(0, i) for i in dist]; heapq.heapify(h)
while h:
    d, i = heapq.heappop(h)
    if d > dist.get(i, 1e9): continue
    for j, l in adj[i]:
        if d + l < dist.get(j, 1e9): dist[j] = d + l; heapq.heappush(h, (d + l, j))
def lift(d):
    x = min(d * 0.062, 9.0); m = 7.6
    return m * (1 - math.exp(-x / m * 1.7)) / (1 - math.exp(-9 / m * 1.7)) if x > 0 else 0
def lift2(d):
    L = 135; t = min(1, d / L); return 7.4 * t * t * (3 - 2 * t)

# split into edges between junctions, clip to the world
nodes, nid = [], {}
def node(key, p, y):
    if key not in nid: nid[key] = len(nodes); nodes.append((p[0], p[1], y))
    return nid[key]
edges = []; names = ['']; nameid = {'': 0}
for w in ways:
    seg = []
    for k, (i, p) in enumerate(zip(w['ids'], w['pts'])):
        inside = X0 < p[0] < X1 and Z0 < p[1] < Z1
        if not inside:
            if len(seg) > 1: edges.append((w, seg))
            seg = []; continue
        seg.append((i, p, dist.get(i, 0) if w['fly'] else 0))
        if len(seg) > 1 and (use[i] > 1 or k == len(w['ids']) - 1):
            edges.append((w, seg)); seg = [seg[-1]]
    if len(seg) > 1: edges.append((w, seg))
E = []
for w, seg in edges:
    out = [seg[0]]
    for a, b in zip(seg, seg[1:]):                      # long flyover pieces get extra points so that slopes are smooth
        L = math.dist(a[1], b[1])
        n = max(1, int(L // 14)) if w['fly'] else 1
        for k in range(1, n):
            t = k / n; q = (a[1][0] + (b[1][0] - a[1][0]) * t, a[1][1] + (b[1][1] - a[1][1]) * t)
            out.append((None, q, min(a[2] + L * t, b[2] + L * (1 - t))))
        out.append(b)
    pts = [(p[0], p[1], lift2(d) if w['fly'] else 0) for _, p, d in out]
    if sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:])) < 0.5: continue
    if w['name'] not in nameid: nameid[w['name']] = len(names); names.append(w['name'])
    a = node(seg[0][0], pts[0], pts[0][2]); b = node(seg[-1][0], pts[-1], pts[-1][2])
    E.append(dict(a=a, b=b, c=w['c'], w=w['w'], one=int(w['one']), n=nameid[w['name']], fly=int(w['fly']), pts=pts, br=w['bridge'], wid=w['id'], link=w['link']))
print('edges', len(E), 'nodes', len(nodes), 'flyover km', sum(LineString([p[:2] for p in e['pts']]).length for e in E if e['fly']) / 1000)
# keep only the largest connected drivable network for cars
gadj = collections.defaultdict(set)
for e in E:
    if e['c'] < 6: gadj[e['a']].add(e['b']); gadj[e['b']].add(e['a'])
seen = {}; best = 0
for s in list(gadj):
    if s in seen: continue
    st = [s]; seen[s] = s; n = 0
    while st:
        i = st.pop(); n += 1
        for j in gadj[i]:
            if j not in seen: seen[j] = s; st.append(j)
    if n > best: best, main = n, s
for e in E: e['net'] = int(e['c'] < 6 and seen.get(e['a']) == main)
print('main network', best, sum(e['net'] for e in E))

roadline = [LineString([p[:2] for p in e['pts']]) for e in E]
flat = [i for i, e in enumerate(E) if True]
clear = [roadline[i].buffer(E[i]['w'] / 2 + (2.6 if E[i]['c'] < 4 else 0.9 if E[i]['c'] < 6 else 0.2), cap_style='round', quad_segs=2) for i in flat]
roadTree = STRtree(clear); lineTree = STRtree(roadline)

# ---------------------------------------------------------------- rail
rails = []
for e in osm:
    t = tag(e)
    if e['type'] == 'way' and t.get('railway') in ('rail', 'narrow_gauge'):
        l = LineString(line(e)).intersection(W)
        for g in getattr(l, 'geoms', [l]):
            if g.geom_type == 'LineString' and g.length > 5: rails.append((g, t))
railZone = unary_union([g.buffer(3.4) for g, _ in rails])
platforms = [make_valid(Polygon(line(e))) for e in osm if e['type'] == 'way' and tag(e).get('railway') == 'platform' and len(e['geometry']) > 3]

# ---------------------------------------------------------------- areas
def poly(e):
    try:
        if e['type'] == 'way':
            p = line(e); return make_valid(Polygon(p)) if len(p) > 3 else None
        outer = [LineString([P(g['lat'], g['lon']) for g in m['geometry']]) for m in e['members'] if m.get('geometry') and m['role'] == 'outer']
        inner = [LineString([P(g['lat'], g['lon']) for g in m['geometry']]) for m in e['members'] if m.get('geometry') and m['role'] == 'inner']
        a = unary_union(list(polygonize(unary_union(outer)))); b = unary_union(list(polygonize(unary_union(inner)))) if inner else Polygon()
        return a.difference(b)
    except Exception as x: print('bad area', e['id'], x); return None
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [q for q in getattr(g, 'geoms', []) for q in polys(q)]
green, woods, pitch, lakes = [], [], [], []
special = {}
for e in osm:
    if e['type'] == 'node': continue
    t = tag(e); n = t.get('name', '')
    k = t.get('leisure'); u = t.get('landuse'); a = t.get('natural')
    if a == 'water' and t.get('water') != 'pool': lakes += [q for q in polys(poly(e)) if q.area > 400]
    if a == 'wood': woods += polys(poly(e))
    if k in ('park', 'garden', 'golf_course') or u in ('grass', 'meadow', 'garden') or a == 'grassland': green += polys(poly(e))
    if k in ('pitch', 'stadium', 'track') or n in ('University Cricket Ground', 'Police Grounds', 'Main Ground'): pitch += polys(poly(e))
    if n in ('Lukshmi Villas Palace', 'Nyay Mandir', 'Mandvi Gate', 'Lehripura Gate', 'Pani Gate', 'Gendi Gate', 'Chapaner Gate', 'Baroda Museum & Picture Gallery', 'Sardar Patel Planetarium', 'Akota Stadium', 'Sayaji Baug', 'Sursagar', 'Laxmi Vilas Rao Palace', 'Maharaja Sayajirao University', 'University Cricket Ground', 'Kashi Vishwanath Temple'):
        g = poly(e)
        if g is not None and not g.is_empty and n not in special: special[n] = g
lakeU = unary_union(lakes).intersection(W)

# ---------------------------------------------------------------- buildings
modelled = [special[k].buffer(3) for k in ('Lukshmi Villas Palace', 'Nyay Mandir', 'Mandvi Gate', 'Lehripura Gate', 'Pani Gate', 'Gendi Gate', 'Chapaner Gate', 'Baroda Museum & Picture Gallery', 'Sardar Patel Planetarium')]
kirti = P(22.29573, 73.19755); modelled.append(Point(kirti).buffer(9))
keepout = unary_union(modelled + [lakeU.buffer(4), riverU.buffer(17), railZone] + [p.buffer(1) for p in platforms]); prepare(keepout)
raw = json.load(open('map-src/buildings.geojson', encoding='utf8'))['features']
# parts of town: (name, x, z, usual floors, spread)
AREAS = [('Alkapuri', -1210, -520, 4.2, 3), ('Sayajigunj', -330, -640, 4.6, 3), ('Fatehgunj', 250, -1700, 3.6, 2.4), ('Raopura', 1450, 150, 3.2, 1.3), ('Mandvi', 2385, 590, 3, 1), ('Dandia Bazaar', 1400, 610, 3.2, 1.3), ('Akota', -1500, 1300, 3.4, 2.6),
  ('Karelibaug', 2000, -1600, 2.8, 1.8), ('Nizampura', -500, -2400, 2.8, 1.6), ('Race Course', -2350, -500, 4.4, 3.2), ('Rajmahal Road', 1250, 1050, 3, 1.3), ('Wadi', 2700, 1500, 2.6, 0.9), ('Manjalpur', 900, 2600, 2.4, 1.2), ('Old Padra Road', -2300, 1500, 4, 3), ('Navapura', 1500, 1650, 2.6, 1), ('Vasna', -2700, 2200, 3, 2), ('Sayaji Baug', 450, -900, 2, 1), ('Palace Grounds', 200, 1500, 1.8, .8), ('Pani Gate', 2850, 550, 2.8, .9), ('Nagarwada', 1500, -450, 3, 1), ('Ellora Park', -2500, -1500, 3.4, 2.4), ('Dinesh Mill', -1150, 500, 3.2, 2)]
B = []
for f in raw:
    g = f['geometry']; pr = f['properties']
    rings = g['coordinates'] if g['type'] == 'Polygon' else max(g['coordinates'], key=lambda r: len(r[0]))
    q = Polygon([P(la, lo) for lo, la in rings[0]])
    if not q.is_valid: q = q.buffer(0)
    if q.is_empty: continue
    if not W.contains(q.centroid): continue
    a0 = q.area
    if a0 < 14: continue
    if keepout.intersects(q):
        q = q.difference(keepout); qs = polys(q)
        if not qs: continue
        q = max(qs, key=lambda r: r.area)
        if q.area < a0 * 0.55: continue
    hit = [clear[i] for i in roadTree.query(q, 'intersects')]
    if hit:
        q = q.difference(unary_union(hit)); qs = polys(q)
        if not qs: continue
        q = max(qs, key=lambda r: r.area)
        if q.area < 16 or q.area < a0 * 0.3: continue
        q = q.buffer(-0.7, join_style='mitre').buffer(0.7, join_style='mitre'); qs = polys(q)   # drop thin slivers
        if not qs: continue
        q = max(qs, key=lambda r: r.area)
        if q.area < 16: continue
    q = q.simplify(0.45 if q.area < 400 else 0.8)
    if q.geom_type != 'Polygon' or q.is_empty or len(q.exterior.coords) < 4: continue
    c = q.centroid; ring = list(q.exterior.coords)[:-1]
    if not q.exterior.is_ccw: ring = ring[::-1]
    if len(ring) > 60: ring = list(q.simplify(2).exterior.coords)[:-1]
    ws = [(1 / (60 + math.dist((c.x, c.y), (x, z))) ** 3, fl, sp) for _, x, z, fl, sp in AREAS]
    s = sum(w for w, _, _ in ws); fl = sum(w * v for w, v, _ in ws) / s; sp = sum(w * v for w, _, v in ws) / s
    # nearest street and the wall which faces it
    i = lineTree.nearest(c); near = min([i] + list(lineTree.query(c.buffer(45))), key=lambda k: roadline[k].distance(q) + E[k]['c'] * 1.5 + (99 if E[k]['c'] == 6 or E[k]['fly'] else 0))
    rd = roadline[near].distance(q) - E[near]['w'] / 2; rc = E[near]['c']
    np_ = roadline[near].interpolate(roadline[near].project(c)); front = 0; bestd = 1e9
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]; L = math.dist(a, b)
        d = np_.distance(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) - min(L, 14) * 0.5
        if L > 2 and d < bestd: bestd, front = d, k
    ar = q.area; r = random.random()
    big = rc <= 2 and rd < 30
    floors = fl * 0.72 + (random.random() ** 2.2) * sp * (2.1 if big else 0.9) + (0.9 if big else 0)
    if ar < 45: floors = min(floors, 1 + 2 * r)
    elif ar < 90: floors = min(floors, 3.6)
    if ar > 2200: floors = min(floors, 2 + 2 * r)
    if big and 260 < ar < 1500 and r < 0.16 and fl > 3.2: floors = 7 + random.random() * 6
    hh = pr.get('height'); nf = pr.get('num_floors')
    floors = max(1, round(nf if nf else hh / 3.2 if hh else floors))
    shop = rd < 9 and (rc <= 3 or (fl > 2.9 and rc == 4 and random.random() < 0.35 and c.x > 1000))
    B.append((ring, min(floors, 24), front, int(shop), min(int(max(rd, 0)), 255), rc, ar))
print('buildings', len(B), 'of', len(raw), 'vertices', sum(len(b[0]) for b in B), 'shops', sum(b[3] for b in B), 'tall', sum(b[1] > 6 for b in B))

# ---------------------------------------------------------------- terrain: R = green, G = depth, B = kind
RES = 4; GW, GH = int((X1 - X0) / RES), int((Z1 - Z0) / RES)
def raster(gs, res=RES):
    im = Image.new('L', (int((X1 - X0) / res), int((Z1 - Z0) / res))); d = ImageDraw.Draw(im)
    for g in gs:
        for q in polys(g):
            d.polygon([((x - X0) / res, (z - Z0) / res) for x, z in q.exterior.coords], fill=255)
            for r in q.interiors: d.polygon([((x - X0) / res, (z - Z0) / res) for x, z in r.coords], fill=0)
    return np.asarray(im) > 0
dr = ndimage.distance_transform_edt(~raster([riverU.buffer(1.5)])) * RES
cross = []; protect = []
for i, e in enumerate(E):
    l = roadline[i]; b = l.buffer(e['w'] / 2 + 3)
    if l.distance(riverU) < 1.5: b = b.difference(riverU.buffer(34)); e['over'] = 1
    if e['fly']: continue
    protect.append(b)
for g, _ in rails: protect.append(g.buffer(4).difference(riverU.buffer(34)) if g.distance(riverU) < 1.5 else g.buffer(4))
safe = raster(protect) | raster([Polygon(b[0]) for b in B]) | raster(modelled)
ds = ndimage.distance_transform_edt(~safe) * RES
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
wob = ndimage.gaussian_filter(rng.standard_normal((GH, GW)), 9); wob /= np.abs(wob).max()
depth = 7.2 * sm((46 + wob * 16 - dr) / 34) * sm((ds - 1) / 13)
lk = raster(lakes); dl = ndimage.distance_transform_edt(lk) * RES
depth = np.maximum(depth, np.where(lk, 3.2 * np.clip(dl / 5, 0.55, 1), 0))
depth = np.maximum(depth, 0)
GR = ndimage.gaussian_filter((raster(green) * 0.75 + raster(woods) * 0.55 + raster(pitch) * 0.5 + (dr < 70) * 0.45).clip(0, 1).astype(float), 1.2)
kind = (raster(pitch) * 160).astype(np.uint8)
def ground(): return np.dstack([(GR * 255).astype(np.uint8), (depth * 25).clip(0, 255).astype(np.uint8), kind])

# ---------------------------------------------------------------- trees
occ = raster([Polygon(b[0]) for b in B] + clear + modelled + [railZone] + platforms, 2)
dep2 = np.kron(depth, np.ones((2, 2)))
trees = []; taken = set()
def plant(x, z, kind, gap=4):
    if not (X0 + 5 < x < X1 - 5 and Z0 + 5 < z < Z1 - 5): return
    i, j = int((z - Z0) / 2), int((x - X0) / 2)
    if occ[i, j] or dep2[i, j] > 1.4: return
    c = (int(x // gap), int(z // gap))
    if c in taken: return
    taken.add(c); trees.append((x, z, kind, random.randrange(70, 135)))
def scatter(gs, per, kinds):
    for q in gs:
        q = q.intersection(W)
        if q.is_empty: continue
        x0, z0, x1, z1 = q.bounds; prepare(q)
        for _ in range(int((x1 - x0) * (z1 - z0) / per)):
            x, z = random.uniform(x0, x1), random.uniform(z0, z1)
            if q.contains(Point(x, z)): plant(x, z, random.choice(kinds), 5)
scatter(woods, 60, [0, 0, 0, 1, 2]); scatter(green, 170, [0, 0, 1, 2, 3])
for l in river:                                                           # scrub along the river banks
    for _ in range(int(l.length / 2)):
        p = l.interpolate(random.random() * l.length); a = random.random() * 6.28; d = random.uniform(32, 85); plant(p.x + math.cos(a) * d, p.y + math.sin(a) * d, random.choice([0, 0, 3, 1]), 5)
for i, e in enumerate(E):                                                # street trees
    if e['c'] > 5 or e['fly']: continue
    l = roadline[i]; step = 17 if e['c'] < 4 else 30
    d = random.random() * step
    while d < l.length:
        p = l.interpolate(d); q = l.interpolate(min(d + 1, l.length)); dx, dz = q.x - p.x, q.y - p.y; n = math.hypot(dx, dz) or 1
        s = random.choice([-1, 1]); o = e['w'] / 2 + (3.4 if e['c'] < 4 else 1.7)
        if random.random() < 0.8: plant(p.x - dz / n * o * s, p.y + dx / n * o * s, random.choice([0, 0, 0, 1, 2]) , 6)
        d += step * random.uniform(0.6, 1.5)
for _ in range(30000): plant(random.uniform(X0, X1), random.uniform(Z0, Z1), random.choice([0, 0, 1, 3]), 7)      # back gardens
print('trees', len(trees))

# ---------------------------------------------------------------- bridges, underpasses and everything else that is not flat
nodes, B, trees, depth, extra = rebuild(E, nodes, names, osm, P, W, rails, platforms, B, trees, depth, RES)

# ---------------------------------------------------------------- write
Image.fromarray(ground()).save('public/data/ground.png', optimize=True)
rnd = lambda v: int(round(v * 10))
json.dump(dict(
    world=[X0, Z0, X1, Z1], res=RES, names=names, nodes=[[rnd(x), rnd(z), rnd(y)] for x, z, y in nodes],
    edges=[[e['a'], e['b'], e['c'], rnd(e['w']), e['one'], e['n'], e['fly'] | e.get('over', 0) << 1 | e['net'] << 2 | e['cut'] << 3, [v for p in e['pts'] for v in (rnd(p[0]), rnd(p[1]), rnd(p[2]))]] for e in E],
    rails=[[int(t.get('service') is None and t.get('railway') == 'rail'), [rnd(v) for p in g.coords for v in p]] for g, t in rails],
    platforms=[[rnd(v) for p in q.exterior.coords for v in p] for g in platforms for q in polys(g)],
    lakes=[[rnd(v) for p in q.exterior.coords for v in p] for q in polys(lakeU)],
    greens=[[rnd(v) for p in q.simplify(2).exterior.coords for v in p] for q in green + woods + pitch if q.area > 300 and q.intersects(W)],
    river=[[rnd(v) for p in l.coords for v in p] for l in river],
    areas=[[n, x, z] for n, x, z, *_ in AREAS], kirti=[rnd(kirti[0]), rnd(kirti[1])],
    bridges=extra, places={k: [rnd(v) for p in max(polys(g), key=lambda q: q.area).exterior.coords for v in p] for k, g in special.items()},
), open('public/data/map.json', 'w'), separators=(',', ':'))
b = io.BytesIO(); b.write(struct.pack('<II', len(B), len(trees)))
for ring, fl, fr, sh, rd, rc, ar in B:
    b.write(struct.pack('<BBBB', len(ring), fl, fr, sh | rc << 1 | (min(rd, 15) << 4)))
    for x, z in ring: b.write(struct.pack('<hh', max(-32000, min(32000, rnd(x))), max(-32000, min(32000, rnd(z)))))
for x, z, k, s in trees: b.write(struct.pack('<hhBB', rnd(x), rnd(z), k, s))
open('public/data/city.bin', 'wb').write(b.getvalue())
