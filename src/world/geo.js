// Collects many small shapes into one mesh. Used for the city, the landmarks and the vehicles.
import { THREE } from '../core.js';

export class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.f = []; this.i = []; this.col = [200, 200, 200]; this.fac = [0, 0, 0, 0]; this.m = null; }
  get count() { return this.p.length / 3; }
  color(hex) { if (typeof hex === 'number') this.col = [hex >> 16 & 255, hex >> 8 & 255, hex & 255]; else this.col = hex; return this; }
  v(x, y, z, nx, ny, nz, u = 0, v = 0) {
    if (this.m) { const e = this.m.elements; const a = e[0] * x + e[4] * y + e[8] * z + e[12], b = e[1] * x + e[5] * y + e[9] * z + e[13], c = e[2] * x + e[6] * y + e[10] * z + e[14]; const p = e[0] * nx + e[4] * ny + e[8] * nz, q = e[1] * nx + e[5] * ny + e[9] * nz, r = e[2] * nx + e[6] * ny + e[10] * nz, l = Math.hypot(p, q, r) || 1; x = a; y = b; z = c; nx = p / l; ny = q / l; nz = r / l; }
    this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.c.push(this.col[0], this.col[1], this.col[2]); this.f.push(...this.fac); return this.p.length / 3 - 1;
  }
  // Corners counter-clockwise seen from the front
  quad(a, b, c, d, uv = [0, 0, 1, 0, 1, 1, 0, 1]) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; if (!nx && !ny && !nz) { const p = c[0] - a[0], q = c[1] - a[1], r = c[2] - a[2], t = d[0] - b[0], m = d[1] - b[1], w = d[2] - b[2]; nx = q * w - r * m; ny = r * t - p * w; nz = p * m - q * t; } const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    const k = this.v(...a, nx, ny, nz, uv[0], uv[1]); this.v(...b, nx, ny, nz, uv[2], uv[3]); this.v(...c, nx, ny, nz, uv[4], uv[5]); this.v(...d, nx, ny, nz, uv[6], uv[7]); this.i.push(k, k + 1, k + 2, k, k + 2, k + 3); return this;
  }
  // A box around (x, y, z) = middle of the bottom; turned by a
  box(x, y, z, w, h, d, a = 0, faces = 63) {
    const s = Math.sin(a), c = Math.cos(a); const P = (i, j, k) => [x + (i * w / 2) * c + (k * d / 2) * s, y + j * h, z - (i * w / 2) * s + (k * d / 2) * c];
    const A = P(-1, 0, 1), B = P(1, 0, 1), C = P(1, 1, 1), D = P(-1, 1, 1), E = P(-1, 0, -1), F = P(1, 0, -1), H = P(1, 1, -1), I = P(-1, 1, -1);
    if (faces & 1) this.quad(A, B, C, D); if (faces & 2) this.quad(F, E, I, H); if (faces & 4) this.quad(B, F, H, C); if (faces & 8) this.quad(E, A, D, I); if (faces & 16) this.quad(D, C, H, I); if (faces & 32) this.quad(E, F, B, A); return this;
  }
  // Turned shape: profile = [[radius, height], ...] from the bottom up
  lathe(x, y, z, prof, n = 12, rib = 0) {
    for (let j = 0; j + 1 < prof.length; j++) {
      const [r0, h0] = prof[j], [r1, h1] = prof[j + 1]; const l = Math.hypot(h1 - h0, r0 - r1) || 1, ny = (r0 - r1) / l, nr = (h1 - h0) / l; const k = this.count;
      for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, s = Math.sin(a), c = Math.cos(a), q = 1 + (rib ? rib * Math.abs(Math.sin(a * n / 4)) : 0); this.v(x + s * r0 * q, y + h0, z + c * r0 * q, s * nr, ny, c * nr, i, j); this.v(x + s * r1 * q, y + h1, z + c * r1 * q, s * nr, ny, c * nr, i, j + 1); }
      for (let i = 0; i < n; i++) { const a = k + i * 2; this.i.push(a, a + 2, a + 3, a, a + 3, a + 1); }
    } return this;
  }
  cyl(x, y, z, r, h, n = 10, r1 = r) { this.lathe(x, y, z, [[r, 0], [r1, h]], n); if (r1 > 0.001) this.lathe(x, y + h, z, [[r1, 0], [0.0001, 0]], n); return this; }
  // A rod between two points
  rod(a, b, r = 0.03, n = 6, r1 = r) {
    const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]); const L = d.length() || 1e-6; d.divideScalar(L); const q = new THREE.Quaternion().setFromUnitVectors(UP, d); const m = new THREE.Matrix4().compose(new THREE.Vector3(...a), q, ONE); const old = this.m; this.m = old ? old.clone().multiply(m) : m; this.lathe(0, 0, 0, [[0.0001, 0], [r, 0], [r1, L], [0.0001, L]], n); this.m = old; return this;
  }
  tri(a, b, c) { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const k = this.v(...a, nx, ny, nz); this.v(...b, nx, ny, nz); this.v(...c, nx, ny, nz); this.i.push(k, k + 1, k + 2); return this; }
  // Adds a ready three.js geometry in the current colour
  add(geometry, matrix) { const g = geometry; const old = this.m; if (matrix) this.m = old ? old.clone().multiply(matrix) : matrix; const P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv; const k = this.count; for (let i = 0; i < P.count; i++) this.v(P.getX(i), P.getY(i), P.getZ(i), N.getX(i), N.getY(i), N.getZ(i), U?.getX(i) ?? 0, U?.getY(i) ?? 0); if (g.index) for (let i = 0; i < g.index.count; i++) this.i.push(k + g.index.getX(i)); else for (let i = 0; i < P.count; i++) this.i.push(k + i); this.m = old; return this; }
  build({ facade = false, uv = true } = {}) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.p), 3));
    const n = new Int8Array(this.n.length); for (let i = 0; i < n.length; i++) n[i] = Math.round(this.n[i] * 127); g.setAttribute('normal', new THREE.BufferAttribute(n, 3, true));
    if (uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.u), 2)); g.setAttribute('color', new THREE.BufferAttribute(srgb(this.c), 3, true));
    if (facade) g.setAttribute('fac', new THREE.BufferAttribute(new Uint8Array(this.f), 4)); g.setIndex(this.count > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.i), 1) : new THREE.BufferAttribute(new Uint16Array(this.i), 1)); g.computeBoundingSphere(); return g;
  }
}
// Looks like a Geo, but forgets everything: for going through the streets without drawing them
export class Blank { constructor() { this.blank = true; this.col = [200, 200, 200]; this.fac = [0, 0, 0, 0]; this.count = 0; this.i = { push() {}, length: 0 }; } }
for (const k of ['color', 'quad', 'box', 'cyl', 'lathe', 'rod', 'tri', 'add']) Blank.prototype[k] = function () { return this; }; Blank.prototype.v = () => 0;
const UP = new THREE.Vector3(0, 1, 0), ONE = new THREE.Vector3(1, 1, 1);
const LIN = new Uint8Array(256).map((_, i) => { const x = i / 255; return Math.round((x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4) * 255); });
function srgb(c) { const o = new Uint8Array(c.length); for (let i = 0; i < c.length; i++) o[i] = LIN[Math.max(0, Math.min(255, c[i] | 0))]; return o; }
