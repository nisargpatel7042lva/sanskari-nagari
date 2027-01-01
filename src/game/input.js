import { clamp, emit } from '../core.js'; import { touch } from '../device.js';
export const keys = new Set(); export const mouse = { dx: 0, dy: 0, down: false, locked: false }; export const input = { on: true, sens: 1 }; export const stick = { x: 0, y: 0, run: false };     // the stick on the glass, see ui/touch.js
const eat = new Set(['Space', 'Tab', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'KeyF', 'Slash', 'Quote', 'F1']);
export function startInput(canvas) {
  addEventListener('keydown', (e) => { if (e.target.tagName === 'INPUT') return; if (e.ctrlKey || e.metaKey) return; if (eat.has(e.code)) e.preventDefault(); if (e.repeat) return; keys.add(e.code); emit('key', e.code); });
  addEventListener('keyup', (e) => { keys.delete(e.code); emit('keyup', e.code); }); addEventListener('blur', () => { keys.clear(); mouse.down = false; emit('blur'); });
  canvas.addEventListener('mousedown', (e) => { if (!input.on) return; if (!mouse.locked) lock(canvas); else { if (e.button === 0) { mouse.down = true; emit('key', 'Mouse0'); } if (e.button === 2) emit('key', 'KeyQ'); } }); addEventListener('mouseup', () => { mouse.down = false; }); canvas.addEventListener('contextmenu', (e) => e.preventDefault());
  addEventListener('mousemove', (e) => { if (!mouse.locked) return; mouse.dx += clamp(e.movementX, -150, 150) * input.sens; mouse.dy += clamp(e.movementY, -150, 150) * input.sens; });
  document.addEventListener('pointerlockchange', () => { const was = mouse.locked; mouse.locked = document.pointerLockElement === canvas; if (was && !mouse.locked) emit('unlocked'); });
}
export function lock(canvas) { if (touch) return; try { canvas.requestPointerLock()?.catch?.(() => {}); } catch { /* the browser said no; the arrow keys still turn the camera */ } }
export const unlock = () => document.exitPointerLock?.();
const any = (...k) => k.some((c) => keys.has(c));
export const axis = { get x() { return (any('KeyD') ? 1 : 0) - (any('KeyA') ? 1 : 0) || stick.x || pad(0); }, get y() { return (any('KeyW') ? 1 : 0) - (any('KeyS') ? 1 : 0) || stick.y || -pad(1); }, get run() { return any('ShiftLeft', 'ShiftRight') || stick.run || padB(1) || padB(4); }, get hand() { return any('Space') || padB(1); }, get gas() { return padB(7, true); }, get back() { return padB(6, true); } };
const padNow = () => navigator.getGamepads?.()?.find((p) => p?.connected && p.mapping === 'standard'); const pad = (i) => { const v = padNow()?.axes[i] ?? 0; return Math.abs(v) > 0.16 ? v : 0; }; const padB = (i, val) => { const b = padNow()?.buttons[i]; return val ? b?.value ?? 0 : Boolean(b?.pressed); };
const PADKEY = { 3: 'KeyF', 2: 'Mouse0', 0: 'Space', 10: 'KeyH', 8: 'KeyM', 9: 'Escape', 14: 'KeyR', 15: 'KeyE', 5: 'KeyQ', 11: 'KeyC', 12: 'KeyG' }; const held = {};
export function pollPad(dt) { const p = padNow(); if (!p) return; mouse.dx += pad(2) * 900 * dt; mouse.dy += pad(3) * 600 * dt; for (const [i, k] of Object.entries(PADKEY)) { const d = p.buttons[i]?.pressed; if (d && !held[i]) { if (k !== 'Mouse0') keys.add(k); emit('key', k); } if (!d && held[i]) { keys.delete(k); emit('keyup', k); } held[i] = d; } }
export function arrows(dt) { mouse.dx += ((keys.has('ArrowRight') ? 1 : 0) - (keys.has('ArrowLeft') ? 1 : 0)) * 950 * dt; mouse.dy += ((keys.has('ArrowDown') ? 1 : 0) - (keys.has('ArrowUp') ? 1 : 0)) * 500 * dt; }
