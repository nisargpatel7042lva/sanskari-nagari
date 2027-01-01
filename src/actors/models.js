// Vehicles, modelled in code. Front is +z, metres, origin on the road under the middle.
import { THREE, G } from '../core.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { Geo } from '../world/geo.js';
import { U, patch } from '../world/city.js';
import { image } from '../net.js'; import { lite } from '../device.js';
import { FONT, tex } from '../world/paint.js';

export let bodyMat; const cache = {}, skin = { value: null };
export const signals = { brake: { value: 0 }, siren: { value: 0 } };
// fac: roughness, metal, light (1 front, 2 back, 3 red siren, 4 blue siren, 5 amber), -
const PAINT = [70, 60, 0, 0], GLASS = [14, 40, 0, 0], RUBBER = [225, 0, 0, 0], CHROME = [50, 235, 0, 0], CLOTH = [235, 0, 0, 0], LIGHT = (k) => [40, 0, k, 0];
export function vehicleMaterials() {
  bodyMat = patch(new THREE.MeshStandardMaterial({ vertexColors: true, envMapIntensity: 1.35 }), { vertHead: 'attribute vec4 fac; attribute vec2 skin; flat varying vec4 vF; varying vec2 vSkin;', vert: 'vF = fac; vSkin = skin;', fragHead: 'flat varying vec4 vF; varying vec2 vSkin; uniform sampler2D uSkin; uniform vec3 uSkyTop, uSkyMid;', color: 'diffuseColor.rgb *= texture2D(uSkin, vSkin).rgb;', rough: 'roughnessFactor = vF.x / 255.;', emissive: `
    float shiny = 1. - smoothstep(20., 60., vF.x); if (shiny > 0.) { vec3 vd = normalize(vW - cameraPosition), wn = normalize((vec4(normal, 0.) * viewMatrix).xyz), rr = reflect(vd, wn); vec3 sk = mix(fogColor * .45, mix(uSkyMid, uSkyTop, smoothstep(.2, .9, rr.y)), smoothstep(-.02, .22, rr.y)); totalEmissiveRadiance += sk * shiny * (.05 + .6 * pow(1. - max(dot(-vd, wn), 0.), 3.)); }
    float k = floor(vF.z + .5); if (k > .5) { float bl = step(.5, fract(uTime * 2.6)); vec3 e = vec3(0.); if (k < 1.5) e = vec3(1., .9, .68) * (.12 + uNight * 2.6); else if (k < 2.5) e = vec3(1., .03, .015) * (.1 + uNight * .55); else if (k < 3.5) e = vec3(1., .05, .03) * bl * 7.; else if (k < 4.5) e = vec3(.08, .25, 1.) * (1. - bl) * 7.; else e = vec3(1., .5, .05) * .25; totalEmissiveRadiance += e; }` }, { uSkin: skin }, 'body');
  bodyMat.onBeforeCompile = ((f) => (s) => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = vF.y / 255.;'); })(bodyMat.onBeforeCompile);
}
// A smooth body from cross sections: [z, bottom, top, half width, roundness]
function loft(g, S, n = 20, colour = null) {
  const pts = []; for (const [z, y0, y1, w, r = 0.3, taper = 1] of S) { const ring = []; const cy = (y0 + y1) / 2, h = (y1 - y0) / 2; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 + Math.PI / n, e = 0.12 + r * 0.75; const c = Math.cos(a), s = Math.sin(a); const px = Math.sign(c) * Math.abs(c) ** e, py = Math.sign(s) * Math.abs(s) ** e; ring.push([px * w * (py > 0 ? 1 + (taper - 1) * py : 1), cy + py * h, z]); } pts.push(ring); }
  const geo = new THREE.BufferGeometry(), P = [], I = []; for (const r of pts) for (const p of r) P.push(...p); for (let j = 0; j + 1 < pts.length; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + ((i + 1) % n); I.push(a, b, b + n, a, b + n, a + n); }
  for (const [j, f] of [[0, 1], [pts.length - 1, 0]]) { const k = P.length / 3; const c = pts[j].reduce((m, p) => [m[0] + p[0] / n, m[1] + p[1] / n, p[2]], [0, 0, 0]); P.push(...c); for (const p of pts[j]) P.push(...p); for (let i = 0; i < n; i++) { const a = k + 1 + i, b = k + 1 + ((i + 1) % n); f ? I.push(k, b, a) : I.push(k, a, b); } }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setIndex(I); geo.computeVertexNormals(); const base = g.count; g.add(geo); if (colour) for (let i = base; i < g.count; i++) { const c = colour(g.p[i * 3], g.p[i * 3 + 1], g.p[i * 3 + 2], g.n[i * 3], g.n[i * 3 + 1], g.n[i * 3 + 2]); if (c) { g.c.splice(i * 3, 3, ...c); } } return g;
}
const set = (g, col, fac) => { g.col = typeof col === 'number' ? [col >> 16 & 255, col >> 8 & 255, col & 255] : col; g.fac = fac; return g; };
const arch = (g, x, y, z, r, w) => { set(g, 0x0b0b0c, RUBBER); const o = new THREE.CylinderGeometry(r, r, w, 18).rotateZ(Math.PI / 2); g.add(o, new THREE.Matrix4().makeTranslation(x, y, z)); };
function chhakdo(g) { // the famous Gujarati one: half motorbike, half cart
  set(g, 0xc62a22, PAINT); loft(g, [[0.55, 0.72, 0.9, 0.12, 0.6], [0.9, 0.66, 1.0, 0.17, 0.6], [1.3, 0.72, 0.98, 0.13, 0.7]], 12); set(g, 0xd0d4d8, CHROME); g.rod([0, 0.98, 1.4], [0, 0.3, 1.78], 0.05, 8); g.rod([-0.42, 1.12, 1.2], [0.42, 1.12, 1.2], 0.022, 6); g.rod([0, 0.98, 1.4], [0, 1.12, 1.2], 0.03, 6); set(g, 0x2b2b2b, CHROME); g.box(0, 0.34, 0.95, 0.3, 0.36, 0.42); set(g, 0x151515, CLOTH); g.box(0, 0.9, 0.42, 0.34, 0.1, 0.5); set(g, 0xf4f1e6, LIGHT(1)); g.cyl(0, 0.92, 1.5, 0.11, 0.1, 12);
  const C = 0x1565a8; set(g, C, PAINT); g.box(0, 0.6, -0.78, 1.5, 0.08, 2.2); for (const s of [-1, 1]) { set(g, 0xe9b21e, PAINT); g.box(s * 0.75, 0.68, -0.78, 0.05, 0.34, 2.2); set(g, 0xc62a22, PAINT); g.box(s * 0.78, 0.78, -0.78, 0.02, 0.1, 2.1); for (const z of [0.26, -0.78, -1.84]) { set(g, 0xd0d4d8, CHROME); g.rod([s * 0.75, 1, z], [s * 0.72, 2.05, z], 0.025, 6); } g.rod([s * 0.75, 1.3, 0.26], [s * 0.75, 1.3, -1.84], 0.02, 6); arch(g, s * 0.68, 0.3, -1.1, 0.34, 0.16); set(g, 0x9c1310, LIGHT(2)); g.box(s * 0.6, 0.58, -1.9, 0.14, 0.1, 0.04); set(g, 0x4a2e1c, CLOTH); g.box(s * 0.52, 0.86, -0.78, 0.34, 0.08, 2); }
  set(g, C, PAINT); g.box(0, 0.68, 0.32, 1.5, 0.34, 0.05); set(g, 0xe9b21e, CLOTH); loft(g, [[-1.95, 2.02, 2.1, 0.76, 0.3], [-0.78, 2.04, 2.22, 0.8, 0.4], [0.4, 2.02, 2.1, 0.76, 0.3]], 12);
}
// Small things added to the ready-made models: the police colours and the truck's painted back

