// The real map of Vadodara: roads, buildings, ground heights, and the questions the game asks about them.
import { image } from '../net.js'; import { Hash, clamp, d2, lerp } from '../core.js';

export const map = { ready: false };
export const FLOOR = 3.2;
const STEP = 0.7;                       // how high a wheel or a foot can climb
let depth, DW, DH, X0, Z0, X1, Z1, RES;

// Room around the modelled landmarks: x, z, radius for houses, and more metres for trees
const CLEAR = [[-1735, 966, 0, 76], [-1775, 966, 0, 70], [-1695, 966, 0, 70], [1414, 210, 17, 6], [371, -221, 30, 8], [2385, 592, 22, 10], [1899, 640, 66], [330, 1250, 62, 14], [330, 1340, 62, 14], [255, 1290, 48, 20], [112, -721, 62, 8], [-192, -496, 14, 36], [-129, -471, 14, 36], [-160, -480, 11, 46], [1414, 983, 7, 26], [1430, 976, 7, 34], [1445, 968, 7, 26], [490, -1432, 0, 26], [1416, 948, 11, 8], [747, 2029, 16, 34], [-574, -864, 10, 0], [-630, -866, 4, 52], [-599, -884, 0, 48], [1457, 961, 4, 0], [1387, 997, 4, 0], [-220, -541, 0, 4], [115, -851, 8, 22], [-1798, -1835, 30, 36], [60.5, -380.5, 0, 14], [-682, -573, 4, 24], [-667, -550, 4, 20], [-668, -520, 0, 20], [-676, -612, 0, 20], [1192, 307, 5, 24], [2358, 485, 5, 26], [1003, 222, 9, 16], [1014, 214, 0, 14], [1160, 2634, 48, 4], [1122, 2622, 0, 24], [1198, 2622, 0, 24], [1160, 2600, 0, 26]];
// The Joy Train runs round this ring in Sayaji Baug, so no tree stands on its track
export const JOY = { x: 165, z: -1010, rx: 45, rz: 75 }; const onTrack = (x, z) => Math.abs(Math.hypot((x - JOY.x) / JOY.rx, (z - JOY.z) / JOY.rz) - 1) < 0.06;
export async function loadMap(progress = () => {}) {
  const [j, bin, img] = await Promise.all([
    fetch('./data/map.json').then((r) => r.json()), fetch('./data/city.bin').then((r) => r.arrayBuffer()),
    image('./data/ground.png'),
  ]);
  progress(0.4);
  [X0, Z0, X1, Z1] = map.world = j.world; RES = j.res; map.groundImage = img;
  const cv = document.createElement('canvas'); DW = cv.width = img.width; DH = cv.height = img.height;
  const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(img, 0, 0);
  const px = cx.getImageData(0, 0, DW, DH).data; depth = new Float32Array(DW * DH); map.green = new Uint8Array(DW * DH);
  for (let i = 0; i < depth.length; i++) { depth[i] = px[i * 4 + 1] / 25; map.green[i] = px[i * 4]; }
  map.names = j.names; map.areas = j.areas; map.kirti = j.kirti.map((v) => v / 10);
  const dec = (l) => { const o = new Float32Array(l.length); for (let i = 0; i < l.length; i++) o[i] = l[i] / 10; return o; };
  map.rails = j.rails.map(([main, l]) => ({ main, p: dec(l) })); map.platforms = j.platforms.map(dec); map.lakes = j.lakes.map(dec); map.greens = j.greens.map(dec); map.river = j.river.map(dec);
  map.places = Object.fromEntries(Object.entries(j.places).map(([k, l]) => { const p = dec(l); let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (let i = 0; i < p.length; i += 2) { x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); z0 = Math.min(z0, p[i + 1]); z1 = Math.max(z1, p[i + 1]); } return [k, { p, x: (x0 + x1) / 2, z: (z0 + z1) / 2, w: x1 - x0, d: z1 - z0 }]; }));

  // Roads
  map.nodes = j.nodes.map(([x, z, y]) => ({ x: x / 10, z: z / 10, y: y / 10, out: [], degree: 0 }));
  map.segs = new Hash(24); map.decks = new Hash(24); map.cuts = new Hash(24); map.edges = []; map.bridges = j.bridges;
  j.edges.forEach(([a, b, c, w, one, n, flags, l], id) => {
    const p = dec(l); const e = { id, a, b, c, w: w / 10, one, name: map.names[n], fly: flags & 1, over: flags >> 1 & 1, net: flags >> 2 & 1, cut: flags >> 3 & 3, p, len: 0, at: [0] };
    for (let i = 3; i < p.length; i += 3) { e.len += d2(p[i], p[i + 1], p[i - 3], p[i - 2]); e.at.push(e.len); }
    map.edges.push(e); map.nodes[a].degree++; map.nodes[b].degree++;
    if (e.net) { map.nodes[a].out.push({ e, dir: 1, to: b }); if (!one) map.nodes[b].out.push({ e, dir: -1, to: a }); }
    for (let i = 0; i + 3 < p.length; i += 3) {
      const s = { e, i, ax: p[i], az: p[i + 1], ay: p[i + 2], bx: p[i + 3], bz: p[i + 4], by: p[i + 5], h: e.w / 2 }; const m = s.h + 1;
      const box = [Math.min(s.ax, s.bx) - m, Math.min(s.az, s.bz) - m, Math.max(s.ax, s.bx) + m, Math.max(s.az, s.bz) + m];
      map.segs.add(...box, s); if (e.fly || e.over) map.decks.add(...box, s); if (e.cut && Math.min(s.ay, s.by) < -0.04) map.cuts.add(box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3, s);
    }
  });

  // Buildings and trees
  const v = new DataView(bin); let o = 8; const nb = v.getUint32(0, true); const nt = v.getUint32(4, true);
  map.buildings = new Array(nb); map.walls = new Hash(20); map.tiles = new Map();
  for (let i = 0; i < nb; i++) {
    const n = v.getUint8(o); const f = v.getUint8(o + 3); const b = { id: i, floors: v.getUint8(o + 1), front: v.getUint8(o + 2), shop: f & 1, rc: f >> 1 & 7, rd: f >> 4, p: new Float32Array(n * 2) }; o += 4;
    let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; let a = 0;
    for (let k = 0; k < n; k++, o += 4) { const x = v.getInt16(o, true) / 10; const z = v.getInt16(o + 2, true) / 10; b.p[k * 2] = x; b.p[k * 2 + 1] = z; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    for (let k = 0; k < n; k++) { const m = (k + 1) % n; a += b.p[k * 2] * b.p[m * 2 + 1] - b.p[m * 2] * b.p[k * 2 + 1]; }
    b.x = (x0 + x1) / 2; b.z = (z0 + z1) / 2; b.box = [x0, z0, x1, z1]; b.area = Math.abs(a) / 2; b.top = b.floors * FLOOR + 0.9;
    if (n > 2 && CLEAR.some(([x, z, r]) => Math.hypot(b.x - x, b.z - z) < r)) { b.gone = true; b.floors = 0; continue; }
    map.buildings[i] = b; map.walls.add(x0 - 1, z0 - 1, x1 + 1, z1 + 1, b); tile(b.x, b.z).buildings.push(b);
  }
  map.buildings = map.buildings.filter(Boolean); map.trunks = new Hash(16); map.trees = [];
  for (let i = 0; i < nt; i++, o += 6) {
    const t = { x: v.getInt16(o, true) / 10, z: v.getInt16(o + 2, true) / 10, kind: v.getUint8(o + 4), s: v.getUint8(o + 5) / 100, id: i, r: 0.3 };
    if (onTrack(t.x, t.z) || CLEAR.some(([x, z, r, k = 0]) => Math.hypot(t.x - x, t.z - z) < r + k)) continue;
    map.trees.push(t); tile(t.x, t.z).trees.push(t); map.trunks.add(t.x, t.z, t.x, t.z, t);
  }
  for (const e of map.edges) { const m = (e.p.length / 6 | 0) * 3; tile(e.p[m], e.p[m + 1]).edges.push(e); }
  map.posts = new Hash(16);              // lamp posts, pillars and other thin solid things: { x, z, r, y0, y1 }
  map.ramps = [];                        // stunt ramps: { x, z, dir, w, l, h }
  map.solids = new Hash(20);             // solid boxes of the landmarks, same shape as buildings
  map.ready = true;
}

