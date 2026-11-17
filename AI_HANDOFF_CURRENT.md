# Aix recycling accessibility — current AI handoff

Updated **21 October 2026** after saving the audit-only v0.3 and running disk-based checks. Historical construction/native QGIS/visual review remains dated **11 October 2026**; no changed map rendering or physical field validation is claimed.

## Read this first

The project has progressed beyond the initial research concept. A faithful baseline QGIS package and a separate population-based v0.2 are delivered and usable locally. **Neither constitutes a field-validated household-service assessment, a causal recycling model or an economic valuation.**

The original [AIX_RECYCLING_FRICTION_PROJECT_HANDOFF.md](AIX_RECYCLING_FRICTION_PROJECT_HANDOFF.md) describes the September research ambition. Keep it as historical context. This document is the operational handoff for the delivered October state. Historical claims that QGIS is absent or blocked do not describe the latest successful tests.

The user wants practical implementation, candid criticism and English communication. Advance independently on ordinary reversible technical work. Preserve uncertainty; do not manufacture missing evidence or promise causal results from an accessibility map.

## Access and opening

Current local workspace:

```text
C:\Users\Hugues Esclapez\Desktop\october research projects\AixRecyclingProj
```

Earlier conversation paths used `september research projects`; use the current October directory. This is a Windows/PowerShell workspace, not a remote hosted application. No Git repository was detected during implementation; check again before relying on Git operations.

Installed and successfully used during the last run:

```text
QGIS 4.2.3
C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat
Project Python: .venv\Scripts\python.exe
```

In QGIS, use **Project → Open**:

| Purpose | File to open | Files that must stay beside it |
|---|---|---|
| Original 100m glass-distance baseline | `qgis/aix_recycling_access.qgz` | `aix_recycling_access.gpkg` |
| New population-centre and multi-stream version | `qgis/v02/aix_recycling_population_v02.qgz` | `aix_recycling_population_v02.gpkg` and `aix_recycling_context.gpkg` |

All GIS sources are local and relative. All analysis layers and projects use **Lambert-93, EPSG:2154, metres**. No tiles, API key or network connection are required to view the delivered maps. The context GeoPackage is a copy of the baseline GeoPackage, included so v0.2 can move independently.

Local portable archive: [qgis/aix_recycling_population_v02_portable.zip](qgis/aix_recycling_population_v02_portable.zip), approximately 49 MB. Extract it before opening its QGZ; retain both GeoPackages. The ZIP is a viewing/documentation bundle with construction scripts. It does **not** contain all raw archives or everything needed for a complete rebuild.

A different AI cannot access this PC from this Markdown alone. It needs local filesystem access to this directory, the portable ZIP for inspection, or the full source folder for reconstruction. Never claim to have opened the files without actually accessing them.

## Current sprint deliverables (21 October)

- [v0.3 diagnostic and reproducible commands](qgis/v03/README_V03.md): separate audit, not a replacement citywide model. [Scenario rows](qgis/v03/scenario_comparison.csv), [origins](qgis/v03/origins.csv), [destinations](qgis/v03/glass_sites.csv), [complete evidence](qgis/v03/audit.json) and [disk validation](qgis/v03/validation.json).
- [Field itinerary](qgis/v03/FIELD_GUIDE.md) and [observation template](qgis/v03/FIELD_OBSERVATIONS.csv): no visits performed.
- [French contact email, technical annex, verified routing and data register](MUNICIPAL_DATA_REQUEST_DRAFT.md): ready for user review/signature, **unsent**. No local granular weights or physical-event ledger obtained.
- [Main research decision](NEXT_RESEARCH_DECISION.md), [spatial validity](SPATIAL_VALIDITY_AUDIT.md), [behavioural feasibility](BEHAVIOURAL_DATA_FEASIBILITY.md) and [conditional economic specification](ECONOMIC_MODEL_PLAN.md).

