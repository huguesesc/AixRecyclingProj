"""Check weak network components, without changing routes or access assumptions."""
from pathlib import Path
from collections import Counter
import json,sqlite3
import fiona
from shapely.geometry import shape,Point
HERE=Path(__file__).resolve().parent
GPKG=HERE/'aix_recycling_access.gpkg'

def main():
    con=sqlite3.connect(GPKG)
    parent={};size={};ends={}
    def find(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    for idx,a,b in con.execute('select segment_id,node_a,node_b from reseau_calcul'):
        ends[idx]=(a,b)
        for n in [a,b]:
            if n not in parent:parent[n]=n;size[n]=1
        ra,rb=find(a),find(b)
        if ra!=rb:
            if size[ra]<size[rb]:ra,rb=rb,ra
            parent[rb]=ra;size[ra]+=size[rb]
    sites=Counter(find(ends[i][0]) for (i,) in con.execute('select segment_id from raccordements_bornes where routing_included=1'))
    with fiona.open(GPKG,layer='raccordements_qa') as src:
        destinations={f['properties']['sample_id']:Point(f['geometry']['coordinates'][-1]) for f in src}
    report=[]
    with fiona.open(GPKG,layer='echantillon_qa') as src:
        samples=list(src)
    for f in samples:
        a=dict(f['properties']);p=shape(f['geometry']);q=destinations[a['sample_id']]
        with fiona.open(GPKG,layer='reseau_calcul') as src:
            candidates=list(src.filter(bbox=(q.x-.001,q.y-.001,q.x+.001,q.y+.001)))
            segment=min(candidates,key=lambda f:shape(f['geometry']).distance(q))
        idx=segment['properties']['segment_id'];component=find(ends[idx][0])
        with fiona.open(GPKG,layer='fond_voies') as src:
            near=sorted([(shape(w['geometry']).distance(p),dict(w['properties'])) for w in src.filter(bbox=(p.x-100,p.y-100,p.x+100,p.y+100))],key=lambda t:t[0])[:3]
        item={'sample_id':a['sample_id'],'grid_id':a['grid_id'],'status':a['status'],'network_m':a['network_m'],'snap_m':a['snap_m'],'segment_id':idx,'weak_component_nodes':size[component],'retained_glass_sites_in_weak_component':sites[component],'nearest_reference_ways':[{'distance_m':d,**w} for d,w in near]}
        if a['status']=='no_route_to_retained_glass':assert sites[component]==0,'Need directed analysis; weak component has glass'
        report.append(item)
    con.close()
    (HERE/'qa/spatial_diagnostics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps([{k:v for k,v in row.items() if k!='nearest_reference_ways'} for row in report],indent=2))

if __name__=='__main__':main()
