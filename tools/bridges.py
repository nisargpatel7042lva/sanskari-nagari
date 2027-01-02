"""The third dimension of the map: flyovers, railway and river bridges, footbridges, underpasses, side streams,
road medians and the bullet train viaduct. build_map.py calls rebuild() just before it writes its files.
OpenStreetMap says where each bridge is and what it crosses; the heights are worked out here, because the map has none."""
import math, heapq, collections
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy import ndimage
from PIL import Image, ImageDraw

TOP = 7.4            # usual height of a flyover deck
FOOT = 6.6           # deck of a footbridge over the railway
DEEP = -4.0          # floor of an underpass
RAMP = 62            # length of the road that goes down to it
TRAIN = 16.5         # deck of the bullet train viaduct
MEDIAN = 0.7         # gap between the two decks of one flyover

S = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))
xz = lambda e: [p[:2] for p in e['pts']]


def cumulative(p):
    c = [0.0]
    for a, b in zip(p, p[1:]): c.append(c[-1] + math.dist(a[:2], b[:2]))
    return c


def resample(p, step):
    out = [p[0]]
    for a, b in zip(p, p[1:]):
        n = max(1, math.ceil(math.dist(a[:2], b[:2]) / step))
        out += [tuple(a[i] + (b[i] - a[i]) * k / n for i in range(len(a))) for k in range(1, n + 1)]
    return out


