import { lite } from './device.js';
// Weak Wi-Fi: ask again for a game file that did not arrive whole, up to five times, before giving up.
const ask = window.fetch.bind(window); const wait = (ms) => new Promise((r) => setTimeout(r, ms));
window.fetch = async (what, how) => {
  const url = new URL(what?.url ?? what, location.href); const own = url.protocol.startsWith('http') && url.origin === location.origin && (how?.method ?? what?.method ?? 'GET') === 'GET'; if (!own) return ask(what, how);
  for (let i = 0; ; i++) {
    try { const r = await ask(what?.clone ? what.clone() : what, how); if (r.status >= 500 && i < 4) throw new Error(`Status ${r.status}`); const body = await r.arrayBuffer(); return new Response([204, 304].includes(r.status) ? null : body, { status: r.status, statusText: r.statusText, headers: r.headers }); } catch (e) { if (i >= 4 || e.name === 'AbortError') throw e; await wait(500 * 2 ** i); }
  }
};
export async function image(src) { const u = URL.createObjectURL(await (await fetch(src)).blob()); const i = new Image(); i.src = u; try { await i.decode(); } finally { URL.revokeObjectURL(u); } return i; }
// Phones have less memory: there, pictures bigger than this many pixels are made smaller
export function fit(i, max) { const w = Math.max(i.width, i.height); if (!lite || w <= max) return i; const c = document.createElement('canvas'), k = max / w; c.width = Math.round(i.width * k); c.height = Math.round(i.height * k); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(i, 0, 0, c.width, c.height); i.close?.(); if (i.getContext) i.width = i.height = 0; return c; }
