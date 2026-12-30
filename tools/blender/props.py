# blender -b -P props.py -- <work dir> <out.glb>   The Vishwamitri crocodile (body, tail pieces, upper jaw) and the golden kite.
import bpy, bmesh, sys, math, os, random
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[1]; bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context; random.seed(4); mats = {}
def mat(n, c, r=.7, m=0, two=False):
    if n not in mats:
        q = mats[n] = bpy.data.materials.new(n); q.use_nodes = True; b = next(x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; q.use_backface_culling = not two
    return mats[n]
SKIN = mat('skin', (1, 1, 1), .62); TOOTH = mat('tooth', (.86, .8, .62), .4); EYE = mat('eye', (.75, .55, .05), .2)
P = lambda x, y, z: Vector((x, -z, y))            # x right, y up, z forward
# z, half width, top, bottom
BODY = [(1.18, .215, .40, .19), (1.0, .27, .44, .15), (.78, .33, .47, .10), (.5, .40, .52, .06), (.15, .455, .56, .045), (-.25, .46, .56, .045), (-.65, .40, .53, .06), (-1.0, .31, .48, .09)]
TAIL = [[(-1.0, .31, .48, .09), (-1.3, .25, .45, .10), (-1.65, .20, .41, .10)], [(-1.65, .20, .41, .10), (-2.0, .15, .37, .09), (-2.35, .11, .33, .09)], [(-2.35, .11, .33, .09), (-2.75, .075, .28, .09), (-3.15, .035, .22, .10), (-3.35, .008, .17, .13)]]
HEAD = [(1.18, .215, .40, .27), (1.36, .225, .43, .27), (1.5, .205, .42, .265), (1.62, .16, .365, .262), (1.82, .125, .335, .26), (2.05, .112, .325, .255), (2.22, .12, .335, .25), (2.32, .085, .315, .25), (2.35, .03, .29, .255)]
JAW = [(1.18, .20, .268, .17), (1.4, .20, .262, .165), (1.62, .145, .258, .185), (1.9, .105, .252, .195), (2.18, .098, .248, .195), (2.3, .06, .245, .205)]
def loft(name, rings, n=26, flat=2.6, belly=True):
    bm = bmesh.new(); col = bm.loops.layers.color.new('Color'); R = []
    fine = []
    for a, b in zip(rings, rings[1:]):
        k = max(2, int(abs(a[0] - b[0]) / .055))
        for i in range(k): t = i / k; fine.append([p + (q - p) * t for p, q in zip(a, b)])
    fine.append(list(rings[-1]))
    for z, w, t, b in fine:
        c, h = (t + b) / 2, (t - b) / 2; r = []
        for i in range(n):
            a = i / n * math.tau; u, v = math.cos(a), math.sin(a); s = (abs(u) ** flat + abs(v) ** flat) ** (-1 / flat); x, y = u * s * w, c + v * s * h
            if v > .2: y += .008 * math.sin(z * 58) * math.cos(x * 60)
            r.append(bm.verts.new(P(x, y, z)))
        R.append(r)
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            x, y, z = l.vert.co.x, l.vert.co.z, -l.vert.co.y; up = l.vert.normal.z if l.vert.normal.length else 0; band = .5 + .5 * math.sin(z * 9 + math.sin(x * 7)); g = random.uniform(.85, 1.1)
            d = [.105, .115, .05]; e = [.045, .05, .025]; q = [(d[i] + (e[i] - d[i]) * band) * g for i in range(3)]
            if up < -.25: q = [.52, .47, .29]
            elif up < .1: q = [(a + b) / 2 for a, b in zip(q, [.3, .28, .15])]
            l[col] = (*[v ** .52 for v in q], 1)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(SKIN); o = bpy.data.objects.new(name, me); C.collection.objects.link(o); return o
def spike(x, y, z, w, h, l, m=SKIN, c=(.06, .065, .03), down=False):
    me = bpy.data.meshes.new('s'); k = -1 if down else 1; me.from_pydata([P(x - w, y, z - l), P(x + w, y, z - l), P(x + w, y, z + l), P(x - w, y, z + l), P(x, y + h * k, z - l * .5)], [], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)]); me.materials.append(m); a = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
    for d in a.data: d.color = (*[v ** .52 for v in c], 1)
    o = bpy.data.objects.new('s', me); C.collection.objects.link(o); return o
def ball(x, y, z, r, m, c=(.06, .065, .03), sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=9, radius=r, location=P(x, y, z)); o = C.object; o.scale = sc; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.data.materials.append(m); a = o.data.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
    for d in a.data: d.color = (*[v ** .52 for v in c], 1)
    for f in o.data.polygons: f.use_smooth = True
    return o
def tube(pts, c=(.09, .1, .045)):
    r = []; 
    for (a, ra), (b, rb) in zip(pts, pts[1:]):
        a, b = P(*a), P(*b); d = b - a; bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=ra, radius2=rb, depth=d.length, location=(a + b) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); o = C.object; o.data.materials.append(SKIN); q = o.data.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
        for e in q.data: e.color = (*[v ** .52 for v in c], 1)
        for f in o.data.polygons: f.use_smooth = True
        r.append(o); bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=rb * 1.02, location=b); o = C.object; o.data.materials.append(SKIN); q = o.data.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
        for e in q.data: e.color = (*[v ** .52 for v in c], 1)
        r.append(o)
    return r
