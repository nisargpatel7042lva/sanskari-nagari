// Draws Vadodara: buildings, ground, water, roads, flyovers, trees and street furniture, tile by tile.
import { lite } from '../device.js'; import { image } from '../net.js'; import { THREE, G, clamp, d2, lerp, rng, smooth } from '../core.js';
import { FLOOR, TILE, along, map, terrain, tile } from './map.js';
import { LAY, facades, glow, hoardings, leaves, noise, signs } from './paint.js';
import { buildBridges, drawCut, drawDeck, drawMedians, drawPiers, drawRiver, lowPart, prepareBridges, underRoof } from './bridges.js';
import { Blank, Geo } from './geo.js'; import { air, breathe, lampMapDone, shine, startLampMap } from './air.js';

export const U = { night: { value: 0 }, lights: { value: 0 }, time: { value: 0 }, wet: { value: 0 }, noise: { value: null }, wind: { value: 0.5 } };
export const mats = {}; export const city = { group: new THREE.Group(), tiles: [], water: null };
const load = (n, srgb = true) => { const t = new THREE.Texture(); image(`./tex/${n}.webp`).then((i) => { t.image = i; t.needsUpdate = true; }, (e) => console.error(`No texture ${n}`, e)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = lite ? 2 : 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };

// Adds code to a standard material.
export function patch(m, { vertHead = '', vert = '', fragHead = '', color = '', rough = '', emissive = '', normal = '' }, uniforms = {}, key = '') {
  m.onBeforeCompile = (s) => {
    breathe(s); Object.assign(s.uniforms, { uNight: U.lights, uTime: U.time, uWet: U.wet, uNoise: U.noise, uWind: U.wind }, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform float uTime; uniform float uWind;\n${vertHead}`).replace('#include <project_vertex>', `vec4 wq = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n wq = instanceMatrix * wq;\n#endif\n vW = (modelMatrix * wq).xyz;\n${vert}\n#include <project_vertex>`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform float uNight; uniform float uWet; uniform float uTime; uniform sampler2D uNoise;\nfloat vAirLen; float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }\n${fragHead}`)
      .replace('#include <map_fragment>', `vAirLen = distance(cameraPosition, vW);\n${m.userData.keepMap ? '#include <map_fragment>' : ''}\n${color}`).replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${rough}`).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${normal}`).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${emissive}`);
  };
  m.customProgramCacheKey = () => key; return m;
}

export function materials(small) {
  U.noise.value = noise(); startLampMap(map.world);
  const bump = load('asphalt_n', false); const fac = facades(small ? 512 : 1024);
  mats.building = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, envMapIntensity: 0.8 }), {
    vertHead: 'attribute vec4 fac; flat varying vec4 vF; varying vec2 vB; varying vec3 vWn;', vert: 'vF = fac; vB = uv; vWn = normal;',
    fragHead: 'uniform highp sampler2DArray uFac; uniform sampler2D uPlaster, uBump; flat varying vec4 vF; varying vec2 vB; varying vec3 vWn; vec2 gBump = vec2(0.); float gGlass = 0.; float gLit = 0.; vec3 gGlow = vec3(0.);',
    color: `
      vec3 wn = texture2D(uNoise, vW.xz * .02 + vW.y * .013).rgb; float grime = texture2D(uNoise, vec2(vW.x + vW.z, vW.y) * .035).r;
      if (vF.w > .5) {
        vec2 q = vB; vec2 cell = floor(q); vec2 f = fract(q); float seed = vF.z; float r1 = h21(cell + seed * 1.7); vec2 pickd = vec2(floor(r1 * 2.), floor(fract(r1 * 9.7) * 2.));
        float lay = cell.y < .5 ? vF.y : vF.x; if (cell.y >= vF.w - .01) lay = 15.; if (lay == vF.x && lay < 14. && h21(cell.xx + seed) < .1) lay = 15.;
        vec4 t = textureGrad(uFac, vec3((pickd + vec2(clamp(f.x, .004, .996), 1. - clamp(f.y, .004, .996))) * .5, lay), dFdx(q) * .5, -dFdy(q) * .5);
        ${lite ? '' : 'if (vAirLen < 70.) '}${lite ? 'if (false) ' : ''}{ vec3 b0 = vec3((pickd + vec2(clamp(f.x, .012, .988), 1. - clamp(f.y, .012, .988))) * .5, lay); const vec3 L = vec3(.33); float tx1 = dot(textureLod(uFac, b0 + vec3(.004, 0., 0.), 1.).rgb, L), tx0 = dot(textureLod(uFac, b0 - vec3(.004, 0., 0.), 1.).rgb, L), ty1 = dot(textureLod(uFac, b0 - vec3(0., .004, 0.), 1.).rgb, L), ty0 = dot(textureLod(uFac, b0 + vec3(0., .004, 0.), 1.).rgb, L); gBump = vec2(tx0 - tx1, ty0 - ty1) * smoothstep(70., 35., vAirLen); }
        float tint = smoothstep(.7, .97, t.a); vec3 wall = diffuseColor.rgb * t.rgb * 1.12; diffuseColor.rgb = mix(t.rgb, wall, tint);
        gGlass = 1. - smoothstep(.06, .32, t.a); float lamp = smoothstep(.38, .42, h21(cell * 1.31 + seed * 3.1)); float shop = (1. - smoothstep(.05, .16, abs(t.a - .33))) ;
        gLit = gGlass * lamp * .8 + shop * step(cell.y, .5) * step(.25, h21(cell + 7. + seed)); gGlow = mix(vec3(1., .72, .38), vec3(.75, .9, 1.), step(.72, h21(cell + seed * 5.3)));
        if (cell.y < .5) gGlow = mix(gGlow, t.rgb * 1.7, shop);
        float streak = smoothstep(.45, .8, texture2D(uNoise, vec2((vW.x + vW.z) * .22, vW.y * .012)).r); diffuseColor.rgb *= 1. - .26 * streak * tint; diffuseColor.rgb *= mix(vec3(.66, .6, .54), vec3(1.), smoothstep(0., 1.9, vW.y + (grime - .5) * 1.6)); gBump *= 1. - gGlass;
        if (gGlass > .5) { vec2 g2 = fract(f * vec2(2., 1.)); diffuseColor.rgb *= .8 + .9 * h21(cell + floor(f * 2.) + seed); } }
      vec2 wu = abs(vWn.y) > .6 ? vW.xz : vec2(vW.x * vWn.z - vW.z * vWn.x, vW.y); vec3 pl = texture2D(uPlaster, wu * .19).rgb; diffuseColor.rgb *= mix(vec3(1.), pl * 2.75, .75 * (1. - gGlass)); diffuseColor.rgb *= mix(.82, 1.1, grime);`,
    normal: lite ? '' : 'if (vAirLen < 90.) { vec3 ax = normalize(vec3(vWn.z, 0., -vWn.x) + vec3(1e-4, 0., 0.)); vec2 mb = (texture2D(uBump, wu * .42).xy * 2. - 1.) * .55 * (1. - gGlass) * smoothstep(90., 25., vAirLen); vec2 bb = gBump * 1.5 + mb; vec3 wnrm = abs(vWn.y) > .6 ? vWn + vec3(mb.x, 0., mb.y) : vWn + ax * bb.x + vec3(0., bb.y, 0.); normal = normalize((viewMatrix * vec4(wnrm, 0.)).xyz); }',
    rough: 'roughnessFactor = mix(roughnessFactor, .07, gGlass); roughnessFactor = mix(roughnessFactor, .45, uWet * .5);',
    emissive: 'totalEmissiveRadiance += gGlow * gLit * uNight * 1.5;',
  }, { uFac: { value: fac }, uPlaster: { value: load('plaster') }, uBump: { value: bump } }, 'building');
  mats.sign = patch(new THREE.MeshStandardMaterial({ map: signs(), roughness: 0.6 }), { color: '', emissive: 'totalEmissiveRadiance += diffuseColor.rgb * uNight * .85;' }, {}, 'sign'); mats.sign.userData.keepMap = true;
  mats.hoarding = patch(new THREE.MeshStandardMaterial({ map: hoardings(), roughness: 0.6 }), { emissive: 'totalEmissiveRadiance += diffuseColor.rgb * uNight * .7;' }, {}, 'sign'); mats.hoarding.userData.keepMap = true;

  const mask = new THREE.Texture(map.groundImage); mask.flipY = false; mask.needsUpdate = true; mask.minFilter = THREE.LinearFilter; mask.generateMipmaps = false;
  const [x0, z0, x1, z1] = map.world; const tx = { uMask: { value: mask }, uDirt: { value: load('dirt') }, uGrass: { value: load('grass') }, uMud: { value: load('mud') }, uPave: { value: load('pave') }, uBump: { value: bump }, uWorld: { value: new THREE.Vector4(x0, z0, x1 - x0, z1 - z0) } };
  mats.ground = patch(new THREE.MeshStandardMaterial({ roughness: 0.96, envMapIntensity: 0.5 }), {
    fragHead: 'uniform sampler2D uMask, uDirt, uGrass, uMud, uPave, uBump; uniform vec4 uWorld; float gSoft = 0.;',
    color: `
      vec2 mu = (vW.xz - uWorld.xy) / uWorld.zw; vec3 mk = texture2D(uMask, mu).rgb; if (mu.x < 0. || mu.y < 0. || mu.x > 1. || mu.y > 1.) mk = vec3(.35, 0., 0.);
      float n1 = texture2D(uNoise, vW.xz * .011).r, n2 = texture2D(uNoise, vW.xz * .13).r, n3 = texture2D(uNoise, vW.xz * .0023).r;
      vec3 dirt = mix(texture2D(uDirt, vW.xz * .23).rgb, texture2D(uDirt, vW.xz * .061).rgb, .45) * vec3(1.0, .96, .9); vec3 pave = texture2D(uPave, vW.xz * .3).rgb * vec3(.92, .9, .86);
      vec3 gr = mix(texture2D(uGrass, vW.xz * .3).rgb, texture2D(uGrass, vW.xz * .083).rgb, .5); gr = gr.ggg * mix(vec3(.5, .74, .2), vec3(.78, .8, .3), n1) * 1.25;
      float g = smoothstep(.36, .62, mk.r * .95 + (n2 - .5) * .75 + (n1 - .5) * 1.1 + .27); vec3 c = mix(dirt, pave, smoothstep(.5, .58, n3 + (n2 - .5) * .2) * (1. - g) * .75); c = mix(c, gr, g);
      float sport = step(.55, mk.b) * step(mk.b, .7); c = mix(c, mix(dirt * 1.08, gr, .55), sport * .8);
      float bank = smoothstep(-.4, -3.4, vW.y); c = mix(c, texture2D(uMud, vW.xz * .16).rgb * vec3(.72, .68, .56), bank * .85); c *= mix(1., .42, smoothstep(-3.6, -5.2, vW.y));
      float dl = texture2D(uDirt, vW.xz * .9).g; c *= mix(1., mix(.72, 1.22, smoothstep(.25, .7, dl)), smoothstep(40., 6., vAirLen) * (1. - g * .5)); c = mix(c, c * vec3(.8, .74, .66), smoothstep(.55, .72, texture2D(uNoise, vW.xz * .037 + .4).r) * .6); gSoft = g; diffuseColor.rgb = c * mix(.82, 1.12, n1); diffuseColor.rgb *= 1. - uWet * .35;`,
    normal: lite ? '' : 'if (vAirLen < 60.) { vec2 b = (texture2D(uBump, vW.xz * .37).xy * 2. - 1.) * .5 + (vec2(texture2D(uNoise, vW.xz * .31).r, texture2D(uNoise, vW.zx * .31 + .5).r) - .5) * .55; normal = normalize((viewMatrix * vec4(b.x * smoothstep(60., 15., vAirLen), 1., b.y * smoothstep(60., 15., vAirLen), 0.)).xyz); }',
    rough: 'roughnessFactor = mix(.97, .35, uWet * smoothstep(.45, .6, texture2D(uNoise, vW.xz * .05).r));',
  }, tx, 'ground');

  const asphalt = { uAsphalt: { value: load('asphalt') }, uBump: { value: bump } };
  const roadColor = `
      float n1 = texture2D(uNoise, vW.xz * .021).r, n2 = texture2D(uNoise, vW.xz * .17).r; vec3 a = mix(texture2D(uAsphalt, vW.xz * .16).rgb, texture2D(uAsphalt, vW.xz * .047).rgb, .4) * .84;
      a *= mix(.72, 1.2, n1); float patchy = smoothstep(.62, .66, texture2D(uNoise, vW.xz * .043 + .3).r); a = mix(a, a * .62, patchy); float edge = min(vR.x, 1. - vR.x) * vR.y; float dust = smoothstep(1.15, .05, edge + (n2 - .5) * 1.7); float n4 = texture2D(uNoise, vW.xz * .61).r;
      vec2 pc = floor(vec2(vR.x * max(1., floor(vR.y / 2.2)), dot(vW.xz, vec2(.13, .11)))); float mend = step(.93, h21(pc)); a = mix(a, vec3(dot(a, vec3(.33))) * .55, mend * .8);
      a = mix(a, vec3(.40, .335, .25) * mix(.8, 1.15, n4), dust * .62); float track = smoothstep(.25, .0, abs(fract(vR.x * max(1., floor(vR.y / 3.4)) * 2.) - .5)); a *= mix(1., .78, track * .75); float oil = smoothstep(.74, .8, texture2D(uNoise, vW.xz * .29 + .7).r); a *= 1. - oil * .45; gPol = track * .5 + mend * .3 + oil * .6; diffuseColor.rgb = a * (1. - uWet * .45);`;
  const wetRoad = 'float pud = smoothstep(.47, .6, texture2D(uNoise, vW.xz * .035).r); roughnessFactor = mix(.94 - gPol * .22, mix(.36, .15, pud), uWet); gPud = pud * uWet;';
  const roadBump = lite ? '' : 'if (vAirLen < 55. && gUp > .5) { vec2 b = (texture2D(uBump, vW.xz * .31).xy * 2. - 1.) * 1.1 * smoothstep(55., 12., vAirLen) * (1. - gPud); normal = normalize(normal + (viewMatrix * vec4(b.x, 0., b.y, 0.)).xyz); }';
  const wetLamps = 'if (uWet * uNight > .02) { vec3 vd = normalize(vW - cameraPosition), nn = normalize(vec3((texture2D(uNoise, vW.xz * .7).r - .5) * .1 * (1.4 - gPud), 1., (texture2D(uNoise, vW.zx * .7).r - .5) * .1)); vec3 rr = reflect(vd, nn); vec2 hit = vW.xz + rr.xz * (6.6 / max(rr.y, .04)); float gl = texture2D(uLampMap, (hit - uLampBox.xy) / uLampBox.zw).r; totalEmissiveRadiance += vec3(1., .72, .4) * pow(gl, 4.) * uNight * uNight * uWet * (.4 + 1.5 * gPud) * pow(1. - max(rr.y, 0.), 3.); }';
  const flat = { transparent: false, depthWrite: false, polygonOffset: true };
  const road = (o, key) => patch(new THREE.MeshStandardMaterial({ roughness: 0.92, envMapIntensity: 0.7, ...o }), { vertHead: 'varying vec2 vR;', vert: 'vR = uv;', fragHead: 'uniform sampler2D uAsphalt, uBump; varying vec2 vR; float gPol = 0., gPud = 0., gUp = 1.;', color: roadColor, rough: wetRoad, normal: roadBump, emissive: wetLamps }, asphalt, key);
  mats.road = road({ ...flat, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }, 'road'); mats.deck = road({}, 'road');
  mats.foot = patch(new THREE.MeshStandardMaterial({ roughness: 0.9, ...flat, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), { vertHead: 'varying vec2 vR; varying vec2 vS; attribute vec2 kerb;', vert: 'vR = uv; vS = kerb;', fragHead: 'uniform sampler2D uPave, uBump; varying vec2 vR; varying vec2 vS;', color: `
      float w = vR.y; float e = min(vR.x, 1. - vR.x) * w; vec3 p = texture2D(uPave, vW.xz * .42).rgb * vec3(.98, .92, .86); float n = texture2D(uNoise, vW.xz * .09).r; p = mix(p, vec3(.5, .42, .31), smoothstep(.45, .7, n + smoothstep(.7, 0., e) * .35));
      float k = smoothstep(2.12, 2.2, e) * vS.y; vec3 kb = mix(vec3(.07), vec3(.86, .63, .08), step(.5, fract(vS.x / 2.4))); p = mix(p, kb * mix(.6, 1., n), k); diffuseColor.rgb = p * (1. - uWet * .3) * mix(.86, 1.08, texture2D(uNoise, vW.xz * .021).r);`, normal: 'if (vAirLen < 45.) { vec2 b = (texture2D(uBump, vW.xz * .42).xy * 2. - 1.) * .8 * smoothstep(45., 10., vAirLen); normal = normalize(normal + (viewMatrix * vec4(b.x, 0., b.y, 0.)).xyz); }', rough: 'roughnessFactor = mix(.92, .4, uWet);' }, tx, 'foot');
  mats.paint = patch(new THREE.MeshStandardMaterial({ roughness: 0.75, ...flat, polygonOffsetFactor: -7, polygonOffsetUnits: -7, vertexColors: true, transparent: true }), { color: 'float wear = texture2D(uNoise, vW.xz * .23).r; diffuseColor.a = smoothstep(.28, .52, wear) * .85;' }, {}, 'paint');
  mats.plain = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 }), { color: 'diffuseColor.rgb *= mix(.8, 1.1, texture2D(uNoise, vec2(vW.x + vW.z, vW.y) * .12).r);' }, {}, 'plain');
  mats.flags = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, side: THREE.DoubleSide }); mats.wire = new THREE.LineBasicMaterial({ color: 0x15151a, transparent: true, opacity: 0.6 });
  mats.metal = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.45, metalness: 0.6 });
  mats.lamp = patch(new THREE.MeshStandardMaterial({ color: 0xfff1cf, roughness: 0.4 }), { color: '', emissive: 'totalEmissiveRadiance += vec3(1., .78, .45) * uNight * 5.;' }, {}, 'lamp');
  mats.pool = new THREE.MeshBasicMaterial({ map: glow(), color: 0xffb865, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0, polygonOffset: true, polygonOffsetFactor: -9, polygonOffsetUnits: -9, fog: true });
  const wind = 'float sw = sin(uTime * 1.6 + wq.x * .3 + wq.z * .27) + .5 * sin(uTime * 3.7 + wq.x); transformed.xz += normal.xz * 0. + vec2(sw, sw * .6) * uWind * .035 * smoothstep(1.5, 7., transformed.y);';
  mats.leaf = patch(new THREE.MeshStandardMaterial({ map: leaves(), alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.8, vertexColors: true, envMapIntensity: 0.6 }), { vertHead: 'varying vec3 vTree;', fragHead: 'varying vec3 vTree;', vert: wind + ' vTree = vec3(instanceMatrix[3].x, transformed.y, instanceMatrix[3].z);', color: 'float tr = h21(floor(vTree.xz * .5)); diffuseColor.rgb *= 1.62 * mix(vec3(.86, .98, .92), vec3(1.16, 1.04, .66), tr) * mix(.62, 1.08, smoothstep(1.6, 6., vTree.y)); diffuseColor.a *= 1.25;', normal: 'normal = normalize(mix(normal, normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz), .55));', emissive: 'vec3 ld = normalize(vW - cameraPosition); totalEmissiveRadiance += diffuseColor.rgb * vec3(1.1, 1.15, .5) * uSunGlow * pow(max(dot(ld, uSunDir) * .5 + .5, 0.), 4.) * .5 * smoothstep(2., 6., vTree.y);' }, {}, 'leaf'); mats.leaf.userData.keepMap = true;
  mats.bark = new THREE.MeshStandardMaterial({ map: load('bark'), roughness: 0.95 });
  mats.water = patch(new THREE.MeshStandardMaterial({ color: 0x3c4a34, roughness: 0.22, transparent: true, opacity: 0.94, envMapIntensity: 0 }), {
    fragHead: 'uniform vec3 uSkyTop, uSkyMid; vec3 gWave = vec3(0., 1., 0.);',
    color: `float near = smoothstep(160., 8., vAirLen); vec2 w1 = vW.xz * .085 + uTime * vec2(.011, .008), w2 = vW.zx * .19 - uTime * vec2(.013, .019), w3 = vW.xz * .62 + uTime * vec2(-.03, .041); const vec2 e = vec2(.01, 0.);
      vec2 sl = (vec2(texture2D(uNoise, w1 + e.xy).r, texture2D(uNoise, w1 + e.yx).r) - texture2D(uNoise, w1).r) * 1.1 + (vec2(texture2D(uNoise, w2 + e.yx).r, texture2D(uNoise, w2 + e.xy).r) - texture2D(uNoise, w2).r) * 1. + (vec2(texture2D(uNoise, w3 + e.xy).r, texture2D(uNoise, w3 + e.yx).r) - texture2D(uNoise, w3).r) * .55 * near; gWave = normalize(vec3(sl.x * (.5 + near), 1., sl.y * (.5 + near)));
      float wv = texture2D(uNoise, vW.xz * .009 + uTime * .002).r; diffuseColor.rgb *= mix(.6, 1.25, wv);`,
    normal: 'normal = normalize((viewMatrix * vec4(gWave, 0.)).xyz);',
    emissive: `vec3 vd = normalize(vW - cameraPosition), rr = reflect(vd, gWave); rr.y = abs(rr.y); float fr = .03 + .62 * pow(1. - max(dot(-vd, gWave), 0.), 3.5); vec3 sk = mix(fogColor, uSkyMid, smoothstep(.02, .3, rr.y)); sk = mix(sk, uSkyTop, smoothstep(.15, .8, rr.y)); float ss = max(dot(rr, uSunDir), 0.); sk += uSunGlow * (pow(ss, 5.) * .3 + pow(ss, 48.) * 1.4);
      vec2 far2 = vW.xz + rr.xz * (6.6 / max(rr.y, .05)); sk += vec3(1., .72, .4) * pow(texture2D(uLampMap, (far2 - uLampBox.xy) / uLampBox.zw).r, 2.) * uNight * 1.6; sk = mix(sk, sk * vec3(.5, .47, .42), smoothstep(.09, .03, rr.y) * .5 * (1. - smoothstep(250., 60., vAirLen) * .6));
      totalEmissiveRadiance += sk * fr; diffuseColor.a = mix(.88, 1., fr);`,
  }, {}, 'water');
}

const PAINTS = [0xefe3c8, 0xf3ead8, 0xe8c99a, 0xeab58f, 0xf0d58c, 0xd9d3c4, 0xb9d3c2, 0xa9c5d6, 0xe7b3ae, 0xcf8f6c, 0xf5efe4, 0xd8bfa0, 0xc7b8a2, 0xe2d6a6, 0xb7c4a0, 0xf2f0ea, 0xdfc7b8, 0x9fb8bd, 0xd77f5c, 0xead9c2];
const OLD = [0xe6cfa5, 0xd7b98d, 0xcaa57c, 0xe9dcc0, 0xb8c9bb, 0x9fb9c4, 0xd9a48a, 0xe5d3b6, 0xc9b79a];

function building(g, gd, s, b) {
  const r = rng(b.id * 7919 + 13); const p = b.p, n = p.length / 2, fl = b.floors, H = fl * FLOOR, top = H + (b.area > 1800 && fl < 4 ? 0.4 : 0.95);
  const old = b.x > 1250 && b.z > -300 && b.z < 1900 && b.x < 3000; const uni = b.x < 60 && b.x > -640 && b.z > -1150 && b.z < -380; const tall = fl > 6; const shed = b.area > 1700 && fl <= 3 && !uni;
  let upper, ground;
  if (uni) { upper = LAY.arches; ground = LAY.arcade; } else if (shed) { upper = r() < 0.5 ? LAY.shed : LAY.office; ground = LAY.wall; }
  else if (tall) { upper = r() < 0.3 ? LAY.glass : r() < 0.35 ? LAY.office : r() < 0.5 ? LAY.flats : LAY.balcony; ground = b.shop ? LAY.lobby : LAY.doors; }
  else if (old) { upper = r() < 0.42 ? LAY.haveli : r() < 0.5 ? LAY.grille : LAY.balcony; ground = b.shop ? (r() < 0.6 ? LAY.shops : LAY.shutters) : LAY.doors; }
  else { upper = b.shop && b.rc < 3 && r() < 0.4 ? (r() < 0.5 ? LAY.office : LAY.glass) : [LAY.grille, LAY.balcony, LAY.flats, LAY.bungalow][(r() * 4) | 0]; ground = b.shop ? (r() < 0.55 ? LAY.shops : r() < 0.7 ? LAY.shutters : LAY.lobby) : r() < 0.16 ? LAY.wall : LAY.doors; }
  let paint = uni ? [0xb57a55, 0xc08a62, 0xd8bd94][(r() * 3) | 0] : shed ? [0x9fb0b4, 0xb7a98f, 0x7d93a0, 0xc9c1ae][(r() * 4) | 0] : (old ? OLD : PAINTS)[(r() * (old ? OLD : PAINTS).length) | 0]; const seed = (r() * 255) | 0;
  const shade = 0.86 + r() * 0.16; g.color(paint); g.col = g.col.map((c) => c * shade); const wallCol = g.col;
  const side = wallCol.map((c) => c * 0.93);
  // Old city: a long front is really a row of narrow shop-houses, each with its own paint, windows and height
  const row = []; { const f = b.front, q = (f + 1) % n, L = d2(p[f * 2], p[f * 2 + 1], p[q * 2], p[q * 2 + 1]); if (old && !shed && !tall && L > 10) { const w = []; let sum = 0; while (sum < L - 3) { const k = 4.6 + r() * 4.2; w.push(k); sum += k; } let u = 0; for (const k of w) { const c = OLD[(r() * OLD.length) | 0], t = r(), e = 0.82 + r() * 0.2; row.push({ u0: u, u1: u += (k / sum) * L, up: t < 0.5 ? LAY.haveli : t < 0.72 ? LAY.grille : LAY.balcony, down: b.shop ? (r() < 0.62 ? LAY.shops : LAY.shutters) : LAY.doors, seed: (r() * 255) | 0, top: top + r() * 0.9, col: [c >> 16 & 255, c >> 8 & 255, c & 255].map((v) => v * e), tiles: t < 0.5 && r() < 0.75 }); } } }
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n; const ax = p[i * 2], az = p[i * 2 + 1], bx = p[j * 2], bz = p[j * 2 + 1]; const L = d2(ax, az, bx, bz); if (L < 0.05) continue;
    const bays = Math.max(L < 1.7 ? 0 : 1, Math.round(L / 3.3)); const isFront = i === b.front; const blank = !bays || (!isFront && !shed && r() < 0.2 && L < 11);
    g.fac = [blank ? LAY.plain : upper, isFront || (!b.shop && !blank) ? ground : blank ? LAY.plain : b.shop && r() < 0.5 ? LAY.wall : LAY.doors, seed, fl]; g.col = isFront ? wallCol : side;
    // The ring runs clockwise seen from above, so a -> b has the outside on its right
    if (isFront && row.length) {
      for (const h of row) { const X = (u) => ax + ((bx - ax) * u) / L, Z = (u) => az + ((bz - az) * u) / L, k = Math.max(1, Math.round((h.u1 - h.u0) / 3.3)), A = [X(h.u0), Z(h.u0)], B = [X(h.u1), Z(h.u1)]; g.col = h.col; g.fac = [h.up, h.down, h.seed, fl]; g.quad([B[0], 0, B[1]], [A[0], 0, A[1]], [A[0], h.top, A[1]], [B[0], h.top, B[1]], [0, 0, k, 0, k, h.top / FLOOR, 0, h.top / FLOOR]); g.fac = [0, 0, 0, 0]; g.quad([A[0], H, A[1]], [B[0], H, B[1]], [B[0], h.top, B[1]], [A[0], h.top, A[1]]); }
      continue;
    }
    g.quad([bx, 0, bz], [ax, 0, az], [ax, top, az], [bx, top, bz], [0, 0, bays || 1, 0, bays || 1, top / FLOOR, 0, top / FLOOR]);
    g.fac = [0, 0, 0, 0]; g.quad([ax, H, az], [bx, H, bz], [bx, top, bz], [ax, top, az]);
  }
  g.fac = [0, 0, 0, 0];
  const grey = shed ? 150 + r() * 40 : 128 + r() * 52; g.col = r() < 0.12 && !shed ? [176, 92, 64] : [grey, grey * 0.97, grey * 0.9]; const pts = [], k = g.count; if (!g.blank) for (let i = 0; i < n; i++) pts.push(new THREE.Vector2(p[i * 2], p[i * 2 + 1])); for (const q of pts) g.v(q.x, H, q.y, 0, 1, 0); if (!g.blank) for (const [a, c, d] of THREE.ShapeUtils.triangulateShape(pts, [])) { const A = pts[a], C = pts[c], D = pts[d]; const up = (C.x - A.x) * (D.y - A.y) - (C.y - A.y) * (D.x - A.x); if (up < 0) g.i.push(k + a, k + c, k + d); else g.i.push(k + a, k + d, k + c); }
  // Rooftop things and all small parts go in a second mesh, which is only drawn when it is near
  g = gd; g.fac = [0, 0, 0, 0];
  const f = b.front, q = (f + 1) % n; const ax = p[f * 2], az = p[f * 2 + 1], bx = p[q * 2], bz = p[q * 2 + 1], L = d2(ax, az, bx, bz) || 1, dx = (bx - ax) / L, dz = (bz - az) / L, nx = -dz * s, nz = dx * s; const ang = Math.atan2(-dz, dx);
  const inX = -nx, inZ = -nz;
  if (b.area > 40 && !shed) {
    const cx = (ax + bx) / 2 + inX * 3.4, cz = (az + bz) / 2 + inZ * 3.4; const t = r();
    if (inside(p, cx, cz)) { if (b.area > 75 && fl > 1) { g.col = wallCol; g.box(cx + dx * L * 0.2, H, cz + dz * L * 0.2, 2.6, 2.4, 3.2, ang, 31); g.col = [120, 115, 105]; g.box(cx + dx * L * 0.2, H + 2.4, cz + dz * L * 0.2, 3.1, 0.14, 3.7, ang); }
      const tx = cx - dx * L * 0.18, tz = cz - dz * L * 0.18; if (t < 0.72 && inside(p, tx, tz)) { g.col = [120, 118, 112]; g.box(tx, H, tz, 1.3, 0.7, 1.3, ang, 31); g.col = t < 0.5 ? [24, 25, 28] : t < 0.62 ? [225, 225, 218] : [52, 92, 150]; g.lathe(tx, H + 0.7, tz, [[0.62, 0], [0.66, 0.5], [0.62, 1], [0.56, 1.08], [0.2, 1.32], [0.18, 1.42], [0.001, 1.42]], 9); } }
    if (tall) { g.col = wallCol; g.box(b.x, H, b.z, 5, 4.6, 5, ang, 31); g.col = [170, 60, 50]; g.box(b.x, H + 4.6, b.z, 0.12, 6, 0.12, 0, 31); }
  }
  // Depth on the street side: ledges, balconies, sun shades and awnings
  if (L > 2.6) {
    const bays = Math.max(1, Math.round(L / 3.3)), bw = L / bays; const at = (u, o) => [ax + dx * u + nx * o, az + dz * u + nz * o];
    if (!shed && (b.shop || b.rd < 12)) {
      for (const h of row.length ? row : [{ u0: 0, u1: L, up: upper, seed, col: wallCol }]) {
        const w = h.u1 - h.u0, m = (h.u0 + h.u1) / 2, deep = h.up === LAY.balcony || h.up === LAY.haveli ? 0.95 : 0.4, light = h.col.map((c) => Math.min(255, c * 1.06 + 8)), nb = Math.max(1, Math.round(w / 3.3));
        for (let y = 1; y <= Math.min(fl, 12); y++) { if (y === fl && deep > 0.5) continue; const [x, z] = at(m, deep / 2); g.col = light; g.box(x, y * FLOOR - 0.12, z, w, 0.13, deep, ang, y < 3 ? 63 : 55);
          if (deep > 0.5 && y < fl) { const [x2, z2] = at(m, deep - 0.04); if (h.up === LAY.haveli) { g.col = [92, 58, 36]; g.box(x2, y * FLOOR + 0.78, z2, w, 0.09, 0.09, ang); for (let i = 0; i <= nb * 5; i++) { const [a, c] = at(h.u0 + (i / (nb * 5)) * w, deep - 0.04); g.box(a, y * FLOOR, c, 0.06, 0.8, 0.06, ang, 15); } } else { g.col = h.seed % 3 ? light : [60, 62, 64]; g.box(x2, y * FLOOR, z2, w, 0.92, 0.07, ang, 31); } } }
        if (!row.length) continue; const [x0, z0] = at(h.u0, 0.06); g.col = light; g.box(x0, 0, z0, 0.3, h.top, 0.16, ang, 29);          // the seam between two houses
        if (h.tiles) {          // a tiled roof edge on carved posts
          const A = at(h.u0 + 0.05, 1.35), B = at(h.u1 - 0.05, 1.35), C = at(h.u1 - 0.05, 0), D = at(h.u0 + 0.05, 0), y0 = H + 0.05, y1 = H + 0.95; g.col = [158, 84, 56]; g.quad([A[0], y0, A[1]], [B[0], y0, B[1]], [C[0], y1, C[1]], [D[0], y1, D[1]]); g.col = [88, 56, 36]; g.quad([B[0], y0 - 0.03, B[1]], [A[0], y0 - 0.03, A[1]], [D[0], y1 - 0.03, D[1]], [C[0], y1 - 0.03, C[1]]); const e = at(m, 1.35); g.box(e[0], y0 - 0.14, e[1], w - 0.1, 0.16, 0.07, ang, 47);
          g.col = [132, 66, 44]; for (let i = 1; i < w * 2.2; i++) { const u = h.u0 + i / 2.2, a = at(u, 1.33), c = at(u, 0.02); g.rod([a[0], y0 + 0.03, a[1]], [c[0], y1 + 0.03, c[1]], 0.045, 3); }
          g.col = [92, 58, 36]; if (fl > 1) for (let i = 0; i <= nb; i++) { const [a, c] = at(h.u0 + 0.12 + (i / nb) * (w - 0.24), deep - 0.05); g.box(a, (fl - 1) * FLOOR, c, 0.15, FLOOR + 0.12, 0.15, ang, 15); g.box(a, H - 0.34, c, 0.7, 0.16, 0.13, ang, 47); }
        }
      }
    }
    return { b, ax, az, dx, dz, nx, nz, L, bays, bw, ang, r };
  }
  return null;
}
function inside(p, x, z) { let c = false; for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) if ((p[i + 1] > z) !== (p[j + 1] > z) && x < ((p[j] - p[i]) * (z - p[i + 1])) / (p[j + 1] - p[i + 1]) + p[i]) c = !c; return c; }

// Flat strips that follow a road. half = half width, uv.x across 0..1, uv.y = full width
function strip(out, p, half, y, { side = 0, len = null } = {}) {
  if (out.blank) return; if (p[0].rx !== undefined) { let was = -1; for (const f of p) { const k = out.v(f.x - f.rx * half, f.y + y, f.z - f.rz * half, 0, 1, 0, 0, half * 2); out.v(f.x + f.rx * half, f.y + y, f.z + f.rz * half, 0, 1, 0, 1, half * 2); if (was >= 0) out.i.push(was, was + 1, k + 1, was, k + 1, k); was = k; } return; }
  const n = p.length / 3; let s = 0; let prev = -1;
  for (let i = 0; i < n; i++) {
    const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1); let dx = p[b * 3] - p[a * 3], dz = p[b * 3 + 1] - p[a * 3 + 1]; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; if (i) s += d2(p[i * 3], p[i * 3 + 1], p[i * 3 - 3], p[i * 3 - 2]);
    let m = 1; if (i && i < n - 1) { const ex = p[i * 3] - p[a * 3], ez = p[i * 3 + 1] - p[a * 3 + 1], el = Math.hypot(ex, ez) || 1; m = 1 / Math.max(0.55, Math.abs((ex * dx + ez * dz) / el)); }
    const x = p[i * 3] - dz * side, z = p[i * 3 + 1] + dx * side, h = half * m, Y = y + p[i * 3 + 2];
    const k = out.v(x + dz * h, Y, z - dx * h, 0, 1, 0, 0, half * 2); out.v(x - dz * h, Y, z + dx * h, 0, 1, 0, 1, half * 2); if (len) len.push(s, 1, s, 1);
    if (prev >= 0) out.i.push(prev, prev + 1, k + 1, prev, k + 1, k); prev = k;
  }
}
function disc(out, x, y, z, r, len, kerb = 0) { if (out.blank) return; const k = out.v(x, y, z, 0, 1, 0, 0.5, r * 2); if (len) len.push(0, kerb); for (let i = 0; i <= 14; i++) { const a = (i / 14) * 6.2832; out.v(x + Math.cos(a) * r, y, z + Math.sin(a) * r, 0, 1, 0, 0.5, r * 2); if (len) len.push(0, kerb); if (i) out.i.push(k, k + i + 1, k + i); } }

function wires(g, e, h, r, o, line) {   // concrete poles and the black spaghetti between them
  const sd = e.id % 2 ? 1 : -1, n = Math.max(1, Math.round((e.len - 10) / 27)), step = (e.len - 10) / n; let was = null;
  for (let i = 0; i <= n; i++) {
    along(e, 5 + i * step, o); const x = o.x - o.dz * (h + 0.9) * sd, z = o.z + o.dx * (h + 0.9) * sd; if (ask(() => o.y > 0.4 || terrain(x, z) < -0.4 || taken(x, z, 0.15))) { was = null; continue; } const a = Math.atan2(-o.dz, o.dx); const T = [];
    const X = o.x - o.dz * (h + 1.5) * sd, Z = o.z + o.dx * (h + 1.5) * sd; if (r() < 0.018 && ask(() => !taken(X, Z, 0.9))) { if (plan) { spots.transformers.push({ x: X, z: Z, a: a + Math.PI / 2 }); map.posts.add(X, Z, X, Z, { x: X, z: Z, r: 0.75 }); } } else { g.col = [146, 143, 134]; g.cyl(x, 0, z, 0.13, 7.6, 6, 0.09); g.col = [84, 84, 86]; g.box(x, 7.1, z, 1.3, 0.08, 0.09, Math.atan2(o.dx, o.dz), 63); if (r() < 0.6) { g.col = [44, 44, 48]; g.box(x, 5.5 + r(), z, 0.26, 0.34, 0.2, a, 63); } }
    if (plan) map.posts.add(x, z, x, z, { x, z, r: 0.14 }); for (const [u, y] of [[-0.55, 7.25], [-0.2, 7.25], [0.2, 7.25], [0.55, 7.25], [0.06, 6.2], [-0.04, 5.95], [0, 5.7]]) T.push([x - o.dz * u, y, z + o.dx * u]);
    if (plan && (i % 2 === (e.id & 1) || n < 2)) lanes.push({ x, z, a: Math.atan2(o.dz * sd, -o.dx * sd) });
    if (was) for (let k = 0; k < T.length; k++) { const A = was[k], B = T[k], sag = k < 4 ? 0.45 : 0.8 + (k - 4) * 0.3; for (let q = 0; q < 6; q++) for (const f of [q / 6, (q + 1) / 6]) line.push(A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f - sag * 4 * f * (1 - f), A[2] + (B[2] - A[2]) * f); }
    for (let k = 0; k < 2; k++) if (r() < 0.5) { const w = (r() - 0.5) * 9, c = [x + o.dx * w + o.dz * (h * 2 + 3) * sd, 4.5 + r() * 2.4, z + o.dz * w - o.dx * (h * 2 + 3) * sd]; const A = T[4]; for (let q = 0; q < 6; q++) for (const f of [q / 6, (q + 1) / 6]) line.push(A[0] + (c[0] - A[0]) * f, A[1] + (c[1] - A[1]) * f - 2.2 * f * (1 - f), A[2] + (c[2] - A[2]) * f); }
    was = T;
  }
}
const FEST = [[226, 58, 42], [255, 176, 20], [28, 150, 84], [40, 108, 210], [232, 62, 140], [250, 246, 232], [255, 112, 20]];
function bunting(g, o, w, y, r) {   // a string of paper flags across the street
  const n = Math.round(w * 2 / 0.62), px = -o.dz, pz = o.dx; const at = (f) => [o.x + px * w * (f * 2 - 1), y - 3.2 * f * (1 - f) * Math.min(1, w / 5), o.z + pz * w * (f * 2 - 1)]; const j = (r() * 7) | 0; if (g.blank) return;
  for (let i = 0; i < n; i++) { const a = at(i / n), b = at((i + 0.86) / n), c = [(a[0] + b[0]) / 2 + o.dx * 0.06, (a[1] + b[1]) / 2 - 0.5, (a[2] + b[2]) / 2 + o.dz * 0.06]; g.col = FEST[(i + j) % 7]; const k = g.count; for (const p of [a, b, c]) g.v(p[0], p[1], p[2], o.dx, 0, o.dz); g.i.push(k, k + 1, k + 2); }
}
const isMajor = (e) => e.c < 4;
export const lamps = [], lanes = []; export const spots = { parking: [], stalls: [], boards: [], cows: [], transformers: [] };

// A tile is gone through up to three times with the same dice. First the whole city is planned: lamps, poles, stalls and what is solid, but nothing to draw.
// Later, when you come near, the big shapes are made, and when you are very near the small ones. Both are made in slices, so that no frame has to wait.
let plan = true, answers = null, asked = 0; const ask = (f) => { if (!plan) return answers[asked++]; const v = f(); answers.push(v); return v; };
const FREE = function () { this.array = NOTHING; }, NOTHING = new Float32Array(0);     // once the graphics card has a shape, the page does not need its own copy
const slim = (g) => { for (const a of Object.values(g.attributes)) a.onUpload(FREE); g.index?.onUpload(FREE); return g; };
function* makeTile(t, part) {
  plan = part === 'plan'; asked = 0; if (plan) t.said = []; answers = t.said; const sheet = (p) => (part === p ? new Geo() : new Blank());
  const g = sheet('big'), road = sheet('big'), deck = sheet('big'), foot = sheet('big'), hg = sheet('big'), gd = sheet('small'), sg = sheet('small'), paint = sheet('small'), flags = sheet('small'), line = part === 'small' ? [] : NONE, kerb = []; const r = rng(t.k * 31 + 5), made = [];
  const add = (geo, mat, opt = {}, order = 0) => { if (!geo.i.length) return; const m = new THREE.Mesh(slim(geo.build(opt)), mat); m.renderOrder = order; m.receiveShadow = true; m.castShadow = opt.cast ?? false; m.matrixAutoUpdate = false; made.push(m); return m; };
  // Which way the building rings run
  const fronts = [];
  for (const b of t.buildings) { yield; let a = 0; const p = b.p; for (let i = 0; i < p.length; i += 2) { const j = (i + 2) % p.length; a += p[i] * p[j + 1] - p[j] * p[i + 1]; } if (a < 0) { const q = new Float32Array(p.length), n = p.length / 2; for (let i = 0; i < n; i++) { q[i * 2] = p[(n - 1 - i) * 2]; q[i * 2 + 1] = p[(n - 1 - i) * 2 + 1]; } b.p = q; b.front = (n - 2 - b.front + n) % n; } const f = building(g, gd, -1, b); if (f) fronts.push(f); }
  for (const f of fronts) {
    yield; if (!f.b.shop || f.b.floors < 1) continue;
    const { ax, az, dx, dz, nx, nz, ang, bw, bays } = f; for (let u = 1.6; u < f.L; u += 3.3) { const v = 0.1 + f.r() * 0.16; if (plan) shine(ax + dx * u + nx * 1.6, az + dz * u + nz * 1.6, 7.5, v, 1); } const wide = f.r() < 0.4 ? 2 : 1;
    for (let i = 0; i < bays; i += wide) {
      const w = bw * Math.min(wide, bays - i); const u = (i + 0) * bw + w / 2, o = 0.42; const k = (f.r() * 32) | 0; const x = ax + dx * u + nx * o, z = az + dz * u + nz * o; const h = wide === 2 ? 1.05 : 0.85, y = 2.62; const s = Math.sin(ang), c = Math.cos(ang); const W = (w * 0.95) / 2; const D = 0.14;
      const P = (i2, j, k2) => [x + i2 * W * c + k2 * D * s, y + j * h, z - i2 * W * s + k2 * D * c]; const u0 = (k % 4) / 4, v1 = 1 - ((k / 4) | 0) / 8, u1 = u0 + 0.25, v0 = v1 - 0.125; const fz = nx * s + nz * c > 0 ? 1 : -1;
      if (fz > 0) sg.quad(P(-1, 0, 1), P(1, 0, 1), P(1, 1, 1), P(-1, 1, 1), [u0, v0, u1, v0, u1, v1, u0, v1]); else sg.quad(P(1, 0, -1), P(-1, 0, -1), P(-1, 1, -1), P(1, 1, -1), [u0, v0, u1, v0, u1, v1, u0, v1]);
      gd.col = [70, 66, 60]; gd.box(x, y, z, W * 2, h, D * 1.9, ang, 63);
      if (f.r() < 0.45) { gd.col = [[196, 58, 46], [44, 110, 160], [226, 180, 60], [60, 130, 84], [210, 205, 190]][(f.r() * 5) | 0]; const e = 1.7, q = (uu, oo, yy) => [ax + dx * uu + nx * oo, yy, az + dz * uu + nz * oo]; const a0 = q(i * bw + 0.1, 0.3, 2.6), b0 = q(i * bw + w - 0.1, 0.3, 2.6), c0 = q(i * bw + w - 0.1, 0.3 + e, 2.15), d0 = q(i * bw + 0.1, 0.3 + e, 2.15); gd.quad(a0, b0, c0, d0); gd.quad(d0, c0, b0, a0); }
    }
    if (!plan) continue; if (f.r() < 0.5) spots.parking.push({ x: ax + dx * f.L * 0.5 + nx * 2.6, z: az + dz * f.L * 0.5 + nz * 2.6, a: Math.atan2(nx, nz), n: 1 + ((f.r() * 4) | 0), dx, dz, tile: t.k });
    if (f.r() < 0.42 && f.b.rc < 5) spots.stalls.push({ x: ax + dx * f.L * 0.2 + nx * 3, z: az + dz * f.L * 0.2 + nz * 3, a: Math.atan2(nx, nz), kind: (f.r() * 4) | 0 });
  }
  // Roads
  for (const e of [...t.edges].sort((p, q) => q.c - p.c)) {   // small lanes first, so big roads stay whole at the crossings
    yield; const a = map.nodes[e.a], b = map.nodes[e.b]; const h = e.w / 2;
    if (e.fly) { flyover(deck, e); if (!plan) drawDeck(g, gd, e); continue; }
    if (e.over && !plan) drawRiver(g, gd, e); const dug = e.cut && !plan && part === 'big' ? lowPart(e) : null; if (dug) { drawCut(g, e); strip(deck, dug, h, 0.03); }
    if (e.c === 6) { const len = []; strip(foot, e.p, h, 0.02, { len }); for (let i = 0; i < len.length; i += 2) kerb.push(len[i], 0); continue; }
    if (isMajor(e) && !e.cut) { const len = []; strip(foot, e.p, h + 2.3, 0.015, { len }); for (let i = 0; i < len.length; i += 2) kerb.push(len[i], 1); }
    strip(e.over ? deck : road, e.p, h, e.over ? 0.045 : 0.03);
    for (const nd of [a, b]) if (((nd.done ??= {})[e.c] ??= e.id) === e.id) { if (nd.y > 0.4) continue; if (nd.y < -0.04) { disc(deck, nd.x, nd.y + 0.03, nd.z, h * 1.02); continue; } if (isMajor(e) && nd.degree > 1) { const len = []; disc(foot, nd.x, 0.015, nd.z, h + 2.3, len); kerb.push(...len); } disc(road, nd.x, 0.03, nd.z, h * 1.02); }
    // Paint: centre dashes, edge lines, zebra crossings
    paint.color(0xe9e4d6); const cut = (nd) => (nd.degree > 2 ? 9 : 0); const s0 = cut(a), s1 = e.len - cut(b); const o = {};
    if (e.c < 4 && e.len > 12) {
      const lanes = e.one ? Math.max(1, Math.round(e.w / 3.4)) : 2; for (let k = 1; k < lanes; k++) for (let s = s0 + 1; s + 2.4 < s1; s += 6.5) { const off = (k / lanes - 0.5) * e.w; dash(paint, e, s, s + 2.6, off, 0.07); }
      if (!e.one && e.c < 3) { paint.color(0xd9a520); for (const off of [-0.16, 0.16]) for (let s = s0; s < s1; s += 5) dash(paint, e, s, Math.min(s + 5.1, s1), off, 0.05); }
      if (e.c < 3 && e.len > 34) for (const [nd, s] of [[a, 7], [b, e.len - 7]]) if (nd.degree > 2) { along(e, s, o); const px = -o.dz, pz = o.dx; paint.color(0xf2efe6); for (let u = -h + 0.6; u < h - 0.3; u += 1.05) { const x = o.x + px * u, z = o.z + pz * u, ex = o.dx * 1.5, ez = o.dz * 1.5, wx = px * 0.27, wz = pz * 0.27; paint.quad([x - ex - wx, o.y + 0.05, z - ez - wz], [x - ex + wx, o.y + 0.05, z - ez + wz], [x + ex + wx, o.y + 0.05, z + ez + wz], [x + ex - wx, o.y + 0.05, z + ez - wz]); } }
    }
    // Big roads: a line along both sides, and arrows before the crossings
    if (e.c < 3 && e.len > 20) { paint.color(0xe9e4d6); for (const q of [0.3 - h, h - 0.3]) for (let s = s0; s < s1 - 0.2; s += 8) dash(paint, e, s, Math.min(s + 8, s1), q, 0.05); const n = e.one ? Math.max(1, Math.round(e.w / 3.4)) : 2; if (e.len > 48) for (const [s, k] of e.one ? [[e.len - 20, 1]] : [[e.len - 20, 1], [20, -1]]) for (let q = 0; q < n; q++) { const off = ((q + 0.5) / n - 0.5) * e.w; if (e.one || off * k < 0) arrow(paint, e, s, k, off, o); } }
    if (e.cut) continue;
    // Street lights and hoardings
    if (e.c < 4 && e.len > 20) { const sd = e.one ? -1 : (e.id % 2 ? 1 : -1), s0 = 12 + r() * 8; if (plan) for (let s = s0; s < e.len - 6; s += 36) { along(e, s, o); const x = o.x - o.dz * (h + 1.5) * sd, z = o.z + o.dx * (h + 1.5) * sd; if (terrain(x, z) < -0.4 || taken(x, z)) continue; lamps.push({ x, z, y: 0, a: Math.atan2(o.dz * sd, -o.dx * sd), r: 0.13, tile: t.k, kind: 'lamp' }); } }
    if (e.c < 3 && e.len > 60 && r() < 0.42) { along(e, e.len * (0.3 + r() * 0.4), o); const sd = r() < 0.5 ? 1 : -1; const x = o.x - o.dz * (h + 4.6) * sd, z = o.z + o.dx * (h + 4.6) * sd; if (ask(() => terrain(x, z) > -0.4 && !taken(x, z, 3.2))) board(g, hg, x, z, Math.atan2(o.dx, o.dz) + (r() - 0.5) * 0.5, (r() * 8) | 0); }
    if (e.c >= 3 && e.c <= 5 && e.len > 22) wires(gd, e, h, r, o, line);
    if (e.c >= 3 && e.c <= 5 && e.len > 26 && e.p[0] > 1250 && e.p[1] > -300 && r() < 0.4) for (let s = 10 + r() * 6; s < e.len - 8; s += 15 + r() * 10) { along(e, s, o); if (terrain(o.x, o.z) > -0.3) bunting(flags, o, h + 1.5, 5.4 + r() * 1.4, r); }
  }
  if (!plan) { drawPiers(g, gd, t); yield; drawMedians(g, gd, t); yield; }
  if (plan) return;
  if (part === 'small') { add(paint, mats.paint, { uv: false }, -7); yield; add(gd, mats.building, { facade: true, cast: !lite }); yield; add(sg, mats.sign, {}); add(flags, mats.flags, { uv: false }); if (line.length) { const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(line, 3)); lg.computeBoundingSphere(); const m = new THREE.LineSegments(slim(lg), mats.wire); m.matrixAutoUpdate = false; made.push(m); } for (const m of made) t.group.add(m); t.small = made; return; }
  // Ground: one square where it is flat, a grid where there is a river or lake
  const terr = new Geo(); let deep = 0; for (let i = 0; i <= 30; i++) for (let j = 0; j <= 30; j++) deep = Math.min(deep, terrain(t.x + i * 8, t.z + j * 8));
  if (t.open) { if (deep < -0.05) console.warn('An underpass and a river in one tile', t.k); for (const rings of t.open) { const V2 = rings.map((l) => { const q = []; for (let i = 0; i < l.length; i += 2) q.push(new THREE.Vector2(l[i], l[i + 1])); return q; }), k = terr.count, flatV = V2.flat(); for (const q of flatV) terr.v(q.x, 0, q.y, 0, 1, 0); for (const [a, c, d] of THREE.ShapeUtils.triangulateShape(V2[0], V2.slice(1))) { const A = flatV[a], C = flatV[c], D = flatV[d], up = (C.x - A.x) * (D.y - A.y) - (C.y - A.y) * (D.x - A.x); if (up < 0) terr.i.push(k + a, k + c, k + d); else terr.i.push(k + a, k + d, k + c); } } }
  else if (deep > -0.05) { const k = terr.v(t.x, 0, t.z, 0, 1, 0); terr.v(t.x, 0, t.z + TILE, 0, 1, 0); terr.v(t.x + TILE, 0, t.z + TILE, 0, 1, 0); terr.v(t.x + TILE, 0, t.z, 0, 1, 0); terr.i.push(k, k + 1, k + 2, k, k + 2, k + 3); }
  else { const N = 60, q = TILE / N; for (let i = 0; i <= N; i++) { yield; for (let j = 0; j <= N; j++) { const x = t.x + i * q, z = t.z + j * q; const y = terrain(x, z); const nx = terrain(x - 2, z) - terrain(x + 2, z), nz = terrain(x, z - 2) - terrain(x, z + 2), l = Math.hypot(nx, 4, nz); const k = terr.v(x, y, z, nx / l, 4 / l, nz / l); if (i && j) { const a = k - N - 2, b = k - N - 1, c = k - 1; terr.i.push(a, b, k, a, k, c); } } } }
  add(terr, mats.ground, { uv: false }, -10);
  const fm = add(foot, mats.foot, {}, -9); if (fm) fm.geometry.setAttribute('kerb', new THREE.BufferAttribute(new Float32Array(kerb), 2).onUpload(FREE));
  add(road, mats.road, {}, -8); add(deck, mats.deck, {}); yield; add(g, mats.building, { facade: true, cast: true }); yield; const h = add(hg, mats.hoarding, { cast: true }); t.minor = [fm, h].filter(Boolean);
  yield; trees(t, made); for (const m of made) t.group.add(m); t.big = made; t.close = undefined;
}
const NONE = Object.assign([], { push() {} });
export function taken(x, z, r = 0.4) { for (const b of map.walls.at(x, z)) if (x > b.box[0] - r && x < b.box[2] + r && z > b.box[1] - r && z < b.box[3] + r) return true; for (const b of map.solids.at(x, z)) if (!(b.y0 > 2.5) && x > b.box[0] - r && x < b.box[2] + r && z > b.box[1] - r && z < b.box[3] + r) return true; let on = false; map.segs.near(x, z, 6, (s) => { if ((s.e.fly && Math.min(s.ay, s.by) > 5.6) || s.e.c === 6) return; const dx = s.bx - s.ax, dz = s.bz - s.az, t = clamp(((x - s.ax) * dx + (z - s.az) * dz) / (dx * dx + dz * dz || 1)); if (d2(x, z, s.ax + dx * t, s.az + dz * t) < s.h + r) { on = true; return false; } }); return on; }
function arrow(g, e, s, k, off, o) { if (g.blank) return; along(e, s, o); const q = (u, v) => [o.x - o.dz * (off + u) + o.dx * v * k, o.y + 0.05, o.z + o.dx * (off + u) + o.dz * v * k], up = (...l) => g.quad(...(k > 0 ? l : l.reverse())); up(q(-0.08, -1.7), q(0.08, -1.7), q(0.08, 0.5), q(-0.08, 0.5)); up(q(-0.36, 0.5), q(0.36, 0.5), q(0.03, 1.8), q(-0.03, 1.8)); }
const A = {}, B = {};
function dash(g, e, s0, s1, off, w) { if (g.blank) return; along(e, s0, A); along(e, s1, B); const ax = A.x - A.dz * off, az = A.z + A.dx * off, bx = B.x - B.dz * off, bz = B.z + B.dx * off; const L = d2(ax, az, bx, bz) || 1, nx = (-(bz - az) / L) * w, nz = ((bx - ax) / L) * w; g.quad([ax - nx, A.y + 0.05, az - nz], [ax + nx, A.y + 0.05, az + nz], [bx + nx, B.y + 0.05, bz + nz], [bx - nx, B.y + 0.05, bz - nz]); }
function board(g, hg, x, z, a, k) {
  const w = 7.4, h = 3.7, y = 4.4, s = Math.sin(a), c = Math.cos(a); g.col = [92, 94, 98]; for (const u of [-2.4, 2.4]) { g.box(x + u * c, 0, z - u * s, 0.22, y, 0.22, a, 15); if (plan) map.posts.add(x + u * c, z - u * s, x + u * c, z - u * s, { x: x + u * c, z: z - u * s, r: 0.2 }); } g.box(x, y - 0.1, z, w + 0.3, h + 0.3, 0.16, a);
  const P = (i, j, d) => [x + (i * w / 2) * c + d * s, y + 0.05 + j * h, z - (i * w / 2) * s + d * c]; const uv = (k2) => { const u = (k2 % 2) / 2, v = 1 - ((k2 / 2) | 0) / 4; return [u, v - 0.25, u + 0.5, v - 0.25, u + 0.5, v, u, v]; };
  hg.quad(P(-1, 0, 0.1), P(1, 0, 0.1), P(1, 1, 0.1), P(-1, 1, 0.1), uv(k)); hg.quad(P(1, 0, -0.1), P(-1, 0, -0.1), P(-1, 1, -0.1), P(1, 1, -0.1), uv((k + 3) % 8));
}
function flyover(deck, e) {
  const h = e.w / 2; if (e.c < 6) strip(deck, e.fr, h, 0); if (!plan || e.c === 6) return;
  deckPaint.color(0xe9e4d6); const n = Math.max(1, Math.round(e.w / 3.4)); for (let k = 1; k < n; k++) for (let s = 1; s + 2.4 < e.len; s += 6.5) dash(deckPaint, e, s, s + 2.6, (k / n - 0.5) * e.w, 0.07); for (const o of [0.34 - h, h - 0.34]) for (let s = 0; s < e.len; s += 10) dash(deckPaint, e, s, Math.min(s + 10, e.len), o, 0.06);
  const o = {}; for (let s = 10; s < e.len; s += 30) { along(e, s, o); if (o.y < 1 || underRoof(o.x, o.z)) continue; let i = 0; while (i < e.at.length - 2 && e.at[i + 1] < s) i++; const mid = e.rim[i] % 3 === 2, sd = mid ? -1 : 1; if ((mid ? 0 : e.rim[i] / 3 | 0) === 1) continue; const u = mid ? h + 0.3 : h + 0.28; lamps.push({ x: o.x + o.dz * u * sd, z: o.z - o.dx * u * sd, y: o.y + 0.84, a: Math.atan2(-o.dz * sd, o.dx * sd), r: 0.01, kind: 'lamp', solid: false }); }
}
const deckPaint = new Geo();

// ---- Trees: near ones have many leaf cards, far ones only a few
let treeGeo;
function treeShapes() {
  const mk = (kind, far) => {
    const r = rng(kind * 77 + 3), leaf = new Geo(), trunk = new Geo(); const card = (x, y, z, s, uv0, shade, tilt = 1) => { const a = r() * 6.28, b = (r() - 0.5) * 1.6 * tilt; const ux = Math.cos(a) * s, uz = Math.sin(a) * s, vx = -Math.sin(a) * Math.sin(b) * s, vy = Math.cos(b) * s, vz = Math.cos(a) * Math.sin(b) * s; leaf.col = shade; const u = uv0 / 3; leaf.quad([x - ux - vx, y - vy, z - uz - vz], [x + ux - vx, y - vy, z + uz - vz], [x + ux + vx, y + vy, z + uz + vz], [x - ux + vx, y + vy, z - uz + vz], [u, 0, u + 0.333, 0, u + 0.333, 1, u, 1]); };
    if (kind === 0 || kind === 3) { // neem / rain tree, and a small bush tree
      const H = kind ? 1.6 : 3.4, R = kind ? 1.7 : 3.9; if (!far) { trunk.rod([0, -0.3, 0], [0.1, H, 0], kind ? 0.1 : 0.27, 7, kind ? 0.07 : 0.2); for (let i = 0; i < (kind ? 2 : 5); i++) { const a = i * 1.35 + r(), l = R * 0.6; trunk.rod([0.08, H * 0.85, 0], [Math.cos(a) * l, H + 1.5 + r() * 1.4, Math.sin(a) * l], kind ? 0.05 : 0.14, 5, 0.04); } } else trunk.rod([0, 0, 0], [0, H + 1, 0], kind ? 0.1 : 0.24, 4);
      const n = far ? (kind ? 6 : 15) : kind ? 24 : 78; for (let i = 0; i < n; i++) { const a = r() * 6.28, e = Math.acos(1 - r() * 1.35), q = R * (0.55 + r() * 0.45); const y = H + (kind ? 0.5 : 1.7) + Math.cos(e) * q * 0.72, sh = 120 + ((y - H) / R) * 95 + r() * 26; card(Math.cos(a) * Math.sin(e) * q, y, Math.sin(a) * Math.sin(e) * q, (far ? 1.9 : 1.12) * (kind ? 0.62 : 1), kind ? 1 : 0, [sh, sh, sh * 0.92]); }
    } else if (kind === 1) { // ashoka: a tall green column
      trunk.rod([0, -0.3, 0], [0, 6, 0], 0.13, far ? 4 : 6, 0.06); const n = far ? 9 : 46; for (let i = 0; i < n; i++) { const t = i / n, y = 1.3 + t * 7.4, q = 0.78 * (1 - t * 0.72), a = i * 2.4; const sh = 105 + t * 90 + r() * 25; card(Math.cos(a) * q, y, Math.sin(a) * q, (far ? 1.35 : 0.86) * (1 - t * 0.45), 1, [sh * 0.86, sh, sh * 0.8]); }
    } else { // palm
      const H = 7.2; let px = 0, pz = 0; for (let i = 0; i < (far ? 1 : 4); i++) { const m = far ? 4 : 1; const x = (i + m) * 0.13, z = (i + m) * 0.05; trunk.rod([px, i * H / 4 - (i ? 0 : 0.3), pz], [x, (i + m) * H / 4, z], 0.2 - i * 0.02, far ? 4 : 7, 0.18 - i * 0.02); px = x; pz = z; }
      const n = far ? 7 : 15; for (let i = 0; i < n; i++) { const a = (i / n) * 6.28 * 2.03, up = 0.75 - (i / n) * 1.25, L = 3.1; const c = Math.cos(a), s = Math.sin(a), w = 0.8; const sh = 150 + r() * 70; leaf.col = [sh, sh, sh]; const m = [px + c * L * 0.55, H + Math.max(0, up) * 1.3 + 0.25, pz + s * L * 0.55], e2 = [px + c * L, H + up * 1.2 - 0.65, pz + s * L]; const B0 = [px, H, pz]; for (const [P, Q, u0, u1] of [[B0, m, 0.667, 0.84], [m, e2, 0.84, 1]]) leaf.quad([P[0] + s * w, P[1], P[2] - c * w], [Q[0] + s * w, Q[1], Q[2] - c * w], [Q[0] - s * w, Q[1], Q[2] + c * w], [P[0] - s * w, P[1], P[2] + c * w], [u0, 0, u1, 0, u1, 1, u0, 1]); }
    }
    return [leaf.build(), trunk.build()];
  };
  return [0, 1, 2, 3].map((k) => [mk(k, false), mk(k, true)]);
}
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S3 = new THREE.Vector3(), Yup = new THREE.Vector3(0, 1, 0);
function trees(t, out) {
  t.near = []; t.far = []; if (!t.trees.length) return; treeGeo ??= treeShapes();
  for (let k = 0; k < 4; k++) { const l = t.trees.filter((q) => q.kind === k); if (!l.length) continue; let at = null, ball = null; for (const lod of [0, 1]) for (const part of [0, 1]) { const m = new THREE.InstancedMesh(treeGeo[k][lod][part], part ? mats.bark : mats.leaf, at ? 0 : l.length); if (at) { m.instanceMatrix = at; m.count = l.length; m.boundingSphere = ball; } else { l.forEach((q, i) => m.setMatrixAt(i, M.compose(V.set(q.x, terrain(q.x, q.z), q.z), Q.setFromAxisAngle(Yup, q.id * 1.7), S3.setScalar(q.s * (k === 0 ? 1.12 : 1))))); m.computeBoundingSphere(); at = m.instanceMatrix; ball = m.boundingSphere; } m.castShadow = lod === 0; m.receiveShadow = lod === 0; m.matrixAutoUpdate = false; m.visible = false; m.userData.shared = true; (lod ? t.far : t.near).push(m); m.userData.trunk = part === 1; out.push(m); } }
}

// ---- Building everything, a few tiles at a time
export async function buildCity(scene, progress) {
  scene.add(city.group); const [x0, z0, x1, z1] = map.world; for (let x = x0 + 1; x < x1; x += TILE) for (let z = z0 + 1; z < z1; z += TILE) tile(x, z); prepareBridges();
  const all = [...map.tiles.values()]; let last = performance.now(); for (let i = 0; i < all.length; i++) { const t = all[i]; t.cx = t.x + TILE / 2; t.cz = t.z + TILE / 2; t.group = new THREE.Group(); t.group.matrixWorldAutoUpdate = false; city.group.add(t.group); for (const _ of makeTile(t, 'plan')); city.tiles.push(t); if (performance.now() - last > 40) { progress(i / all.length); await new Promise((r) => setTimeout(r)); last = performance.now(); } } plan = false;
  if (deckPaint.i.length) { const m = new THREE.Mesh(deckPaint.build({ uv: false }), new THREE.MeshStandardMaterial({ color: 0xe9e4d6, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); m.receiveShadow = true; city.group.add(m); }
  // Water: one sheet for the river (deep, so it only shows in the river bed) and one for each lake
  const river = city.water = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0 + 4000, z1 - z0 + 4000).rotateX(-Math.PI / 2), mats.water); river.position.y = -4.3; river.renderOrder = 2; city.group.add(river);
  for (const l of map.lakes) { const s = new THREE.Shape(); for (let i = 0; i < l.length; i += 2) s.lineTo(l[i], -l[i + 1]); const m = new THREE.Mesh(new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2), mats.water); m.position.y = -0.9; m.renderOrder = 2; city.group.add(m); }
  // Land outside the map
  const out = new Geo(), F = 5000; const q = (a, b, c, d) => { const k = out.v(a, 0, b, 0, 1, 0); out.v(a, 0, d, 0, 1, 0); out.v(c, 0, d, 0, 1, 0); out.v(c, 0, b, 0, 1, 0); out.i.push(k, k + 1, k + 2, k, k + 2, k + 3); }; q(x0 - F, z0 - F, x1 + F, z0); q(x0 - F, z1, x1 + F, z1 + F); q(x0 - F, z0, x0, z1); q(x1, z0, x1 + F, z1); const om = new THREE.Mesh(out.build({ uv: false }), mats.ground); om.renderOrder = -10; city.group.add(om);
  rails(); buildBridges(city.group, mats, strip); lampPosts(); city.group.updateMatrixWorld(true); city.group.updateMatrixWorld = () => {};   // nothing in here ever moves
}
function rails() {
  const g = new Geo(), bed = new Geo();
  for (const { p } of map.rails) { const l = []; for (let i = 0; i < p.length; i += 2) l.push(p[i], p[i + 1], 0); strip(bed, l, 1.9, 0.05); for (let i = 0; i + 3 < p.length; i += 2) { const dx = p[i + 2] - p[i], dz = p[i + 3] - p[i + 1], L = Math.hypot(dx, dz) || 1, a = Math.atan2(dx, dz), cx = (p[i] + p[i + 2]) / 2, cz = (p[i + 1] + p[i + 3]) / 2, ux = dx / L, uz = dz / L; g.col = [120, 92, 74]; for (const s of [-0.84, 0.84]) g.box(cx - uz * s, 0.12, cz + ux * s, 0.08, 0.13, L, a, 28); g.col = [128, 122, 112]; for (let d = 0.6; d < L; d += 1.4) g.box(p[i] + ux * d, 0.04, p[i + 1] + uz * d, 2.6, 0.1, 0.26, a, 16); } }
  const b = new THREE.Mesh(bed.build(), new THREE.MeshStandardMaterial({ color: 0x6d6157, roughness: 1, map: load('dirt'), polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })); { const P = b.geometry.attributes.position, uv = b.geometry.attributes.uv; for (let i = 0; i < P.count; i++) uv.setXY(i, P.getX(i) * 0.4, P.getZ(i) * 0.4); } b.receiveShadow = true; const m = new THREE.Mesh(g.build(), mats.metal); m.receiveShadow = true; city.group.add(b, m);
  const pf = new Geo(); pf.col = [178, 168, 150]; for (const p of map.platforms) { const n = p.length / 2, pts = []; for (let i = 0; i < n - 1; i++) pts.push(new THREE.Vector2(p[i * 2], p[i * 2 + 1])); const k = pf.count; for (const q of pts) pf.v(q.x, 0.95, q.y, 0, 1, 0); for (const [a, c, d] of THREE.ShapeUtils.triangulateShape(pts, [])) { const up = (pts[c].x - pts[a].x) * (pts[d].y - pts[a].y) - (pts[c].y - pts[a].y) * (pts[d].x - pts[a].x); up < 0 ? pf.i.push(k + a, k + c, k + d) : pf.i.push(k + a, k + d, k + c); } for (let i = 0; i < pts.length; i++) { const a = pts[i], c = pts[(i + 1) % pts.length]; pf.quad([a.x, 0, a.y], [c.x, 0, c.y], [c.x, 0.95, c.y], [a.x, 0.95, a.y]); pf.quad([c.x, 0, c.y], [a.x, 0, a.y], [a.x, 0.95, a.y], [c.x, 0.95, c.y]); } }
  if (pf.i.length) { const q = new THREE.Mesh(pf.build(), mats.plain); q.receiveShadow = true; city.group.add(q); }
}
function lampPosts() {
  const post = new Geo(); post.col = [112, 116, 118]; post.cyl(0, 0, 0, 0.1, 7.6, 7, 0.06); post.rod([0, 7.5, 0], [0, 7.95, 1.9], 0.045, 5); post.col = [70, 72, 74]; post.box(0, 7.88, 2.1, 0.3, 0.13, 0.75); const head = new Geo().box(0, 7.84, 2.1, 0.24, 0.05, 0.62);
  const arm = new Geo(); arm.col = [96, 100, 104]; arm.rod([0, 6.1, 0], [0, 6.5, 0.95], 0.028, 4); arm.box(0, 6.46, 1.1, 0.2, 0.07, 0.4); const bulb = new Geo().box(0, 6.43, 1.1, 0.16, 0.035, 0.34); const shapes = [[post.build(), head.build()], [arm.build(), bulb.build()]];
  const pool = new THREE.PlaneGeometry(17, 17).rotateX(-Math.PI / 2).translate(0, 0.08, 2.2), high = lamps.filter((l) => l.y > 1); const c = pools = new THREE.InstancedMesh(pool, mats.pool, Math.max(1, high.length)); c.count = high.length; high.forEach((l, i) => { l.pool = i; c.setMatrixAt(i, M.compose(V.set(l.x, l.y - 0.9, l.z), Q.setFromAxisAngle(Yup, l.a), S3.setScalar(1))); }); c.renderOrder = 1; c.frustumCulled = false; city.group.add(c);
  const by = new Map(); for (const [kind, all] of [lamps, lanes].entries()) for (const l of all) { const t = tile(l.x, l.z); if (!by.has(t)) by.set(t, [[], []]); by.get(t)[kind].push(l); shine(l.x + Math.sin(l.a) * 2.6, l.z + Math.cos(l.a) * 2.6, ...(kind ? [14, 0.5] : [19, l.y < 1 ? 0.62 : 0])); if (!kind && l.solid !== false) map.posts.add(l.x, l.z, l.x, l.z, l); }
  for (const [t, sets] of by) sets.forEach((l, kind) => { if (!l.length) return; const two = shapes[kind].map((g, k) => { const m = new THREE.InstancedMesh(g, k ? mats.lamp : mats.metal, l.length); m.castShadow = !kind && !k; l.forEach((q, i) => { q.i = i; m.setMatrixAt(i, M.compose(V.set(q.x, q.y ?? 0, q.z), Q.setFromAxisAngle(Yup, q.a), S3.setScalar(1))); }); m.computeBoundingSphere(); m.matrixAutoUpdate = false; (t.group ?? city.group).add(m); (t.lamps ??= []).push(m); return m; }); for (const q of l) q.meshes = two; });
  lampMapDone();
}
let pools;
export function knockLamp(l) { if (l.gone) return; M.makeScale(0, 0, 0); for (const m of l.meshes) { m.setMatrixAt(l.i, M); m.instanceMatrix.needsUpdate = true; } if (l.pool !== undefined) { pools.setMatrixAt(l.pool, M); pools.instanceMatrix.needsUpdate = true; } l.gone = true; if (l.y < 1) lampMapDone(shine(l.x + Math.sin(l.a) * 2.6, l.z + Math.cos(l.a) * 2.6, 19, -0.62)); }

export function updateCity(cam, far, treeNear) {
  U.time.value = G.time; U.night.value = G.night; const lit = U.lights.value = G.night * (G.power ?? 1); air.uLampOn.value = lit * lit * 1.5; mats.pool.opacity = lit * 0.95; pools && (pools.visible = lit > 0.05);
  stream(cam, far); const near = far * 0.27;
  for (const t of city.tiles) {
    const d = t.d, on = d < far; if (on !== t.group.visible) t.group.visible = on; if (!on || !t.big) continue; const far2 = d < far * 0.62;
    const close = d < near; if (close !== t.close) { t.close = close; if (t.small) for (const m of t.small) m.visible = close; for (const m of t.far) if (m.userData.trunk) m.visible = close && t.look === 1; }
    const look = d < treeNear ? 2 : far2 ? 1 : 0; if (look !== t.look) { t.look = look; for (const m of t.near) m.visible = look === 2; for (const m of t.far) m.visible = look === 1 && (close || !m.userData.trunk); for (const m of t.minor) m.visible = look > 0; if (t.lamps) for (const m of t.lamps) m.visible = look > 0; }
  }
}

// ---- What to build next, and what to throw away
let job = null, sorted = 0; const todo = []; const wipe = (l) => { if (l) for (const m of l) { m.removeFromParent(); if (m.isInstancedMesh) m.dispose(); else m.geometry.dispose(); } };
export const streaming = { rush: 0, also: null, slice: 2.5 };      // rush: a jump to another place is waiting for its streets. also: a second place to get ready
function stream(cam, far) {
  const near = far * 0.27, also = streaming.also;
  for (const t of city.tiles) { t.d = Math.max(Math.abs(cam.x - t.cx), Math.abs(cam.z - t.cz)) - TILE / 2; t.e = also ? Math.min(t.d, Math.max(Math.abs(also[0] - t.cx), Math.abs(also[1] - t.cz)) - TILE / 2) : t.d; }
  if (G.time - sorted > 0.35 || G.time < sorted || streaming.rush || !job) {
    sorted = G.time; todo.length = 0; for (const t of city.tiles) {
      if (t.e < far + 60) { if (!t.big) todo.push([t.e, t, 'big']); } else if (t.big && t.e > far + 300) { wipe(t.big); t.big = null; t.look = undefined; }
      if (t.e < near + 60) { if (!t.small) todo.push([t.e + (t.e < 40 ? 1 : 130), t, 'small']); } else if (t.small && t.e > near + 260) { wipe(t.small); t.small = null; }
    } todo.sort((a, b) => b[0] - a[0]);
  }
  if (streaming.rush) { const first = todo[todo.length - 1]; if (!job && (!first || first[0] > Math.min(far * 0.5, 420))) streaming.rush = 0; }
  const end = performance.now() + (streaming.rush ? 40 : streaming.slice);
  while (performance.now() < end) { if (!job) { const q = todo.pop(); if (!q) break; if (q[1][q[2]]) continue; job = makeTile(q[1], q[2]); job.t = q[1]; } if (job.next().done) { job.t.close = job.t.look = undefined; job = null; } }
}
// Everything the graphics card held is gone (phones do that when the browser was in the background): build it again
export function forget() { job = null; for (const t of city.tiles) { wipe(t.big); wipe(t.small); t.big = t.small = null; t.look = t.close = undefined; } }
