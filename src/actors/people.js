// People (Microsoft Rocketbox, MIT) and animals: loading, animation and arm control.
import { THREE, clamp, rand } from '../core.js'; import { lite } from '../device.js'; import { fit } from '../net.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';

const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
const MEN = ['Male_Adult_02', 'Male_Adult_03', 'Male_Adult_05', 'Male_Adult_07', 'Male_Adult_08', 'Male_Adult_14', 'Male_Adult_15', 'Male_Adult_17', 'Business_Male_04', 'Business_Male_06'];
const WOMEN = ['Female_Adult_02', 'Female_Adult_03', 'Female_Adult_05', 'Female_Adult_06', 'Female_Adult_07', 'Female_Adult_08', 'Female_Adult_09', 'Business_Female_04'];
export const HERO = 'Male_Adult_05', COP = 'Police_Male_01';
export const kinds = {}; export const crowd = []; const clips = { m: {}, f: {} }; export const beasts = {}; const seated = {};
const REST = { m: 0.8952, f: 0.9233 };

// Enough people to start with. The others walk in later, see morePeople.
const FIRST = ['Male_Adult_02', 'Business_Male_06', 'Female_Adult_06', 'Female_Adult_02']; const men = lite ? ['Male_Adult_02', 'Male_Adult_08', 'Male_Adult_15', 'Male_Adult_17', 'Business_Male_06'] : MEN, women = lite ? ['Female_Adult_02', 'Female_Adult_06', 'Female_Adult_09', 'Female_Adult_05'] : WOMEN;
const person = async (k) => prepare(k, (await loader.loadAsync(`./models/people/${k}.${k === HERO ? 'mid' : 'low'}.glb`)).scene, WOMEN.includes(k) ? 'f' : 'm');
const animal = async (k) => { const [g, map] = await Promise.all([loader.loadAsync(`./models/animals/${k}.glb`), k === 'horse' ? null : new THREE.TextureLoader().loadAsync(`./models/animals/${k}.webp`)]); if (map) { map.colorSpace = THREE.SRGBColorSpace; map.flipY = true; } const mat = map ? new THREE.MeshStandardMaterial({ map, roughness: 0.9 }) : new THREE.MeshStandardMaterial({ color: 0x17181a, roughness: 0.38, metalness: 0.75 }); g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.material = mat; } }); beasts[k] = g.scene; };
export async function loadPeople(progress) {
  let n = 0; const tick = (x) => { progress(++n / (FIRST.length + 7)); return x; };
  const [moves, am, af] = await Promise.all([fetch('./models/people/moves.json').then((r) => r.json()).then(tick), loader.loadAsync('./models/people/anims-male.glb').then(tick), loader.loadAsync('./models/people/anims-female.glb').then(tick), ...[...FIRST, HERO, COP].map((k) => person(k).then(tick)), ...['cow_brown', 'dog'].map((k) => animal(k).then(tick))]);
  for (const c of am.animations) clips.m[c.name] = c; for (const c of af.animations) clips.f[c.name] = c;
  for (const [k, c] of Object.entries(moves)) {
    const t = Array.from({ length: c.n }, (_, i) => (i / (c.n - 1)) * c.dur); const tr = [];
    for (const [b, v] of Object.entries(c.tr)) if (b === 'y') { const p = []; for (const y of v) p.push(0, y, 0); tr.push(new THREE.VectorKeyframeTrack('Bip01_Pelvis.position', t, p)); } else tr.push(new THREE.QuaternionKeyframeTrack(`${b}.quaternion`, t, v));
    clips[k[0]][k.slice(2)] = new THREE.AnimationClip(k, c.dur, tr);
  }
  for (const [k, c] of Object.entries(clips.m)) clips.f[k] ??= c; for (const [k, c] of Object.entries(clips.f)) clips.m[k] ??= c;
  crowd.push(...FIRST);
}
// While you play: the rest of the crowd and the animals, one after the other
export async function morePeople(ready) {
  for (const k of ['cow_black', 'goat', 'bull', ...[...men, ...women].filter((q) => !kinds[q]), 'horse']) try { const who = /_Adult_|Business/.test(k); await (who ? person(k) : animal(k)); await ready(who ? kinds[k].scene : beasts[k]); if (who) crowd.push(k); } catch (e) { console.error(`${k} did not come`, e); }
}
function prepare(k, scene, sex) { scene.traverse((o) => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; o.frustumCulled = true; if (o.morphTargetInfluences) o.morphTargetInfluences.fill(0); for (const m of [o.material].flat()) { m.envMapIntensity = 0.7; m.roughness = Math.max(0.6, m.roughness); m.metalness = 0; for (const n of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap']) if (lite && m[n]?.image) m[n].image = fit(m[n].image, k === HERO && n === 'map' ? 1024 : 512); } if (o.isSkinnedMesh) { o.geometry.computeBoundingSphere(); o.geometry.boundingSphere.radius *= 1.6; } }); kinds[k] = { scene, sex }; }

const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), va = new THREE.Vector3(), vb = new THREE.Vector3(), vc = new THREE.Vector3(), vt = new THREE.Vector3(), vd = new THREE.Vector3(), vp = new THREE.Vector3();
// Turns a bone by a rotation given in world directions
export function turnBone(bone, qWorld) { bone.parent.getWorldQuaternion(q2); bone.quaternion.premultiply(q1.copy(q2).invert().multiply(qWorld).multiply(q2)); bone.updateMatrixWorld(true); }
const Qx = new THREE.Quaternion();

export class Human {
  constructor(kind) {
    if (!kinds[kind]) kind = crowd[0]; this.kind = kind; const k = kinds[kind]; this.sex = k.sex; this.root = new THREE.Group(); this.body = clone(k.scene); this.root.add(this.body); this.bones = {}; this.skins = []; this.body.traverse((o) => { if (o.isBone) this.bones[o.name.replace('Bip01_', '')] = o; if (o.isBone && !o.parent.isBone) o.visible = false; if (o.isSkinnedMesh) { o.bindMode = 'attached'; this.skins.push(o); } });
    this.mixer = new THREE.AnimationMixer(this.body); this.scale = this.bones.Pelvis.position.length() / REST[this.sex] || 1; this.actions = {}; this.reach = { L: 0, R: 0 }; this.goal = { L: new THREE.Vector3(), R: new THREE.Vector3() }; this.play('idle_breathe', 0);
  }
  action(n) { return (this.actions[n] ??= (() => { const c = clips[this.sex][n].clone(); for (const t of c.tracks) if (/Pelvis\.position$/.test(t.name)) for (let i = 0; i < t.values.length; i++) t.values[i] = i % 3 === 1 ? t.values[i] * this.scale : 0; const a = this.mixer.clipAction(c); if (/dance|cheer|wave|angry/.test(n)) a.setLoop(THREE.LoopPingPong, Infinity); return a; })()); }
  play(n, fade = 0.18, speed = 1) { if (this.now !== n) { const a = this.action(n).reset().setEffectiveWeight(1).play(); if (this.now && fade) a.crossFadeFrom(this.action(this.now), fade, false); else if (this.now) this.action(this.now).stop(); this.now = n; } this.action(n).timeScale = speed; }
  // Stand straight, as the start of a pose made by hand. The mixer only writes what changed, so the pose is kept here and put back each time
  stand() { if (this.now !== 'idle_breathe') this.play('idle_breathe', 0); if (!this.rest) { const c = clips[this.sex].idle_breathe; this.rest = []; for (const t of c.tracks) { const [n, w] = t.name.split('.'), b = this.bones[n.replace('Bip01_', '')]; if (b && w === 'quaternion') this.rest.push([b, new THREE.Quaternion().fromArray(t.values)]); else if (b && w === 'position') this.rest.y = t.values[1] * this.scale; } } for (const [b, q] of this.rest) b.quaternion.copy(q); if (this.rest.y !== undefined) this.bones.Pelvis.position.set(0, this.rest.y, 0); }
  update(dt) { this.mixer.update(dt); const p = this.bones.Pelvis.position; p.x = 0; p.z = 0; }
  // Moves a hand to a place given in the space of the root (x left, y up, z forward)
  hand(side, x, y, z, w = 1) {
    const B = this.bones, up = B[side + '_UpperArm'], fo = B[side + '_Forearm'], ha = B[side + '_Hand']; if (!up || w <= 0) return; this.root.updateMatrixWorld(true); vt.set(x, y, z).applyMatrix4(this.root.matrixWorld); up.getWorldPosition(va); fo.getWorldPosition(vb); ha.getWorldPosition(vc);
    if (w < 1) vt.lerpVectors(vc, vt, w); const a = va.distanceTo(vb), b = vb.distanceTo(vc); vd.subVectors(vt, va); const d = clamp(vd.length(), 0.05, (a + b) * 0.998); vd.normalize();
    vp.set(side === 'L' ? 0.55 : -0.55, -1, -0.25).transformDirection(this.root.matrixWorld); vp.addScaledVector(vd, -vp.dot(vd)).normalize(); const cos = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1), sin = Math.sqrt(1 - cos * cos); const el = new THREE.Vector3().copy(va).addScaledVector(vd, a * cos).addScaledVector(vp, a * sin);
    turnBone(up, Qx.setFromUnitVectors(vb.sub(va).normalize(), el.clone().sub(va).normalize())); fo.getWorldPosition(vb); ha.getWorldPosition(vc); vt.copy(va).addScaledVector(vd, d); turnBone(fo, Qx.setFromUnitVectors(vc.sub(vb).normalize(), vt.sub(vb).normalize()));
  }
  // The same for an ankle. The foot keeps the angle it had, so it stays flat on the ground
  foot(side, x, y, z) {
    const B = this.bones, th = B[side + '_Thigh'], ca = B[side + '_Calf'], fo = B[side + '_Foot']; if (!th || !fo) return; this.root.updateMatrixWorld(true); const flat = fo.getWorldQuaternion(new THREE.Quaternion()); vt.set(x, y, z).applyMatrix4(this.root.matrixWorld); th.getWorldPosition(va); ca.getWorldPosition(vb); fo.getWorldPosition(vc);
    const a = va.distanceTo(vb), b = vb.distanceTo(vc); vd.subVectors(vt, va); const d = clamp(vd.length(), 0.05, (a + b) * 0.998); vd.normalize(); vp.set(side === 'L' ? 0.14 : -0.14, 0, 1).transformDirection(this.root.matrixWorld); vp.addScaledVector(vd, -vp.dot(vd)).normalize(); const cos = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1), knee = new THREE.Vector3().copy(va).addScaledVector(vd, a * cos).addScaledVector(vp, a * Math.sqrt(1 - cos * cos));
    turnBone(th, Qx.setFromUnitVectors(vb.sub(va).normalize(), knee.sub(va).normalize())); ca.getWorldPosition(vb); fo.getWorldPosition(vc); vt.copy(va).addScaledVector(vd, d); turnBone(ca, Qx.setFromUnitVectors(vc.sub(vb).normalize(), vt.sub(vb).normalize())); fo.quaternion.copy(ca.getWorldQuaternion(q2).invert().multiply(flat)); fo.updateMatrixWorld(true);
  }
  twist(a, bone = 'Spine1') { this.root.updateMatrixWorld(true); if (this.bones[bone]) turnBone(this.bones[bone], Qx.setFromAxisAngle(va.set(0, 1, 0), a)); }
  lean(a, bone = 'Spine') { this.root.updateMatrixWorld(true); turnBone(this.bones[bone], Qx.setFromAxisAngle(va.set(1, 0, 0).transformDirection(this.root.matrixWorld), a)); }
  // Far away people have no shadow and very far ones are not drawn
  far(d) { const s = d < 45; if (s !== this.shaded) { this.shaded = s; for (const o of this.skins) o.castShadow = s; } this.body.visible = d < 150; }
  dispose() { this.mixer.stopAllAction(); this.root.removeFromParent(); this.body.traverse((o) => o.isSkinnedMesh && o.skeleton.dispose()); }
}

// A person frozen in a sitting pose, cheap enough to put on every vehicle in the traffic.
const poses = { ride: { L: [0.3, 0.74, 0.62], R: [-0.3, 0.74, 0.62], lean: 0.07 }, drive: { L: [0.17, 0.98, 0.42], R: [-0.17, 0.98, 0.42], lean: -0.06 }, sit: { L: [0.16, 0.62, 0.3], R: [-0.16, 0.62, 0.3], lean: 0.02 } };
export function sitter(kind, pose) {
  const key = kind + pose; if (!seated[key]) {
    const h = new Human(kind); h.play('sit_chair_idle', 0); h.update(rand(5)); h.lean(poses[pose].lean); h.hand('L', ...poses[pose].L); h.hand('R', ...poses[pose].R); h.root.updateMatrixWorld(true); const parts = [];
    h.body.traverse((o) => { if (!o.isMesh) return; const g = o.geometry, n = g.attributes.position.count; const p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { o.getVertexPosition(i, va); va.applyMatrix4(o.matrixWorld); p.set([va.x, va.y, va.z], i * 3); } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(p, 3)); q.setAttribute('uv', g.attributes.uv); q.setIndex(g.index); q.computeVertexNormals(); q.groups = g.groups; q.computeBoundingSphere(); parts.push([q, o.material]); });
    seated[key] = parts; h.dispose();
  }
  const r = new THREE.Group(); for (const [g, m] of seated[key]) { const k = new THREE.Mesh(g, m); k.castShadow = true; r.add(k); } return r;
}