The saved sample has **104 origins = four fiscal population-cell centres + eight baseline grid centres + 92 BAN candidate addresses**, not 12 occupied household origins. Four scenarios yield 416 rows: 90 calculated/14 unavailable at 50/50 m and 50/25 m; 87/17 at 25/50 m and 25/25 m (origin/destination order). At 50/50, statuses/classes/missingness reproduce v0.2; maximum distance discrepancy is 5.47e-10 m. No population is allocated to addresses. Historical 42 original and 31 v0.2 delivery hashes remain protected. See validation.json for actual checks and numerical results.

Scientific interpretation: Fresnel's centre fails both cutoffs while all eight nearby candidates calculate; Solari's centre lies on an isolated component while six nearby candidates calculate; eight of ten Berlioz candidates remain unavailable (seven no-route, one origin cutoff at 50 m). Addresses do not automatically repair graph/access problems. The 25 m destination cutoff excludes pav136859 (32.70 m connector), but changes no routes in this selected sample. pav129531 remains excluded (99.58 m). Public access is unverified. v0.2 population-weighted statistics remain unchanged and are not upgraded to household-service estimates.

Coordinator integration checks also passed: 14 field pins match saved source coordinates, candidate IDs exist, all 23 observation columns remain blank, 59 local Markdown links resolve, and all 73 historical hashes were rechecked. The evidence is appended to qgis/v03/legacy_validation.json.

Workspace writes and absence of a Git repository were verified this sprint. Ordinary local outputs are writable; previous read-only limitations are historical. No security settings were changed. Native QGIS/physical observations were not rerun merely to deliver CSV/JSON diagnostics.

## Recommended reading order

1. [qgis/v02/PROGRESS_REPORT.md](qgis/v02/PROGRESS_REPORT.md): delivered work, descriptive results and gaps.
2. [qgis/v02/README_QGIS_V02.md](qgis/v02/README_QGIS_V02.md): opening, layers, reconstruction and portability.
3. [qgis/v02/METHOD_AND_COMPARISON.md](qgis/v02/METHOD_AND_COMPARISON.md): exact denominator, changed origins and sensitivities.
4. [qgis/README_QGIS.md](qgis/README_QGIS.md) and [qgis/CONTROLE_SPATIAL.md](qgis/CONTROLE_SPATIAL.md): baseline and original diagnostic cases.
5. [qgis/v02/FIELD_GUIDE.md](qgis/v02/FIELD_GUIDE.md) and [qgis/v02/FIELD_CHECKS.csv](qgis/v02/FIELD_CHECKS.csv).
6. [qgis/v02/BEHAVIOUR_AND_COSTS.md](qgis/v02/BEHAVIOUR_AND_COSTS.md): evidence reviewed and what prevents estimation.
7. Validation evidence: `qgis/qa/validation.json`, `qgis/v02/qa/validation.json`, `qgis/v02/qa/native_validation.json`, `qgis/v02/qa/visual_review.json` and delivery hash manifests.

For the full original method, read `README.md`, `docs/METHODOLOGIE.md`, `docs/DATA_DICTIONARY.md`, `docs/SOURCES.md`, `docs/DATA_GAP_REGISTER.md`, `outputs/RAPPORT_ETAPE_01.md`, `outputs/baseline_summary.json`, `scripts/build_baseline.py` and `scripts/validate.py`. Some older documents are dated snapshots rather than the latest environment status.

## What exists now

### Baseline v0.1

The original raw sources, scripts and prototype are preserved. The QGIS package reproduces the archived results rather than changing their accuracy:

| Checkpoint | Verified count |
|---|---:|
| Glass records inside Aix | 258 |
| Exact distinct glass coordinates inside Aix | 257 |
| Distinct glass sites with 2km margin | 350 |
| Glass destinations retained for routing | 349 |
| Original 100m grid centres | 18,759 |
| Calculated distances | 10,323 |
| Origins over the 50m network connector limit | 7,969 |
| Origins without a route to a retained glass destination | 467 |
| Geographic-margin warning cells | 893 |
| Excluded-destination warning cells | 215 |

`pav129531` is retained for inspection and excluded from routing because its connector is **99.5769m**. No coordinate or access was moved to improve coverage.

