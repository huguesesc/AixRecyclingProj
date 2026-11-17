"""Apply archived layer specifications and save the project through PyQGIS.
Run with the installed QGIS Python launcher after write_project.py.
This corrects serialization only; no data or trajectory values are changed.
"""
from pathlib import Path
import json,os,shutil
HERE=Path(__file__).resolve().parent

def main():
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    from qgis.core import QgsApplication,QgsProject,QgsCoordinateReferenceSystem,QgsVectorLayer,Qgis,QgsReferencedRectangle,QgsRectangle
    app=QgsApplication.instance()
    owns_app=app is None
    if app is None:app=QgsApplication([],False);app.initQgis()
    backup=HERE/'qa/project_before_native_fix.qgz'
    if not backup.exists():shutil.copy2(HERE/'aix_recycling_access.qgz',backup)
    old=QgsProject()
    assert old.read(str(HERE/'aix_recycling_access.qgz'))
    specs=json.loads((HERE/'qa/project_layers.json').read_text(encoding='utf-8'))
    expected={row['name']:row['count'] for row in json.loads((HERE/'qa/validation.json').read_text(encoding='utf-8'))['project_layers']}
    styles={}
    for spec in specs:
        matches=old.mapLayersByName(spec['name'])
        assert len(matches)==1 and matches[0].isValid(),spec['name']
        donor=matches[0]
        styles[spec['key']]={'renderer':donor.renderer().clone(),'tip':donor.mapTipTemplate(),'aliases':{f.name():donor.attributeAlias(i) for i,f in enumerate(donor.fields())}}
    bookmarks=old.bookmarkManager().bookmarks()
    properties={group:{key:old.readEntry(group,'/'+key)[0] for key in ['Label','BackgroundColor']} for group in ['TitleLabel','CopyrightLabel']}
    old.clear()
    del donor,matches,old
    project=QgsProject()
    tree=project.layerTreeRoot()
    groups={name:tree.addGroup(name) for name in ['territoire','réseau et repères','collecte par flux','accessibilité au verre','contrôle qualité']}
    native_layers={}
    for spec in specs:
        source=str(HERE/'aix_recycling_access.gpkg')+'|layername='+spec['table']
        if spec['query']:source+='|subset='+spec['query']
        layer=QgsVectorLayer(source,spec['name'],'ogr')
        assert layer.isValid(),spec['name']
        layer.setRenderer(styles[spec['key']]['renderer'])
        layer.setMapTipTemplate(styles[spec['key']]['tip'])
        for name,alias in styles[spec['key']]['aliases'].items():layer.setFieldAlias(layer.fields().indexFromName(name),alias)
        layer.setReadOnly(True)
        n=layer.featureCount()
        print(spec['key'],n,flush=True)
        assert n==expected[spec['name']],(spec['name'],n)
        project.addMapLayer(layer,False)
        node=groups[spec['group']].addLayer(layer)
        node.setItemVisibilityChecked(spec['show'])
        node.setExpanded(spec['key']=='distance')
        native_layers[spec['key']]=layer
    print('configure tree',flush=True)
    groups['contrôle qualité'].setExpanded(False)
    tree.setHasCustomLayerOrder(True)
    tree.setCustomLayerOrder([native_layers[s['key']] for s in sorted(specs,key=lambda s:s['priority'])])
    print('bookmarks',flush=True)
    for b in bookmarks:project.bookmarkManager().addBookmark(b)
    for group,p in properties.items():
        project.writeEntry(group,'/Enabled',True)
        project.writeEntry(group,'/Placement',1 if group=='TitleLabel' else 0)
        project.writeEntry(group,'/MarginH',3);project.writeEntry(group,'/MarginV',2)
        for key,value in p.items():
            if value:project.writeEntry(group,'/'+key,value)
    print('crs and extent',flush=True)
    crs=QgsCoordinateReferenceSystem('EPSG:2154')
    project.setCrs(crs)
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    bounds=json.loads((HERE/'layer_inventory.json').read_text(encoding='utf-8'))['commune']['bounds']
    initial=QgsRectangle(*bounds);initial.scale(1.06)
    project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(initial,crs))
    project.setTitle('Aix — distance aller au verre — EXPÉRIMENTAL · grille 100 m · sans population')
    metadata=project.metadata()
    metadata.setAbstract('EXPÉRIMENTAL — distance aller estimée — grille 100 m — sans pondération démographique — raccordements non validés sur le terrain. Reproduction v0.1, données archivées le 01/10/2026. Licence AMP à clarifier. Projet enregistré par QGIS ; consulter qa/native_validation.json pour les contrôles exécutés.')
    project.setMetadata(metadata)
    print('save',flush=True)
    assert project.write(str(HERE/'aix_recycling_access.qgz'))
    import zipfile
    with zipfile.ZipFile(HERE/'aix_recycling_access.qgz') as z:
        name=next(n for n in z.namelist() if n.endswith('.qgs'))
        (HERE/'aix_recycling_access.qgs').write_bytes(z.read(name))
    print('Project saved through QGIS with verified filters, EPSG:2154 and relative sources.',flush=True)
    # Destroy project-owned objects before the application to avoid Qt teardown crashes.
    project.clear()
    del layer,node,tree,groups,native_layers,project
    styles.clear()
    if owns_app:app.exitQgis()

if __name__=='__main__':main()
