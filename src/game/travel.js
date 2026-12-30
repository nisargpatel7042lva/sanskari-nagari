// Famous places: pick one in the menu and you are there, with the rickshaw kaka telling you about it.
import { d2 } from '../core.js'; import { groundAt, nearestRoad, pushOut } from '../world/map.js'; import { PLACES } from '../world/places.js'; import { Vehicle } from '../actors/vehicles.js'; import { player, teleport } from './player.js'; import { traffic } from './traffic.js'; import { voice } from './ambience.js'; import { LINES } from './lines.js'; import { big, say } from '../ui/hud.js'; import { G } from '../core.js'; import { C, GATE } from '../world/garbaground.js'; import { SIGHTS, blips } from '../ui/atlas.js';
// name, x, z, how far to stand, number of the spoken line, one line about it, where to stand (angle) if it has no modelled front
export const SPOTS = [
  ['Laxmi Vilas Palace', 388, 1294, 95, 0, 'Home of the Gaekwad family', 'palace'], ['Mandvi Gate', 2385, 592, 34, 1, 'The middle of the old walled city', 'mandvi'], ['Nyay Mandir', 1899, 646, 48, 2, 'The old court building', 'nyay'], ['Sursagar and the Shiva statue', 1682, 526, 95, 3, 'The lake in the middle of the city', 'shiva'],
  ['Baroda Museum', 112, -721, 60, 4, 'In Sayaji Baug', 'museum'], ['Raopura Tower', 1414, 210, 34, 5, 'The clock tower', 'tower'], ['Kirti Mandir', 371, -221, 60, 6, 'Memorial of the Gaekwads', 'kirti'], ['Kirti Stambh', 1035, 1081, 40, 7, 'The tall pillar', 0],
  ['Kala Ghoda', 61, -379, 24, 8, 'The black horse circle', 0], ['Vadodara Junction', -729, -531, 60, 9, 'The railway station', 1.57], ['Akota Stadium', -1735, 972, 110, 10, 'Cricket ground', 0], ['Planetarium', 173, -439, 45, 11, 'Beside Sayaji Baug', 0],
  ['Lehripura Gate', 1978, 601, 30, 13, 'The west gate of the old city', -1.57], ['MS University dome', -165, -491, 80, 14, 'Faculty of Arts', 'arts'], ['Khanderao Market', 1430, 976, 48, 15, 'The old market with two towers', 'market'], ['Kashi Vishwanath Temple', 747, 2028, 44, 18, 'Carved pillars and a tall spire', 'kashi'],
  ['The Red Church', 398, -1645, 32, 19, 'Fatehgunj (exact spot is approximate)', 'church'], ['Central Bus Depot', -626, -866, 70, 20, 'Next to the station', 'bus'], ['United Way Garba', C.x, C.z, 49, 24, 'Every night from 7. Press [G] to join the circle', GATE, 21],
].map(([name, x, z, r, line, about, front, hour]) => ({ name, x, z, r, line, about, hour, a: typeof front === 'number' ? front : PLACES.find((p) => p.file === front).turn }));
export function markSpots() { for (const s of SPOTS) if (!s.hour && !SIGHTS.some((q) => d2(q[1], q[2], s.x, s.z) < 60)) blips.push({ x: s.x, z: s.z, color: '#fff3dc', r: 5, label: s.name }); }
export function goTo(s) {
  if (s.hour) G.hour = s.hour;
  let x = 0, z = 0, ok = false; for (const k of [1, 1.2, 0.8, 1.4]) { for (const t of [0, 0.25, -0.25, 0.5, -0.5]) { x = s.x + Math.sin(s.a + t) * s.r * k; z = s.z + Math.cos(s.a + t) * s.r * k; if (!pushOut(x, z, 1.2, 0) && groundAt(x, z, 1) > -0.4) { ok = true; break; } } if (ok) break; }
  if (!ok) { const r = nearestRoad(x, z, { max: 300 }); x = r.x; z = r.z; } const yaw = Math.atan2(s.x - x, s.z - z); teleport(x, z, yaw, 1); traffic.fresh = G.time; G.lesson = undefined;
  for (const q of [3, -3]) { const vx = x + Math.cos(yaw) * q, vz = z - Math.sin(yaw) * q; if (pushOut(vx, vz, 1.2, 0)) continue; const v = new Vehicle('scooter', vx, vz, yaw, { col: 0x1f8a70 }); v.mine = true; break; }
  big(s.name, s.about, 'good', 3); setTimeout(() => { if (d2(player.x, player.z, x, z) < 60 && voice('guide', null, { i: s.line, vol: 1.1, lane: 'guide' }) >= 0) say(`*Rickshaw kaka:* ${LINES.guide[s.line]}`, 7); }, 900); return ok;
}
