"""Separate v0.2: fiscal-population centroids, address origins and PAV-only streams.
Original files and baseline GIS data are never overwritten.
"""
from pathlib import Path
from collections import defaultdict, Counter
from datetime import datetime, timezone
import csv, gzip, hashlib, io, json, math, re, sqlite3, sys, zipfile
import fiona
from shapely.geometry import shape, mapping, box, Point, LineString
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
import networkx as nx
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'qgis/aix_recycling_access.gpkg'
RAW=ROOT/'data/raw/v02'
OUT=ROOT/'qgis/v02'
OUT.mkdir(parents=True,exist_ok=True);(OUT/'qa').mkdir(exist_ok=True)
GPKG=OUT/'aix_recycling_population_v02.gpkg'
THRESH=[100,250,500,750,1000,2000]
STREAMS=['Verre','Biflux','Biodechets']

def dump(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def csvwrite(path,rows):
    assert rows
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
def readcsv(path):return list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def category(d):return 7 if d is None else sum(d>=b for b in THRESH)
def write(table,kind,schema,rows):
    assert rows,table
    with fiona.open(GPKG,'w',driver='GPKG',layer=table,crs='EPSG:2154',schema={'geometry':kind,'properties':schema},SPATIAL_INDEX='YES') as f:
        f.writerecords({'geometry':mapping(g),'properties':r} for g,r in rows)
    return len(rows)

def population(area):
    to_l93=Transformer.from_crs(3035,2154,always_xy=True)
    to_laea=Transformer.from_crs(2154,3035,always_xy=True)
    broad=box(*transform(to_laea.transform,area).bounds).buffer(300).bounds
    result=[];source_rows=[];scanned=0
    with zipfile.ZipFile(RAW/'filosofi2021_200m_csv.zip') as z:
        names=[n for n in z.namelist() if n.lower().endswith('.csv')]
        print('Population CSVs',names,flush=True)
        for name in names:
            if any(k in name.lower() for k in ['martinique','reunion']):continue
            with z.open(name) as binary:
                text=io.TextIOWrapper(binary,encoding='utf-8-sig',newline='')
                header=text.readline();text.seek(0)
                reader=csv.DictReader(text,delimiter=';' if header.count(';')>header.count(',') else ',')
                assert {'idcar_200m','ind','i_est_200','lcog_geo'}<=set(reader.fieldnames),reader.fieldnames
                for raw in reader:
                    scanned+=1
                    m=re.fullmatch(r'CRS3035RES200mN(\d+)E(\d+)',raw['idcar_200m'])
                    if not m:continue
                    y,x=map(int,m.groups())
                    if x+200<broad[0] or x>broad[2] or y+200<broad[1] or y>broad[3]:continue
                    poly=transform(to_l93.transform,box(x,y,x+200,y+200))
                    if not poly.intersects(area) or poly.intersection(area).area<.001:continue
                    center=Point(*to_l93.transform(x+100,y+100))
                    covered=area.covers(poly)
                    ind=float(raw['ind'].replace(',','.')) if raw['ind'] else None
                    assert ind is not None and ind>=0,raw
                    row=dict(origin_id=raw['idcar_200m'],ind=ind,men=float(raw['men'].replace(',','.')),
                        i_est_200=int(raw['i_est_200']),i_est_1km=int(raw.get('i_est_1km',raw.get('i_est_1Km','0'))),
                        idcar_nat=raw.get('idcar_nat',raw.get('id_car_nat','')),lcog_geo=raw['lcog_geo'],
                        source_year=2021,fully_inside=int(covered),centroid_inside=int(area.covers(center)),
                        boundary_cell=int(not covered),aix_area_fraction=poly.intersection(area).area/poly.area,
                        x=center.x,y=center.y,origin_type='INSEE 200m centroid; not dwelling entrance')
                    result.append((poly,center,row));source_rows.append(raw)
    assert result and len({r['origin_id'] for _,_,r in result})==len(result)
    csvwrite(OUT/'qa/insee_selected_source_rows.csv',source_rows)
    print('Population cells',len(result),'national rows scanned',scanned,flush=True)
    return result,scanned

def addresses(area):
    to_l93=Transformer.from_crs(4326,2154,always_xy=True)
    rows=[];outside=[];invalid=[]
    with gzip.open(RAW/'ban_13.csv.gz','rt',encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f,delimiter=';'):
            if r['code_insee']!='13001':continue
            if not r['lon'] or not r['lat']:invalid.append(r['id']);continue
            p=Point(*to_l93.transform(float(r['lon']),float(r['lat'])))
            if not area.covers(p):outside.append(r['id']);continue
            a=dict(origin_id='BAN:'+r['id'],ban_id=r['id'],numero=r['numero'],nom_voie=r['nom_voie'],
                type_position=r.get('type_position',''),certification_commune=r.get('certification_commune',''),
                source_position=r.get('source_position',''),code_insee=r['code_insee'],
                residential_status='UNKNOWN: BAN does not identify residential occupancy',
                population_weight=None,x=p.x,y=p.y,origin_type='BAN address; occupancy unknown')
            rows.append((p,a))
    assert rows and len({r['origin_id'] for _,r in rows})==len(rows)
    return rows,dict(outside_boundary_ids=outside,missing_geometry_ids=invalid)

def load_network():
    segments=[]
    with fiona.open(BASE,layer='reseau_calcul') as src:
        for f in src:segments.append((shape(f['geometry']),dict(f['properties'])))
    assert len(segments)==318941
    tree=STRtree([g for g,_ in segments])
    return segments,tree

def solve(segments,tree,origins,stream,sites,max_snap=50,paths_for=()):
    attachments=defaultdict(list);origin_nodes={};site_nodes={};snaps={};nearest={}
    def attach(p,key,destination=False):
        i=int(tree.nearest(p));line=segments[i][0];distance=line.distance(p)
        snaps[key]=float(distance);nearest[key]=i
        if distance>max_snap:return None
        node=('dest:' if destination else 'origin:')+key
        attachments[i].append((line.project(p),node));return node
    for p,a in sites:site_nodes[a['id']]=attach(p,a['id'],True)
    for p,a in origins:origin_nodes[a['origin_id']]=attach(p,a['origin_id'])
    graph=nx.DiGraph()
    for i,(line,e) in enumerate(segments):
        seq=[(0,e['node_a'])]+sorted(attachments.get(i,[]))+[(line.length,e['node_b'])]
        for (s,u),(t,v) in zip(seq,seq[1:]):
            if e['allow_ab']:graph.add_edge(u,v,weight=max(0,t-s))
            if e['allow_ba']:graph.add_edge(v,u,weight=max(0,t-s))
    reverse=graph.reverse(copy=False)
    # An explicit copy is needed to add the super-source without mutating the physical graph.
    reverse=nx.DiGraph(reverse)
    for p,a in sites:
        node=site_nodes[a['id']]
        if node is not None:reverse.add_edge('SOURCE',node,weight=snaps[a['id']])
    if 'SOURCE' in reverse:dist=nx.single_source_dijkstra_path_length(reverse,'SOURCE',weight='weight')
    else:dist={}
    kd=cKDTree([(p.x,p.y) for p,_ in sites])
    omitted=[(p.x,p.y) for p,a in sites if site_nodes[a['id']] is None]
    omitted_kd=cKDTree(omitted) if omitted else None
    results=[]
    with fiona.open(BASE,layer='marge_2km') as src:margin=shape(next(iter(src))['geometry'])
    for p,a in origins:
        key=a['origin_id'];node=origin_nodes[key];d=dist.get(node)
        network=None if d is None else float(d+snaps[key])
        aerial=float(kd.query((p.x,p.y))[0])
        assert network is None or network+.01>=aerial,(key,network,aerial)
        r=dict(origin_id=key,stream=stream,network_m=network,snap_m=snaps[key],aerial_m=aerial,
            status='ok' if network is not None else ('snap_over_50m' if node is None else 'no_route_to_retained_destination'),
            class_code=category(network),max_snap_m=max_snap,
            boundary_uncertain=int(network is not None and network>=p.distance(margin.boundary)),
            omitted_site_uncertain=int(network is not None and omitted_kd is not None and omitted_kd.query((p.x,p.y))[0]<network),
            segment_id=segments[nearest[key]][1]['segment_id'])
        results.append((p,r))
    paths=[]
    for key in paths_for:
        node=origin_nodes[key]
        if node is None or node not in dist:continue
        nodes=nx.shortest_path(reverse,'SOURCE',node,weight='weight')[1:][::-1]
        coords={}
        for line,e in segments:coords[e['node_a']]=line.coords[0];coords[e['node_b']]=line.coords[-1]
        for i,items in attachments.items():
            for position,n in items:coords[n]=segments[i][0].interpolate(position).coords[0]
        origin=next(p for p,a in origins if a['origin_id']==key)
        destination_id=nodes[-1].removeprefix('dest:')
        dest=next(p for p,a in sites if a['id']==destination_id)
        line=LineString([origin.coords[0]]+[coords[n] for n in nodes]+[dest.coords[0]])
        target=next(r['network_m'] for _,r in results if r['origin_id']==key)
        assert abs(line.length-target)<1e-6,(key,line.length,target)
        paths.append((line,dict(origin_id=key,destination_id=destination_id,stream=stream,network_m=target,validation='NOT FIELD VERIFIED')))
    site_audit=[(p,dict(**a,snap_m=snaps[a['id']],routing_included=int(site_nodes[a['id']] is not None),segment_id=segments[nearest[a['id']]][1]['segment_id'])) for p,a in sites]
    del reverse,graph,dist
    return results,site_audit,paths

def weighted(rows,pop,scope):
    selected={r['origin_id']:r for _,_,r in pop if scope=='centroid_in_aix' and r['centroid_inside'] or scope=='fully_inside' and r['fully_inside']}
    total=sum(r['ind'] for r in selected.values());known=[];unknown=0.;statuses=Counter()
    for _,r in rows:
        if r['origin_id'] not in selected:continue
        w=selected[r['origin_id']]['ind'];statuses[r['status']]+=w
        if r['network_m'] is None:unknown+=w
        else:known.append((r['network_m'],w))
    known.sort();known_weight=sum(w for d,w in known)
    def quantile(q):
        if not known_weight:return None
        acc=0.
        for d,w in known:
            acc+=w
            if acc>=q*known_weight:return d
    return dict(scope=scope,denominator_fiscal_individuals=total,known_fiscal_individuals=known_weight,
        unknown_fiscal_individuals=unknown,unknown_share=unknown/total,
        imputed_population_share=sum(r['ind'] for r in selected.values() if r['i_est_200']==1)/total,
        mean_m_among_calculable=sum(d*w for d,w in known)/known_weight if known_weight else None,
        median_m_among_calculable=quantile(.5),p90_m_among_calculable=quantile(.9),
        statuses_fiscal_individuals=dict(statuses),
        threshold_shares={str(t):dict(known_under_fiscal_individuals=sum(w for d,w in known if d<t),
            known_under_share=sum(w for d,w in known if d<t)/total,
            unresolved_share=unknown/total,
            upper_bound_if_all_unknown_under=(sum(w for d,w in known if d<t)+unknown)/total) for t in [100,250,500,750]})

def main():
    before={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [BASE,ROOT/'data/raw/osm_network.json',ROOT/'data/processed/glass_grid_100m.csv']}
    dump(OUT/'qa/baseline_hashes_before.json',before)
    with fiona.open(BASE,layer='commune') as src:area=shape(next(iter(src))['geometry'])
    pop,scanned=population(area);ban,ban_qa=addresses(area)
    dump(OUT/'qa/ban_selection.json',ban_qa)
    segments,tree=load_network();print('Network loaded',len(segments),flush=True)
    all_origins=[(p,dict(origin_id=r['origin_id'])) for _,p,r in pop]+[(p,dict(origin_id=r['origin_id'])) for p,r in ban]
    baseline=readcsv(ROOT/'data/processed/glass_grid_100m.csv')
    all_origins +=[(Point(float(r['x']),float(r['y'])),dict(origin_id='BASE:'+r['grid_id'])) for r in baseline]
    sites_by_stream=defaultdict(dict)
    with fiona.open(BASE,layer='collecte') as src:
        for f in src:
            a=dict(f['properties']);p=shape(f['geometry'])
            if a['stream'] not in STREAMS:continue
            key=(p.x,p.y)
            if key in sites_by_stream[a['stream']]:
                sites_by_stream[a['stream']][key][1]['member_ids']+=';'+a['id']
            else:sites_by_stream[a['stream']][key]=(p,dict(id=a['id'],stream=a['stream'],member_ids=a['id'],inside_aix=a['inside_aix'],address=a['address']))
    all_routes=[];site_audits=[];qa_paths=[];metrics={};reproduction={};result_by_stream={}
    sample_ids=['BASE:'+r['grid_id'] for r in readcsv(ROOT/'qgis/qa/echantillon.csv')]
    for stream in STREAMS:
        print('Route',stream,flush=True)
        paths=sample_ids if stream=='Verre' else []
        routes,audit,lines=solve(segments,tree,all_origins,stream,list(sites_by_stream[stream].values()),paths_for=paths)
        by_id={r['origin_id']:r for _,r in routes};result_by_stream[stream]=by_id
        site_audits+=audit;qa_paths+=lines
        if stream=='Verre':
            errors=[];status_errors=[];snap_errors=[]
            for r in baseline:
                a=by_id['BASE:'+r['grid_id']];d=float(r['network_m']) if r['network_m'] else None
                assert (a['network_m'] is None)==(d is None)
                if d is not None:errors.append(abs(a['network_m']-d))
                snap_errors.append(abs(a['snap_m']-float(r['snap_m'])))
                expected=r['status'].replace('no_route_to_retained_glass','no_route_to_retained_destination')
                if a['status']!=expected:status_errors.append(r['grid_id'])
                assert a['class_code']==category(d)
                assert a['boundary_uncertain']==int(r['boundary_uncertain']=='True')
                assert a['omitted_site_uncertain']==int(r['omitted_site_uncertain']=='True')
            assert not status_errors and max(errors)<1e-6 and max(snap_errors)<1e-6
            reproduction=dict(cells_checked=len(baseline),max_distance_error_m=max(errors),max_snap_error_m=max(snap_errors),statuses_match=True,classes_match=True,reserves_match=True)
            print('Baseline reproduced',reproduction,flush=True)
        pop_rows=[(p,r) for p,r in routes if r['origin_id'].startswith('CRS')]
        metrics[stream]=[weighted(pop_rows,pop,scope) for scope in ['fully_inside','centroid_in_aix']]
        # Save baseline-grid extension and BAN without suggesting demographic weights.
        all_routes+=routes
    # Diagnostic sensitivity: only a stricter connector, not a coverage-increasing threshold.
    glass25,_,_=solve(segments,tree,[(p,dict(origin_id=r['origin_id'])) for _,p,r in pop], 'Verre',list(sites_by_stream['Verre'].values()),max_snap=25)
    sensitivity=[weighted(glass25,pop,scope) for scope in ['fully_inside','centroid_in_aix']]
    props={k:('str' if isinstance(v,str) else 'float' if isinstance(v,float) else 'int') for k,v in pop[0][2].items()}
    inventory={}
    inventory['population_200m']=write('population_200m','Polygon',props,[(g,r) for g,p,r in pop])
    inventory['origines_population']=write('origines_population','Point',props,[(p,r) for g,p,r in pop])
    ban_schema={k:('float' if k in ['population_weight','x','y'] else 'str') for k in ban[0][1]}
    inventory['adresses_ban']=write('adresses_ban','Point',ban_schema,ban)
    route_props={'origin_id':'str','stream':'str','network_m':'float','snap_m':'float','aerial_m':'float','status':'str','class_code':'int','max_snap_m':'int','boundary_uncertain':'int','omitted_site_uncertain':'int','segment_id':'int'}
    inventory['distances_origines']=write('distances_origines','Point',route_props,all_routes)
    inventory['verre_seuil25_diagnostic']=write('verre_seuil25_diagnostic','Point',route_props,glass25)
    origin_geoms={r['origin_id']:g for g,p,r in pop}
    pop_meta={r['origin_id']:r for g,p,r in pop}
    poly_routes=[(origin_geoms[r['origin_id']],dict(**r,ind=pop_meta[r['origin_id']]['ind'],i_est_200=pop_meta[r['origin_id']]['i_est_200'],boundary_cell=pop_meta[r['origin_id']]['boundary_cell'],centroid_inside=pop_meta[r['origin_id']]['centroid_inside'])) for p,r in all_routes if r['origin_id'] in origin_geoms]
    inventory['accessibilite_population']=write('accessibilite_population','Polygon',{**route_props,'ind':'float','i_est_200':'int','boundary_cell':'int','centroid_inside':'int'},poly_routes)
    site_schema={'id':'str','stream':'str','member_ids':'str','inside_aix':'int','address':'str','snap_m':'float','routing_included':'int','segment_id':'int'}
    inventory['sites_routage_flux']=write('sites_routage_flux','Point',site_schema,site_audits)
    inventory['trajets_audit']=write('trajets_audit','LineString',{'origin_id':'str','destination_id':'str','stream':'str','network_m':'float','validation':'str'},qa_paths)
    grid_geoms={}
    with fiona.open(BASE,layer='grille_verre') as src:
        for f in src:grid_geoms['BASE:'+f['properties']['grid_id']]=shape(f['geometry'])
    grid_routes=[(grid_geoms[r['origin_id']],r) for _,r in all_routes if r['origin_id'].startswith('BASE:') and r['stream']!='Verre']
    inventory['grille_flux_pav_100m']=write('grille_flux_pav_100m','MultiPolygon',route_props,grid_routes)
    csvwrite(OUT/'distances_origines.csv',[r for _,r in all_routes])
    table=[]
    for stream,scopes in metrics.items():
        for m in scopes:
            for t,r in m['threshold_shares'].items():
                table.append(dict(stream=stream,scope=m['scope'],threshold_m=int(t),denominator_fiscal_individuals=m['denominator_fiscal_individuals'],known_under_fiscal_individuals=r['known_under_fiscal_individuals'],known_under_pct=100*r['known_under_share'],unknown_pct=100*r['unresolved_share'],upper_pct_if_unknown_under=100*r['upper_bound_if_all_unknown_under'],median_m_among_calculable=m['median_m_among_calculable'],p90_m_among_calculable=m['p90_m_among_calculable']))
    csvwrite(OUT/'accessibility_statistics.csv',table)
    # Link the population centroids back to the nearest archived grid centre for comparison only.
    kd=cKDTree([(float(r['x']),float(r['y'])) for r in baseline]);comparison=[]
    for _,p,r in pop:
        offset,i=kd.query((p.x,p.y));b=baseline[i];v=result_by_stream['Verre'][r['origin_id']]
        old=float(b['network_m']) if b['network_m'] else None
        comparison.append(dict(origin_id=r['origin_id'],baseline_grid_id=b['grid_id'],centre_offset_m=float(offset),baseline_network_m=old,v02_network_m=v['network_m'],baseline_class=category(old),v02_class=v['class_code'],delta_m=None if old is None or v['network_m'] is None else v['network_m']-old,comparison='Different origins; not evidence of improved route accuracy'))
    csvwrite(OUT/'comparison_origins.csv',comparison)
    summary=dict(version='v0.2',created_utc=datetime.now(timezone.utc).isoformat(),source_year=2021,
        network_and_pav_year=2026,source_scope='Fiscal households, not census population; student and collective-residence bias',
        origins='200m LAEA grid centres reprojected to EPSG:2154; BAN addresses unweighted and occupancy unknown',
        national_population_rows_scanned=scanned,population_cells_intersecting=len(pop),
        fiscal_individuals_intersecting_cells=sum(r['ind'] for _,_,r in pop),
        boundary_cells=sum(r['boundary_cell'] for _,_,r in pop),
        fiscal_individuals_boundary_cells_unallocated=sum(r['ind'] for _,_,r in pop if r['boundary_cell']),
        ban_address_origins=len(ban),baseline_reproduction=reproduction,metrics=metrics,
        diagnostic_glass_snap25=sensitivity,method_comparison='Original graph restrictions and 50m connectors unchanged; new origins and population weights. 25m run is a separate stricter sensitivity.',
        field_validation='NOT EXECUTED',packaging_service='PAV-only; home-collection geography unavailable',
        layer_counts=inventory,route_counts={s:dict(Counter(r['status'] for p,r in all_routes if r['stream']==s)) for s in STREAMS})
    dump(OUT/'summary.json',summary)
    after={name:sha(ROOT/name) for name in before}
    assert before==after
    dump(OUT/'qa/baseline_hashes_after.json',after)
    print(json.dumps({k:summary[k] for k in ['population_cells_intersecting','boundary_cells','ban_address_origins','layer_counts']},indent=2),flush=True)

if __name__=='__main__':main()
