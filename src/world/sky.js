// Sky, sun, clouds, stars, light and weather for every hour of the day.
import { THREE, G, clamp, damp, lerp, smooth } from '../core.js';
import { U } from './city.js';

const K = [ // hour, top, middle, horizon, sun light colour, sun strength, sky light, fog
  [0, '#0a1230', '#152247', '#2a3560', '#8fa8e0', 0.75, 0.75, '#1d2745'], [4.8, '#081028', '#16224a', '#3a3357', '#8fa8e0', 0.7, 0.72, '#262b4c'], [5.9, '#27407c', '#7d6d9c', '#f2a477', '#ffb58a', 0.7, 0.55, '#c79a90'],
  [6.8, '#3f77bd', '#9dbbd3', '#ffd9a8', '#ffd0a0', 2.2, 0.8, '#e0c8ac'], [9, '#2f74c4', '#83b2dc', '#dfe3dc', '#fff0d8', 3.4, 1, '#cdd6d8'], [13, '#2a6cbd', '#7dafdd', '#d8e2e4', '#fff8ec', 3.8, 1.05, '#cbd8de'], [16, '#2f6cb6', '#90b4d4', '#eedcbc', '#ffe9c4', 3.4, 1, '#d9d2c2'],
  [17.6, '#3a66ae', '#c0a0ae', '#ffbf7d', '#ffb86e', 2.7, 0.8, '#e8ae86'], [18.5, '#2a3c80', '#c45a86', '#ff7d45', '#ff7e48', 1.5, 0.62, '#c97a72'], [19.2, '#14204f', '#5c3a78', '#d0587a', '#a088d0', 0.7, 0.72, '#5b4270'], [20.2, '#0b1434', '#1a2650', '#3a3a68', '#8fa8e0', 0.75, 0.76, '#222a4e'], [24, '#0a1230', '#152247', '#2a3560', '#8fa8e0', 0.75, 0.75, '#1d2745'],
].map(([h, a, b, c, d, e, f, g]) => ({ h, top: new THREE.Color(a), mid: new THREE.Color(b), low: new THREE.Color(c), sun: new THREE.Color(d), power: e, amb: f, fog: new THREE.Color(g) }));

export const sky = { rain: 0, wantRain: 0, sunDir: new THREE.Vector3(), flash: 0 };
const now = { top: new THREE.Color(), mid: new THREE.Color(), low: new THREE.Color(), sun: new THREE.Color(), fog: new THREE.Color(), power: 1, amb: 1 };
const GREY = new THREE.Color('#5d666e'); let dome, sun, hemi, pm, envScene, envDome, envRT, envAge = 99, renderer, scene, lastHour = -9;

