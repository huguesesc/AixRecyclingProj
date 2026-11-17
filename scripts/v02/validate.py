"""Independent delivery checks. Run in the project venv; does not rebuild results."""
from pathlib import Path
import csv, hashlib, json, math, re, sqlite3, zipfile
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
import fiona
from pyproj import Transformer
from shapely.geometry import shape
from economic_scenario import evaluate, REQUIRED

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'qgis/v02'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def close(a,b):assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-6),(a,b)
def main():
    checks={};summary=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
    original=json.loads((ROOT/'qgis/qa/input_hashes.json').read_text(encoding='utf-8'))
    for name,digest in original.items():assert sha(ROOT/name)==digest,name
    checks['original_files_unchanged']=len(original)
    for m in json.loads((ROOT/'data/raw/v02/manifest.json').read_text(encoding='utf-8')):
        assert sha(ROOT/'data/raw/v02'/m['file'])==m['sha256'],m['file']
    checks['new_source_hashes']='PASS'
    assert sha(OUT/'aix_recycling_context.gpkg')==sha(ROOT/'qgis/aix_recycling_access.gpkg')
    c=sqlite3.connect(OUT/'aix_recycling_population_v02.gpkg');c.row_factory=sqlite3.Row
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    assert not c.execute('pragma foreign_key_check').fetchall()
    tables=c.execute('select table_name,srs_id from gpkg_contents').fetchall()
    assert len(tables)==9
    for table,crs in tables:
        assert crs==2154
        assert c.execute(f'select count(*) from {table}').fetchone()[0]==summary['layer_counts'][table]
    checks['integrity_crs_counts']='PASS'
    source={r['idcar_200m']:r for r in rows(OUT/'qa/insee_selected_source_rows.csv')}
    pop={r['origin_id']:dict(r) for r in c.execute('select * from population_200m')}
    assert len(source)==len(pop)==2452
    transform=Transformer.from_crs(3035,2154,always_xy=True)
    for key,p in pop.items():
        r=source[key]
        for k in ['ind','men']:close(p[k],float(r[k]))
        for k in ['i_est_200','i_est_1km']:assert p[k]==int(r[k])
        assert p['idcar_nat']==r['idcar_nat'] and p['lcog_geo']==r['lcog_geo']
        y,x=map(int,re.fullmatch(r'CRS3035RES200mN(\d+)E(\d+)',key).groups())
        px,py=transform.transform(x+100,y+100);close(px,p['x']);close(py,p['y'])
    close(sum(p['ind'] for p in pop.values()),127186)
    close(sum(p['ind'] for p in pop.values() if p['fully_inside']),124647)
    close(sum(p['ind'] for p in pop.values() if p['boundary_cell']),2539)
    assert sum(p['boundary_cell'] for p in pop.values())==167
    assert c.execute("select count(*) from adresses_ban where residential_status not like 'UNKNOWN%' or population_weight is not null").fetchone()[0]==0
    checks['population_source_values_centroids_unallocated_border_and_unweighted_addresses']='PASS'
    routes={ (r['origin_id'],r['stream']):dict(r) for r in c.execute('select * from distances_origines') }
    assert len(routes)==109530
    thresholds=[100,250,500,750,1000,2000]
    def category(d):return 7 if d is None else sum(d>=t for t in thresholds)
    for r in routes.values():
        d=r['network_m'];assert r['class_code']==category(d)
        assert (d is None)==(r['status']!='ok')
        assert r['max_snap_m']==50
        if d is not None:assert math.isfinite(d) and d>=0 and r['snap_m']<=50
    for r in rows(OUT/'distances_origines.csv'):
        a=routes[(r['origin_id'],r['stream'])]
        for k in ['network_m','snap_m','aerial_m']:
            if not r[k]:assert a[k] is None
            else:close(a[k],float(r[k]))
        assert a['status']==r['status'] and a['class_code']==int(r['class_code'])
    maxerror=0
    for b in rows(ROOT/'data/processed/glass_grid_100m.csv'):
        a=routes[('BASE:'+b['grid_id'],'Verre')];d=float(b['network_m']) if b['network_m'] else None
        assert (d is None)==(a['network_m'] is None)
        if d is not None:close(a['network_m'],d);maxerror=max(maxerror,abs(a['network_m']-d))
        close(a['snap_m'],float(b['snap_m']))
        assert a['status']==b['status'].replace('no_route_to_retained_glass','no_route_to_retained_destination')
        for k in ['boundary_uncertain','omitted_site_uncertain']:assert a[k]==int(b[k]=='True')
        assert a['class_code']==category(d)
    checks['exhaustive_baseline_reproduction']={'cells':18759,'max_error_m':maxerror}
    for stream,metrics in summary['metrics'].items():
        for m in metrics:
            flag='fully_inside' if m['scope']=='fully_inside' else 'centroid_inside'
            data=c.execute(f'''select p.ind,d.network_m,d.status from population_200m p join distances_origines d
                on p.origin_id=d.origin_id where p.{flag}=1 and d.stream=? order by d.network_m''',(stream,)).fetchall()
            total=sum(r[0] for r in data);known=sum(w for w,d,s in data if d is not None)
            close(total,m['denominator_fiscal_individuals']);close(known,m['known_fiscal_individuals'])
            close((total-known)/total,m['unknown_share'])
            close(sum(w*d for w,d,s in data if d is not None)/known,m['mean_m_among_calculable'])
            for q,key in [(.5,'median_m_among_calculable'),(.9,'p90_m_among_calculable')]:
                accum=0
                for w,d,s in data:
                    if d is None:continue
                    accum+=w
                    if accum>=q*known:close(d,m[key]);break
            for t,metric in m['threshold_shares'].items():
                numerator=sum(w for w,d,s in data if d is not None and d<int(t))
                close(numerator/total,metric['known_under_share'])
                close((numerator+total-known)/total,metric['upper_bound_if_all_unknown_under'])
    checks['weighted_statistics_independently_recomputed']='PASS'
    for r in c.execute('select * from verre_seuil25_diagnostic'):
        assert r['max_snap_m']==25 and r['class_code']==category(r['network_m'])
        a=routes[(r['origin_id'],'Verre')]
        if r['network_m'] is not None:
            assert a['network_m'] is not None and r['snap_m']<=25
            assert r['network_m']+1e-6>=a['network_m']
    assert c.execute("select count(*) from sites_routage_flux where stream='Verre'").fetchone()[0]==350
    excluded=c.execute("select * from sites_routage_flux where id='pav129531'").fetchone()
    assert excluded['routing_included']==0;close(excluded['snap_m'],99.57691575681946)
    assert c.execute('select count(*) from sites_routage_flux where (snap_m<=50) != routing_included').fetchone()[0]==0
    checks['connector_thresholds_and_excluded_destination']='PASS'
    for table,_ in tables:
        with fiona.open(OUT/'aix_recycling_population_v02.gpkg',layer=table) as features:
            for f in features:
                g=shape(f['geometry']);assert g.is_valid and not g.is_empty
                if table=='trajets_audit':close(g.length,f['properties']['network_m'])
    checks['all_new_geometries_and_four_route_lengths']='PASS'
    with zipfile.ZipFile(OUT/'aix_recycling_population_v02.qgz') as z:
        xml=ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith('.qgs'))))
    layers=xml.findall('./projectlayers/maplayer');assert len(layers)==34
    for l in layers:
        source=l.findtext('datasource');assert source.startswith('./') and '.gpkg|' in source
        assert '|layername=' in source or ('|layerid=' in source and '|subset=SELECT ' in source)
        assert 'http' not in source and l.findtext('provider')=='ogr'
        assert l.findtext('srs/spatialrefsys/authid')=='EPSG:2154'
    checks['qgz_relative_local_sources']='PASS'
    params={r['parameter']:r for r in rows(OUT/'economic_parameters.csv')}
    assert evaluate(params)['status']=='NOT_ESTIMATED'
    # Synthetic unit test only: never written as an economic finding.
    synthetic={k:{'value':'1','source':'UNIT_TEST_ONLY'} for k in REQUIRED}
    synthetic['additional_fraction_diverted']['value']='1.1'
    try:evaluate(synthetic)
    except ValueError:pass
    else:raise AssertionError('Invalid diversion accepted')
    synthetic['additional_fraction_diverted']['value']='nan'
    try:evaluate(synthetic)
    except ValueError:pass
    else:raise AssertionError('Non-finite parameter accepted')
    checks['economic_missing_inputs_refused_and_invalid_coefficients_rejected']='PASS'
    c.close()
    report=dict(status='PASS',executed_utc=datetime.now(timezone.utc).isoformat(),checks=checks,
        not_executed=['Field visits','Occupied residential entrance verification','Causal recycling response estimation','Social cost estimation'])
    (OUT/'qa/validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
