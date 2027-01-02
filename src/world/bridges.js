// Everything that is not flat: flyovers, river bridges, footbridges, underpasses, the solar roof of the Akota bridge,
// the bullet train viaduct, and the dividers of the wide roads. Where they are and how high comes from tools/bridges.py.
import { fit } from '../net.js'; import { lite } from '../device.js'; import { THREE, clamp, d2, rng } from '../core.js';
import { ROOF, along, map, onSeg, pit, terrain, tile } from './map.js'; import { Geo } from './geo.js';

const BAR = 0.86, HALF = 0.35, LOW = 4.7, THICK = 0.28;      // parapet height, half of the divider, under this a flyover stands on solid walls, slab
const CONC = [176, 172, 162], LIGHT = [194, 190, 180], DARK = [142, 138, 129], STEEL = [122, 128, 132], YEL = [216, 168, 38], BLK = [44, 43, 42];
const side = (e) => e.w / 2 + (e.c < 4 ? 2.6 : 0.6);

// ---- a line with its directions, and shapes that are pulled along it
const unit = (p, i) => { const x = p[i * 3 + 3] - p[i * 3], z = p[i * 3 + 4] - p[i * 3 + 1], l = Math.hypot(x, z) || 1; return [x / l, z / l]; };
function frames(p, first, last) {
  const n = p.length / 3, out = []; let s = 0;
  for (let i = 0; i < n; i++) {
    const a = i ? unit(p, i - 1) : first ?? unit(p, 0), b = i < n - 1 ? unit(p, i) : last ?? unit(p, n - 2); let x = a[0] + b[0], z = a[1] + b[1]; const l = Math.hypot(x, z) || 1; x /= l; z /= l; const m = 1 / Math.max(0.6, x * b[0] + z * b[1]);
    if (i) s += d2(p[i * 3], p[i * 3 + 1], p[i * 3 - 3], p[i * 3 - 2]); out.push({ x: p[i * 3], z: p[i * 3 + 1], y: p[i * 3 + 2], rx: -z * m, rz: x * m, dx: x, dz: z, s });
  } return out;
}
let joins; function frame(e) {                                // neighbours share their last cross-section, so there is no gap between them
  if (e.fr) return e.fr; if (!joins) { joins = new Map(); for (const q of map.edges) if (q.fly) for (const n of [q.a, q.b]) { if (!joins.has(n)) joins.set(n, []); joins.get(n).push(q); } }
  const next = (node, d) => { let best, bw = 0.94; for (const o of joins.get(node) ?? []) { if (o === e || o.w !== e.w) continue; const u = o.a === node ? unit(o.p, 0) : unit(o.p, o.p.length / 3 - 2).map((v) => -v); const c = Math.abs(u[0] * d[0] + u[1] * d[1]); if (c > bw) { bw = c; best = u[0] * d[0] + u[1] * d[1] > 0 ? u : u.map((v) => -v); } } return best; };
  return e.fr = frames(e.p, next(e.a, unit(e.p, 0)), next(e.b, unit(e.p, e.p.length / 3 - 2)));
}
const P = (f, o, y) => [f.x + f.rx * o, y, f.z + f.rz * o];
// Cross-section = [[metres to the right, height], ...]. Going up faces right, going left faces up, going down faces left, going right faces down
function pull(g, A, B, a, b, col) { if (g.blank) return; for (let j = 0; j + 1 < a.length; j++) { g.col = Array.isArray(col[0]) ? col[j % col.length] : col; g.quad(P(A, ...a[j]), P(B, ...b[j]), P(B, ...b[j + 1]), P(A, ...a[j + 1])); } }
const both = (g, A, B, f, col) => pull(g, A, B, f(A), f(B), col);
const between = (A, B, t) => ({ x: A.x + (B.x - A.x) * t, z: A.z + (B.z - A.z) * t, y: A.y + (B.y - A.y) * t, rx: A.rx + (B.rx - A.rx) * t, rz: A.rz + (B.rz - A.rz) * t, dx: A.dx, dz: A.dz });
const beam = (o, h, w, t) => (f) => [[o + w, f.y + h], [o + w, f.y + h + t], [o - w, f.y + h + t], [o - w, f.y + h], [o + w, f.y + h]];
function prism(g, x, y, z, w0, w1, h, d, a) {                // a block that gets wider (or thinner) to the top
  const s = Math.sin(a), c = Math.cos(a), q = (u, v, k) => [x + u * c + k * s, v, z - u * s + k * c]; const A = q(-w0 / 2, y, d / 2), B = q(w0 / 2, y, d / 2), C = q(w1 / 2, y + h, d / 2), D = q(-w1 / 2, y + h, d / 2), E = q(-w0 / 2, y, -d / 2), F = q(w0 / 2, y, -d / 2), H = q(w1 / 2, y + h, -d / 2), I = q(-w1 / 2, y + h, -d / 2);
  g.quad(A, B, C, D); g.quad(F, E, I, H); g.quad(B, F, H, C); g.quad(E, A, D, I); g.quad(D, C, H, I); g.quad(E, F, B, A);
}
function wall(ax, az, bx, bz, t, y0, top, more) {             // a thin thing nobody can pass
  const l = d2(ax, az, bx, bz); if (l < 0.05) return; const nx = -(bz - az) / l * t, nz = (bx - ax) / l * t, p = [ax + nx, az + nz, bx + nx, bz + nz, bx - nx, bz - nz, ax - nx, az - nz];
  const box = [Math.min(p[0], p[2], p[4], p[6]), Math.min(p[1], p[3], p[5], p[7]), Math.max(p[0], p[2], p[4], p[6]), Math.max(p[1], p[3], p[5], p[7])]; map.solids.add(box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1, { p, box, y0, top, ...more });
}