function police(g) { set(g, 0x17357a, PAINT); for (const s of [-1, 1]) g.box(s * 0.872, 0.98, -0.1, 0.03, 0.15, 1.9); set(g, 0xb11f1f, PAINT); for (const s of [-1, 1]) g.box(s * 0.872, 0.87, -0.1, 0.03, 0.06, 1.9); set(g, 0x222222, RUBBER); g.box(0, 1.9, 0.2, 1.25, 0.06, 0.3); set(g, 0xc01515, LIGHT(3)); g.box(-0.36, 1.96, 0.2, 0.5, 0.14, 0.26); set(g, 0x1a3bd0, LIGHT(4)); g.box(0.36, 1.96, 0.2, 0.5, 0.14, 0.26); }
function truckBack(g) {
  set(g, 0x6b4426, CLOTH); g.box(0, 0.82, -0.95, 2.14, 0.12, 4.4); for (const s of [-1, 1]) { for (let i = 0; i < 4; i++) { set(g, [0xd9661f, 0x1d6fb0, 0xe9b21e, 0x2d8a4c][i], PAINT); g.box(s * 1.05, 0.94 + i * 0.28, -0.95, 0.06, 0.26, 4.4); } set(g, 0x3b2a1c, CLOTH); for (let z = -3; z <= 1.2; z += 1.05) g.box(s * 1.09, 0.84, z, 0.05, 1.25, 0.1); set(g, 0xe9b21e, PAINT); g.box(s * 1.05, 2.08, -0.95, 0.09, 0.06, 4.42); set(g, 0x9c1310, LIGHT(2)); g.box(s * 0.85, 0.7, -3.18, 0.24, 0.12, 0.05); }
  set(g, 0xd9661f, PAINT); g.box(0, 0.94, -3.13, 2.1, 1.12, 0.06); set(g, 0x1d6fb0, PAINT); g.box(0, 0.94, 1.24, 2.1, 1.5, 0.06); set(g, 0xc9a26a, CLOTH); for (let i = 0; i < 12; i++) g.box(-0.62 + (i % 3) * 0.62, 0.94 + (i / 6 | 0) * 0.42, -2.6 + (i % 6 / 1.3 | 0) * 1.0, 0.56, 0.4, 0.8, i * 0.13);
}

