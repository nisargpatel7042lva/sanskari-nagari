// Three little papers on the screen: the RTO memo, the speed-camera photo and the phone.
import { el } from './hud.js'; import { money, on } from '../core.js';
const ui = document.querySelector('#ui'); let ask = null, askEl = null;
export const asking = () => Boolean(ask);
export function askMemo({ title, lines, total, options, time = 16 }, done) {
  closeMemo(); const bar = el('i'); askEl = el('div', { id: 'memo' }, el('div', { class: 'h' }, el('b', { textContent: title }), el('span', { textContent: 'વડોદરા આર.ટી.ઓ.  ·  GJ-06' })), el('ul', {}, ...lines.map(([t, n]) => el('li', {}, el('span', { textContent: t }), el('b', { textContent: money(n) })))), el('div', { class: 'tot' }, el('span', { textContent: 'Total' }), el('b', { textContent: money(total) })), el('div', { class: 'op' }, ...options.map((o, i) => el('button', { type: 'button', onclick: () => pickOne(i) }, el('kbd', { class: 'key', textContent: String(i + 1) }), o))), el('div', { class: 'time' }, bar)); ui.append(askEl); bar.style.animationDuration = `${time}s`; ask = { n: options.length, done, t: time };
}
export function closeMemo() { askEl?.remove(); askEl = ask = null; }
function pickOne(i) { const a = ask; if (!a || i >= a.n) return; closeMemo(); a.done(i); }
on('key', (c) => { const m = /^(?:Digit|Numpad)([1-4])$/.exec(c); if (m && ask) pickOne(Number(m[1]) - 1); });
export function tickMemo(dt) { if (ask && (ask.t -= dt) <= 0) pickOne(0); }
let snap = null; export function photo(canvas, speed, limit, fine, place) {
  snap?.remove(); const c = el('canvas', { width: 420, height: 236 }); const g = c.getContext('2d'), k = Math.max(420 / canvas.width, 236 / canvas.height) * 1.25; g.filter = 'contrast(1.15) saturate(.55)'; g.drawImage(canvas, (420 - canvas.width * k) / 2, (236 - canvas.height * k) / 2, canvas.width * k, canvas.height * k); g.filter = 'none'; g.fillStyle = '#ffe14d'; g.font = '700 17px "Barlow Condensed"'; g.fillText(`CAM GJ-06  ${speed} km/h`, 12, 26); g.strokeStyle = '#ffe14d'; g.lineWidth = 2; g.strokeRect(160, 78, 100, 100);
  const e = snap = el('div', { id: 'photo' }, c, el('b', { textContent: `E-MEMO  ${money(fine)}` }), el('span', { textContent: `${speed} in a ${limit} zone, ${place}. Nice smile!` })); ui.append(e); setTimeout(() => e.remove(), 5200); const f = el('div', { id: 'flash' }); ui.append(f); setTimeout(() => f.remove(), 500);
}
let ph = null; export function phone(name, text, time) { ph?.remove(); const e = ph = el('div', { id: 'phone' }, el('i', { textContent: name[0] }), el('div', {}, el('b', { textContent: name }), el('span', { textContent: text }))); ui.append(e); setTimeout(() => e.remove(), time * 1000); }
