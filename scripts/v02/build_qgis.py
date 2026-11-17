"""Native QGIS builder: polish baseline, package v0.2 and export legended PNGs.
Run with python-qgis.bat. Analytical computations run separately in the project venv.
"""
from pathlib import Path
import json, os, shutil, zipfile, sys
os.environ.setdefault('QT_QPA_PLATFORM','windows' if os.name=='nt' else 'offscreen')
from qgis.core import (QgsApplication,QgsProject,Qgis,QgsRectangle,QgsReferencedRectangle,
    QgsVectorLayer,QgsFillSymbol,QgsMarkerSymbol,QgsLineSymbol,QgsCategorizedSymbolRenderer,
    QgsRendererCategory,QgsSingleSymbolRenderer,QgsPrintLayout,QgsLayoutItemMap,
    QgsLayoutItemLabel,QgsLayoutItemLegend,QgsLayoutSize,QgsLayoutPoint,QgsLayoutExporter,
    QgsLayoutItemShape,QgsTextFormat)
from qgis.PyQt.QtGui import QColor,QFont

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'qgis';OUT=BASE/'v02'
COLORS=['#ffffcc','#c7e9b4','#7fcdbb','#41b6c4','#1d91c0','#225ea8','#0c2c84','#b8b8b8']
LABELS=['< 100 m','100–250 m','250–500 m','500–750 m','750–1 000 m','1 000–2 000 m','≥ 2 000 m','Unavailable']

def save(project,path):
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    assert project.write(str(path))
    with zipfile.ZipFile(path) as z:
        name=next(n for n in z.namelist() if n.endswith('.qgs'))
        path.with_suffix('.qgs').write_bytes(z.read(name))

def layout_map(project,name,path,layers,bounds,title,notes,legend_layers):
    for previous in list(project.layoutManager().layouts()):
        if previous.name()==name:project.layoutManager().removeLayout(previous)
    layout=QgsPrintLayout(project);layout.initializeDefaults();layout.setName(name)
    layout.renderContext().setTextRenderFormat(Qgis.TextRenderFormat.AlwaysText)
    layout.pageCollection().pages()[0].setPageSize(QgsLayoutSize(297,210))
    def label(text,x,y,w,h,size=10,bold=False):
        item=QgsLayoutItemLabel(layout);item.setText(text)
        text_format=QgsTextFormat();text_format.setFont(QFont('Arial',size, QFont.Weight.Bold if bold else QFont.Weight.Normal));text_format.setSize(size);text_format.setColor(QColor('#222222'))
        item.setTextFormat(text_format)
        layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h));return item
    label(title,8,5,280,12,16,True)
    map_item=QgsLayoutItemMap(layout);layout.addLayoutItem(map_item)
    map_item.attemptMove(QgsLayoutPoint(8,22));map_item.attemptResize(QgsLayoutSize(190,177))
    map_item.setCrs(project.crs());map_item.setLayers(layers);map_item.setKeepLayerSet(True)
    extent=QgsRectangle(*bounds);extent.scale(1.08);map_item.zoomToExtent(extent)
    map_item.setBackgroundColor(QColor('#f7f6f1'));map_item.setFrameEnabled(True)
    label('Estimated one-way walking distance',204,24,83,14,11,True)
    # Explicit classes avoid a huge automatic legend of all 21 context layers.
    for i,(color,text) in enumerate(zip(COLORS,LABELS)):
        swatch=QgsLayoutItemShape(layout);swatch.setShapeType(QgsLayoutItemShape.Shape.Rectangle)
        swatch.setSymbol(QgsFillSymbol.createSimple({'color':color,'outline_style':'no'}))
        layout.addLayoutItem(swatch);swatch.attemptMove(QgsLayoutPoint(205,44+i*7));swatch.attemptResize(QgsLayoutSize(5,4))
        label(text,213,41+i*7,72,7,10)
    label(notes,204,106,85,91,9)
    sources='AMP / © OpenStreetMap contributors' if name.startswith('Baseline') else 'AMP / INSEE / BAN / © OpenStreetMap contributors'
    label('Local vector background · '+sources+' · AMP licence unresolved',8,199,280,7,8)
    project.layoutManager().addLayout(layout)
    settings=QgsLayoutExporter.ImageExportSettings();settings.dpi=200
    assert QgsLayoutExporter(layout).exportToImage(str(path),settings)==QgsLayoutExporter.ExportResult.Success
    return layout