// ---- before anything is drawn: what is solid, and what belongs to which tile
export function prepareBridges() {
  const D = map.bridges, dec = (l) => l.map((v) => v / 10); const on = (x, z, k, v) => { const t = tile(x, z); (t[k] ??= []).push(v); };
  for (const [id, l] of Object.entries(D.edge)) map.edges[id].rim = l;
  for (const e of map.edges) {
    if (e.fly) { const F = frame(e), h = e.w / 2; for (let i = 0; i + 1 < F.length; i++) { const A = F[i], B = F[i + 1], hi = Math.max(A.y, B.y), lo = Math.min(A.y, B.y); if (hi < 0.5) continue;
      for (const [s, k] of [[-1, e.rim[i] / 3 | 0], [1, e.rim[i] % 3]]) { if (k === 1) continue; const a = P(A, s * (h + 0.16), 0), b = P(B, s * (h + 0.16), 0); wall(a[0], a[2], b[0], b[2], 0.2, hi < LOW ? -9 : lo - 1.9, hi + Math.min(BAR, hi * 2), { rail: true }); }
      if (hi > LOW && lo <= LOW && lo > 1 && e.c < 6) { const f = A.y < B.y ? A : B, a = P(f, -h, 0), b = P(f, h, 0); wall(a[0], a[2], b[0], b[2], 0.3, -9, f.y - 0.3); } } }
    if (e.over) { e.wet = wet(e); for (const [s0, s1] of e.wet) { const F = piece(e, s0, s1, 6), h = e.w / 2 + (e.c < 4 ? 2.1 : 0.2); for (let i = 0; i + 1 < F.length; i++) for (const s of [-1, 1]) { const a = P(F[i], s * (h - 0.1), 0), b = P(F[i + 1], s * (h - 0.1), 0); wall(a[0], a[2], b[0], b[2], 0.14, -2, 0.98, { rail: true }); } } }
  }
  for (const q of D.piers) { const [x, z, y, a, w, kind] = q, p = { x: x / 10, z: z / 10, y: y / 10, a, w: w / 10, kind }; if (p.y < (kind === 2 ? 2.4 : LOW + 0.2)) continue; on(p.x, p.z, 'piers', p); map.posts.add(p.x, p.z, p.x, p.z, { x: p.x, z: p.z, r: kind === 2 ? 0.3 : 1.15, y0: -9, y1: p.y - 1.8 }); }
  for (const q of D.medians) { const m = dec(q); for (let i = 0; i + 3 < m.length; i += 3) on((m[i] + m[i + 3]) / 2, (m[i + 1] + m[i + 4]) / 2, 'medians', { m, i }); }
  for (const [k, polys] of D.holes) { const t = map.tiles.get(k); if (t) t.open = polys.map((rings) => rings.map(dec)); }
  for (const [x, z] of D.trainPiers) map.posts.add(x / 10, z / 10, x / 10, z / 10, { x: x / 10, z: z / 10, r: 1.35, y0: -9, y1: 12 });
  for (const q of D.walls) { const w = dec(q); for (let i = 0; i + 4 < w.length; i += 4) { if (Math.min(w[i + 2], w[i + 6]) > -0.25) continue; const gate = w[i + 3]; wall(w[i], w[i + 1], w[i + 4], w[i + 5], 0.15, gate ? ROOF - 0.1 : -9, 0.95); } }
  tubes = D.tunnels.map(([l, h]) => { const p = []; for (let i = 0; i < l.length; i += 2) p.push(l[i] / 10, l[i + 1] / 10, map.bridges.deep ?? -4); return { F: frames(p), p, h: h / 10 }; });
  for (const t of tubes) for (let i = 0; i + 1 < t.F.length; i++) for (const s of [-1, 1]) { if (shared(t, i, s)) continue; const a = P(t.F[i], s * (t.h + 0.1), 0), b = P(t.F[i + 1], s * (t.h + 0.1), 0); wall(a[0], a[2], b[0], b[2], 0.1, -9, ROOF); }
}
let tubes = []; export const underRoof = (x, z) => { const l = map.bridges.solar; for (let i = 0; i < l.length; i += 3) if (Math.abs(l[i] / 10 - x) + Math.abs(l[i + 1] / 10 - z) < 16) return true; return false; };
const shared = (t, i, s) => { const A = t.F[i], B = t.F[i + 1], m = P(between(A, B, 0.5), s * t.h, 0); return tubes.some((o) => o !== t && o.F.some((f, k) => k && onSeg({ ax: o.F[k - 1].x, az: o.F[k - 1].z, ay: 0, bx: f.x, bz: f.z, by: 0 }, m[0], m[2]).d < o.h - 0.1)); };
const O = {};
function wet(e) { const out = []; let a = -1, last = -9; const h = e.w / 2; for (let s = 0; s <= e.len + 0.01; s += 2) { along(e, s, O); const deep = Math.min(terrain(O.x, O.z), terrain(O.x - O.dz * h, O.z + O.dx * h), terrain(O.x + O.dz * h, O.z - O.dx * h)) < -0.45; if (deep) { if (a < 0) a = s; last = s; } else if (a >= 0 && s - last > 7) { out.push([a, last]); a = -1; } } if (a >= 0) out.push([a, last]); return out.map(([p, q]) => [Math.max(0, p - 3), Math.min(e.len, q + 3)]).filter(([p, q]) => q - p > 3); }
function piece(e, s0, s1, step) { const n = Math.max(1, Math.round((s1 - s0) / step)), p = []; for (let i = 0; i <= n; i++) { along(e, s0 + (s1 - s0) * i / n, O); p.push(O.x, O.z, O.y); } return frames(p); }