The baseline has 11 spatial tables and 21 QGIS layers. It distinguishes the **318,941 physical network segments used for calculation** from **49,142 local background ways**. Background roads are cartographic context, not evidence of pedestrian access.

Original classes: `<100`, `100–250`, `250–500`, `500–750`, `750–1,000`, `1,000–2,000`, `≥2,000` metres. NULL/unavailable is grey, separate from high distances. Classes use full `network_m`/archived `class_code`; rounded `distance_m` would change ten near-threshold classifications. No density heatmap or smoothing is used.

Presentation was improved: commune extent, two bookmarks, native print layout and [legended baseline PNG](qgis/apercu_baseline_legende.png). Long text decorations were disabled to avoid obscuring the map. Pre-change project backups remain in `qgis/qa/`. The baseline is **not population weighted**; about 55% calculable cells does not mean 55% of residents.

### Separate v0.2

New sources are archived with URLs, acquisition dates and SHA-256 hashes in `data/raw/v02/manifest.json`: INSEE Filosofi 2021 200m CSV and documentation; BAN department-13 addresses; official AMP service documentation and 2024 RPQS; two primary recycling-behaviour papers. Existing baseline sources were reused, not redownloaded.

The new analysis contains:

| GeoPackage table | Rows | Meaning |
|---|---:|---|
| `population_200m` | 2,452 | INSEE cells intersecting Aix, original counts and flags |
| `origines_population` | 2,452 | Source-cell centre origins |
| `adresses_ban` | 15,299 | Address origins, unweighted; residential occupancy unknown |
| `distances_origines` | 109,530 | Three streams × 36,510 origins; includes baseline, INSEE and BAN origins |
| `accessibilite_population` | 7,356 | Three population-cell distance layers |
| `verre_seuil25_diagnostic` | 2,452 | Separate stricter glass-connector sensitivity |
| `sites_routage_flux` | 693 | Exact-coordinate destination groups across three streams |
| `trajets_audit` | 4 | Reconstructed paths for calculated diagnostic cases |
| `grille_flux_pav_100m` | 37,518 | Packaging/food-waste extensions on the original grid |

The project has **34 valid layers**, the two original bookmarks and three stored print layouts. Initial visibility shows population-cell glass distances, glass points, local roads, commune outline and orange border-cell outlines. Switch off glass before enabling another stream, and activate its corresponding collection points. Packaging and food waste measure **drop-off/PAV-only access**, not the whole collection service.

INSEE IDs encode EPSG:3035 squares; corners and centres are reconstructed there, then transformed to EPSG:2154. Four transformed corners approximate each polygon. No population is spread among 100m cells or assigned to BAN addresses/buildings.

Population scope is **fiscal households in 2021**, not census population or all Aix residents. Student and collective-residence coverage are important weaknesses. Network and PAV snapshots are from October 2026. Preserve this temporal mismatch in every interpretation.

There are **167 border cells**, whose complete counts total **2,539 fiscal individuals**; within-Aix allocation is unresolved. Area fractions are diagnostic only, never population weights. Primary statistics select cells fully inside Aix, denominator **124,647**. A separately labelled centroid-inside sensitivity has denominator **126,212**.

Original `ind`, `men`, source flags and IDs are retained. The source flag does not mean every variable, including total `ind`, is imputed. The summary key `imputed_population_share` refers to weight in source-flagged cells; consult the method before interpreting it.

### Current descriptive results

Primary interior-cell denominator: 124,647 fiscal individuals. Unknown weight remains in the denominator; medians are conditional on calculable routes.

| Stream | Known modelled <500m share | Unresolved share | Conditional median |
|---|---:|---:|---:|
| Glass | 74.21% | 13.76% | 239.5m |
| Packaging/Biflux PAV | 62.45% | 13.76% | 325.0m |
| Food-waste PAV | 57.83% | 13.76% | 347.6m |

These are **weighted cell-centre model results**, not measured routes for every person or a complete-service ranking. Tightening connectors from 50m to 25m raises primary unresolved glass weight to **31.02%**. That exposes dependence on connection assumptions; it does not establish the correct threshold.

