# Open and reconstruct the separate v0.2 project

Open **aix_recycling_population_v02.qgz** in QGIS. Keep it beside **aix_recycling_population_v02.gpkg** and **aix_recycling_context.gpkg**. The whole `v02` folder is portable; both GeoPackages are required. All project sources are relative and local; no map tiles or internet are needed to view it.

The initial view shows glass distances from 200m fiscal-population cell centres, local streets, glass points and orange boundary-cell outlines. The colours represent estimated one-way distances, **not population density**. Grey is an unavailable calculation; white gaps are outside selected population cells. Expand the top v0.2 group for the legend. Identify a cell to inspect the original fiscal count, source flag, full distance and calculation status.

Switch off the Glass 200m layer before switching on Packaging or Food waste 200m. Packaging and food waste show PAV-only access. Activate the corresponding collection-point layer in the original **collecte par flux** group; do not leave glass points visible and interpret them as packaging points. Original 100m layers remain separately available. Keep unavailable values grey.

Optional inspection layers: orange boundary cells; INSEE source-flagged cells; population-centre origins; unweighted BAN addresses; reconstructed audit routes; excluded destinations; diagnostic 25m connectors. The two original commune/centre bookmarks remain. All layers and calculations are EPSG:2154 (metres).

Three stored print layouts and their PNGs provide legended overviews for glass, packaging and food waste. They are rendered by QGIS. The original baseline has a separate native print layout and PNG in the parent `qgis/` folder. Long on-canvas decorations were disabled to prevent overlap; all limitations remain in the title, layer names, metadata, layouts and documentation.

Read [PROGRESS_REPORT.md](PROGRESS_REPORT.md) first, then [METHOD_AND_COMPARISON.md](METHOD_AND_COMPARISON.md). Population is INSEE Filosofi 2021, fiscal households rather than census population; PAV/network data is the preserved October 2026 snapshot. Student/collective-residence coverage and centre-versus-entrance uncertainty matter. Boundary weights are not proportionally allocated. Full source rows and acquisition hashes are retained. BAN data is Licence Ouverte; OSM is ODbL; the compiled AMP licence remains unresolved. Local work only.

## Rebuild from the full source repository

Python dependencies reuse `requirements-lock.txt`, plus Fiona from `qgis/requirements.txt`. PROJ now loads in the existing environment; no Windows security setting is modified by these scripts. QGIS native construction uses its bundled Python. From the project root:

```powershell
$env:PYTHONIOENCODING = 'utf-8'
.venv\Scripts\python.exe -B scripts/v02/acquire.py
.venv\Scripts\python.exe -B scripts/v02/build_analysis.py
.venv\Scripts\python.exe -B scripts/v02/build_reports.py
$env:QT_QPA_PLATFORM = 'windows'
& 'C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat' -B scripts/v02/build_qgis.py
.venv\Scripts\python.exe -B scripts/v02/validate.py
& 'C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat' -B scripts/v02/check_native.py
.venv\Scripts\python.exe -B scripts/v02/economic_scenario.py
```

Acquisition reuses verified snapshots rather than redownloading them. A changed source requires a new archive/version. The builder writes the separate v0.2 outputs; the QGIS builder only changes the parent baseline's presentation after archiving it. It does not recalculate or change baseline data. Field observations and economic coefficient sheets are preserved on report rebuild. On Windows use the Windows Qt renderer: its offscreen font engine produced unreadable text in early exports, which were replaced after inspection. Field, behavioural and cost evidence cannot be created by rebuilding.

The portable ZIP contains the viewing package, documentation, checks and construction scripts. Rebuilding still requires the complete repository and source archives; these are deliberately not duplicated in the ZIP. After inspecting rebuilt exports, record the new visual review before running `scripts/v02/package_delivery.py`; a historical review is not evidence of a future render. No public distribution is authorised by this local bundle.