export const TILE = 240;

export function tile(x, z) { const i = Math.floor((x - X0) / TILE), j = Math.floor((z - Z0) / TILE); const k = i * 100 + j; let t = map.tiles.get(k); if (!t) map.tiles.set(k, t = { k, i, j, x: X0 + i * TILE, z: Z0 + j * TILE, buildings: [], trees: [], edges: [] }); return t; }

// ---- the ground
export function terrain(x, z) {
  const u = clamp((x - X0) / RES - 0.5, 0, DW - 1.001), v = clamp((z - Z0) / RES - 0.5, 0, DH - 1.001); const i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * DW + i;
  return -(lerp(lerp(depth[k], depth[k + 1], a), lerp(depth[k + DW], depth[k + DW + 1], a), b));
}
export const greenAt = (x, z) => map.green[clamp((z - Z0) / RES | 0, 0, DH - 1) * DW + clamp((x - X0) / RES | 0, 0, DW - 1)];
export function onSeg(s, x, z) { const dx = s.bx - s.ax, dz = s.bz - s.az; const l = dx * dx + dz * dz || 1e-6; const t = clamp(((x - s.ax) * dx + (z - s.az) * dz) / l); const px = s.ax + dx * t, pz = s.az + dz * t; return { t, d: Math.hypot(x - px, z - pz), y: s.ay + (s.by - s.ay) * t, px, pz }; }

