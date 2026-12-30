# Builds landmark models in Blender from a photo: the photo gives the outline, the proportions and the texture.
# Blender: x right, -y towards the viewer (front), z up. In the game (glTF): x right, z towards the viewer, y up.
import bpy, json, math, os
import numpy as np

class Model:
    def __init__(s, name):
        s.name = name; s.v = []; s.f = []; s.uv = []; s.m = []; s.sm = []; s.mats = []; s.solid = []
        bpy.ops.wm.read_factory_settings(use_empty=True)
    def photo(s, png, meta, scale, cx, ground, normal=None):
        j = json.load(open(meta)); s.K = j['k']; s.ox = j['ox']; s.oy = j['oy']; s.W = j['w']; s.H = j['h']; s.rows = j['rows']; s.S = scale; s.cx = cx; s.gy = ground
        t = np.array(j['top'], float); r = int(4 * s.K); pad = np.pad(t, r, mode='edge'); e = np.array([pad[i:i + 2 * r + 1].max() for i in range(len(t))]); pad = np.pad(e, r, mode='edge'); s.sky = np.array([pad[i:i + 2 * r + 1].min() for i in range(len(t))])
        return s.image(png, normal)
    def image(s, png, normal=None, rough=0.92):
        m = bpy.data.materials.new(os.path.basename(png)); m.use_nodes = True; n = m.node_tree; b = next(q for q in n.nodes if q.type == 'BSDF_PRINCIPLED'); t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(png); n.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
        if normal: q = n.nodes.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(normal); q.image.colorspace_settings.name = 'Non-Color'; k = n.nodes.new('ShaderNodeNormalMap'); n.links.new(q.outputs['Color'], k.inputs['Color']); n.links.new(k.outputs['Normal'], b.inputs['Normal'])
        s.mats.append(m); return len(s.mats) - 1
    def colour(s, name, rgb, rough=0.9, metal=0.0, emit=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); lin = [(c / 255 / 12.92 if c <= 10 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in rgb]; b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        s.mats.append(m); return len(s.mats) - 1
    # ---- raw faces
    def face(s, pts, uvs, mat=0, smooth=False):
        i = len(s.v); s.v += pts; s.f.append(tuple(range(i, i + len(pts)))); s.uv += uvs; s.m.append(mat); s.sm.append(smooth)
    def U(s, x): return (x - s.ox) * s.K / s.W
    def V(s, y): return 1 - (y - s.oy) * s.K / s.H
    def X(s, x): return (x - s.cx) * s.S
    def Z(s, y): return (s.gy - y) * s.S
    def top(s, x): return s.oy + s.sky[int(min(max((x - s.ox) * s.K, 0), s.W - 1))] / s.K
    def run(s, cx, y, maxr):
        r = s.rows[int(min(max((y - s.oy) * s.K, 0), s.H - 1))]; c = (cx - s.ox) * s.K; best = None
        for a, b in zip(r[::2], r[1::2]):
            d = 0 if a <= c <= b else min(abs(a - c), abs(b - c))
            if d < 3 * s.K and (best is None or d < best[0]): best = (d, a, b)
        if not best: return None
        return max((best[1]) / s.K + s.ox, cx - maxr), min((best[2]) / s.K + s.ox, cx + maxr)
    # A wing cut to the skyline of the photo. front/back are metres from the main front.
    def slab(s, x0, x1, bottom, front, back, clip=None, step=3, roof=None, solid=True, flat=False):
        n = max(1, round((x1 - x0) / step)); xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; ys = [min(bottom - 1, max(clip or 0, s.top(min(max(x, x0 + 0.6), x1 - 0.6)))) for x in xs]
        if flat: ys = [clip] * len(xs)
        lvl = [q for q in range(int(bottom), 0, -40)]
        for i in range(n):
            a, b, p, q = xs[i], xs[i + 1], ys[i], ys[i + 1]
            for Y, rev in ((-front, False), (back, True)):
                pts = [(s.X(a), Y, s.Z(bottom)), (s.X(b), Y, s.Z(bottom)), (s.X(b), Y, s.Z(q)), (s.X(a), Y, s.Z(p))]; uv = [(s.U(a), s.V(bottom)), (s.U(b), s.V(bottom)), (s.U(b), s.V(q)), (s.U(a), s.V(p))]
                if rev: pts.reverse(); uv.reverse()
                s.face(pts, uv)
            m = roof if roof is not None and abs(q - p) < 0.35 * (b - a) else 0; e = 2.5
            s.face([(s.X(a), -front, s.Z(p)), (s.X(b), -front, s.Z(q)), (s.X(b), back, s.Z(q)), (s.X(a), back, s.Z(p))], [(s.U(a), s.V(p + e)), (s.U(b), s.V(q + e)), (s.U(b), s.V(q + e + 4)), (s.U(a), s.V(p + e + 4))], m)
        w = (x1 - x0) * s.S; D = front + back; k = max(1, math.ceil(D / w - 0.01))
        for x, y, sg in ((x0, ys[0], -1), (x1, ys[-1], 1)):
            for i in range(k):
                d0, d1 = i * w, min(D, (i + 1) * w); t = (d1 - d0) / s.S; far = x0 + t if (sg < 0) ^ (i % 2 == 1) else x1 - t; near = x0 if (sg < 0) ^ (i % 2 == 1) else x1
                pts = [(s.X(x), -front + d0, s.Z(bottom)), (s.X(x), -front + d1, s.Z(bottom)), (s.X(x), -front + d1, s.Z(y)), (s.X(x), -front + d0, s.Z(y))]; uv = [(s.U(near), s.V(bottom)), (s.U(far), s.V(bottom)), (s.U(far), s.V(y)), (s.U(near), s.V(y))]
                if sg < 0: pts.reverse(); uv.reverse()
                s.face(pts, uv)
        if solid: s.solid.append([s.X(x0), -back, s.X(x1), front, s.Z(min(ys))])
    # Round things (domes, turrets) spun from the outline
    def lathe(s, cx, y0, y1, maxr, depth, n=20, at=None, step=1.5, close=True):
        at = cx if at is None else at; k = max(2, round((y1 - y0) / step)); rings = []
        for i in range(k + 1):
            y = y0 + (y1 - y0) * i / k; r = s.run(cx, y, maxr); h = (r[1] - r[0]) / 2 if r else 0.25; rings.append((y, max(0.2, min(h, maxr))))
        for i in range(k):
            (ya, ra), (yb, rb) = rings[i], rings[i + 1]
            for q in range(n):
                p = []; u = []
                for y, r, j in ((yb, rb, q), (yb, rb, q + 1), (ya, ra, q + 1), (ya, ra, q)):
                    a = 2 * math.pi * j / n; p.append((s.X(at) + math.sin(a) * r * s.S, -depth - math.cos(a) * r * s.S, s.Z(y))); t = j / n; tri = 4 * t if t <= 0.25 else 2 - 4 * t if t <= 0.75 else 4 * t - 4; u.append((s.U(cx + tri * r * 0.9), s.V(y)))
                s.face(p, u, 0, True)
    # Square towers: the same picture on all four sides
    def shaft(s, cx, y0, y1, maxr, depth, at=None, step=4, solid=True):
        at = cx if at is None else at; k = max(1, round((y1 - y0) / step)); R = []
        for i in range(k + 1): y = y0 + (y1 - y0) * i / k; r = s.run(cx, y, maxr) or (cx - 1, cx + 1); R.append((y, *r))
        for i in range(k):
            (ya, la, ra), (yb, lb, rb) = R[i], R[i + 1]
            for q in range(4):
                c, z = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]
                def P(t, h, y): X, Y = t * h * s.S, -h * s.S; return (s.X(at) + X * c - Y * z, -depth + X * z + Y * c, s.Z(y))
                s.face([P(-1, (rb - lb) / 2, yb), P(1, (rb - lb) / 2, yb), P(1, (ra - la) / 2, ya), P(-1, (ra - la) / 2, ya)], [(s.U(lb), s.V(yb)), (s.U(rb), s.V(yb)), (s.U(ra), s.V(ya)), (s.U(la), s.V(ya))])
        h = (R[0][2] - R[0][1]) / 2 * s.S; s.face([(s.X(at) - h, -depth - h, s.Z(y0)), (s.X(at) + h, -depth - h, s.Z(y0)), (s.X(at) + h, -depth + h, s.Z(y0)), (s.X(at) - h, -depth + h, s.Z(y0))], [(s.U(cx), s.V(y0 + 3))] * 4)
        if solid: s.solid.append([s.X(at) - h, depth - h, s.X(at) + h, depth + h, s.Z(y0)])
    # ---- plain shapes in metres: x, y (front is minus), z; size; a picture part (u0, v0, u1, v1) for the four sides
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