// ---- a flyover, one edge of the map at a time. big = seen from far, small = only when you are near
export function drawDeck(g, gd, e) {
  const F = frame(e), h = e.w / 2, box = e.name.startsWith('Atal'); if (e.c === 6) return footbridge(g, gd, e, F); const art = !lite && e.id % 3 !== 1;
  for (let i = 0; i + 1 < F.length; i++) {
    const A = F[i], B = F[i + 1], hi = Math.max(A.y, B.y), lo = Math.min(A.y, B.y), L = B.s - A.s; if (hi < 0.1) continue; const kl = e.rim[i] / 3 | 0, kr = e.rim[i] % 3, ramp = hi < LOW, edge = (k) => (k === 1 ? h : k === 2 ? h + HALF : h + 0.4);
    const foot = (f) => (ramp ? Math.min(-0.1, terrain(f.x, f.z) - 0.3) : f.y - THICK), up = (f) => f.y + Math.min(BAR, f.y * 2), nose = (f) => f.y + Math.min(0.34, f.y);
    // Parapets, and the divider between two decks
    if (kr === 0) both(g, A, B, (f) => [[h + 0.4, foot(f)], [h + 0.4, up(f)], [h + 0.16, up(f)], [h + 0.1, nose(f)], [h - 0.05, f.y]], [CONC, LIGHT, CONC, CONC]);
    if (kl === 0) both(g, A, B, (f) => [[0.05 - h, f.y], [-h - 0.1, nose(f)], [-h - 0.16, up(f)], [-h - 0.4, up(f)], [-h - 0.4, foot(f)]], [CONC, CONC, LIGHT, CONC]);
    if (kr === 2) both(g, A, B, (f) => [[h + HALF, up(f)], [h + 0.2, up(f)], [h + 0.12, nose(f)], [h - 0.05, f.y]], [LIGHT, CONC, CONC]);
    if (!ramp) {
      const l = -edge(kl), r = edge(kr);
      if (box) { const c = (l + r) / 2, b = (r - l) * 0.27; both(g, A, B, (f) => [[l, f.y - THICK], [c - b - 0.55, f.y - 0.44], [c - b, f.y - 1.75], [c + b, f.y - 1.75], [c + b + 0.55, f.y - 0.44], [r, f.y - THICK]], [DARK, CONC, DARK, CONC, DARK]); }
      else { both(g, A, B, (f) => [[l, f.y - THICK], [r, f.y - THICK]], DARK); const n = Math.max(2, Math.round((r - l) / 2.5)); for (let k = 0; k < n; k++) { const u = l + (r - l) * (k + 0.5) / n; both(g, A, B, (f) => [[u - 0.26, f.y - THICK], [u - 0.26, f.y - 1.5], [u + 0.26, f.y - 1.5], [u + 0.26, f.y - THICK]], [CONC, DARK, CONC]); } }
      if (lo <= LOW) { const up2 = A.y < B.y, f = up2 ? A : B, b = Math.min(-0.1, terrain(f.x, f.z) - 0.3), y = f.y - 0.1; g.col = CONC; if (up2) g.quad(P(f, r, b), P(f, l, b), P(f, l, y), P(f, r, y)); else g.quad(P(f, l, b), P(f, r, b), P(f, r, y), P(f, l, y)); }
    }
    if (gd.blank) continue;
    // Close up: a steel rail on the parapet, yellow and black paint on the slopes, panels and pictures on the walls
    for (const [s, k] of [[-1, kl], [1, kr]]) {
      if (k === 1) continue; const o = s * (h + (k ? 0.27 : 0.28)); if (k === 0 && lo > 0.9) { both(gd, A, B, beam(o, BAR + 0.24, 0.035, 0.07), STEEL); gd.col = STEEL; for (let q = 1.25; q < L; q += lite ? 5 : 2.5) { const f = between(A, B, q / L), p = P(f, o, f.y + BAR); gd.box(p[0], p[1], p[2], 0.06, 0.26, 0.06, 0, 15); } }
      if (lo < 7.2 && hi > 0.5) for (let q = 0, c = Math.round(A.s / 1.25); q < L - 0.05; q += 1.25, c++) { const f = between(A, B, q / L), t = between(A, B, Math.min(1, (q + 1.25) / L)), a = [[s * (h - 0.062), f.y + 0.03], [s * (h + 0.088), nose(f)]], b = [[s * (h - 0.062), t.y + 0.03], [s * (h + 0.088), nose(t)]]; if (s > 0) { a.reverse(); b.reverse(); } pull(gd, f, t, a, b, c % 2 ? YEL : BLK); }
      if (!ramp || k || hi < 1) continue; const W = s * (h + 0.413), face = (f, t, y0, y1, y2 = y1, w = W) => { const a = P(f, w, y0), b = P(t, w, y0), c = P(t, w, y2), d = P(f, w, y1); if (s > 0) gd.quad(a, b, c, d); else gd.quad(b, a, d, c); };
      gd.col = [108, 104, 96]; for (let q = (2 - A.s % 2) % 2; q < L; q += 2) { const f = between(A, B, q / L), t = between(A, B, Math.min(1, (q + 0.04) / L)); if (f.y > 0.5) face(f, t, 0, f.y - 0.1); } for (const y of [1.5, 3]) if (lo > y + 0.2) face(A, B, y, y + 0.04);
      if (art && lo > 2.1) { gd.col = [152, 78, 54]; face(A, B, 0.45, 1.95, 1.95, s * (h + 0.42)); gd.col = [236, 226, 204]; for (const y of [0.52, 1.84]) face(A, B, y, y + 0.045, y + 0.045, s * (h + 0.426)); for (let q = 0.9; q < L - 0.4; q += 1.55) dancer(gd, between(A, B, q / L), s * (h + 0.43), s, 0.66, Math.round(A.s + q)); }
    }
  }
}
// A garba dancer, drawn the way Warli wall paintings show people: two triangles, a round head and thin arms
function dancer(g, f, o, s, y, k) {
  const q = (u, v) => [f.x + f.rx * o + f.dx * u * s, y + v, f.z + f.rz * o + f.dz * u * s]; const m = k % 2 ? 1 : -1, line = (a, b, c, d) => { const l = Math.hypot(c - a, d - b), nx = -(d - b) / l * 0.018, ny = (c - a) / l * 0.018; g.quad(q(a - nx, b - ny), q(c - nx, d - ny), q(c + nx, d + ny), q(a + nx, b + ny)); };
  g.col = [240, 231, 212]; g.tri(q(0, 0.5), q(0.17, 0.82), q(-0.17, 0.82)); g.tri(q(-0.2, 0.2), q(0.2, 0.2), q(0, 0.52)); for (let i = 0; i < 6; i++) { const a = i * 1.047, b = a + 1.047; g.tri(q(0.03 * m, 0.94), q(0.03 * m + Math.cos(a) * 0.07, 0.94 + Math.sin(a) * 0.07), q(0.03 * m + Math.cos(b) * 0.07, 0.94 + Math.sin(b) * 0.07)); }
  line(-0.08, 0.21, -0.14 * m - 0.05, 0); line(0.08, 0.21, 0.16 * m + 0.03, 0.03); line(0.16, 0.8, 0.34, 0.92 + 0.1 * m); line(-0.34, 0.92 - 0.1 * m, -0.16, 0.8);
}
function footbridge(g, gd, e, F) {
  const h = e.w / 2, blue = [64, 112, 146]; for (let i = 0; i + 1 < F.length; i++) {
    const A = F[i], B = F[i + 1], L = B.s - A.s, step = Math.abs(A.y - B.y) > 0.3; both(g, A, B, (f) => [[h, f.y - 0.3], [h, f.y + 0.02], [-h, f.y + 0.02], [-h, f.y - 0.3], [h, f.y - 0.3]], [STEEL, step ? DARK : CONC, STEEL, DARK]);
    if (Math.max(A.y, B.y) > 0.8) { for (const s of [-1, 1]) { both(g, A, B, beam(s * h, 1.05, 0.04, 0.08), STEEL); both(g, A, B, beam(s * h, 0.55, 0.025, 0.05), STEEL); } both(g, A, B, (f) => [[h + 0.45, f.y + 2.55], [0, f.y + 2.95], [-h - 0.45, f.y + 2.55]], blue); both(g, A, B, (f) => [[-h - 0.45, f.y + 2.53], [0, f.y + 2.93], [h + 0.45, f.y + 2.53]], [150, 160, 164]); }
    if (gd.blank) continue; for (const s of [-1, 1]) for (let q = 0; q < L; q += 2) { const f = between(A, B, q / L), p = P(f, s * h, f.y); gd.col = STEEL; if (f.y > 0.4) gd.box(p[0], p[1], p[2], 0.08, 2.58, 0.08, 0, 15); }
    if (step) { const n = Math.round(Math.abs(A.y - B.y) / 0.17), a = Math.atan2(A.dx, A.dz); for (let q = 0; q < n; q++) { const f = between(A, B, (q + 0.5) / n); gd.col = q % 2 ? LIGHT : CONC; gd.box(f.x, f.y - 0.16, f.z, h * 2, 0.24, L / n, a, 31); } }
  }
}
export function drawPiers(g, gd, t) {
  for (const p of t.piers ?? []) {
    const { x, z, a, w } = p, base = Math.min(0, terrain(x, z)) - 0.5;
    if (p.kind === 2) { g.col = STEEL; const c = Math.cos(a), s = Math.sin(a); for (const u of [-1, 1]) g.box(x + u * c * (w / 2 - 0.1), base, z - u * s * (w / 2 - 0.1), 0.28, p.y - 0.3 - base, 0.28, a, 15); g.box(x, p.y - 0.62, z, w + 0.3, 0.32, 0.3, a); continue; }
    const top = p.y - (p.kind ? 1.75 : 1.5), cap = Math.min(1.35, top - 2.2); g.col = CONC;
    if (p.kind) { const b = Math.min(3, w * 0.24); g.box(x, base, z, b, top - cap - base, 1.5, a, 15); prism(g, x, top - cap, z, b, w * 0.68, cap * 0.75, 1.7, a); g.box(x, top - cap * 0.25, z, w * 0.68, cap * 0.25, 1.7, a); } else { g.cyl(x, base, z, 1.02, top - cap - base, 16); prism(g, x, top - cap, z, 2.1, w * 0.86, cap * 0.6, 1.8, a); g.box(x, top - cap * 0.4, z, w * 0.86, cap * 0.4, 1.8, a); }
    if (gd.blank) continue; for (let i = 0; i < 4; i++) { gd.col = i % 2 ? BLK : YEL; if (p.kind) gd.box(x, 0.15 + i * 0.35, z, Math.min(3, w * 0.24) + 0.03, 0.35, 1.53, a, 15); else gd.lathe(x, 0.15 + i * 0.35, z, [[1.035, 0], [1.035, 0.35]], 16); }
    gd.col = [30, 30, 31]; gd.box(x, p.y + 0.02, z, w - 0.9, 0.025, 0.14, a, 16); gd.col = [120, 122, 118]; for (const s of [-0.2, 0.2]) gd.box(x + Math.sin(a) * s, p.y + 0.02, z + Math.cos(a) * s, w - 0.9, 0.03, 0.06, a, 16);      // the joint you feel under the wheels
    const u = (w / 2 - 0.5), cx = x + Math.cos(a) * 0.9, cz = z - Math.sin(a) * 0.9; gd.col = [150, 150, 146]; gd.cyl(cx + Math.sin(a) * 0.9, 0, cz + Math.cos(a) * 0.9, 0.08, top, 6); if (u > 99) gd.col = CONC;
  }
}

