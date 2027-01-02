// People on the footpaths, cows on the road, dogs that hate scooters.
import { THREE, G, TAU, clamp, d2, damp, emit, on, pick, rand, wrap } from '../core.js';
import { along, groundAt, map, nearestRoad, pushOut, terrain } from '../world/map.js';
import { Beast, Human, crowd } from '../actors/people.js';
import { vehicles } from '../actors/vehicles.js';
import { hurt, knockDown, player, thrown } from './player.js';
import { blockers, edgesNear, nextArc, seen, traffic } from './traffic.js';
import { fx } from './fx.js';
import { LINES } from './lines.js';

export const life = { max: 24, cows: 7, dogs: 7, on: true }; export const peds = [], beasts = []; let scene; const o = {};
export const startLife = (s) => { scene = s; };

export class Ped {
  constructor(kind, x, z, yaw = 0) { this.h = new Human(kind); this.kind = kind; scene.add(this.h.root); Object.assign(this, { x, z, y: groundAt(x, z, 0.5), yaw, vx: 0, vz: 0, vy: 0, mode: 'walk', t: 0, sp: 0, pace: rand(1.05, 1.5), side: Math.random() < 0.5 ? 1 : -1, down: 0 }); peds.push(this); }
  remove() { this.gone = true; this.h.dispose(); const i = peds.indexOf(this); if (i >= 0) peds.splice(i, 1); }
  road(e, dir, s) { this.e = e; this.dir = dir; this.s = s; this.next = nextArc(e, dir, true); return this; }
  speak(mood) { const l = LINES[`${mood}_${this.h.sex}`]; this.line = (Math.random() * l.length) | 0; this.say(l[this.line], 2.8); emit('speak', this, mood); }
  say(t, time = 2.4) { emit('bubble', this, t, time); }
  tumble(vx, vz, up = 3) { if (this.down > 0 || this.solid) return; this.vx = vx; this.vz = vz; this.vy = up; this.air = true; this.down = rand(2.6, 4); this.mode = 'down'; this.hits = (this.hits ?? 0) + 1; emit('oof', this); }
  flee(x, z, t = 7) { if (this.mode === 'down' || this.stay) return; if (this.mode !== 'flee' && Math.random() < 0.4) this.speak('scared'); this.mode = 'flee'; this.t = t; const a = Math.atan2(this.x - x, this.z - z) + rand(-0.5, 0.5); this.aim = a; }
  update(dt) {
    const h = this.h, d = d2(this.x, this.z, player.x, player.z); const near = d < 75; h.far(d); this.t -= dt; if (this.mode === 'down') { this.down -= dt; if (this.air) { this.vy -= 17 * dt; this.y += this.vy * dt; const g = groundAt(this.x, this.z, this.y + 0.4); if (this.y <= g) { this.y = g; this.air = false; } } else { const k = Math.exp(-5 * dt); this.vx *= k; this.vz *= k; } this.x += this.vx * dt; this.z += this.vz * dt; const c = pushOut(this.x, this.z, 0.35, this.y); if (c) { this.x = c.x; this.z = c.z; } const lie = clamp(this.down / 0.5); h.root.position.set(this.x, this.y + 0.16 * lie, this.z); h.root.rotation.set(-1.5 * lie, this.yaw, 0, 'YXZ'); h.play('idle_breathe'); h.update(dt); if (this.air && near) { h.hand('L', 0.7, 1.75, 0.1); h.hand('R', -0.7, 1.75, 0.1); }
      if (this.down <= 0) { h.root.rotation.set(0, this.yaw, 0); if (this.stay) this.mode = 'stay'; else if (Math.random() < 0.55) { this.mode = 'angry'; this.t = 3.6; this.speak('angry'); } else this.flee(player.x, player.z); } return; }
    if (this.mode === 'script') { this.act?.(dt); h.update(dt); h.root.position.set(this.x, this.y, this.z); h.root.rotation.set(0, this.yaw, 0); return; }
    if (this.mode === 'stay') { h.play(this.clip ?? 'idle_breathe', 0.3); } else if (this.mode === 'angry') { this.yaw = wrap(this.yaw + wrap(Math.atan2(player.x - this.x, player.z - this.z) - this.yaw) * Math.min(1, dt * 6)); h.play('angry', 0.2); this.sp = 0; if (this.t < 0) this.back(); }
    else if (this.mode === 'talk') { h.play('talk', 0.3); if (this.t < 0) this.mode = 'walk'; }
    else if (this.mode === 'flee') { this.sp = damp(this.sp, 5.2, 4, dt); this.yaw = wrap(this.yaw + wrap(this.aim - this.yaw) * Math.min(1, dt * 7)); this.x += Math.sin(this.yaw) * this.sp * dt; this.z += Math.cos(this.yaw) * this.sp * dt; const c = pushOut(this.x, this.z, 0.35, this.y); if (c) { this.x = c.x; this.z = c.z; this.aim += rand(0.6, 1.4) * (this.id2 ??= pick([-1, 1])); } this.y = groundAt(this.x, this.z, this.y); h.play('run', 0.15, this.sp / 4); if (this.t < 0) this.back(); }
    else if (this.e) {
      const off = this.e.w / 2 + 1.1; let s = this.s + 2.2; let e = this.e, dir = this.dir; if (s > e.len && this.next) { s = Math.min(s - e.len, this.next.e.len); e = this.next.e; dir = this.next.dir; } along(e, dir > 0 ? s : e.len - s, o); const k = off * this.side; const tx = o.x + o.dz * dir * k * (e === this.e ? 1 : (e.w / 2 + 1.1) / off), tz = o.z - o.dx * dir * k * (e === this.e ? 1 : (e.w / 2 + 1.1) / off);
      let sp = this.pace; for (const v of vehicles) { const dx = this.x - v.x, dz = this.z - v.z, m = dx * dx + dz * dz; if (m > 160 || Math.abs(v.y - this.y) > 2) continue; const vs = Math.hypot(v.vx, v.vz); if (vs > 4) { const f = (dx * v.vx + dz * v.vz) / vs, q = Math.abs(dx * v.vz - dz * v.vx) / vs; if (f > 0 && f < vs * 1.1 && q < v.t.wid / 2 + 0.9 && v.driver === 'player') { this.flee(v.x, v.z, 3); const c = dx * v.vz - dz * v.vx > 0 ? 1 : -1; this.aim = Math.atan2(v.vz * c, -v.vx * c); this.sp = 4.6; return; } } }
      this.yaw = wrap(this.yaw + wrap(Math.atan2(tx - this.x, tz - this.z) - this.yaw) * Math.min(1, dt * 5)); this.sp = damp(this.sp, sp, 4, dt); this.x += Math.sin(this.yaw) * this.sp * dt; this.z += Math.cos(this.yaw) * this.sp * dt; const c = pushOut(this.x, this.z, 0.3, this.y); if (c) { this.x = c.x; this.z = c.z; this.bump = (this.bump ?? 0) + dt; if (this.bump > 2.5) { this.bump = 0; this.side *= -1; } } along(this.e, this.dir > 0 ? this.s : this.e.len - this.s, o); this.s += ((this.x - o.x) * o.dx + (this.z - o.z) * o.dz) * this.dir; this.y = o.y > 1 ? o.y : groundAt(this.x, this.z, this.y);
      if (this.s >= this.e.len) { const n = this.next; if (n) this.road(n.e, n.dir, Math.max(0, this.s - this.e.len)); else { this.dir *= -1; this.s = 0; } } h.play('walk', 0.25, this.sp / 1.25);
      if (near && d < 9 && !this.chat && Math.random() < dt * 0.1) { this.chat = true; this.speak('chat'); }
    }
    this.skip = (this.skip ?? 0) + dt; if (near || this.skip > 0.09) { h.update(this.skip); this.skip = 0; } h.root.position.set(this.x, this.y, this.z); h.root.rotation.set(0, this.yaw, 0);
  }
  back() { if (this.stay) { this.mode = 'stay'; return; } const r = nearestRoad(this.x, this.z, { max: 60, y: this.y }); if (!r) { this.t = 4; this.mode = 'flee'; return; } along(r.e, r.along, o); this.side = (this.x - r.x) * o.dz - (this.z - r.z) * o.dx > 0 ? 1 : -1; this.road(r.e, 1, r.along); this.mode = 'walk'; }
}
class Animal {
  constructor(kind, x, z) { this.kind = kind; this.b = new Beast(kind); scene.add(this.b.root); this.cow = /cow|bull/.test(kind); Object.assign(this, { x, z, y: groundAt(x, z, 0.6), yaw: rand(TAU), sp: 0, t: rand(3), go: 0, r: this.cow ? 0.75 : 0.3 }); beasts.push(this); }
  remove() { this.b.root.removeFromParent(); const i = beasts.indexOf(this); if (i >= 0) beasts.splice(i, 1); }
  angry(t = 8) { this.rage = t; emit('moo', this, 1.4); }
  // Street dogs: run near one and it runs after you. Stop early and it calms down; keep running and it bites. A chappal sends it home.
  hunt(dt, d) {
    const to = Math.atan2(player.x - this.x, player.z - this.z), foot = !player.car && !player.swim && !player.emote && !player.frozen && G.state === 'play', run = foot && player.speed > 5.4; this.sore = (this.sore ?? 0) - dt; this.lift = Math.max(0, (this.lift ?? 0) - dt);
    if (this.scared > 0) { this.scared -= dt; this.on = null; this.tired = 14; return [8.6, to + Math.PI]; }
    if (!this.on) { if (!run || this.tired > 0 || d > 9 || this.chase > 0 || beasts.filter((b) => b.on).length > 2) return null; this.on = 'growl'; this.wait = 0.55; this.left = 13; this.bites = 0; this.calm = 0; this.pace = rand(7.55, 8.1); emit('growl', this); for (const b of beasts) if (b !== this && b.kind === 'dog' && !b.on && !(b.tired > 0) && d2(b.x, b.z, this.x, this.z) < 16) { Object.assign(b, { on: 'growl', wait: rand(0.7, 1.3), left: 11, bites: 0, calm: 0, pace: rand(7.3, 7.9) }); } if (!life.warned) { life.warned = true; emit('dogs'); } }
    this.left -= dt; if (!foot || d > 34 || this.left < 0 || Math.abs(player.y - this.y) > 1.6) { this.on = null; this.tired = 12; return null; }
    if (this.on === 'growl') { this.wait -= dt; if (this.wait < 0) { this.on = 'chase'; emit('bark', this); } return [0.05, to]; }
    if (Math.random() < dt * 1.8) emit('bark', this); if (player.speed < 1.2 && player.down <= 0) { if (!this.calm) this.late = d < 3.5; this.calm += dt; } else this.calm = 0;
    if (this.calm > 2.2 && this.bites < 1) { this.on = null; this.tired = 10; emit('dogcalm', this); return null; }   // you stood still: it loses interest
    if (this.sore > 0) return [d < 3 ? 1.2 : 5, to];
    if (d < 1.25 && player.down <= 0 && !(player.air && player.y > this.y + 0.55) && (run || this.late || this.calm < 0.4)) { this.late = false; this.sore = 2; this.lift = 0.34; this.bites++; hurt(7, 'dog'); emit('bite', this); player.vx *= 0.35; player.vz *= 0.35; if (this.bites > 2) { this.on = null; this.tired = 16; this.scared = 1.6; } }
    return [run || this.late || d > 4 ? (d > 3 ? this.pace + 1.9 : this.pace) : Math.max(0, d - 1.5) * 3, to];
  }
  update(dt) {
    this.t -= dt; const d = d2(this.x, this.z, player.x, player.z); let want = 0, aim = this.aim ?? this.yaw; const v = player.car;
    if (this.kind === 'dog' && !this.keep) { const r = this.hunt(dt, d); if (r) { [want, aim] = r; } }
    if (this.kind === 'dog' && !(this.tired > 0) && !this.on) { if (v?.t.two && Math.abs(v.speed) > 4 && d < 15 && !this.chase) { this.chase = 6; emit('bark', this); } if (this.chase > 0) { this.chase -= dt; want = 8.4; aim = Math.atan2(player.x - this.x, player.z - this.z); if (d < 2.4) want = Math.min(8, Math.abs(v?.speed ?? 0) + 1); if (Math.random() < dt * 2.4) emit('bark', this); if (this.chase <= 0 || !v || d > 45) { this.chase = 0; this.tired = 9; } } } this.tired = (this.tired ?? 0) - dt;
    if (this.rage > 0) { this.rage -= dt; want = 7.6; aim = Math.atan2(player.x - this.x, player.z - this.z); if (d < 1.7 && !v && player.down <= 0) { knockDown(Math.sin(this.yaw) * 9, 5, Math.cos(this.yaw) * 9, 2.4); hurt(18, 'cow'); emit('cowhit'); this.rage = 0; } } else if (!want) { if (this.t < 0) { this.t = rand(4, 13); if (Math.random() < 0.45) { this.go = rand(2, 6); const back = this.home ? Math.atan2(this.home.x - this.x, this.home.z - this.z) : rand(TAU); this.aim = d2(this.x, this.z, this.home?.x ?? this.x, this.home?.z ?? this.z) > 7 ? back : rand(TAU); } if (this.cow && Math.random() < 0.25 && d < 50) emit('moo', this, 0.6); } if (this.go > 0) { this.go -= dt; want = this.cow ? 0.75 : 1.1; } }
    this.sp = damp(this.sp, want, this.on ? 9 : 3, dt); if (this.on && d < 0.75) { const k = (0.75 - d) / (d || 1); this.x += (this.x - player.x) * k; this.z += (this.z - player.z) * k; } if (this.sp > 0.05) { this.yaw = wrap(this.yaw + clamp(wrap(aim - this.yaw) * (this.on ? 7 : 4), this.on ? -6 : -2.6, this.on ? 6 : 2.6) * dt); this.x += Math.sin(this.yaw) * this.sp * dt; this.z += Math.cos(this.yaw) * this.sp * dt; const c = pushOut(this.x, this.z, this.r, this.y); if (c) { this.x = c.x; this.z = c.z; this.go = 0; } this.y = groundAt(this.x, this.z, this.y); }
    if (d < 85) this.b.update(dt, this.sp, this.cow ? 3.4 : 5.5); this.b.root.position.set(this.x, this.y, this.z); this.b.root.rotation.y = this.yaw; if (this.kind === 'dog') { const k = this.lift > 0 ? Math.sin((this.lift / 0.34) * Math.PI) : 0; this.b.root.position.y += k * 0.34; this.b.root.rotation.order = 'YXZ'; this.b.root.rotation.x = -k * 0.55; this.b.nod = this.on === 'growl' ? 0.35 : 0; }
  }
}
export const addAnimal = (kind, x, z) => new Animal(kind, x, z);