export function makeSky(r, s, shadow = 4096) {
  renderer = r; scene = s;
  const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: { top: { value: now.top }, mid: { value: now.mid }, low: { value: now.low }, sunC: { value: now.sun }, sunD: { value: sky.sunDir }, night: U.night, time: U.time, cover: { value: 0.45 }, power: { value: 1 }, flash: { value: 0 } },
    vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 d; uniform vec3 top, mid, low, sunC, sunD; uniform float night, time, cover, power, flash;
      float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      float fbm(vec2 p){ float v = 0., a = .5; for (int i = 0; i < 5; i++) { v += a * n(p); p = p * 2.03 + 17.; a *= .5; } return v; }
      void main(){ vec3 v = normalize(d); float y = max(v.y, 0.); vec3 c = mix(low, mid, smoothstep(0., .24, y)); c = mix(c, top, smoothstep(.12, .75, y));
        float s = max(dot(v, sunD), 0.); float up = smoothstep(-.12, .05, sunD.y); c += sunC * (pow(s, 6.) * .22 + pow(s, 48.) * .4) * up; c += sunC * smoothstep(.99935, .9996, s) * 7. * smoothstep(-.03, .02, v.y) * (1. - smoothstep(.55, .9, cover)) * up;
        float moon = max(dot(v, normalize(vec3(-.4, .55, .35))), 0.); c += vec3(.9, .93, 1.) * (smoothstep(.9994, .99955, moon) * .9 + pow(moon, 90.) * .1) * night;
        vec2 g = floor(v.xz / (abs(v.y) + .35) * 420.); c += step(.9985, h(g)) * night * h(g + 3.) * smoothstep(.05, .3, v.y) * (1. - cover);
        if (v.y > .012) { vec2 q = v.xz / (v.y + .11) * 1.05 + time * .0035; float f = fbm(q); float m = smoothstep(1. - cover, 1. - cover + .32, f + .12) * smoothstep(.012, .16, v.y); float lit = clamp(f - fbm(q + sunD.xz * .16) + .45, 0., 1.);
          vec3 cl = mix(mix(mid, low, .35) * .62, low * .5 + sunC * .62 * max(power * .3, .16), lit); cl = mix(cl, vec3(.2, .23, .26) * (.35 + power * .25), smoothstep(.7, 1., cover)); c = mix(c, cl, m * .86); }
        c = mix(c, low * .8, (1. - smoothstep(-.08, 0., v.y))); c += flash * vec3(.6, .7, 1.); gl_FragColor = vec4(c, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }` });
  dome = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), mat); dome.frustumCulled = false; dome.renderOrder = -100; scene.add(dome);
  sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = shadow > 0; sun.shadow.mapSize.set(shadow || 512, shadow || 512); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.06; scene.add(sun, sun.target);
  hemi = new THREE.HemisphereLight(0xffffff, 0x8a7455, 1); scene.add(hemi); scene.fog = new THREE.FogExp2(0xffffff, 0.0008);
  pm = new THREE.PMREMGenerator(renderer); envScene = new THREE.Scene(); envDome = new THREE.Mesh(dome.geometry, mat.clone()); envDome.material.uniforms = { ...mat.uniforms, flash: { value: 0 } }; envScene.add(envDome); sky.sun = sun; sky.dome = dome;
}

const tmp = new THREE.Vector3(), right = new THREE.Vector3(), up2 = new THREE.Vector3();
export function updateSky(dt, focus, haze = 1, size = 120) {
  const h = ((G.hour % 24) + 24) % 24; let i = 0; while (K[i + 1].h <= h) i++; const a = K[i], b = K[i + 1], t = (h - a.h) / (b.h - a.h); for (const k of ['top', 'mid', 'low', 'sun', 'fog']) now[k].lerpColors(a[k], b[k], t); now.power = lerp(a.power, b.power, t); now.amb = lerp(a.amb, b.amb, t);
  sky.rain = damp(sky.rain, sky.wantRain, 0.5, dt); const w = sky.rain; const g = (0.3 + now.amb) * 0.75; tmp.set(GREY.r * g, GREY.g * g, GREY.b * g); for (const k of ['top', 'mid', 'low', 'fog']) { now[k].r = lerp(now[k].r, tmp.x, w * 0.85); now[k].g = lerp(now[k].g, tmp.y, w * 0.85); now[k].b = lerp(now[k].b, tmp.z, w * 0.85); } now.power *= 1 - w * 0.72;
  G.night = smooth(18.3, 19.4, h) + 1 - smooth(5.3, 6.4, h); G.night = Math.max(clamp(G.night), w * 0.4); U.wet.value = w;
  const ang = ((h - 6) / 12.6) * Math.PI; if (h > 5.6 && h < 18.9) sky.sunDir.set(Math.cos(ang), Math.max(0.045, Math.sin(ang) * 0.92), 0.42).normalize(); else sky.sunDir.set(-0.4, 0.55, 0.35).normalize();
  if (w > 0.8 && Math.random() < dt * 0.08) sky.flash = 1; sky.flash = Math.max(0, sky.flash - dt * 3.2); const fl = sky.flash > 0.5 ? sky.flash : sky.flash * 0.3;
  const u = dome.material.uniforms; u.cover.value = lerp(0.42, 1.05, w); u.power.value = now.power; u.flash.value = fl * 0.6;
  sun.color.copy(now.sun); sun.intensity = now.power * 1.05; hemi.color.copy(now.mid).lerp(now.low, 0.3); hemi.groundColor.set(0x7d6a50).multiplyScalar(0.4 + now.amb * 0.5); hemi.intensity = now.amb * 0.95 + fl * 5;
  scene.fog.color.copy(now.fog); scene.fog.density = 0.00085 * haze * (1 + w * 1.5); scene.background = null;
  // The shadow box follows the player in whole texels, so that edges do not swim
  const c = sun.shadow.camera; if (c.right !== size) { c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 700; c.updateProjectionMatrix(); }
  const tx = (size * 2) / sun.shadow.mapSize.x; right.set(sky.sunDir.z, 0, -sky.sunDir.x).normalize(); up2.crossVectors(sky.sunDir, right); const p = focus.dot(right), q = focus.dot(up2); tmp.copy(focus).addScaledVector(right, Math.round(p / tx) * tx - p).addScaledVector(up2, Math.round(q / tx) * tx - q); sun.target.position.copy(tmp); sun.position.copy(tmp).addScaledVector(sky.sunDir, 320); sun.target.updateMatrixWorld();
  envAge += dt; if (envAge > 6 && (Math.abs(h - lastHour) > 0.12 || Math.abs((sky.envRain ?? 0) - w) > 0.15)) { envAge = 0; lastHour = h; sky.envRain = w; const old = envRT; envRT = pm.fromScene(envScene, 0, 1, 50); scene.environment = envRT.texture; old?.dispose(); }
  scene.environmentIntensity = 0.75;
}

// Rain: streaks which stay around the camera
let rain;
export function updateRain(dt, cam) {
  if (!rain) { const n = 5000, p = new Float32Array(n * 6), s = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const x = (Math.random() - 0.5) * 50, y = Math.random() * 26, z = (Math.random() - 0.5) * 50; p.set([x, y, z, x, y, z], i * 6); s[i * 2 + 1] = 1; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('end', new THREE.BufferAttribute(s, 1));
    rain = new THREE.LineSegments(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, c: { value: new THREE.Vector3() }, a: { value: 0 } }, vertexShader: 'attribute float end; uniform float t; uniform vec3 c; void main(){ vec3 p = position; p.y = mod(p.y - t * 21. - c.y, 26.); p.xz = mod(p.xz - c.xz, 50.) - 25.; p += vec3(c.x, c.y - 9., c.z); p.y += end * .75; p.x += end * .1; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', fragmentShader: 'uniform float a; void main(){ gl_FragColor = vec4(.75, .82, .9, .3 * a); }' })); rain.frustumCulled = false; rain.renderOrder = 5; scene.add(rain); }
  rain.visible = sky.rain > 0.05; rain.material.uniforms.t.value = G.time; rain.material.uniforms.c.value.copy(cam); rain.material.uniforms.a.value = sky.rain;
}
