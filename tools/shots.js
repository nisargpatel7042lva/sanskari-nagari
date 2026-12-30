// Takes the same pictures of the city each time, to compare graphics before and after a change. In the browser console of `npm run dev`:
//   const s = await import('/tools/shots.js'); await s.take('before'); s.show('before'); s.show('before', 'after', 0)
const D = window.D, { THREE } = D; const wait = (ms) => new Promise((r) => setTimeout(r, ms));
export const VIEWS = [   // name, camera x y z, look at x y z, hour, rain
  ['old city, afternoon', 0, 0, 0, 0, 0, 0, 15.5, 0, [2230, 600]], ['main road, golden hour', 0, 0, 0, 0, 0, 0, 17.6, 0, [-900, 60]], ['palace', 215, 7, 1255, 388, 22, 1294, 16.5, 0], ['Sursagar, morning', 1560, 5, 640, 1690, 8, 520, 8.5, 0],
  ['street at night', 0, 0, 0, 0, 0, 0, 21, 0, [1414, 330]], ['street in the rain', 0, 0, 0, 0, 0, 0, 14, 1, [1654, 697]], ['roofs at noon', 1500, 62, 900, 1900, 0, 560, 12, 0], ['garden road, morning', 0, 0, 0, 0, 0, 0, 9, 0, [61, -379]],
];
let clock = performance.now();
export async function setup(i) {
  const [, x, y, z, tx, ty, tz, hour, rain, near] = VIEWS[i]; D.renderer.setAnimationLoop(null); D.test = true; if (D.G.state !== 'play') D.A.play(); let c = [x, y, z, tx, ty, tz];
  if (near) { const m = await import('/src/world/map.js'); const q = m.nearestRoad(near[0], near[1], { max: 300, big: 3 }); const a = m.along(q.e, q.along, {}), b = m.along(q.e, q.along + 1, {}); const dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1; const o = q.e.w * 0.22; c = [a.x + (dz / l) * o, 1.75, a.z - (dx / l) * o, a.x + (dx / l) * 30, 2.6, a.z + (dz / l) * 30]; D.teleport(c[0] - (dx / l) * 6, c[2] - (dz / l) * 6, 0, 1); } else D.teleport(c[0], c[2], 0, 1);
  D.G.hour = hour; D.sky.wantRain = D.sky.rain = rain; D.sky.fresh = true; D.cam.override = (cam) => { cam.position.set(c[0], c[1], c[2]); cam.lookAt(c[3], c[4], c[5]); cam.fov = 58; cam.updateProjectionMatrix(); };
  for (let k = 0; k < 90; k++) { D.G.hour = hour; D.world(1 / 20); } for (let k = 0; k < 12; k++) { D.G.hour = hour; D.sky.wantRain = D.sky.rain = rain; D.frame((clock += k ? 33 : 7000)); }
}
export async function time(n = 7) { const gl = D.renderer.getContext(), px = new Uint8Array(4), fin = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const l = []; for (let i = 0; i < n + 2; i++) { const t = performance.now(); D.frame((clock += 16)); fin(); if (i > 1) l.push(performance.now() - t); } l.sort((a, b) => a - b); return +l[n >> 1].toFixed(1); }
export async function take(set, only = [0, 1, 2, 3, 4, 5, 6, 7]) { const out = {}; for (const i of only) { await setup(i); D.frame((clock += 16)); const c = document.createElement('canvas'); c.width = 960; c.height = 540; c.getContext('2d').drawImage(D.renderer.domElement, 0, 0, 960, 540); localStorage.setItem(`shot-${set}-${i}`, c.toDataURL('image/jpeg', 0.86)); out[VIEWS[i][0]] = [await time(), D.renderer.info.render.calls, D.renderer.info.render.triangles]; await wait(5); } D.cam.override = null; return out; }
// show('a') = four views from the first; show('a', 'b', i) = view i before and after
export function show(a, b, i = 0) { document.querySelector('#shots')?.remove(); const d = document.createElement('div'); d.id = 'shots'; d.style.cssText = 'position:fixed;inset:0;z-index:999;background:#000;display:grid;gap:2px;grid-template-columns:1fr 1fr;align-content:center'; for (const k of b ? [`shot-${a}-${i}`, `shot-${b}-${i}`, `shot-${a}-${i + 1}`, `shot-${b}-${i + 1}`] : [0, 1, 2, 3].map((q) => `shot-${a}-${q + i}`)) { const m = document.createElement('img'); m.src = localStorage.getItem(k) ?? ''; m.style.width = '100%'; d.append(m); } document.body.append(d); }
export function close() { document.querySelector('#shots')?.remove(); }
// More places to look at: from(x, y, z, look x, y, z, hour, rain) draws one picture and leaves it on the screen
export async function from(x, y, z, tx, ty, tz, hour = 10, rain = 0, fov = 50) { VIEWS[9] = ["", x, y, z, tx, ty, tz, hour, rain]; await setup(9); D.auto = 1; D.cam.override = (c) => { c.position.set(x, y, z); c.lookAt(tx, ty, tz); c.fov = fov; c.updateProjectionMatrix(); }; for (let k = 0; k < 6; k++) { D.auto = 1; D.G.hour = hour; D.frame((clock += 16)); } return await time(); }
// The view of somebody driving: which vehicle, near which place, hour, rain
export async function drive(type, x, z, hour, rain = 0, back = 1) {
  const m = await import('/src/world/map.js'), q = m.nearestRoad(x, z, { max: 300, big: 3 }), a = m.along(q.e, q.e.len * 0.4, {}); VIEWS[9] = ['', a.x, 3, a.z, a.x + 1, 3, a.z, hour, rain]; await setup(9); D.cam.override = null; const yaw = Math.atan2(a.dx * back, a.dz * back), o = q.e.w * 0.24;
  const v = new D.Vehicle(type, a.x - Math.cos(yaw) * o, a.z + Math.sin(yaw) * o, yaw); D.teleport(v.x, v.z, yaw, 1); D.enter(v); D.cam.yaw = yaw; D.cam.snap = true; for (let k = 0; k < 40; k++) { D.G.hour = hour; D.sky.wantRain = D.sky.rain = rain; D.frame((clock += 33)); } for (let k = 0; k < 6; k++) { D.auto = 1; D.G.hour = hour; D.frame((clock += 16)); } return [await time(), D.player.car?.type ?? 'on foot'];
}
// The same view with each quality setting: quality('low') draws it and gives its time
export async function quality(n, i = 0) { D.A.quality(n); await setup(i); for (let k = 0; k < 4; k++) { D.auto = 1; D.frame((clock += 16)); } const c = document.createElement('canvas'); c.width = 960; c.height = 540; c.getContext('2d').drawImage(D.renderer.domElement, 0, 0, 960, 540); localStorage.setItem(`shot-q-${['low', 'medium', 'high'].indexOf(n)}`, c.toDataURL('image/jpeg', 0.86)); return [await time(), D.composer.renderTarget1.width, D.composer.passes.length]; }