// ---- bridges over the river and the drains: street level, girders, round columns in the water
export function drawRiver(g, gd, e) {
  for (const [s0, s1] of e.wet ?? []) {
    const F = piece(e, s0, s1, 3), big = e.c < 4, h = e.w / 2 + (big ? 2.1 : 0.2), cable = e.name.includes('Cable'), n = Math.max(2, Math.round(h / 1.3)), deep = s1 - s0 > 20 ? 1.15 : 0.6;
    for (let i = 0; i + 1 < F.length; i++) {
      const A = F[i], B = F[i + 1]; both(g, A, B, (f) => [[h, f.y - 0.4], [h, f.y + 0.26], [h - 0.26, f.y + 0.26], [h - 0.26, f.y], [0.26 - h, f.y], [0.26 - h, f.y + 0.26], [-h, f.y + 0.26], [-h, f.y - 0.4], [h, f.y - 0.4]], [CONC, LIGHT, CONC, DARK, CONC, LIGHT, CONC, DARK]);
      if (cable) { for (const s of [-1, 1]) for (const y of [0.55, 1.02]) both(g, A, B, beam(s * (h - 0.13), y, 0.03, 0.06), [196, 60, 44]); } else { for (let k = 0; k < n; k++) { const u = (k + 0.5) / n * 2 * h - h; both(g, A, B, (f) => [[u - 0.22, f.y - 0.4], [u - 0.22, f.y - 0.4 - deep], [u + 0.22, f.y - 0.4 - deep], [u + 0.22, f.y - 0.4]], [CONC, DARK, CONC]); } for (const s of [-1, 1]) both(g, A, B, beam(s * (h - 0.13), 0.84, 0.11, 0.14), LIGHT); }
      g.col = cable ? [196, 60, 44] : LIGHT; const a = Math.atan2(A.dx, A.dz); for (const s of [-1, 1]) { const p = P(A, s * (h - 0.13), A.y); g.box(p[0], p[1] + 0.2, p[2], cable ? 0.08 : 0.3, 0.86, cable ? 0.08 : 0.34, a, 31); }
      if (!gd.blank) for (const s of [-1, 1]) for (let q = 1; q < (cable ? 12 : 7); q += lite && !cable ? 2 : 1) { const p = P(between(A, B, q / (cable ? 12 : 7)), s * (h - 0.13), A.y); gd.col = cable ? [204, 196, 180] : CONC; gd.box(p[0], p[1] + 0.25, p[2], cable ? 0.03 : 0.11, 0.62, cable ? 0.03 : 0.11, a, 15); }
    }
    if (cable) { towers(g, e, s0, s1, h); continue; }
    const m = Math.round((s1 - s0) / 14); for (let i = 1; i < m; i++) { along(e, s0 + (s1 - s0) * i / m, O); const bed = terrain(O.x, O.z); if (bed > -0.8) continue; const a = Math.atan2(O.dx, O.dz), c = h > 4 ? 3 : 2; g.col = CONC; g.box(O.x, -1.1 - deep, O.z, h * 1.9, 0.72, 1, a); for (let k = 0; k < c; k++) { const u = ((k + 0.5) / c * 2 - 1) * h * 0.86; g.cyl(O.x - O.dz * u, bed - 0.6, O.z + O.dx * u, 0.48, -1.05 - deep - bed + 0.6, 10); } }
    for (const s of [s0 + 0.5, s1 - 0.5]) { along(e, s, O); g.col = DARK; g.box(O.x, -7, O.z, h * 2, 6.6, 0.9, Math.atan2(O.dx, O.dz), 15); }
  }
}
function towers(g, e, s0, s1, h) {                            // Kamati Baug: two gates with ropes
  const C = [226, 220, 206], top = 10.5, L = s1 - s0; for (const [k, out] of [[0.2, -1], [0.8, 1]]) {
    along(e, s0 + L * k, O); const a = Math.atan2(O.dx, O.dz), c = { x: O.x, z: O.z, dx: O.dx, dz: O.dz }, q = (u, v, y) => [c.x - c.dz * u + c.dx * v, y, c.z + c.dx * u + c.dz * v]; g.col = C;
    for (const s of [-1, 1]) { const b = q(s * (h + 0.45), 0, Math.min(-0.5, terrain(c.x, c.z)) - 0.6); g.box(b[0], b[1], b[2], 0.62, top - b[1], 0.8, a, 31); const r = q(s * (h + 0.45), 0, top); g.col = [196, 60, 44]; g.box(r[0], r[1], r[2], 0.8, 0.3, 1, a); g.col = C; } const b = q(0, 0, top - 1.3); g.box(b[0], b[1], b[2], h * 2 + 0.9, 0.7, 0.6, a); const d = q(0, 0, -1.3); g.box(d[0], d[1], d[2], h * 2 + 1.4, 0.8, 0.8, a);
    g.col = [74, 78, 84]; for (const s of [-1, 1]) for (let i = 1; i <= 6; i++) for (const w of [-1, 1]) { const len = (w === out ? L * 0.19 : L * 0.29) * i / 6; g.rod(q(s * (h + 0.3), 0, top - 0.25 - (6 - i) * 0.42), q(s * (h - 0.05), w * len, 0.25), 0.035, 4); }
  }
}