// Underpasses: the street goes down (cut 1), and under the railway it is a tunnel with the ground on top of it (cut 2)
export const ROOF = -0.72;
export function pit(x, z, y) {
  let sum = 0, all = 0, tube = null;
  for (const s of map.cuts.at(x, z)) {
    const q = onSeg(s, x, z), e = s.e; if (q.d > s.h + (e.c < 4 ? 2.6 : 0.6)) continue;
    if (e.cut > 1) { if (!(q.t === 0 && s.i === 0) && !(q.t === 1 && s.i === e.p.length - 6)) tube = q.y; } else { const k = (q.t > 0 && q.t < 1 ? 1 : 0.2) / (q.d * q.d + 0.05) ** 1.5; sum += q.y * k; all += k; }   // streets that go down next to each other: a smooth step between them
  }
  return tube === null ? (all ? sum / all : null) : y < tube + 3 ? tube : null;
}
export const inTunnel = (x, z) => { for (const s of map.cuts.at(x, z)) { if (s.e.cut < 2) continue; const q = onSeg(s, x, z); if (q.d < s.h + 0.6 && q.t > 0 && q.t < 1) return true; } return false; };

// Highest thing to stand on that is not above the head. `out` tells what it was.
export const under = { deck: null, wall: 0, ramp: null };
export function groundAt(x, z, y = 50) {
  let g = terrain(x, z); under.deck = null; under.wall = 0; under.ramp = null; if (g > -0.5) g = pit(x, z, y) ?? g;
  // Beyond the end of a piece of deck only fills the gap in a bend: there the next piece (with its own height) is what you stand on
  const l = map.decks.at(x, z), on = []; for (const s of l) { const q = onSeg(s, x, z); if (q.d > s.h) continue; on.push([s, q, q.t > 0 && q.t < 1]); }
  for (const [s, q, mid] of on) { if (!mid && on.some((o) => o[2] && Math.abs(o[1].y - q.y) < 1.6)) continue;
    if (q.y <= y + STEP) { if (q.y >= g - 0.01) { if (q.y > g + 0.3 || q.y > 0.3) under.deck = s; g = Math.max(g, q.y); } } else if (q.y < y + 3.6) under.wall = Math.max(under.wall, q.y);
  }
  for (const r of map.ramps) {
    const dx = x - r.x, dz = z - r.z; if (dx * dx + dz * dz > r.l * r.l + r.w * r.w) continue;
    const f = dx * Math.sin(r.dir) + dz * Math.cos(r.dir), s = dx * Math.cos(r.dir) - dz * Math.sin(r.dir);
    if (Math.abs(s) > r.w / 2 || f < 0 || f > r.l) continue;
    const h = (r.y ?? 0) + r.h * (f / r.l) ** 1.35; if (h <= y + STEP + 0.4) { if (h > g) { g = h; under.ramp = r; under.deck = null; } } else under.wall = Math.max(under.wall, h);
  }
  return g;
}

