# blender -b -P cars.py -- <work dir> <out.glb>   Cars as smooth bodies with cut wheel arches, lamps, grilles and door lines.
import bpy, sys, math, os
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[1]; bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context; mats = {}
def mat(n):
    if n not in mats: mats[n] = bpy.data.materials.new(n)
    return mats[n]
def obj(name, v, f, mn=('paint',), mi=None):   # points come as x (right), y (up), z (forward)
    me = bpy.data.meshes.new(name); me.from_pydata([(x, -z, y) for x, y, z in v], [], f); [me.materials.append(mat(q)) for q in mn]
    if mi: me.polygons.foreach_set('material_index', mi)
    o = bpy.data.objects.new(name, me); C.collection.objects.link(o); return o
def active(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active = o
def fix(o): active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
def apply(o): active(o); [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]
def cut(o, k, op='DIFFERENCE'):
    q = o.modifiers.new('b', 'BOOLEAN'); q.object = k; q.operation = op; q.solver = 'EXACT'
    try: q.material_mode = 'TRANSFER'
    except Exception: pass
    apply(o); bpy.data.objects.remove(k)
def prism(poly, axis, a, b, m):   # poly in (z, y) pushed along x, or (x, y) pushed along z
    n = len(poly); P = (lambda p, t: (t, p[1], p[0])) if axis == 'x' else (lambda p, t: (p[0], p[1], t)); o = obj('k', [P(p, a) for p in poly] + [P(p, b) for p in poly], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], (m,)); fix(o); return o
def tube(x, y, z, r, w, m, n=28): return prism([(z + math.cos(i * 2 * math.pi / n) * r, y + math.sin(i * 2 * math.pi / n) * r) for i in range(n)], 'x', x - w / 2, x + w / 2, m)
def rounded(x0, y0, x1, y1, r, sk=0):
    o = []
    for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(4): t = math.radians(a + i * 30); X, Y = cx + math.cos(t) * r, cy + math.sin(t) * r; o.append((X + sk * (Y - y0), Y))
    return o
