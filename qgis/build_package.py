r"""Package the existing v0.1 results. No download and no distance recalculation.
Run from the project root: .venv\Scripts\python.exe qgis/build_package.py
"""
import os,sys,json,csv,hashlib,ast,math
from pathlib import Path
from collections import Counter,defaultdict
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent
os.environ['MPLCONFIGDIR']=str(HERE/'qa/mpl_cache')
sys.path.insert(0,str(ROOT/'scripts'))
from projection import forward,inverse
import fiona
from fiona.transform import transform as gdal_transform, transform_geom
from shapely.geometry import shape,mapping,Point,LineString,MultiPolygon
from shapely.ops import transform
from shapely.strtree import STRtree

GPKG=HERE/'aix_recycling_access.gpkg'
COLORS=['#ffffcc','#c7e9b4','#7fcdbb','#41b6c4','#1d91c0','#225ea8','#0c2c84','#b8b8b8']
LABELS=['< 100 m','100–250 m','250–500 m','500–750 m','750–1 000 m','1–2 km','≥ 2 km','Non calculé']
THRESH=[100,250,500,750,1000,2000]
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def readcsv(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cls(v):return 7 if v is None else sum(v>=x for x in THRESH)
def truth(x):return int(x is True or x=='True' or x==1)
def write(name,geom_type,props,items):
    with fiona.open(GPKG,'w',driver='GPKG',layer=name,crs='EPSG:2154',schema={'geometry':geom_type,'properties':props},SPATIAL_INDEX='YES') as dst:
        dst.writerecords({'geometry':mapping(g),'properties':a} for g,a in items)
    with fiona.open(GPKG,layer=name) as src:
        return {'count':len(src),'bounds':list(src.bounds),'schema':src.schema,'crs':src.crs.to_string()}

def main():
    HERE.mkdir(exist_ok=True); (HERE/'qa').mkdir(exist_ok=True)
    inputs=[p for d in ['data/raw','data/processed','scripts','docs','outputs'] for p in (ROOT/d).rglob('*') if p.is_file() and 'mpl_cache' not in str(p) and '__pycache__' not in str(p)]
    inputs.extend([ROOT/'README.md',ROOT/'AIX_RECYCLING_FRICTION_PROJECT_HANDOFF.md'])
    before={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in inputs}
    save(HERE/'qa/input_hashes.json',before)
    save(HERE/'provenance.json',{'baseline':'v0.1, 2026-10-01','source_manifest':load(ROOT/'data/raw/source_manifest.json'),'osm_manifest':load(ROOT/'data/raw/osm_manifest.json'),'metric_crs':'EPSG:2154','geojson_source_crs':'EPSG:4326','collection_license':'AMP compiled layer: unresolved; no publication','osm_license':'ODbL, OpenStreetMap contributors','trajectory_values':'Copied without recalculation from glass_grid_100m.csv','input_hashes':'qa/input_hashes.json'})
    grid_geo=load(ROOT/'data/processed/glass_grid_100m.geojson')['features']
    grid_csv=readcsv(ROOT/'data/processed/glass_grid_100m.csv')
    grid_lookup={r['grid_id']:r for r in grid_csv}
    assert len(grid_lookup)==len(grid_csv)==18759
    pav=load(ROOT/'data/processed/pav_aix_buffer_2km.geojson')['features']
    sites=readcsv(ROOT/'data/processed/glass_sites_snap_audit.csv')
    status=Counter(r['status'] for r in grid_csv)
    assert status=={'ok':10323,'snap_over_50m':7969,'no_route_to_retained_glass':467}
    assert len(sites)==350
    inside_glass=[p for p in pav if p['properties']['stream']=='Verre' and p['properties']['inside_aix']]
    assert len(inside_glass)==258
    assert len({tuple(p['geometry']['coordinates']) for p in inside_glass})==257
    # Explicit source CRS (RFC 7946 coordinates), transformed by GDAL.
    boundary_raw=load(ROOT/'data/raw/aix_boundary.geojson')
    area=shape(transform_geom('EPSG:4326','EPSG:2154',boundary_raw['geometry']))
    if area.geom_type=='Polygon':area=MultiPolygon([area])
    schema={}; schema['commune']=write('commune','MultiPolygon',{'code_insee':'str','nom':'str'},[(area,{'code_insee':'13001','nom':'Aix-en-Provence'})])
    margin=area.buffer(2000)
    if margin.geom_type=='Polygon':margin=MultiPolygon([margin])
    schema['marge_2km']=write('marge_2km','MultiPolygon',{'buffer_m':'int'},[(margin,{'buffer_m':2000})])
    pav_props={'id':'str','stream':'str','address':'str','commune':'str','source_date':'str','inside_aix':'int','declared_aix':'int'}
    pav_rows=[]
    for f in pav:
        a=dict(f['properties']); a['inside_aix']=truth(a['inside_aix']);a['declared_aix']=truth(a['declared_aix'])
        pav_rows.append((shape(transform_geom('EPSG:4326','EPSG:2154',f['geometry'])),a))
    schema['collecte']=write('collecte','Point',pav_props,pav_rows)
    site_rows=[]
    for r in sites:
        a={k:r[k] for k in ['id','stream','address','commune','source_date','member_ids']}
        a.update(containers=int(r['containers']),inside_aix=truth(r['inside_aix']),snap_m=float(r['snap_m']),routing_included=int(float(r['snap_m'])<=50))
        site_rows.append((Point(float(r['x']),float(r['y'])),a))
    site_props={**{k:'str' for k in ['id','stream','address','commune','source_date','member_ids']},'containers':'int','inside_aix':'int','snap_m':'float','routing_included':'int'}
    schema['sites_verre']=write('sites_verre','Point',site_props,site_rows)
    grid_rows=[]; rounded_changes=[]
    for f in grid_geo:
        p=f['properties'];r=grid_lookup[p['grid_id']]
        d=float(r['network_m']) if r['network_m'] else None
        assert p['classe']==LABELS[cls(d)] and p['color']==COLORS[cls(d)]
        assert p['distance_m']==(None if d is None else round(d))
        if cls(d)!=cls(p['distance_m']):rounded_changes.append(p['grid_id'])
        a=dict(p);a.update(network_m=d,aerial_exact_m=float(r['aerial_m']),snap_m=float(r['snap_m']),x=float(r['x']),y=float(r['y']),boundary_uncertain=truth(r['boundary_uncertain']),omitted_site_uncertain=truth(r['omitted_site_uncertain']),class_code=cls(d))
        g=shape(transform_geom('EPSG:4326','EPSG:2154',f['geometry']))
        if g.geom_type=='Polygon':g=MultiPolygon([g])
        grid_rows.append((g,a))
    grid_props={'grid_id':'str','distance_m':'int','aerial_m':'int','status':'str','reserve':'str','classe':'str','color':'str','network_m':'float','aerial_exact_m':'float','snap_m':'float','x':'float','y':'float','boundary_uncertain':'int','omitted_site_uncertain':'int','class_code':'int'}
    schema['grille_verre']=write('grille_verre','MultiPolygon',grid_props,grid_rows)
    schema['centres_grille']=write('centres_grille','Point',grid_props,[(Point(a['x'],a['y']),a) for _,a in grid_rows])
    print('Primary layers written',flush=True)
    # Load exact predicate without importing/running the prototype module.
    module=ast.parse((ROOT/'scripts/build_baseline.py').read_text(encoding='utf-8'))
    func=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='way_allowed')
    ns={};exec(compile(ast.Module(body=[func],type_ignores=[]),'<original way_allowed>','exec'),ns)
    allowed=ns['way_allowed']
    osm=load(ROOT/'data/raw/osm_network.json');nodes={n['id']:n for n in osm['elements'] if n['type']=='node'}
    xy={k:forward(n['lon'],n['lat']) for k,n in nodes.items()}
    blocked={k for k,n in nodes.items() if n.get('tags',{}).get('foot') in ['no','private'] or (n.get('tags',{}).get('access') in ['no','private'] and n.get('tags',{}).get('foot') not in ['yes','designated','permissive'])}
    physical={};roads=[];usedways=0
    for w in osm['elements']:
        if w['type']!='way':continue
        t=w.get('tags',{});keep=allowed(t)
        if keep:usedways+=1
        # Reproduce the local HTML background's rounded/simplified geometry.
        if t.get('area')!='yes' and t.get('highway') not in ['construction','proposed']:
            cs=[(round(nodes[k]['lon'],6),round(nodes[k]['lat'],6)) for k in w['nodes'] if k in nodes]
            if len(cs)>1:
                g=transform(forward,LineString(cs).simplify(.000015))
                roads.append((g,dict(osm_way_id=str(w['id']),name=t.get('name') or t.get('ref') or '',highway=t.get('highway'),way_predicate=int(keep),foot=t.get('foot'),access=t.get('access'),oneway_foot=t.get('oneway:foot'),tags_json=json.dumps(t,ensure_ascii=False))))
        if not keep:continue
        for u,v in zip(w['nodes'],w['nodes'][1:]):
            if u==v or u in blocked or v in blocked:continue
            a,b=sorted((u,v));line=LineString([xy[a],xy[b]])
            if line.length==0:continue
            e=physical.setdefault((a,b),dict(a=a,b=b,line=line,ab=False,ba=False,ways=set()))
            e['ways'].add(str(w['id']))
            ow=t.get('oneway:foot','no')
            directions=[(u,v)] if ow in ['yes','1','true'] else ([(v,u)] if ow=='-1' else [(u,v),(v,u)])
            for start,end in directions:e['ab' if start==a else 'ba']=True
    segments=list(physical.values())
    assert len(segments)==318941 and usedways==43965
    road_props={'osm_way_id':'str','name':'str','highway':'str','way_predicate':'int','foot':'str','access':'str','oneway_foot':'str','tags_json':'str'}
    schema['fond_voies']=write('fond_voies','LineString',road_props,roads)
    seg_rows=[(e['line'],dict(segment_id=i,node_a=str(e['a']),node_b=str(e['b']),allow_ab=int(e['ab']),allow_ba=int(e['ba']),length_m=e['line'].length,osm_way_ids=';'.join(sorted(e['ways'])))) for i,e in enumerate(segments)]
    seg_props={'segment_id':'int','node_a':'str','node_b':'str','allow_ab':'int','allow_ba':'int','length_m':'float','osm_way_ids':'str'}
    schema['reseau_calcul']=write('reseau_calcul','LineString',seg_props,seg_rows)
    print('Network and reference ways written',flush=True)
    tree=STRtree([e['line'] for e in segments])
    connectors=[];max_snap_error=0
    for g,a in site_rows:
        idx=int(tree.nearest(g)); line=segments[idx]['line'];q=line.interpolate(line.project(g));d=g.distance(q)
        max_snap_error=max(max_snap_error,abs(d-a['snap_m']))
        connectors.append((LineString([g,q]),dict(id=a['id'],snap_m=d,routing_included=a['routing_included'],segment_id=idx)))
    assert max_snap_error<1e-6
    schema['raccordements_bornes']=write('raccordements_bornes','LineString',{'id':'str','snap_m':'float','routing_included':'int','segment_id':'int'},connectors)
    # Stratified diagnostics: 3 statuses x centre/periphery + both caveat types.
    cx,cy=forward(5.4474,43.5298)
    selected=[];seen=set()
    for centre in [True,False]:
        for state in ['ok','snap_over_50m','no_route_to_retained_glass']:
            candidates=[a for _,a in grid_rows if a['status']==state and ((math.hypot(a['x']-cx,a['y']-cy)<=2000)==centre)]
            chosen=min(candidates,key=lambda a:math.hypot(a['x']-cx,a['y']-cy)) if centre else max(candidates,key=lambda a:a['snap_m'] if state!='ok' else a['network_m'])
            selected.append((chosen,('Centre' if centre else 'Périphérie')+' / '+state));seen.add(chosen['grid_id'])
    for flag in ['boundary_uncertain','omitted_site_uncertain']:
        chosen=next(a for _,a in grid_rows if a[flag] and a['grid_id'] not in seen)
        selected.append((chosen,flag));seen.add(chosen['grid_id'])
    sample_rows=[];sample_lines=[]
    for j,(a,label) in enumerate(selected,1):
        p=Point(a['x'],a['y']);idx=int(tree.nearest(p));ln=segments[idx]['line'];q=ln.interpolate(ln.project(p))
        max_snap_error=max(max_snap_error,abs(p.distance(q)-a['snap_m']))
        props=dict(sample_id=f'C{j:02d}',reason=label,**a)
        sample_rows.append((p,props));sample_lines.append((LineString([p,q]),dict(sample_id=f'C{j:02d}',grid_id=a['grid_id'],snap_m=a['snap_m'],status=a['status'])))
    schema['echantillon_qa']=write('echantillon_qa','Point',{'sample_id':'str','reason':'str',**grid_props},sample_rows)
    schema['raccordements_qa']=write('raccordements_qa','LineString',{'sample_id':'str','grid_id':'str','snap_m':'float','status':'str'},sample_lines)
    assert max_snap_error<1e-6
    with (HERE/'qa/echantillon.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=list(sample_rows[0][1]));writer.writeheader();writer.writerows(a for _,a in sample_rows)
    save(HERE/'layer_inventory.json',schema)
    summary={'qgis_detected':False,'qgis_native_validation':'NOT_EXECUTED','fiona':fiona.__version__,'gdal':fiona.__gdal_version__,'grid_status':dict(status),'class_counts':dict(Counter(a['class_code'] for _,a in grid_rows)),'rounded_distance_changes_class_count':len(rounded_changes),'rounded_distance_changes_class_ids':rounded_changes,'source_predicate_sha256':hashlib.sha256(ast.unparse(func).encode()).hexdigest(),'network_physical_segments':len(segments),'network_used_ways':usedways,'max_snap_error_m':max_snap_error,'sample_count':len(selected)}
    save(HERE/'qa/build_summary.json',summary)
    after={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in inputs}
    assert before==after,'Source file modified'
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
    from write_project import build_project
    build_project(schema,area.bounds)

if __name__=='__main__':main()
