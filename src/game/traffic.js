// Traffic that drives on the left (mostly), parked vehicles, wrecks and explosions.
import { THREE, G, clamp, d2, damp, emit, on, pick, rand, wrap } from '../core.js';
import { TILE, along, groundAt, map, nearestRoad, pushOut, terrain } from '../world/map.js';
import { spots } from '../world/city.js';
import { Vehicle, vehicles } from '../actors/vehicles.js';
import { detail, putWheels } from '../actors/models.js';
import { crowd } from '../actors/people.js';
import { cam, hurt, leave, player } from './player.js';
import { fx } from './fx.js';

export const traffic = { max: 34, parked: 24, on: true, calm: false }; export const blockers = [];
const MIX = [['scooter', 30], ['bike', 17], ['rickshaw', 22], ['hatch', 11], ['sedan', 6], ['suv', 6], ['thar', 2], ['bus', 3], ['tempo', 3], ['chhakdo', 3]]; const SUM = MIX.reduce((a, m) => a + m[1], 0);
const kindFor = (c) => { for (;;) { let r = rand(SUM), k = 'hatch'; for (const [n, w] of MIX) { if ((r -= w) < 0) { k = n; break; } } if ((k === 'bus' || k === 'tempo') && c > 3) continue; return k; } };
const PACE = [14, 13, 11.5, 10, 8, 6.5, 5]; const A = {}, B = {};

// ---- where to put things
let pool = [], poolAt = null;
export function edgesNear(x, z, r = 260) {
  if (poolAt && d2(poolAt.x, poolAt.z, x, z) < 60 && poolAt.r === r) return pool; poolAt = { x, z, r }; pool = [];
  for (const t of map.tiles.values()) if (Math.abs(t.x + TILE / 2 - x) < r + TILE / 2 && Math.abs(t.z + TILE / 2 - z) < r + TILE / 2) for (const e of t.edges) if (e.net && e.len > 14) pool.push(e); return pool;
}
export function seen(x, z, r = 95) { const dx = x - player.x, dz = z - player.z, d = Math.hypot(dx, dz); if (d < 24) return true; if (d > r * 1.7) return false; return (dx * Math.sin(cam.yaw) + dz * Math.cos(cam.yaw)) / d > 0.35 && d < r * 1.7; }
const free = (x, z, r) => { for (const v of vehicles) if (d2(v.x, v.z, x, z) < r + v.t.len / 2) return false; return true; };

const lane = (e, dir, v) => { const h = e.w / 2; if (e.one) return (v.lane - 0.5) * Math.max(0, e.w - 3.4); const m = Math.max(0.7, h / 2 + (v.t.two ? 0.5 : 0) * Math.min(1, h / 4) + (v.lane - 0.5) * Math.max(0, h - 3.4)); return Math.min(m, Math.max(0.6, h - v.t.wid / 2 - 0.3)); };
function spot(e, dir, s, side, o) { along(e, dir > 0 ? s : e.len - s, o); if (dir < 0) { o.dx = -o.dx; o.dz = -o.dz; o.slope = -o.slope; } o.x += o.dz * side; o.z -= o.dx * side; return o; }
export function nextArc(e, dir, any) {
  const n = map.nodes[dir > 0 ? e.b : e.a]; const list = n.out.filter((o) => o.e !== e); if (!list.length) return n.out.find((o) => o.e === e) ?? null; along(e, dir > 0 ? e.len : 0, A); const dx = A.dx * dir, dz = A.dz * dir; let best = null, bw = -1;
  for (const o of list) { along(o.e, o.dir > 0 ? 0 : o.e.len, B); const c = dx * B.dx * o.dir + dz * B.dz * o.dir; const w = rand(1) * (any ? 1 : (c > 0.8 ? 3 : c > -0.4 ? 1 : 0.08) * [3, 3, 2.4, 2, 1.1, 0.7, 0.3][o.e.c]); if (w > bw) { bw = w; best = o; } } return best;
}