Source tables: `summary.json`, `accessibility_statistics.csv`, `distances_origines.csv` and `comparison_origins.csv`, all under `qgis/v02/`. The comparison pairs new origins with nearby old origins; differences do not prove improved route accuracy.

## Evidence of correctness, and its limits

Executed on 11 October:

- Exhaustive reproduction of all 18,759 baseline cells by the new routing code: identical missingness, statuses, classes and warning flags; maximum distance difference about **9.23e-9m**.
- Independent validation of original source hashes, new acquisition hashes, CRS, SQLite integrity, table counts, source population values, centroids, NULLs, classes, CSV/GeoPackage agreement and weighted statistics.
- All 42 tracked original files unchanged. Context GeoPackage identical to the baseline data package.
- All new geometries valid/nonempty; four reconstructed route lengths match their calculated distances.
- Native QGIS reopening: baseline 21 layers and v0.2 34 layers valid, counts/filters/CRS/bookmarks/layouts checked. A real copied v0.2 folder also reopened successfully.
- Four final legended PNGs visually inspected. ZIP integrity and delivery hashes checked.
- Economic tool rejects missing inputs and invalid coefficients. Current status is `NOT_ESTIMATED`, with tonnage and euro outputs NULL.

The user provided a screenshot confirming baseline Desktop opening. v0.2 was reopened through PyQGIS and its layouts exported, but detailed mouse interactions were not manually exercised. Field visits were not performed. Automated PASS is not physical validation.

## Behaviour and economics: prepared, not estimated

`literature_evidence.csv` records two primary studies: Berglund et al. (2022) and Li et al. (2020). Neither supplies a defensible causal Aix glass-distance coefficient. The review is targeted, not systematic.

`observed_tonnages_aix_2024.csv` extracts the visually checked Aix row from official RPQS annex 6, page 56. Glass PAV collected tonnage is 3,014t for 2024. Annual commune totals are not household outcomes, material generated, avoidable losses or causal responses. A reported 2024 zero does not prove a service is absent in 2026.

`economic_parameters.csv` leaves five empirical inputs empty. `economic_scenario.py` provides conditional annual accounting only: generated material × additional diverted fraction; then net per-tonne benefit minus incremental collection and annualised infrastructure costs. Do not fill the missing response fraction with an assumption presented as a finding, or confuse average expenditure with marginal social cost.

## Running the code

For the current diagnostic, run from the workspace:

```powershell
.venv\Scripts\python.exe -B scripts/audit_v03.py
.venv\Scripts\python.exe -B scripts/validate_v03.py
```

The producer reuses equal saved bytes and refuses changed inputs or differing existing outputs; scientific changes require a distinct version. Consult README_V03.md for validator options. The historical commands below are rebuild instructions, not evidence of new native tests. **The original v0.2 validator rewrites its report; do not execute it unchanged when preserving the archived delivery hashes.** The full legacy analytical validator was executed in memory with only its report write suppressed and its SQLite connection made read-only; the script itself is unchanged. See [current legacy validation](qgis/v03/legacy_validation.json): PASS, including exhaustive 18,759-cell baseline reproduction (maximum error 9.23e-9 m), population statistics and economic guardrails.

Do not rebuild everything simply to establish what already exists.

```powershell
Set-Location -LiteralPath 'C:\Users\Hugues Esclapez\Desktop\october research projects\AixRecyclingProj'
$env:PYTHONIOENCODING = 'utf-8'
.venv\Scripts\python.exe -B scripts/v02/validate.py
$env:QT_QPA_PLATFORM = 'windows'
& 'C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat' -B scripts/v02/check_native.py
```

Construction scripts, in order when a rebuild is justified:

1. `scripts/v02/acquire.py`: verified archive reuse; downloads only missing new sources. Changed sources need new versioned snapshots.
2. `scripts/v02/build_analysis.py`: reroutes and writes the separate v0.2 GeoPackage, metrics and comparisons.
3. `scripts/v02/build_reports.py`: regenerates reports; preserves existing field-observation and economic-parameter sheets.
4. `scripts/v02/build_qgis.py`: run with bundled QGIS Python; updates baseline presentation after backup, builds v0.2 and exports four PNGs. `--baseline-only` limits this to baseline presentation.
5. `scripts/v02/validate.py` and `scripts/v02/check_native.py`: analytical and native checks.
6. `scripts/v02/economic_scenario.py`: refuses estimation until supported inputs exist.
7. Inspect final images and update visual-review evidence, then `scripts/v02/package_delivery.py`: refresh docs, hashes and ZIP. Do not reuse old visual review as proof of a changed rendering.

Baseline reconstruction is separately documented in `qgis/README_QGIS.md`. `qgis/write_project.py` produces a draft XML; **`qgis/finalize_native.py` is required** before delivery to finalise native CRS/filter serialization. Do not mistake draft generation for a working QGIS project.

Dependencies are recorded in `requirements-lock.txt` and `qgis/requirements.txt`. The project venv was used for Fiona/Shapely/PROJ/SciPy/NetworkX processing; bundled QGIS Python was used for native project operations. Recheck availability on another machine rather than assuming the Windows installation path exists.

## Known operational issues

- Earlier DLL failures (`Qt6Widgets.dll`, `qgis_core.dll`, error `0xc0e90002`) were reported before the user changed their Windows security configuration and successfully launched QGIS. **No assistant script changed security protections.** Do not disable protections or treat early failed-attempt reports as current state.
- Windows Qt offscreen rendering produced unreadable layout fonts. The final build uses `QT_QPA_PLATFORM=windows` on Windows.
- Native exports logged PNG update-access warnings, but returned Success; final images were inspected and readable. Preserve that distinction.
- Compound OGR attribute filtering gave an incorrect fast feature count for address-only glass routes while feature iteration was correctly filtered. The delivered layer uses an explicit SQL SELECT, verified to count 15,299. Its source may serialize with `layerid=0` rather than `layername`; preserve SQL/filter semantics.
- Windows relocation-test cleanup initially encountered file locks; explicit SQLite connection closure fixed the check. Two earlier test directories remain under `qgis/v02/qa/relocation_*`. Automatic approval review rejected their deletion as blocked by policy. They are not required by the project and are excluded from the ZIP. Do not bypass that rejection merely to tidy the folder.

## Next execution gate

**User:** complete the signature and review/send the short AMP availability email. Nothing is sent or scheduled by the agents. Ask for an existing small export and dictionary, plus one genuinely dated infrastructure event. In parallel, undertake the prepared public-access field circuit and return dated observations; do not enter private areas.

**Next agent:** ingest any actual sample read-only, verify measured grain, units, identifier stability, route/service geography, missingness and event-date meaning. Only then decide whether a stable-area, all-channel collection-policy study has credible comparisons. Do not fabricate PAV weights from truck totals or infer a pure distance effect from simultaneous service changes. See NEXT_RESEARCH_DECISION.md for gates and fallback.

No more citywide reconstruction is justified yet. Continue to preserve fiscal-2021 coverage limits, synthetic-origin uncertainty and incomplete competing services. Economics remains specification only until net diversion and incremental costs are supported. No tonnes, euros, CO2 effects or optimal PAV counts are estimated.

## Non-negotiable continuation rules

- Preserve raw snapshots, original scripts and prototype. Scientific changes require a distinct version, comparison and justification.
- Keep NULL unknowns separate from long distances and retain them in weighted denominators. Do not interpolate away gaps.
- Do not introduce OSM tile dependence, arbitrary coordinate/access corrections, invented population, tonnages, recycling behaviour or costs.
- Do not infer complete service quality from PAV counts or treat OM points as exhaustive.
- Keep fiscal/census scope, dates, source flags, border uncertainty and field-validation status explicit.
- AMP compiled-layer licence remains unresolved. No data has been published or sent; local ZIP creation is not permission to redistribute publicly.
- Report controls actually executed, with dates. Recheck hashes and native sources after changes. A correct conversion or successful QGIS opening is not an improvement in scientific precision.
