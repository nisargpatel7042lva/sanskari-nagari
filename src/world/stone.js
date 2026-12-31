// What the landmarks are made of. Their files hold only shapes, colours and how much daylight reaches each corner; the brick, stone and tile pictures are shared by all of them.
import { THREE } from '../core.js'; import { U } from './city.js'; import { breathe } from './air.js'; import { lite } from '../device.js'; import { fit } from '../net.js';
const KINDS = { brick: [.93, 1.1, 1.15, 1], ybrick: [.9, .9, 1.25, .8, 'brick'], stone: [.86, .9, 1.4, 1], smooth: [.88, .7, 1.45, .5], carved: [.86, 1.2, 1.6, .7], tiles: [.9, 1.1, 1.3, 1], glass: [.12, 0, 1], metal: [.32, 0, 1] };   // roughness, how deep the relief is, brightness, how much weather it shows, whose relief
const tex = {}, load = new THREE.TextureLoader(); const pic = (n, srgb) => tex[n] ??= (() => { const t = load.load(`./tex/b_${n}.webp`, (q) => { q.image = fit(q.image, 512); q.needsUpdate = true; }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.repeat.setScalar(1 / 256); t.anisotropy = lite ? 2 : 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; })();
const made = {};
export function material(kind, power) {
  return made[kind + power] ??= (() => {
    const [rough, deep, bright, worn, relief] = KINDS[kind], flat = kind === 'glass' || kind === 'metal', m = new THREE.MeshStandardMaterial({ roughness: rough, metalness: kind === 'metal' ? .9 : 0, vertexColors: true, name: kind }); m.color.setScalar(bright); m.envMapIntensity = kind === 'glass' ? 1.3 : kind === 'metal' ? 1.1 : .75;
    if (!flat) { m.map = pic(kind, true); m.normalMap = pic((relief ?? kind) + '_n'); m.normalScale.set(deep, -deep); }
    m.onBeforeCompile = (s) => {
      breathe(s); s.uniforms.uNight = U.lights;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt; varying vec3 vOut;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt = (modelMatrix * vec4(position, 1.)).xyz; vOut = normalize(mat3(modelMatrix) * normal);');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform float uNight; varying vec3 vAt; varying vec3 vOut;
float flood(vec3 n){ return .14 + .95 * max(dot(n, vec3(.58, -.36, .73)), 0.) + .7 * max(dot(n, vec3(-.86, -.36, .36)), 0.) + .8 * max(dot(n, vec3(.2, -.4, -.89)), 0.); }     // three rows of lamps on the ground
float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }`)
        .replace('#include <color_fragment>', `#include <color_fragment>
float shut = vColor.a;` + (kind === 'metal' ? `
{ float big = n3(vAt * .9), fine = n3(vAt * 5.); diffuseColor.rgb *= mix(vec3(.30, .26, .24), vec3(1.), smoothstep(.02, .7, shut)) * (.72 + .36 * big + .12 * fine); }` : flat ? '' : `
{ float big = n3(vAt * .35), run = n3(vec3(vAt.x * 2.6, vAt.y * .22, vAt.z * 2.6)), fine = n3(vAt * 3.1); float side = 1. - abs(vOut.y);
  float soot = smoothstep(.56, .86, run * .75 + big * .35) * side * .34 + smoothstep(.6, .15, shut) * (.18 + .3 * fine) + max(vOut.y, 0.) * smoothstep(.35, .8, big * .6 + fine * .4) * .4 + exp(-max(vAt.y, 0.) * 1.1) * (.2 + .25 * fine) * side;
  diffuseColor.rgb *= (.9 + .2 * big) * mix(vec3(1.), vec3(.42, .38, .34), clamp(soot * ${worn.toFixed(2)}, 0., .75)); }`))
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>' + (kind === 'metal' ? '\nroughnessFactor += .22 * n3(vAt * 2.3) + .12 * n3(vAt * 9.);' : ''))
        .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nfloat ao = .22 + .78 * clamp(shut * 1.12, 0., 1.); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectSpecular *= ao; reflectedLight.directDiffuse *= .72 + .28 * ao;')
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n` + (kind === 'glass' ? 'float lit = (vColor.b - .04) * 100.; totalEmissiveRadiance += vec3(1., .6 + .06 * lit, .26 + .1 * lit) * uNight * step(.45, lit) * (.3 + .3 * lit + .22 * n3(vAt * 1.4));' : `totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .74, .42) * uNight * ${power.toFixed(3)} * (.6 + .95 * exp(-max(vAt.y, 0.) * .045)) * (.3 + .7 * shut) * flood(inverseTransformDirection(normal, viewMatrix));`));
    }; m.customProgramCacheKey = () => 'stone' + kind + power; return m;
  })();
}
