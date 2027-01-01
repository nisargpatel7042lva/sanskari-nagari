# Arrays from 2-shapes.py -> one picture for all vehicles and two .glb files (near.glb: the detailed versions, for computers)
import numpy as np, json, struct, sys, os
from PIL import Image, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def src(n): return Image.open(f'src/{n}.png').convert('RGB')
def grey(a): return a @ np.array([.3, .59, .11])
# ---- the picture ----
AT, AH = 1024, 1152; atlas = Image.new('RGB', (AT, AH), '#555'); CELL = {}
def put(k, im, x, y, w, h): atlas.paste(im.resize((w, h), Image.LANCZOS), (x, y)); CELL[k] = (x, y, w, h, im)
hb = np.asarray(src('42__MODERNHATCH_body')).astype(float); g = grey(hb); m = g > 150; hb[m] = np.clip(g[m, None] * 1.28, 0, 255); put('hatch', Image.fromarray(hb.astype('uint8')), 0, 0, 512, 512)
je = np.asarray(src('66__UAZ-469')).astype(float); JG = je.copy(); g = grey(je); r, gg, b = je[..., 0], je[..., 1], je[..., 2]; lamp = ((r > 120) & (gg < r * .62)) | ((r > 200) & (b < 120)); blk = g < 42; soft = np.asarray(Image.fromarray(g.astype('uint8')).filter(ImageFilter.GaussianBlur(14))).astype(float); k = np.clip(1 + (g - soft) / np.maximum(soft, 30) * 1.1, .25, 1.15); new = np.clip(222 * k, 0, 250); keep = lamp | blk; je[~keep] = new[~keep, None]; put('jeep', Image.fromarray(je.clip(0, 255).astype('uint8')), 512, 0, 512, 512)
put('lct', src('20__UCB_BOTTOM'), 0, 512, 512, 512)
am = np.asarray(src('47__blinn1')).astype(float); gm = (am[..., 1] > am[..., 0] * 1.8) & (am[..., 1] > am[..., 2] * 1.8) & (am[..., 1] > 15); am[gm] = 238; put('amby', Image.fromarray(am.astype('uint8')), 512, 512, 256, 256)
put('dz', src('29__solar_bottom'), 768, 512, 256, 256); put('lamps', src('29__solar_headlights'), 512, 768, 256, 256)
put('tyre', src('29__solar_tier'), 768, 768, 128, 128); put('tyre2', src('20__tier_1o'), 896, 768, 128, 128); put('rim2', src('20__wheel_truck_stamp'), 768, 896, 128, 128)
bw = np.asarray(src('2__material')).astype(float); blue = bw[..., 2] > bw[..., 0] * 1.5; bw[blue] = np.clip(grey(bw)[blue, None] * 1.25, 0, 220); put('buswheel', Image.fromarray(bw.astype('uint8')), 896, 896, 128, 128)
from PIL import ImageDraw, ImageFont
def sign(k, t, x, y, w, h, bg, fg, size, edge=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); d.rectangle((2, 2, w - 3, h - 3), outline=edge or fg, width=3); d.text((w / 2, h / 2), t, fill=fg, font=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', size), anchor='mm'); put(k, im, x, y, w, h)
sign('horn', 'HORN  OK  PLEASE', 0, 1024, 512, 64, '#f4efe2', '#b3201c', 42, '#1d6fb0'); sign('board', 'SAYAJIGUNJ - MANDVI', 512, 1024, 512, 64, '#0d0d0d', '#ffa81f', 36, '#0d0d0d')
for i, (t, c) in enumerate([('GJ 06 JALSA', '#f5f5f0'), ('GJ 06 KEMCHO', '#f5f5f0'), ('GJ 06 GARBA', '#f5f5f0'), ('GJ 06 MOJ', '#f3c316')]): sign(f'plate{i}', t, i * 256, 1088, 256, 64, c, '#121212', 27)
px = np.asarray(atlas).copy(); px[:24, :24] = 255; px = px; Image.fromarray(px).save(OUT + '/vehicles.webp', quality=82, method=6)
JGI = Image.fromarray(JG.astype('uint8'))
# ---- the shapes ----
PAINT, GLASS, RUBBER, CHROME, CLOTH, PLASTIC = (70, 60, 0, 1), (14, 40, 0, 0), (225, 0, 0, 0), (50, 235, 0, 0), (235, 0, 0, 0), (150, 10, 0, 0)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def at(im, uv): w, h = im.size; a = np.asarray(im); u = uv - np.floor(uv); return a[np.minimum((u[:, 1] * h).astype(int), h - 1), np.minimum((u[:, 0] * w).astype(int), w - 1)].astype(float)
def shape(name, d, pre, mats, wheel):
    p, n, uv, m = (d[f'{pre}_{k}'] for k in 'pnum' ) if False else (d[pre + '_p'], d[pre + '_n'], d[pre + '_uv'].copy(), d[pre + '_m']); uv[:, 1] = 1 - uv[:, 1]; N = len(p); col = np.full((N, 3), 255.); fac = np.zeros((N, 4)); UV = np.full((N, 2), 0.) + [8 / AT, 8 / AH]; T = p.reshape(-1, 3, 3).mean(1)
    for i, k in enumerate(mats):
        s = m == i
        if not s.any(): continue
        kind, c, cell, key = k, None, None, ''
        if '#' in k: kind, c = k.split('#'); c = hx('#' + c)
        if '@' in k: kind, cell = k.split('@')
        f = np.tile(dict(paint=PAINT, gloss=(70, 60, 0, 0), glass=GLASS, rubber=RUBBER, chrome=CHROME, cloth=CLOTH).get(kind, PLASTIC), (s.sum(), 1)).astype(float); t = np.repeat(T[m[::3] == i], 3, 0); cc = np.tile(c if c is not None else (255., 255., 255.), (s.sum(), 1)).astype(float); ref = cc
        if kind == 'glass': cc[:] = (13, 20, 24)
        elif cell:
            how, key = cell.split(':', 1); u = uv[s]; mid = np.repeat(u.reshape(-1, 3, 2).mean(1), 3, 0)
            if how == 'flat': cc = ref = at(src(key.replace(' ', '_')), mid)
            else:
                x, y, w, h, im = CELL[key]; ref = at(im, mid); q = u.reshape(-1, 3, 2); q = q - np.floor(q.mean(1, keepdims=True)); e = 1.5; UV[s] = ((np.clip(q, 0, 1).reshape(-1, 2) * [w - 2 * e, h - 2 * e] + [x + e, y + e])) / [AT, AH]
            if key in ('hatch', 'jeep', 'amby') and not wheel: L = grey(ref); f[(L > 165) & (ref.max(1) - ref.min(1) < 14)] = PAINT; f[L < 40] = (120, 10, 0, 0)
            if key == 'jeep' and not wheel: top = (t[:, 1] > 1.27) & (abs(at(JGI, mid).max(1) - at(JGI, mid).min(1)) < 11) & (grey(ref) > 60); cc[top] = (34, 35, 38); f[top] = CLOTH
            if kind == 'deco': o = (ref[:, 0] > 190) & (ref[:, 2] < 90) & (ref[:, 1] > 90); f[o] = PAINT; cc[o] = 255; li = ~o & (grey(ref) > 120); f[li] = CHROME; cc[li] = (170, 174, 178)
            if wheel and how == 'cell': li = grey(ref) > 95; f[li] = (95, 150, 0, 0)
        if kind == 'lamp' or (cell in ('cell:jeep', 'cell:amby', 'cell:hatch') and not wheel):
            red = (ref[:, 0] > 42) & (ref[:, 1] < ref[:, 0] * .6); light = (grey(ref) > 90) & ~red & (ref[:, 2] > 60) if kind == 'lamp' else np.zeros(len(ref), bool); back = t[:, 2] < 0
            f[red & back] = (40, 0, 2, 0)
            if kind == 'lamp': f[:] = (30, 60, 0, 0); f[~back] = (22, 90, 1, 0); f[back] = (40, 0, 2, 0)
            if how_any(cell) is None and kind == 'lamp' and c is not None: f[back | red] = (40, 0, 2, 0); cc[back | red] = (156, 19, 16)
            if key == 'jeep' and not wheel: v = mid - np.floor(mid); eye = (t[:, 2] > 1.5) & (abs(v[:, 0] - .272) < .03) & (abs(v[:, 1] - .095) < .035); f[eye] = (22, 90, 1, 0); print('jeep lamps', eye.sum() // 3)
            if key == 'amby' and not wheel: eye = (t[:, 2] > 1.7) & (ref.min(1) > 250); f[eye] = (22, 90, 1, 0); print('amby lamps', eye.sum() // 3, t[eye].min(0) if eye.any() else '', t[eye].max(0) if eye.any() else '')
        col[s], fac[s] = cc, f
    return p, n, UV, col, fac
def how_any(c): return c
# Number plates (GJ 06 is Vadodara) and signs: flat pictures on the front and the back
SIGNS = {'scooter': [('plate0', .2, .05, .52, -1)], 'bike': [('plate1', .2, .05, .62, -1)], 'bike2': [('plate2', .2, .05, .6, -1)], 'rickshaw': [('plate3', .34, .085, .5, -1)], 'hatch': [('plate0', .46, .11, .42, 1), ('plate0', .46, .11, .62, -1)], 'sedan': [('plate1', .46, .11, .4, 1), ('plate1', .46, .11, .62, -1)], 'ambassador': [('plate3', .46, .11, .42, 1), ('plate3', .46, .11, .6, -1)], 'suv': [('plate2', .46, .11, .5, 1), ('plate2', .46, .11, .75, -1)], 'jeep': [('plate1', .46, .11, .62, 1), ('plate1', .46, .11, .72, -1)], 'bus': [('plate3', .5, .12, .6, 1), ('plate3', .5, .12, .7, -1), ('board', 1.5, .19, 2.52, 1)], 'tempo': [('plate3', .46, .11, .62, 1)]}
TAILS = {'rickshaw': [(.13, .1, .52, .6)], 'scooter': [(.12, .06, 0, .64)], 'bus': [(.2, .34, 1.05, .95)], 'jeep': []}
def signs(name, d):
    out = []
    for key, w, h, y, s in SIGNS[name]:
        T = d['b0_p'].reshape(-1, 3, 3); lo, hi = T.min(1), T.max(1); m = (lo[:, 0] < w * .4) & (hi[:, 0] > -w * .4) & (lo[:, 1] < y + h / 2) & (hi[:, 1] > y - h / 2) & (T[:, :, 2].mean(1) * s > 0); z = ((hi if s > 0 else lo)[m, 2] * s).max() + .012; out.append((key, w, h, y, z * s, s))
    if name == 'tempo': out += [('horn', 1.7, .21, 1.34, -3.195, -1), ('plate3', .46, .11, .56, -3.2, -1)]
    for w, h, x, y in TAILS.get(name, []): z = min(q[4] for q in out if q[5] < 0) if any(q[5] < 0 for q in out) else d['b0_p'][:, 2].min() - .01; out += [('tail', w, h, y, z, -1, x), ('tail', w, h, y, z, -1, -x)][:2 if x else 1]
    P, N, U, C, F = [], [], [], [], []
    for key, w, h, y, z, s, *at_x in out:
        red = key == 'tail'; dx = at_x[0] if at_x else 0; x0, y0, cw, ch, _ = (6, 6, 8, 8, 0) if red else CELL[key]; q = [(-w / 2, y - h / 2), (w / 2, y - h / 2), (w / 2, y + h / 2), (-w / 2, y + h / 2)]; t = [(x0 + 1, y0 + ch - 1), (x0 + cw - 1, y0 + ch - 1), (x0 + cw - 1, y0 + 1), (x0 + 1, y0 + 1)]
        for k in (0, 1, 2, 0, 2, 3): C.append((156, 19, 16) if red else (255, 255, 255)); F.append((40, 0, 2, 0) if red else (190, 0, 0, 0)); P.append((q[k][0] * s + dx, q[k][1], z)); N.append((0, 0, s)); U.append((t[k][0] / AT, t[k][1] / AH))
    return np.array(P), np.array(N, float), np.array(U), np.array(C, float), np.array(F, float)
LIN = lambda c: np.where(c / 255 <= .04045, c / 255 / 12.92, ((c / 255 + .055) / 1.055) ** 2.4)
def weld(p, n, uv, col, fac, scale):
    V = np.zeros(len(p), [('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('f', 'u1', 4), ('u', '<u2', 2)]); V['p'][:, :3] = np.round(p / scale * 32767); V['n'][:, :3] = np.round(n * 127); V['c'][:, :3] = np.round(LIN(col) * 255); V['c'][:, 3] = 255; V['f'] = fac; V['u'] = np.round(uv * 65535); v, i = np.unique(V, return_inverse=True)
    t = i.reshape(-1, 3); first = {}; order = np.full(len(v), -1); k = 0
    for a in t.ravel():
        if order[a] < 0: order[a] = k; k += 1
    w = np.empty_like(v); w[order] = v; return w, order[t].astype('<u4' if len(v) > 65535 else '<u2').ravel()
def glb(path, parts):
    blob = b''; J = dict(asset=dict(version='2.0', generator='sanskari-nagari tools/blender/vehicles'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[dict(name='vehicle')])
    def view(b, stride=None, target=34962):
        nonlocal blob; J['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target, **({'byteStride': stride} if stride else {}))); blob += b + b'\0' * (-len(b) % 4); return len(J['bufferViews']) - 1
    def acc(v, off, ct, n, typ, norm, **k): J['accessors'].append(dict(bufferView=v, byteOffset=off, componentType=ct, count=n, type=typ, **({'normalized': True} if norm else {}), **k)); return len(J['accessors']) - 1
    for name, (v, i, s) in parts.items():
        b = view(v.tobytes(), v.itemsize); n = len(v); x = v['p'][:, :3]; at_ = dict(POSITION=acc(b, 0, 5122, n, 'VEC3', True, min=x.min(0).tolist(), max=x.max(0).tolist()), NORMAL=acc(b, 8, 5120, n, 'VEC3', True), COLOR_0=acc(b, 12, 5121, n, 'VEC4', True), _FAC=acc(b, 16, 5121, n, 'VEC4', False), TEXCOORD_0=acc(b, 20, 5123, n, 'VEC2', True)); k = acc(view(i.tobytes(), None, 34963), 0, 5125 if i.itemsize == 4 else 5123, len(i), 'SCALAR', False)
        J['meshes'].append(dict(name=name, primitives=[dict(attributes=at_, indices=k, material=0)])); J['nodes'].append(dict(name=name, mesh=len(J['meshes']) - 1, scale=[float(s)] * 3)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    J['buffers'] = [dict(byteLength=len(blob))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
near, far = {}, {}
for name in 'scooter bike bike2 rickshaw hatch sedan ambassador suv jeep bus tempo'.split():
    d = np.load(f'out/{name}.npz'); info = json.load(open(f'out/{name}.json')); S = float(abs(d['b0_p']).max()) * 1.001; row = [name]
    for pre in sorted({k.rsplit('_', 1)[0] for k in d.files}):
        r = float(abs(d[pre + '_p']).max()) * 1.001; S = shape(name, d, pre, info['mats'], pre[0] == 'w'); S = [np.concatenate(z) for z in zip(S, signs(name, d))] if pre[0] == 'b' else S; r = float(abs(S[0]).max()) * 1.001; v, i = weld(*S, r); l = int(pre[-1]); key = f'{name}_{pre}'; (near if l == 0 else far)[key] = (v, i, r); row.append(f'{pre}:{len(i) // 3}t/{len(v)}v')
    print(*row)
glb(OUT + '/vehicles.glb', far); glb(OUT + '/vehicles-near.glb', near)
for f in os.listdir(OUT): print(f, os.path.getsize(OUT + '/' + f) // 1024, 'KB')