let tick = 0;
function populate(dt) {
  tick -= dt; if (tick > 0) return; tick = 0.2; let n = 0, c = 0, g = 0;
  for (const p of [...peds]) { if (p.keep) continue; const d = d2(p.x, p.z, player.x, player.z); if (d > 135 || (d > 70 && !seen(p.x, p.z) && Math.random() < 0.04)) p.remove(); else n++; } for (const a of [...beasts]) { if (a.keep) continue; if (d2(a.x, a.z, player.x, player.z) > 190) a.remove(); else if (a.cow) c++; else g++; }
  if (!life.on) return; const es = edgesNear(player.x, player.z); if (!es.length) return; const fresh = G.time - (traffic.fresh ?? 0) < 5; const dry = (x, z) => terrain(x, z) > -0.5 && !(G.waterY > 0.3);
  for (let i = 0; i < 14 && n < life.max; i++) { const e = pick(es); if (e.c > 5 && Math.random() < 0.5) continue; const s = rand(1, e.len - 1); along(e, s, o); const side = Math.random() < 0.5 ? 1 : -1, x = o.x + o.dz * (e.w / 2 + 1.1) * side, z = o.z - o.dx * (e.w / 2 + 1.1) * side; const d = d2(x, z, player.x, player.z); if (d > 100 || d < 12 || (!fresh && d < 62 && seen(x, z)) || o.y > 0.5 || !dry(x, z) || pushOut(x, z, 0.5, 0)) continue; const p = new Ped(pick(crowd), x, z, Math.atan2(o.dx, o.dz)).road(e, 1, s); p.side = side; if (Math.random() < 0.5) { p.dir = -1; p.s = e.len - s; p.side = -side; p.next = nextArc(e, -1, true); } n++; if (Math.random() < 0.2) { p.mode = 'talk'; p.t = rand(5, 20); } }
  if (c < life.cows || g < life.dogs) for (let i = 0; i < 4; i++) { const cow = c < life.cows; const e = pick(es); if (e.fly || e.cut || e.c < 1 || e.len < 20) continue; const s = rand(6, e.len - 6); along(e, s, o); const k = cow ? rand(-0.45, 0.45) * e.w : (e.w / 2 + 1) * (Math.random() < 0.5 ? 1 : -1); const x = o.x + o.dz * k, z = o.z - o.dx * k; const d = d2(x, z, player.x, player.z); if (d > 170 || d < 30 || (!fresh && d < 90 && seen(x, z)) || o.y > 0.5 || !dry(x, z) || pushOut(x, z, 0.9, 0)) continue; const a = new Animal(cow ? pick(['cow_brown', 'cow_black', 'cow_brown', 'bull']) : pick(['dog', 'dog', 'dog', 'goat']), x, z); a.home = { x, z }; break; }
}