const REDS = [0xb3221f, 0x1f4fa3, 0xe8e6e0, 0x9aa0a6, 0x23262a, 0xc9b27a, 0x2f7d6d, 0xd9861a];
export const TYPES = {
  scooter: { cols: [0xc32222, 0x1d5fb0, 0xeceae4, 0x55585c, 0x1f8a70, 0xe07b1a], len: 1.8, wid: 0.62, h: 1.1, mass: 0.32, top: 25, power: 7.6, stop: 9.5, grip: 1.05, wb: 1.3, steer: 0.62, two: true, wheels: [[0, 0.665, 0.203], [0, -0.608, 0.206]], seats: [[0, 0.33, -0.18, 'ride'], [0, 0.4, -0.62, 'sit']], name: 'Scooty', hp: 60, sound: 1.5 },
  bike: { looks: ['bike', 'bike2'], cols: [0x15171a, 0xa01818, 0x1b3f8a, 0x4a5a2a], len: 2, wid: 0.66, h: 1.15, mass: 0.38, top: 33, power: 10.5, stop: 10.5, grip: 1.05, wb: 1.4, steer: 0.55, two: true, wheels: [[0, 0.708, 0.342], [0, -0.69, 0.342]], seats: [[0, 0.34, -0.2, 'ride'], [0, 0.4, -0.64, 'sit']], name: 'Bullet Raja', hp: 70, sound: 1.1 },
  rickshaw: { cols: [0x1f7a3a], len: 2.7, wid: 1.34, h: 1.8, mass: 0.6, top: 20, power: 7.4, stop: 8.5, grip: 0.92, wb: 1.9, steer: 0.62, wheels: [[0, 1.091, 0.215], [0.703, -0.89, 0.18], [-0.703, -0.89, 0.18]], seats: [[0, 0.17, 0.16, 'drive'], [0.3, 0.2, -0.9, 'sit'], [-0.3, 0.2, -0.9, 'sit']], name: 'Riksha', hp: 90, tippy: 1.6, sound: 1.35 },
  chhakdo: { make: chhakdo, cols: [0], len: 3.8, wid: 1.6, h: 2.1, mass: 0.85, top: 19, power: 6.6, stop: 7.8, grip: 0.86, wb: 2.8, steer: 0.55, wheels: [[0, 1.78, 0.32], [0.68, -1.1, 0.3], [-0.68, -1.1, 0.3]], seats: [[0, 0.5, 0.42, 'ride']], name: 'Chhakdo', hp: 120, tippy: 1.5, sound: 0.75 },
  hatch: { cols: REDS, len: 3.7, wid: 1.66, h: 1.5, mass: 1, top: 36, power: 9.5, stop: 12.5, grip: 1.1, wb: 2.35, steer: 0.55, wheels: axle(1.07, 0.688, 0.29, -1.288), seats: [[-0.36, 0.05, -0.15, 'drive']], name: 'Chhoti Gaadi', hp: 110, sound: 1 },
  sedan: { looks: ['sedan', 'sedan', 'ambassador'], cols: REDS, len: 4.4, wid: 1.76, h: 1.46, mass: 1.2, top: 42, power: 11, stop: 13, grip: 1.15, wb: 2.6, steer: 0.5, wheels: axle(1.438, 0.707, 0.305, -1.295), seats: [[-0.38, 0.03, -0.2, 'drive']], name: 'Papa ni Gaadi', hp: 120, sound: 0.9 },
  suv: { cols: [0xf0eeea, 0x1c1e22, 0x7b1d1d, 0x5d666b, 0xe8e6e0], len: 4.5, wid: 1.9, h: 1.85, mass: 1.7, top: 40, power: 10.5, dirt: 0.6, stop: 12, grip: 1.08, wb: 2.7, steer: 0.48, wheels: axle(1.408, 0.752, 0.34, -1.325), seats: [[-0.4, 0.28, -0.1, 'drive']], name: 'Builder ni SUV', hp: 170, sound: 0.78 },
  thar: { looks: ['jeep'], cols: [0x9c1b1b, 0x141618, 0x3f4a35, 0xd8c79a], len: 4, wid: 1.9, h: 1.85, mass: 1.5, top: 39, power: 12.5, dirt: 0.35, stop: 12, grip: 1.12, wb: 2.45, steer: 0.52, wheels: axle(1.219, 0.68, 0.405, -1.242), seats: [[-0.4, 0.33, -0.15, 'drive']], name: 'Dabangg 4x4', hp: 180, sound: 0.72 },
  police: { looks: ['jeep'], extra: police, cols: [0xf3f3f0], len: 4.2, wid: 1.82, h: 1.9, mass: 1.6, top: 39, power: 13, stop: 12.5, grip: 1.2, wb: 2.6, steer: 0.52, wheels: axle(1.219, 0.68, 0.405, -1.242), seats: [[-0.4, 0.3, -0.1, 'drive']], name: 'Police Van', hp: 190, sound: 0.8 },
  bus: { cols: [0xd2341f, 0x2f8f4e, 0x2a6fb8], len: 10.4, wid: 2.5, h: 3.05, mass: 6, top: 24, power: 5.6, stop: 7.8, grip: 0.95, wb: 6, steer: 0.5, wheels: axle(2.778, 0.95, 0.498, -2.041), seats: [[-0.7, 0.75, 4.1, 'drive']], name: 'City Bus', hp: 380, sound: 0.45 },
  tempo: { extra: truckBack, cols: [0xd9661f, 0x1d6fb0, 0x7a2f8a], len: 6.4, wid: 2.2, h: 2.5, mass: 3.6, top: 26, power: 6.2, stop: 8.2, grip: 0.95, wb: 4.2, steer: 0.48, wheels: axle(2.1, 0.88, 0.37, -1.217), seats: [[-0.5, 0.68, 2, 'drive']], name: 'Tempo', hp: 280, sound: 0.52 },
};
function axle(z, x, r, back = -z) { return [[x, z, r], [-x, z, r], [x, back, r], [-x, back, r]]; }
// Where the wheels are on looks that differ from their type
const LOOKS = { ambassador: { wheels: axle(1.444, 0.775, 0.331, -1.071) }, bike2: { wheels: [[0, 0.689, 0.311], [0, -0.632, 0.311]] } };
// Ready-made models by other people (see CREDITS.md), prepared by tools/blender/vehicles. Names are <look>_b<detail> for bodies
// and <look>_w<which>_<detail> for wheels; detail 0 is the finest and is only loaded on computers. In _fac the last number says "this takes the vehicle's colour".
const parts = {};
const read = async (url) => { const g = await new GLTFLoader().loadAsync(url); for (const m of g.scene.children) { const a = m.geometry.attributes, k = m.scale.x / 32767, p = new Float32Array(a.position.count * 3), c = new Uint8Array(a.position.count * 3); const pos = a.position, col = a.color; const get = (at, i, j) => (at.isInterleavedBufferAttribute ? at.data.array[i * at.data.stride + at.offset + j] : at.array[i * at.itemSize + j]); for (let i = 0; i < pos.count; i++) for (let j = 0; j < 3; j++) { p[i * 3 + j] = get(pos, i, j) * k; c[i * 3 + j] = get(col, i, j); }
  const few = (at, T, n) => { const o = new T(at.count * n); for (let i = 0; i < at.count; i++) for (let j = 0; j < n; j++) o[i * n + j] = get(at, i, j); return o; }; parts[m.name] = { p, c, n: few(a.normal, Int8Array, 3), f: few(a._fac, Uint8Array, 4), u: few(a.uv, Uint16Array, 2), i: m.geometry.index.array }; } };
