"""Reproducible glass-accessibility pilot from archived municipal and OSM inputs."""
import os, json, csv, math, html
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'outputs/qa/mpl_cache')
import numpy as np
import networkx as nx
from scipy.spatial import cKDTree
from shapely.geometry import shape, Point, LineString, box, mapping
from shapely.ops import transform
from shapely.strtree import STRtree
import folium
from branca.element import MacroElement, Template
from projection import forward, inverse

RAW=ROOT/'data/raw'; OUT=ROOT/'outputs'; DATA=ROOT/'data/processed'
for p in [OUT, DATA, OUT/'qa']: p.mkdir(parents=True,exist_ok=True)
STEP=100
MAX_SNAP=50
LABELS=['< 100 m','100–250 m','250–500 m','500–750 m','750–1 000 m','1–2 km','≥ 2 km','Non calculé']
COLORS=['#ffffcc','#c7e9b4','#7fcdbb','#41b6c4','#1d91c0','#225ea8','#0c2c84','#b8b8b8']
THRESHOLDS=[100,250,500,750,1000,2000]

def dump(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def csvwrite(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def cat(v): return 7 if v is None else sum(v>=b for b in THRESHOLDS)

def way_allowed(t):
    h=t.get('highway')
    if h in ['motorway','motorway_link','trunk','trunk_link','construction','proposed','raceway','bus_guideway','escape']:
        return False
    if t.get('area')=='yes': return False
    foot=t.get('foot')
    if foot in ['no','private','use_sidepath']: return False
    if foot not in ['yes','designated','permissive'] and t.get('access') in ['no','private','customers','permit']:
        return False
    if h=='cycleway' and foot not in ['yes','designated','permissive']: return False
    return True

def main():
    boundary=json.loads((RAW/'aix_boundary.geojson').read_text(encoding='utf-8'))
    area=transform(forward,shape(boundary['geometry']))
    margin=area.buffer(2000)
    raw=json.loads((RAW/'poi_all.json').read_text(encoding='utf-8'))
    records=[]; issues=[]; seen=set()
    for r in raw:
        if r['parametre0']!='mdmp-2-0-point-dapport-volontaire-mamp': continue
        if not r.get('pointgeo'):
            issues.append(dict(id=r['id'],issue='missing_geometry',detail=r.get('address'))); continue
        lon,lat=r['pointgeo']['lon'],r['pointgeo']['lat']; x,y=forward(lon,lat)
        p=Point(x,y)
        if not margin.covers(p): continue
        if r['id'] in seen:
            issues.append(dict(id=r['id'],issue='duplicate_id',detail='kept_first')); continue
        seen.add(r['id'])
        for stream in r['parametre1'] or ['UNKNOWN']:
            records.append(dict(id=r['id'],stream=stream,lon=lon,lat=lat,x=x,y=y,address=r['address'],commune=r['commune'],source_date=r['datemaj'],inside_aix=area.covers(p),declared_aix='13001' in (r['codeinsee'] or [])))
    csvwrite(DATA/'pav_aix_buffer_2km.csv',records)
    features=[dict(type='Feature',geometry=dict(type='Point',coordinates=[r['lon'],r['lat']]),properties={k:v for k,v in r.items() if k not in ['x','y','lon','lat']}) for r in records]
    dump(DATA/'pav_aix_buffer_2km.geojson',dict(type='FeatureCollection',features=features))
    # Keep container records; collapse exact coordinate duplicates for accessibility only.
    glass=[]; locations=defaultdict(list)
    for r in records:
        if r['stream']=='Verre': locations[(r['lon'],r['lat'])].append(r)
        if r['inside_aix']!=r['declared_aix']:
            issues.append(dict(id=r['id'],issue='boundary_code_disagreement',detail=r['address']))
    for values in locations.values():
        r=values[0].copy(); r['member_ids']=';'.join(v['id'] for v in values); r['containers']=len(values); glass.append(r)
    print('Glass records / locations:',sum(r['stream']=='Verre' for r in records),len(glass),flush=True)

    osm=json.loads((RAW/'osm_network.json').read_text(encoding='utf-8'))
    nodes={n['id']:n for n in osm['elements'] if n['type']=='node'}
    xy={k:forward(n['lon'],n['lat']) for k,n in nodes.items()}
    restricted={k for k,n in nodes.items() if n.get('tags',{}).get('foot') in ['no','private'] or (n.get('tags',{}).get('access') in ['no','private'] and n.get('tags',{}).get('foot') not in ['yes','designated','permissive'])}
    physical={}; excluded=Counter(); ways_used=0; conditional=0
    for way in osm['elements']:
        if way['type']!='way': continue
        t=way.get('tags',{})
        if not way_allowed(t): excluded[t.get('highway','unknown')]+=1; continue
        ways_used+=1
        conditional+=int(any('conditional' in k for k in t))
        foot_oneway=t.get('oneway:foot','no')
        for u,v in zip(way['nodes'],way['nodes'][1:]):
            if u==v or u in restricted or v in restricted: continue
            a,b=sorted((u,v)); line=LineString([xy[a],xy[b]])
            if line.length==0: continue
            entry=physical.setdefault((a,b),dict(a=a,b=b,line=line,ab=False,ba=False))
            permitted=[]
            if foot_oneway in ['yes','1','true']: permitted=[(u,v)]
            elif foot_oneway=='-1': permitted=[(v,u)]
            else: permitted=[(u,v),(v,u)]
            for start,end in permitted: entry['ab' if start==a else 'ba']=True
    segments=list(physical.values()); lines=[v['line'] for v in segments]; tree=STRtree(lines)
    print('Network segments:',len(lines),flush=True)
    xmin,ymin,xmax,ymax=area.bounds
    xs=np.arange(math.floor(xmin/STEP)*STEP+STEP/2,xmax,STEP)
    ys=np.arange(math.floor(ymin/STEP)*STEP+STEP/2,ymax,STEP)
    grid=[]
    for y in ys:
        for x in xs:
            if area.covers(Point(x,y)):
                lon,lat=inverse(x,y)
                grid.append(dict(grid_id=f'{int(x)}_{int(y)}',x=float(x),y=float(y),lon=lon,lat=lat))
    attachments=defaultdict(list)
    def attach(row,prefix):
        p=Point(row['x'],row['y']); i=int(tree.nearest(p)); line=lines[i]
        d=line.distance(p); row['snap_m']=float(d)
        if d>MAX_SNAP:
            row['node']=None; return
        node=prefix+row['id'] if 'id' in row else prefix+row['grid_id']
        row['node']=node
        attachments[i].append((line.project(p),node))
    for r in glass:
        attach(r,'pav:')
        if r['node'] is None: issues.append(dict(id=r['id'],issue='glass_snap_over_50m',detail=round(r['snap_m'],1)))
    for r in grid: attach(r,'cell:')
    G=nx.DiGraph()
    for i,e in enumerate(segments):
        seq=[(0,e['a'])]+sorted(attachments.get(i,[]))+[(e['line'].length,e['b'])]
        for (s,u),(t,v) in zip(seq,seq[1:]):
            if e['ab']: G.add_edge(u,v,weight=max(0,t-s))
            if e['ba']: G.add_edge(v,u,weight=max(0,t-s))
    R=G.reverse(copy=True)
    for r in glass:
        if r['node'] is not None: R.add_edge('SOURCE',r['node'],weight=r['snap_m'])
    dist=nx.single_source_dijkstra_path_length(R,'SOURCE',weight='weight')
    kd=cKDTree([(r['x'],r['y']) for r in glass])
    aerial=kd.query([(r['x'],r['y']) for r in grid])[0]
    omitted=[(r['x'],r['y']) for r in glass if r['node'] is None]
    omitted_dist=cKDTree(omitted).query([(r['x'],r['y']) for r in grid])[0] if omitted else [float('inf')]*len(grid)
    bound_failures=0
    for r,d,omitted_d in zip(grid,aerial,omitted_dist):
        r['aerial_m']=float(d)
        route=dist.get(r['node'])
        r['network_m']=None if route is None else float(route+r['snap_m'])
        r['status']='ok' if route is not None else ('snap_over_50m' if r['node'] is None else 'no_route_to_retained_glass')
        r['boundary_uncertain']=r['network_m'] is not None and r['network_m']>=Point(r['x'],r['y']).distance(margin.boundary)
        r['omitted_site_uncertain']=bool(r['network_m'] is not None and omitted_d<r['network_m'])
        if route is not None and r['network_m']+0.01<d: bound_failures+=1
    assert not bound_failures, 'Network distance cannot be shorter than Euclidean lower bound'
    csvwrite(DATA/'glass_grid_100m.csv',[{k:v for k,v in r.items() if k!='node'} for r in grid])
    csvwrite(DATA/'glass_sites_snap_audit.csv',[{k:v for k,v in r.items() if k!='node'} for r in glass])
    if issues: csvwrite(DATA/'quality_issues.csv',issues)
    # GeoJSON cells retain missing distances as null, not zero.
    cells=[]
    for r in grid:
        cell=box(r['x']-STEP/2,r['y']-STEP/2,r['x']+STEP/2,r['y']+STEP/2).intersection(area)
        caveats=[]
        if r['boundary_uncertain']: caveats.append('Point hors marge potentiellement plus proche')
        if r['omitted_site_uncertain']: caveats.append('Borne exclue du réseau potentiellement plus proche')
        props=dict(grid_id=r['grid_id'],distance_m=None if r['network_m'] is None else round(r['network_m']),aerial_m=round(r['aerial_m']),status=r['status'],reserve=' ; '.join(caveats) or 'Raccordements à vérifier sur le terrain',classe=LABELS[cat(r['network_m'])],color=COLORS[cat(r['network_m'])])
        cells.append(dict(type='Feature',geometry=mapping(transform(inverse,cell)),properties=props))
    grid_geo=dict(type='FeatureCollection',features=cells)
    dump(DATA/'glass_grid_100m.geojson',grid_geo)
    counts=Counter(r['stream'] for r in records if r['inside_aix'])
    valid=[r['network_m'] for r in grid if r['network_m'] is not None]
    stats=dict(grid_spacing_m=STEP,max_snap_m=MAX_SNAP,area_km2=area.area/1e6,source_records=len(raw),pav_records_inside=dict(counts),glass_sites_inside=sum(r['inside_aix'] for r in glass),glass_sites_buffer_total=len(glass),glass_sites_routable=sum(r['node'] is not None for r in glass),glass_sites_inside_routable=sum(r['inside_aix'] and r['node'] is not None for r in glass),grid_cells=len(grid),grid_status=dict(Counter(r['status'] for r in grid)),network_distance_cell_median_m=float(np.median(valid)),network_distance_cell_p90_m=float(np.percentile(valid,90)),network_nodes=G.number_of_nodes(),network_directed_edges=G.number_of_edges(),ways_used=ways_used,ways_excluded=dict(excluded),ways_with_unmodelled_conditional_tags=conditional,issues=len(issues),network_lower_bound_failures=bound_failures,population_weighted=False)
    dump(OUT/'baseline_summary.json',stats)
    stats['boundary_uncertain_cells']=int(sum(r['boundary_uncertain'] for r in grid))
    stats['omitted_site_uncertain_cells']=int(sum(r['omitted_site_uncertain'] for r in grid))
    dump(OUT/'baseline_summary.json',stats)
    print(json.dumps(stats,indent=2,ensure_ascii=False),flush=True)
    make_map(boundary,grid_geo,records,stats)
    make_qa(area,grid,glass,lines)

def make_map(boundary,grid_geo,records,stats):
    m=folium.Map(location=[43.5298,5.4474],zoom_start=13,tiles=None,prefer_canvas=True,control_scale=True)
    # Local vector context: no tile-server request, including when opened as a file.
    osm=json.loads((RAW/'osm_network.json').read_text(encoding='utf-8'))
    nodes={n['id']:[round(n['lon'],6),round(n['lat'],6)] for n in osm['elements'] if n['type']=='node'}
    roads=[]
    for way in osm['elements']:
        if way['type']!='way': continue
        tags=way.get('tags',{})
        if tags.get('area')=='yes' or tags.get('highway') in ['construction','proposed']: continue
        coords=[nodes[n] for n in way['nodes'] if n in nodes]
        if len(coords)<2: continue
        line=LineString(coords).simplify(.000015)
        roads.append(dict(type='Feature',geometry=mapping(line),properties=dict(nom=tags.get('name') or tags.get('ref') or 'Voie sans nom renseigné',major=tags.get('highway') in ['motorway','trunk','primary','secondary','tertiary'])))
    folium.map.CustomPane('roads',z_index=410).add_to(m)
    folium.GeoJson(dict(type='FeatureCollection',features=roads),name='Rues et chemins • fond local',pane='roads',style_function=lambda f:dict(color='#65717a' if f['properties']['major'] else '#879297',weight=1.6 if f['properties']['major'] else .7,opacity=.8),tooltip=folium.GeoJsonTooltip(fields=['nom'],labels=False,sticky=False)).add_to(m)
    attribution=MacroElement()
    attribution._template=Template('''{% macro script(this, kwargs) %}{{this._parent.get_name()}}.attributionControl.addAttribution('© <a href="https://www.openstreetmap.org/copyright">contributeurs OpenStreetMap</a> · fond vectoriel local');{% endmacro %}''')
    attribution.add_to(m)
    folium.GeoJson(grid_geo,name='Distance à pied estimée • verre',style_function=lambda f:dict(fillColor=f['properties']['color'],color='none',weight=0,fillOpacity=.62),tooltip=folium.GeoJsonTooltip(fields=['classe','distance_m','aerial_m','reserve'],aliases=['Distance réseau','Estimation (m)','À vol d’oiseau (m)','Réserve'],sticky=False)).add_to(m)
    folium.GeoJson(boundary,name='Limite communale',style_function=lambda f:dict(color='#343434',weight=2,fillOpacity=0),tooltip='Aix-en-Provence').add_to(m)
    names={'Verre':'Verre','Biflux':'Emballages et papiers','Biodechets':'Biodéchets','OM':'Ordures ménagères (inventaire partiel)','Textile':'Textiles'}
    colors={'Verre':'#173d24','Biflux':'#ae7900','Biodechets':'#8c4d2d','OM':'#454545','Textile':'#783d86'}
    for stream,label in names.items():
        layer=folium.FeatureGroup(name=label,show=stream=='Verre')
        for r in records:
            if r['stream']!=stream: continue
            tip=html.escape(f"{label} | {r['address']} | fiche : {r['source_date']}")
            folium.CircleMarker([r['lat'],r['lon']],radius=4,color='white',weight=1,fill=True,fill_color=colors[stream],fill_opacity=1,tooltip=tip).add_to(layer)
        layer.add_to(m)
    folium.LayerControl(collapsed=True,position='topright').add_to(m)
    m.get_root().header.add_child(folium.Element('<title>Aix — accès au verre · prototype</title><style>.leaflet-container{background:#f5f3ee!important}.leaflet-control-layers-toggle{background-image:none!important;width:80px!important;height:36px!important;text-align:center;line-height:36px}.leaflet-control-layers-toggle:after{content:"Couches";color:#222;font:13px Arial}@media(max-width:600px){.aix-legend{font-size:10px!important;max-width:220px!important;max-height:35vh;overflow:auto;}}</style>'))
    legend=''.join(f'<div><span style="display:inline-block;width:14px;height:12px;background:{c};margin-right:8px"></span>{l}</div>' for l,c in zip(LABELS,COLORS))
    panel=f'''<div class="aix-legend" style="position:fixed;left:12px;bottom:25px;z-index:9999;background:white;padding:15px 18px;max-width:310px;font:13px/1.5 Arial;box-shadow:0 2px 12px #5554;border-radius:5px"><b style="font-size:17px">Aix · accès au verre</b><br>Distance aller, réseau OSM · grille 100 m<br><b>Prototype — non validé sur le terrain</b><br>Fond local · sans serveur de tuiles<div style="margin:9px 0">{legend}</div>{stats['glass_sites_inside']} emplacements distincts de verre dans Aix.<br>Gris : raccordement ou trajet non calculé.<br>Survolez une case pour ses réserves.<br>Couverture des bornes à confirmer.<br>Sans pondération par la population.<br><small>Sources : guide du tri AMP, API Découpage administratif, © contributeurs OpenStreetMap.<br>Extraction : 01/10/2026.</small></div>'''
    m.get_root().html.add_child(folium.Element(panel))
    m.save(str(OUT/'carte_acces_verre.html'))

def make_qa(area,grid,glass,lines):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Patch
    fig,axes=plt.subplots(1,2,figsize=(16,9))
    for ax,title,limits in [(axes[0],'Commune entière',area.bounds),(axes[1],'Centre d’Aix',(*forward(5.420,43.510),*forward(5.472,43.546)))]:
        ax.add_collection(LineCollection([list(l.coords) for l in lines],colors='#d1d6da',linewidths=.3,zorder=1))
        ax.scatter([r['x'] for r in grid],[r['y'] for r in grid],c=[COLORS[cat(r['network_m'])] for r in grid],s=6 if ax==axes[0] else 80,marker='s',linewidths=0,zorder=2)
        polys=[area] if area.geom_type=='Polygon' else area.geoms
        for p in polys: ax.plot(*p.exterior.xy,color='#333',lw=.8,zorder=3)
        ax.scatter([r['x'] for r in glass],[r['y'] for r in glass],s=10 if ax==axes[0] else 26,c='#173d24',edgecolors='white',linewidths=.4,zorder=4)
        ax.set_xlim(limits[0],limits[2]); ax.set_ylim(limits[1],limits[3]); ax.set_aspect('equal'); ax.set_axis_off(); ax.set_title(title,fontsize=15)
    fig.suptitle('Aix-en-Provence — distance estimée à pied vers le verre',fontsize=21,y=.98)
    fig.legend(handles=[Patch(color=c,label=l) for l,c in zip(LABELS,COLORS)],loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,.03))
    fig.text(.5,.015,'Prototype · grille 100 m · points non pondérés par la population · raccordements ≤ 50 m non vérifiés · sources AMP / OSM / API Géo',ha='center',fontsize=10)
    fig.subplots_adjust(top=.92,bottom=.15,wspace=.05)
    fig.savefig(OUT/'qa/carte_verre_controle.png',dpi=130); plt.close(fig)

if __name__=='__main__':
    import sys
    if '--render-only' in sys.argv:
        load=lambda p:json.loads(p.read_text(encoding='utf-8'))
        records=list(csv.DictReader((DATA/'pav_aix_buffer_2km.csv').open(encoding='utf-8-sig')))
        for r in records:
            r['lon']=float(r['lon']); r['lat']=float(r['lat'])
        make_map(load(RAW/'aix_boundary.geojson'),load(DATA/'glass_grid_100m.geojson'),records,load(OUT/'baseline_summary.json'))
    else: main()