export function updateLife(dt) {
  populate(dt); blockers.length = 0; if (!player.car) blockers.push({ x: player.x, z: player.z, y: player.y, r: 0.45 }); for (const p of [...peds]) { p.update(dt); if (!p.gone) blockers.push({ x: p.x, z: p.z, y: p.y, r: 0.35 }); } for (const a of beasts) { a.update(dt); blockers.push(a); }
  // Vehicles against people and cows
  for (const v of vehicles) { if (v.near === false) continue; const vs = Math.hypot(v.vx, v.vz); const L = v.t.len / 2, W = v.t.wid / 2;
    if (vs > 2.6) for (const p of peds) { if (p.mode === 'down' || Math.abs(p.y - v.y) > 1.5) continue; const dx = p.x - v.x, dz = p.z - v.z, f = dx * v.fx + dz * v.fz, s = dx * v.fz - dz * v.fx; if (Math.abs(f) > L + 0.25 || Math.abs(s) > W + 0.25) continue; const k = Math.sign(s) || 1; p.tumble(v.vx * 0.75 + v.fz * k * 2, v.vz * 0.75 - v.fx * k * 2, 2.4 + vs * 0.17); emit('hitped', p, v, vs); if (v.t.two) { v.vx *= 0.75; v.vz *= 0.75; } else { v.vx *= 0.94; v.vz *= 0.94; } }
    for (const a of beasts) { if (!a.cow || Math.abs(a.y - v.y) > 1.5) continue; const dx = a.x - v.x, dz = a.z - v.z, f = clamp(dx * v.fx + dz * v.fz, -L, L); const qx = dx - v.fx * f, qz = dz - v.fz * f, q = Math.hypot(qx, qz) || 0.01, m = a.r + W * 0.9; if (q > m) continue; const nx = -qx / q, nz = -qz / q; v.x += nx * (m - q); v.z += nz * (m - q); const vn = v.vx * nx + v.vz * nz; if (vn < 0) { v.vx -= nx * vn * 1.3; v.vz -= nz * vn * 1.3; if (v.mode === 'traffic') v.sp = 0; if (vn < -4) { v.hurt(-vn * 0.8, 'cow'); emit('hitcow', a, v, -vn); a.aim = Math.atan2(dx, dz); a.go = 2; } } } }
  // The flying chappal
  for (let i = thrown.length - 1; i >= 0; i--) { const t = thrown[i], p = t.mesh.position; if (!t.mesh.parent) { thrown.splice(i, 1); continue; } if (t.v.length() < 5) continue; for (const q of peds) if (q.mode !== 'down' && Math.hypot(p.x - q.x, p.z - q.z) < 0.55 && p.y > q.y - 0.1 && p.y < q.y + 1.95) { q.tumble(t.v.x * 0.28, t.v.z * 0.28, 2.5); emit('slap', q); emit('hitped', q, null, 4); t.v.multiplyScalar(-0.2); break; } for (const a of beasts) if (Math.hypot(p.x - a.x, p.z - a.z) < a.r + 0.2 && p.y < a.y + 1.6) { emit('slap', a); if (a.cow) a.angry(); else if (a.kind === 'dog') { a.scared = 4; emit('yelp', a); } else { a.aim = Math.atan2(t.v.x, t.v.z); a.go = 5; } t.v.multiplyScalar(-0.2); } for (const v of vehicles) { if (v === player.car || v.mode !== 'traffic' || Math.hypot(p.x - v.x, p.z - v.z) > v.t.wid * 0.8 + 0.3 || p.y > v.y + v.t.h) continue; emit('slap', v); emit('honk', v, 1); t.v.multiplyScalar(-0.2); if (v.t.two) { v.mode = 'shoved'; v.loose = 2; v.spinRate = rand(-3, 3); } } const c = pushOut(p.x, p.z, 0.1, p.y - 0.1, 0.2); if (c) { p.x = c.x; p.z = c.z; const n = t.v.x * c.nx + t.v.z * c.nz; if (n < 0) { t.v.x -= 1.4 * c.nx * n; t.v.z -= 1.4 * c.nz * n; } } }
}
on('punch', (x, z) => { let b = null, bd = 1.15; for (const p of peds) { if (p.mode === 'down' || Math.abs(p.y - player.y) > 1.2) continue; const d = d2(x, z, p.x, p.z); if (d < bd) { bd = d; b = p; } } if (b) { b.tumble(Math.sin(player.yaw) * 5, Math.cos(player.yaw) * 5, 2.6); emit('slap', b); emit('hitped', b, null, 5); return; } for (const a of beasts) if (d2(x, z, a.x, a.z) < a.r + 0.7) { emit('slap', a); if (a.cow) { a.angry(); emit('hitcow', a, null, 1); } else if (a.kind === 'dog') { a.scared = 2.5; emit('yelp', a); } return; } emit('whiff'); });
const scare = (x, z, r) => { for (const p of peds) if (d2(x, z, p.x, p.z) < r) p.flee(x, z); }; on('boom', (v) => { scare(v.x, v.z, 50); for (const p of peds) if (d2(p.x, p.z, v.x, v.z) < 8) p.tumble((p.x - v.x) * 1.4, (p.z - v.z) * 1.4, 6); }); on('hitped', (p) => scare(p.x, p.z, 16));
on('ram', (a, b, f) => { if (f > 7) scare(a.x, a.z, 14); });
// A driver pulled out of a vehicle runs away, or shouts at you
on('hijack', (v) => { const n = v.riders.length ? Math.min(2, v.riders.length) : 1; for (let i = 0; i < n; i++) { const k = i ? 1 : -1; const p = new Ped(pick(crowd), v.x + v.fz * k * (v.t.wid / 2 + 0.7), v.z - v.fx * k * (v.t.wid / 2 + 0.7), v.yaw); p.y = v.y; p.tumble(v.fz * k * 3, -v.fx * k * 3, 2); p.down = 1.6; p.say(pick(['Mari gaadi!!', 'EMI baaki chhe!', 'Chor! Chor!', 'Papa ne kahish!'])); } });
export function clearLife() { for (const p of [...peds]) if (!p.keep) p.remove(); for (const a of [...beasts]) if (!a.keep) a.remove(); }
