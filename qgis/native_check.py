"""Optional validation to execute INSIDE an installed QGIS Python environment.
Run with the installed QGIS Python launcher.
In the QGIS Python console: import runpy; runpy.run_path(PATH, run_name='__main__')
"""
from pathlib import Path
import json,os
HERE=Path(__file__).resolve().parent

def main():
    print('initialize QGIS',flush=True)
    from qgis.core import QgsApplication,QgsProject,QgsMapSettings,QgsMapRendererSequentialJob,QgsRectangle,Qgis
    from qgis.PyQt.QtCore import QSize
    from qgis.PyQt.QtGui import QColor
    app=QgsApplication.instance()
    owns_app=app is None
    if app is None:
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        app=QgsApplication([],False);app.initQgis()
    print('read project',flush=True)
    project=QgsProject()
    report={'qgis_version':Qgis.QGIS_VERSION,'read':project.read(str(HERE/'aix_recycling_access.qgz'))}
    print('project read',report['read'],flush=True)
    assert report['read'],'QGIS could not read the project'
    expected=json.loads((HERE/'qa/validation.json').read_text(encoding='utf-8'))['project_layers']
    expected={r['name']:r['count'] for r in expected}
    report['layers']=[{'name':layer.name(),'valid':layer.isValid(),'crs':layer.crs().authid(),'count':layer.featureCount(),'source':layer.source(),'renderer':layer.renderer().type() if layer.renderer() else None} for layer in project.mapLayers().values()]
    report['bookmarks']=[b.name() for b in project.bookmarkManager().bookmarks()]
    report['project_crs']=project.crs().authid()
    report['layer_checks_passed']=all(r['valid'] and r['crs']=='EPSG:2154' and r['count']==expected.get(r['name']) for r in report['layers']) and len(report['layers'])==len(expected)
    report['class_colors']={}
    for layer in project.mapLayers().values():
        if layer.renderer() and layer.renderer().type()=='categorizedSymbol':
            report['class_colors']={str(c.value()):c.symbol().color().name() for c in layer.renderer().categories()}
    expected_colors=dict(zip(map(str,range(7)),['#ffffcc','#c7e9b4','#7fcdbb','#41b6c4','#1d91c0','#225ea8','#0c2c84']))
    report['class_colors_passed']=report['class_colors']==expected_colors
    report['human_visual_review']='REQUIRED: inspect apercu_qgis_natif.png and interactive project'
    (HERE/'qa/native_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    assert report['layer_checks_passed'] and report['class_colors_passed']
    print('counts and colors passed',flush=True)
    assert set(report['bookmarks'])=={'Commune entière','Centre d’Aix'} and report['project_crs']=='EPSG:2154'
    print('bookmarks and CRS passed',flush=True)
    tree=project.layerTreeRoot()
    settings=QgsMapSettings()
    settings.setLayers([layer for layer in tree.layerOrder() if tree.findLayer(layer.id()).isVisible()])
    print('visible layers configured',flush=True)
    settings.setDestinationCrs(project.crs())
    bounds=json.loads((HERE/'layer_inventory.json').read_text(encoding='utf-8'))['commune']['bounds']
    extent=QgsRectangle(*bounds);extent.scale(1.06)
    settings.setExtent(extent)
    settings.setOutputSize(QSize(1600,1600));settings.setBackgroundColor(QColor('#f7f6f1'))
    job=QgsMapRendererSequentialJob(settings);job.start();job.waitForFinished()
    assert job.renderedImage().save(str(HERE/'apercu_qgis_natif.png'))
    from datetime import datetime,timezone
    report['completed_utc']=datetime.now(timezone.utc).isoformat()
    report['native_render_saved']='apercu_qgis_natif.png'
    report['render_errors']=[e.message for e in job.errors()]
    assert not report['render_errors'],report['render_errors']
    (HERE/'qa/native_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Native checks passed. Inspect apercu_qgis_natif.png and open the project interactively.',flush=True)
    del job,settings,tree
    project.clear()
    del project,layer
    if owns_app:app.exitQgis()

if __name__=='__main__':
    try:main()
    except BaseException:
        import traceback
        traceback.print_exc()
        os._exit(1)