// ---- walls. Pushes a circle out of buildings; returns the push and the wall direction, or null.
const hit = { nx: 0, nz: 0, x: 0, z: 0, b: null, post: null };
export function pushOut(x, z, r, y = 0, h = 1.6) {
  let any = null; let px = x, pz = z;
  const test = (b) => {
    if (y > (b.top ?? 9) - 0.2 || y + h < (b.y0 ?? -9)) return;
    if (px < b.box[0] - r || px > b.box[2] + r || pz < b.box[1] - r || pz > b.box[3] + r) return;
    const p = b.p, n = p.length; let inside = false, best = 1e9, bx = 0, bz = 0;
    for (let i = 0, j = n - 2; i < n; j = i, i += 2) {
      const ax = p[j], az = p[j + 1], cx = p[i], cz = p[i + 1];
      if ((az > pz) !== (cz > pz) && px < (cx - ax) * (pz - az) / (cz - az) + ax) inside = !inside;
      const dx = cx - ax, dz = cz - az; const t = clamp(((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz || 1e-6)); const qx = ax + dx * t, qz = az + dz * t; const d = (px - qx) ** 2 + (pz - qz) ** 2;
      if (d < best) { best = d; bx = qx; bz = qz; }
    }
    const d = Math.sqrt(best); if (!inside && d >= r) return;
    let nx = px - bx, nz = pz - bz; const l = Math.hypot(nx, nz) || 1e-6; nx /= l; nz /= l; if (inside) { nx = -nx; nz = -nz; }
    px = bx + nx * (r + 0.001); pz = bz + nz * (r + 0.001); hit.nx = nx; hit.nz = nz; hit.b = b; hit.post = null; any = hit;
  };
  for (const b of map.walls.at(x, z)) test(b);
  for (const b of map.solids.at(x, z)) test(b);
  const post = (t, y0, y1) => { if (y > y1 || y + h < y0) return; const dx = px - t.x, dz = pz - t.z, m = r + t.r, d = dx * dx + dz * dz; if (d >= m * m || t.gone) return; const l = Math.sqrt(d) || 1e-6; hit.nx = dx / l; hit.nz = dz / l; px = t.x + hit.nx * m; pz = t.z + hit.nz * m; hit.b = null; hit.post = t; any = hit; };
  map.trunks.near(x, z, r + 0.6, (t) => post(t, -9, 4)); map.posts.near(x, z, r + 1.2, (t) => post(t, t.y0 ?? -9, t.y1 ?? 6));
  if (any) { any.x = px; any.z = pz; }
  return any;
}
// Is there a building between two points? Used by the camera, the police and the guards.
export function blocked(ax, az, bx, bz, y = 2) {
  const L = d2(ax, az, bx, bz); let found = 0; if (L < 0.1) return 0;
  const step = 14; const seen = new Set();
  for (let s = 0; s <= L + step; s += step) {
    const t = Math.min(1, s / L), x = lerp(ax, bx, t), z = lerp(az, bz, t);
    for (const H of [map.walls, map.solids]) for (const b of H.at(x, z)) {
      if (seen.has(b)) continue; seen.add(b); if (b.top < y || (b.y0 ?? -9) > y) continue;
      const p = b.p, n = p.length;
      for (let i = 0, j = n - 2; i < n; j = i, i += 2) {
        const rx = bx - ax, rz = bz - az, sx = p[i] - p[j], sz = p[i + 1] - p[j + 1], q = rx * sz - rz * sx; if (Math.abs(q) < 1e-9) continue;
        const u = ((p[j] - ax) * sz - (p[j + 1] - az) * sx) / q, w = ((p[j] - ax) * rz - (p[j + 1] - az) * rx) / q;
        if (u >= 0 && u <= 1 && w >= 0 && w <= 1 && (!found || u < found)) found = Math.max(u, 1e-4);
      }
    }
    if (found && found < t) break;
  }
  return found;                          // 0 = clear, otherwise how far along the line the wall is
}

// ---- roads
export function nearestRoad(x, z, { max = 60, net = true, big = 9, y = 0 } = {}) {
  let best = null, bd = max;
  for (let r = 12; r <= max * 2 && !best; r *= 2.2) map.segs.near(x, z, r, (s) => { if ((net && !s.e.net) || s.e.c > big) return; const q = onSeg(s, x, z); const d = q.d + Math.abs(q.y - y) * 3; if (d < bd) { bd = d; best = { s, e: s.e, d: q.d, x: q.px, z: q.pz, y: q.y, along: s.e.at[s.i / 3] + q.t * (s.e.at[s.i / 3 + 1] - s.e.at[s.i / 3]) }; } });
  return best;
}
const P = { x: 0, z: 0, y: 0, dx: 0, dz: 0, slope: 0 };
export function along(e, s, out = P) {
  s = clamp(s, 0, e.len); let k = 1; while (k < e.at.length - 1 && e.at[k] < s) k++;
  const a = (k - 1) * 3, b = k * 3, p = e.p, l = e.at[k] - e.at[k - 1] || 1e-6, t = (s - e.at[k - 1]) / l;
  out.x = lerp(p[a], p[b], t); out.z = lerp(p[a + 1], p[b + 1], t); out.y = lerp(p[a + 2], p[b + 2], t); out.dx = (p[b] - p[a]) / l; out.dz = (p[b + 1] - p[a + 1]) / l; out.slope = (p[b + 2] - p[a + 2]) / l; return out;
}
// Shortest drive between two places (A*). Returns points [x, z, y, ...].
const SPEED = [1, 1, 0.95, 0.9, 0.7, 0.45, 0.3];
export function route(ax, az, bx, bz, { oneway = false, ay = 0, by = 0, avoid } = {}) {
  const s = nearestRoad(ax, az, { max: 160, y: ay }), g = nearestRoad(bx, bz, { max: 160, y: by }); if (!s || !g) return null;
  const N = map.nodes, cost = new Map(), from = new Map(), heap = []; const H = (i) => d2(N[i].x, N[i].z, g.x, g.z);
  const push = (f, i) => { let k = heap.length; heap.push([f, i]); while (k) { const q = (k - 1) >> 1; if (heap[q][0] <= f) break; heap[k] = heap[q]; k = q; } heap[k] = [f, i]; };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= last[0]) break; heap[k] = heap[c]; k = c; } heap[k] = last; } return top; };
  const start = (i, c) => { if (c < (cost.get(i) ?? 1e9)) { cost.set(i, c); from.set(i, null); push(c + H(i), i); } };
  if (s.e === g.e && Math.abs(s.along - g.along) < 400) return slice(s.e, s.along, g.along);
  start(s.e.b, s.e.len - s.along); if (!s.e.one || !oneway) start(s.e.a, s.along);
  const goalA = g.e.a, goalB = g.e.b; let end = -1; let n = 0;
  while (heap.length && n++ < 24000) {
    const [f, i] = pop(); if (f > cost.get(i) + H(i) + 0.01) continue; if (i === goalA || i === goalB) { end = i; break; }
    const c0 = cost.get(i); const arcs = oneway ? N[i].out : (N[i].all ??= allArcs(i));
    for (const o of arcs) { if (avoid?.(o.e)) continue; const c = c0 + o.e.len / SPEED[o.e.c]; if (c < (cost.get(o.to) ?? 1e9)) { cost.set(o.to, c); from.set(o.to, { i, o }); push(c + H(o.to), o.to); } }
  }
  if (end < 0) return null;
  const chain = []; let i = end; while (from.get(i)) { const f = from.get(i); chain.push(f.o); i = f.i; } chain.reverse();
  const out = [...slice(s.e, s.along, i === s.e.b ? s.e.len : 0)];
  for (const o of chain) out.push(...slice(o.e, o.dir > 0 ? 0 : o.e.len, o.dir > 0 ? o.e.len : 0).slice(3));
  out.push(...slice(g.e, end === g.e.a ? 0 : g.e.len, g.along).slice(3)); return out;
}
let arcs; function allArcs(i) { if (!arcs) { arcs = map.nodes.map(() => []); for (const e of map.edges) if (e.net) { arcs[e.a].push({ e, dir: 1, to: e.b }); arcs[e.b].push({ e, dir: -1, to: e.a }); } } return arcs[i]; }
function slice(e, s0, s1) { const o = {}; const r = []; const add = (s) => { along(e, s, o); r.push(o.x, o.z, o.y); }; add(s0); if (s1 > s0) { for (const a of e.at) if (a > s0 && a < s1) add(a); } else for (let k = e.at.length - 1; k >= 0; k--) if (e.at[k] < s0 && e.at[k] > s1) add(e.at[k]); add(s1); return r; }
export function pathLength(p) { let l = 0; for (let i = 3; i < p.length; i += 3) l += d2(p[i], p[i + 1], p[i - 3], p[i - 2]); return l; }
export const areaAt = (x, z) => { let b = null, bd = 1e9; for (const a of map.areas) { const d = d2(x, z, a[1], a[2]); if (d < bd) { bd = d; b = a; } } return b[0]; };