// ---- dividers of the wide roads: kerb stones in yellow and black, grass and bougainvillea where there is room, a railing where there is not
export function drawMedians(g, gd, t) {
  for (const { m, i } of t.medians ?? []) {
    const F = frames(m.map((v, k) => (k % 3 === 2 ? 0 : v)).slice(Math.max(0, i - 3), i + 9)), k = i ? 1 : 0, A = F[k], B = F[k + 1], wa = m[i + 2] / 2, wb = m[i + 5] / 2, H = 0.24, wide = Math.min(wa, wb) > 0.6, L = B.s - A.s; const at = (f, w) => [[w, 0], [w, H], [w - 0.15, H], [0.15 - w, H], [-w, H], [-w, 0]];
    pull(g, A, B, at(A, wa), at(B, wb), [YEL, LIGHT, wide ? [112, 106, 62] : CONC, LIGHT, YEL]); g.col = YEL; if (!i) g.quad(P(A, -wa, 0), P(A, wa, 0), P(A, wa, H), P(A, -wa, H)); if (i + 6 >= m.length) g.quad(P(B, wb, 0), P(B, -wb, 0), P(B, -wb, H), P(B, wb, H));
    if (gd.blank) continue; const r = rng(Math.round(m[i] * 7 + m[i + 1] * 3)); gd.col = BLK; const w = (q) => wa + (wb - wa) * q; for (let q = 0; q + 0.6 < L; q += 1.3) { const f = between(A, B, q / L), u = between(A, B, Math.min(1, (q + 0.65) / L)), a = w(q / L) + 0.008; gd.quad(P(f, a, 0), P(u, a, 0), P(u, a, H), P(f, a, H)); gd.quad(P(u, -a, 0), P(f, -a, 0), P(f, -a, H), P(u, -a, H)); }
    if (wide) for (let q = 1.5; q < L; q += (2.4 + r() * 1.6) * (lite ? 2.2 : 1)) { const f = between(A, B, q / L), s = 0.34 + r() * 0.28, pink = r() < 0.34, p = P(f, (r() - 0.5) * w(0.5), H - 0.08); for (let j = 0; j < (lite ? 1 : 3); j++) { const v = 52 + r() * 30; gd.col = pink && j ? [205, 52 + r() * 40, 122] : [v * 0.72, v * 1.35, v * 0.5]; gd.lathe(p[0] + (r() - 0.5) * s, p[1] + j * s * 0.3, p[2] + (r() - 0.5) * s, [[s * 0.35, 0], [s * 0.72, s * 0.45], [s * 0.5, s * 0.95], [0.01, s * 1.1]], 6); } }
    else { for (const y of [0.45, 0.85]) both(gd, A, B, (f) => [[0.03, y], [0.03, y + 0.05], [-0.03, y + 0.05], [-0.03, y], [0.03, y]], [214, 214, 206]); gd.col = [214, 214, 206]; for (let q = 0; q < L; q += lite ? 4 : 2) { const f = between(A, B, q / L); gd.box(f.x, H, f.z, 0.06, 0.72, 0.06, 0, 31); } }
  }
}
// The floor beside a street that goes down
export function drawCut(g, e) { const F = frame(e), h = side(e) + 0.25; for (let i = 0; i + 1 < F.length; i++) if (Math.min(F[i].y, F[i + 1].y) < -0.03) both(g, F[i], F[i + 1], (f) => [[h, f.y - 0.03], [-h, f.y - 0.03]], [150, 146, 136]); }
export const lowPart = (e) => { const p = e.p; let a = -1, b = -1; for (let i = 0; i < p.length; i += 3) if (p[i + 2] < -0.02) { if (a < 0) a = i; b = i; } return a < 0 ? null : p.slice(Math.max(0, a - 3), b + 6); };