def rebuild(E, nodes, names, osm, P, W, rails, platforms, B, trees, depth, res):
    X0, Z0, X1, Z1 = W.bounds; tag = lambda e: e.get('tags', {}); nodes = [list(n) for n in nodes]; name = lambda e: names[e['n']]
    ways = {e['id']: e for e in osm if e['type'] == 'way'}
    line = lambda e: LineString([P(g['lat'], g['lon']) for g in e['geometry'] if g])
    railU = unary_union([g for g, _ in rails])

    # ---- 0. Roads are cut at the last corner inside the map. A flyover must go on to the very edge of it
    named = {}
    for e in E:
        if 'lyover' in name(e): named.setdefault(name(e), e)
    spot = {(round(n[0]), round(n[1])): i for i, n in enumerate(nodes)}; into = W.buffer(-0.5)
    for w, e in ways.items():
        t = tag(e)
        if t.get('highway') not in ('trunk', 'primary', 'secondary') or t.get('name') not in named: continue
        q = [P(g['lat'], g['lon']) for g in e['geometry'] if g]; like = named[t['name']]
        for a, b in list(zip(q, q[1:])) + [(b, a) for a, b in zip(q, q[1:])]:
            k = (round(a[0]), round(a[1]))
            if not into.contains(Point(a)) or W.contains(Point(b)) or k not in spot: continue
            c = LineString([a, b]).intersection(into).coords[-1]; n, m = spot[k], len(nodes); nodes.append([c[0], c[1], 0]); on = q.index(a) < q.index(b)
            E.append(dict(like, a=n if on else m, b=m if on else n, pts=[(*a, 0), (*c, 0)] if on else [(*c, 0), (*a, 0)], wid=w, net=1, br=True, one=int(t.get('oneway') == 'yes')))

    # ---- 1. What is really up in the air? Something named a flyover, or a bridge which crosses a railway or a street
    flat = [LineString(xz(e)) for e in E]; tree = STRtree(flat); ground = [not e['br'] and 'lyover' not in name(e) for e in E]
    by = collections.defaultdict(list)
    for i, e in enumerate(E): by[e['wid']].append(i)
    def crosses(w):
        l = line(ways[w]).intersection(W); own = set(ways[w]['nodes'])
        if l.is_empty: return False
        if l.intersects(railU): return True
        return any(ground[j] and E[j]['c'] < 6 and flat[j].crosses(l) and not own & set(ways[E[j]['wid']]['nodes']) for j in tree.query(l, 'crosses'))
    for w, l in by.items():
        t = tag(ways[w]); up = 'lyover' in t.get('name', '') or (t.get('bridge') == 'yes' and crosses(w))
        for i in l:
            E[i]['fly'] = int(up)
            if up: E[i]['over'] = 0
    fly = [i for i, e in enumerate(E) if e['fly']]; drive = [i for i in fly if E[i]['c'] < 6]; walk = [i for i in fly if E[i]['c'] == 6]
    print('in the air:', sorted({name(E[i]) or f"way {E[i]['wid']}" for i in fly}))

    # ---- 2. Heights: distance along the deck to the nearest place where it stands on the ground
    for i in fly: E[i]['pts'] = [(p[0], p[1], 0) for p in resample(xz(E[i]), 10 if E[i]['c'] < 6 else 4)]
    beyond = {}; tails = []                                      # a flyover that leaves the map goes on outside it
    for i in drive:
        l = line(ways[E[i]['wid']])
        for n, k, j in ((E[i]['a'], 0, 1), (E[i]['b'], -1, -2)):
            p, q = E[i]['pts'][k][:2], E[i]['pts'][j][:2]; s0, s1 = l.project(Point(p)), l.project(Point(q)); c = [v for v in l.coords if (l.project(Point(v)) - s0) * (s0 - s1) > 0 and math.dist(v, p) > 0.5]
            if s0 < s1: c = c[::-1]
            if not c or W.contains(Point(c[0])): continue
            c = [p] + c; L = cumulative(c)[-1]; d = math.dist(c[-1], c[-2])
            if L < 170: c.append(tuple(c[-1][o] + (c[-1][o] - c[-2][o]) / d * (170 - L) for o in (0, 1)))
            beyond[n] = cumulative(c)[-1]; tails.append((n, c, E[i]['w']))
    def climb(ids, touches):
        adj = collections.defaultdict(list)
        for i in ids:
            e = E[i]; L = cumulative(e['pts'])[-1]; adj[e['a']].append((e['b'], L)); adj[e['b']].append((e['a'], L))
        dist = {n: beyond.get(n, 0) for n in adj if n in touches or len(adj[n]) == 1}; h = [(d, n) for n, d in dist.items()]; heapq.heapify(h)
        while h:
            d, n = heapq.heappop(h)
            if d > dist.get(n, 1e9): continue
            for m, L in adj[n]:
                if d + L < dist.get(m, 1e9): dist[m] = d + L; heapq.heappush(h, (d + L, m))
        group = {}
        for s in adj:
            if s in group: continue
            st = [s]; group[s] = s
            while st:
                for m, _ in adj[st.pop()]:
                    if m not in group: group[m] = s; st.append(m)
        return dist, group
    street = {n for i, e in enumerate(E) if not e['fly'] and e['c'] < 6 for n in (e['a'], e['b'])}
    dist, group = climb(drive, street); far = {}
    for i in drive:
        e = E[i]; c = cumulative(e['pts']); far[i] = [min(dist[e['a']] + s, dist[e['b']] + c[-1] - s) for s in c]
    def at(i, p, l):                                             # a value of list l of edge i at the point nearest to p
        q = E[i]['pts']; c = cumulative(q); s = LineString(xz(E[i])).project(Point(p)); k = max(1, int(np.searchsorted(c, s))); k = min(k, len(c) - 1); t = (s - c[k - 1]) / (c[k] - c[k - 1] or 1); return l[k - 1] + (l[k] - l[k - 1]) * max(0, min(1, t))
    under = collections.defaultdict(list)                        # the crossings of each flyover: how far are they from its ends?
    for i in drive:
        l = LineString(xz(E[i])); hits = [g for g, _ in rails if g.crosses(l)] + [flat[j] for j in tree.query(l, 'crosses') if not E[j]['fly'] and E[j]['c'] < 6]
        for g in hits:
            q = g.intersection(l)
            for p in getattr(q, 'geoms', [q]): under[group[E[i]['a']]].append((at(i, p.centroid.coords[0], far[i]), i, p.centroid.coords[0]))
    reach = {g: max(115, min([185] + [d / 0.74 for d, *_ in under[g]])) for g in set(group.values())}
    for i in drive:
        L = reach[group[E[i]['a']]]; E[i]['pts'] = [(p[0], p[1], TOP * S(d / L)) for p, d in zip(E[i]['pts'], far[i])]
    for g, l in under.items():
        for d, i, p in l:
            y = TOP * S(d / reach[g])
            if y > 4.9: continue
            shut = [j for j in tree.query(Point(p).buffer(1), 'intersects') if not E[j]['fly'] and 3 < E[j]['c'] < 6]   # too low to pass: the lane ends at the ramp
            for j in shut: E[j]['net'] = 0
            print(f'  low: {name(E[i])} {y:.1f} m at', [round(v) for v in p], 'lanes closed:', len(shut))
    stairs, _ = climb(walk, set())
    for i in walk:
        e = E[i]; c = cumulative(e['pts']); L = c[-1]; e['pts'] = [(p[0], p[1], FOOT * max(0, min(1, min(stairs[e['a']] + s, stairs[e['b']] + L - s) / 15))) for p, s in zip(e['pts'], c)]

    # ---- 3. Two decks side by side, one for each direction, become one flyover with a median
    lines = {i: LineString(xz(E[i])) for i in drive}; ids = list(lines); ftree = STRtree([lines[i] for i in ids])
    def heading(l, s): a, b = l.interpolate(max(0, s - 2)), l.interpolate(min(l.length, s + 2)); n = math.dist((a.x, a.y), (b.x, b.y)) or 1; return (b.x - a.x) / n, (b.y - a.y) / n
    def twin(i, p, pool, tr, ls, gap):                            # the other direction of the same road, on the right hand side
        e = E[i]; h = heading(ls[i], ls[i].project(Point(p))); best = None
        for k in tr.query(Point(p).buffer(e['w'] + gap + 4)):
            j = pool[k]; f = E[j]
            if j == i or not f['one'] or f['link'] or f['c'] != e['c']: continue
            s = ls[j].project(Point(p))
            if s < 0.5 or s > ls[j].length - 0.5:
                if Point(p).distance(ls[j]) > e['w'] + gap: continue
            q = ls[j].interpolate(s); d = math.dist(p, (q.x, q.y)); g = heading(ls[j], s)
            if h[0] * g[0] + h[1] * g[1] > -0.9 or d > (e['w'] + f['w']) / 2 + gap or d < 1: continue
            side = ((q.x - p[0]) * -h[1] + (q.y - p[1]) * h[0]) / d
            if side < 0.9: continue
            if not best or d < best[0]: best = (d, j, (q.x, q.y))
        return best
    move = {}; height = {}; paired = {}; wide_gap = collections.Counter()
    for i in drive:
        e = E[i]
        if not e['one'] or e['link']: continue
        for k, p in enumerate(e['pts']):
            t = twin(i, p[:2], ids, ftree, lines, 7)
            if not t: continue
            d, j, q = t; want = (e['w'] + E[j]['w']) / 2 + MEDIAN; soft = S((7 - (d - (e['w'] + E[j]['w']) / 2)) / 3); f = (want - d) / 2 / d * S(far[i][k] / 40) * soft; wide_gap[soft < 0.97] += 1
            move[i, k] = ((p[0] - q[0]) * f, (p[1] - q[1]) * f); height[i, k] = (p[2] + at(j, q, [v[2] for v in E[j]['pts']])) / 2
            if soft >= 0.97: paired[i, k] = 1
    print('points beside the other direction: close', wide_gap[False], 'apart', wide_gap[True]); nd = collections.defaultdict(list); ny = collections.defaultdict(list)
    for i in drive:
        e = E[i]
        for n, k in ((e['a'], 0), (e['b'], len(e['pts']) - 1)):
            if (i, k) in move: nd[n].append(move[i, k]); ny[n].append(height[i, k])
    for i in drive:
        e = E[i]; c = cumulative(e['pts']); L = c[-1]; n = len(e['pts']); out = []
        z = lambda q, v: tuple(sum(a) / len(a) for a in zip(*q)) if q else v
        A, Bb = z(nd[e['a']], (0, 0)), z(nd[e['b']], (0, 0)); ya = np.mean(ny[e['a']]) if ny[e['a']] else None; yb = np.mean(ny[e['b']]) if ny[e['b']] else None
        for k, p in enumerate(e['pts']):
            m = move.get((i, k)); y = height.get((i, k), p[2])
            if m is None: u, v = max(0, 1 - c[k] / 45), max(0, 1 - (L - c[k]) / 45); m = (A[0] * u + Bb[0] * v, A[1] * u + Bb[1] * v)
            if k == 0: m = A; y = ya if ya is not None else y
            if k == n - 1: m = Bb; y = yb if yb is not None else y
            out.append((p[0] + m[0], p[1] + m[1], float(y)))
        e['pts'] = out
    for i in fly:
        for n, p in ((E[i]['a'], E[i]['pts'][0]), (E[i]['b'], E[i]['pts'][-1])): nodes[n] = [p[0], p[1], p[2]]

    # ---- 3a. A slip ramp keeps beside the main deck until it is clear of it
    main = [(i, k) for i in drive for k in range(len(E[i]['pts']) - 1) if not E[i]['link']]; mseg = [LineString([E[i]['pts'][k][:2], E[i]['pts'][k + 1][:2]]) for i, k in main]; mtree = STRtree(mseg)
    for i in drive:
        e = E[i]
        if not e['link']: continue
        add = np.zeros((len(e['pts']), 2))
        for k, p in enumerate(e['pts']):
            js = mtree.query_nearest(Point(p[:2]))
            if not len(js): continue
            j = js[0]; f, n_ = E[main[j][0]], main[j][1]; g = mseg[j]; t = g.project(Point(p[:2])) / (g.length or 1); y = f['pts'][n_][2] + (f['pts'][n_ + 1][2] - f['pts'][n_][2]) * t; d = g.distance(Point(p[:2])); need = f['w'] / 2 + e['w'] / 2 + 1.0; dy = abs(y - p[2])
            if d >= need or dy < 0.15: continue
            u = np.subtract(g.coords[1], g.coords[0]); u = u / (np.hypot(*u) or 1); s_ = np.sign((p[0] - g.coords[0][0]) * -u[1] + (p[1] - g.coords[0][1]) * u[0]) or 1; v = (need - d) * S((dy - 0.15) / 0.6); add[k] = (-u[1] * s_ * v, u[0] * s_ * v)
        if add.any():
            w_ = ndimage.gaussian_filter1d(add, 1.0, axis=0, mode='nearest'); big = np.hypot(*add.T) > np.hypot(*w_.T); w_[big] = add[big]; w_[0] = w_[-1] = 0; e['pts'] = [(p[0] + v[0], p[1] + v[1], p[2]) for p, v in zip(e['pts'], w_)]

    # ---- 3b. Streets beside a ramp: the map draws them so close that they would run through its wall. Move them out
    low_ = [(i, k) for i in drive for k in range(len(E[i]['pts']) - 1) if 0.25 < max(E[i]['pts'][k][2], E[i]['pts'][k + 1][2]) and min(E[i]['pts'][k][2], E[i]['pts'][k + 1][2]) < 5.2]
    seg = [LineString([E[i]['pts'][k][:2], E[i]['pts'][k + 1][:2]]) for i, k in low_]; stree_ = STRtree(seg); moved = 0
    at_ = {}                                                     # first the crossings themselves, then the streets between them
    for i, e in enumerate(E): at_.setdefault(e['a'], []).append((i, 0)); at_.setdefault(e['b'], []).append((i, -1))
    for n, l_ in at_.items():
        if any(E[i]['fly'] or E[i]['br'] for i, _ in l_) or not len(stree_.query(Point(nodes[n][:2]).buffer(9), 'intersects')): continue
        p = nodes[n]
        for _ in range(2):
            best = (0, 0, 0)
            for j in stree_.query(Point(p[:2]).buffer(9), 'intersects'):
                f, g = E[low_[j][0]], seg[j]; u = np.subtract(g.coords[1], g.coords[0]); u = u / (np.hypot(*u) or 1); d = g.distance(Point(p[:2])); w_ = 0
                for i, k in l_:
                    q = E[i]['pts'] if k == 0 else E[i]['pts'][::-1]; h = np.subtract(q[1][:2], q[0][:2]); h = h / (np.hypot(*h) or 1)
                    if abs(u[0] * h[0] + u[1] * h[1]) > 0.8: w_ = max(w_, E[i]['w'])
                if not w_ or d < 0.5: continue
                need = f['w'] / 2 + w_ / 2 + 0.95 - d; s_ = np.sign((p[0] - g.coords[0][0]) * -u[1] + (p[1] - g.coords[0][1]) * u[0]) or 1
                if need > best[0]: best = (min(need, 5), -u[1] * s_, u[0] * s_)
            p[0] += best[1] * best[0]; p[1] += best[2] * best[0]
        for i, k in l_: E[i]['pts'][k] = (p[0], p[1], E[i]['pts'][k][2])
    for i, e in enumerate(E):
        if e['fly'] or e['c'] == 6 or e['br'] or not len(stree_.query(LineString(xz(e)).buffer(e['w'] / 2 + 6), 'intersects')): continue
        q = resample(xz(e), 5); add = np.zeros((len(q), 2)); l = LineString(q)
        for k, p in enumerate(q):
            h = heading(l, l.project(Point(p))); best = 0
            for j in stree_.query(Point(p).buffer(e['w'] / 2 + 6), 'intersects'):
                f, g = E[low_[j][0]], seg[j]; u = np.subtract(g.coords[1], g.coords[0]); u = u / (np.hypot(*u) or 1); d = g.distance(Point(p)); need = f['w'] / 2 + e['w'] / 2 + 0.95
                if abs(u[0] * h[0] + u[1] * h[1]) < 0.8 or d >= need or need - d <= best: continue
                s_ = np.sign((p[0] - g.coords[0][0]) * -u[1] + (p[1] - g.coords[0][1]) * u[0]) or 1; best = need - d; add[k] = (-u[1] * s_ * best, u[0] * s_ * best)
        if not add.any(): continue
        wide_ = add.copy()
        for o in (1, 2): wide_[o:] = np.where(np.hypot(*wide_[o:].T)[:, None] < np.hypot(*add[:-o].T)[:, None] * (1 - o * 0.3), add[:-o] * (1 - o * 0.3), wide_[o:]); wide_[:-o] = np.where(np.hypot(*wide_[:-o].T)[:, None] < np.hypot(*add[o:].T)[:, None] * (1 - o * 0.3), add[o:] * (1 - o * 0.3), wide_[:-o])
        wide_[0] = wide_[-1] = 0; n_ = np.hypot(*wide_.T); wide_ *= np.minimum(1, 5 / np.maximum(n_, 1e-6))[:, None]; e['pts'] = [(p[0] + m[0], p[1] + m[1], 0) for p, m in zip(q, wide_)]; moved += 1
    print('streets moved out from under a ramp:', moved)

    # ---- 4. What is at the edge of the deck: a parapet, nothing (another deck joins here) or the median
    lines = {i: LineString(xz(E[i])) for i in fly}; decks = [lines[i].buffer(E[i]['w'] / 2, cap_style='flat') for i in fly]; dtree = STRtree(decks); lids = list(fly); ltree = STRtree([lines[i] for i in lids])
    edge = {}; joined = 0
    for i in fly:
        e = E[i]; out = []
        for k, (a, b) in enumerate(zip(e['pts'], e['pts'][1:])):
            L = math.dist(a[:2], b[:2]) or 1; dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; r = []
            for s in (1, -1):                                    # 1 = left hand side
                v = 2 if s < 0 and (paired.get((i, k)) or paired.get((i, k + 1))) and e['one'] else 0
                for t in (0.1, 0.5, 0.9):
                    m = [a[o] + (b[o] - a[o]) * t for o in range(3)]; x, z_ = m[0] + dz * s * (e['w'] / 2 + 0.2), m[1] - dx * s * (e['w'] / 2 + 0.2)
                    for q in dtree.query(Point(x, z_), 'intersects'):
                        j = lids[q]
                        if j != i and abs(at(j, (x, z_), [p[2] for p in E[j]['pts']]) - m[2]) < 0.9: v = 1
                r.append(v)
            joined += r[1] == 2; out.append(r[0] * 3 + r[1])
        edge[i] = out

    # ---- 5. Underpasses: the road goes down, and so do the streets that meet it near the mouth
    low = [i for i, e in enumerate(E) if tag(ways[e['wid']]).get('tunnel') == 'yes' and e['c'] < 6]; down = {}
    h = [(0, n) for i in low for n in (E[i]['a'], E[i]['b'])]; adj = collections.defaultdict(list)
    for i, e in enumerate(E):
        if i not in low and e['c'] < 6 and not e['fly']: L = cumulative(e['pts'])[-1]; adj[e['a']].append((e['b'], L, i)); adj[e['b']].append((e['a'], L, i))
    for _, n in h: down[n] = 0
    heapq.heapify(h)
    while h:
        d, n = heapq.heappop(h)
        if d > down[n] or d > RAMP: continue
        for m, L, _ in adj[n]:
            if d + L < down.get(m, 1e9): down[m] = d + L; heapq.heappush(h, (d + L, m))
    dip = lambda d: DEEP * (1 - S(d / RAMP)); cut = []
    for i, e in enumerate(E):
        e['cut'] = 0
        if i in low: e['pts'] = [(p[0], p[1], DEEP) for p in resample(xz(e), 8)]; e['cut'] = 2; continue
        if e['fly'] or e['c'] == 6: continue
        da, db = down.get(e['a'], 1e9), down.get(e['b'], 1e9)
        if min(da, db) >= RAMP: continue
        q = resample(xz(e), 5); c = cumulative(q); e['pts'] = [(p[0], p[1], dip(min(da + s, db + c[-1] - s))) for p, s in zip(q, c)]; e['cut'] = 1; cut.append(i)
    for n, d in down.items():
        if d < RAMP: nodes[n][2] = dip(d)
    half = lambda e: e['w'] / 2 + (2.3 if e['c'] < 4 else 0.3) + 0.3
    roof = unary_union([LineString(xz(E[i])).buffer(half(E[i]), cap_style='flat') for i in low])
    parts = []; deepest = []
    for i in cut:
        e = E[i]
        for a, b in zip(e['pts'], e['pts'][1:]):
            if min(a[2], b[2]) < -0.04: parts.append(LineString([a[:2], b[:2]]).buffer(half(e), cap_style='round' if DEEP + 0.01 < min(a[2], b[2]) and max(a[2], b[2]) < -0.15 else 'flat', quad_segs=3)); deepest.append((a, b, e))
    pit = unary_union(parts).buffer(0.6, join_style='mitre').buffer(-0.6, join_style='mitre').difference(roof.buffer(0.02)) if parts else Polygon(); pit = pit.intersection(W)
    pits = [q.simplify(0.12) for q in getattr(pit, 'geoms', [pit]) if q.area > 4]
    def floor(x, z):                                             # height of the road at the edge of the pit
        b = 1e9; y = 0
        for p, q, e in deepest:
            l = LineString([p[:2], q[:2]]); d = l.distance(Point(x, z)) - half(e)
            if d < b: b = d; t = l.project(Point(x, z)) / (l.length or 1); y = p[2] + (q[2] - p[2]) * t
        return y
    walls = []
    for q in pits:
        for r in [q.exterior, *q.interiors]:
            p = resample([c for c in r.coords], 4); walls.append([(x, z, floor(x, z), int(roof.distance(Point((x + u) / 2, (z + v) / 2)) < 0.4)) for (x, z), (u, v) in zip(p, p[1:] + p[:1])])   # 1: the mouth of the tunnel is from here to the next corner
    tunnels = [[(p[0], p[1]) for p in E[i]['pts']] + [half(E[i])] for i in low]
    hole = unary_union(pits); holes = []
    if not hole.is_empty:
        for i in range(int((X1 - X0) / 240)):
            for j in range(int((Z1 - Z0) / 240) + 1):
                t = box(X0 + i * 240, Z0 + j * 240, X0 + i * 240 + 240, Z0 + j * 240 + 240)
                if t.intersection(hole).area < 0.01: continue
                g = t.difference(hole)
                holes.append((i * 100 + j, [[list(r.coords)[:-1] for r in [q.exterior, *q.interiors]] for q in getattr(g, 'geoms', [g]) if q.area > 0.05]))
    print('underpasses:', len(low), 'streets that go down:', len(cut), 'pits:', len(pits))

    # ---- 6. Side streams and drains which the small bridges cross
    def raster(gs, r=res):
        im = Image.new('L', (int((X1 - X0) / r), int((Z1 - Z0) / r))); d = ImageDraw.Draw(im)
        for g in gs:
            for q in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])):
                if q.geom_type == 'Polygon': d.polygon([((x - X0) / r, (z - Z0) / r) for x, z in q.exterior.coords], fill=255)
        return np.asarray(im) > 0
    small = [line(e) for e in ways.values() if tag(e).get('waterway') in ('river', 'drain', 'stream', 'canal') and 'ishwamitri' not in tag(e).get('name', '') and tag(e).get('tunnel') != 'yes' and line(e).intersects(W)]
    if small:
        sU = unary_union(small); keep = []
        for i, e in enumerate(E):
            if e['fly']: continue
            l = LineString(xz(e)); b = l.buffer(e['w'] / 2 + 2.5)
            if e['br'] and l.distance(sU) < 1: e['over'] = 1; b = b.difference(sU.buffer(17))
            keep.append(b)
        keep += [g.buffer(4) for g, _ in rails]
        dr = ndimage.distance_transform_edt(~raster([sU.buffer(1.5)])) * res; ds = ndimage.distance_transform_edt(~raster(keep)) * res; db = ndimage.distance_transform_edt(~raster([Polygon(b[0]) for b in B])) * res
        sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
        depth = np.maximum(depth, 5.4 * sm((17 - dr) / 13) * sm((ds - 1) / 9) * sm((db - 3) / 8))

    # Small streets that the map leads straight into a stream get a bridge too (not the steps and paths of Sursagar)
    for e in E:
        if e['fly'] or e['c'] > 5 or e.get('over') or min(p[2] for p in e['pts']) < -0.04: continue
        q = [p for p in resample(xz(e), 2) if X0 < p[0] < X1 and Z0 < p[1] < Z1]
        if any(depth[min(int((z - Z0) / res), depth.shape[0] - 1), min(int((x - X0) / res), depth.shape[1] - 1)] > 0.9 and math.dist((x, z), (1650, 500)) > 260 for x, z in q): e['over'] = 1

    # ---- 7. Pillars. They never stand on a street or a railway line
    solid = [LineString(xz(e)).buffer(e['w'] / 2 + 1.1) for e in E if not e['fly'] and e['c'] < 6 and not (e['cut'] == 2)] + [g.buffer(2.6) for g, _ in rails] + [hole.buffer(1)]; stree = STRtree(solid)
    free = lambda x, z, r=0.9: not len(stree.query(Point(x, z).buffer(r), 'intersects'))
    piers = []; mids = []
    for i in fly:
        e = E[i]; l = lines[i]; n = len(e['pts']); ys = [p[2] for p in e['pts']]; foot = e['c'] == 6; s = 8 if foot else 14
        while s < l.length:
            done = False
            for o in ((0, 3, -3, 6, -6) if foot else (0, 3, -3, 6, -6, 9, -9, 12, -12)):
                if not 1 < s + o < l.length - 1: continue
                p = l.interpolate(s + o); h = heading(l, s + o); y = at(i, (p.x, p.y), ys); k = int(np.searchsorted(cumulative(e['pts']), s + o)) - 1; k = max(0, min(n - 2, k))
                if y < (2.2 if foot else 4.1): done = True; break
                both = edge[i][k] % 3 == 2
                if both:
                    t = twin(i, (p.x, p.y), lids, ltree, lines, 7)
                    if t and i > t[1]: done = True; break                                # the other deck puts it there
                    if not t: both = False
                x, z = (p.x, p.y) if not both else ((p.x + t[2][0]) / 2, (p.y + t[2][1]) / 2)
                if not free(x, z, 0.5 if foot else 1.0): continue
                piers.append((x, z, y, math.atan2(h[0], h[1]), (e['w'] + E[t[1]]['w'] + MEDIAN) if both else e['w'], 2 if foot else int(name(e).startswith('Atal')))); done = True; break
            s += 12 if foot else 27

    # ---- 8. The bullet train viaduct along the railway
    hs = [line(e) for e in ways.values() if tag(e).get('construction:railway') == 'rail' or tag(e).get('construction') == 'rail' and 'high-speed' in tag(e).get('name:en', '').lower()]
    train = []; tp = []; shade = Polygon()
    if hs:
        m = unary_union(hs); from shapely.ops import linemerge
        m = linemerge(m) if m.geom_type != 'LineString' else m; g = m.intersection(box(X0 - 700, Z0 - 700, X1 + 700, Z1 + 700)); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.length)
        raw = [g.interpolate(s) for s in np.arange(0, g.length, 10)]; a = np.array([(p.x, p.y) for p in raw]); a = np.stack([ndimage.gaussian_filter1d(a[:, k], 9, mode='nearest') for k in (0, 1)], 1); train = [tuple(p) for p in a]; t = LineString(train); shade = t.buffer(6.6)
        allr = STRtree([LineString(xz(e)).buffer(e['w'] / 2 + 1.4) for e in E if e['c'] < 6] + [q.buffer(2.6) for q, _ in rails]); s = 20
        while s < t.length:
            for o in (0, 4, -4, 8, -8, 12, -12, 15):
                p = t.interpolate(s + o)
                if not len(allr.query(p.buffer(1.5), 'intersects')): h = heading(t, s + o); tp.append((p.x, p.y, math.atan2(h[0], h[1]))); break
            s += 35
    print('pillars:', len(piers), 'and', len(tp), 'for the train;', round(len(train) / 100, 1), 'km of viaduct')

    # ---- 9. Medians of wide streets
    fl = [i for i, e in enumerate(E) if e['one'] and not e['fly'] and not e['cut'] and not e.get('over') and not e['link'] and e['c'] < 4]; fls = {i: LineString(xz(E[i])) for i in fl}; fltree = STRtree([fls[i] for i in fl])
    allflat = [i for i, e in enumerate(E) if not e['fly'] and e['c'] < 6]; aflat = STRtree([LineString(xz(E[i])).buffer(E[i]['w'] / 2 + 1.5) for i in allflat]); medians = []
    for i in fl:
        l = fls[i]; run = []
        def flush():
            if len(run) > 2: medians.append(list(run))
            run.clear()
        for s in np.arange(2, l.length - 1.5, 5):
            p = l.interpolate(s); t = twin(i, (p.x, p.y), fl, fltree, fls, 9)
            if not t or t[1] < i: flush(); continue
            g = t[0] - (E[i]['w'] + E[t[1]]['w']) / 2; m = ((p.x + t[2][0]) / 2, (p.y + t[2][1]) / 2); w = max(0.5, g - 0.1)
            if any(allflat[q] not in (i, t[1]) and not (E[allflat[q]]['one'] and E[allflat[q]]['c'] == E[i]['c'] and abs(np.dot(heading(l, s), heading(LineString(xz(E[allflat[q]])), LineString(xz(E[allflat[q]])).project(Point(m))))) > 0.95) for q in aflat.query(Point(m), 'intersects')) or depth[int((m[1] - Z0) / res) % depth.shape[0], int((m[0] - X0) / res) % depth.shape[1]] > 0.3: flush(); continue
            run.append((*m, w))
        flush()
    thin = lambda m: [m[0]] + [q for a, q, b in zip(m, m[1:], m[2:]) if LineString([a[:2], b[:2]]).distance(Point(q[:2])) > 0.12 or abs(q[2] - (a[2] + b[2]) / 2) > 0.15] + [m[-1]]
    medians = [thin(thin(thin(m))) for m in medians]
    print('medians:', len(medians), round(sum(cumulative(m)[-1] for m in medians) / 1000, 1), 'km', sum(map(len, medians)), 'points')

    # ---- 10. The solar roof of the Akota bridge stands over the river
    solar = []; river = unary_union([line(e) for e in ways.values() if 'ishwamitri' in tag(e).get('name', '') and tag(e).get('waterway') == 'river'])
    for i in drive:
        e = E[i]
        if name(e) != 'Akota Bridge' or not lines[i].intersects(river) or solar: continue
        l = lines[i]; c = l.project(l.intersection(river).centroid)
        for s in np.arange(c - 126, c + 127, 6):
            p = l.interpolate(s); t = twin(i, (p.x, p.y), lids, ltree, lines, 9)
            if t: solar.append(((p.x + t[2][0]) / 2, (p.y + t[2][1]) / 2, at(i, (p.x, p.y), [q[2] for q in e['pts']])))

    # ---- 11. Name boards where a flyover begins
    signs = []; seen = set()
    for i in drive:
        e = E[i]; n = name(e)
        for node, k, j in ((e['a'], 0, 1), (e['b'], -1, -2)):
            if not n or node not in street or (k and e['one']) or (n, round(nodes[node][0] / 60), round(nodes[node][1] / 60)) in seen or e['link']: continue
            a, b = e['pts'][k], e['pts'][j]; L = math.dist(a[:2], b[:2]) or 1; seen.add((n, round(a[0] / 60), round(a[1] / 60))); signs.append((n, a[0], a[1], (b[0] - a[0]) / L, (b[1] - a[1]) / L, e['w']))
    print('signs:', [(s[0], round(s[1]), round(s[2])) for s in signs])

    # ---- 12. Houses and trees which are now in the way
    low_deck = STRtree([d for d in decks]); pins = STRtree([Point(p[0], p[1]).buffer(2.2) for p in tp] + [Point(p[0], p[1]).buffer(1.3) for p in piers]); gone = collections.Counter(); B2 = []
    for b in B:
        q = Polygon(b[0]).buffer(0); why = None
        if b[1] * 3.2 + 0.9 > TRAIN - 4 and q.intersects(shade): why = 'train'
        elif any(decks[k].intersection(q).area > 0.5 and b[1] * 3.2 + 0.9 > min(p[2] for p in E[fly[k]]['pts']) for k in low_deck.query(q, 'intersects')): why = 'deck'
        elif len(pins.query(q, 'intersects')): why = 'pillar'
        elif pits and hole.buffer(0.3).intersects(q): why = 'pit'
        if why: gone[why] += 1
        else: B2.append(b)
    dbig = STRtree([d.buffer(1.6) for d in decks]); near = hole.buffer(1.2); T2 = []
    for t in trees:
        p = Point(t[0], t[1]); r, c = int((t[1] - Z0) / res), int((t[0] - X0) / res)
        if len(dbig.query(p, 'intersects')) or near.contains(p) or roof.buffer(1).contains(p) or depth[r, c] > 1.4 or shade.contains(p): continue
        T2.append(t)
    print('houses taken away:', dict(gone), 'trees:', len(trees) - len(T2)); walks = []
    r1 = lambda v: int(round(v * 10)); pt = lambda l: [r1(v) for p in l for v in p]
    extra = dict(edge={str(i): v for i, v in edge.items()}, piers=[[r1(p[0]), r1(p[1]), r1(p[2]), round(p[3], 3), r1(p[4]), p[5]] for p in piers], train=pt(train), trainPiers=[[r1(p[0]), r1(p[1]), round(p[2], 3)] for p in tp],
                 walls=[[v for x, z, y, f in w for v in (r1(x), r1(z), r1(y), f)] for w in walls], tunnels=[[pt(t[:-1]), r1(t[-1])] for t in tunnels], holes=[[k, [[pt(r) for r in q] for q in g]] for k, g in holes],
                 medians=[pt(m) for m in medians], tails=[[pt([(x, z, nodes[n][2] * S(1 - s / beyond[n])) for (x, z), s in zip(q, cumulative(q))]), r1(w)] for n, c, w in tails if sum(n in (E[i]['a'], E[i]['b']) for i in drive) == 1 for q in [resample([tuple(nodes[n][:2])] + c[1:], 12)]], solar=pt(solar), signs=[[s[0], r1(s[1]), r1(s[2]), round(s[3], 3), round(s[4], 3), r1(s[5])] for s in signs])
    return nodes, B2, T2, depth, extra
