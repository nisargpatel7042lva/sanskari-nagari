// The police: up to five stars.
import { G, clamp, d2, damp, emit, on, pick, rand, wrap } from '../core.js';
import { along, blocked, groundAt, map, nearestRoad, pushOut, route } from '../world/map.js';
import { Vehicle, vehicles } from '../actors/vehicles.js';
import { signals } from '../actors/models.js';
import { COP } from '../actors/people.js';
import { cam, hurt, knockDown, onTar, player } from './player.js';
import { Ped, peds } from './life.js';
import { edgesNear, nextArc, seen, traffic } from './traffic.js';

export const law = { heat: 0, stars: 0, hidden: 0, bust: 0, on: true, lock: 0, units: [], cops: [] }; const o = {};
export function crime(n, why) { if (!law.on || G.state !== 'play') return; const was = law.stars; if (law.stars >= 3 && n < 1) n *= 0.5; law.heat = clamp(law.heat + n, 0, law.max ?? 5); law.stars = Math.min(5, Math.floor(law.heat + 0.001)); law.hidden = 0; if (!was && law.stars) law.wait = 4.5; if (law.stars > was) emit('stars', law.stars, why); }   // a head start
export function setStars(n) { const was = law.stars; law.heat = law.stars = n; law.hidden = 0; if (!n) law.met = false; if (n !== was) emit('stars', n); }
export function clearLaw() { setStars(0); law.bust = 0; for (const u of [...law.units]) off(u, true); for (const c of [...law.cops]) dropCop(c); }
function off(u, now) { const i = law.units.indexOf(u); if (i >= 0) law.units.splice(i, 1); if (now || !seen(u.x, u.z)) u.remove(); else if (!u.gone) { u.mode = 'free'; u.keep = false; } }
function dropCop(c) { const i = law.cops.indexOf(c); if (i >= 0) law.cops.splice(i, 1); if (!c.gone) { c.keep = false; c.stay = false; if (seen(c.x, c.z)) c.back(); else c.remove(); } }

