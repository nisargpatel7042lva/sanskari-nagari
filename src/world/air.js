// The air and the street light. Every material in the game gets both, because this file changes the engine's own fog code before anything is compiled.
import { THREE } from '../core.js';

export const air = {
  uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uSunGlow: { value: new THREE.Color(0, 0, 0) },
  uAir: { value: new THREE.Vector3(0.0004, 0.0008, 45) },          // haze everywhere, haze near the ground, how high that reaches (m)
  uSkyTop: { value: new THREE.Color() }, uSkyMid: { value: new THREE.Color() },
  uLampMap: { value: null }, uLampBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uLampOn: { value: 0 },
};
export const breathe = (s) => { Object.assign(s.uniforms, air); };   // a material with its own onBeforeCompile has to call this too
THREE.Material.prototype.onBeforeCompile = breathe;

const C = THREE.ShaderChunk;
C.fog_pars_vertex = '#ifdef USE_FOG\n varying vec3 vAir;\n#endif';
C.fog_vertex = '#ifdef USE_FOG\n vAir = (vec4(mvPosition.xyz, 0.) * viewMatrix).xyz;\n#endif';   // from the eye to here, in world directions
C.fog_pars_fragment = `#ifdef USE_FOG
  uniform vec3 fogColor; uniform float fogDensity; varying vec3 vAir; uniform vec3 uSunDir, uSunGlow, uAir; uniform sampler2D uLampMap; uniform vec4 uLampBox; uniform float uLampOn;
  vec3 airColour(vec3 d){ float s = max(dot(d, uSunDir), 0.); return fogColor + uSunGlow * (pow(s, 5.) * .2 + pow(s, 32.) * .28); }
  float airAmount(){ float l = length(vAir), k = vAir.y / uAir.z; float od = uAir.x * l + uAir.y * l * exp(-max(cameraPosition.y, 0.) / uAir.z) * (abs(k) < .01 ? 1. : (1. - exp(-k)) / k); od *= fogDensity; return 1. - exp(-pow(od, 1.5)); }
  vec3 lampLight(vec3 up){ vec3 p = cameraPosition + vAir; vec2 l = texture2D(uLampMap, (p.xz - uLampBox.xy) / uLampBox.zw).rg; float low = exp(-max(p.y, 0.) * .5); return (vec3(1., .69, .36) * l.r * smoothstep(12., 4.5, p.y) * (.42 + .58 * max(up.y, 0.)) + vec3(1., .82, .55) * l.g * (.35 + .65 * low) * smoothstep(8., 2., p.y)) * uLampOn; }
#endif`;
C.fog_fragment = '#ifdef USE_FOG\n gl_FragColor.rgb = mix(gl_FragColor.rgb, airColour(normalize(vAir)), airAmount());\n#endif';
C.emissivemap_fragment += '\n#if defined(USE_FOG) && ! defined(NO_LAMPS)\n if (uLampOn > .01) totalEmissiveRadiance += diffuseColor.rgb * lampLight(vec3(0., dot(normal, viewMatrix[1].xyz), 0.));\n#endif';

// Seen from above: how much lamp light (red) and shop light (green) falls on each 2.5 m of the city
const S = 2.5; let W = 0, H = 0, D = null, x0 = 0, z0 = 0, tex = null;
export function startLampMap([a, b, c, d]) { x0 = a; z0 = b; W = Math.ceil((c - a) / S); H = Math.ceil((d - b) / S); D = new Uint8Array(W * H * 2); tex = new THREE.DataTexture(D, W, H, THREE.RGFormat, THREE.UnsignedByteType); tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.unpackAlignment = 1; air.uLampMap.value = tex; air.uLampBox.value.set(x0, z0, W * S, H * S); }
export function shine(x, z, r, power, ch = 0) {   // power below 0 takes the light away again
  const cx = (x - x0) / S - 0.5, cz = (z - z0) / S - 0.5, R = r / S; const j0 = Math.max(0, Math.ceil(cz - R)), j1 = Math.min(H - 1, Math.floor(cz + R));
  for (let j = j0; j <= j1; j++) for (let i = Math.max(0, Math.ceil(cx - R)); i <= Math.min(W - 1, Math.floor(cx + R)); i++) { const q = 1 - ((i - cx) ** 2 + (j - cz) ** 2) / (R * R); if (q > 0) { const k = (j * W + i) * 2 + ch; D[k] = Math.max(0, Math.min(255, D[k] + power * q * q * 255)); } } return [j0, j1];
}
export function lampMapDone(rows) { if (rows) { tex.clearUpdateRanges(); tex.addUpdateRange(rows[0] * W * 2, (rows[1] - rows[0] + 1) * W * 2); } tex.needsUpdate = true; }
