# blender -b -P street.py -- <work dir> <out.glb>   Road furniture: barricade, speed camera, dhol, wedding lamp, pothole, transformer pole, street pole.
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
def done(name):
    v = [(x, -z, y) for x, y, z in V]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], F); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
    for p, c, s in zip(me.polygons, K, SM):
        p.use_smooth = s
        for l in p.loop_indices: a.data[l].color = (*c, 1)
    me.materials.append(MAT); o = bpy.data.objects.new(name, me); C.collection.objects.link(o); print(name, len(F)); INFO[name] = len(F)
    for l in (V, F, K, SM): l.clear()
MAT = bpy.data.materials.new('stall'); MAT.use_nodes = True; INFO = {}

# police barricade: two A-frames, two striped boards, wheels, a red lamp
BLUE = (.05, .12, .38)
for s in (-1, 1):
    for k in (-1, 1): rod((s * .85, .06, k * .32), (s * .85, 1.2, k * .03), .024, YEL); ball(s * .85, .05, k * .32, .05, RUB, 1, 8)
    rod((s * .85, .32, -.25), (s * .85, .32, .25), .018, YEL)
for z in (.05, -.05): box(0, .72, z, 1.78, .46, .02, YEL, vary=0)
for y in (.36, .5): box(0, y, .0, 1.74, .035, .03, YEL)
for i in range(9): box(-.8 + i * .2, .56, .0, .1, .1, .05, (.05, .05, .05) if i % 2 else YEL, vary=0)
cyl(0, 1.19, 0, .05, .07, DARK, 10); ball(0, 1.3, 0, .06, (1, .08, .05), 1.2, 10); done('barricade')
# speed camera
cyl(0, 0, 0, .2, .12, (.4, .4, .4), 12); cyl(0, .1, 0, .075, 5.1, STEEL, 12); rod((0, 5.05, 0), (0, 5.15, 1.9), .05, STEEL, 8); box(0, 4.72, 1.75, .3, .32, .56, (.82, .84, .86)); cyl(0, 5.2, .2, .03, .5, STEEL, 6); box(0, 5.55, .2, .7, .03, .5, (.03, .05, .16), tilt=-.4); rod((0, 4.87, 2.02), (0, 4.87, 2.12), .1, (.02, .02, .03), 14); box(.0, 5.02, 1.8, .36, .03, .66, (.6, .62, .64)); box(-.26, 4.76, 1.8, .16, .2, .2, (.12, .12, .14)); box(0, 1.2, .1, .34, .5, .16, (.62, .64, .66)); done('camera')
# dhol: the barrel lies along x, with its skins, hoops and ropes
def tube(xs, c, n=20):
    v = [(x, r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau)) for x, r in xs for i in range(n)]
    for j in range(len(xs) - 1): add(v[j * n:(j + 2) * n], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], c, True)