def box(x, y, z, w, h, d, m, bev=0.02):
    o = obj('p', [(x + i * w / 2, y + j * h / 2, z + k * d / 2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], (m,)); fix(o)
    if bev: q = o.modifiers.new('v', 'BEVEL'); q.width = min(bev, w / 2.2, h / 2.2, d / 2.2); q.segments = 2; apply(o)
    return o

def car(name, L, W, H, hood, belt, wb, wr, clear, tail='hatch', nose=0.72, upright=0.0, wx=None, extras=()):
    f, w = L / 2, W / 2; c0 = f - hood; rake = (H - belt) * (0.95 - upright); R0 = c0 - rake; wt = w * (0.80 + upright * 0.12); parts = []; hy = belt * (0.97 if upright < 0.3 else 1.0); bb = clear + 0.02
    # stations from back to front: z, width, bottom, belt, top, kind
    if tail == 'sedan': S = [(-f, .86, bb + .2, belt * .86, belt * .92, 'b'), (-f + .05, .93, bb + .1, belt * .95, belt * 1.03, 'b'), (-f + .22, .97, bb, belt * .99, belt * 1.065, 'b'), (-f + .62, .99, bb, belt, belt * 1.06, 'w'), (-f + 1.18, 1, bb, belt, H - .05, 'c')]; back = -f + 1.18
    elif tail == 'hatch': S = [(-f, .88, bb + .16, belt * .82, belt * .86, 'b'), (-f + .05, .95, bb + .06, belt * .95, belt * .99, 'b'), (-f + .13, .97, bb, belt, belt * 1.03, 'w'), (-f + .42, .99, bb, belt, H - .07, 'c')]; back = -f + .42
    else: S = [(-f, .92, bb + .12, belt * .9, belt * .94, 'b'), (-f + .04, .97, bb + .03, belt * .98, belt * 1.0, 'b'), (-f + .08, .985, bb, belt, belt * 1.02, 'w'), (-f + .2, .99, bb, belt, H - .04, 'c')]; back = -f + .2
    mid = (back + R0) / 2; B = 0.05 * L * 0.1 + (-0.02 if tail != 'sedan' else -0.12); S += [((back * .55 + B * .45), 1, bb, belt, H - .012, 'c'), (B - .045, 1.005, bb, belt, H, 'p'), (B + .045, 1.005, bb, belt, H, 'c'), (R0, 1, bb, belt, H - .045, 'c')]
    S += [(c0, .995, bb, belt * .995, belt + .035, 'w'), (c0 + .12, .99, bb, belt * .985, belt * 1.0 + .02, 'b'), ((c0 + f) / 2 + .05, .985, bb, hy * .97, hy + .005, 'b'), (f - .3, .96, bb, hy * (.9 if upright < .3 else .98), hy * (.945 if upright < .3 else 1.0), 'b'), (f - .08, .9, bb + .03, belt * nose * 1.06, belt * nose * 1.13, 'b'), (f, .82, bb + .1, belt * nose * .9, belt * nose * .96, 'b')]
    V, F, M = [], [], []; names = ['paint', 'glass', 'dark']; n = 11
    for z, k, y0, yb, yt, kd in S:
        a = w * k; m = y0 + (yb - y0) * .5; r = [(0, y0), (a * .72, y0), (a * .94, y0 + .05), (a * .995, y0 + (yb - y0) * .3), (a * 1.0, m + .06), (a * .985, yb - .07), (a * .945, yb)]
        if kd in 'cp': r += [(wt * k, yt - .105), (wt * k * .9, yt - .02), (wt * .5, yt + .004), (0, yt + .012)]
        elif kd == 'w': r += [(a * .87, yt - .012), (a * .79, yt - .004), (a * .42, yt + .02), (0, yt + .03)]
        else: r += [(a * .84, yt - .012), (a * .7, yt + .0), (a * .38, yt + .014), (0, yt + .02)]
        V += [(x, y, z) for x, y in r]
    for i in range(len(S) - 1):
        a, b = S[i][5], S[i + 1][5]
        for j in range(n - 1):
            m = 0; q = i * n + j
            if j == 6 and a in 'cp' and b in 'cp': m = 1
            if j == 6 and a == 'p': m = 2
            if j == 6 and ((a == 'w' and b == 'c' and tail != 'box') or (a == 'c' and b == 'w')): m = 1
            if j in (8, 9) and ((a == 'w' and b == 'c') or (a == 'c' and b == 'w')): m = 1
            F.append((q, q + 1, q + n + 1, q + n)); M.append(m)
    for i in (0, len(S) - 1): F.append(tuple(i * n + j for j in range(n))); M.append(0)
    o = obj(name, V, F, names, M); me = o.data; cr = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); idx = {tuple(sorted(e.vertices)): e.index for e in me.edges}
    for i in range(len(S) - 1):
        for j, v in ((6, .75), (7, .55 if S[i][5] in 'cpw' else .1), (8, .5 if 'w' in (S[i][5], S[i + 1][5]) else .1), (2, .3)):
            e = idx.get(tuple(sorted((i * n + j, i * n + n + j))));  cr.data[e].value = v
    for i, s in enumerate(S):
        if s[5] in 'wp' or i and S[i - 1][5] == 'p' or s[0] in (R0, back):
            for j in range(6, 10): e = idx.get(tuple(sorted((i * n + j, i * n + j + 1)))); cr.data[e].value = .8 if s[5] == 'w' else .55
    q = o.modifiers.new('m', 'MIRROR'); q.use_clip = True; q.merge_threshold = .001; q = o.modifiers.new('s', 'SUBSURF'); q.levels = 2; apply(o); fix(o)
    shell = o.copy(); shell.data = o.data.copy(); C.collection.objects.link(shell)
    def skin(poly, axis, a, b, m, out=.004):   # a piece of the body surface itself, slightly raised
        p = shell.copy(); p.data = shell.data.copy(); C.collection.objects.link(p); q = p.modifiers.new('d', 'DISPLACE'); q.strength = out; q.mid_level = 0; apply(p); cut(p, prism(poly, axis, a, b, m), 'INTERSECT'); p.data.materials.clear(); p.data.materials.append(mat(m)); p.data.polygons.foreach_set('material_index', [0] * len(p.data.polygons)); parts.append(p)
    both = lambda poly, axis, a, b, m, out=.004: (skin(poly, axis, a, b, m, out), skin([(-x, y) for x, y in poly][::-1], axis, a, b, m, out)) if axis == 'z' else (skin(poly, axis, a, b, m, out), skin(poly, axis, -b, -a, m, out))
    for z in (wb / 2, -wb / 2): cut(o, tube(0, wr, z, wr * 1.17, W * 1.3, 'dark'))
    ny = belt * nose
    if name in ('thar', 'jeep'):
        for s in (-1, 1): d = tube(0, ny * .92, 0, .12, .1, 'head'); d.rotation_euler = (0, 0, math.pi / 2); d.location = (s * w * .62, -(f + .015), 0); active(d); bpy.ops.object.transform_apply(location=True, rotation=True); parts.append(d)
        for i in range(-3, 4): skin(rounded(i * .1 - .028, ny * .72, i * .1 + .028, ny * 1.08, .025), 'z', f - .3, f + .2, 'dark', .006)
    else:
        both(rounded(w * .5, ny * .73, w * .93, ny * .93, .05, -.35), 'z', f - .42, f + .2, 'head'); skin(rounded(-w * .46, ny * .76, w * .46, ny * .9, .03), 'z', f - .3, f + .2, 'dark'); skin(rounded(-w * .4, ny * .82, w * .4, ny * .845, .01), 'z', f - .3, f + .2, 'chrome', .012)
    skin([(-w, clear - .1), (w, clear - .1), (w, clear + .15), (-w, clear + .15)], 'z', f - .5, f + .2, 'dark'); skin(rounded(-w * .6, clear + .1, w * .6, ny * .62, .05), 'z', f - .3, f + .2, 'dark', .006); skin([(-w, clear - .1), (w, clear - .1), (w, clear + .2), (-w, clear + .2)], 'z', -f - .2, -f + .4, 'dark')
    th = (.6, .84) if tail == 'sedan' else (.62, .98); both(rounded(w * (.55 if tail == 'sedan' else .74), belt * th[0], w * 1.05, belt * th[1], .04), 'z', -f - .2, -f + .3, 'tail'); parts.append(box(0, belt * .6, -f + .0, .5, .13, .03, 'plate', .008)); parts.append(box(0, clear + .24, f + .012, .5, .12, .03, 'plate', .008))
    side = [(-wb / 2 + wr * 1.2, clear - .1), (wb / 2 - wr * 1.2, clear - .1), (wb / 2 - wr * 1.2, clear + .1), (-wb / 2 + wr * 1.2, clear + .1)]; both(side, 'x', w * .6, w * 1.3, 'dark')
    top = belt - .01; g = .0055; lines = [[(B - g, clear + .12), (B + g, clear + .12), (B + g, top), (B - g, top)], [(R0 + rake * .72 - g, clear + .12), (R0 + rake * .72 + g, clear + .12), (R0 + rake * .8 + g, top), (R0 + rake * .8 - g, top)], [(-wb / 2 + wr * 1.25 - g, clear + .3), (-wb / 2 + wr * 1.25 + g, clear + .3), (-wb / 2 + wr * .95 + g, top), (-wb / 2 + wr * .95 - g, top)], [(B, clear + .12), (R0 + rake * .72, clear + .12), (R0 + rake * .72, clear + .131), (B, clear + .131)]]
    for p in lines: both(p, 'x', w * .6, w * 1.3, 'line', .003)
    skin([(c0 + .1, 0), (c0 + .1 + .008, 0), (c0 + .1 + .008, 3), (c0 + .1, 3)], 'x', -w * .78, w * .78, 'line', .003) if upright < 2 else None
    for s in (-1, 1):
        parts.append(box(s * (w + .09), belt + .07, c0 - rake * .35, .2, .14, .1, 'paint', .035)); parts.append(box(s * (w + .02), belt + .01, c0 - rake * .35, .12, .03, .05, 'dark', .01))
        for z in (B + .1 + .12, -wb / 2 + wr * 1.3 + .1): parts.append(box(s * w * .996, belt - .13, z, .035, .03, .17, 'paint' if name != 'thar' else 'dark', .01))
        if tail != 'sedan' and name != 'thar': parts.append(box(s * wt * .7, H + .012, (back + R0) / 2, .035, .04, (R0 - back) * .7, 'dark', .012))
    if name == 'thar':
        t = tube(0, belt * .98, 0, .37, .22, 'dark'); t.rotation_euler = (0, 0, math.pi / 2); t.location = (0, f + .1, 0); active(t); bpy.ops.object.transform_apply(location=True, rotation=True); parts.append(t); parts.append(box(0, clear + .16, f + .1, W * .86, .16, .16, 'dark', .04))
        for s in (-1, 1):
            for z in (wb / 2, -wb / 2): parts.append(box(s * (w + .03), wr * 2.12, z, .2, .045, wr * 2.5, 'dark', .02))
    if name == 'police':
        both([(-f + .1, belt * .6), (f - .3, belt * .6), (f - .3, belt * .78), (-f + .1, belt * .78)], 'x', w * .6, w * 1.3, 'blue', .002); both([(-f + .1, belt * .55), (f - .3, belt * .55), (f - .3, belt * .59), (-f + .1, belt * .59)], 'x', w * .6, w * 1.3, 'red', .002)
        parts += [box(0, H + .05, .1, 1.25, .06, .28, 'dark'), box(-.34, H + .13, .1, .54, .13, .24, 'siren1', .04), box(.34, H + .13, .1, .54, .13, .24, 'siren2', .04)]
    bpy.data.objects.remove(shell)
    for p in parts + [o]:
        for q in p.data.polygons: q.use_smooth = True
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts + [o]]; C.view_layer.objects.active = o; bpy.ops.object.join(); o.name = name
    q = o.modifiers.new('t', 'TRIANGULATE'); apply(o); q = o.modifiers.new('l', 'DECIMATE'); q.decimate_type = 'COLLAPSE'; q.ratio = min(1, 6500 / max(1, len(o.data.polygons))); apply(o); active(o)
    try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    except Exception: pass
    return len(o.data.polygons)
n = [car('hatch', 3.7, 1.66, 1.5, .92, .95, 2.35, .3, .2, 'hatch'), car('sedan', 4.4, 1.74, 1.46, 1.2, .93, 2.6, .31, .2, 'sedan'), car('suv', 4.5, 1.86, 1.8, 1.15, 1.13, 2.7, .37, .28, 'hatch', .8, .3), car('thar', 3.9, 1.76, 1.84, 1.35, 1.14, 2.45, .4, .36, 'box', .93, .62), car('police', 4.2, 1.8, 1.84, 1.1, 1.13, 2.6, .36, .3, 'hatch', .8, .3)]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, use_selection=True, export_texcoords=False, export_animations=False)
open(OUT + '.log', 'w').write(f'{n} faces {os.path.getsize(OUT)} bytes')
