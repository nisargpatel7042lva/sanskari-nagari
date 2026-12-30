// Everything painted by code: building fronts, shop signs, hoardings, leaves.
import { image } from '../net.js'; import { THREE, rng } from '../core.js';

const canvas = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
export const FONT = '"Baloo Bhai 2", "Nirmala UI", sans-serif';
const S = 512;                            // one bay of one floor, 3.2 m
export const LAY = { grille: 0, balcony: 1, flats: 2, office: 3, glass: 4, haveli: 5, bungalow: 6, shed: 7, shutters: 8, shops: 9, doors: 10, lobby: 11, wall: 12, arches: 13, arcade: 14, plain: 15 };

// Alpha tells the shader what a pixel is: 255 = painted wall (takes the colour of the building), 170 = keeps its own colour, 0-40 = glass.
class Bay {
  constructor(g, x, y, r) { this.g = g; this.x = x; this.y = y; this.r = r; }
  box(x, y, w, h, c) { this.g.fillStyle = c; this.g.fillRect(this.x + x * S, this.y + y * S, w * S, h * S); }
  wall(x, y, w, h, v) { this.kind.push([x, y, w, h, 255]); this.box(x, y, w, h, `rgb(${v},${v},${v})`); }
  own(x, y, w, h, c) { this.kind.push([x, y, w, h, 170]); this.box(x, y, w, h, c); }
  glass(x, y, w, h, c = '#1d2a33') { this.kind.push([x, y, w, h, 12]); const q = this.g.createLinearGradient(this.x, this.y + y * S, this.x + w * S * .5, this.y + (y + h) * S); q.addColorStop(0, '#4c5f6b'); q.addColorStop(.5, c); q.addColorStop(1, '#111a20'); this.g.fillStyle = q; this.g.fillRect(this.x + x * S, this.y + y * S, w * S, h * S); }
  shade(x, y, w, h, a = .35) { const q = this.g.createLinearGradient(0, this.y + y * S, 0, this.y + (y + h) * S); q.addColorStop(0, `rgba(0,0,0,${a})`); q.addColorStop(1, 'rgba(0,0,0,0)'); this.g.fillStyle = q; this.g.fillRect(this.x + x * S, this.y + y * S, w * S, h * S); }
  bars(x, y, w, h, n, c, t = .008) { for (let i = 0; i <= n; i++) this.own(x + (w * i) / n - t / 2, y, t, h, c); }
  rails(x, y, w, h, n, c, t = .008) { for (let i = 0; i <= n; i++) this.own(x, y + (h * i) / n - t / 2, w, t, c); }
  // A window: frame, panes, sill, sunshade
  window(x, y, w, h, { frame = '#e9e6de', panes = 2, grille = false, shade = true, curtain = true } = {}) {
    const r = this.r; this.wall(x - .03, y - .03, w + .06, h + .06, 205); this.own(x - .012, y - .012, w + .024, h + .024, frame); this.glass(x, y, w, h);
    if (curtain && r() < .6) { const c = ['#a8542f', '#c9a15a', '#5f7d6a', '#8a3d4e', '#d8cdb4', '#476a86'][(r() * 6) | 0]; const cw = w * (.2 + r() * .3); this.own(x, y, cw, h, c); for (let i = 0; i < 4; i++) this.box(x + (cw * (i + .5)) / 4, y, .008, h, 'rgba(0,0,0,.25)'); }
    for (let i = 1; i < panes; i++) this.own(x + (w * i) / panes - .008, y, .016, h, frame);
    if (grille) { const c = ['#3b3b3b', '#efe9dc', '#5a4632'][(r() * 3) | 0]; this.bars(x, y, w, h, Math.round(w / .055), c, .007); this.rails(x, y, w, h, 4, c, .008); }
    this.wall(x - .05, y + h + .012, w + .1, .035, 235); this.shade(x - .04, y + h + .047, w + .08, .09, .3);
    if (shade) { this.wall(x - .08, y - .075, w + .16, .05, 246); this.shade(x - .06, y - .025, w + .12, .2, .55); }
  }
  ac(x, y) { this.own(x, y, .24, .16, '#d9d7cf'); this.g.strokeStyle = '#777'; this.g.lineWidth = 3; this.g.beginPath(); this.g.arc(this.x + (x + .1) * S, this.y + (y + .08) * S, .06 * S, 0, 7); this.g.stroke(); this.g.fillStyle = '#9b9a94'; this.g.fill(); this.shade(x, y + .16, .24, .1, .4); }
  pipe(x) { this.own(x, 0, .02, 1, '#b9b4a6'); this.box(x + .02, 0, .012, 1, 'rgba(0,0,0,.25)'); this.own(x - .006, .4, .032, .03, '#8d887c'); }
  stains(n = 5) { const g = this.g; for (let i = 0; i < n; i++) { const x = this.x + this.r() * S, y = this.y + this.r() * S * .5, l = (.15 + this.r() * .5) * S; const q = g.createLinearGradient(0, y, 0, y + l); q.addColorStop(0, 'rgba(60,45,30,.11)'); q.addColorStop(1, 'rgba(60,45,30,0)'); g.fillStyle = q; for (let k = 0; k < 5; k++) g.fillRect(x + k * 5 + this.r() * 4, y, 3 + this.r() * 9, l * (.5 + this.r() * .5)); } }
}

