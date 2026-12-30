# Tiling wall pictures (4 x 4 m each) for landmarks2.py: python prep3.py <work dir>
import cv2, numpy as np, sys
T = sys.argv[1] + '/tex/'; R = np.random.default_rng(4); N = 512
def cloud(n, k, a):
    o = np.zeros((n, n), np.float32)
    for s, w in ((k, 1), (k * 2, .5), (k * 4, .25), (k * 8, .12)): g = R.random((s, s)).astype(np.float32); g = np.pad(g, ((0, 1), (0, 1)), mode='wrap'); o += w * cv2.resize(g, (n + n // s, n + n // s), interpolation=cv2.INTER_CUBIC)[:n, :n]
    return (o - o.mean()) / o.std() * a
def brick(name, rgb, mortar, rows=40, cols=16, var=16):
    im = np.zeros((N * 2, N * 2, 3), np.float32) + np.array(mortar[::-1], np.float32); h = N * 2 / rows; w = N * 2 / cols
    for r in range(rows):
        for c in range(-1, cols + 1):
            x = (c + (r % 2) * .5) * w; y = r * h; col = np.array(rgb[::-1], np.float32) + R.normal(0, var) + R.normal(0, 5, 3)
            if R.random() < .07: col *= .72
            x0, x1 = int(max(0, x + 2)), int(min(N * 2, x + w - 2)); im[int(y + 2):int(y + h - 1), x0:x1] = col
    im += (cloud(N * 2, 4, 9) + R.normal(0, 5, (N * 2, N * 2)))[..., None]; cv2.imwrite(T + name + '.png', cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (N, N), interpolation=cv2.INTER_AREA))
def plaster(name, rgb, streak=8, spot=6):
    im = np.zeros((N, N, 3), np.float32) + np.array(rgb[::-1], np.float32); s = cv2.GaussianBlur(R.normal(0, 1, (N, N)).astype(np.float32), (0, 0), sigmaX=3, sigmaY=60); s = s / s.std(); im -= (np.clip(s, 0, 3) * streak)[..., None]; im += (cloud(N, 5, spot) + R.normal(0, 2.5, (N, N)))[..., None]; cv2.imwrite(T + name + '.png', np.clip(im, 0, 255).astype(np.uint8))
def carved(name, rgb):   # rows of small carved figures and flowers in stone
    im = np.zeros((N, N), np.float32); yy, xx = np.mgrid[0:N, 0:N] / N
    im += 26 * np.sign(np.sin(yy * 2 * np.pi * 8)) * (np.abs(np.sin(yy * 2 * np.pi * 8)) > .93); im += 20 * np.sin(xx * 2 * np.pi * 16) * np.sin(yy * 2 * np.pi * 16) * ((yy * 4) % 1 < .5); im += 24 * (np.abs(np.sin(xx * 2 * np.pi * 8)) ** 6) * ((yy * 4) % 1 >= .5); im += cloud(N, 6, 7) + R.normal(0, 4, (N, N))
    cv2.imwrite(T + name + '.png', np.clip(im[..., None] + np.array(rgb[::-1], np.float32), 0, 255).astype(np.uint8))
brick('brick', (150, 74, 56), (176, 150, 126)); plaster('dome', (196, 188, 174), 16, 9); plaster('ochre', (232, 200, 132), 9, 6); plaster('red', (196, 52, 44), 5, 5); plaster('whiteplaster', (236, 236, 232), 6, 3); plaster('trim', (232, 218, 190), 9, 5); carved('carved', (226, 206, 168))