tube([(-.3, .17), (-.2, .205), (0, .22), (.2, .205), (.3, .17)], (.55, .13, .05)); tube([(-.31, .001), (-.31, .175)], (.9, .84, .7)); tube([(.31, .175), (.31, .001)], (.9, .84, .7)); tube([(-.315, .18), (-.27, .188)], (.8, .6, .1)); tube([(.27, .188), (.315, .18)], (.8, .6, .1))
for i in range(12): a, b = i / 12 * math.tau, (i + .5) / 12 * math.tau; rod((-.28, .187 * math.cos(a), .187 * math.sin(a)), (0, .226 * math.cos(b), .226 * math.sin(b)), .006, WHITE, 4); rod((0, .226 * math.cos(b), .226 * math.sin(b)), (.28, .187 * math.cos(a), .187 * math.sin(a)), .006, WHITE, 4)
done('dhol')
# the lamp carried in a wedding procession
cyl(0, 0, 0, .16, .05, (.75, .55, .12), 12); cyl(0, 0, 0, .025, 1.9, (.75, .55, .12), 8)
for i in range(6): a = i / 6 * math.tau; x, z = .3 * math.cos(a), .3 * math.sin(a); rod((0, 1.7, 0), (x, 1.85, z), .014, (.75, .55, .12)); lathe(x, 1.85, z, [(.05, 0), (.075, .08), (.055, .17)], (1, .93, .7), 10)
lathe(0, 1.9, 0, [(.07, 0), (.11, .12), (.07, .26)], (1, .93, .7), 12); done('lamp')
# pothole with water and the plant people put in it
n = 22; rim = []
for r, y in ((1.0, .0), (.82, .035), (.68, .012), (.6, .008)): rim.append([(r * (1 + .13 * math.sin(i * 2.3) + .08 * math.sin(i * 5.1)) * math.cos(i / n * math.tau), y + (.012 * math.sin(i * 7) if y > .03 else 0), r * (1 + .13 * math.sin(i * 2.3) + .08 * math.sin(i * 5.1)) * math.sin(i / n * math.tau)) for i in range(n)])
for j in range(3): add(rim[j] + rim[j + 1], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], [(.17, .16, .15), (.24, .2, .16), (.2, .15, .1)][j], False, .22)
add(rim[3] + [(0, .008, 0)], [((i + 1) % n, i, n) for i in range(n)], (.16, .12, .08), True)
for i in range(9): a = R.uniform(0, 6.28); r = R.uniform(.85, 1.25); box(r * math.cos(a), 0, r * math.sin(a), .1, .06, .08, (.14, .14, .14), a=a, vary=.3)
rod((.1, 0, .05), (.16, 1.5, .08), .022, (.35, .24, .12)); rod((.13, .7, .06), (.42, 1.25, .2), .012, (.35, .24, .12))
for i in range(26):
    a = R.uniform(0, 6.28); y = R.uniform(.75, 1.6); r = R.uniform(.1, .42); x, z = .15 + r * math.cos(a), .07 + r * math.sin(a); s = R.uniform(.09, .15); add([(x, y, z), (x + s * math.cos(a + .6), y + .05, z + s * math.sin(a + .6)), (x + 2 * s * math.cos(a), y - .05, z + 2 * s * math.sin(a)), (x + s * math.cos(a - .6), y + .05, z + s * math.sin(a - .6))], [(0, 1, 2, 3), (3, 2, 1, 0)], (.13, .34, .07), False, .3)
add([(.155, 1.3, .08), (.155, 1.5, .08), (.5, 1.44, .16), (.47, 1.24, .13)], [(0, 1, 2, 3), (3, 2, 1, 0)], (.8, .05, .04)); done('pothole')
# power pole with a transformer
for s in (-1, 1): cyl(s * .9, 0, 0, .11, 8.6, (.55, .54, .52), 10)
for y in (3.4, 8.1, 7.2): box(0, y, 0, 2.5, .1, .12, (.35, .35, .37))
box(0, 3.5, 0, 1.0, 1.05, .62, (.32, .36, .38)); [box(-.42 + i * .12, 3.6, z, .025, .85, .12, (.3, .34, .36)) for i in range(8) for z in (-.36, .36)]; [cyl(x, 4.55, 0, .04, .22, (.5, .16, .08), 8) for x in (-.3, 0, .3)]
[cyl(x, 8.2, 0, .04, .16, (.7, .72, .74), 8) for x in (-1.1, -.55, 0, .55, 1.1)]; box(-.9, 1.4, .16, .42, .62, .2, (.6, .1, .08)); box(.9, 1.7, .13, .3, .3, .03, YEL); [rod((x, 4.75, 0), (x * 1.8, 8.2, 0), .009, RUB, 4) for x in (-.3, 0, .3)]; done('transformer')
# the ordinary street pole that carries the wires
cyl(0, 0, 0, .1, 7.6, (.6, .59, .56), 10); box(0, 7.1, 0, 1.3, .08, .09, (.35, .35, .37)); box(0, 6.6, 0, .9, .07, .08, (.35, .35, .37)); [cyl(x, 7.18, 0, .035, .13, (.75, .77, .8), 8) for x in (-.55, -.2, .2, .55)]; [box(R.uniform(-.1, .1), 5.6 + i * .3, .13, .22, .26, .1, (.2, .2, .22)) for i in range(2)]; lathe(.0, 6.1, .16, [(.16, -.05), (.18, 0), (.16, .05)], RUB, 14); done('pole')
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, use_selection=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Color', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=False, export_texcoords=False)
import os; open(OUT + '.log', 'w').write(f'{INFO} {os.path.getsize(OUT)} bytes')
