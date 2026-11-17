"""Write a portable QGIS 3 XML project without claiming native QGIS validation."""
from pathlib import Path
import json,uuid,zipfile,xml.etree.ElementTree as E
from fiona.crs import CRS
HERE=Path(__file__).resolve().parent
COLORS=['#ffffcc','#c7e9b4','#7fcdbb','#41b6c4','#1d91c0','#225ea8','#0c2c84']
LABELS=['< 100 m','100–250 m','250–500 m','500–750 m','750–1 000 m','1 000–2 000 m','≥ 2 000 m']
NOTE='EXPÉRIMENTAL — distance aller estimée — grille 100 m — sans pondération démographique — raccordements au réseau non validés sur le terrain.'
def sub(parent,tag,text=None,**attrs):
    el=E.SubElement(parent,tag,{k:str(v) for k,v in attrs.items()})
    if text is not None:el.text=str(text)
    return el
def crs(parent):
    el=sub(parent,'spatialrefsys',nativeFormat='Wkt')
    for k,v in {'wkt':CRS.from_epsg(2154).to_wkt(),'proj4':'+proj=lcc +lat_0=46.5 +lon_0=3 +lat_1=49 +lat_2=44 +x_0=700000 +y_0=6600000 +ellps=GRS80 +units=m +no_defs','srsid':0,'srid':2154,'authid':'EPSG:2154','description':'RGF93 v1 / Lambert-93','projectionacronym':'lcc','ellipsoidacronym':'EPSG:7019','geographicflag':'false'}.items():sub(el,k,v)
def extent(parent,b):
    el=sub(parent,'extent')
    for k,v in zip(['xmin','ymin','xmax','ymax'],b):sub(el,k,v)
def rgb(c,alpha=255):return ','.join(str(int(c[i:i+2],16)) for i in [1,3,5])+','+str(alpha)
def symbol(parent,name,kind,color,outline=False,shape='circle',size=2):
    sym=sub(parent,'symbol',name=name,type={'Point':'marker','Line':'line','Polygon':'fill'}[kind],alpha='1',clip_to_extent='1',force_rhr='0')
    layer=sub(sym,'layer',enabled='1',locked='0',**{'class':{'Point':'SimpleMarker','Line':'SimpleLine','Polygon':'SimpleFill'}[kind],'pass':'0'})
    if kind=='Point':props={'name':shape,'color':rgb(color),'outline_color':'255,255,255,255','outline_style':'solid','outline_width':'.2','outline_width_unit':'MM','size':size,'size_unit':'MM','angle':'0','offset':'0,0','horizontal_anchor_point':'1','vertical_anchor_point':'1'}
    elif kind=='Line':props={'line_color':rgb(color),'line_width':size,'line_width_unit':'MM','line_style':'dash' if outline else 'solid','capstyle':'round','joinstyle':'round','use_custom_dash':'0'}
    else:props={'color':rgb(color,0 if outline else 255),'style':'no' if outline else 'solid','outline_color':rgb(color),'outline_style':'solid' if outline else 'no','outline_width':size if outline else 0,'outline_width_unit':'MM','joinstyle':'bevel'}
    opt=sub(layer,'Option',type='Map')
    for k,v in props.items():sub(opt,'Option',type='QString',name=k,value=v)
    return sym

