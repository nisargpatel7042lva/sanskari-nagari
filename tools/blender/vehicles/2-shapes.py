# blender-launcher -b -P 2-shapes.py -- <name>...   Open models -> plain arrays: body at three levels of detail and a wheel, front +z, metres.
import bpy, sys, os, math, re, json, bmesh, traceback
import numpy as np
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(H + '/out', exist_ok=True)
def lin(c): return tuple(int(round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))) for v in c[:3])
# kind: paint (takes the vehicle's colour), glass, rubber, chrome, cloth, plastic, lamp; 'cell:' = keeps its picture; 'flat:' = one colour read from its picture
DZ = {'body$|bodycolor': 'paint', 'glass_rim|07_': 'rubber', 'glass$|GLASS': 'glass', 'headlights$': 'lamp@cell:lamps', 'bottom$': 'plastic@cell:dz', 'tier': 'rubber@cell:tyre'}
M = {
 'sedan': dict(src='29', front='-x', len=4.4, drop='void', mats=DZ, tyre='tier'),
 'suv': dict(src='188', front='-x', len=4.4, drop='void', mats=DZ, tyre='tier'),
 'hatch': dict(src='42', front='-x', len=3.75, drop='INTERIOR', mats={'GLASS': 'glass', 'MODERNHATCH_body': 'body@cell:hatch'}, lamps='headlights', tyre='wheel_'),
 'jeep': dict(src='66', front='-y', len=4.0, drop='helm', mats={'Glass': 'glass', 'UAZ': 'body@cell:jeep'}, tyre='wheel'),
 'ambassador': dict(src='47', front='+x', len=4.3, drop='', mats={'blinn1': 'body@cell:amby', 'blinn2': 'glass'}, tyre='Wheel'),
 'tempo': dict(src='20', front='+x', len=None, scale=.0251, drop='Cargo|GENERIC_BADGES|Numberplate|INTERIOR|Glass_|glass_rear|lights_Glass|Spare', mats={'bodycolor': 'paint', 'GLASS_CLEAN': 'glass', 'UCB_BOTTOM': 'plastic@cell:lct', 'tier_1o': 'rubber@cell:tyre2', 'wheel_truck': 'chrome@cell:rim2'}, lamps='Headlights|Taillights', tyre='tier_1o'),
 'bus': dict(src='2', front='+x', len=10.4, wide=1.1, drop="'seat'|'wood'|1616862037160", mats={'light$': 'lamp#f4f1e6', 'standard21$|standard111$|standard2$': 'paint', 'glass': 'glass', 'material': 'rubber@cell:buswheel', 'chrome': 'chrome', 'standard11$': 'plastic#b9bcbc', 'standard$|standard11111|standard1111$': 'paint#f4f1e8', '.': 'plastic'}, tyre="'material"),
 'rickshaw': dict(src='b19', front='+y', len=2.75, drop='', cut='Windscreens|Visor', mats={'body': 'paint', 'Windscreens': 'glass', 'headlight': 'lamp#f4f1e6', 'Canopy': 'cloth#eab308', 'conopy': 'cloth#1b1c1b', 'Metal|Tyres': 'flat', '.': 'cloth@flat'}, tyre='Tyres'),
 'bike2': dict(src='b0', front='+y', len=2.0, drop='', mats={'glass': 'glass', 'luces': 'lamp@flat', 'caucho': 'rubber#141414', 'plastico_0|aluminio_0': 'deco@flat', '.': 'deco@flat'}, tyre='caucho'),
 'bike': dict(src='b47', front='-y', len=2.1, drop='acmat_10|acmat_9|acmat_18', mats={'acmat_11$': 'paint', 'acmat_12$': 'lamp#e9e6da', 'acmat_7$': 'lamp#b01510', 'acmat_19$|acmat_13$': 'plastic#d9731a', 'acmat_(2|6|15|20|21|22|23|5)$': 'chrome#b9bdc1', 'acmat_8$': 'cloth', '.': 'rubber'}, tyre='acmat_4'),
 'scooter': dict(src='230', front='-y', len=1.78, drop='Badge|material_0', mats={'Paint': 'paint', 'Chrome': 'chrome#c9ccce', 'Tire|Caulk': 'rubber#1a1a1a', 'Underside': 'plastic', 'Leather_0': 'cloth#2a1a12', 'Leather': 'cloth#4a2c1e', 'Headlight|Dash': 'lamp#f1ecdc'}, tyre='Tire'),
}
TRI = {'body': (6000, 1900, 520), 'wheel': (700, 260)}
def islands(me):
    n = len(me.vertices); p = np.arange(n); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    while True:
        a, b = p[e[:, 0]], p[e[:, 1]]; m = np.minimum(a, b); q = p.copy(); np.minimum.at(q, a, m); np.minimum.at(q, b, m); q = q[q]
        if (q == p).all(): return p
        p = q
