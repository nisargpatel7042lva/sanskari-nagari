# Real named places (hospitals, schools, stations, temples, markets, parks...) from OpenStreetMap: python tools/build_places.py
import json, math, re, os, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = json.load(open(R + '/map-src/osm.json', encoding='utf8')); el = d['elements'] if isinstance(d, dict) else d
KX, KZ = 111320 * math.cos(math.radians(22.3055)), 110700
def pos(e):
    if 'lat' in e: return e['lat'], e['lon']
    b = e.get('bounds'); return ((b['minlat'] + b['maxlat']) / 2, (b['minlon'] + b['maxlon']) / 2) if b else None
BAD = re.compile(r'residential|^yes$|construction|toilet|society|apartment|bungalow|house|home$|flat|duplex|tenament|tenement|parking|platform|unnamed|sulabh|heights|enclave|villa\b|personal|water tank|^dr\b|^mental hospital|gandhi$|bank|cricket pitch|jagdish|sunrise|cinemarc vihar|sri krishna|alembic colony|tejas school ground|police grounds|^mine$|^shree|computer application|fitness', re.I)
KEEP = re.compile(r'siddhivinayak', re.I); FIX = {'Vadiwadi Fire Sation': 'Vadiwadi Fire Station', 'Pulse Resarch Centre': 'Pulse Research Centre', 'Lukshmi Villas Palace': None, 'Laxmi Vilas Rao Palace': None, 'Vishvamitri Jn. (NG)': None, 'Nyay Mandir': None, 'Mandvi Gate': None, 'Lehripura Gate': None, 'Kirti Stambh': None, 'Vadodara Junction': 'Vadodara Junction', 'Baroda Museum & Picture Gallery': None, 'Akota Stadium': None}
def kind(t):
    a, s, b, l = (t.get(k, '') for k in ('amenity', 'shop', 'building', 'leisure'))
    if a == 'hospital': return 'H'
    if a in ('school', 'college', 'university', 'library') or t.get('office') == 'educational_institution' or b in ('college', 'school', 'university'): return 'E'
    if a == 'place_of_worship' or b in ('temple', 'mosque', 'church'): return 'W'
    if t.get('railway') == 'station' or a == 'bus_station': return 'T'
    if l in ('park', 'garden', 'stadium', 'sports_centre'): return 'P'
    if a in ('courthouse', 'police', 'fire_station', 'post_office', 'townhall') or t.get('office') == 'government': return 'G'
    if 'historic' in t: return 'L'
    if a in ('cinema', 'theatre', 'marketplace') or s == 'mall' or t.get('tourism') in ('hotel', 'museum', 'attraction', 'gallery'): return 'S'
    if t.get('name') == 'Ratri bazaar': return 'S'
out = []
for e in el:
    t = e.get('tags', {}); n = (t.get('name:en') or t.get('name') or '').strip(); n = unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().strip(' .,')
    if len(n) < 4 or len(n) > 40 or 'highway' in t or (BAD.search(n) and not KEEP.search(n)): continue
    n = FIX.get(n, n); k = kind(t); p = pos(e)
    if not n or not k or not p: continue
    x, z = round((p[1] - 73.1875) * KX), round(-(p[0] - 22.3055) * KZ)
    if abs(x) > 2960 or abs(z) > 2640 or any(q[1].lower() == n.lower() and math.hypot(q[2] - x, q[3] - z) < 260 for q in out): continue
    out.append([k, n, x, z] + ([t['religion']] if k == 'W' and t.get('religion') else []))
out.sort(key=lambda q: 'TGLWSPEHF'.index(q[0])); json.dump(out, open(R + '/public/data/places.json', 'w'), separators=(',', ':'), ensure_ascii=False); print(len(out), {k: sum(q[0] == k for q in out) for k in 'TGLWSPEHF'})