def main():
    app=QgsApplication([],True);app.initQgis()
    backup=BASE/'qa/baseline_before_presentation.qgz'
    if not backup.exists():shutil.copy2(BASE/'aix_recycling_access.qgz',backup)
    project=QgsProject();assert project.read(str(BASE/'aix_recycling_access.qgz'))
    bounds=json.loads((BASE/'layer_inventory.json').read_text(encoding='utf-8'))['commune']['bounds']
    extent=QgsRectangle(*bounds);extent.scale(1.15)
    project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent,project.crs()))
    # Long overlaid annotations obscure the canvas. All caveats remain in title, metadata,
    # layer names, README and the inspectable print layout instead.
    for group in ['TitleLabel','CopyrightLabel']:project.writeEntryBool(group,'/Enabled',False)
    visible=[l for l in project.layerTreeRoot().layerOrder() if project.layerTreeRoot().findLayer(l.id()).isVisible()]
    baseline_layout=layout_map(project,'Baseline v0.1 — export',BASE/'apercu_baseline_legende.png',visible,bounds,
        'Aix · glass access · baseline v0.1',
        'EXPERIMENTAL\n100 m territory grid\nNo population weighting\n\nGrey: calculation unavailable,\nnot a long distance.\n\nGreen points: glass collection.\nMagenta star: excluded site.\n\nNetwork connectors have not\nbeen checked in the field.\n\nData snapshot: 01 October 2026.\nNo smoothing or map tiles.',[])
    save(project,BASE/'aix_recycling_access.qgz')
    if '--baseline-only' in sys.argv:
        project.clear();del project,visible,baseline_layout
        app.exitQgis();return
    # Self-contained context snapshot for portable v0.2 folder.
    context=OUT/'aix_recycling_context.gpkg'
    if not context.exists():shutil.copy2(BASE/'aix_recycling_access.gpkg',context)
    for layer in project.mapLayers().values():
        suffix=layer.source().split('|',1)[1]
        renderer=layer.renderer().clone();layer.setDataSource(str(context)+'|'+suffix,layer.name(),'ogr');layer.setRenderer(renderer)
        assert layer.isValid()
        project.layerTreeRoot().findLayer(layer.id()).setItemVisibilityChecked(False)
    for layout in list(project.layoutManager().layouts()):project.layoutManager().removeLayout(layout)
    tree=project.layerTreeRoot();group=tree.insertGroup(0,'v0.2 · fiscal population / PAV-only access')
    added=[]
    def add(table,name,query='',visible=False,kind='fill',color='#444444',categorical=False):
        source=str(OUT/'aix_recycling_population_v02.gpkg')+'|layername='+table+('|subset='+query if query else '')
        layer=QgsVectorLayer(source,name,'ogr');assert layer.isValid(),name
        if categorical:
            cats=[QgsRendererCategory(i,QgsFillSymbol.createSimple({'color':c,'outline_style':'no'}),LABELS[i]) for i,c in enumerate(COLORS)]
            layer.setRenderer(QgsCategorizedSymbolRenderer('class_code',cats))
        else:
            symbol=(QgsFillSymbol.createSimple({'color':'transparent','outline_color':color,'outline_width':'.45'}) if kind=='outline' else
                QgsFillSymbol.createSimple({'color':color,'outline_style':'no'}) if kind=='fill' else
                QgsLineSymbol.createSimple({'line_color':color,'line_width':'.65'}) if kind=='line' else
                QgsMarkerSymbol.createSimple({'name':'circle','color':color,'size':'1.5','outline_style':'no'}))
            layer.setRenderer(QgsSingleSymbolRenderer(symbol))
        layer.setReadOnly(True)
        fields=layer.fields().names()
        layer.setMapTipTemplate('<b>'+name+'</b><br>'+''.join(k+': [% coalesce(to_string("'+k+'"),\'Unavailable\') %]<br>' for k in ['origin_id','stream','ind','i_est_200','network_m','snap_m','status','boundary_cell','type_position','residential_status'] if k in fields))
        for field,alias in {'network_m':'Estimated one-way distance (m)','ind':'Fiscal individuals in original 200m cell (2021)','i_est_200':'INSEE imputation flag','boundary_cell':'Crosses Aix boundary; allocation unknown','status':'Calculation status'}.items():
            if field in fields:layer.setFieldAlias(layer.fields().indexFromName(field),alias)
        project.addMapLayer(layer,False);node=group.addLayer(layer);node.setItemVisibilityChecked(visible);node.setExpanded(categorical)
        added.append(layer);return layer
    glass=add('accessibilite_population','Glass · 200m fiscal-cell centroid distance',"\"stream\" = 'Verre'",True,categorical=True)
    packaging=add('accessibilite_population','Packaging · drop-off ONLY; home service not mapped',"\"stream\" = 'Biflux'",categorical=True)
    food=add('accessibilite_population','Food waste · drop-off ONLY',"\"stream\" = 'Biodechets'",categorical=True)
    border=add('population_200m','Boundary cells · population allocation unresolved','"boundary_cell" = 1',True,kind='outline',color='#d47620')
    imputed=add('population_200m','INSEE source-flagged cells · inspect documentation','"i_est_200" = 1',kind='outline',color='#9c488a')
    origins=add('origines_population','Population-cell origins · NOT dwelling entrances',kind='point',color='#633b89')
    ban=add('adresses_ban','BAN addresses · occupancy unknown; no population weights',kind='point',color='#777777')
    # Explicit SQL avoids a GDAL/QGIS fast-count bug for compound attribute filters.
    ban_routes=add('distances_origines','Address glass distances · unweighted',"SELECT * FROM distances_origines WHERE \"stream\" = 'Verre' AND \"origin_id\" LIKE 'BAN:%'",kind='point',color='#c95c28')
    audit=add('trajets_audit','Reconstructed audit routes · not field-verified',kind='line',color='#d5502f')
    snap25=add('verre_seuil25_diagnostic','Glass · 25m connector diagnostic; not primary result',kind='point',color='#5b3180')
    pack_grid=add('grille_flux_pav_100m','Packaging · 100m grid · PAV-only',"\"stream\" = 'Biflux'",categorical=True)
    food_grid=add('grille_flux_pav_100m','Food waste · 100m grid · PAV-only',"\"stream\" = 'Biodechets'",categorical=True)
    rejected=add('sites_routage_flux','Excluded routing destinations by stream','"routing_included" = 0',kind='point',color='#d53e80')
    context_layers=project.mapLayersByName('Limite d’Aix-en-Provence')+project.mapLayersByName('Rues et chemins — repères locaux')+project.mapLayersByName('Verre')
    for layer in context_layers:tree.findLayer(layer.id()).setItemVisibilityChecked(True)
    boundary,roads,pav=context_layers
    order=[audit,ban_routes,ban,origins,rejected,pav,boundary,border,imputed,roads,glass,packaging,food,snap25,pack_grid,food_grid]
    order +=[l for l in tree.layerOrder() if l not in order]
    tree.setHasCustomLayerOrder(True);tree.setCustomLayerOrder(order)
    for child in tree.children():
        if child is not group:child.setExpanded(False)
    project.setTitle('Aix · v0.2 · fiscal population 2021 · experimental PAV accessibility')
    metadata=project.metadata();metadata.setAbstract('Separate methodological version: population-cell centroids, not entrances; fiscal households 2021, imputation and student bias; PAV/network snapshot 2026. Boundary allocation unresolved. Packaging and food-waste layers measure PAV-only access. No causal, tonnage-loss or cost estimate. Connectors 50m unchanged; 25m layer diagnostic only. No map-tile dependency.');project.setMetadata(metadata)
    for title,layer,path,points in [('Glass',glass,'apercu_population_verre.png',pav),('Packaging · drop-off only',packaging,'apercu_population_emballages.png',project.mapLayersByName('Emballages et papiers')[0]),('Food waste · drop-off only',food,'apercu_population_biodechets.png',project.mapLayersByName('Biodéchets')[0])]:
        layout_map(project,title+' · v0.2',OUT/path,[points,boundary,border,roads,layer],bounds,
            'Aix · '+title+' · fiscal population origins',
            'EXPERIMENTAL\n200 m INSEE cell centroids\nPopulation: fiscal households,\n2021; not the census.\n\nCounts weight statistics, not\nthe distance colours.\nOrange: boundary allocation\nunresolved. Grey: unavailable.\n\nStudent / source-data biases.\nConnectors not field-verified.\n\nPackaging/food: PAV-only;\nother collection not mapped.\nNetwork and PAV: October 2026.',[])
    for layer in project.mapLayers().values():assert layer.isValid() and layer.crs().authid()=='EPSG:2154'
    save(project,OUT/'aix_recycling_population_v02.qgz')
    report={'qgis_version':Qgis.QGIS_VERSION,'layer_count':len(project.mapLayers()),'all_valid':True,
        'crs':project.crs().authid(),'layers':[{'name':l.name(),'count':l.featureCount(),'valid':l.isValid(),'source':l.source()} for l in project.mapLayers().values()],
        'native_layouts_exported':[l.name() for l in project.layoutManager().layouts()],
        'desktop_baseline_open':'USER SCREENSHOT confirms baseline open on 2026-10-11; v0.2 interactive use not yet tested'}
    (OUT/'qa/native_project.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Native projects and four legended exports saved.',flush=True)
    project.clear();del project,tree,group,layer,added,order,context_layers,visible,baseline_layout,glass,packaging,food,border,imputed,origins,ban,ban_routes,audit,snap25,pack_grid,food_grid,rejected,boundary,roads,pav
    app.exitQgis()

if __name__=='__main__':main()
