// How vehicles drive, jump, crash and break.
import { THREE, G, clamp, damp, emit, lerp, pick, wrap } from '../core.js';
import { groundAt, map, onSeg, pushOut, terrain, under } from '../world/map.js';
import { knockLamp } from '../world/city.js';
import { TYPES, bodyMat, bodyOf, putWheels } from './models.js';
import { sitter } from './people.js';

export const vehicles = []; let scene; export const setScene = (s) => { scene = s; }; let ids = 1;
const e1 = new THREE.Euler(0, 0, 0, 'YXZ');

export class Vehicle {
  constructor(type, x, z, yaw = 0, { col, y } = {}) {
    this.id = ids++; this.type = type; const t = this.t = TYPES[type]; this.x = x; this.z = z; this.y = y ?? groundAt(x, z, 50); this.yaw = yaw; this.vx = this.vz = this.vy = 0; this.spinRate = 0; this.steer = 0; this.wheelTurn = 0; this.spin = 0; this.hp = t.hp; this.pitch = this.roll = 0; this.leanV = 0; this.air = 0; this.riders = []; this.mode = 'free'; this.speed = 0; this.slip = 0; this.driver = null; this.loose = 0; this.age = 0; this.rGround = this.y;
    this.root = new THREE.Group(); this.body = new THREE.Group(); this.mesh = new THREE.Mesh(bodyOf(type, col ?? pick(t.cols)), bodyMat); this.mesh.castShadow = this.mesh.receiveShadow = true; this.body.add(this.mesh); this.root.add(this.body); scene.add(this.root); this.n = Math.max(1, Math.round(t.len / t.wid)); this.R = t.wid / 2; vehicles.push(this); this.place();
  }
  sit(kind, seat = 0) { const s = this.t.seats[seat]; const p = sitter(kind, s[3]); p.userData.kind = kind; p.position.set(s[0], s[1], s[2]); p.userData.seat = seat; this.body.add(p); this.riders.push(p); return p; }
  empty() { for (const r of this.riders) r.removeFromParent(); this.riders = []; }
  remove() { this.gone = true; this.root.removeFromParent(); const i = vehicles.indexOf(this); if (i >= 0) vehicles.splice(i, 1); }
  get fx() { return Math.sin(this.yaw); } get fz() { return Math.cos(this.yaw); }
  forward() { return this.vx * this.fx + this.vz * this.fz; }

