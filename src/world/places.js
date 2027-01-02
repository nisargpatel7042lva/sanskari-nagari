// The famous buildings, set on their real spots. They are modelled in tools/landmarks and get their materials from stone.js.
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { map } from './map.js';
import { material } from './stone.js'; import { lite } from '../device.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

// x, z: where the middle of the model stands. turn: how the front is turned (0 = the front looks south, +z). flood: how strong the lamps are at night.
export const PLACES = [
  { file: 'palace', x: 388, z: 1294, turn: -Math.PI / 2, flood: 0.55 },
  { file: 'nyay', x: 1899, z: 646, turn: Math.PI - 0.06, flood: 0.4 },
  { file: 'mandvi', x: 2385, z: 592, turn: 0, flood: 0.5 },
  { file: 'tower', x: 1414.5, z: 210.5, turn: Math.PI - 0.19, flood: 0.5 },
  { file: 'museum', x: 112, z: -721, turn: -Math.PI / 2 - 0.1, flood: 0.25 },
  { file: 'kirti', x: 371, z: -221, turn: 0, flood: 0.45 },
  { file: 'shiva', x: 1682, z: 526, turn: Math.PI / 2, flood: 0.75 },
  { file: 'arts', x: -165, z: -491, turn: -0.314, flood: 0.35 },
  { file: 'market', x: 1430, z: 976, turn: -2.67, flood: 0.5, scale: 0.94 },
  { file: 'church', x: 490, z: -1432, turn: 0.39, flood: 0.4 },       // in Fatehgunj, on a free plot by a road; the exact one is not in the map data
  { file: 'kashi', x: 747, z: 2028, turn: -1.37, flood: 0.45 },
  { file: 'ghoda', x: 60.5, z: -380.5, turn: 0.35, flood: 0.5 },      // in the middle of its circle, looking south
  { file: 'junction', x: -681, z: -560, turn: 1.642, flood: 0.4 },
  { file: 'tambekar', x: 1192, z: 308, turn: Math.PI, flood: 0.4 },
  { file: 'library', x: 2369, z: 485, turn: Math.PI / 2, flood: 0.35 },
  { file: 'surya', x: 1003, z: 222, turn: Math.PI / 2, flood: 0.5 },
  { file: 'pratap', x: 1160, z: 2634, turn: Math.PI, flood: 0.7 },      // about 110 m north of the real spot, which lies just outside our map
  { file: 'bus', x: -599, z: -884, turn: 0.19, flood: 0.25, scale: 0.9 },
];
const VERSION = 5;      // raise this when a landmark changes: browsers keep the files for a day
const NOTHING = new Float32Array(0), FREE = function () { this.array = NOTHING; }; const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder); try { MeshoptDecoder.useWorkers(lite ? 1 : 2); } catch { /* then it unpacks on the page itself */ } let world, show, busy = 0;
// First only what is solid, for all of them
export async function loadPlaces(scene, prepare) {
  world = scene; show = prepare; const all = await (await fetch(`./models/places/all.json?v=${VERSION}`)).json();
  for (const p of PLACES) {
    const s = Math.sin(p.turn), c = Math.cos(p.turn), k = p.scale ?? 1; const put = ([x0, z0, x1, z1]) => { const q = []; for (const [a, b] of [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]) q.push(p.x + (a * c + b * s) * k, p.z + (-a * s + b * c) * k); const xs = [q[0], q[2], q[4], q[6]], zs = [q[1], q[3], q[5], q[7]]; return [q, [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)]]; };
    p.box = put(all[p.file].box)[1]; for (const r of all[p.file].solid) { const [q, box] = put(r); map.solids.add(...box, { p: q, top: r[4] * k, y0: r[5] ?? -5, box }); }
  }
}
// The buildings themselves arrive one by one, the nearest first. A phone only keeps those near you.
async function fetchPlace(p) {
  p.state = 'coming'; busy++; try {
    const o = (await loader.loadAsync(`./models/places/${p.file}.glb?v=${VERSION}`)).scene; o.position.set(p.x, p.y ?? 0, p.z); o.rotation.y = p.turn; o.scale.setScalar(p.scale ?? 1); p.small = o.getObjectByName('small'); p.small?.traverse((m) => { m.userData.small = true; });
    o.traverse((m) => { if (!m.isMesh) return; m.castShadow = !m.userData.small; m.receiveShadow = true; m.material = material(m.material.name, p.flood); for (const a of [...Object.values(m.geometry.attributes), m.geometry.index]) (a.isInterleavedBufferAttribute ? a.data : a)?.onUpload(FREE); }); await show(o); o.updateMatrixWorld(true); o.traverse((m) => { m.matrixAutoUpdate = false; }); p.model = o; world.add(o); p.state = 'here';
  } catch (e) { console.error(`No landmark ${p.file}`, e); p.state = null; p.wait = performance.now() + 15000; } finally { busy--; }
}
const drop = (p) => { p.model.removeFromParent(); p.model.traverse((m) => m.geometry?.dispose()); p.model = p.small = p.state = null; };
export function forgetPlaces() { for (const p of PLACES) if (p.model) drop(p); }
export const placeReady = (x, z, r = 450) => PLACES.every((p) => p.state === 'here' || p.wait || Math.hypot(x - p.x, z - p.z) > r);
export function updatePlaces(cam, also, rest) {
  let next = null, nd = !rest ? (lite ? 150 : 450) : lite ? 1100 : 1e9; for (const p of PLACES) { const d = Math.hypot(cam.x - p.x, cam.z - p.z), e = also ? Math.min(d, Math.hypot(also[0] - p.x, also[1] - p.z)) : d; if (p.small) p.small.visible = Math.hypot(d, cam.y) < (lite ? 110 : 210); if (p.model) { if (lite && e > 1700) drop(p); else p.model.visible = d < (lite ? 1000 : 2600); } else if (!p.state && !(p.wait > performance.now()) && e < nd) { nd = e; next = p; } }
  if (next && (busy < 1 || (busy < 3 && nd < 500))) fetchPlace(next);
}
// Is this spot under a famous building or a railway platform? (No weeds there.)
let boxes; export function near(x, z) {
  boxes ??= [...PLACES.map(({ box: b }) => [b[0] - 2, b[1] - 2, b[2] + 2, b[3] + 2]), ...map.platforms.map((p) => { let b = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < p.length; i += 2) b = [Math.min(b[0], p[i]), Math.min(b[1], p[i + 1]), Math.max(b[2], p[i]), Math.max(b[3], p[i + 1])]; return b; })];
  return boxes.some((b) => x > b[0] && z > b[1] && x < b[2] && z < b[3]);
}
