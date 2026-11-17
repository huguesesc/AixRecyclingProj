"""Archive OSM highway ways and their nodes over Aix plus a 2 km margin."""
import json, hashlib
from datetime import datetime, timezone
from pathlib import Path
import requests
from shapely.geometry import shape
from shapely.ops import transform
from projection import forward, inverse

ROOT = Path(__file__).resolve().parents[1]
raw = ROOT / 'data/raw'
if (raw/'osm_network.json').exists():
    print('Existing OSM snapshot preserved. Archive it before a deliberate refresh.')
    raise SystemExit(0)
b = json.loads((raw/'aix_boundary.geojson').read_text(encoding='utf-8'))
to_m = forward
to_ll = inverse
poly = transform(to_ll, transform(to_m,shape(b['geometry'])).buffer(2000))
w,s,e,n = poly.bounds
query = f'[out:json][timeout:180];way["highway"]({s},{w},{n},{e});(._;>;);out body;'
(raw/'osm_query.overpassql').write_text(query,encoding='utf-8')
url = 'https://overpass-api.de/api/interpreter'
r = requests.get(url,params={'data':query},headers={'User-Agent':'AixRecyclingResearch/0.1'},timeout=240)
r.raise_for_status()
data=r.json()
if data.get('remark'):
    raise RuntimeError(data['remark'])
(raw/'osm_network.json').write_bytes(r.content)
meta = dict(source=url,query=query,retrieved_at=datetime.now(timezone.utc).isoformat(),sha256=hashlib.sha256(r.content).hexdigest(),osm_base=data.get('osm3s'),elements=len(data['elements']))
(raw/'osm_manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(json.dumps(meta,indent=2))
