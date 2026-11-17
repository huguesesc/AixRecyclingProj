import os
os.environ['QT_QPA_PLATFORM']='windows'
from qgis.core import *
a=QgsApplication([],True);a.initQgis()
l=QgsVectorLayer('qgis/v02/aix_recycling_population_v02.gpkg|layername=distances_origines','test','ogr')
for query in ["SELECT * FROM distances_origines WHERE stream='Verre' AND origin_id LIKE 'BAN:%'"]:
    print(l.setSubsetString(query),l.featureCount(),sum(1 for f in l.getFeatures()),flush=True)
del l;a.exitQgis()
