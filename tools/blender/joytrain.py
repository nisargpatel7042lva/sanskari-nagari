# The Joy Train of Sayaji Baug (built, not in the game yet): blender -b -P joytrain.py -- <out.glb> <loco or coach>
# Blender: x right, -y towards the viewer (front), z up. In the game (glTF): x right, z towards the viewer, y up.
import bpy, json, math, os, sys
import numpy as np

class Model:
    def __init__(s, name):
        s.name = name; s.v = []; s.f = []; s.uv = []; s.m = []; s.sm = []; s.mats = []; s.solid = []
        bpy.ops.wm.read_factory_settings(use_empty=True)
    def colour(s, name, rgb, rough=0.9, metal=0.0, emit=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); lin = [(c / 255 / 12.92 if c <= 10 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in rgb]; b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        s.mats.append(m); return len(s.mats) - 1
    def face(s, pts, uvs, mat=0, smooth=False):
        i = len(s.v); s.v += pts; s.f.append(tuple(range(i, i + len(pts)))); s.uv += uvs; s.m.append(mat); s.sm.append(smooth)
    def box(s, x, y, z, w, d, h, mat, uv=None, top=None, wt=None, dt=None, ang=0, each=None):
        wt = w if wt is None else wt; dt = d if dt is None else dt; c, q = math.cos(ang), math.sin(ang); P = lambda a, b, e: (x + a * c - b * q, y + a * q + b * c, z + e)
        lo = [P(-w / 2, -d / 2, 0), P(w / 2, -d / 2, 0), P(w / 2, d / 2, 0), P(-w / 2, d / 2, 0)]; hi = [P(-wt / 2, -dt / 2, h), P(wt / 2, -dt / 2, h), P(wt / 2, dt / 2, h), P(-wt / 2, dt / 2, h)]
        for i in range(4):
            j = (i + 1) % 4; L = (w, d)[i % 2]; t = (each or {}).get(i, uv); r = t if t and len(t) == 4 else (0, 0, L / 4, h / 4); s.face([lo[i], lo[j], hi[j], hi[i]], [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], mat)
        s.face(hi, [(0, 0), (w / 4, 0), (w / 4, d / 4), (0, d / 4)], mat if top is None else top); s.face(lo[::-1], [(0, 0), (w / 4, 0), (w / 4, d / 4), (0, d / 4)], mat if top is None else top)
    def spin(s, x, y, prof, mat, n=20, uv=None, rot=0, rib=0.0, smooth=True):     # prof: [(radius, height)...] from bottom to top
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            for q in range(n):
                p = []; u = []
                for r, z, j in ((ra, za, q), (ra, za, q + 1), (rb, zb, q + 1), (rb, zb, q)): a = 2 * math.pi * j / n + rot; rr = r * (1 + rib * (j % 2)); p.append((x + math.sin(a) * rr, y - math.cos(a) * rr, z)); u.append(((uv[0] + (uv[2] - uv[0]) * ((j * uv[4] / n) if len(uv) > 4 else j / n), uv[1] + (uv[3] - uv[1]) * (z - prof[0][1]) / max(1e-6, prof[-1][1] - prof[0][1]))) if uv else (r * 6.28 * j / n / 4, z / 4))
                s.face(p, u, mat, smooth)
    def finish(s, out, quality=82, weld=1e-4, keep=None):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f); uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', np.array(s.uv, np.float32).ravel())
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.sm); ob = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bm.to_mesh(me); bm.free(); me.update()
        if keep: d = ob.modifiers.new("less", "DECIMATE"); d.ratio = keep; bpy.ops.object.modifier_apply(modifier=d.name)
        bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='WEBP', export_image_quality=quality, export_yup=True, use_selection=True, export_apply=True, export_animations=False)
        open(out.replace('.glb', '.solid.json'), 'w').write(json.dumps([[round(q, 2) for q in r] for r in s.solid])); open(out + '.log', 'w').write(f'{len(me.polygons)} faces {os.path.getsize(out)} bytes')

OUT, NAME = sys.argv[sys.argv.index('--') + 1:][:2]; m = Model(NAME); PI = math.pi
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
