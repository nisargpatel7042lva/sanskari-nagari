// Small helpers shared by every part of the game.
import * as THREE from 'three';
export { THREE };
export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, t) => a + (b - a) * t;
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const wrap = (a) => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a; };
export const rand = (a = 1, b) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a));
export const pick = (l) => l[(Math.random() * l.length) | 0];
export const d2 = (ax, az, bx, bz) => Math.hypot(ax - bx, az - bz);
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const money = (n) => '₹' + Math.round(n).toLocaleString('en-IN');
export const clock = (s) => { s = Math.max(0, s); return `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`; };
export const clock2 = (s) => `${clock(s)}.${Math.floor((s % 1) * 10)}`;

// A tiny event bus: game parts talk to each other without importing each other.
const heard = {};
export const on = (name, f) => { (heard[name] ??= []).push(f); };
export const emit = (name, ...a) => { for (const f of heard[name] ?? []) f(...a); };

// What everything shares.
export const G = { time: 0, dt: 0, hour: 17.4, night: 0, quality: 'high', state: 'loading' };

// Things in a square grid, to find neighbours fast.
export class Hash {
  constructor(size) { this.size = size; this.cells = new Map(); }
  key(i, j) { return (i + 5000) * 10007 + (j + 5000); }
  add(x0, z0, x1, z1, v) {
    const s = this.size;
    for (let i = Math.floor(x0 / s); i <= Math.floor(x1 / s); i++) for (let j = Math.floor(z0 / s); j <= Math.floor(z1 / s); j++) { const k = this.key(i, j); const c = this.cells.get(k); if (c) c.push(v); else this.cells.set(k, [v]); }
  }
  at(x, z) { return this.cells.get(this.key(Math.floor(x / this.size), Math.floor(z / this.size))) ?? NONE; }
  near(x, z, r, f) {
    const s = this.size; const seen = this.seen ??= new Set(); seen.clear();
    for (let i = Math.floor((x - r) / s); i <= Math.floor((x + r) / s); i++) for (let j = Math.floor((z - r) / s); j <= Math.floor((z + r) / s); j++) {
      const c = this.cells.get(this.key(i, j)); if (!c) continue;
      for (const v of c) { if (seen.has(v)) continue; seen.add(v); if (f(v) === false) return; }
    }
  }
}
const NONE = [];
