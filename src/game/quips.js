// Funny things people say when vehicles crash, fly, fall and swim. The jokes are about cars, luck and Mummy, never about people.
import { G, d2, emit, on, pick } from '../core.js'; import { player } from './player.js'; import { vehicles } from '../actors/vehicles.js'; import { LINES } from './lines.js'; import { secs, voice } from './ambience.js'; const WOMAN = (k) => /Female/.test(k ?? '');
let quiet = 0, mine = 0; export const said = [];
const speak = (n, who, o = {}) => { const k = voice(n, who === player ? null : who, { lane: who === player ? 'jigo' : 'driver', bubble: false, vol: who === player ? 1.05 : 1.35, r: 40, ...o }); if (k < 0) return false; emit('bubble', who, LINES[n][k], Math.max(2.2, (secs[n]?.[k] ?? 2) + 0.6)); said.push(n); if (said.length > 40) said.shift(); return true; };
const later = (t, f) => setTimeout(() => { if (G.state === 'play') f(); }, t * 1000);
function driverNear(v) { let b = null, bd = 6.5; for (const o of vehicles) { if (o === v || o.type === 'police' || !o.riders?.length || !['traffic', 'shoved', 'scripted'].includes(o.mode) || o.hp <= 0) continue; const d = d2(o.x, o.z, v.x, v.z); if (d < bd) { bd = d; b = o; } } return b; }
on('crash', (v, f, why) => {
  if (v.driver !== 'player' || G.state !== 'play' || f < 4.5 || G.time < quiet || why === 'boom' || why === 'fall') return; quiet = G.time + 3.6;
  const other = why === 'vehicle' && driverNear(v); const own = () => { if (G.time < mine) return; mine = G.time + 5; speak(why === 'cow' ? 'cow' : f > 15 ? 'crashbig' : (why === 'wall' || why === 'post' || why === 'rail') && Math.random() < 0.6 ? 'crashpole' : 'crash', player); };
  if (other) { later(0.35, () => { const w = WOMAN(other.riders[0]?.userData?.kind); speak(w ? 'crashcar_f' : 'crashcar_m', other); }); if (Math.random() < 0.55) later(2.6, own); } else later(0.3, own);
});
on('bail', () => later(1.5, () => speak('fall', player))); on('thrown', () => { if (Math.random() < 0.7) later(1.9, () => speak('fall', player)); });
on('jumped', (v) => { if ((v?.driver ?? 'player') === 'player' && G.time > mine) { mine = G.time + 7; speak('jump', player); } });
on('splash', (v) => { if (v.driver === 'player') later(0.5, () => speak('splash', player)); }); on('boom', (v) => { if (d2(v.x, v.z, player.x, player.z) < 60) later(1.3, () => speak('boom', player)); });
