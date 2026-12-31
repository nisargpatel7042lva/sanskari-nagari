// The garba steps, written down once. The music, the crowd, Jigo and the challenge all read them from here.
import { TAU, clamp, lerp, smooth } from '../core.js';

// Hands on one beat: [left, right], each as x (left), y (up), z (front) in metres. A clap is where both meet.
const clap = (x, y, z = 0.42) => [[x + 0.035, y, z], [x - 0.035, y, z]];
const toRight = [[-0.04, 1.0, 0.42], [-0.6, 1.2, 0.18]], toLeft = [[0.6, 1.2, 0.18], [0.04, 1.0, 0.42]];
const highRight = [[-0.12, 1.34, 0.4], [-0.62, 1.6, 0.12]], highLeft = [[0.62, 1.6, 0.12], [0.12, 1.34, 0.4]];
const open = [[0.5, 1.72, 0.12], [-0.5, 1.72, 0.12]], wide = [[0.68, 1.45, 0.02], [-0.68, 1.45, 0.02]];

// cues: what happens on each beat. R and L = step to that side, C = clap (taali), T = turn around (faro), - = let it flow
// feet: which foot lands on each beat (a small letter only touches). go: metres along the circle in that beat.
// into: metres towards the middle. yaw: which way the body looks. low: how deep the dancer bends.
export const STEPS = [
  { name: 'BE TAALI', gu: 'બે તાળી', note: 'two claps', cues: 'RCLCRLT-', feet: 'RlLrRLRL', go: [0.42, 0.3, 0.42, 0.3, 0.46, 0.46, 0.36, 0.28], into: [0, 0.35, 0.2, 0.55, 0.35, 0.1, 0, 0], yaw: [0, 0.35, 0, -0.35, 0.1, -0.1, 0, 0], low: [0.1, 0.35, 0.1, 0.4, 0.1, 0.1, 0, 0],
    hands: [toRight, clap(-0.18, 1.12), toLeft, clap(0.18, 1.12), toRight, toLeft, open, wide] },
  { name: 'TRAN TAALI', gu: 'ત્રણ તાળી', note: 'three claps', cues: 'RCLCRCLRT-', feet: 'RlLrRlLRLr', go: [0.4, 0.28, 0.4, 0.28, 0.3, 0.16, 0.42, 0.46, 0.36, 0.3], into: [0, 0.3, 0.4, 0.7, 0.8, 1.05, 0.6, 0.2, 0, 0], yaw: [0, 0.3, 0, -0.3, 0.1, 0.25, -0.2, 0, 0, 0], low: [0.1, 0.35, 0.1, 0.5, 0.25, 1, 0.3, 0.1, 0, 0],
    hands: [toRight, clap(-0.14, 1.16), toLeft, clap(0.14, 1.16), toRight, clap(0, 0.86, 0.5), toLeft, toRight, open, wide] },
  { name: 'HINCH', gu: 'હીંચ', note: 'swing like a cradle', cues: 'R-CL-C', feet: 'RLRLRL', go: [0.36, 0.32, 0.26, 0.36, 0.32, 0.26], into: [0, 0.18, 0.4, 0.3, 0.18, 0.4], yaw: [0.1, 0.5, 0.2, -0.1, -0.5, -0.2], low: [0.15, 0, 0.7, 0.15, 0, 0.7],
    hands: [toRight, highRight, clap(-0.1, 0.96, 0.48), toLeft, highLeft, clap(0.1, 0.96, 0.48)] },
  { name: 'CHAUD STEP', gu: 'ચૌદ સ્ટેપ', note: 'fourteen counts', cues: 'RCLCRCLRT-CCC-', feet: 'RlLrRlLRLRLRLr', go: [0.4, 0.28, 0.4, 0.28, 0.3, 0.16, 0.42, 0.46, 0.36, 0.3, 0.2, 0.2, 0.2, 0.4], into: [0, 0.3, 0.4, 0.7, 0.8, 1.05, 0.6, 0.2, 0, 0.1, 0.4, 0.7, 0.9, 0.4], yaw: [0, 0.3, 0, -0.3, 0.1, 0.25, -0.2, 0, 0, 0, 0.2, -0.2, 0.2, 0], low: [0.1, 0.35, 0.1, 0.5, 0.25, 1, 0.3, 0.1, 0, 0, 0.6, 0.3, 0, 0],
    hands: [toRight, clap(-0.14, 1.16), toLeft, clap(0.14, 1.16), toRight, clap(0, 0.86, 0.5), toLeft, toRight, open, wide, clap(0, 0.98, 0.46), clap(0, 1.24), clap(0, 1.62, 0.32), wide] },
];
let first = 0; for (const s of STEPS) { s.n = s.cues.length; s.first = first; first += s.n; s.way = s.go.reduce((a, b) => a + b); s.sum = s.go.reduce((l, x) => [...l, l.at(-1) + x], [0]); s.turn = s.cues.indexOf('T'); s.lands = { L: [], R: [] }; [...s.feet].forEach((f, i) => s.lands[f.toUpperCase()].push(i)); }
export const BEATS = first, FACE = 0.75;   // everybody looks a little towards the middle

