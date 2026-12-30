# blender -b -P stalls.py -- <work dir> <out.glb>   The street carts (laari): sev usal, fruit, chai, pani puri and kites.
import bpy, sys, math, random
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[1]; bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context; R = random.Random(7)
V, F, K, SM = [], [], [], []   # vertices, faces, face colours, smooth?
def add(v, f, c, smooth=False, vary=.0):
    n = len(V); V.extend(v)
    for q in f: k = 1 + R.uniform(-vary, vary); F.append([n + i for i in q]); K.append([max(0, min(1, x * k)) for x in c]); SM.append(smooth)
def box(x, y, z, w, h, d, c, a=0, tilt=0, vary=.04):   # y is the underside; x right, y up, z to the street
    s, k = math.sin(a), math.cos(a); st, ct = math.sin(tilt), math.cos(tilt); v = []
    for yy in (0, h):
        for xx, zz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): X, Y, Z = xx * w / 2, yy, zz * d / 2; Y, Z = Y * ct - Z * st, Y * st + Z * ct; v.append((x + X * k + Z * s, y + Y, z - X * s + Z * k))
    add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], c, vary=vary)
def lathe(x, y, z, prof, c, n=16, smooth=True, cols=None):
    v = [(x + r * math.cos(i / n * math.tau), y + h, z + r * math.sin(i / n * math.tau)) for r, h in prof for i in range(n)]
    for j in range(len(prof) - 1): add(v[j * n:(j + 2) * n], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], cols[j] if cols else c, smooth)
def cyl(x, y, z, r, h, c, n=12, top=None): lathe(x, y, z, [(r, 0), (r, h)], c, n); lathe(x, y, z, [(r, h), (.0005, h)], top or c, n, False)
def rod(a, b, r, c, n=6):
    d = [q - p for p, q in zip(a, b)]; L = math.sqrt(sum(q * q for q in d)); d = [q / L for q in d]; u = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0); s = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]; m = math.sqrt(sum(q * q for q in s)); s = [q / m for q in s]; t = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]]
    v = [tuple(p[k] + r * (math.cos(i / n * math.tau) * s[k] + math.sin(i / n * math.tau) * t[k]) for k in range(3)) for p in (a, b) for i in range(n)]; add(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], c, True)
def ball(x, y, z, r, c, sy=1, n=8): m = n // 2 + 1; lathe(x, y, z, [(max(.0005, r * math.sin(i / m * math.pi)), -r * sy * math.cos(i / m * math.pi)) for i in range(m + 1)], c, n)
def heap(x, z, w, d, y, r, c, layers=3, vary=.12, sy=1):
    for l in range(layers):
        nx, nz = int(w / (2 * r)) - l, int(d / (2 * r)) - l
        for i in range(nx):
            for j in range(nz): k = 1 + R.uniform(-vary, vary); ball(x + (i - (nx - 1) / 2) * 2 * r + R.uniform(-.1, .1) * r, y + r * sy + l * r * 1.5 * sy, z + (j - (nz - 1) / 2) * 2 * r, r, [min(1, q * k) for q in c], sy, 6)
WOOD, DARK, STEEL, RUB, RED, YEL, WHITE = (.45, .27, .13), (.25, .15, .08), (.72, .74, .76), (.04, .04, .045), (.72, .06, .05), (.95, .68, .08), (.88, .85, .78)
def wheel(x, z, r=.33):
    n = 18
    for q in range(n): a, b = q / n * math.tau, (q + 1) / n * math.tau; rod((x, r + r * math.sin(a), z + r * math.cos(a)), (x, r + r * math.sin(b), z + r * math.cos(b)), .024, RUB, 5)
    for q in range(8): a = q / 8 * math.tau; rod((x, r, z), (x, r + r * math.sin(a), z + r * math.cos(a)), .007, STEEL, 4)
    rod((x - .05, r, z), (x + .05, r, z), .035, STEEL, 8)
