// Puts what is solid in every landmark, and how much ground each one covers, into one small file: node tools/landmarks/index.mjs (pack.mjs does this by itself)
import fs from 'fs'; const dir = 'public/models/places';
export function index() {
  const out = {}; for (const f of fs.readdirSync(dir)) { const name = /^(\w+)\.glb$/.exec(f)?.[1], solid = `${dir}/${name}.solid.json`; if (!name || !fs.existsSync(solid)) continue; const b = fs.readFileSync(`${dir}/${f}`), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))); let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
    for (const n of j.nodes) { if (n.mesh === undefined) continue; const t = n.translation ?? [0, 0, 0], s = n.scale ?? [1, 1, 1]; for (const p of j.meshes[n.mesh].primitives) { const a = j.accessors[p.attributes.POSITION]; x0 = Math.min(x0, a.min[0] * s[0] + t[0]); x1 = Math.max(x1, a.max[0] * s[0] + t[0]); z0 = Math.min(z0, a.min[2] * s[2] + t[2]); z1 = Math.max(z1, a.max[2] * s[2] + t[2]); } }
    out[name] = { box: [x0, z0, x1, z1].map((v) => +v.toFixed(1)), solid: JSON.parse(fs.readFileSync(solid, 'utf8')) }; }
  fs.writeFileSync(`${dir}/all.json`, JSON.stringify(out)); return Object.keys(out);
}
if (process.argv[1]?.endsWith('index.mjs')) console.log(index().join(' '));
