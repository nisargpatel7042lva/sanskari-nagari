// Quick checks before a pull request: npm run check
import { readFileSync, readdirSync, existsSync } from 'node:fs'; import { execFileSync } from 'node:child_process'; import { join } from 'node:path';
const bad = []; const walk = (d) => readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(d, e.name)) : [join(d, e.name)])); const files = walk('src');
for (const f of files) { if (f.endsWith('.js')) try { execFileSync(process.execPath, ['--check', f], { stdio: 'pipe' }); } catch (e) { bad.push(`${f}: ${String(e.stderr).split('\n').slice(0, 4).join(' ')}`); } if (f.endsWith('.json')) try { JSON.parse(readFileSync(f, 'utf8')); } catch (e) { bad.push(`${f}: ${e.message}`); } }
const { LINES } = await import('../src/game/lines.js'); let n = 0; const vo = 'public/audio/vo'; const have = JSON.parse(readFileSync(`${vo}/lines.json`, 'utf8'));
for (const [name, list] of Object.entries(LINES)) list.forEach((t, i) => { n++; if (!existsSync(`${vo}/${name}_${i}.mp3`)) bad.push(`No sound file for "${t}" (${vo}/${name}_${i}.mp3)`); }); for (const k of Object.keys(have)) if (!LINES[k]) bad.push(`"${k}" is spoken but has no subtitle in src/game/lines.js`);
for (const f of ['photos', 'refs', 'sounds']) for (const p of JSON.parse(readFileSync(`src/ui/${f}.json`, 'utf8'))) for (const k of ['what', 'title', 'author', 'license', 'url']) if (!p[k]) bad.push(`src/ui/${f}.json: "${p.title}" has no ${k}`);
if (bad.length) { console.error(bad.join('\n')); process.exit(1); } console.log(`Fine: ${files.length} files, ${n} spoken lines, all credits complete.`);