export async function loadCars() { await Promise.all([read('./models/vehicles.glb'), image('./models/vehicles.webp').then((i) => { const t = new THREE.Texture(i); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 4; t.needsUpdate = true; skin.value = t; })]); }
// The detailed versions arrive once the game is running
export async function moreCars() { if (lite) return; await read('./models/vehicles-near.glb'); wheelShapes(0); }
function shape(name, col, extra) {
  const a = parts[name]; if (!a) return null; let { p, n, c, f, u, i } = a; c = c.slice(); const tint = new THREE.Color(col).toArray().map((v) => Math.round(v * 255)); for (let k = 0; k < c.length / 3; k++) if (f[k * 4 + 3]) for (let j = 0; j < 3; j++) c[k * 3 + j] = c[k * 3 + j] * tint[j] / 255;
  if (extra) { const g = new Geo(); extra(g, col); const e = g.build({ facade: true, uv: false }), at = e.attributes, count = p.length / 3; const join = (T, x, y) => { const o = new T(x.length + y.length); o.set(x); o.set(y, x.length); return o; }; p = join(Float32Array, p, at.position.array); n = join(Int8Array, n, at.normal.array); c = join(Uint8Array, c, at.color.array); f = join(Uint8Array, f, at.fac.array); u = join(Uint16Array, u, new Uint16Array(at.position.count * 2)); i = join(p.length > 196605 ? Uint32Array : Uint16Array, i, e.index.array.map((v) => v + count)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(n, 3, true)); g.setAttribute('color', new THREE.BufferAttribute(c, 3, true)); g.setAttribute('fac', new THREE.BufferAttribute(f, 4)); g.setAttribute('skin', new THREE.BufferAttribute(u, 2, true)); g.setIndex(new THREE.BufferAttribute(i, 1)); g.computeBoundingSphere(); return g;
}
// The same vehicle in up to three levels of detail; each is made when it is first needed
export function bodyOf(type, col, look = looksOf(type)[0]) { return cache[type + look + col] ??= { type, col, look, at: [] }; }
export function detail(b, d) { const t = TYPES[b.type], l = d < 24 && parts[`${b.look}_b0`] ? 0 : d < 70 ? 1 : 2; if (t.make) { if (!b.at[0]) { const g = new Geo(); t.make(g, b.col); b.at[0] = g.build({ facade: true, uv: false }); } return b.at[0]; } return b.at[l] ??= shape(`${b.look}_b${l}`, b.col, t.extra); }
export const looksOf = (type) => TYPES[type].looks ?? [type];

// All wheels of one shape are drawn together
const wheels = {}; const N = 160, m4 = new THREE.Matrix4(), mr = new THREE.Matrix4(), ms = new THREE.Matrix4();
function wheelShapes(l) { for (const k of Object.keys(wheels)) { const g = shape(`${k}_${l}`, 0xffffff); if (!g) continue; const s = g.boundingBox ?? (g.computeBoundingBox(), g.boundingBox); wheels[k].userData.r = s.max.y; wheels[k].geometry.dispose(); wheels[k].geometry = g; } }
export function makeWheels(scene) { for (const k of new Set(Object.keys(parts).filter((n) => /_w\d_1$/.test(n)).map((n) => n.slice(0, -2)))) { const w = wheels[k] = new THREE.InstancedMesh(new THREE.BufferGeometry(), bodyMat, N); w.frustumCulled = false; w.castShadow = w.receiveShadow = true; w.count = 0; w.visible = false; scene.add(w); } wheelShapes(1); }
export function startWheels() { for (const k in wheels) wheels[k].count = 0; } export function endWheels() { for (const k in wheels) { const w = wheels[k]; w.visible = w.count > 0; w.instanceMatrix.needsUpdate = true; } }
export function putWheels(v) {
  const t = v.t, all = (t.make ? null : LOOKS[v.look]?.wheels) ?? t.wheels; for (const [x, z, r] of all) { const look = t.make ? 'rickshaw' : v.look, w = (z <= 0 && wheels[look + '_w1']) || wheels[look + '_w0']; if (!w || w.count >= N) continue; const k = r / w.userData.r, flip = x < 0; m4.makeRotationY(z > 0 ? v.wheelTurn : 0).multiply(mr.makeRotationX(v.spin / r)); if (flip) m4.multiply(mr.makeRotationY(Math.PI)); m4.premultiply(ms.makeTranslation(x, r + (t.two ? 0 : -v.body.position.y * 0.6), z)); m4.multiply(ms.makeScale(k, k, k)).premultiply(v.root.matrixWorld); w.setMatrixAt(w.count++, m4); }
}
export function plate(text) { const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#111'; g.font = `800 40px ${FONT}`; g.textAlign = 'center'; g.fillText(text, 128, 46); return tex(c); }