const art = {
  grille(b, v) { b.wall(0, .955, 1, .045, 215); if (v % 2) { b.window(.24, .27, .52, .42, { grille: true, panes: 3 }); } else { b.window(.1, .3, .34, .38, { grille: true }); b.window(.6, .3, .28, .38, { grille: true }); } if (v === 2) b.pipe(.5); if (v === 3) b.ac(.05, .74); },
  balcony(b, v) {
    b.box(0, 0, 1, 1, 'rgba(0,0,0,.18)'); b.own(.08, .16, .84, .8, '#6e675c'); b.shade(.08, .16, .84, .5, .7); b.own(.16, .24, .3, .68, ['#5b3a25', '#2f5a62', '#7a2f2a', '#3d3d3d'][v]); b.own(.19, .28, .24, .28, '#8a6a4c'); b.window(.56, .32, .28, .34, { shade: false });
    if (v !== 1) { const c = ['#c23b3b', '#e2b53e', '#3f7fae', '#f3efe6', '#4d9a63', '#d86fa0']; for (let i = 0; i < 6; i++) { const w = .07 + b.r() * .05; b.own(.1 + i * .135, .3 + b.r() * .02, w, .2 + b.r() * .14, c[(b.r() * 6) | 0]); } b.own(.08, .295, .84, .006, '#ddd'); }
    const c = ['#e9e2d2', '#4a4a4a', '#8e2f2a', '#2c5c57'][v]; b.wall(0, .945, 1, .055, 238); if (v % 2) { b.own(.05, .66, .9, .025, c); b.bars(.05, .67, .9, .28, 17, c, .012); } else { b.wall(.05, .68, .9, .27, 236); b.wall(.05, .66, .9, .03, 252); for (let i = 0; i < 5; i++) b.box(.1 + i * .17, .74, .11, .15, 'rgba(0,0,0,.17)'); }
  },
  flats(b, v) { b.wall(0, .96, 1, .04, 200); b.window(.12, .24, .76, .46, { frame: '#cfd3d4', panes: 4, shade: v !== 2 }); if (v !== 1) b.ac(v === 0 ? .1 : .62, .77); if (v > 1) b.pipe(.045); },
  office(b, v) { b.wall(0, 0, 1, .2, 225); b.glass(0, .22, 1, .52, '#22343c'); for (let i = 0; i < 5; i++) b.own(i * .25 - .008, .22, .016, .52, '#8f979a'); b.own(0, .215, 1, .02, '#9aa2a4'); b.wall(0, .76, 1, .24, 236); if (v === 1) b.own(.27, .24, .2, .48, '#d6d2c5'); if (v === 3) b.ac(.38, .8); },
  glass(b, v) { b.glass(0, 0, 1, 1, ['#1f4350', '#24404f', '#1b3c44', '#2b4b58'][v]); for (let i = 0; i < 4; i++) b.own(i * .25 - .005, 0, .01, 1, '#5f7078'); b.own(0, .0, 1, .02, '#5f7078'); b.own(0, .72, 1, .014, '#5f7078'); b.box(0, .735, 1, .265, 'rgba(10,25,30,.45)'); },
  haveli(b, v) {
    if (v === 0) { b.wall(0, .93, 1, .07, 222); b.kind.push([.1, .06, .8, .84, 170]); b.g.drawImage(parts, 516, 4, 504, 500, b.x + .1 * S, b.y + .06 * S, .8 * S, .84 * S); b.shade(.1, .9, .8, .08, .45); return; }
    if (v === 2) { b.kind.push([0, 0, 1, .96, 170]); b.g.drawImage(parts, 2, 514, 508, 476, b.x, b.y, S, .96 * S); b.wall(0, .95, 1, .05, 236); return; }
    const w = ['#6b4226', '#7d5230', '#54351f', '#3f6a68'][v]; b.wall(0, .93, 1, .07, 222); b.own(0, .9, 1, .035, w);
    for (const x of [.08, .54]) { b.own(x, .2, .38, .62, w); b.box(x + .02, .22, .34, .02, 'rgba(255,220,170,.25)'); b.glass(x + .05, .28, .28, .5, '#161a1c'); b.own(x + .05, .28, .135, .5, w); b.own(x + .195, .28, .135, .5, w); for (let i = 0; i < 9; i++) for (const k of [.06, .205]) b.box(x + k, .3 + i * .052, .115, .012, 'rgba(0,0,0,.38)'); b.wall(x - .03, .15, .44, .05, 245); b.shade(x, .2, .38, .12, .5); }
    for (let i = 0; i < 6; i++) { b.own(.02 + i * .18, .82, .06, .1, w); b.box(.02 + i * .18, .82, .02, .1, 'rgba(255,220,170,.2)'); }
  },
  bungalow(b, v) { if (v === 3) { for (let i = 0; i < 6; i++) for (let j = 0; j < 7; j++) { b.own(.26 + i * .08, .22 + j * .08, .062, .062, '#3a332b'); b.box(.26 + i * .08, .22 + j * .08, .062, .014, 'rgba(0,0,0,.5)'); } } else b.window(.18, .24, .64, .48, { panes: 3, frame: ['#5d4029', '#f0ece2', '#4b4b4b'][v], grille: v === 1 }); b.wall(0, .95, 1, .05, 240); },
  shed(b) { b.g.save(); b.g.globalCompositeOperation = 'multiply'; b.g.drawImage(parts, 772, 516, 248, 248, b.x, b.y, S, S); b.g.restore(); for (let i = 0; i < 32; i++) { b.box(i / 32, 0, 1 / 64, 1, 'rgba(0,0,0,.16)'); b.box(i / 32 + 1 / 90, 0, 1 / 160, 1, 'rgba(255,255,255,.15)'); } for (let i = 0; i < 9; i++) b.box(b.r(), b.r(), .03 + b.r() * .2, .02 + b.r() * .3, 'rgba(120,62,30,.16)'); },
  shutters(b, v) {
    b.wall(0, 0, 1, .24, 210); const c = ['#6f8790', '#9b8f72', '#5c7a63', '#8a5c4a'][v]; b.own(.06, .24, .88, .7, c); for (let i = 0; i < 24; i++) { b.box(.06, .24 + i * .029, .88, .009, 'rgba(0,0,0,.28)'); b.box(.06, .251 + i * .029, .88, .006, 'rgba(255,255,255,.18)'); } b.g.save(); b.g.globalCompositeOperation = 'multiply'; b.g.drawImage(parts, 772, 516, 248, 248, b.x + .06 * S, b.y + .24 * S, .88 * S, .7 * S); b.g.restore();
    b.own(.44, .87, .12, .03, '#333'); b.wall(0, .94, 1, .06, 170); b.shade(.06, .24, .88, .16, .5);
    b.g.save(); b.g.translate(b.x + S * .5, b.y + S * .62); b.g.rotate(-.04); b.g.fillStyle = 'rgba(250,240,210,.75)'; b.g.font = `700 ${S * .07}px ${FONT}`; b.g.textAlign = 'center'; b.g.fillText(['NO PARKING', 'પાર્કિંગ નહીં', '૯૮૨૫૦ ૦૦૦૦૦', 'TO LET · ભાડે'][v], 0, 0); b.g.restore();
  },
  shops(b, v) {
    const r = b.r; b.wall(0, 0, 1, .2, 210); b.own(.04, .2, .92, .78, '#3a2f25'); const q = b.g.createLinearGradient(0, b.y + .2 * S, 0, b.y + S); q.addColorStop(0, '#f6d48a'); q.addColorStop(1, '#6a4a2c'); b.g.fillStyle = q; b.g.fillRect(b.x + .06 * S, b.y + .22 * S, .88 * S, .76 * S);
    b.kind.push([.06, .22, .88, .46, 90]);                               // lit from inside at night
    const goods = [['#c8372d', '#f2c230', '#2d7d46', '#f7f3e8'], ['#2a5fa8', '#e8e4d8', '#d23b6a', '#f29c1f'], ['#e7b04a', '#b5651d', '#f4e3b2', '#d98324'], ['#444', '#d6d6d6', '#1f6fb2', '#e23d3d']][v];
    for (let j = 0; j < 4; j++) { b.box(.07, .345 + j * .115, .86, .012, '#4c3a28'); let x = .08; while (x < .88) { const w = .025 + r() * .05; const h = .05 + r() * .045; b.box(x, .345 + j * .115 - h, w, h, goods[(r() * 4) | 0]); x += w + .008; } }
    b.own(.06, .76, .88, .2, ['#7b2d26', '#d8d2c2', '#c9902f', '#8c9aa3'][v]); b.box(.06, .76, .88, .025, 'rgba(255,255,255,.35)'); for (let i = 0; i < 9; i++) b.own(.1 + r() * .75, .26 + r() * .03, .05, .1 + r() * .06, goods[(r() * 4) | 0]);
    b.shade(.06, .22, .88, .12, .4);
  },
  doors(b, v) { if (v % 2 === 0) { b.window(.58, .3, .3, .36, { grille: true }); b.own(.12, .22, .3, .76, ['#5a3a22', '#2f5560', '#6f2b22', '#7b6b4a'][v]); b.box(.15, .27, .1, .3, 'rgba(0,0,0,.25)'); b.box(.29, .27, .1, .3, 'rgba(0,0,0,.25)'); b.box(.15, .63, .1, .28, 'rgba(0,0,0,.25)'); b.box(.29, .63, .1, .28, 'rgba(0,0,0,.25)'); b.own(.37, .6, .02, .04, '#d9b24a'); for (let i = 0; i < 7; i++) b.own(.12 + i * .043, .2, .03, .03, i % 2 ? '#f08a1d' : '#3f8b3a'); b.wall(.08, .13, .38, .05, 248); b.wall(.06, .96, .42, .04, 190); } else { b.window(.2, .3, .58, .4, { grille: true, panes: 3 }); if (v === 3) b.own(.36, .78, .26, .14, '#f2ecd8'); } },
  lobby(b, v) { b.wall(0, 0, 1, .16, 200); b.glass(.02, .16, .96, .8, '#23323a'); b.kind.push([.02, .16, .96, .5, 60]); for (const x of [.02, .34, .66, .97]) b.own(x, .16, .014, .8, '#b8bcbd'); if (v === 1) { b.own(.36, .4, .28, .1, '#c7312d'); } b.own(0, .96, 1, .04, '#54504a'); },
  wall(b, v) {
    b.wall(0, .0, 1, .06, 245); if (v === 0) return b.stains(8); const g = b.g; const ad = [null, ['#1f5fa8', '#fff', 'ઘર સજાવો', 'BARODA PAINTS'], ['#f2c21c', '#a3201c', 'ગરમા ગરમ', 'SEV USAL'], ['#1d7a43', '#fff', 'ક્લાસીસ', 'IELTS · 8 BANDS']][v];
    b.own(.06, .28, .88, .5, ad[0]); g.fillStyle = ad[1]; g.textAlign = 'center'; g.font = `800 ${S * .16}px ${FONT}`; g.fillText(ad[2], b.x + S * .5, b.y + S * .5); g.font = `700 ${S * .11}px ${FONT}`; g.fillText(ad[3], b.x + S * .5, b.y + S * .68); b.stains(6);
  },
  arches(b, v) { const g = b.g; const arch = (x, y, w, h, c, k) => { b.kind.push([x, y, w, h, k, 1]); g.fillStyle = c; path(g, b.x + x * S, b.y + y * S, w * S, h * S); g.fill(); }; b.wall(0, .0, 1, .05, 250); b.wall(0, .92, 1, .035, 250); b.wall(0, .955, 1, .045, 205); arch(.14, .14, .72, .78, 'rgb(252,250,244)', 255); arch(.2, .22, .6, .7, '#2a2320', 170); if (v % 2) { arch(.25, .3, .5, .6, '#222c33', 12); b.own(.49, .3, .02, .6, '#e8dcc0'); b.own(.25, .55, .5, .02, '#e8dcc0'); } b.wall(.2, .78, .6, .14, 232); for (let i = 0; i < 7; i++) b.box(.225 + i * .083, .8, .045, .1, 'rgba(0,0,0,.3)'); b.wall(.02, .1, .06, .84, 246); b.wall(.92, .1, .06, .84, 246); },
  arcade(b) { const g = b.g; b.wall(0, 0, 1, .06, 250); b.kind.push([.1, .1, .8, .88, 255, 1]); g.fillStyle = 'rgb(252,250,244)'; path(g, b.x + .1 * S, b.y + .1 * S, .8 * S, .88 * S); g.fill(); b.kind.push([.17, .18, .66, .8, 170, 1]); g.fillStyle = '#1f1a18'; path(g, b.x + .17 * S, b.y + .18 * S, .66 * S, .8 * S); g.fill(); b.wall(0, .97, 1, .03, 190); },
  plain(b) { b.stains(6); },
};
function path(g, x, y, w, h) { g.beginPath(); g.moveTo(x, y + h); g.lineTo(x, y + h * .42); g.quadraticCurveTo(x, y + h * .12, x + w / 2, y); g.quadraticCurveTo(x + w, y + h * .12, x + w, y + h * .42); g.lineTo(x + w, y + h); g.closePath(); }

