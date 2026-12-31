// Sky, sun, clouds, stars, light and weather for every hour of the day.
import { lite } from '../device.js'; import { THREE, G, clamp, damp, lerp, smooth } from '../core.js';
import { U } from './city.js'; import { air } from './air.js';

const K = [ // hour, top, middle, horizon, sun light colour, sun strength, sky light, fog
  [0, '#0b1328', '#18223c', '#3a3a48', '#9fb2dc', 0.6, 0.72, '#2a2c38'], [4.8, '#0a1226', '#18223e', '#3b3744', '#9fb2dc', 0.55, 0.7, '#2c2d3a'], [5.9, '#2b4680', '#7f80a0', '#eeaa80', '#ffb58a', 0.7, 0.55, '#a8938f'],
  [6.8, '#3b74bd', '#94b6d4', '#ffdcb0', '#ffc890', 2.3, 0.72, '#cdbfaf'], [9, '#2a6cc0', '#74a8dc', '#cfdde4', '#ffeccf', 3.4, 0.95, '#a9bccb'], [13, '#2262b8', '#6ea4dc', '#c6d8e4', '#fff6e6', 3.9, 1, '#a6bccd'], [16, '#2a66b4', '#80add6', '#e4d9c4', '#ffe2b4', 3.5, 0.95, '#bcbcb6'],
  [17.5, '#33609f', '#94a5b8', '#ffcb8c', '#ffb465', 3.1, 0.78, '#c9ab8c'], [18.4, '#2b4684', '#a07488', '#ff914f', '#ff8846', 1.9, 0.6, '#a87d70'], [19.1, '#152450', '#544470', '#d97a6c', '#b39ac0', 0.6, 0.66, '#55465c'], [20.1, '#0c1430', '#1c2645', '#463f4c', '#9fb2dc', 0.6, 0.72, '#2e2e3b'], [24, '#0b1328', '#18223c', '#3a3a48', '#9fb2dc', 0.6, 0.72, '#2a2c38'],
].map(([h, a, b, c, d, e, f, g]) => ({ h, top: new THREE.Color(a), mid: new THREE.Color(b), low: new THREE.Color(c), sun: new THREE.Color(d), power: e, amb: f, fog: new THREE.Color(g) }));

export const sky = { rain: 0, wantRain: 0, sunDir: new THREE.Vector3(), flash: 0 };
const now = { top: new THREE.Color(), mid: new THREE.Color(), low: new THREE.Color(), sun: new THREE.Color(), fog: new THREE.Color(), power: 1, amb: 1 };
const GREY = new THREE.Color('#5d666e'); let dome, sun, hemi, pm, envScene, envDome, envRT, envAge = 99, renderer, scene, lastHour = -9;

