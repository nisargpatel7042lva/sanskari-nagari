// Phones and tablets: a stick under the left thumb, buttons under the right one, and the rest of the glass turns the camera.
import { G, clamp, emit, on } from '../core.js'; import { input, keys, mouse, stick } from '../game/input.js'; import { nearVehicle, player } from '../game/player.js'; import { run } from '../game/kit.js'; import { current } from './garba.js'; import { $, el, hint } from './hud.js';
const PAD = {}; let root, knob, base, thumb = null, eye = null, near = false, tick = 0, mode = ''; const R = 52, held = new Map();
const press = (code) => { if (code !== 'Mouse0') keys.add(code); emit('key', code); }, release = (code) => { keys.delete(code); emit('keyup', code); };
const foot = () => mode === 'foot', car = () => mode === 'car', out = () => foot() || car();
const LIST = [ // name, what it says, which key it stands for, when it shows
  ['go', 'GO', 'KeyW', car], ['stop', 'BRAKE', 'KeyS', car], ['drift', 'DRIFT', 'Space', car], ['horn', 'HORN', 'KeyH', car], ['out', 'GET OUT', 'KeyF', car], ['radio', '♫', 'KeyR', car],
  ['hit', 'HIT', 'Mouse0', foot], ['jump', 'JUMP', 'Space', foot], ['in', 'GET IN', 'KeyF', () => foot() && near], ['throw', 'CHAPPAL', 'KeyQ', out], ['use', 'USE', 'KeyE', () => out() && hint.key === 'KeyE'], ['garba', 'GARBA', 'KeyG', foot], ['view', 'VIEW', 'KeyC', out],
  ['pull', 'KHEENCH', 'Space', () => mode === 'kite'], ['memo', 'MEMO', 'Digit1', () => mode === 'raja'], ['pass', 'JAVA DO', 'Digit2', () => mode === 'raja'], ['pause', 'II', 'Escape', () => mode !== ''],
];
function button([name, text, code]) {
  const b = el('button', { type: 'button', class: `tb ${name} hide`, textContent: text, 'aria-label': name === 'pause' ? 'Pause' : name === 'radio' ? 'Radio' : text }); PAD[name] = b; const up = () => { if (held.get(b) === undefined) return; held.delete(b); b.classList.remove('down'); release(code); };
  b.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); try { b.setPointerCapture(e.pointerId); } catch { /* the finger is already gone */ } held.set(b, code); b.classList.add('down'); navigator.vibrate?.(8); press(code); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, up); b.up = up; return b;
}
function letGo() { for (const b of held.keys()) b.up(); thumb = eye = null; stick.x = stick.y = 0; stick.run = mouse.held = false; root.classList.remove('move'); }
export function startTouch() {
  knob = el('i'); base = el('div', { id: 'stick' }, knob); root = el('div', { id: 'pad', class: 'hide' }, base, ...LIST.map(button)); $('#ui').before(root);
  root.addEventListener('pointerdown', (e) => {
    e.preventDefault(); const g = current(); if (g) { g.press(clamp((e.clientX / innerWidth) * 4 | 0, 0, 3)); navigator.vibrate?.(8); return; } try { root.setPointerCapture(e.pointerId); } catch { /* the finger is already gone */ }
    if (e.clientX < innerWidth * 0.45 && !thumb) { const m = R + 14; thumb = { id: e.pointerId, x: Math.max(m, e.clientX), y: Math.min(innerHeight - m, e.clientY) }; base.style.left = `${thumb.x}px`; base.style.top = `${thumb.y}px`; root.classList.add('move'); move(e); } else if (!eye) { eye = { id: e.pointerId, x: e.clientX, y: e.clientY }; mouse.held = true; }
  });
  root.addEventListener('pointermove', (e) => { if (thumb?.id === e.pointerId) move(e); else if (eye?.id === e.pointerId) { const k = 2.1 * input.sens * clamp(812 / innerWidth, 0.7, 1.3); mouse.dx += (e.clientX - eye.x) * k; mouse.dy += (e.clientY - eye.y) * k; eye.x = e.clientX; eye.y = e.clientY; } });
  for (const n of ['pointerup', 'pointercancel']) root.addEventListener(n, (e) => { if (thumb?.id === e.pointerId) { thumb = null; stick.x = stick.y = 0; stick.run = false; root.classList.remove('move'); knob.style.transform = ''; base.style.left = base.style.top = ''; } else if (eye?.id === e.pointerId) { eye = null; mouse.held = false; } });
  for (const n of ['contextmenu', 'dblclick', 'gesturestart']) document.addEventListener(n, (e) => { if (e.target.tagName !== 'INPUT') e.preventDefault(); }); document.addEventListener('touchmove', (e) => { if (e.touches.length > 1) e.preventDefault(); }, { passive: false });
  $('#mini').addEventListener('click', () => emit('key', 'KeyM')); $('#help').addEventListener('click', () => { const k = hint.key; if (k) { press(k); release(k); } }); on('crash', (v, f) => { if (v.driver === 'player' && f > 5) navigator.vibrate?.(Math.min(90, f * 5)); });
}
function move(e) { let x = e.clientX - thumb.x, y = e.clientY - thumb.y; const d = Math.hypot(x, y) || 1, k = Math.min(1, d / R); x = (x / d) * k; y = (y / d) * k; knob.style.transform = `translate(${x * R}px,${y * R}px)`; const soft = (v) => (Math.abs(v) < 0.12 ? 0 : Math.sign(v) * ((Math.abs(v) - 0.12) / 0.88) ** 1.25); thumb.sx = soft(x); thumb.sy = soft(-y); stick.run = d > R * 1.25; }
export function touchFrame() {
  if (!root) return; const g = current(), was = mode; mode = G.state !== 'play' ? '' : g ? 'garba' : run.job?.id === 'raja' ? 'raja' : run.job?.pad ? run.job.pad : player.car ? 'car' : 'foot'; tick -= 1; if (tick < 0) { tick = 8; near = mode === 'foot' && !player.carry && Boolean(nearVehicle()); }
  if (was !== mode) { if (!mode || mode === 'garba') letGo(); root.classList.toggle('hide', !mode); root.className = `${mode ? '' : 'hide'} ${mode}`.trim(); } if (!mode) return;
  for (const [name, , , show] of LIST) { const b = PAD[name], s = Boolean(show()); if (b.shown !== s) { b.shown = s; b.classList.toggle('hide', !s); if (!s) b.up(); } }
  if (thumb) { stick.x = thumb.sx; stick.y = mode === 'car' ? (keys.has('KeyW') || keys.has('KeyS') ? 0 : thumb.sy > 0.55 ? 1 : thumb.sy < -0.7 ? -1 : 0) : thumb.sy; }
}