def cart(body, w=1.9, d=1.05, h=.84):
    for i in range(6): box(0, h - .05, (i - 2.5) * d / 6, w, .05, d / 6 - .008, WOOD, vary=.12)
    for s in (-1, 1): box(0, h - .16, s * (d / 2 - .02), w + .06, .17, .04, body); box(s * w / 2, h - .16, 0, .04, .17, d, body); [box(s * (w / 2 - .06), .36, k * (d / 2 - .08), .06, h - .5, .06, DARK) for k in (-1, 1)]; [wheel(s * (w / 2 - .02), k * .3) for k in (-1, 1)]; box(s * .5, .36, 0, .05, .05, d - .1, DARK); rod((s * .45, h - .06, -d / 2), (s * .45, h + .02, -d / 2 - .38), .022, DARK)
    rod((-.45, h + .02, -d / 2 - .38), (.45, h + .02, -d / 2 - .38), .022, DARK); box(0, .34, 0, w - .2, .03, d - .2, DARK)
def roof(c1, c2, w=2.15, d=1.45, y=2.12, n=9):
    for s in (-1, 1):
        for k in (-1, 1): rod((s * .9, .8, k * .47), (s * .94, y + (.12 if k < 0 else 0), k * .6), .02, DARK)
    for i in range(n):
        x0, x1 = (-.5 + i / n) * w, (-.5 + (i + 1) / n) * w; c = c1 if i % 2 == 0 else c2; m = 5; v = []
        for j in range(m + 1): t = j / m; z = (t - .5) * d; yy = y + .16 * (1 - t) - .07 * math.sin(t * math.pi); v += [(x0, yy, z), (x1, yy, z)]
        add(v + [(a, b + .018, q) for a, b, q in v], [q for j in range(m) for q in ((j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2), (2 * m + 2 + j * 2, 2 * m + 4 + j * 2, 2 * m + 5 + j * 2, 2 * m + 3 + j * 2))], c, True)
        f = []; q = 6; zz = d / 2; f = [(x0, y + .01, zz), (x1, y + .01, zz)] + [(x1 + (x0 - x1) * u / q, y - .1 - .07 * math.sin(u / q * math.pi), zz + .015) for u in range(q + 1)]; add(f, [tuple(range(len(f)))[::-1], tuple(range(len(f)))], c)
def pot(x, z, r, h, fill, y=.84): lathe(x, y, z, [(r * .8, 0), (r, h * .25), (r, h * .8), (r * 1.08, h), (r * .95, h), (r * .93, h * .82)], STEEL, 18); lathe(x, y, z, [(r * .94, h * .84), (.001, h * .87)], fill, 18, False)
def plates(x, z, n=9, y=.84):
    for i in range(n): cyl(x + R.uniform(-.006, .006), y + i * .017, z, .1, .013, STEEL, 12)
def light(x=0, y=1.98, z=.3): rod((x, y + .2, z), (x, y, z), .006, RUB, 4); ball(x, y - .04, z, .045, (1, .95, .75))
def done(name):
    v = [(x, -z, y) for x, y, z in V]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], F); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
    for p, c, s in zip(me.polygons, K, SM):
        p.use_smooth = s
        for l in p.loop_indices: a.data[l].color = (*c, 1)
    me.materials.append(MAT); o = bpy.data.objects.new(name, me); C.collection.objects.link(o); print(name, len(F)); INFO[name] = len(F)
    for l in (V, F, K, SM): l.clear()
MAT = bpy.data.materials.new('stall'); MAT.use_nodes = True; INFO = {}
# 0 sev usal
cart((.62, .07, .05)); roof((.78, .08, .06), (.92, .88, .8)); pot(-.6, .05, .25, .3, (.5, .06, .01)); pot(-.03, .1, .2, .24, (.6, .22, .03)); lathe(.46, .84, .16, [(.26, 0), (.28, .05), (.27, .05)], STEEL, 18); lathe(.46, .88, .16, [(.25, 0), (.17, .1), (.07, .17), (.001, .19)], (.93, .62, .07), 14)
for i in range(4):
    for j in range(3): box(.62 + (j - 1) * .12, .84 + .0, -.36 + (i % 2) * .12, .11, .07, .11, (.8, .52, .25), vary=.1); box(.62 + (j - 1) * .12, .91, -.3, .11, .07, .11, (.78, .48, .2), vary=.1)