export function spawnTraffic(type, e, dir, s) { const v0 = { lane: rand(1), t: { two: false, wid: 1.7 } }; spot(e, dir, s, lane(e, dir, v0), A); const v = new Vehicle(type, A.x, A.z, Math.atan2(A.dx, A.dz), { y: A.y }); Object.assign(v, { mode: 'traffic', e, dir, s, next: nextArc(e, dir), lane: v0.lane, pace: rand(0.78, 1.15), shift: 0, stuck: 0, mood: Math.random() }); v.sp = PACE[e.c] * 0.7; fill(v); return v; }
export function fill(v) { if (!(v.t.two || v.type === 'rickshaw' || v.type === 'chhakdo')) return; v.sit(pick(crowd), 0); if (v.t.seats.length > 1) for (let i = 1; i < v.t.seats.length; i++) if (Math.random() < 0.5) v.sit(pick(crowd), i); }
let tick = 0;
function populate(dt) {
  tick -= dt; if (tick > 0) return; tick = 0.12; let n = 0, k = 0; const far = 300;
  for (let i = vehicles.length - 1; i >= 0; i--) { const v = vehicles[i]; if (v.keep || v.driver) continue; const d = d2(v.x, v.z, player.x, player.z); if (v.mode === 'traffic' || v.mode === 'shoved') { if (d > far || (v.stuck > 16 && !seen(v.x, v.z)) || (d > 170 && !seen(v.x, v.z, 170) && Math.random() < 0.15)) v.remove(); else n++; } else if (v.mode === 'parked') { if (d > 210) { v.spot && (v.spot.used = false); v.remove(); } else k++; } else if (v.mode === 'free' && (d > (v.mine ? 420 : 200) || (v.hp <= 0 && v.wreck > 25 && !seen(v.x, v.z)))) v.remove(); }
  if (!traffic.on) return; const jam = traffic.max * (G.hour > 0 && G.hour < 5 ? 0.45 : 1);
  if (n < jam) { const es = edgesNear(player.x, player.z); for (let t = 0; t < 8 && es.length; t++) { const e = pick(es); if (Math.random() > [1, 1, 0.95, 0.85, 0.5, 0.22, 0.1][e.c]) continue; const dir = e.one || Math.random() < 0.5 ? 1 : -1, s = rand(5, e.len - 5); along(e, dir > 0 ? s : e.len - s, A); const d = d2(A.x, A.z, player.x, player.z); if (d < 55 || d > 270 || (seen(A.x, A.z, 110) && G.time - (traffic.fresh ?? 0) > 3) || !free(A.x, A.z, 9) || G.waterY > A.y + 0.7) continue; spawnTraffic(kindFor(e.c), e, dir, s); break; } }
  if (k < traffic.parked) { const l = spots.parking; for (let t = 0; t < 60; t++) { const p = l[(parkAt = (parkAt + 1) % l.length)]; if (p.used) continue; const d = d2(p.x, p.z, player.x, player.z); if (d > 170 || (d < 60 && G.time - (traffic.fresh ?? 0) > 3 && seen(p.x, p.z))) continue; const two = Math.random() < 0.72; const n2 = two ? p.n : 1; p.used = true; for (let i = 0; i < n2; i++) { const x = p.x + p.dx * (i - (n2 - 1) / 2) * 1.05, z = p.z + p.dz * (i - (n2 - 1) / 2) * 1.05; const type = two ? pick(['scooter', 'scooter', 'bike']) : pick(['hatch', 'sedan', 'suv', 'rickshaw', 'thar', 'tempo']); if (!free(x, z, two ? 0.2 : 2) || pushOut(x, z, two ? 0.6 : 0.9, 0)) continue; const v = new Vehicle(type, x, z, two ? p.a + Math.PI + rand(-0.12, 0.12) : Math.atan2(p.dx, p.dz)); v.mode = 'parked'; v.still = true; v.spot = p; if (!two && pushOut(x + v.fx * 1.4, z + v.fz * 1.4, 0.8, 0)) { v.remove(); continue; } k++; } break; } }
} let parkAt = 0;