def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def sub(src, keep, name):   # a new object with only the faces that are wanted
    o = src.copy(); o.data = src.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def out(o, tris, angle=38, small=0):
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(q.data); k = len(bm.faces); bm.free()
    if small:   # far away nobody sees the rivets
        P = co(q.data); _, inv = np.unique(islands(q.data), return_inverse=True); a = np.full((inv.max() + 1, 3), 1e9); z = -a; np.minimum.at(a, inv, P); np.maximum.at(z, inv, P); tiny = np.linalg.norm(z - a, axis=1) < small; bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if tiny[inv[v.index]]], context='VERTS'); k = len(bm.faces); bm.to_mesh(q.data); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q
    if k > tris: m = q.modifiers.new('d', 'DECIMATE'); m.ratio = tris / k; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    me = q.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle)); me.update(); n = len(me.loops)
    v = np.empty(n, int); me.loops.foreach_get('vertex_index', v); N = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); uv = np.zeros(n * 2, np.float32)
    if me.uv_layers: me.uv_layers[0].uv.foreach_get('vector', uv)
    mi = np.empty(len(me.polygons), int); me.polygons.foreach_get('material_index', mi); P = co(me)[v]; assert n == 3 * len(mi)
    w = lambda a: np.stack([-a[:, 0], a[:, 2], a[:, 1]], 1)   # here: x right, y forward, z up -> the game: x left of the driver's view mirrored back, y up, z forward
    return dict(p=w(P), n=w(N), uv=uv.reshape(-1, 2), m=np.repeat(mi, 3)), k