plates(.05, -.32); plates(-.2, -.34, 6); cyl(-.45, .37, .1, .15, .5, (.7, .1, .06), 14); lathe(-.45, .87, .1, [(.15, 0), (.1, .05), (.04, .06), (.04, .1)], (.7, .1, .06), 14); [cyl(-.85 + i * .1, .84, -.36, .035, .15, c, 8) for i, c in enumerate([(.6, .05, .03), (.1, .35, .06), (.75, .6, .2)])]; light(); done('stall0')
# 1 fruit
cart((.08, .3, .2)); roof((.05, .32, .55), (.07, .38, .62), n=5); box(0, .84, .22, 1.86, .05, .62, DARK, tilt=.16); box(0, .84, -.34, 1.8, .16, .3, WOOD)
heap(-.7, .22, .42, .56, .87, .05, (.95, .55, .06), 3, sy=1.15); heap(-.24, .22, .42, .56, .87, .048, (.95, .33, .03), 3); heap(.22, .22, .42, .56, .87, .048, (.68, .05, .05), 3); heap(.68, .22, .4, .56, .87, .055, (.32, .5, .09), 2); [ball(-.6 + i * .34, 1.12, -.34, .13, (.09, .26, .07) if i % 2 else (.13, .33, .09), .95, 10) for i in range(4)]
for b in range(5):
    x = -.75 + b * .36; rod((x, 2.12, .5), (x, 1.92, .5), .006, DARK, 4)
    for q in range(9): a = q / 9 * math.tau; rod((x + .02 * math.cos(a), 1.92, .5 + .02 * math.sin(a)), (x + .085 * math.cos(a), 1.78, .5 + .085 * math.sin(a)), .017, (.9, .68, .07), 5); rod((x + .085 * math.cos(a), 1.78, .5 + .085 * math.sin(a)), (x + .07 * math.cos(a), 1.69, .5 + .07 * math.sin(a)), .013, (.72, .58, .08), 5)
box(.8, 1.0, -.34, .2, .22, .2, STEEL); light(); done('stall1')
# 2 chai
cart((.13, .26, .5)); roof((.94, .66, .08), (.9, .56, .05), n=7); box(-.5, .84, 0, .62, .13, .5, (.2, .2, .21)); lathe(-.62, .97, 0, [(.14, 0), (.17, .06), (.15, .17), (.07, .21), (.03, .25), (.001, .25)], (.6, .6, .6), 16); rod((-.5, 1.04, 0), (-.36, 1.15, 0), .022, (.6, .6, .6)); rod((-.74, 1.12, 0), (-.62, 1.27, 0), .012, RUB); rod((-.62, 1.27, 0), (-.5, 1.12, 0), .012, RUB); pot(-.3, .05, .13, .14, (.55, .3, .13), .97)
for i in range(5): x = .08 + i * .19; lathe(x, .84, .3, [(.075, 0), (.08, .02), (.08, .19), (.06, .22)], [(.75, .5, .2), (.6, .3, .1), (.85, .7, .4), (.5, .22, .08), (.8, .6, .15)][i], 12); cyl(x, 1.06, .3, .065, .04, RED if i % 2 else YEL, 12)
for i in range(6):
    for j in range(3): lathe(.2 + i * .09, .84 + j * .05, -.05, [(.026, 0), (.034, .08), (.03, .08), (.024, .01)], (.62, .3, .1) if j == 2 else (.7, .78, .76), 8)
