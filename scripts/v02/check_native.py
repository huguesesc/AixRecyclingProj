"""Reopen delivery using native QGIS, then reopen an actually relocated copy."""
from pathlib import Path
import os,json,shutil,tempfile,sqlite3
from datetime import datetime,timezone
os.environ.setdefault('QT_QPA_PLATFORM','windows' if os.name=='nt' else 'offscreen')
from qgis.core import QgsApplication,QgsProject,Qgis,QgsCategorizedSymbolRenderer
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'qgis/v02'
def inspect(path,expected):
    p=QgsProject();assert p.read(str(path)),path
    assert p.crs().authid()=='EPSG:2154'
    assert len(p.mapLayers())==expected
    assert len(p.bookmarkManager().bookmarks())==2
    details=[]
    for layer in p.mapLayers().values():
        assert layer.isValid() and layer.crs().authid()=='EPSG:2154',layer.name()
        pieces=layer.source().split('|');db=Path(pieces[0]).resolve()
        assert db.parent==path.parent.resolve(),layer.source()
        options=dict(x.split('=',1) for x in pieces[1:] if '=' in x)
        with sqlite3.connect(db) as c:
            sql='select count(*) from '+options.get('layername','distances_origines')
            if options.get('subset'):
                query=options['subset']
                sql=('select count(*) from ('+query+')') if query.lstrip().upper().startswith('SELECT') else sql+' where '+query
            actual=c.execute(sql).fetchone()[0]
        c.close()
        assert layer.featureCount()==actual,(layer.name(),layer.featureCount(),actual)
        renderer=layer.renderer()
        if isinstance(renderer,QgsCategorizedSymbolRenderer) and options.get('layername')=='accessibilite_population':
            cats=renderer.categories();assert len(cats)==8
            assert cats[-1].value()==7 and cats[-1].symbol().color().name()=='#b8b8b8'
        details.append({'name':layer.name(),'count':actual,'valid':True})
    layouts=[l.name() for l in p.layoutManager().layouts()]
    assert len(layouts)==(3 if expected==34 else 1)
    p.clear();del p,layer,renderer
    return {'layers':details,'layouts':layouts,'bookmarks':2,'all_valid':True,'crs':'EPSG:2154'}
def main():
    app=QgsApplication([],True);app.initQgis()
    baseline=inspect(ROOT/'qgis/aix_recycling_access.qgz',21)
    native=inspect(OUT/'aix_recycling_population_v02.qgz',34)
    with tempfile.TemporaryDirectory(prefix='relocation_',dir=OUT/'qa') as temp:
        folder=Path(temp)
        for name in ['aix_recycling_population_v02.qgz','aix_recycling_population_v02.gpkg','aix_recycling_context.gpkg']:
            shutil.copy2(OUT/name,folder/name)
        relocated=inspect(folder/'aix_recycling_population_v02.qgz',34)
        # Release GDAL's pooled GeoPackage connections before Windows deletes the copy.
        app.exitQgis()
    report={'status':'PASS','executed_utc':datetime.now(timezone.utc).isoformat(),'qgis_version':Qgis.QGIS_VERSION,
        'baseline':baseline,'v02':native,'relocated_copy':relocated,
        'desktop_baseline':'User screenshot confirms desktop rendering on 2026-10-11',
        'desktop_v02_interaction':'Not manually exercised; native provider reopening and layout export executed'}
    (OUT/'qa/native_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS: baseline 21 layers; v0.2 and relocated copy 34 layers; counts, CRS, classes, layouts and bookmarks.')
if __name__=='__main__':main()
