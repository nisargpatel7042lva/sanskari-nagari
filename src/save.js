// What the browser remembers. No account and no server.
const KEY = 'sanskari-nagari-1'; const fresh = { cash: 500, best: {}, kites: [], seen: false, name: '', set: { gfx: 'auto', vol: 0.8, music: 0.6, sens: 1, station: 1 } };
let j = {}; try { j = JSON.parse(localStorage.getItem(KEY) ?? '{}') ?? {}; } catch { /* a blocked or broken store means a new game */ }
export const store = { ...fresh, ...j, best: { ...j.best }, kites: Array.isArray(j.kites) ? j.kites : [], set: { ...fresh.set, ...j.set } };
if (['low', 'medium'].includes(j.set?.quality) && !j.set.gfx) store.set.gfx = j.set.quality; delete store.set.quality;     // from before there was "auto"
export const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch { /* private window */ } };
export function wipe() { try { localStorage.removeItem(KEY); } catch { /* same */ } }