const mod = (b, n) => ((b % n) + n) % n, ease = (l, b, n) => { const i = Math.floor(b), t = smooth(0, 1, b - i); return lerp(l[i], l[(i + 1) % n], t); };
export const along = (m, b) => { const s = STEPS[m], q = mod(b, s.n), i = Math.floor(q); return Math.floor(b / s.n) * s.way + s.sum[i] + s.go[i] * lerp(q - i, smooth(0, 1, q - i), 0.5); };
export const inward = (m, b) => ease(STEPS[m].into, mod(b, STEPS[m].n), STEPS[m].n);
export const turn = (m, b) => { const s = STEPS[m], q = mod(b, s.n); return ease(s.yaw, q, s.n) + (s.turn < 0 ? 0 : TAU * smooth(s.turn - 0.25, s.turn + 1.85, q)); };
export const bend = (m, b) => ease(STEPS[m].low, mod(b, STEPS[m].n), STEPS[m].n);
export const spin = (m, b) => { const s = STEPS[m], q = mod(b, s.n); return s.turn < 0 ? 0 : smooth(s.turn - 0.25, s.turn + 0.3, q) * (1 - smooth(s.turn + 1.4, s.turn + 1.95, q)); };
// Where a foot is, seen from the body: [x left, lift, z front]. A foot on the ground stays where it landed while the body moves on.
export function foot(m, b, side) {
  const s = STEPS[m], l = s.lands[side], q = mod(b, s.n), k = side === 'L' ? 0.105 : -0.105; const land = (i) => l[mod(i, l.length)] + Math.floor(i / l.length) * s.n; let i = l.length - 1; while (i >= 0 && l[i] > q) i--; const a = land(i), z = land(i + 1), up = z - Math.min(0.62, (z - a) * 0.6);
  const spot = (j) => { const p = land(j), c = p + (land(j + 1) - p) * 0.35, h = FACE + turn(m, c); return [along(m, c) - Math.sin(h) * k, inward(m, c) + Math.cos(h) * k]; };
  const p = spot(i), t = clamp((q - up) / (z - up)); let lift = 0; if (t > 0) { const n = spot(i + 1), e = smooth(0, 1, t); p[0] = lerp(p[0], n[0], e); p[1] = lerp(p[1], n[1], e); lift = Math.sin(t * Math.PI) * 0.1; }
  const dx = p[0] - along(m, q), dy = p[1] - inward(m, q), h = FACE + turn(m, q); const o = [-Math.sin(h) * dx + Math.cos(h) * dy, lift, Math.cos(h) * dx + Math.sin(h) * dy]; const w = spin(m, q); o[0] = lerp(clamp(o[0], -0.42, 0.42), k, w); o[2] = lerp(clamp(o[2], -0.45, 0.45), Math.sin(q * Math.PI + (side === 'L' ? 0 : Math.PI)) * 0.1, w); return o;
}

// A round of garba: [step, how often] one after the other, and the pace climbs all the way from slow to fast.
function round(plan, from, to, lead) {
  const parts = []; let at = 0, way = 0; const add = (m, loops, quiet) => { const n = STEPS[m].n * loops; parts.push({ at, m, loops, end: at + n, way, quiet, i: parts.length }); at += n; way += STEPS[m].way * loops; }; if (lead) add(0, lead, true); for (const [m, l] of plan) add(m, l, false);
  const q = (to - from) / at, R = { parts, beats: at, way, bpm: (b) => from + q * clamp(b, 0, at), time: (b) => (b > at ? R.dur + (b - at) * 60 / to : 60 / q * Math.log((from + q * b) / from)), beat: (t) => (t > R.dur ? at + (t - R.dur) * to / 60 : from / q * (Math.exp(q * t / 60) - 1)) }; R.dur = 60 / q * Math.log(to / from);
  R.part = (b) => { let p = parts[0]; for (const x of parts) if (b >= x.at) p = x; return p; }; R.pace = (b) => clamp(b / at); return R;
}
export const FREE = round([[0, 7], [1, 7], [2, 8], [3, 5], [0, 4], [3, 4]], 84, 158, 1);
export const SHOW = round([[0, 4], [1, 4], [2, 4], [3, 3], [0, 2], [3, 2]], 84, 166, 1);
export const paceName = (k) => (k < 0.34 ? 'dhimu dhimu' : k < 0.7 ? 'jor pakdo' : 'full speed!');
