// The famous buildings, set on their real spots. The modelled ones (tools/landmarks) get their materials from stone.js; the older ones come from Blender (tools/blender).
import { THREE } from '../core.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { map } from './map.js';
import { U } from './city.js';
import { breathe } from './air.js';
import { tilesTex } from './paint.js';
import { material } from './stone.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

// x, z: where the middle of the model stands. turn: how the front is turned (0 = the front looks south, +z).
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
  { file: 'church', x: 398, z: -1645, turn: -0.4, flood: 0.4 },       // in Fatehgunj; the exact plot is not in the map data
  { file: 'kashi', x: 747, z: 2028, turn: -1.37, flood: 0.45 },
  { file: 'bus', x: -626, z: -866, turn: -1.38, flood: 0.25, scale: 0.9 },
];
const VERSION = 2;      // raise this when a landmark changes: browsers keep the files for a day
export async function loadPlaces(scene, progress = () => {}) {
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder); let n = 0;
  await Promise.all(PLACES.map(async (p) => {
    const [g, solid] = await Promise.all([loader.loadAsync(`./models/places/${p.file}.glb?v=${VERSION}`), fetch(`./models/places/${p.file}.solid.json?v=${VERSION}`).then((r) => r.json())]);
    const o = p.model = g.scene; o.position.set(p.x, p.y ?? 0, p.z); o.rotation.y = p.turn; o.scale.setScalar(p.scale ?? 1);
    const kit = g.asset.generator?.includes('kit'); p.small = kit ? o.getObjectByName('small') : null; p.small?.traverse((m) => { m.userData.small = true; });
    o.traverse((m) => { if (!m.isMesh) return; m.castShadow = !m.userData.small; m.receiveShadow = true; if (kit) { m.material = material(m.material.name, p.flood ?? 0.3); return; } for (const t of [m.material].flat()) flood(t, p.flood ?? 0.3); }); scene.add(o); progress(++n / PLACES.length);
    const s = Math.sin(p.turn), c = Math.cos(p.turn), k = p.scale ?? 1;
    for (const [x0, z0, x1, z1, top, y0 = -5] of solid) { const q = []; for (const [a, b] of [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]) q.push(p.x + (a * c + b * s) * k, p.z + (-a * s + b * c) * k); const xs = [q[0], q[2], q[4], q[6]], zs = [q[1], q[3], q[5], q[7]]; const b = { p: q, top: top * k, y0, box: [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)] }; map.solids.add(...b.box, b); }
  }));
}
// Balusters, struts and glazing bars are only drawn when you are near enough to see them
export function updatePlaces(cam) { for (const p of PLACES) if (p.small) p.small.visible = Math.hypot(cam.x - p.x, cam.y, cam.z - p.z) < 210; }
// Warm lamps from below at night
let tiles;
function flood(m, power) {
  if (m.name === 'tiles') { m.map = tiles ??= tilesTex(); m.color.set(0xffd9c4); m.needsUpdate = true; }
  if (m.map) { m.map.anisotropy = 8; } if (m.normalScale) m.normalScale.set(0.8, 0.8); m.envMapIntensity = 0.6;
  m.onBeforeCompile = (s) => { breathe(s); s.uniforms.uNight = U.lights; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vHigh;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvHigh = position.y;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uNight; varying float vHigh;').replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vec3(1., .74, .42) * uNight * ${power.toFixed(3)} * (.55 + .9 * exp(-max(vHigh, 0.) * .05));`); }; m.customProgramCacheKey = () => 'flood' + power;
}
// Is this spot under a famous building or a railway platform? (No weeds there.)
let boxes; export function near(x, z) {
  boxes ??= [...PLACES.filter((p) => p.model).map((p) => { const b = new THREE.Box3().setFromObject(p.model); return [b.min.x - 2, b.min.z - 2, b.max.x + 2, b.max.z + 2]; }), ...map.platforms.map((p) => { let b = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < p.length; i += 2) b = [Math.min(b[0], p[i]), Math.min(b[1], p[i + 1]), Math.max(b[2], p[i]), Math.max(b[3], p[i + 1])]; return b; })];
  return boxes.some((b) => x > b[0] && z > b[1] && x < b[2] && z < b[3]);
}