function spawn() {
  const es = edgesNear(player.x, player.z); for (let t = 0; t < 24; t++) { const e = pick(es); if (!e || e.c > 5) continue; const s = rand(3, e.len - 3); along(e, s, o); const d = d2(o.x, o.z, player.x, player.z); if (d < 95 || d > 230 || (seen(o.x, o.z, 120) && d < 150) || Math.abs(o.y) > 1) continue; if (vehicles.some((v) => d2(v.x, v.z, o.x, o.z) < 8)) continue; const to = Math.atan2(player.x - o.x, player.z - o.z), a = Math.atan2(o.dx, o.dz); const u = new Vehicle('police', o.x, o.z, Math.abs(wrap(to - a)) < 1.57 ? a : a + Math.PI, { y: o.y }); u.mode = 'police'; u.keep = true; u.born = G.time; const k = Math.min(12, d * 0.1); u.vx = u.fx * k; u.vz = u.fz * k; law.units.push(u); return u; }
}
function roadblock() {
  const sp = Math.hypot(player.vx, player.vz); if (sp < 9) return; const x = player.x + (player.vx / sp) * 135, z = player.z + (player.vz / sp) * 135; const r = nearestRoad(x, z, { max: 40, big: 4 }); if (!r || r.y > 1 || d2(r.x, r.z, player.x, player.z) < 85) return; along(r.e, r.along, o); const n = Math.max(1, Math.round(r.e.w / 4.6)); for (let i = 0; i < n; i++) { const k = (i - (n - 1) / 2) * 4.7; const u = new Vehicle('police', o.x - o.dz * k, o.z + o.dx * k, Math.atan2(-o.dz, o.dx) + rand(-0.15, 0.15)); u.mode = 'free'; u.block = true; u.still = true; u.born = G.time; u.keep = true; law.units.push(u); } emit('roadblock', o.x, o.z);
}
function chase(u, dt, lead) {
  const d = d2(u.x, u.z, player.x, player.z); u.feel = (u.feel ?? Math.random() * 0.3) - dt; if (u.feel < 0) { u.feel = 0.3; u.onRoad = onTar(u); } u.see = (u.see ?? 0) - dt; if (u.see <= 0) { u.see = 0.35 + Math.random() * 0.2; u.clear = d < 110 && !blocked(u.x, u.z, player.x, player.z, u.y + 1.5) && Math.abs(player.y - u.y) < 3; } if (u.clear) law.eyes = Math.min(law.eyes, d);
  let tx, tz; if (u.clear && d < 55) { const t = clamp(d / 28, 0, 1.4); tx = player.x + player.vx * t; tz = player.z + player.vz * t; const s = u.slot ?? 0; if (d < 22 && player.speed > 6) { tx += Math.cos(player.yaw) * s * 3; tz -= Math.sin(player.yaw) * s * 3; } u.path = null; } else {
    u.plan = (u.plan ?? 0) - dt; if (!u.path || u.plan <= 0) { u.plan = 2.2 + Math.random(); u.path = route(u.x, u.z, player.x, player.z, { ay: u.y, by: player.y }); u.k = 0; } const p = u.path; if (p) { while (u.k + 3 < p.length && d2(p[u.k], p[u.k + 1], u.x, u.z) < 9 + Math.abs(u.speed) * 0.3) u.k += 3; const last = u.k + 3 >= p.length; tx = last ? player.x : p[u.k]; tz = last ? player.z : p[u.k + 1]; } else { tx = player.x; tz = player.z; } }
  const err = wrap(Math.atan2(tx - u.x, tz - u.z) - u.yaw), sp = u.speed; if (u.back > 0) { u.back -= dt; u.drive(dt, { gas: -1, turn: -Math.sign(err) }); return; }
  let want = 34 - Math.min(24, Math.abs(err) * 26); if (u.clear && d < 26 && player.speed < 4) want = Math.min(want, Math.max(0, d - 6.5) * 1.3); const near = u.path ? 16 : 20.5; want = Math.min(want, near + law.stars * 1.7); u.drive(dt, { gas: sp < want ? 1 : sp > want + 4 ? -1 : 0, turn: clamp(err * 2.4, -1, 1), hand: Math.abs(err) > 1.5 && sp > 9 ? 1 : 0, boost: 0.7 + law.stars * 0.05 });
  if (Math.abs(sp) < 1.3 && want > 4) { u.stuck = (u.stuck ?? 0) + dt; if (u.stuck > 1.1) { u.back = 1.1; u.stuck = 0; u.tries = (u.tries ?? 0) + 1; } } else u.stuck = 0; if (d > 270 || (u.tries > 4 && !seen(u.x, u.z)) || u.y < -3) off(u, true);
  // A policeman jumps out when you are nearly standing
  if (!u.cop && d < 15 && player.speed < 5 && Math.abs(sp) < 5 && law.cops.length < 5 && u.hp > 0) { u.cop = true; const c = new Ped(COP, u.x + u.fz * 1.6, u.z - u.fx * 1.6, u.yaw); c.keep = c.stay = true; c.mode = 'script'; c.y = u.y; c.sp = 0; c.car = u; c.act = (t) => foot(c, t); law.cops.push(c); c.say(pick(['Ubho reh!', 'Hands up, bhai!', 'License batav!', 'Aye! Gaadi side ma!'])); }
}
function foot(c, dt) {
  const d = d2(c.x, c.z, player.x, player.z); const want = d > 1.25 ? (player.car ? 5.4 : 6.3) : 0; const y = Math.atan2(player.x - c.x, player.z - c.z); c.dodge = (c.dodge ?? 0) * Math.exp(-1.2 * dt); c.yaw = wrap(c.yaw + wrap(y + c.dodge - c.yaw) * Math.min(1, dt * 8)); c.sp = damp(c.sp, want, 5, dt); c.x += Math.sin(c.yaw) * c.sp * dt; c.z += Math.cos(c.yaw) * c.sp * dt; const p = pushOut(c.x, c.z, 0.35, c.y); if (p) { c.x = p.x; c.z = p.z; if (Math.abs(c.dodge) < 0.4) c.dodge = pick([-1.3, 1.3]); } c.y = groundAt(c.x, c.z, c.y); c.h.play(c.sp > 3 ? 'sprint' : c.sp > 0.5 ? 'run' : 'angry', 0.2, c.sp > 3 ? c.sp / 7 : 1); if (d < 40) law.eyes = Math.min(law.eyes, d); if (d < 2.6 && !player.car) law.grab = Math.max(law.grab, 1.25); if (d < 3.4 && player.car && player.speed < 2.5) law.grab = Math.max(law.grab, 1); if (d > 85) dropCop(c);
}
export function updatePolice(dt) {
  law.eyes = 1e9; law.grab = 0; for (const u of [...law.units]) { if (u.gone) { off(u); continue; } if (u.block) { const d = d2(u.x, u.z, player.x, player.z); if (d < 60) law.eyes = Math.min(law.eyes, d); if (d > 230 || (!law.stars && !seen(u.x, u.z))) off(u, true); continue; } if (u.hp <= 0) { off(u); crime(0.5, 'police'); continue; } if (!law.stars) { u.drive(dt, { brake: 1 }); if (!seen(u.x, u.z) || G.time - law.cool > 9) off(u, !seen(u.x, u.z)); continue; } u.slot = (law.units.indexOf(u) % 3) - 1; chase(u, dt); }
  if (!law.stars) { law.bust = damp(law.bust, 0, 3, dt); if (law.cops.length) for (const c of [...law.cops]) dropCop(c); if (law.heat > 0) law.heat = Math.max(0, law.heat - dt * 0.02); signals.siren.value = 0; law.near = 1e9; return; }
  law.cool = G.time; const need = [0, 1, 2, 3, 5, 6][law.stars], have = law.units.filter((u) => !u.block).length; law.wait = (law.wait ?? 0) - dt; if (have < need && law.wait <= 0) { law.wait = spawn() ? rand(1.2, 3) : 0.4; } if (law.stars >= 3) { law.rb = (law.rb ?? 9) - dt; if (law.rb < 0) { law.rb = rand(13, 22) - law.stars; if (law.units.filter((u) => u.block).length < 5) roadblock(); } }
  law.near = law.units.reduce((m, u) => (u.block ? m : Math.min(m, d2(u.x, u.z, player.x, player.z))), 1e9);
  for (const u of law.units) if (!u.block && player.speed < 2.2 && d2(u.x, u.z, player.x, player.z) < 8.5 && player.car) law.grab = Math.max(law.grab, 0.75); if (player.down > 0) law.grab *= 0.4;
  law.bust = clamp(law.bust + (law.grab > 0 ? law.grab * dt / 3.6 : -dt * 0.7)); if (law.bust >= 1 && G.state === 'play') { law.bust = 0; emit('busted'); return; }
  /* they come and look before they give up */ if (law.eyes <= 62) law.met = true; if (law.eyes > 62) law.hidden += law.met ? dt : dt * 0.35; else law.hidden = Math.max(0, law.hidden - dt * 3); const hold = law.hold = 5 + law.stars * 2.4; law.fade = law.hidden / hold; if (law.hidden > hold && !law.lock) { setStars(0); emit('evaded'); }
}
on('hitped', (p, v, f) => { if (v && v.driver !== 'player') return; const cop = p.kind === COP; crime(cop ? 1 : f > 9 ? 0.55 : 0.34, cop ? 'cop' : 'ped'); }); on('hijack', () => crime(law.stars ? 0.15 : 1, 'steal')); on('steal', () => crime(law.stars ? 0.05 : 0.25, 'steal'));
// Changing vehicles where no policeman is close: they are still looking for the old one
on('entered', (v) => { if (!law.stars || law.lock || v === law.last) return; law.last = v; if (law.eyes > 32) { law.hidden = Math.max(law.hidden, (law.hold ?? 8) * 0.6); emit('swapped'); } }); on('hitcow', (a, v, f) => { if (!v || v.driver === 'player') crime(f > 5 ? 1 : 0.5, 'cow'); }); on('ram', (a, b, f) => { const p = a.driver === 'player' ? b : b.driver === 'player' ? a : null; if (!p) return; if (p.mode === 'police' || p.type === 'police') { if (!law.stars || f > 12) crime(law.stars ? 0.3 : 1, 'police'); } else if (f > 8) crime(0.2, 'crash'); }); on('boom', (v) => { if (player.car !== v && d2(v.x, v.z, player.x, player.z) < 60) crime(0.6, 'boom'); }); on('stall', (l, v) => { if (v?.driver === 'player') crime(0.4, 'stall'); }); on('knock', (l, v) => { if (l.stall) return; if (v?.driver === 'player') crime(0.06, 'pole'); });
