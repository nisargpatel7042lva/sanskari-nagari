// Small things on open ground around the player: grass tufts, dry weeds, low bushes and stones. Only the ground near the camera has them.
import { THREE, clamp, rng } from '../core.js'; import { map, terrain } from './map.js'; import { patch, taken } from './city.js'; import { C as GARBA } from './garbaground.js'; import { near as placeNear } from './places.js';

const CELL = 5, CAP = [2600, 420, 900]; const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), E = new THREE.Euler(), C = new THREE.Color();
export const scatter = { reach: 45, meshes: [], cells: new Map() }; let px, pw = 0, ph = 0, at = '', stale = false, todo = [];

function card() {   // a painted tuft (left) and a weedy bush (right)
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'), r = rng(9);
  for (let i = 0; i < 150; i++) { const x = 256 + (r() - 0.5) * 210, l = 150 + r() * 330, b = (x - 256) * (0.5 + r() * 0.9) + (r() - 0.5) * 120, v = 105 + r() * 120; g.strokeStyle = `rgb(${v},${v * 0.98},${v * 0.62})`; g.lineWidth = 2.5 + r() * 5; g.beginPath(); g.moveTo(x, 512); g.quadraticCurveTo(x + b * 0.25, 512 - l * 0.65, x + b, 512 - l); g.stroke(); }
  for (let i = 0; i < 26; i++) { g.strokeStyle = '#6b5d3c'; g.lineWidth = 3; const a = (r() - 0.5) * 2.1, l = 190 + r() * 240; const ex = 768 + Math.sin(a) * l * 0.95, ey = 512 - Math.cos(a) * l; g.beginPath(); g.moveTo(768 + (r() - 0.5) * 40, 512); g.quadraticCurveTo(768 + Math.sin(a) * l * 0.3, 512 - l * 0.6, ex, ey); g.stroke();
    for (let k = 0; k < 24; k++) { const t = 0.3 + r() * 0.7, v = 85 + r() * 130; g.fillStyle = `rgb(${v * 0.86},${v},${v * 0.52})`; g.beginPath(); g.ellipse(768 + (ex - 768) * t + (r() - 0.5) * 70, 512 + (ey - 512) * t + (r() - 0.5) * 60, 9 + r() * 13, 5 + r() * 5, r() * 6.28, 0, 7); g.fill(); } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function cross(n, w, h, u0) { const p = [], uv = [], no = [], ix = []; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI, c = Math.cos(a) * w, s = Math.sin(a) * w, k = p.length / 3; p.push(-c, -0.04, -s, c, -0.04, s, c, h, s, -c, h, -s); uv.push(u0, 0, u0 + 0.5, 0, u0 + 0.5, 1, u0, 1); for (let j = 0; j < 4; j++) no.push(0, 1, 0); ix.push(k, k + 1, k + 2, k, k + 2, k + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(no, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); return g; }

export function startScatter(scene) {
  const im = map.groundImage; const c = document.createElement('canvas'); pw = c.width = im.width; ph = c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); px = g.getImageData(0, 0, pw, ph).data;
  const weed = patch(new THREE.MeshStandardMaterial({ map: card(), alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.95, envMapIntensity: 0.5 }), { vert: 'float hi = uv.y; transformed.x += (sin(uTime * 2.1 + wq.x * .7 + wq.z) * .05 + sin(uTime * 5.3 + wq.z * 2.) * .02) * hi * hi * uWind * 2.;', color: 'diffuseColor.rgb *= mix(.55, 1.15, vMapUv.y); diffuseColor.a *= 1.25;', normal: 'normal = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz);' }, {}, 'weed'); weed.userData.keepMap = true;
  const stone = new THREE.IcosahedronGeometry(0.5, 0).scale(1, 0.62, 0.84); const rock = new THREE.MeshStandardMaterial({ roughness: 0.95, flatShading: true });
  [cross(3, 0.34, 0.46, 0), cross(3, 0.75, 0.95, 0.5), stone].forEach((geo, k) => { const m = new THREE.InstancedMesh(geo, k < 2 ? weed : rock, CAP[k]); m.setColorAt(0, C.set(0xffffff)); m.count = 0; m.frustumCulled = false; m.receiveShadow = true; scatter.meshes.push(m); scene.add(m); });
}
const ground = (x, z) => { const [x0, z0, x1, z1] = map.world; const i = ((x - x0) / (x1 - x0) * pw) | 0, j = ((z - z0) / (z1 - z0) * ph) | 0; if (i < 0 || j < 0 || i >= pw || j >= ph) return null; const k = (j * pw + i) * 4; return [px[k] / 255, px[k + 2] / 255]; };
function fill(ci, cj) {   // what grows in one 5 m square: the same every time
  const r = rng((ci * 73856093 ^ cj * 19349663) >>> 0), out = []; const n = r() < 0.3 ? 9 : 4; const bushy = r();
  for (let i = 0; i < n; i++) { const x = (ci + r()) * CELL, z = (cj + r()) * CELL, a = r(), b = r(), t = r(), s = r(); const g = ground(x, z); if (!g || (g[1] > 0.5 && g[1] < 0.75)) continue; if ((x - GARBA.x) ** 2 + (z - GARBA.z) ** 2 < 66 * 66 || placeNear(x, z)) continue; const y = terrain(x, z); if (y < -0.7 || taken(x, z, 2.7)) continue; const green = clamp((g[0] - 0.25) * 2.2);
    const kind = t < 0.72 ? 0 : t < (bushy < 0.35 ? 0.86 : 0.74) ? 1 : 2; if (green > (kind === 2 ? 0.6 : 0.85)) continue; const col = kind === 2 ? C.setHSL(0.08, 0.2, 0.2 + s * 0.2) : C.setHSL(0.135 + green * 0.09 + s * 0.02, 0.42 + green * 0.16, 0.44 + s * 0.16 - green * 0.08);
    const k = kind === 2 ? 0.12 + s * s * 0.45 : 0.6 + s * 0.75; M.compose(V.set(x, y + (kind === 2 ? k * 0.08 : 0), z), Q.setFromEuler(E.set(kind === 2 ? b : 0, a * 6.28, 0)), S.set(k, k * (0.75 + b * 0.5), k)); out.push([kind, M.toArray(), col.r, col.g, col.b, x, z]); }
  return out;
}
export function updateScatter(eye) {
  const R = scatter.reach, on = R > 0 && eye.y < 40; for (const m of scatter.meshes) m.visible = on; if (!on) return; const ci = Math.floor(eye.x / CELL), cj = Math.floor(eye.z / CELL), key = `${ci} ${cj}`, n = Math.ceil(R / CELL);
  if (key !== at) { at = key; todo = []; for (const [k, v] of scatter.cells) if (Math.abs(v.ci - ci) > n + 1 || Math.abs(v.cj - cj) > n + 1) { scatter.cells.delete(k); stale = true; } for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) if (i * i + j * j <= n * n && !scatter.cells.has(`${ci + i} ${cj + j}`)) todo.push([ci + i, cj + j, i * i + j * j]); todo.sort((a, b) => b[2] - a[2]); }
  if (todo.length) { const t = performance.now(); while (todo.length && performance.now() - t < 1.2) { const [i, j] = todo.pop(); scatter.cells.set(`${i} ${j}`, { ci: i, cj: j, l: fill(i, j) }); } stale = true; if (todo.length % 3) return; }
  if (!stale) return; stale = false; const count = [0, 0, 0]; for (const { l } of scatter.cells.values()) for (const q of l) { const k = q[0], m = scatter.meshes[k]; if (count[k] >= CAP[k]) continue; const i = count[k]++; m.instanceMatrix.array.set(q[1], i * 16); m.instanceColor.array[i * 3] = q[2]; m.instanceColor.array[i * 3 + 1] = q[3]; m.instanceColor.array[i * 3 + 2] = q[4]; }
  scatter.meshes.forEach((m, k) => { m.count = count[k]; for (const a of [m.instanceMatrix, m.instanceColor]) { a.clearUpdateRanges(); a.addUpdateRange(0, count[k] * a.itemSize); a.needsUpdate = true; } });
}