box(.55, .84, -.34, .55, .2, .22, (.7, .12, .08)); box(.55, 1.04, -.34, .5, .12, .2, (.85, .75, .5)); cyl(.55, .37, .1, .15, .46, (.7, .1, .06), 14); rod((-.3, 1.14, .05), (-.02, 1.34, -.06), .008, STEEL); light(); done('stall2')
# 3 pani puri, with a big umbrella
cart((.75, .3, .06), w=1.6); r = 1.3; n = 16; cols = [(.85, .1, .12), (.95, .85, .7), (.08, .42, .3), (.95, .65, .08)]
rod((.62, .8, -.4), (.35, 2.5, -.05), .024, STEEL)
for i in range(n):
    a, b = i / n * math.tau, (i + 1) / n * math.tau; v = []
    for t in (0, .35, .7, 1): q = r * math.sin(t * 1.2) / math.sin(1.2); h = 2.5 - .5 * (1 - math.cos(t * 1.2)) / (1 - math.cos(1.2)); v += [(.35 + q * math.cos(a), h, -.05 + q * math.sin(a)), (.35 + q * math.cos(b), h, -.05 + q * math.sin(b))]
    add(v, [f for j in range(3) for f in ((j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2), (j * 2 + 2, j * 2 + 3, j * 2 + 1, j * 2))], cols[i // 2 % 4], True)
for s in (-1, 1):
    for k in (-1, 1): rod((-.25 + s * .42, .84, k * .24 + .15), (-.25 + s * .42, 1.36, k * .24 + .15), .014, STEEL)
    rod((-.67, 1.36, s * .24 + .15), (.17, 1.36, s * .24 + .15), .014, STEEL); rod((-.25 + s * .42, 1.36, -.09), (-.25 + s * .42, 1.36, .39), .014, STEEL)
heap(-.25, .15, .78, .44, .85, .034, (.86, .55, .18), 5, .15); lathe(.5, .84, .18, [(.12, 0), (.21, .1), (.21, .22), (.12, .32), (.14, .36)], (.55, .2, .09), 16); lathe(.5, .9, .18, [(.215, 0), (.225, .06), (.215, .12)], (.8, .06, .1), 16); pot(.42, -.28, .15, .2, (.16, .3, .05)); pot(.05, -.32, .13, .16, (.4, .16, .04)); [box(-.5 + i * .13, .84, -.36, .1, .03 + .02 * (i % 2), .12, WHITE) for i in range(3)]; done('stall3')
# 4 kites for Uttarayan
cart((.5, .1, .4)); [rod((s * .92, .8, k), (s * .92, 2.35, k), .022, DARK) for s in (-1, 1) for k in (-.45, .1)]; [rod((-.92, y, .1), (.92, y, .1), .016, DARK) for y in (1.5, 2.35)]; pal = [(.85, .08, .1), (.95, .68, .05), (.06, .4, .75), (.07, .5, .25), (.9, .25, .55), (.95, .4, .04), (.45, .1, .55), (.92, .9, .84)]
def patang(x, y, z, s, c, c2):
    v = [(x, y + s, z), (x + s, y, z + .03), (x, y - s, z), (x - s, y, z + .03)]; add(v + [(a, b, q - .006) for a, b, q in v], [(0, 3, 2, 1), (4, 5, 6, 7)], c); m = .5; add([(x, y + s * m, z + .012), (x + s * m, y, z + .028), (x, y - s * m, z + .012), (x - s * m, y, z + .028)], [(0, 3, 2, 1)], c2); add([(x, y - s * .93, z + .01), (x + s * .24, y - s * 1.28, z + .01), (x - s * .24, y - s * 1.28, z + .01)], [(0, 2, 1), (0, 1, 2)], c2); rod((x, y - s, z), (x, y + s, z), .006, WOOD, 4)
for r_ in range(2):
    for i in range(5 - r_): patang((i - (4 - r_) / 2) * .42, 2.05 - r_ * .42, .13 + r_ * .03, .235, pal[(i * 3 + r_) % 8], pal[(i * 3 + r_ + 4) % 8])
for i in range(3):
    for j in range(7): patang(-.6 + i * .5, 1.12, -.08 - j * .012, .24, pal[(i * 2 + j) % 8], pal[(i + j * 3 + 2) % 8])
for i in range(7): x = -.75 + i * .25; rod((x, .92, .22), (x, .92, .47), .066, pal[(i + 2) % 8], 12); [lathe(x, .92, .3, [(.001, 0)] * 2, WOOD, 4)]; rod((x, .92, .14), (x, .92, .55), .013, WOOD); rod((x, .92, .215), (x, .92, .225), .085, WOOD, 12); rod((x, .92, .465), (x, .92, .475), .085, WOOD, 12)
done('stall4')
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, use_selection=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Color', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=False, export_texcoords=False)
import os; open(OUT + '.log', 'w').write(f'{INFO} {os.path.getsize(OUT)} bytes')