function think(v, dt) {
  let { e, dir } = v; const len = e.len; const L = 3.2 + v.sp * 0.42 + v.t.len * 0.35; let side = lane(e, dir, v) - v.shift; if (!e.one) side = Math.max(side, -e.w / 2 + 1); const ahead = v.s + L; let o;
  if (ahead > len && v.next) { const n = v.next; o = spot(n.e, n.dir, Math.min(n.e.len, ahead - len), lane(n.e, n.dir, v), A); } else o = spot(e, dir, Math.min(len, ahead), side, A);
  const want = Math.atan2(o.x - v.x, o.z - v.z), err = wrap(want - v.yaw); let sp = PACE[e.c] * v.pace * Math.min(1, v.t.top / 20); sp /= 1 + Math.abs(err) * 2.6; if (v.next && ahead + 5 > len) { const t = spot(v.next.e, v.next.dir, Math.min(6, v.next.e.len), 0, B); const c = t.dx * v.fx + t.dz * v.fz; if (c < 0.8) sp = Math.min(sp, 5.2); } if (traffic.calm) sp *= 0.8; if (G.waterY > v.y + 0.25) sp = Math.min(sp, 2.5);
  // Things ahead
  let block = null, gap = 60; const look = 7 + v.sp * 1.5; const check = (x, z, r, l, thing, sp2 = 0) => { const dx = x - v.x, dz = z - v.z; const f = dx * v.fx + dz * v.fz; if (f < 0.4 || f > look + l + 6) return; const s = dx * v.fz - dz * v.fx; const lead = clamp(f / 10, 0, 1) * v.spinRate * f * 0.25; if (Math.abs(s - lead) > r + v.t.wid / 2 + 0.28) return; const g = f - l - v.t.len / 2; if (g < gap) { gap = g; block = thing; block2 = sp2; } }; let block2 = 0;
  for (const w of vehicles) { if (w === v || Math.abs(w.y - v.y) > 2.5) continue; const dx = w.x - v.x, dz = w.z - v.z; if (dx * dx + dz * dz > 1200) continue; const c = Math.abs(w.fx * v.fx + w.fz * v.fz); const l = w.t.len / 2 * c + w.t.wid / 2 * (1 - c), r = w.t.wid / 2 * c + w.t.len / 2 * (1 - c); const along2 = w.fx * v.fx + w.fz * v.fz; if (along2 < -0.5 && w.mode === 'traffic' && Math.abs(dx * v.fz - dz * v.fx) > 1.1) continue; check(w.x, w.z, r, l, w, w.vx * v.fx + w.vz * v.fz); }
  for (const b of blockers) if (Math.abs(b.y - v.y) < 2) check(b.x, b.z, b.r, b.r, b);
  if (block && gap < look) sp = Math.min(sp, Math.max(0, (gap - 1.1) * 0.85 + Math.max(0, block2) * 0.8)); if (sp < 0.7 && block) { v.stuck += dt; if (v.stuck > 1.2 && v.mood < 0.9 && Math.random() < dt * 0.55) emit('honk', v, 0.3 + v.mood * 0.6); if (v.stuck > 1.6) { const max = e.one ? e.w * 0.5 : e.w * 0.62; v.shift = damp(v.shift, (block.t && block.mode === 'traffic' && v.stuck < 5) ? 0 : max, 1.3, dt); if (v.stuck > 3 && gap > 0.35 || v.stuck > 7) sp = 1.7; } if (v.stuck > 10 && block.mode === 'traffic' && v.id > block.id) { sp = 2; v.ghost = 1.5; } } else { v.stuck = Math.max(0, v.stuck - dt * 2); if (!block || gap > 9) v.shift = damp(v.shift, 0, 0.7, dt); }
  v.sp += clamp(sp - v.sp, -13 * dt, v.t.power * 0.42 * dt); if (v.sp < 0) v.sp = 0; const rate = clamp(err * 2.6, -1.9, 1.9) * Math.min(1, v.sp / 3.2); v.spinRate = damp(v.spinRate, rate, 9, dt); v.steer = clamp(err * 0.9, -0.5, 0.5); v.yaw = wrap(v.yaw + v.spinRate * dt); v.vx = v.fx * v.sp; v.vz = v.fz * v.sp; v.x += v.vx * dt; v.z += v.vz * dt; v.spin += v.sp * dt; v.speed = v.sp;
  // Where along the road
  spot(e, dir, v.s, 0, B); const f = (v.x - B.x) * B.dx + (v.z - B.z) * B.dz; v.s += f; v.y = damp(v.y, B.y + Math.max(0, f) * B.slope, 12, dt); if (v.y < 0.12 && B.y < 0.12) v.y = B.y; if (Math.abs((v.x - B.x) * B.dz - (v.z - B.z) * B.dx) > e.w / 2 + 14) { v.stuck += 6; v.lost = (v.lost ?? 0) + dt; if (v.lost > 1) rejoin(v); } else v.lost = 0;
  if (v.s >= len - 0.05) { const n = v.next; if (!n) return v.remove(); v.s -= len; v.e = n.e; v.dir = n.dir; if (v.s > n.e.len) v.s = n.e.len; v.next = nextArc(n.e, n.dir); if (v.route) { const r = v.route.shift(); if (r) v.next = r; } }
}
function rejoin(v) { const r = nearestRoad(v.x, v.z, { max: 40, y: v.y }); if (!r) { v.mode = 'free'; return; } along(r.e, r.along, A); const dir = r.e.one || A.dx * v.fx + A.dz * v.fz > 0 ? 1 : -1; Object.assign(v, { mode: 'traffic', e: r.e, dir, s: dir > 0 ? r.along : r.e.len - r.along, next: nextArc(r.e, dir), sp: clamp(v.forward(), 0, 6), stuck: 0, shift: 0, lost: 0 }); v.lane ??= rand(1); v.pace ??= 1; v.mood ??= Math.random(); }