  // Real driving: the player, the police and rivals use this; so does anything that was hit.
  drive(dt, { gas = 0, brake = 0, turn = 0, hand = 0, boost = 1 } = {}) {
    const t = this.t; const steps = Math.ceil(dt / 0.017); const h = dt / steps; for (let i = 0; i < steps; i++) this.step(h, gas, brake, turn, hand, boost); this.speed = this.forward();
  }
  step(dt, gas, brake, turn, hand, boost) {
    const t = this.t; let f = this.forward(), s = this.vx * this.fz - this.vz * this.fx; const dead = this.hp <= 0; if (dead) gas = 0; const wetness = Math.max(0, (G.waterY ?? -9) - this.y); const top = t.top * boost * (wetness > 0.1 ? clamp(1 - wetness * 0.85, 0.12) : 1) * (this.heavy ?? 1);
    if (!this.air) {
      const rough = under.deck || this.onRoad ? 1 : 0.86; if (gas > 0) f += gas * t.power * boost * rough * Math.max(0, 1 - Math.max(0, f) / top) * (f < 0 ? 2.4 : 1) * dt * 1.35; if (gas < 0) f += (f > 0.5 ? 17 : t.power * 0.8 * Math.max(0, 1 + f / (top * 0.3))) * gas * dt; if (brake) f -= Math.sign(f) * Math.min(Math.abs(f), 17 * brake * dt); if (hand) f -= Math.sign(f) * Math.min(Math.abs(f), 6.5 * dt); f -= f * (0.12 + (gas ? 0 : 0.38) + (dead ? 1 : 0) + (wetness > 0.2 ? wetness * 1.2 : 0)) * dt;
      const lim = t.steer / (1 + Math.abs(f) * (t.two ? 0.055 : 0.062)); this.steer = damp(this.steer, turn * lim, Math.abs(turn) > 0.01 ? 7 : 11, dt); let yaw = (f / t.wb) * Math.tan(this.steer); const cap = (t.grip * 10.5) / Math.max(4, Math.abs(f)) + (hand ? 0.9 : 0); yaw = clamp(yaw, -cap, cap); if (hand && Math.abs(f) > 5) yaw += this.steer * 2.3; this.spinRate = damp(this.spinRate, yaw, this.loose > 0 && !this.driver ? 1.5 : hand ? 5 : 11, dt);
      const hold = (hand ? 1.5 : Math.abs(s) > 6 ? 3.4 : 8.5) * t.grip * (this.loose > 0 && !this.driver ? 0.3 : 1) * (G.wet ? 0.72 : 1); const s0 = s; s *= Math.exp(-hold * dt); this.slip = Math.abs(s0); f += Math.abs(s0 - s) * 0.22 * Math.sign(f);
      if (this.loose > 0 && !this.driver) f *= Math.exp(-1.1 * dt);
    } else this.spinRate *= Math.exp(-0.4 * dt);
    this.yaw = wrap(this.yaw + this.spinRate * dt); this.vx = f * this.fx + s * this.fz; this.vz = f * this.fz - s * this.fx; const ox = this.x, oz = this.z, oy = this.y, deck = this.deck;
    this.x += this.vx * dt; this.z += this.vz * dt; const [x0, z0, x1, z1] = map.world; if (this.x < x0 + 12 || this.x > x1 - 12 || this.z < z0 + 12 || this.z > z1 - 12) { this.x = clamp(this.x, x0 + 12, x1 - 12); this.z = clamp(this.z, z0 + 12, z1 - 12); this.vx *= 0.3; this.vz *= 0.3; if (this.driver === 'player') emit('edge'); }
    let g = groundAt(this.x, this.z, this.y + 0.2); this.onRamp = under.ramp;
    // Railings of flyovers, and the side walls of their ramps
    if (!this.air && ((deck && this.y > 0.9 && g < this.y - 1.3) || (under.wall && under.wall < this.y + 4.4 && under.wall > this.y + 0.75 && !under.deck))) { const wall = this.rail(deck, ox, oz); const out = this.vx * wall.x + this.vz * wall.z; if (!(deck && out > 18)) { this.x = ox - wall.x * 0.02; this.z = oz - wall.z * 0.02; if (out > 0) { this.vx -= wall.x * out * 1.35; this.vz -= wall.z * out * 1.35; this.hurt(out * 0.9, 'rail'); this.yaw += wrap(Math.atan2(this.vx, this.vz) - this.yaw) * (this.forward() > 0 ? 0.25 : 0); } g = groundAt(this.x, this.z, this.y + 0.2); } }
    this.deck = under.deck ?? null;
    // Up and down
    const floats = G.waterY > -4 && this.t.float; if (this.y <= g + 0.03 || (!this.air && g > this.y - 0.32 && this.vy <= 0.5)) { const climb = (g - oy) / dt; if (this.air) { const v = -this.vy; if (v > 4) { this.leanV -= v * 0.05; emit('land', this, v); if (v > 11) this.hurt((v - 11) * 3, 'fall'); } if (this.airTime > 0.6) emit('jumped', this, this.airTime, Math.hypot(this.x - this.jx, this.z - this.jz)); } this.y = g; this.vy = clamp(climb, -30, 16); this.air = 0; this.airTime = 0; } else { if (!this.air) { this.jx = ox; this.jz = oz; } this.air = 1; this.airTime = (this.airTime ?? 0) + dt; this.vy -= 15.5 * dt; this.y += this.vy * dt; if (this.y < g) this.y = g; }
    if (this.y < -3.6 && terrain(this.x, this.z) < -3 && !this.sunk) { this.sunk = true; emit('splash', this); }
    this.hitWalls(dt);
    this.spin += f * dt; if (this.loose > 0) this.loose -= dt;
  }
  rail(deck, x, z) { let best = null, bd = 1e9; for (const s of map.decks.at(x, z)) { const q = onSeg(s, x, z); if (q.d < bd && Math.abs(q.y - this.y) < 6) { bd = q.d; best = [s, q]; } } if (!best) return { x: 0, z: 0 }; const [s, q] = best; const dx = s.bx - s.ax, dz = s.bz - s.az, l = Math.hypot(dx, dz) || 1; const side = Math.sign((x - q.px) * -dz + (z - q.pz) * dx) || 1; const k = deck ? 1 : -1; return { x: (-dz / l) * side * k, z: (dx / l) * side * k }; }
  hitWalls() {
    const R = this.R * 0.96, span = this.t.len / 2 - R; for (let i = 0; i < this.n; i++) { const o = this.n === 1 ? 0 : lerp(-span, span, i / (this.n - 1)); const cx = this.x + this.fx * o, cz = this.z + this.fz * o; const c = pushOut(cx, cz, R, this.y + 0.25, this.t.h - 0.3); if (!c) continue;
      const v = this.vx * c.nx + this.vz * c.nz;
      if (c.post) { const l = c.post; if (l.kind === 'lamp' && v < -7) { knockLamp(l); emit('knock', l, this); this.vx *= 0.82; this.vz *= 0.82; this.hurt(6, 'post'); continue; } if (l.kind === 'prop' && (!l.stall || Math.hypot(this.vx, this.vz) >= 3)) { const k = l.stall ? 0.85 : 0.96; emit('knock', l, this); this.vx *= k; this.vz *= k; if (l.stall) this.hurt(6, 'stall'); continue; } }
      this.x += c.x - cx; this.z += c.z - cz; if (v < 0) { const b = 1.22; this.vx -= c.nx * v * b; this.vz -= c.nz * v * b; const tq = (this.fz * c.nx - this.fx * c.nz) * o; this.spinRate += clamp(tq * v * -0.09, -2, 2); this.hurt(-v, 'wall'); }
    }
  }
  hurt(v, why) { if (v < 3.2) return; const amount = (v - 2) * (v > 9 ? 1.6 : 0.8); emit('crash', this, v, why); if (this.proof) return; const was = this.hp; this.hp -= amount * (this.driver === 'player' ? 0.55 : 0.8); if (this.hp <= 0 && was > 0) { this.fuse = 4.5; emit('dying', this); } }

