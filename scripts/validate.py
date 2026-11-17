"""Audit outputs, geometry, physical distance bounds and independent LCC formula."""
import csv,json,math,re,hashlib
from pathlib import Path
from projection import forward,inverse
ROOT=Path(__file__).resolve().parents[1]

def reference_lcc(lon,lat):
    # Independent EPSG:2154 parameterization rather than stored IGN constants.
    a=6378137.; f=1/298.257222101; e=math.sqrt(2*f-f*f)
    rad=math.radians
    def m(p): return math.cos(p)/math.sqrt(1-e*e*math.sin(p)**2)
    def t(p): return math.tan(math.pi/4-p/2)/((1-e*math.sin(p))/(1+e*math.sin(p)))**(e/2)
    p1,p2,p0=map(rad,[49,44,46.5])
    n=math.log(m(p1)/m(p2))/math.log(t(p1)/t(p2))
    F=m(p1)/(n*t(p1)**n)
    rho=a*F*t(rad(lat))**n; rho0=a*F*t(p0)**n
    theta=n*rad(lon-3)
    return 700000+rho*math.sin(theta),6600000+rho0-rho*math.cos(theta)

def main():
    checks={}
    pts=[(3,46.5),(5.4474,43.5298),(5.25,43.44),(5.53,43.64)]
    error=max(math.dist(forward(*p),reference_lcc(*p)) for p in pts)
    assert error<.001
    checks['projection_independent_formula_max_error_m']=error
    assert all(math.dist(p,inverse(*forward(*p)))<1e-9 for p in pts)
    checks['projection_roundtrip']='pass'
    rows=list(csv.DictReader((ROOT/'data/processed/glass_grid_100m.csv').open(encoding='utf-8-sig')))
    assert len(rows)==len({r['grid_id'] for r in rows})
    assert all((r['status']=='ok')==bool(r['network_m']) for r in rows)
    assert all(float(r['network_m'])+.01>=float(r['aerial_m']) for r in rows if r['network_m'])
    checks['unique_grid_ids']=len(rows)
    checks['missing_preserved_as_missing']='pass'
    checks['network_ge_aerial']='pass'
    geo=json.loads((ROOT/'data/processed/glass_grid_100m.geojson').read_text(encoding='utf-8'))
    assert len(geo['features'])==len(rows)
    from shapely.geometry import shape
    assert all(shape(f['geometry']).is_valid for f in geo['features'])
    checks['grid_geometry_valid']='pass'
    text=(ROOT/'outputs/carte_acces_verre.html').read_text(encoding='utf-8')
    assert 'apikey' not in text.lower()
    assert 'tile.openstreetmap.org' not in text
    assert 'L.tileLayer(' not in text
    checks['no_external_tile_requests']='pass'
    for asset in re.findall(r'(?:src|href)="(assets/[^\"]+)"',text):
        assert (ROOT/'outputs'/asset).is_file(),asset
    assert not re.findall(r'(?:src|href)="https://[^\"]+\.(?:js|css)"',text)
    checks['local_map_assets']='pass'
    checks['browser_visual_qa']='unavailable: no browser provided by CUA'
    checks['static_visual_qa']='overview PNG inspected separately'
    scripts=re.findall(r'<script[^>]*>(.*?)</script>',text,re.S)
    (ROOT/'outputs/qa/map_inline.js').write_text('\n'.join(scripts),encoding='utf-8')
    for item in json.loads((ROOT/'data/raw/source_manifest.json').read_text(encoding='utf-8')):
        data=(ROOT/'data/raw'/item['file']).read_bytes()
        assert hashlib.sha256(data).hexdigest()==item['sha256']
    osm=json.loads((ROOT/'data/raw/osm_manifest.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT/'data/raw/osm_network.json').read_bytes()).hexdigest()==osm['sha256']
    checks['source_hashes']='pass'
    (ROOT/'outputs/qa/validation.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps(checks,indent=2))

if __name__=='__main__':main()
