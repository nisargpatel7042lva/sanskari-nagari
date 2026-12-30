# Makes the shared building materials (public/tex/b_*.webp) from CC0 pictures by Poly Haven, plus one carved stone pattern drawn here.
# uv run --with numpy --with opencv-python-headless tools/landmarks/textures.py <download folder>
import json, os, sys, urllib.request, concurrent.futures as cf
import cv2, numpy as np
D = sys.argv[1]; OUT = 'public/tex/'; H = {'User-Agent': 'asset-fetch/1.0'}; os.makedirs(D, exist_ok=True)
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()
def fetch(i):
    if os.path.exists(f'{D}/{i}_n.jpg'): return
    f = json.loads(get('https://api.polyhaven.com/files/' + i))
    for k, n in (('Diffuse', 'd'), ('nor_gl', 'n')): open(f'{D}/{i}_{n}.jpg', 'wb').write(get(f[k]['1k']['jpg']['url']))
with cf.ThreadPoolExecutor(3) as x: list(x.map(fetch, ['red_brick', 'stone_tile_wall', 'ceramic_roof_01', 'white_plaster_02']))
rd = lambda i, n: cv2.imread(f'{D}/{i}_{n}.jpg').astype(np.float32)
def save(name, im, n, q=82):
    cv2.imwrite(f'{OUT}b_{name}.webp', np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q]); cv2.imwrite(f'{OUT}b_{name}_n.webp', np.clip(n, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84])
def grey(im, mean, colour=.35, contrast=1.0):     # near-grey, so that every building can have its own colour
    g = im.mean(2, keepdims=True); im = g + (im - g) * colour; m = im.mean((0, 1)); return (im / m - 1) * mean * contrast + mean
b = rd('red_brick', 'd'); save('brick', b * np.array([.86, .92, 1.12]) * 1.06, rd('red_brick', 'n'))
l = b.mean(2, keepdims=True); sat = (b.max(2, keepdims=True) - b.min(2, keepdims=True)); isb = np.clip((sat - 28) / 40, 0, 1); isb = cv2.GaussianBlur(isb, (0, 0), 1.2)[..., None]    # brick or mortar?
y = l / l[isb > .6].mean(); yb = np.array([140, 188, 214]) * (y ** .8); mo = np.array([150, 176, 190]) * (y ** .5) * .82; cv2.imwrite(f'{OUT}b_ybrick.webp', np.clip(yb * isb + mo * (1 - isb), 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 82])
save('stone', grey(rd('stone_tile_wall', 'd'), 205, .5, 1.25), rd('stone_tile_wall', 'n')); save('smooth', grey(rd('white_plaster_02', 'd'), 212, .4, .8), rd('white_plaster_02', 'n'))
t = rd('ceramic_roof_01', 'd'); g = t.mean(2, keepdims=True); g = g / g.mean(); warm = np.array([74, 92, 158]) * g ** 1.05; save('tiles', warm * .82 + t * .22, rd('ceramic_roof_01', 'n'))
# Carved stone: vines with leaves and flowers in rows, as a height picture
N = 512; yy, xx = np.mgrid[0:N * 2, 0:N * 2].astype(np.float32) / N; ht = np.zeros((N * 2, N * 2), np.float32)
def put(cx, cy, r, shape, h=1.0):
    global ht
    for ox in (-2, 0, 2):
        for oy in (-2, 0, 2):
            dx, dy = xx - cx - ox, yy - cy - oy; R = np.hypot(dx, dy); m = R < r * 1.6
            if m.any(): ht[m] = np.maximum(ht[m], h * shape(dx[m] / r, dy[m] / r))
dome = lambda d, w=.18: np.clip(1 - d / w, 0, 1) ** .6
def flower(k): return lambda x, y: np.maximum(np.clip(1.15 - np.hypot(x, y) / (.62 + .38 * np.abs(np.cos(np.arctan2(y, x) * k / 2))), 0, 1) ** .5 * (1 - .45 * (np.abs(np.sin(np.arctan2(y, x) * k / 2)) < .12)), 1.25 * np.clip(1 - np.hypot(x, y) / .26, 0, 1) ** .5)
def leaf(a): return lambda x, y: np.clip(1 - (np.abs(x * np.cos(a) + y * np.sin(a)) ** 1.6 + (np.abs(-x * np.sin(a) + y * np.cos(a)) / .42) ** 1.6), 0, 1) ** .5 * (1 - .4 * (np.abs(-x * np.sin(a) + y * np.cos(a)) < .05))
for row in range(2):          # two bands with a winding vine
    c = .5 + row; ph = row * np.pi; d = np.abs(yy - (c + .2 * np.sin(xx * 2 * np.pi + ph))) / np.sqrt(1 + (.2 * 2 * np.pi * np.cos(xx * 2 * np.pi + ph)) ** 2); ht = np.maximum(ht, .7 * dome(d, .035))
    for k in range(4): x = .25 + k * .5; s = 1 if (k + row) % 2 == 0 else -1; put(x, c - s * .14, .17, flower(8)); put(x + .2, c + s * .24, .12, leaf(.7 * s), .85); put(x - .2, c + s * .24, .12, leaf(-.7 * s), .85); put(x, c + s * .3, .09, leaf(1.57), .8); put(x + .12, c - s * .33, .08, leaf(.4), .7); put(x - .12, c - s * .33, .08, leaf(-.4), .7)
    for e in (.03, .97): ht = np.maximum(ht, .95 * dome(np.abs(yy - row - e), .035))
    be = np.hypot(((xx * 14) % 1 - .5) / 14, yy - row - .075); ht = np.maximum(ht, .8 * dome(be, .026)); be = np.hypot(((xx * 14) % 1 - .5) / 14, yy - row - .925); ht = np.maximum(ht, .8 * dome(be, .026))
ht = cv2.GaussianBlur(np.pad(ht, 16, mode='wrap'), (0, 0), 1.3)[16:-16, 16:-16]; P = np.pad(ht, 1, mode='wrap'); gx = (P[1:-1, 2:] - P[1:-1, :-2]) * 9; gy = (P[2:, 1:-1] - P[:-2, 1:-1]) * 9; n = np.dstack([np.ones_like(gx), gy, -gx]); n /= np.linalg.norm(n, axis=2, keepdims=True)
blur = cv2.GaussianBlur(np.pad(ht, 64, mode='wrap'), (0, 0), 14)[64:-64, 64:-64]; ao = np.clip(.8 + (ht - blur) * .5 + ht * .16, .5, 1.05); sm = grey(rd('white_plaster_02', 'd'), 212, .4, .7); save('carved', sm * ao[..., None], n * 127.5 + 127.5)