  place(dt = 0.016) {
    const t = this.t; if (dt) { const a = t.wb / 2; const near = this.near !== false; if (near && !this.air) { const f = groundAt(this.x + this.fx * a, this.z + this.fz * a, this.y + 0.4), b = groundAt(this.x - this.fx * a, this.z - this.fz * a, this.y + 0.4); const p = Math.abs(f - b) < 2.4 ? -Math.atan2(f - b, t.wb) : 0; let r = 0; if (!t.two) { const w = t.wid / 2; const l = groundAt(this.x + this.fz * w, this.z - this.fx * w, this.y + 0.4), q = groundAt(this.x - this.fz * w, this.z + this.fx * w, this.y + 0.4); if (Math.abs(l - q) < 1.2) r = Math.atan2(l - q, t.wid); } this.slope = damp(this.slope ?? p, p, 14, dt); this.bank = damp(this.bank ?? r, r, 12, dt); } else if (this.air) this.slope = damp(this.slope ?? 0, clamp(-this.vy * 0.018, -0.35, 0.5), 2, dt);
      const f = this.forward(); const acc = clamp((f - (this.pf ?? f)) / dt, -20, 20); this.pf = f; this.pitch = damp(this.pitch, t.two ? 0 : clamp(-acc * 0.0045 * (t.tippy ?? 1), -0.06, 0.07), 7, dt); const lat = this.spinRate * f; this.roll = damp(this.roll, t.two ? clamp(-Math.atan(lat / 9.8) * 0.95, -0.8, 0.8) : clamp(lat * 0.0085 * (t.tippy ?? 1), -0.2, 0.2), t.two ? 7 : 6, dt); this.leanV += (-this.body.position.y * 190 - this.leanV * 13) * dt; this.body.position.y = clamp(this.body.position.y + this.leanV * dt, -0.16, 0.12); this.wheelTurn = damp(this.wheelTurn, this.steer * 1.1, 14, dt); }
    this.root.position.set(this.x, this.y, this.z); this.root.quaternion.setFromEuler(e1.set(this.slope ?? 0, this.yaw, (this.bank ?? 0) + (t.two ? this.roll : 0))); this.body.rotation.set(this.pitch, 0, t.two ? 0 : this.roll); this.root.updateMatrixWorld(); if (this.near !== false) putWheels(this);
  }
}

// Vehicles against vehicles: circles along the length, with weight
export function collideVehicles() {
  for (let i = 0; i < vehicles.length; i++) { const a = vehicles[i]; for (let j = i + 1; j < vehicles.length; j++) { const b = vehicles[j]; const dx = b.x - a.x, dz = b.z - a.z, m = (a.t.len + b.t.len) / 2 + 0.3; if (dx * dx + dz * dz > m * m || Math.abs(a.y - b.y) > 1.7) continue; if (a.still && b.still) continue; pair(a, b); } }
}
function pair(a, b) {
  let best = 0, nx = 0, nz = 0, oa = 0, ob = 0; const sa = a.t.len / 2 - a.R, sb = b.t.len / 2 - b.R;
  for (let i = 0; i < a.n; i++) { const p = a.n === 1 ? 0 : lerp(-sa, sa, i / (a.n - 1)); const ax = a.x + a.fx * p, az = a.z + a.fz * p; for (let j = 0; j < b.n; j++) { const q = b.n === 1 ? 0 : lerp(-sb, sb, j / (b.n - 1)); const dx = b.x + b.fx * q - ax, dz = b.z + b.fz * q - az, d = Math.hypot(dx, dz) || 1e-5, o = a.R + b.R - d; if (o > best) { best = o; nx = dx / d; nz = dz / d; oa = p; ob = q; } } }
  if (!best) return; const ia = 1 / a.t.mass, ib = 1 / b.t.mass, k = 1 / (ia + ib); a.x -= nx * best * ia * k; a.z -= nz * best * ia * k; b.x += nx * best * ib * k; b.z += nz * best * ib * k;
  const v = (b.vx - a.vx) * nx + (b.vz - a.vz) * nz; if (v >= 0) return; const J = -v * 1.35 * k; a.vx -= nx * J * ia; a.vz -= nz * J * ia; b.vx += nx * J * ib; b.vz += nz * J * ib; a.spinRate += clamp((a.fz * -nx - a.fx * -nz) * oa * J * ia * 0.22, -2.6, 2.6); b.spinRate += clamp((b.fz * nx - b.fx * nz) * ob * J * ib * 0.22, -2.6, 2.6);
  if (-v > 2) { for (const [q, o] of [[a, b], [b, a]]) { if (q.mode === 'traffic' || q.mode === 'parked') { q.loose = 2.4 + Math.random(); q.mode = q.mode === 'parked' ? 'free' : 'shoved'; } q.still = false; q.hurt(-v * (q === a ? ia : ib) * k * 1.5, 'vehicle'); } emit('ram', a, b, -v); }
}
