// Headlights of the other cars at night: a pool of light on the road in front and a red glow behind.
import { THREE, G } from '../core.js'; import { vehicles } from '../actors/vehicles.js'; import { player } from './player.js';
const N = 60; let white, red; const M = new THREE.Matrix4();
const beamTex = () => { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d'), d = g.createImageData(128, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 128; x++) { const v = 1 - y / 255, u = (x / 127) * 2 - 1; const w = 0.3 + v * 0.7, side = Math.max(0, 1 - Math.abs(u / w) ** 2.2), a = side * side * Math.min(1, v * 7) * (1 - v) ** 1.5 * 1.7; const k = (y * 128 + x) * 4; d.data[k] = d.data[k + 1] = d.data[k + 2] = Math.min(255, a * 255); d.data[k + 3] = 255; } g.putImageData(d, 0, 0); return new THREE.CanvasTexture(c); };
export function startBeams(scene) {
  const t = beamTex(); const mk = (w, l, z, col) => { const g = new THREE.PlaneGeometry(w, l).rotateX(-Math.PI / 2).rotateY(Math.PI).translate(0, 0.09, z); const m = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ map: t, color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -10, polygonOffsetUnits: -10 }), N); m.frustumCulled = false; m.renderOrder = 1; m.visible = false; scene.add(m); return m; };
  white = mk(6.4, 15, 7.4, 0xffdfae); red = mk(3, 3.4, -1.6, 0xff2010);
}
export function updateBeams() {
  const on = G.night > 0.2; white.visible = red.visible = on; if (!on) return; let n = 0;
  for (const v of vehicles) { if (n >= N || v.hp <= 0 || v.t.len < 1.6 || (v.mode === 'parked' && v !== player.car)) continue; const half = v.t.len / 2, k = Math.min(1, v.t.len / 3.4); M.set(v.fz * k, 0, v.fx, v.x + v.fx * half, 0, 1, 0, v.y, -v.fx * k, 0, v.fz, v.z + v.fz * half, 0, 0, 0, 1); white.setMatrixAt(n, M); M.setPosition(v.x - v.fx * half, v.y, v.z - v.fz * half); red.setMatrixAt(n, M); n++; }
  for (const m of [white, red]) { m.count = n; m.instanceMatrix.needsUpdate = true; } white.material.opacity = 1; white.material.color.set(0xffdfae).multiplyScalar(0.5 * G.night); red.material.color.set(0xff2010).multiplyScalar(0.1 * G.night);
}