def join(name, l, origin=None):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; C.view_layer.objects.active = l[0]; bpy.ops.object.join(); o = C.object; o.name = name; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if origin: C.scene.cursor.location = P(*origin); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return o
def top(rings, z):
    for a, b in zip(rings, rings[1:]):
        if min(a[0], b[0]) <= z <= max(a[0], b[0]): t = (z - a[0]) / (b[0] - a[0]); return [a[i] + (b[i] - a[i]) * t for i in range(4)]
def scutes(rings, z0, z1, rows, h):
    l = []; z = z0
    while z > z1:
        q = top(rings, z)
        if q:
            for k in rows: x = k * q[1]; y = (q[2] + q[3]) / 2 + (q[2] - q[3]) / 2 * (max(0, 1 - abs(k) ** 2.6)) ** (1 / 2.6) - .012; l.append(spike(x, y, z, .034, h * (1 - abs(k) * .4), .05))
        z -= .105
    return l
b = [loft('body', BODY)] + scutes(BODY, 1.05, -1, [-.72, -.44, -.15, .15, .44, .72], .055)
for s in (-1, 1):
    b += tube([((.34 * s, .30, .68), .10), ((.60 * s, .27, .56), .075), ((.66 * s, .07, .74), .055)]); b += tube([((.36 * s, .30, -.62), .13), ((.68 * s, .29, -.48), .095), ((.74 * s, .08, -.74), .06)])
    for z0, x0 in ((.74, .66), (-.74, .74)):
        for k in range(5): a = (k - 2) * .42; b += tube([((x0 * s, .05, z0), .034), (((x0 + math.sin(a + .5) * .13) * s, .02, z0 + math.cos(a + .5) * .16), .012)], (.07, .075, .035))
join('croc_body', b)
prev = 0
for i, t in enumerate(TAIL): l = [loft('t', t)] + scutes(t, t[0][0], t[-1][0], [-.55, .55] if i == 0 else [-.35, .35] if i == 1 else [0], .085 if i < 2 else .1); join(f'croc_tail{i}', l, (0, (t[0][2] + t[0][3]) / 2, t[0][0]))
h = [loft('head', HEAD)]
for s in (-1, 1):
    h += [ball(.125 * s, .435, 1.44, .058, SKIN, sc=(1, 1.3, .9)), ball(.155 * s, .452, 1.455, .036, EYE, (.8, .6, .05)), ball(.045 * s, .335, 2.27, .026, SKIN)]
    for k in range(13): z = 1.5 + k * .062; q = top(HEAD, z); h.append(spike(q[1] * .93 * s, .275, z, .013, .05 + .025 * (k % 3 == 1), .015, TOOTH, (.9, .84, .66), True))
join('croc_head', h, (0, .27, 1.2)); j = [loft('jaw', JAW)]
for s in (-1, 1):
    for k in range(11): z = 1.52 + k * .066; q = top(JAW, z); j.append(spike(q[1] * .9 * s, .25, z, .012, .05, .014, TOOTH, (.9, .84, .66)))
join('croc_jaw', j, (0, .25, 1.2))
# The golden kite: a bent square, two bamboo sticks and a small tail
GOLD = mat('gold', (1, .62, .08), .25, .85, True); RED = mat('red', (.75, .03, .04), .5, 0, True); STICK = mat('stick', (.42, .24, .1), .7)
def plain(o, m): o.data.materials.append(m); return o
N = 12; v, f, mi = [], [], []
for i in range(N + 1):
    for k in range(N + 1): a, c = i / N - .5, k / N - .5; x, y = (a - c) * .74, (a + c) * .74; v.append(P(x, y, .32 * x * x - .1 * abs(x)))
for i in range(N):
    for k in range(N): q = i * (N + 1) + k; f.append((q, q + 1, q + N + 2, q + N + 1)); mi.append(1 if abs(i - k) < 1 or (i > 8 and k > 8) else 0)
me = bpy.data.meshes.new('k'); me.from_pydata(v, [], f); o = bpy.data.objects.new('k', me); C.collection.objects.link(o); me.materials.append(GOLD); me.materials.append(RED); me.polygons.foreach_set('material_index', mi); [setattr(p, 'use_smooth', True) for p in me.polygons]; k = [o]
def rod(a, b, r): a, b = P(*a), P(*b); d = b - a; bpy.ops.mesh.primitive_cylinder_add(vertices=7, radius=r, depth=d.length, location=(a + b) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); return plain(C.object, STICK)
k += [rod((0, -.74, .012), (0, .74, .012), .008)]; L = [(x / 6 * .74, 0, .32 * (x / 6 * .74) ** 2 - .1 * abs(x / 6 * .74) + .012) for x in range(-6, 7)]; k += [rod(a, b, .007) for a, b in zip(L, L[1:])]
me = bpy.data.meshes.new('q'); me.from_pydata([P(0, -.66, 0), P(-.17, -.95, .03), P(.17, -.95, .03)], [], [(0, 1, 2)]); o = bpy.data.objects.new('q', me); C.collection.objects.link(o); k.append(plain(o, RED)); join('kite', k)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, use_selection=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Color', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=False)
open(OUT + '.log', 'w').write(f'{ {o.name: len(o.data.polygons) for o in bpy.data.objects} } {os.path.getsize(OUT)} bytes')