def run(name):
    c = M[name]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{H}/src/{c['src']}.glb"); S = bpy.context.scene; bpy.context.view_layer.update(); obs = []; slots = {}; pics = {}
    a = {'-y': math.pi, '+y': 0, '+x': math.pi / 2, '-x': -math.pi / 2}[c['front']]; R = Matrix.Rotation(a, 4, 'Z')
    for o in list(S.objects):
        if o.type != 'MESH' or not o.data.polygons: continue
        src = o.data.materials[0]; mn = src.name if src else '?'; key = f"{o.name}'{mn}'"
        if c['drop'] and re.search(c['drop'], key): continue
        kind = next((v for k, v in c['mats'].items() if re.search(k, mn)), 'plastic'); b = next((n for n in src.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if src and src.node_tree else None; base = lin(b.inputs['Base Color'].default_value) if b else (120, 120, 120)
        if kind == 'flat': kind = 'chrome@flat' if 'Metal' in mn else 'rubber@flat'
        if kind.endswith('@flat'): kind = kind[:-4] + f"flat:{c['src']}__{mn}"
        if '#' not in kind and '@' not in kind: kind += '#%02x%02x%02x' % base
        if kind.startswith('paint#') and not re.search('#f4f1e8', kind): kind = 'paint'
        kind = kind.replace('paint#f4f1e8', 'gloss#f4f1e8')
        if c['src'] in ('42', '29') and re.search('headlight.*(GLASS|solar_glass)', o.name): kind = 'lamp#dfe7ea'
        if re.search('stoplights.*glass', o.name): kind = 'lamp#9c1310'
        if c.get('lamps') and re.search(c['lamps'], o.name) and '@' in kind: kind = 'lamp@' + kind.split('@')[1]
        if kind not in slots: slots[kind] = bpy.data.materials.new(kind)
        tyre = bool(re.search(c['tyre'], key)); o.data = o.data.copy(); o.data.transform(R @ o.matrix_world); o.parent = None; o.matrix_world = Matrix(); bm = bmesh.new(); bm.from_mesh(o.data)
        if c.get('cut') and re.search(c['cut'], mn): bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > 8], context='FACES')   # no windscreen: the driver should be seen
        if o.name.startswith('glass_dust_glass'): Y = [v.co.y for v in bm.verts]; y1 = max(Y); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > y1 - 9], context='FACES')
        ext = max((v.co.length for v in bm.verts), default=1); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=ext * 2e-5); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(slots[kind]); t = o.data.attributes.new('tyre', 'INT', 'FACE'); t.data.foreach_set('value', [int(tyre)] * len(o.data.polygons))
        for u in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(u)
        if o.data.uv_layers: o.data.uv_layers[0].name = 'UVMap'
        obs.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); J = bpy.context.view_layer.objects.active; me = J.data
    for o in list(S.objects):
        if o != J: bpy.data.objects.remove(o)
    P = co(me); isl = islands(me); ids, inv = np.unique(isl, return_inverse=True); lo = np.full((len(ids), 3), 1e9); hi = -lo; np.minimum.at(lo, inv, P); np.maximum.at(hi, inv, P); nf = len(me.polygons); f0 = np.empty(nf, int); me.polygons.foreach_get('loop_start', f0); lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); fi = inv[lv[f0]]; ty = np.empty(nf, np.int32); me.attributes['tyre'].data.foreach_get('value', ty)
    # wheels: round islands marked as tyre
    d = hi - lo; tk = np.unique(fi[ty > 0]); cand = [k for k in tk if abs(d[k][1] - d[k][2]) < .09 * d[k][2] and d[k][0] < .7 * d[k][2]]; big = max(d[k][2] for k in cand); cand = [k for k in cand if d[k][2] > .7 * big]; ax = []
    DBG = [[round(float(v),2) for v in (*lo[k], *d[k])] for k in tk if d[k][2] > .5 * big]
    for k in sorted(cand, key=lambda k: -d[k][2]):
        m = (lo[k] + hi[k]) / 2
        if not any(abs(q['c'][1] - m[1]) < big * .5 and abs(q['c'][0] - m[0]) < big * .9 for q in ax): ax.append(dict(c=m, r=d[k][2] / 2, lo=lo[k][0], hi=hi[k][0]))
    tx = [k for k in cand]; X0 = (min(lo[k][0] for k in tx) + max(hi[k][0] for k in tx)) / 2 if len(ax) != 2 else float(np.mean([q['c'][0] for q in ax])); own = np.full(len(ids), -1); W0 = d[:, 0].max()
    for i, q in enumerate(ax):
        for k in range(len(ids)):
            yz = max(math.hypot(y - q['c'][1], z - q['c'][2]) for y in (lo[k][1], hi[k][1]) for z in (lo[k][2], hi[k][2])) if False else max(abs(lo[k][1] - q['c'][1]), abs(hi[k][1] - q['c'][1]), abs(lo[k][2] - q['c'][2]), abs(hi[k][2] - q['c'][2]))
            if yz < q['r'] * 1.02 and abs((lo[k][0] + hi[k][0]) / 2 - q['c'][0]) < q['r'] * (.75 if len(ax) > 3 else .5) and d[k][0] < q['r'] * 1.5: own[k] = i
    o3 = own[fi]; L = P[:, 1].max() - P[:, 1].min(); s = c.get('scale') or c['len'] / L; g = min(q['c'][2] - q['r'] for q in ax); y0 = (P[:, 1].max() + P[:, 1].min()) / 2
    if name == 'tempo': fr = max(ax, key=lambda q: q['c'][1]); y0 = fr['c'][1] - 2.1 / s
    wd = c.get('wide', 1); J.data.transform(Matrix.Diagonal((s * wd, s, s * wd, 1)) @ Matrix.Translation((-X0, -y0, -g))); mats = [m.name for m in me.materials]; res = {}; info = dict(dbg=DBG[:14], mats=mats, scale=s, wheels=[])
    body = sub(J, o3 < 0, 'body')
    for l, t in enumerate((7000, 4200, 1300) if name == 'bus' else TRI['body']): res[f'b{l}'], k = out(body, t, small=(0, .05, .3)[l] * (2.5 if name == 'bus' else 1)); info['tris'] = info.get('tris') or k
    fr = sorted(range(len(ax)), key=lambda i: (-ax[i]['c'][1], ax[i]['c'][0]))
    for i in fr: q = ax[i]; info['wheels'].append([round(float(-(q['c'][0] - X0) * s * wd), 3), round(float((q['c'][1] - y0) * s), 3), round(float(q['r'] * s * wd), 3), round(float((q['hi'] - q['lo']) * s * wd), 3)])
    use = [fr[-1] if name == 'scooter' else fr[0]] + ([fr[-1]] if (len(ax) == 2 and name != 'scooter') or name in ('rickshaw', 'tempo') else [])
    for n, i in enumerate(use):
        q = ax[i]; w = sub(J, o3 == i, f'w{n}'); w.data.transform(Matrix.Translation((-(q['c'][0] - X0) * s * wd, -(q['c'][1] - y0) * s, -(q['c'][2] - g) * s * wd)))
        for l, t in enumerate(TRI['wheel']): res[f'w{n}_{l}'], k = out(w, t); info.setdefault('wt', []).append(k)
    info['size'] = [round(float(v), 2) for v in (res['b0']['p'].max(0) - res['b0']['p'].min(0))]; info['lo'] = [round(float(v), 2) for v in res['b0']['p'].min(0)]
    np.savez_compressed(f'{H}/out/{name}.npz', **{f'{k}_{f}': v for k, r in res.items() for f, v in r.items()}); json.dump(info, open(f'{H}/out/{name}.json', 'w'), default=float); return info
for n in sys.argv[sys.argv.index('--') + 1:]:
    try: t = str(run(n))
    except Exception: t = traceback.format_exc()
    open(f'{H}/out/{n}.log', 'w').write(t)