// ---- Animals walk by swinging their legs
export class Beast {
  constructor(kind) { this.kind = kind; this.root = new THREE.Group(); this.body = clone(beasts[kind] ?? beasts[kind === 'goat' ? 'dog' : 'cow_brown']); this.root.add(this.body); this.body.traverse((o) => { if (o.isBone && !o.parent.isBone) o.visible = false; }); this.legs = []; const find = (re) => { let b = null; this.body.traverse((o) => { if (o.isBone && re.test(o.name)) b ??= o; }); return b; }; for (const [re, ph, k] of [[/_L_Thigh$/, 0, 1], [/_R_Thigh$/, Math.PI, 1], [/_L_UpperArm$/, Math.PI * 1.1, 1], [/_R_UpperArm$/, 0.1, 1], [/_L_Calf$/, 0.9, 0.6], [/_R_Calf$/, Math.PI + 0.9, 0.6], [/_L_Forearm$/, Math.PI * 1.1 + 0.9, -0.5], [/_R_Forearm$/, 1, -0.5]]) { const b = find(re); if (b) this.legs.push({ b, rest: b.quaternion.clone(), ph, k }); } this.neck = find(/_Neck$/); if (this.neck) this.neckRest = this.neck.quaternion.clone(); this.tail = find(/_Tail1$/); if (this.tail) this.tailRest = this.tail.quaternion.clone(); this.t = rand(9); this.swing = 0; }
  update(dt, speed, gait = 3.2) { this.t += dt; this.swing += (clamp(speed / 1.2) - this.swing) * Math.min(1, dt * 4); this.step = (this.step ?? 0) + dt * Math.max(speed * gait, 0); const ax = va.set(1, 0, 0).transformDirection(this.root.matrixWorld); for (const l of this.legs) { l.b.quaternion.copy(l.rest); if (this.swing > 0.02) turnBone(l.b, Qx.setFromAxisAngle(ax, Math.sin(this.step + l.ph) * 0.5 * l.k * this.swing * Math.min(1.5, 0.7 + speed * 0.12))); } if (this.neck) { this.neck.quaternion.copy(this.neckRest); turnBone(this.neck, Qx.setFromAxisAngle(ax, Math.sin(this.t * 0.7) * 0.09 + (this.nod ?? 0))); } if (this.tail) { this.tail.quaternion.copy(this.tailRest); turnBone(this.tail, Qx.setFromAxisAngle(vb.set(0, 0, 1).transformDirection(this.root.matrixWorld), Math.sin(this.t * 2.1) * 0.35)); } }
}