def build_project(inventory,bounds):
    root=E.Element('qgis',version='3.40.0',projectname='Aix — accessibilité au verre — reproduction v0.1')
    sub(root,'homePath',path='');sub(root,'title','Aix — distance aller au verre — EXPÉRIMENTAL · grille 100 m · sans population')
    sub(root,'autotransaction',active='0');sub(root,'evaluateDefaultValues',active='0');sub(root,'trust',active='0')
    crs(sub(root,'projectCrs'))
    metadata=sub(root,'projectMetadata');sub(metadata,'title','Aix — accessibilité au verre');sub(metadata,'abstract',NOTE+' Reproduction des résultats archivés ; aucune amélioration de précision scientifique. Licence AMP à clarifier. Fond local uniquement. Brouillon XML : finaliser avec finalize_native.py avant livraison.');sub(metadata,'language','fr')
    tree=sub(root,'layer-tree-group',name='',checked='Qt::Checked',expanded='1')
    groups={n:sub(tree,'layer-tree-group',name=n,checked='Qt::Checked',expanded='0' if n=='contrôle qualité' else '1') for n in ['territoire','réseau et repères','collecte par flux','accessibilité au verre','contrôle qualité']}
    layers=sub(root,'projectlayers');entries=[]
    aliases={'network_m':'Distance aller estimée (m, non arrondie)','distance_m':'Distance affichée (m, arrondie)','snap_m':'Raccordement au réseau (m)','class_code':'Classe identique au prototype','source_date':'Date de fiche source, non vérifiée terrain','boundary_uncertain':'Réserve liée à la marge de 2 km','omitted_site_uncertain':'Réserve liée à une borne exclue','status':'Statut du calcul','inside_aix':'Dans la commune (1=oui)','routing_included':'Retenue pour routage (1=oui)','way_predicate':'Voie admise par le filtre ; ne suffit pas à certifier tous ses segments','allow_ab':'Sens nœud A vers B autorisé','allow_ba':'Sens nœud B vers A autorisé'}
    def add(key,table,name,group,kind,color,query='',show=False,outline=False,size=1.8,shape='circle',priority=10,categories=None):
        ident=key+'_'+str(uuid.uuid5(uuid.NAMESPACE_URL,'aix-qgis-v01/'+key)).replace('-','_')
        source='./aix_recycling_access.gpkg|layername='+table+('|subset='+query if query else '')
        node=sub(groups[group],'layer-tree-layer',id=ident,name=name,source=source,providerKey='ogr',checked='Qt::Checked' if show else 'Qt::Unchecked',expanded='1' if categories else '0')
        sub(node,'customproperties')
        ml=sub(layers,'maplayer',type='vector',geometry=kind,readOnly='1',labelsEnabled='0',hasScaleBasedVisibilityFlag='0',styleCategories='AllStyleCategories',simplifyDrawingHints='0')
        extent(ml,inventory[table]['bounds']);sub(ml,'id',ident);sub(ml,'datasource',source);sub(ml,'layername',name);crs(sub(ml,'srs'));sub(ml,'provider','ogr',encoding='UTF-8');sub(ml,'subsetstring',query)
        sub(ml,'layerAbstract',NOTE);sub(ml,'layerTitle',name)
        for tag in ['vectorjoins','layerDependencies','dataDependencies','expressionfields']:sub(ml,tag)
        sub(ml,'legend',type='default-vector')
        flags=sub(ml,'flags')
        for tag in ['Identifiable','Searchable','Removable']:sub(flags,tag,'1')
        renderer=sub(ml,'renderer-v2',type='categorizedSymbol' if categories else 'singleSymbol',symbollevels='0',forceraster='0',enableorderby='0',**({'attr':'class_code'} if categories else {}))
        symbols=sub(renderer,'symbols')
        if categories:
            cats=sub(renderer,'categories')
            for i,(label,c) in enumerate(categories):
                sub(cats,'category',value=i,type='long',symbol=i,label=label,render='true')
                symbol(symbols,str(i),kind,c)
        else:symbol(symbols,'0',kind,color,outline,shape,size)
        sub(ml,'blendMode',0);sub(ml,'featureBlendMode',0);sub(ml,'layerOpacity',1)
        configs=sub(ml,'fieldConfiguration');als=sub(ml,'aliases')
        for i,field in enumerate(inventory[table]['schema']['properties']):
            cfg=sub(configs,'field',name=field);sub(sub(sub(cfg,'editWidget',type='TextEdit'),'config'),'Option',type='Map')
            sub(als,'alias',field=field,name=aliases.get(field,field),index=i)
        sub(ml,'editorlayout','generatedlayout');sub(ml,'editform',tolerant='1');sub(ml,'editforminitcodesource','0')
        fields=inventory[table]['schema']['properties']
        preview='grid_id' if 'grid_id' in fields else ('id' if 'id' in fields else ('name' if 'name' in fields else next(iter(fields))))
        sub(ml,'previewExpression','"'+preview+'"')
        tip='<b>'+name+'</b><br>'
        for f in ['id','grid_id','stream','address','source_date','network_m','status','reserve','snap_m','name','osm_way_ids']:
            if f in fields:tip+=aliases.get(f,f)+': [% coalesce(to_string("'+f+'"), \'Non calculé\') %]<br>'
        sub(ml,'mapTip',tip)
        entries.append({'id':ident,'key':key,'table':table,'name':name,'group':group,'query':query,'show':show,'priority':priority,'kind':kind})
    add('boundary','commune','Limite d’Aix-en-Provence','territoire','Polygon','#303c46',show=True,outline=True,size=.45,priority=5)
    add('margin','marge_2km','Marge de recherche des bornes — 2 km','territoire','Polygon','#bd7f36',outline=True,size=.35)
    add('roads','fond_voies','Rues et chemins — repères locaux','réseau et repères','Line','#75818a',show=True,size=.12,priority=6)
    add('network','reseau_calcul','Segments retenus pour le calcul v0.1','réseau et repères','Line','#26734b',size=.38,priority=4)
    add('excluded_ways','fond_voies','Voies rejetées par le filtre de calcul','réseau et repères','Line','#ad5c3e',query='"way_predicate" = 0',size=.3,priority=4)
    for i,(stream,name,col,marker) in enumerate([('Verre','Verre','#173d24','circle'),('Biflux','Emballages et papiers','#ae7900','square'),('Biodechets','Biodéchets','#8c4d2d','triangle'),('OM','OM — inventaire partiel','#454545','diamond'),('Textile','Textiles','#783d86','cross')]):
        add('pav_'+stream,'collecte',name,'collecte par flux','Point',col,query='"stream" = \''+stream+'\'',show=i==0,shape=marker,size=2.2,priority=3)
    add('distance','grille_verre','Distance aller estimée — 100 m — sans pondération démographique','accessibilité au verre','Polygon','#ffffff',query='"status" = \'ok\'',show=True,categories=list(zip(LABELS,COLORS)),priority=9)
    add('missing','grille_verre','Calcul indisponible — gris ≠ distance élevée','accessibilité au verre','Polygon','#b8b8b8',query='"network_m" IS NULL',show=True,priority=8)
    add('far','grille_verre','Hors raccordement maximal de 50 m','contrôle qualité','Polygon','#be7a20',query='"status" = \'snap_over_50m\'',outline=True,size=.25,priority=2)
    add('noroute','grille_verre','Sans trajet vers une borne retenue','contrôle qualité','Polygon','#8a3e86',query='"status" = \'no_route_to_retained_glass\'',outline=True,size=.35,priority=2)
    add('margin_flags','grille_verre','Réserve — marge géographique','contrôle qualité','Polygon','#d17024',query='"boundary_uncertain" = 1',outline=True,size=.4,priority=2)
    add('omitted_flags','grille_verre','Réserve — borne exclue','contrôle qualité','Polygon','#ac408d',query='"omitted_site_uncertain" = 1',outline=True,size=.4,priority=2)
    add('excluded_pav','sites_verre','pav129531 — exclue — raccordement 99,6 m','contrôle qualité','Point','#ac408d',query='"id" = \'pav129531\'',show=True,size=4,shape='star',priority=0)
    add('connector','raccordements_bornes','Raccordement exclu — non validé sur le terrain','contrôle qualité','Line','#ac408d',query='"routing_included" = 0',show=True,size=.55,outline=True,priority=1)
    add('samples','echantillon_qa','Échantillon de contrôle spatial (8 cas)','contrôle qualité','Point','#c54427',shape='cross',size=3.4,priority=0)
    add('sample_connectors','raccordements_qa','Raccordements des cas de contrôle','contrôle qualité','Line','#c54427',size=.45,priority=1)
    add('centres','centres_grille','Centres de calcul — identifiants et valeurs','contrôle qualité','Point','#404040',size=.65,priority=2)
    order=sub(tree,'custom-order',enabled='1')
    for e in sorted(entries,key=lambda e:e['priority']):sub(order,'item',e['id'])
    canvas=sub(root,'mapcanvas',name='theMapCanvas',annotationsVisible='1');sub(canvas,'units','meters');extent(canvas,bounds);sub(canvas,'rotation',0);crs(sub(canvas,'destinationsrs'));sub(canvas,'rendermaptile',0)
    props=sub(root,'properties');sub(sub(props,'Paths'),'Absolute','false',type='bool')
    gui=sub(props,'Gui')
    for k,v in {'CanvasColorRedPart':247,'CanvasColorGreenPart':246,'CanvasColorBluePart':241}.items():sub(gui,k,v,type='int')
    sub(sub(props,'Measurement'),'DistanceUnits','meters',type='QString')
    # QGIS 3.40 project decorations; field names checked against upstream source.
    title=sub(props,'TitleLabel')
    for k,v,t in [('Enabled','true','bool'),('Placement','1','int'),('MarginH','3','int'),('MarginV','2','int'),('BackgroundColor','255,255,255,235','QString'),('Label','Aix · distance aller estimée au verre · grille 100 m\nEXPÉRIMENTAL · sans pondération démographique\nRaccordements au réseau non validés sur le terrain','QString')]:sub(title,k,v,type=t)
    copyright_label=sub(props,'CopyrightLabel')
    for k,v,t in [('Enabled','true','bool'),('Placement','0','int'),('MarginH','3','int'),('MarginV','2','int'),('Label','Sources : AMP · API Communes · © contributeurs OpenStreetMap (ODbL)\nExtraction : 01/10/2026 · licence AMP à clarifier · gris = calcul indisponible','QString')]:sub(copyright_label,k,v,type=t)
    bms=sub(root,'Bookmarks')
    import sys
    sys.path.insert(0,str(HERE.parent/'scripts'))
    from projection import forward
    center=(*forward(5.420,43.510),*forward(5.472,43.546))
    for name,b in [('Commune entière',bounds),('Centre d’Aix',center)]:
        x0,y0,x1,y1=b
        bm=sub(bms,'Bookmark',id=str(uuid.uuid5(uuid.NAMESPACE_URL,name)),name=name,group='Aix — reproduction v0.1',extent=f'POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))',rotation='0');crs(bm)
    sub(root,'projectModels');sub(root,'relations');sub(root,'Layouts')
    E.indent(root,space='  ')
    data=E.tostring(root,encoding='utf-8',xml_declaration=True)
    (HERE/'aix_recycling_access.qgs').write_bytes(data)
    with zipfile.ZipFile(HERE/'aix_recycling_access.qgz','w',zipfile.ZIP_DEFLATED) as z:z.writestr('aix_recycling_access.qgs',data)
    (HERE/'qa/project_layers.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
    print('QGS/QGZ written: native QGIS opening still required',flush=True)

if __name__=='__main__':
    inv=json.loads((HERE/'layer_inventory.json').read_text(encoding='utf-8'))
    build_project(inv,inv['commune']['bounds'])
