// The last step of every frame: smooth edges, scale up, sharpen, sun rays, film curve, colour.
import { THREE } from './core.js'; import { Pass, FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';

export class Final extends Pass {
  constructor() {
    super(); this.uniforms = { t: { value: null }, tRay: { value: null }, px: { value: new THREE.Vector2(1, 1) }, sun: { value: new THREE.Vector3() }, ray: { value: new THREE.Color(0, 0, 0) }, expo: { value: 1 }, night: { value: 0 }, wet: { value: 0 }, aspect: { value: 1.7 }, time: { value: 0 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.uniforms, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `varying vec2 v; uniform sampler2D t, tRay; uniform vec2 px; uniform vec3 sun, ray; uniform float expo, night, wet, aspect, time;
      vec3 g(vec2 p){ vec3 c = max(texture2D(t, p).rgb, 0.) * expo; return c / (1. + max(c.r, max(c.g, c.b))); }        // squeezed, so that a lamp does not make jagged edges
      vec3 un(vec3 c){ return c / max(1. - max(c.r, max(c.g, c.b)), .004); }
      float lu(vec3 c){ return dot(c, vec3(.299, .587, .114)); }
      vec3 film(vec3 c){ const mat3 A = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777), B = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); c = A * (c / .6); c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .432951) + .238081); return clamp(B * c, 0., 1.); }
      void main(){
        vec3 m = g(v), a = g(v + px * vec2(-.5, -.5)), b = g(v + px * vec2(.5, -.5)), c = g(v + px * vec2(-.5, .5)), d = g(v + px * vec2(.5, .5)); float M = lu(m), A = lu(a), B = lu(b), C = lu(c), E = lu(d);
        float lo = min(M, min(min(A, B), min(C, E))), hi = max(M, max(max(A, B), max(C, E))); vec3 o = m;
        if (hi - lo > max(.028, hi * .11)) { vec2 dir = vec2((C + E) - (A + B), (A + C) - (B + E)); float r = 1. / (min(abs(dir.x), abs(dir.y)) + max((A + B + C + E) * .03, .008)); dir = clamp(dir * r, -7., 7.) * px;
          vec3 p = .5 * (g(v + dir * (1. / 3. - .5)) + g(v + dir * (2. / 3. - .5))), q = p * .5 + .25 * (g(v - dir * .5) + g(v + dir * .5)); float Q = lu(q); o = (Q < lo || Q > hi) ? p : q; }
        else { vec3 s = g(v + px * vec2(1., 0.)) + g(v - px * vec2(1., 0.)) + g(v + px * vec2(0., 1.)) + g(v - px * vec2(0., 1.)); o = clamp(m + (m - s * .25) * .55, 0., .995); }
        vec3 h = un(o);
        if (ray.r > .001) { vec2 q = v, st = (sun.xy - v) * .085; float w = 1.; vec3 s = vec3(0.); for (int i = 0; i < 10; i++) { q += st; s += min(texture2D(tRay, q).rgb, vec3(1.5)) * w * step(abs(q.x - .5), .5) * step(abs(q.y - .5), .5); w *= .9; } h += s * ray * .1; }
        vec3 k = film(h); k = mix(k * 12.92, 1.055 * pow(max(k, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, k));
        float l = lu(k); k = mix(vec3(l), k, 1.1 - wet * .16 - night * .06);                                                       // colour strength
        k += (vec3(-.012, .004, .02) * (1. - l) * (1. - l) + vec3(.022, .008, -.018) * l * l) * (1. - wet);                    // cool shadows, warm lights
        k = mix(k, k * k * (3. - 2. * k), .16);                                                                                  // a little more contrast
        vec2 e = (v - .5) * vec2(min(aspect, 1.9) * .62, 1.); k *= 1. - smoothstep(.28, 1.05, dot(e, e) * 1.9) * .15;
        k += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)) + time)) - .5) / 255. * 1.6; gl_FragColor = vec4(k, 1.); }` });
    this.quad = new FullScreenQuad(this.material);
  }
  setSize(w, h) { this.uniforms.px.value.set(1 / w, 1 / h); this.uniforms.aspect.value = w / h; }
  render(renderer, write, read) { this.uniforms.t.value = read.texture; renderer.setRenderTarget(this.renderToScreen ? null : write); this.quad.render(renderer); }
  dispose() { this.material.dispose(); this.quad.dispose(); }
}