// Plaster, metal and roof tiles (see CREDITS), and a carved zarokha and a wada verandah drawn from our own models (tools/landmarks/parts.py)
export let parts = null;
export async function loadParts() { parts = await image('./tex/parts.webp?v=2'); }
export function tilesTex() { const c = canvas(256), g = c.getContext('2d'); g.filter = 'saturate(1.3) sepia(.35) brightness(1.15)'; g.drawImage(parts, 772, 772, 248, 248, 0, 0, 256, 256); g.filter = 'none'; const t = tex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
export function facades(px = 1024) {
  const names = Object.keys(LAY); const data = new Uint8Array(px * px * 4 * names.length); const work = canvas(S * 2), out = canvas(px); const g = work.getContext('2d'), o = out.getContext('2d', { willReadFrequently: true }); const r = rng(11);
  const mask = canvas(S * 2), m = mask.getContext('2d'), mo = canvas(px).getContext('2d', { willReadFrequently: true });
  names.forEach((name, l) => {
    g.fillStyle = '#e6e6e6'; g.fillRect(0, 0, S * 2, S * 2); m.fillStyle = '#fff'; m.fillRect(0, 0, S * 2, S * 2);
    for (let i = 0; i < 260; i++) { const a = r() * .035; g.fillStyle = r() < .5 ? `rgba(0,0,0,${a})` : `rgba(255,255,255,${a})`; const s = 20 + r() * 130; g.beginPath(); g.ellipse(r() * S * 2, r() * S * 2, s, s * (.4 + r()), r() * 3, 0, 7); g.fill(); }
    const worn = !['glass', 'office', 'lobby'].includes(name); if (worn) { g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = name === 'haveli' || name === 'wall' || name === 'shutters' ? .9 : .42; for (let i = 0; i < 4; i++) { g.save(); g.translate((i % 2) * S + S / 2, (i >> 1) * S + S / 2); g.scale(i % 2 ? -1 : 1, i > 1 ? -1 : 1); g.drawImage(parts, 0, 0, 512, 512, -S / 2, -S / 2, S, S); g.restore(); } g.restore(); }
    for (let v = 0; v < 4; v++) {
      const b = new Bay(g, (v % 2) * S, (v >> 1) * S, r); b.kind = []; g.save(); g.beginPath(); g.rect(b.x, b.y, S, S); g.clip(); art[name](b, v); if (name !== 'glass' && name !== 'shops') b.stains(3); g.restore();
      m.save(); m.beginPath(); m.rect(b.x, b.y, S, S); m.clip(); for (const [x, y, w, h, k, round] of b.kind) { m.fillStyle = `rgb(${k},${k},${k})`; if (round) { path(m, b.x + x * S, b.y + y * S, w * S, h * S); m.fill(); } else m.fillRect(b.x + x * S, b.y + y * S, w * S, h * S); } m.restore();
    }
    o.drawImage(work, 0, 0, px, px); mo.drawImage(mask, 0, 0, px, px); const c = o.getImageData(0, 0, px, px).data, k = mo.getImageData(0, 0, px, px).data, at = l * px * px * 4;
    for (let i = 0; i < c.length; i += 4) { data[at + i] = c[i]; data[at + i + 1] = c[i + 1]; data[at + i + 2] = c[i + 2]; data[at + i + 3] = k[i]; }
  });
  const t = new THREE.DataArrayTexture(data, px, px, names.length); t.format = THREE.RGBAFormat; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}

// ---- Shop signs: 8 x 16 in one picture. All shops are invented.
const SIGNS = [
  ['જય અંબે ટી સ્ટોલ', 'Kadak Chai', '#b3261e', '#ffe9b0'], ['રાજુ સેવ ઉસળ', 'Extra Tari Free', '#f4b400', '#8a1c12'], ['લીલો ચેવડો', 'Since 1952', '#1c6b3c', '#fff3c4'], ['બરોડા પાન હાઉસ', 'Meetha · Sada', '#0f5b4f', '#ffd34d'], ['પટેલ મોબાઈલ', 'Recharge & Repair', '#1546a0', '#fff'], ['શ્રી ખમણ હાઉસ', 'Garam Garam', '#f2d024', '#7b1e12'], ['ચોળી ચણિયા', 'Navratri Rental', '#a81f64', '#ffe06b'], ['મહેતા મેડિકલ', '24 Hours', '#fff', '#0b7a3b'],
  ['NRI VISA GURU', 'USA · Canada · UK', '#12336b', '#ffd23f'], ['IELTS 9 BAND', 'Pakka Guarantee*', '#d21f3c', '#fff'], ['GARBA CLASSES', 'Do Taali · Tran Taali', '#5b2a86', '#ffce3a'], ['શાહ જ્વેલર્સ', 'Hallmark Gold', '#5c0f1f', '#f4cf73'], ['PATANG WALA', 'Kite · Dori · Firki', '#ef6c00', '#fff'], ['ભજીયા કોર્નર', 'Monsoon Special', '#c4351a', '#fff2cc'], ['DHOKLA EXPRESS', 'Soft & Spongy', '#ffe27a', '#7a3b00'], ['CA FINAL HUB', 'Attempt No. 7', '#0a2c4d', '#9fe3ff'],
  ['બાપુ ગેરેજ', 'Puncture ₹50', '#33383d', '#ffb300'], ['સંસ્કારી સલૂન', 'Hero Cut ₹99', '#0d7c8c', '#fff'], ['JIGO JUICE', 'Mosambi · Ganna', '#e85d04', '#fffbe0'], ['FAFDA JALEBI', 'Sunday Line Lagse', '#ffd166', '#a01a1a'], ['સાડી સંસાર', 'Bandhani · Patola', '#7a1546', '#ffd9ec'], ['KEM CHHO CAFE', 'Coffee + Gossip', '#3b2417', '#f6d9a8'], ['ભાઈ ભાઈ ચશ્મા', 'Eye Testing', '#fff', '#c1121f'], ['BARODA BOOKS', 'Old & New', '#264653', '#e9c46a'],
  ['પરોઠા પેલેસ', 'Unlimited', '#7f1d1d', '#ffe8a3'], ['XEROX ₹1', 'Print · Lamination', '#fffbe6', '#1d3fbb'], ['ગાંઠિયા રથ', 'Vanela · Tikha', '#fcbf49', '#5f0f0f'], ['SCOOTY KING', 'Buy Sell Exchange', '#111', '#ff3b3b'], ['દાબેલી ડોન', 'Kutchi Style', '#9a031e', '#fb8b24'], ['AC REPAIR', 'Same Day*', '#dff3ff', '#0b4f8a'], ['OHO ELECTRICALS', 'Fan · Light · Wire', '#023e8a', '#ffea00'], ['સ્વામી સ્વીટ્સ', 'Pure Ghee', '#8b1e3f', '#ffd9a0'],
];
export function signs() {
  const c = canvas(2048, 2048), g = c.getContext('2d'); g.textAlign = 'center'; g.textBaseline = 'middle';
  SIGNS.forEach(([a, b, bg, fg], i) => {
    const x = (i % 4) * 512, y = ((i / 4) | 0) * 256; g.fillStyle = bg; g.fillRect(x, y, 512, 256); const q = g.createLinearGradient(0, y, 0, y + 256); q.addColorStop(0, 'rgba(255,255,255,.18)'); q.addColorStop(1, 'rgba(0,0,0,.18)'); g.fillStyle = q; g.fillRect(x, y, 512, 256);
    g.strokeStyle = fg; g.lineWidth = 8; g.strokeRect(x + 12, y + 12, 488, 232); g.fillStyle = fg; let s = 96; do { g.font = `800 ${s}px ${FONT}`; s -= 4; } while (g.measureText(a).width > 450); g.fillText(a, x + 256, y + 104); g.font = `600 44px ${FONT}`; g.fillText(b, x + 256, y + 192);
  });
  return tex(c);
}
const ADS = [
  [['#ff6a00', '#d10069'], 'SEV USAL', 'તીખું? વધારે તીખું!', 'Tears are free'], [['#0a3d91', '#19a7ce'], 'NRI GURU', 'Canada? Pakka.', 'Aunty approved visas'], [['#5b0e8c', '#f0386b'], 'GARBA 2027', 'નવ રાત. બે પગ.', 'Zero knees left'], [['#f7c531', '#f0850f'], 'PATANG!', 'કાપ્યો છે!', '14 January · all terraces'],
  [['#0b6e4f', '#9ad14b'], 'LILO CHEVDO', 'Green. Sweet. Spicy.', 'Confusing since 1952'], [['#111827', '#374151'], 'MAGAR TRAVELS', 'River view guaranteed', 'Hands inside the boat'], [['#c1121f', '#780000'], 'HELMET PEHRO', 'માથું એક જ છે', 'Baroda Traffic Dept (sort of)'], [['#14b8a6', '#0f4c5c'], '3 BHK ₹ LOL', 'Walking distance*', '*from Ahmedabad'],
];
export function hoardings() {
  const c = canvas(2048, 2048), g = c.getContext('2d'); g.textAlign = 'left'; g.textBaseline = 'middle';
  ADS.forEach(([[a, b], t, u, v], i) => {
    const x = (i % 2) * 1024, y = ((i / 2) | 0) * 512; const q = g.createLinearGradient(x, y, x + 1024, y + 512); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.fillRect(x, y, 1024, 512); g.save(); g.beginPath(); g.rect(x, y, 1024, 512); g.clip();
    g.fillStyle = 'rgba(255,255,255,.12)'; for (let k = 0; k < 7; k++) { g.beginPath(); g.moveTo(x + 860, y + 256); const an = k * .9; g.arc(x + 860, y + 256, 620, an, an + .42); g.fill(); }
    g.fillStyle = 'rgba(255,255,255,.92)'; g.beginPath(); g.arc(x + 850, y + 270, 118, 0, 7); g.fill(); g.font = '150px "Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif'; g.textAlign = 'center'; g.fillStyle = '#000'; g.fillText(['🌶️', '✈️', '💃', '🪁', '🥣', '🐊', '🪖', '🏢'][i], x + 850, y + 282); g.textAlign = 'left';
    g.fillStyle = '#fff'; let s = 170; do { g.font = `800 ${s}px ${FONT}`; s -= 5; } while (g.measureText(t).width > 640); g.fillText(t, x + 60, y + 170); g.font = `700 66px ${FONT}`; g.fillText(u, x + 62, y + 318); g.font = `500 46px ${FONT}`; g.fillStyle = 'rgba(255,255,255,.85)'; g.fillText(v, x + 62, y + 412); g.restore();
  });
  return tex(c);
}
export function tex(c, srgb = true) { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

// ---- Leaves, painted as clumps on a clear card. Three kinds side by side: broad, feathery, palm.
export function leaves() {
  const c = canvas(1536, 512), g = c.getContext('2d'); const r = rng(5);
  const leaf = (x, y, l, w, a, col) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = col; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * .4, -w, l, 0); g.quadraticCurveTo(l * .4, w, 0, 0); g.fill(); g.strokeStyle = 'rgba(255,255,220,.13)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, 0); g.lineTo(l, 0); g.stroke(); g.restore(); };
  for (let k = 0; k < 2; k++) for (let i = 0; i < (k ? 620 : 430); i++) { const a = r() * 6.283, q = Math.sqrt(r()) * 205; const v = 70 + r() * 105; const x = 256 + k * 512 + Math.cos(a) * q, y = 256 + Math.sin(a) * q * .92; leaf(x, y, k ? 34 + r() * 22 : 42 + r() * 24, k ? 6 : 14, r() * 6.283, `rgb(${v * (k ? .62 : .55)},${v},${v * .3})`); }
  for (let i = 0; i <= 44; i++) { const t = i / 44, x = 1034 + t * 480, y = 256 + Math.sin(t * 2) * 26; for (const s of [-1, 1]) leaf(x, y, (1 - t * .6) * 215 * Math.min(1, t * 5 + .35), 8, s * (1.25 - t * .55), `rgb(${70 + r() * 30},${110 + r() * 45},40)`); }
  g.strokeStyle = '#7d7a3c'; g.lineWidth = 9; g.beginPath(); g.moveTo(1026, 256); for (let i = 0; i <= 20; i++) g.lineTo(1034 + i * 24, 256 + Math.sin(i / 10) * 26); g.stroke();
  const t = tex(c); t.premultiplyAlpha = false; return t;
}
export function noise(size = 256) { const r = rng(3); const c = canvas(size), g = c.getContext('2d'); const d = g.createImageData(size, size); const grid = {}; const at = (o, i, j) => (grid[`${o},${((i % o) + o) % o},${((j % o) + o) % o}`] ??= r()); for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { let v = 0, a = .5; for (const o of [4, 8, 16, 32, 64]) { const u = (x / size) * o, w = (y / size) * o, i = u | 0, j = w | 0, s = (t) => t * t * (3 - 2 * t), p = s(u - i), q = s(w - j); v += a * ((at(o, i, j) * (1 - p) + at(o, i + 1, j) * p) * (1 - q) + (at(o, i, j + 1) * (1 - p) + at(o, i + 1, j + 1) * p) * q); a *= .5; } const k = (y * size + x) * 4; d.data[k] = d.data[k + 1] = d.data[k + 2] = v * 262; d.data[k + 3] = 255; } g.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
export function glow() { const c = canvas(128), g = c.getContext('2d'); const q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.25, 'rgba(255,255,255,.45)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return tex(c); }
