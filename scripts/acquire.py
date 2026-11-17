"""Read public map data, retaining provenance without publishing its embedded access token."""
import hashlib, html, json, re
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
RAW.mkdir(parents=True, exist_ok=True)
SESSION = requests.Session()
SESSION.headers['User-Agent'] = 'AixRecyclingResearch/0.1 (local academic feasibility)'
MANIFEST = []

def save(name, data, url):
    content = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
    (RAW / name).write_bytes(content)
    MANIFEST.append(dict(file=name, source=url, retrieved_at=datetime.now(timezone.utc).isoformat(), sha256=hashlib.sha256(content).hexdigest()))

def main():
    if (RAW/'poi_all.json').exists():
        print('Existing snapshot preserved. Move to a dated archive before a deliberate refresh.')
        return
    url = 'https://data.ampmetropole.fr/pages/guide_du_tri/?headless=true'
    response = SESSION.get(url, timeout=60)
    response.raise_for_status()
    page = html.unescape(response.text)
    token = re.search(r'poi-apikey="([^"]+)"', page).group(1)
    dataset = re.search(r'poi-dataset="([^"]+)"', page).group(1)
    base = 'https://data.ampmetropole.fr/api/explore/v2.1/catalog/datasets/' + dataset
    # The key is intentionally exposed by the public guide for this dataset.
    # Use it only on this public read endpoint; never persist or print it.
    r = SESSION.get(base, params={'apikey':token}, timeout=60)
    r.raise_for_status()
    meta = r.json()
    save('poi_metadata.json', meta, base)
    rows = []
    offset = 0
    while True:
        r = SESSION.get(base + '/records', params={'apikey':token, 'limit':100, 'offset':offset}, timeout=60)
        r.raise_for_status()
        payload = r.json()
        rows.extend(payload['results'])
        if len(rows) >= payload['total_count']:
            break
        offset += 100
        if offset >= 100:
            # Export endpoint avoids pagination caps for the complete public layer.
            r = SESSION.get(base + '/exports/json', params={'apikey':token}, timeout=120)
            r.raise_for_status()
            rows = r.json()
            break
    save('poi_all.json', rows, base)
    boundary_url = 'https://geo.api.gouv.fr/communes/13001?geometry=contour&format=geojson'
    r = SESSION.get(boundary_url, timeout=60)
    r.raise_for_status()
    save('aix_boundary.geojson', r.json(), boundary_url)
    save('source_manifest.json', MANIFEST.copy(), 'local acquisition manifest')
    print(json.dumps({'dataset':dataset, 'records':len(rows), 'fields':list(rows[0]), 'sample':rows[:2]},ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()