export function makeSky(r, s, shadow = 4096) {
  renderer = r; scene = s;
  const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { top: { value: now.top }, mid: { value: now.mid }, low: { value: now.low }, sunC: { value: now.sun }, fogC: { value: now.fog }, sunD: { value: sky.sunDir }, night: U.night, time: U.time, cover: { value: 0.45 }, power: { value: 1 }, flash: { value: 0 }, land: { value: 0 } },
    vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 d; uniform vec3 top, mid, low, sunC, sunD, fogC; uniform float night, time, cover, power, flash, land;
      float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      float fbm(vec2 p){ float v = 0., a = .5; for (int i = 0; i < 5; i++) { v += a * n(p); p = p * 2.03 + 17.; a *= .5; } return v; }
      void main(){ vec3 v = normalize(d); float y = max(v.y, 0.); vec3 c = mix(low, mid, smoothstep(0., .26, y)); c = mix(c, top, smoothstep(.1, .8, y));
        float s = max(dot(v, sunD), 0.), up = smoothstep(-.12, .05, sunD.y), day = up * (1. - night), clear = 1. - smoothstep(.55, .9, cover); c += sunC * (pow(s, 6.) * .2 + pow(s, 40.) * .32) * day * mix(.25, 1., clear); c += sunC * smoothstep(.99955, .9998, s) * 16. * smoothstep(-.03, .02, v.y) * clear * day;
        vec3 md = normalize(vec3(-.4, .55, .35)); float moon = max(dot(v, md), 0.); vec2 mq = (v - md * moon).xz * 60.; c += vec3(.95, .95, .9) * (smoothstep(.99962, .99972, moon) * (.75 + .45 * n(mq * 1.7)) * 1.6 + pow(moon, 600.) * .16 + pow(moon, 40.) * .035) * night * clear;
        vec2 g = v.xz / (abs(v.y) + .35) * 260.; vec2 gi = floor(g), gf = fract(g) - .5; float st = step(.9965, h(gi)); c += st * smoothstep(.42, .05, length(gf)) * night * (.35 + h(gi + 3.)) * smoothstep(.06, .35, v.y) * clear * .9;
        if (v.y > .012) { vec2 q = v.xz / (v.y + .13) * .95 + time * .0032; q += (vec2(n(q * 1.3), n(q * 1.3 + 9.)) - .5) * .5; float f = fbm(q); float th = 1. - cover; float m = smoothstep(th, th + .2, f + .1) * smoothstep(.012, .15, v.y); float thick = smoothstep(th + .06, th + .42, f + .1); float lit = clamp((f - fbm(q + sunD.xz * .13)) * 2.4 + .55, 0., 1.);
          vec3 dark = mix(mid, low, .35) * mix(.78, .6, thick), bright = low * .42 + sunC * max(power * .25, .1) * mix(1., .55, night); vec3 cl = mix(dark, bright, lit * (1. - thick * .45)); cl += sunC * pow(s, 10.) * (1. - thick) * 1.1 * day;
          cl = mix(cl, vec3(.2, .23, .26) * (.35 + power * .25) * (.7 + f * .6), smoothstep(.7, 1., cover)); c = mix(c, cl, m * .92);
          float ci = smoothstep(.5, .85, fbm(vec2(q.x * .35 + q.y * .1, q.y * 1.5) + 40.)); c = mix(c, low * .5 + sunC * max(power * .16, .06), ci * .26 * smoothstep(.1, .5, v.y) * clear * (1. - m)); }
        vec3 hz = fogC + sunC * (pow(s, 5.) * .2 + pow(s, 32.) * .28) * day * clear; c = mix(c, hz, exp(-max(v.y, 0.) * 26.) * .92); 
        if (land > .5) { float a = atan(v.z, v.x) * 7.; float roof = .1 + .13 * h(vec2(floor(a), 1.)) + .05 * h(vec2(floor(a * 2.7), 5.)); vec3 lit = mid * .3 + sunC * power * .1; vec3 wall = lit * mix(vec3(.55, .48, .4), vec3(.8, .74, .64), h(vec2(floor(a), 9.))) + vec3(1., .7, .4) * night * .22 * step(.6, h(vec2(floor(a * 6.), floor(v.y * 40.)))); c = mix(wall, c, smoothstep(roof, roof + .02, v.y)); c = mix(lit * vec3(.42, .37, .31), c, smoothstep(-.04, -.01, v.y)); }
        c += flash * vec3(.6, .7, 1.); gl_FragColor = vec4(c, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }` });
  dome = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), mat); dome.frustumCulled = false; dome.renderOrder = 100; scene.add(dome);
  sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = shadow > 0; sun.shadow.mapSize.set(shadow || 512, shadow || 512); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.06; scene.add(sun, sun.target);
  hemi = new THREE.HemisphereLight(0xffffff, 0x8a7455, 1); scene.add(hemi); scene.fog = new THREE.FogExp2(0xffffff, 0.0008);
  pm = new THREE.PMREMGenerator(renderer); envScene = new THREE.Scene(); envDome = new THREE.Mesh(dome.geometry, mat.clone()); envDome.material.uniforms = { ...mat.uniforms, flash: { value: 0 }, land: { value: 1 } }; envScene.add(envDome); sky.sun = sun; sky.dome = dome;
}

const tmpC = new THREE.Color(), tmp = new THREE.Vector3(), right = new THREE.Vector3(), up2 = new THREE.Vector3();
export function updateSky(dt, focus, haze = 1, size = 120) {
  const h = ((G.hour % 24) + 24) % 24; let i = 0; while (K[i + 1].h <= h) i++; const a = K[i], b = K[i + 1], t = (h - a.h) / (b.h - a.h); for (const k of ['top', 'mid', 'low', 'sun', 'fog']) now[k].lerpColors(a[k], b[k], t); now.power = lerp(a.power, b.power, t); now.amb = lerp(a.amb, b.amb, t);
  sky.rain = damp(sky.rain, sky.wantRain, 0.5, dt); const w = sky.rain; const g = (0.3 + now.amb) * 0.75; tmp.set(GREY.r * g, GREY.g * g, GREY.b * g); for (const k of ['top', 'mid', 'low', 'fog']) { now[k].r = lerp(now[k].r, tmp.x, w * 0.85); now[k].g = lerp(now[k].g, tmp.y, w * 0.85); now[k].b = lerp(now[k].b, tmp.z, w * 0.85); } now.power *= 1 - w * 0.72;
  G.night = smooth(18.3, 19.4, h) + 1 - smooth(5.3, 6.4, h); G.night = Math.max(clamp(G.night), w * 0.4); U.wet.value = w;
  const ang = ((h - 6) / 12.6) * Math.PI; if (h > 5.6 && h < 18.9) sky.sunDir.set(Math.cos(ang), Math.max(0.045, Math.sin(ang) * 0.92), 0.42).normalize(); else sky.sunDir.set(-0.4, 0.55, 0.35).normalize();
  if (w > 0.8 && Math.random() < dt * 0.08) sky.flash = 1; sky.flash = Math.max(0, sky.flash - dt * 3.2); const fl = sky.flash > 0.5 ? sky.flash : sky.flash * 0.3;
  const u = dome.material.uniforms; u.cover.value = lerp(0.42, 1.05, w); u.power.value = now.power; u.flash.value = fl * 0.6;
  sun.color.copy(now.sun); sun.intensity = now.power * lerp(1.42, 0.8, G.night); hemi.color.copy(now.mid).lerp(now.low, 0.4); const gy = (hemi.color.r + hemi.color.g + hemi.color.b) / 3; hemi.color.lerp(tmpC.setRGB(gy, gy, gy), 0.45); hemi.groundColor.set(0x7d6a50).multiplyScalar(0.4 + now.amb * 0.5); hemi.intensity = now.amb * lerp(0.92, 0.8, G.night) + fl * 5;
  scene.fog.color.copy(now.fog); scene.fog.density = haze * (1 + w * 1.2); const up = smooth(-0.12, 0.05, sky.sunDir.y) * (1 - w) * (now.power > 1 ? 1 : now.power * 0.6); air.uSunDir.value.copy(sky.sunDir); air.uSkyTop.value.copy(now.top); air.uSkyMid.value.copy(now.mid); air.uSunGlow.value.copy(now.sun).multiplyScalar(up * (1 - G.night * 0.9)); air.uAir.value.set(0.00032, 0.00062 + 0.0004 * smooth(0.55, 0.05, sky.sunDir.y), 42); scene.background = null;
  // The shadow box follows the player in whole texels, so that edges do not swim
  const c = sun.shadow.camera; if (c.right !== size) { c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 700; c.updateProjectionMatrix(); }
  const tx = (size * 2) / sun.shadow.mapSize.x; right.set(sky.sunDir.z, 0, -sky.sunDir.x).normalize(); up2.crossVectors(sky.sunDir, right); const p = focus.dot(right), q = focus.dot(up2); tmp.copy(focus).addScaledVector(right, Math.round(p / tx) * tx - p).addScaledVector(up2, Math.round(q / tx) * tx - q); sun.target.position.copy(tmp); sun.position.copy(tmp).addScaledVector(sky.sunDir, 320); sun.target.updateMatrixWorld();
  envAge += dt; if (sky.fresh || Math.abs(h - lastHour) > (lite ? 1 : 0.6) || envAge > 6 && (Math.abs(h - lastHour) > (lite ? 0.45 : 0.12) || Math.abs((sky.envRain ?? 0) - w) > 0.15)) { envAge = 0; sky.fresh = false; lastHour = h; sky.envRain = w; const old = envRT; envRT = pm.fromScene(envScene, 0, 1, 50); scene.environment = envRT.texture; old?.dispose(); }
  scene.environmentIntensity = lerp(0.95, 0.85, G.night);
}

// Rain: streaks which stay around the camera
let rain;
export function updateRain(dt, cam) {
  if (!rain) { const n = 5000, p = new Float32Array(n * 6), s = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const x = (Math.random() - 0.5) * 50, y = Math.random() * 26, z = (Math.random() - 0.5) * 50; p.set([x, y, z, x, y, z], i * 6); s[i * 2 + 1] = 1; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('end', new THREE.BufferAttribute(s, 1));
    rain = new THREE.LineSegments(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, c: { value: new THREE.Vector3() }, a: { value: 0 } }, vertexShader: 'attribute float end; uniform float t; uniform vec3 c; void main(){ vec3 p = position; p.y = mod(p.y - t * 21. - c.y, 26.); p.xz = mod(p.xz - c.xz, 50.) - 25.; p += vec3(c.x, c.y - 9., c.z); p.y += end * .75; p.x += end * .1; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', fragmentShader: 'uniform float a; void main(){ gl_FragColor = vec4(.75, .82, .9, .16 * a); }' })); rain.frustumCulled = false; rain.renderOrder = 5; scene.add(rain); }
  rain.visible = sky.rain > 0.05; rain.material.uniforms.t.value = G.time; rain.material.uniforms.c.value.copy(cam); rain.material.uniforms.a.value = sky.rain;
}
