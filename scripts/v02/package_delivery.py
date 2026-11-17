"""Refresh delivery documentation/hashes and bundle the local portable GIS package."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'qgis';OUT=BASE/'v02'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def main():
    for name in ['validation.json','native_validation.json']:
        assert json.loads((OUT/'qa'/name).read_text(encoding='utf-8'))['status']=='PASS'
    readme=BASE/'README_QGIS.md';text=readme.read_text(encoding='utf-8')
    start=text.index('**État au 11 octobre 2026 :**');end=text.index('## Ouvrir',start)
    text=text[:start]+'''**État au 11 octobre 2026 :** projet finalisé, enregistré, rouvert et rendu avec QGIS 4.2.3. Les 21 couches sont valides, leurs effectifs sont contrôlés avec le fournisseur natif et le CRS est EPSG:2154. La capture fournie par l’utilisateur confirme également son ouverture dans QGIS Desktop. Les erreurs initiales de DLL sont historiques ; aucune protection Windows n’a été modifiée par les scripts.

La présentation est améliorée : commune entière au démarrage, longues décorations superposées désactivées, mise en page native avec légende [aperçu](apercu_baseline_legende.png). Les données v0.1 et les classes restent inchangées. La version démographique est un projet **distinct**, expliqué dans [v02/README_QGIS_V02.md](v02/README_QGIS_V02.md).

'''+text[end:]
    if '**Contrôles restant bloqués :**' in text:
        start=text.index('**Contrôles restant bloqués :**');end=text.index('## Sources et limites',start)
        text=text[:start]+'''**Recette actualisée le 11 octobre :** validation complète Fiona/SQLite/GDAL réexécutée avec succès ; 42 fichiers originaux inchangés. Le projet enregistré par PyQGIS est rouvert nativement : 21 couches valides, effectifs et filtres conformes, CRS et deux signets vérifiés. Voir [validation.json](qa/validation.json) et [recette native des deux versions](v02/qa/native_validation.json). Les rapports de blocage du début de journée sont conservés à titre historique.

Une mise en page native « Baseline v0.1 — export » est stockée dans le projet. Son PNG final a été inspecté, ainsi que les trois exports v0.2. Les interactions détaillées des infobulles et des outils de mise en page n’ont pas été exercées manuellement. **La validation terrain reste non exécutée.** Les neuf vérifications préparées sont dans [le guide terrain](v02/FIELD_GUIDE.md).

'''+text[end:]
    text=text.replace('les infobulles sont configurées mais non testées nativement.','les infobulles sont configurées ; leur interaction manuelle reste à vérifier.')
    start=text.index('## Reconstruire')
    text=text[:start]+'''## Reconstruire

La consultation nécessite les deux fichiers GIS conservés ensemble. La reconstruction nécessite le dépôt et ses archives. Depuis la racine, dans PowerShell :

```powershell
$env:PYTHONIOENCODING = 'utf-8'
.venv\\Scripts\\python.exe -B qgis/build_package.py
$env:QT_QPA_PLATFORM = 'windows'
& 'C:\\Program Files\\QGIS 4.2.3\\bin\\python-qgis.bat' -B qgis/finalize_native.py
& 'C:\\Program Files\\QGIS 4.2.3\\bin\\python-qgis.bat' -B scripts/v02/build_qgis.py --baseline-only
.venv\\Scripts\\python.exe -B qgis/validate_package.py
& 'C:\\Program Files\\QGIS 4.2.3\\bin\\python-qgis.bat' -B qgis/native_check.py
```

`write_project.py` produit un brouillon XML. **`finalize_native.py` est nécessaire** pour finaliser la sérialisation QGIS, les filtres et le CRS ; ne pas livrer seulement le brouillon. Le constructeur natif avec `--baseline-only` améliore uniquement la présentation du projet baseline et exporte sa légende. Les scripts originaux de calcul restent inchangés. La reconstruction v0.2 est documentée séparément dans [son README](v02/README_QGIS_V02.md).
'''
    readme.write_text(text,encoding='utf-8')
    names=['aix_recycling_population_v02.qgz','aix_recycling_population_v02.qgs',
        'aix_recycling_population_v02.gpkg','aix_recycling_context.gpkg',
        'README_QGIS_V02.md','PROGRESS_REPORT.md','METHOD_AND_COMPARISON.md','FIELD_GUIDE.md','FIELD_CHECKS.csv',
        'BEHAVIOUR_AND_COSTS.md','literature_evidence.csv','observed_tonnages_aix_2024.csv',
        'economic_parameters.csv','economic_readiness.json','summary.json','accessibility_statistics.csv',
        'comparison_origins.csv','apercu_population_verre.png','apercu_population_emballages.png','apercu_population_biodechets.png',
        'qa/validation.json','qa/native_validation.json','qa/visual_review.json']
    hashes={n:sha(OUT/n) for n in names}
    hashes.update({'../../scripts/v02/'+p.name:sha(p) for p in (ROOT/'scripts/v02').glob('*.py')})
    (OUT/'qa/delivery_hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    package=BASE/'aix_recycling_population_v02_portable.zip'
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n in names+['qa/delivery_hashes.json']:z.write(OUT/n,'v02/'+n)
        for p in (ROOT/'scripts/v02').glob('*.py'):z.write(p,'scripts/v02/'+p.name)
    with zipfile.ZipFile(package) as z:assert z.testzip() is None
    base_names=['aix_recycling_access.qgz','aix_recycling_access.qgs','aix_recycling_access.gpkg','README_QGIS.md','apercu_baseline_legende.png']
    (BASE/'qa/delivery_hashes.json').write_text(json.dumps({n:sha(BASE/n) for n in base_names},indent=2),encoding='utf-8')
    print('Portable local ZIP verified:',package,'bytes:',package.stat().st_size)
if __name__=='__main__':main()