// ---- what there is only once
const GUJ = { 'Akota Bridge': 'અકોટા બ્રિજ', 'Atal Flyover': 'અટલ બ્રિજ', 'Jetalpur Flyover': 'જેતલપુર બ્રિજ', 'Vishwamitri Bridge': 'વિશ્વામિત્રી બ્રિજ', 'Vishwamitri Road': 'વિશ્વામિત્રી બ્રિજ', 'Vishwamitri Road Flyover': 'વિશ્વામિત્રી ફ્લાયઓવર', 'Lalbagh Flyover': 'લાલબાગ બ્રિજ', 'Pratap Nagar Flyover': 'પ્રતાપનગર બ્રિજ', 'Pandya Flyover': 'પંડ્યા બ્રિજ', 'Pramukh Swami Maharaj Flyover': 'પ્રમુખ સ્વામી મહારાજ બ્રિજ', 'Amit Nagar Flyover': 'અમિતનગર બ્રિજ' };
export function buildBridges(group, mats, strip) {
  const D = map.bridges, dec = (l) => l.map((v) => v / 10); const put = (g, m, cast = true, opt = {}) => { if (!g.i.length) return; const q = new THREE.Mesh(g.build(opt), m); q.castShadow = cast; q.receiveShadow = true; group.add(q); return q; }; const F8 = { facade: true };
  // Underpasses: walls with a parapet, the tunnels below the tracks, and lights that are always on
  const pits = new Geo(), lit = new Geo(); for (const q of D.walls) { const w = dec(q); for (let i = 0; i + 4 < w.length; i += 4) { const lo = Math.min(w[i + 2], w[i + 6]); if (lo > -0.25) continue; const gate = w[i + 3], dx = w[i + 4] - w[i], dz = w[i + 5] - w[i + 1], l = Math.hypot(dx, dz), a = Math.atan2(dx, dz), y = gate ? ROOF - 0.02 : lo - 0.4, x = w[i] + dx / 2, z = w[i + 1] + dz / 2; if (l < 0.02) continue; pits.col = CONC; pits.box(x, y, z, 0.3, 0.82 - y, l + 0.02, a); pits.col = gate ? YEL : LIGHT; pits.box(x, 0.82, z, 0.4, 0.14, l + 0.04, a); } }
  // A concrete floor under everything that is dug out, so there is never a gap next to the road
  const rings = D.walls.map((q) => { const l = []; for (let i = 0; i < q.length; i += 4) l.push(q[i] / 10, q[i + 1] / 10); let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (let i = 0; i < l.length; i += 2) { a = Math.min(a, l[i]); c = Math.max(c, l[i]); b = Math.min(b, l[i + 1]); d = Math.max(d, l[i + 1]); } return { l, a, b, c, d }; });
  const inside = (x, z) => { let odd = false; for (const r of rings) { if (x < r.a || x > r.c || z < r.b || z > r.d) continue; const l = r.l; for (let i = 0, j = l.length - 2; i < l.length; j = i, i += 2) if (l[i + 1] > z !== l[j + 1] > z && x < ((l[j] - l[i]) * (z - l[i + 1])) / (l[j + 1] - l[i + 1]) + l[i]) odd = !odd; } return odd; }, seen = new Set(), C4 = [[0, 0], [0, 2], [2, 2], [2, 0]]; pits.col = [128, 124, 115];
  for (const r of rings) for (let x = Math.floor(r.a / 2) * 2; x < r.c; x += 2) for (let z = Math.floor(r.b / 2) * 2; z < r.d; z += 2) { const k = x * 1e4 + z; if (seen.has(k) || !(inside(x + 1, z + 1) || C4.some(([u, v]) => inside(x + u, z + v)))) continue; seen.add(k); const h = C4.map(([u, v]) => pit(x + u, z + v, -3)), ok = h.filter((v) => v !== null), lo = ok.length ? Math.min(...ok) : 0; pits.quad(...C4.map(([u, v], i) => [x + u, (h[i] ?? lo) - 0.09, z + v])); }
  for (const t of tubes) for (let i = 0; i + 1 < t.F.length; i++) { const A = t.F[i], B = t.F[i + 1], h = t.h; if (!shared(t, i, -1)) both(pits, A, B, () => [[-h, -4.3], [-h, -2.9], [-h, ROOF]], [[92, 120, 128], [214, 210, 198]]); if (!shared(t, i, 1)) both(pits, A, B, () => [[h, ROOF], [h, -2.9], [h, -4.3]], [[214, 210, 198], [92, 120, 128]]); both(pits, A, B, () => [[-h, ROOF], [h, ROOF]], [168, 164, 154]); lit.col = [255, 244, 214]; const m = between(A, B, 0.5); lit.box(m.x, ROOF - 0.1, m.z, 0.22, 0.08, 1.5, Math.atan2(A.dx, A.dz)); }
  put(pits, mats.building, true, F8); if (lit.i.length) group.add(new THREE.Mesh(lit.build({ uv: false }), new THREE.MeshBasicMaterial({ vertexColors: true })));
  // The Mumbai–Ahmedabad bullet train viaduct. The tracks are not there yet, just like in the city
  const line = dec(D.train), T = []; let was = 9, from = 0; for (let i = 0; i < line.length; i += 2) { const a = Math.atan2((line[i + 2] ?? 0) - line[i], (line[i + 3] ?? 0) - line[i + 1]), end = !i || i + 2 >= line.length; if (!end && Math.abs(a - was) < (lite ? 0.03 : 0.012) && d2(line[i], line[i + 1], line[from], line[from + 1]) < 45) continue; was = a; from = i; T.push(line[i], line[i + 1], 16.5); }   // long pieces where it runs straight
  const V = frames(T), C = [204, 200, 190], C2 = [178, 174, 165];
  for (let c = 0; c < V.length - 1; c += 12) { const g = new Geo(); for (let i = c; i < Math.min(c + 12, V.length - 1); i++) both(g, V[i], V[i + 1], (f) => [[6, f.y - 0.35], [6, f.y + 1.25], [5.72, f.y + 1.25], [5.72, f.y], [3.5, f.y], [3.5, f.y + 0.28], [1, f.y + 0.28], [1, f.y], [-1, f.y], [-1, f.y + 0.28], [-3.5, f.y + 0.28], [-3.5, f.y], [-5.72, f.y], [-5.72, f.y + 1.25], [-6, f.y + 1.25], [-6, f.y - 0.35], [-3.3, f.y - 0.75], [-2.4, f.y - 3.1], [2.4, f.y - 3.1], [3.3, f.y - 0.75], [6, f.y - 0.35]], [C, C, C2, C2, C, C, C, C2, C, C, C, C2, C2, C, C, C2, C, C2, C, C2]); put(g, mats.building, true, F8); }
  for (let c = 0; c < D.trainPiers.length; c += 24) { const g = new Geo(); for (const [x0, z0, a] of D.trainPiers.slice(c, c + 24)) { const x = x0 / 10, z = z0 / 10, b = Math.min(0, terrain(x, z)) - 0.5; g.col = C; g.cyl(x, b, z, 1.3, 11.2 - b, 18); prism(g, x, 11.2, z, 2.6, 5.4, 1.5, 2.5, a); g.col = C2; g.box(x, 12.7, z, 5.4, 0.72, 2.5, a); } put(g, mats.building, true, F8); }
  // Flyovers go on outside the map
  const far = new Geo(), top = new Geo(); for (const [l, w0] of D.tails) { const p = dec(l), F = frames(p), h = w0 / 20; strip(top, p, h, 0); for (let i = 0; i + 1 < F.length; i++) both(far, F[i], F[i + 1], (f) => [[h + 0.4, f.y < LOW ? -0.2 : f.y - 1.4], [h + 0.4, f.y + BAR], [h, f.y + BAR], [h, f.y]], CONC), both(far, F[i], F[i + 1], (f) => [[-h, f.y], [-h, f.y + BAR], [-h - 0.4, f.y + BAR], [-h - 0.4, f.y < LOW ? -0.2 : f.y - 1.4], [h + 0.4, f.y < LOW ? -0.2 : f.y - 1.4]], CONC); } put(far, mats.building, true, F8); put(top, mats.deck, false);
  solar(put, dec(D.solar), mats, F8); signs(group, mats, D, dec);
}
function solar(put, l, mats, F8) {                            // India's first solar bridge: rows of panels on a steel frame, turned to the south
  if (!l.length) return; const F = frames(l), e = map.edges.find((q) => q.name === 'Akota Bridge' && q.fly && q.one), W = (e?.w ?? 7.5) + HALF + 0.55, g = new Geo(), s = new Geo(), ROWS = 5, south = F[0].rz > 0 ? 1 : -1, hi = 6.3, k = 2 * W / ROWS;
  F.forEach((f, i) => { g.col = [150, 158, 162]; const a = Math.atan2(f.dx, f.dz); if (i % 2 === 0) { for (const u of [-W, 0, W]) { const p = P(f, u, f.y); g.box(p[0], p[1] - (u ? 0.4 : 0), p[2], 0.3, hi + (u ? 0.4 : 0), 0.3, a, 15); } const A = P(f, -W, f.y + hi), B = P(f, W, f.y + hi), A2 = P(f, -W, f.y + hi - 0.8), B2 = P(f, W, f.y + hi - 0.8); g.rod(A, B, 0.1, 5); g.rod(A2, B2, 0.08, 5); for (let j = 0; j < 10; j++) g.rod(P(f, -W + j * W / 5, f.y + hi - (j % 2 ? 0 : 0.8)), P(f, -W + (j + 1) * W / 5, f.y + hi - (j % 2 ? 0.8 : 0)), 0.045, 4); }
    const n = F[i + 1]; if (!n) return; for (let r = 0; r <= ROWS; r += 1) both(g, f, n, beam(-W + r * k, hi, 0.06, 0.14), [150, 158, 162]);
    for (let r = 0; r < ROWS; r++) { const a0 = -W + r * k + 0.25, a1 = a0 + k - 0.45, y0 = south > 0 ? 0.85 : 0.2, y1 = south > 0 ? 0.2 : 0.85; const q = (f2, u, y, t) => { const c = between(f, n, t); return [c.x + c.rx * u, c.y + hi + y, c.z + c.rz * u]; }; s.quad(q(f, a1, y1, 0.015), q(f, a1, y1, 0.985), q(f, a0, y0, 0.985), q(f, a0, y0, 0.015), [0, 0, 6, 0, 6, 2, 0, 2]); g.col = [196, 198, 196]; g.quad(q(f, a0, y0 - 0.03, 0.015), q(f, a0, y0 - 0.03, 0.985), q(f, a1, y1 - 0.03, 0.985), q(f, a1, y1 - 0.03, 0.015)); } });
  const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d'); c.fillStyle = '#8f9aa6'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#16264a'; c.fillRect(2, 2, 124, 124); for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { c.fillStyle = (i + j) % 2 ? '#1d3160' : '#1a2c57'; c.fillRect(6 + i * 19.6, 6 + j * 19.6, 18, 18); } const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  put(g, mats.building, true, F8); put(s, new THREE.MeshStandardMaterial({ map: t, roughness: 0.22, metalness: 0.35, side: THREE.DoubleSide }));
}
function signs(group, mats, D, dec) {                         // green boards where a flyover begins, blue ones at the river, and the name of the garnala
  const rows = [], all = [], steel = new Geo(); const row = (a, b, bg) => { const k = a + bg; let i = rows.findIndex((r) => r.k === k); if (i < 0) { i = rows.length; rows.push({ k, a, b, bg }); } return i; };
  for (const [n, x, z, dx, dz, w] of D.signs) { const o = { x: x / 10 - dx * 3, z: z / 10 - dz * 3, dx, dz, w: w / 10 }; const half = o.w / 2 + 0.9; steel.col = [132, 138, 142]; for (const s of [-1, 1]) { const px = o.x - dz * half * s, pz = o.z + dx * half * s; steel.cyl(px, 0, pz, 0.15, 7.4, 9, 0.12); map.posts.add(px, pz, px, pz, { x: px, z: pz, r: 0.18, y1: 7 }); } for (const y of [5.75, 7.15]) steel.rod([o.x - dz * half, y, o.z + dx * half], [o.x + dz * half, y, o.z - dx * half], 0.07, 6); all.push({ ...o, y: 5.6, W: Math.min(o.w + 0.9, 8), H: 1.7, r: row(n === 'Vishwamitri Road' ? 'Vishwamitri Bridge' : n, GUJ[n] ?? '', '#0b6b3a') }); }
  for (const e of map.edges) { if (!e.over || e.c > 3 || !e.wet?.length) continue; const [s0, s1] = e.wet[0]; if (s1 - s0 < 22) continue; for (const [s, k] of e.one ? [[s0 - 5, 1]] : [[s0 - 5, 1], [s1 + 5, -1]]) { if (s < 1 || s > e.len - 1) continue; along(e, s, O); const u = e.w / 2 + 1.7, x = O.x + O.dz * u * k, z = O.z - O.dx * u * k; steel.col = [132, 138, 142]; steel.cyl(x, 0, z, 0.06, 3.2, 7); map.posts.add(x, z, x, z, { x, z, r: 0.1, y1: 3 }); all.push({ x, z, dx: O.dx * k, dz: O.dz * k, y: 2.2, W: 3.1, H: 0.95, r: row('Vishwamitri River', 'મગરથી સાવધાન · Beware of crocodiles', '#0d3b86') }); } }
  for (const t of tubes) for (const [f, k] of [[t.F[0], 1], [t.F[t.F.length - 1], -1]]) all.push({ x: f.x - f.dx * 0.24 * k, z: f.z - f.dz * 0.24 * k, dx: f.dx * k, dz: f.dz * k, y: -0.62, W: 4.2, H: 1.3, r: row('Garnala · Max height 3.2 m', 'ગરનાળું · વરસાદમાં તરીને જવું', '#f0b81c') });
  const RH = 168, cv = document.createElement('canvas'); cv.width = 1024; cv.height = RH * rows.length; const c = cv.getContext('2d'); c.textAlign = 'center'; c.textBaseline = 'middle'; rows.forEach((r, i) => { const ink = r.bg === '#f0b81c' ? '#1c1408' : '#fff'; c.fillStyle = r.bg; c.fillRect(0, i * RH, 1024, RH); c.strokeStyle = ink; c.lineWidth = 6; c.strokeRect(9, i * RH + 9, 1006, RH - 18); c.fillStyle = ink; c.font = '700 70px "Barlow Condensed"'; c.fillText(r.a, 512, i * RH + 56, 940); c.font = '700 50px "Baloo Bhai 2", "Nirmala UI", sans-serif'; c.fillText(r.b, 512, i * RH + 122, 940); });
  const g = new Geo(), back = new Geo(); back.col = [112, 116, 118]; for (const b of all) { const rx = -b.dz, rz = b.dx, q = (u, y, o) => [b.x + rx * u * b.W / 2 - b.dx * o, b.y + y * b.H, b.z + rz * u * b.W / 2 - b.dz * o], v0 = 1 - (b.r + 1) / rows.length, v1 = 1 - b.r / rows.length; g.quad(q(-1, 0, 0.1), q(1, 0, 0.1), q(1, 1, 0.1), q(-1, 1, 0.1), [0, v0, 1, v0, 1, v1, 0, v1]); steel.quad(q(1, 0, 0.06), q(-1, 0, 0.06), q(-1, 1, 0.06), q(1, 1, 0.06)); }
  const t = new THREE.CanvasTexture(fit(cv, 1024)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(g.build(), new THREE.MeshStandardMaterial({ map: t, roughness: 0.4 })); const s = new THREE.Mesh(steel.build({ uv: false }), mats.metal); m.castShadow = s.castShadow = true; group.add(m, s);
}
