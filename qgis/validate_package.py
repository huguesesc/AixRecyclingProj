"""Validate the delivered data and portable XML; does not substitute for QGIS."""
from pathlib import Path
import csv, json, math, hashlib, sqlite3, zipfile, shutil, tempfile
import xml.etree.ElementTree as ET
from collections import Counter
import fiona
from fiona.transform import transform_geom, transform
from shapely.geometry import shape

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
GPKG=HERE/'aix_recycling_access.gpkg'

def main():
    checks={}
    expected=json.loads((HERE/'layer_inventory.json').read_text(encoding='utf-8'))
    assert set(fiona.listlayers(GPKG))==set(expected)
    for table,entry in expected.items():
        with fiona.open(GPKG,layer=table) as src:
            assert len(src)==entry['count'] and src.crs.to_epsg()==2154
            invalid=sum(not shape(f['geometry']).is_valid or shape(f['geometry']).is_empty for f in src)
            assert invalid==0,(table,invalid)
    checks['layers_count_crs_geometry']=f'PASS: {len(expected)} couches, EPSG:2154, geometries valides et non vides'
    con=sqlite3.connect(GPKG)
    assert con.execute('pragma integrity_check').fetchone()[0]=='ok'
    assert not con.execute('pragma foreign_key_check').fetchall()
    assert {r[0] for r in con.execute('select srs_id from gpkg_geometry_columns')}=={2154}
    checks['sqlite_integrity_and_foreign_keys']='PASS'
    rows=list(csv.DictReader((ROOT/'data/processed/glass_grid_100m.csv').open(encoding='utf-8-sig')))
    source={r['grid_id']:r for r in rows}
    geo=json.loads((ROOT/'data/processed/glass_grid_100m.geojson').read_text(encoding='utf-8'))
    geos={f['properties']['grid_id']:f for f in geo['features']}
    statuses=Counter(); classes=Counter(); max_geometry_error=0.
    with fiona.open(GPKG,layer='grille_verre') as src:
        assert len(src)==len(source)==18759
        for f in src:
            a=dict(f['properties']); r=source.pop(a['grid_id']); original=geos[a['grid_id']]
            d=float(r['network_m']) if r['network_m'] else None
            assert a['network_m']==d
            assert a['status']==r['status']
            assert a['class_code']==(7 if d is None else sum(d>=b for b in [100,250,500,750,1000,2000]))
            for key,value in original['properties'].items():assert a[key]==value,(a['grid_id'],key)
            for key in ['snap_m','x','y']:assert a[key]==float(r[key])
            assert a['aerial_exact_m']==float(r['aerial_m'])
            for key in ['boundary_uncertain','omitted_site_uncertain']:assert a[key]==int(r[key]=='True')
            assert (d is None)==(a['distance_m'] is None)==(a['status']!='ok')
            if d is not None:assert d+.01>=a['aerial_exact_m']
            target=shape(transform_geom('EPSG:4326','EPSG:2154',original['geometry']))
            max_geometry_error=max(max_geometry_error,shape(f['geometry']).hausdorff_distance(target))
            statuses[a['status']]+=1;classes[str(a['class_code'])]+=1
    assert not source and max_geometry_error<1e-7
    assert statuses=={'ok':10323,'snap_over_50m':7969,'no_route_to_retained_glass':467}
    checks['all_grid_values_classes_nulls_and_geometries']='PASS: comparaison exhaustive CSV + GeoJSON'
    checks['grid_status']=dict(statuses); checks['class_counts']=dict(classes)
    checks['geometry_import_max_error_m']=max_geometry_error
    assert con.execute('select count(*) from grille_verre where network_m is null').fetchone()[0]==8436
    assert con.execute('select sum(boundary_uncertain), sum(omitted_site_uncertain) from grille_verre').fetchone()==(893,215)
    pav=json.loads((ROOT/'data/processed/pav_aix_buffer_2km.geojson').read_text(encoding='utf-8'))['features']
    pav_lookup={f['properties']['id']:f for f in pav}
    with fiona.open(GPKG,layer='collecte') as src:
        assert len(src)==len(pav_lookup)==839
        for f in src:
            a=dict(f['properties']); orig=pav_lookup.pop(a['id'])
            for k,v in orig['properties'].items():assert a[k]==v
            target=shape(transform_geom('EPSG:4326','EPSG:2154',orig['geometry']))
            assert shape(f['geometry']).distance(target)<1e-7
    assert not pav_lookup
    counts=dict(con.execute('select stream,count(*) from collecte where inside_aix=1 group by stream'))
    assert counts=={'Verre':258,'Biflux':253,'Biodechets':106,'OM':39,'Textile':14}
    assert con.execute('select count(*),sum(inside_aix),sum(routing_included) from sites_verre').fetchone()==(350,257,349)
    excluded=con.execute("select snap_m,routing_included from sites_verre where id='pav129531'").fetchone()
    assert excluded[1]==0 and abs(excluded[0]-99.6)<.05
    checks['collecte_ids_streams_dates_coordinates']='PASS: 839 fiches comparees a la source'
    checks['records_inside_aix_by_stream']=counts
    checks['distinct_glass_sites']={'inside_aix':257,'with_buffer':350,'retained_for_routing':349}
    checks['pav129531_snap_m']=excluded[0]
    # Independent GDAL transform against the projection used by the prototype.
    import sys
    sys.path.insert(0,str(ROOT/'scripts'))
    from projection import forward
    points=[(3,46.5),(5.4474,43.5298),(5.25,43.44),(5.53,43.64)]
    x,y=transform('EPSG:4326','EPSG:2154',*[list(c) for c in zip(*points)])
    projection_error=max(math.dist(forward(*p),(a,b)) for p,a,b in zip(points,x,y))
    assert projection_error<.001
    checks['projection_GDAL_vs_prototype_max_error_m']=projection_error
    with zipfile.ZipFile(HERE/'aix_recycling_access.qgz') as archive:
        assert archive.testzip() is None
        data=archive.read('aix_recycling_access.qgs')
    assert data==(HERE/'aix_recycling_access.qgs').read_bytes()
    tree=ET.fromstring(data)
    def property_text(group,key):
        return tree.findtext(f"properties/properties[@name='{group}']/properties[@name='{key}']") or tree.findtext(f'properties/{group}/{key}')
    def parts(layer):
        source=layer.findtext('datasource')
        path,tail=source.split('|layername=',1)
        table,sep,query=tail.partition('|subset=')
        return path,table,query if sep else (layer.findtext('subsetstring') or '')
    assert property_text('Paths','Absolute')=='false'
    assert tree.findtext('projectCrs/spatialrefsys/authid')=='EPSG:2154'
    entries=[]
    for layer in tree.findall('projectlayers/maplayer'):
        datasource=layer.findtext('datasource')
        assert datasource.startswith('./aix_recycling_access.gpkg|layername=')
        _,table,query=parts(layer);assert table in expected
        assert layer.findtext('provider')=='ogr'
        n=con.execute('select count(*) from "'+table+'"'+(' where '+query if query else '')).fetchone()[0]
        assert n>0,(table,query)
        entries.append({'name':layer.findtext('layername'),'count':n})
    assert {b.get('name') for b in tree.findall('Bookmarks/Bookmark')}=={'Commune entière','Centre d’Aix'}
    cats=tree.findall("projectlayers/maplayer/renderer-v2[@type='categorizedSymbol']/categories/category")
    assert [int(c.get('value')) for c in cats]==list(range(7))
    renderer=tree.find("projectlayers/maplayer/renderer-v2[@type='categorizedSymbol']")
    colors=['#ffffcc','#c7e9b4','#7fcdbb','#41b6c4','#1d91c0','#225ea8','#0c2c84']
    for i,color in enumerate(colors):
        option=renderer.find(f"symbols/symbol[@name='{i}']/layer/Option/Option[@name='color']")
        assert ','.join(option.get('value').split(',')[:4])==','.join(str(int(color[j:j+2],16)) for j in [1,3,5])+',255'
    grey=next(layer for layer in tree.findall('projectlayers/maplayer') if parts(layer)[2]=='"network_m" IS NULL')
    assert ','.join(grey.find("renderer-v2/symbols/symbol/layer/Option/Option[@name='color']").get('value').split(',')[:4])=='184,184,184,255'
    layer_ids={layer.findtext('id') for layer in tree.findall('projectlayers/maplayer')}
    assert layer_ids=={el.get('id') for el in tree.findall('.//layer-tree-layer')}
    assert layer_ids=={el.text for el in tree.findall('layer-tree-group/custom-order/item')}
    assert property_text('TitleLabel','Enabled') in ('true','1','false','0')
    assert 'sans pondération démographique' in property_text('TitleLabel','Label')
    xml=data.decode('utf-8')
    assert 'tile.openstreetmap' not in xml and '<provider encoding="UTF-8">wms' not in xml
    checks['project_xml_sources_filters_bookmarks_classes']='PASS: controle structurel, pas une ouverture QGIS'
    checks['project_layers']=entries
    # Actually relocate the two delivery files and open every data table there.
    with tempfile.TemporaryDirectory(prefix='portable_',dir=HERE/'qa') as temp:
        target=Path(temp)
        for name in ['aix_recycling_access.gpkg','aix_recycling_access.qgz']:shutil.copy2(HERE/name,target/name)
        with zipfile.ZipFile(target/'aix_recycling_access.qgz') as archive:
            relocated=ET.fromstring(archive.read('aix_recycling_access.qgs'))
        for layer in relocated.findall('projectlayers/maplayer'):
            rel,table,_=parts(layer)
            with fiona.open(target/rel,layer=table) as src:assert len(src)>0
    checks['relocated_package_read']='PASS: copie des deux fichiers, toutes les sources ouvertes avec GDAL'
    hashes=json.loads((HERE/'qa/input_hashes.json').read_text(encoding='utf-8'))
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h for name,h in hashes.items())
    checks['original_files_unchanged']=f'PASS: {len(hashes)} SHA256 identiques'
    manifests=json.loads((ROOT/'data/raw/source_manifest.json').read_text(encoding='utf-8'))
    for item in manifests:
        assert hashlib.sha256((ROOT/'data/raw'/item['file']).read_bytes()).hexdigest()==item['sha256']
    osm_manifest=json.loads((ROOT/'data/raw/osm_manifest.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT/'data/raw/osm_network.json').read_bytes()).hexdigest()==osm_manifest['sha256']
    checks['archived_source_manifest_hashes']='PASS'
    native=HERE/'qa/native_validation.json'
    checks['QGIS_native_open_render']=json.loads(native.read_text(encoding='utf-8')) if native.exists() else 'NOT_EXECUTED'
    from datetime import datetime,timezone
    checks['completed_utc']=datetime.now(timezone.utc).isoformat()
    con.close()
    (HERE/'qa/validation.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(checks,ensure_ascii=True,indent=2))

if __name__=='__main__':main()