export function explode(v) {
  if (v.boomed) return; v.boomed = true; v.hp = 0; v.wreck = 0; fx.boom(v.x, v.y, v.z); emit('boom', v); if (v.driver === 'player') { const w = v; leave(true); w.driver = null; hurt(70, 'boom'); } v.empty(); v.mesh.material = burnt; v.vy = 6; v.y += 0.2; v.air = 1; v.spinRate = rand(-4, 4); v.mode = 'free'; v.still = false; v.loose = 3;
  for (const w of vehicles) { if (w === v) continue; const d = d2(w.x, w.z, v.x, v.z); if (d > 11) continue; const k = (11 - d) * 1.5 / Math.max(0.4, Math.sqrt(w.t.mass)); w.vx += (w.x - v.x) / (d || 1) * k; w.vz += (w.z - v.z) / (d || 1) * k; w.spinRate += rand(-2, 2); w.still = false; w.loose = 2; if (w.mode === 'traffic') w.mode = 'shoved'; else if (w.mode === 'parked') w.mode = 'free'; w.hurt((11 - d) * 2.4, 'boom'); } if (!player.car) { const d = d2(player.x, player.z, v.x, v.z); if (d < 9) hurt((9 - d) * 11, 'boom'); }
}
const burnt = new THREE.MeshStandardMaterial({ color: 0x17130f, roughness: 1 });

export function updateTraffic(dt) {
  populate(dt); const px = player.x, pz = player.z;
  for (const v of [...vehicles]) {
    if (v.gone) continue; const d = d2(v.x, v.z, px, pz); v.root.visible = d < 330; v.near = d < 130; if (v.root.visible) { const g = detail(v.shape, d); if (v.mesh.geometry !== g) v.mesh.geometry = g; } v.age += dt;
    if (v.hp <= 0 && !v.boomed) { v.fuse -= dt; if (v.near && Math.random() < dt * 14) (v.fuse < 2.6 ? fx.fire : fx.smoke).call(fx, v.x + v.fx * v.t.len * 0.32, v.y + v.t.h * 0.6, v.z + v.fz * v.t.len * 0.32, 0.12); if (v.fuse <= 0) explode(v); } else if (v.hp < v.t.hp * 0.35 && !v.boomed && v.near && Math.random() < dt * 5) fx.smoke(v.x + v.fx * v.t.len * 0.34, v.y + v.t.h * 0.6, v.z + v.fz * v.t.len * 0.34, 0.5); if (v.boomed) { v.wreck += dt; if (v.wreck < 14 && v.near && Math.random() < dt * 8) fx.smoke(v.x, v.y + 1, v.z, 0.06); }
    if (v.mode === 'player' || v.mode === 'police' || v.mode === 'scripted') { v.place(dt); continue; }
    if (v.mode === 'traffic') { if (v.hp <= 0) v.mode = 'shoved'; else { think(v, dt); if (!v.gone) v.place(dt); continue; } }
    if (v.still) { if (v.near) putWheels(v); continue; }
    v.drive(dt, { hand: v.loose > 0 ? 0 : 1 }); v.place(dt); const slow = Math.hypot(v.vx, v.vz) < 0.25 && !v.air; if (v.mode === 'shoved') { if (slow || (v.loose <= 0 && Math.abs(v.speed) < 3)) { v.calm = (v.calm ?? rand(0.8, 2)) - dt; if (v.calm < 0 && v.hp > 0) { v.calm = undefined; if (Math.random() < 0.7) emit('honk', v, 1); rejoin(v); } } } else if (slow && v.loose <= 0 && Math.abs(v.body.position.y) < 0.02) { v.quiet = (v.quiet ?? 0) + dt; if (v.quiet > 0.6 && v.hp > 0) { v.still = true; v.quiet = 0; } }
  }
}
on('left', (v) => { v.mine = true; v.still = false; });
