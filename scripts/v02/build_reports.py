"""Write the reproducible handoff, field audit and evidence register from actual results."""
from pathlib import Path
from datetime import datetime,timezone
import csv,json,sqlite3
import fiona
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'qgis/v02'

def write(name,text):(OUT/name).write_text(text,encoding='utf-8')
def csvwrite(name,rows):
    # Preserve future observations and evidence-filled coefficients on rebuild.
    if name in ['FIELD_CHECKS.csv','economic_parameters.csv'] and (OUT/name).exists():return
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main():
    s=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
    primary=s['metrics']['Verre'][0];alternate=s['metrics']['Verre'][1];strict=s['diagnostic_glass_snap25'][0]
    collection=[]
    report_url='https://plui.ampmetropole.fr/assets/documents/PLUi_CT2_5_2B_RPQS_DECHETS_2024.pdf'
    for stream,value in [('OM',42020),('CS PaP',3647),('PAV Biflux - Emballages',1143),('PAV Papiers',0),('PAV Verre',3014),('Bio dechets',0)]:
        collection.append(dict(commune='Aix-en-Provence',code_insee='13001',year=2024,measure='reported collected tonnage',stream=stream,value=value,unit='tonnes',source=report_url,pdf_page=56,annex=6,verification='Aix row visually inspected',limitations='Annual commune total, not PAV-level / household behaviour; zero is reported 2024 value, not proof of no 2026 service'))
    csvwrite('observed_tonnages_aix_2024.csv',collection)
    evidence=[dict(id='B01',citation='Berglund, Soderholm & Hage (2022)',title='Recycling, Norms, and Convenience: A Bivariate Probit Analysis of Household Data From a Swedish City',doi='10.3389/frsc.2022.875811',url='https://www.frontiersin.org/journals/sustainable-cities/articles/10.3389/frsc.2022.875811/full',material='plastic, metal, paper, glass',country='Sweden',design='Household survey; bivariate probit; observational',sample='398 complete households; 520 responses',exposure='Reported distance; property-close collection',outcome='Self-reported sorting effort dichotomised',finding='Property-close collection positively associated with plastic/metal sorting; distance not statistically significant in the reported models',transfer_to_aix='No directly transferable causal distance coefficient',review='Full text methods and results inspected; archived HTML'),
        dict(id='B02',citation='Li et al. (2020)',title='Distance is a barrier to recycling - or is it? Surprises from a clean test',doi='10.1016/j.wasman.2020.04.022',url='https://cris.brighton.ac.uk/ws/portalfiles/portal/15237219/WM_2020_Li_Distance_is_a_barrier_to_recycling.pdf',material='food waste',country='China, Nanjing',design='Measured distances and smart-card deposits; one community; observational distance comparison',sample='1200 households in 34 buildings; distances 80-360m',exposure='Building-to-station distance and floor',outcome='Participation and deposit frequency',finding='Small distance association for overall participation/deposit days; no distance association with frequency among participants',transfer_to_aix='Different material, incentives, setting and distance range; no causal glass-tonnage coefficient',review='Institutional accepted manuscript methods and abstract inspected; archived PDF')]
    csvwrite('literature_evidence.csv',evidence)
    write('BEHAVIOUR_AND_COSTS.md',f'''# Behaviour, tonnage and costs: evidence before modelling

This is a targeted starting review, **not a systematic literature review**. Searches covered official service reports, publisher articles and author institutional repositories on 11 October 2026. No message was sent to the Metropole or researchers.

## What the studies establish

- [Berglund, Soderholm and Hage (2022)](https://www.frontiersin.org/journals/sustainable-cities/articles/10.3389/frsc.2022.875811/full): 398 complete Swedish household surveys, self-reported sorting, observational bivariate probit. Property-close collection is associated with plastic/metal sorting; distance coefficients are not statistically significant in the reported models. This provides a reason to distinguish service modes and norms, not an Aix causal coefficient.
- [Li et al. (2020)](https://cris.brighton.ac.uk/ws/portalfiles/portal/15237219/WM_2020_Li_Distance_is_a_barrier_to_recycling.pdf): measured distances and smart-card food-waste deposits in a Chinese community of 1,200 households. Participation shows a small distance association; deposit frequency among participants does not. The distance range, incentives and material differ from Aix glass. Its reported 3% explained variation is **not a 3% recycling loss or an elasticity**.

Both papers caution against a mechanical universal distance-to-recycling conversion. Their identification and external validity do not support assigning an Aix recycling probability to each colour class. The evidence matrix is [literature_evidence.csv](literature_evidence.csv); originals and hashes are archived in `../../data/raw/v02/manifest.json`.

## Local observations now available

The [official 2024 RPQS report]({report_url}), annex 6, page 56, reports Aix annual collected tonnages. The complete Aix row was visually inspected: OM 42,020 t; selective home collection 3,647 t; packaging/Biflux drop-off 1,143 t; paper-only drop-off 0 t; glass drop-off 3,014 t; food waste 0 t. These are historical service totals, not material generated, recycling rates or avoidable losses. The 2024 zeros cannot describe the 2026 service. Structured extraction: [observed_tonnages_aix_2024.csv](observed_tonnages_aix_2024.csv).

Annex 5, page 54, records selective home collection for Aix alongside PAV collection. The [current official service description](https://dechets.ampmetropole.fr/particuliers/je-trie-je-recycle/je-trie-en-borne-de-tri/) also describes home collection for equipped homes and condominiums. No address-level service-sector geometry or inventory of residential bins was found in the reviewed sources. A PAV-only packaging distance cannot rank total service quality.

## Next empirical design

Needed observation grain: `pav_id × month × material`, with tonnage, contamination, capacity, emptying frequency, downtime and precise service catchment; infrastructure opening/move dates; residential service modes; comparable periods before and after changes. Join by persistent IDs and dates, not by nearby points alone.

If infrastructure changes become available, study changes in access alongside outcomes, using an event-study / difference-in-differences design only after checking pre-trends, anticipation, concurrent policy changes, spillovers and destination substitution. If only household surveys are available, report associations and account for service mode, car use, storage and sorting norms. One commune annual total cannot identify a household distance effect. No fitted behavioural model has been produced here.

## Cost model prepared, not estimated

`economic_parameters.csv` deliberately leaves empirical inputs empty. `scripts/v02/economic_scenario.py` validates required inputs and refuses to output an estimate if any are absent. It is a conditional accounting tool, not a causal estimator.

For evidence-backed scenarios: avoided mis-sorted tonnes = annual generated material × fraction shifted from residual disposal by the intervention. Net annual social benefit = tonnes shifted × net benefit per shifted tonne − incremental annual collection cost − annualised infrastructure cost. The per-tonne net benefit must use consistent treatment counterfactuals and avoid double-counting material value and avoided virgin-production benefits. Recycling can add collection costs. Average public expenditure is not marginal social cost; household time benefits require a separate, supported treatment.

No lost-tonnage figure, euro benefit, new-site recommendation or truck-routing optimisation is claimed. Missing behavioural response, residual composition and incremental costs block those estimates; the code and evidence schema are ready for verified inputs.
''')
    csvwrite('economic_parameters.csv',[dict(parameter=name,value='',unit=unit,source='',status='MISSING: do not estimate') for name,unit in [('annual_material_generated_t','tonnes/year'),('additional_fraction_diverted','fraction 0..1'),('net_benefit_per_diverted_t','EUR/tonne, net of non-collection treatment/material effects'),('incremental_collection_cost_eur_year','EUR/year'),('annualised_infrastructure_cost_eur_year','EUR/year')]])
    diagnostics=json.loads((ROOT/'qgis/qa/spatial_diagnostics.json').read_text(encoding='utf-8'))
    inverse=Transformer.from_crs(2154,4326,always_xy=True)
    points={}
    with fiona.open(ROOT/'qgis/aix_recycling_access.gpkg',layer='echantillon_qa') as src:
        for f in src:points[f['properties']['sample_id']]=f['geometry']['coordinates']
    checks=[]
    questions={
        'C01':'Check that the short connector leads to a publicly walkable street and verify destination presence.',
        'C02':'Confirm private/service-way restrictions and a legal entrance; do not trespass or increase snap threshold.',
        'C03':'Verify whether the five-node component is truly isolated or has a missing legal connection.',
        'C04':'Inspect the reconstructed 4.8km route, crossings and possible destinations beyond the archived 2km margin.',
        'C05':'Check whether a mapped/legal walking route exists near the origin; do not infer absence from blank OSM.',
        'C06':'Inspect disconnection of the 233-node component and possible gates or missing links.',
        'C07':'Inspect boundary crossings and destination coverage outside the source margin.',
        'C08':'Compare legal access to the retained destinations with possible access to excluded pav129531.'}
    for d in diagnostics:
        lon,lat=inverse.transform(*points[d['sample_id']])
        checks.append(dict(case_id=d['sample_id'],origin_id=d['grid_id'],longitude=lon,latitude=lat,status=d['status'],estimated_distance_m=d['network_m'],snap_m=d['snap_m'],weak_component_nodes=d['weak_component_nodes'],glass_destinations_in_component=d['retained_glass_sites_in_weak_component'],question=questions[d['sample_id']],field_status='NOT_VISITED',observed_date='',observer='',legal_access_observed='',destination_present='',barriers_or_gates='',photo_reference='',proposed_change='',evidence_reference=''))
    with fiona.open(ROOT/'qgis/aix_recycling_access.gpkg',layer='sites_verre') as src:
        site=next(f for f in src if f['properties']['id']=='pav129531')
    lon,lat=inverse.transform(*site['geometry']['coordinates'])
    checks.append(dict(case_id='PAV_EXCLUDED',origin_id='pav129531',longitude=lon,latitude=lat,status='excluded_destination',estimated_distance_m=None,snap_m=site['properties']['snap_m'],weak_component_nodes=None,glass_destinations_in_component=None,question='Verify actual location and a legal walking connection; 99.6m straight connector is not an access route.',field_status='NOT_VISITED',observed_date='',observer='',legal_access_observed='',destination_present='',barriers_or_gates='',photo_reference='',proposed_change='',evidence_reference=''))
    csvwrite('FIELD_CHECKS.csv',checks)
    write('FIELD_GUIDE.md','''# Route and collection-point audit

Nine checks are prepared in [FIELD_CHECKS.csv](FIELD_CHECKS.csv): eight original diagnostic cells plus excluded `pav129531`. All remain **NOT_VISITED**. Coordinates are supplied in WGS84; source routes are in Lambert-93.

In the v0.2 QGIS project, activate **Reconstructed audit routes** and the original **Échantillon de contrôle spatial** / **Raccordements des cas de contrôle** layers. Four calculated cases have reconstructed shortest-path polylines; their lengths match archived distances within 0.000001 m. The four cases without calculation correctly have no fabricated route. The excluded site's geometric connector remains separate.

For each check, record date, observer, collection-point presence, entrance, footpath continuity, crossings, gates, public/private access, photographs and evidence references. Check access from public locations. Do not enter private property. Do not move a coordinate to make the map look plausible.

The weak-component diagnoses explain C03 and C06 as disconnected components with no retained glass destination. They do not establish what physically exists. C02 has a nearer private service way excluded by the baseline rules. C04/C07 carry geographic-margin reservations; C08 carries an excluded-site reservation.

Only an evidenced correction can justify a new routing version. Preserve the original observation, record the changed rule or geometry, rerun the calculation separately and compare status, distance, class and population metrics. Neither a visually nearby point nor better coverage justifies an invented connection.

See the preserved [original spatial diagnosis](../CONTROLE_SPATIAL.md) and [diagnostic panels](../controle_spatial.png). Residential origins remain an open check: BAN address positions are not a validated inventory of occupied homes or building entrances. No residents were assigned to individual addresses or building footprints.
''')
    write('METHOD_AND_COMPARISON.md',f'''# v0.2 method and comparison with v0.1

## What changes

The original 100m territory-grid glass results remain the baseline. v0.2 uses inhabited INSEE 200m cell centres as population-weighted origins and BAN address points as **unweighted** inspection origins. It adds packaging and food-waste **PAV-only** routes on the same archived graph. This improves relevance to populated areas, not verified physical route accuracy.

The same 318,941 physical segments, access restrictions, pedestrian direction rules, virtual segment splits, 2km destination margin and 50m maximum connectors are used. The augmented graph reproduces all 18,759 baseline glass cells: maximum difference {s['baseline_reproduction']['max_distance_error_m']:.12g} m; identical NULL patterns, classes and reservations. Results are stored separately. No original raw source or baseline-distance value was changed.

## Population geometry and scope

[INSEE Filosofi 2021 documentation](https://www.insee.fr/fr/statistiques/fichier/8735106/documentation_donnees-carroyees_filosofi2021.pdf) describes fiscal-household coverage, geographic precision, student bias, imputation flags and CRS. Collective residences and homeless people are outside this population scope; dependent students may be located with their parents. It is not a census denominator.

The Inspire ID encodes a 200m square in EPSG:3035. Corners and centres are reconstructed in that source CRS, then transformed with PROJ to EPSG:2154. They must not be interpreted as Lambert-93 coordinates. The archived commune is used for intersection/coverage. Four-corner polygons approximate the reprojected square boundary; no demographic split among 100m cells is made. Original `ind`, `men`, `i_est_200`, `i_est_1km`, `idcar_nat` and `lcog_geo` are retained in the source subset. Flags refer to source-cell imputation; they do not mean that every variable, notably total `ind`, is imputed.

There are {s['population_cells_intersecting']:,} source cells intersecting Aix. {s['boundary_cells']} cross its boundary; their complete counts total {s['fiscal_individuals_boundary_cells_unallocated']:,.0f} fiscal individuals, whose within-Aix allocation is unknown. No uniform-area allocation is applied. The area fraction is a geometric diagnostic only and never a population multiplier.

Primary statistics use only cells **fully inside Aix**, denominator {primary['denominator_fiscal_individuals']:,.0f}. An explicitly approximate sensitivity selects cells whose centre lies inside Aix, denominator {alternate['denominator_fiscal_individuals']:,.0f}. Neither is an exact count of all Aix residents. Source-cell centres are not residential entrances; a centre can lie away from the occupied part of its square.

## Metrics and missing data

For each threshold t, share = sum of original `ind` weights with a calculated distance < t / sum of all selected weights. Uncalculable weights remain in the denominator and are separately displayed. The upper threshold bound assigns every unresolved weight below t solely to show missing-data uncertainty; it is not an estimate. The lower and upper shares refer to modelled cell-centre accessibility, not every individual's actual route.

Means, medians and p90 are conditional on calculable weights and explicitly labelled. The weighted quantile is the first distance whose cumulative weight reaches the requested fraction. Distance colours use full unrounded metres and the original seven intervals; unavailable values stay NULL/grey. Counts weight statistics, not the colour intensity of the map. Blank areas have no selected populated source cell; they are not a missing route or proof of zero physical occupancy.

## Sensitivity and attribution

The 25m diagnostic applies a **stricter** limit to both origins and destinations; it is a separate layer and does not replace the 50m result. Primary glass unresolved share: {primary['unknown_share']*100:.2f}%; 25m diagnostic: {strict['unknown_share']*100:.2f}%. This demonstrates sensitivity to geometric connection assumptions, not which threshold is correct.

[comparison_origins.csv](comparison_origins.csv) compares each new centroid with the nearest archived 100m centre and records their separation. Differences combine changed origins and their connections, so are not a validation of improved accuracy. Border centres can be more than 100m from a retained baseline centre; no nearest-cell distance is substituted into the new model.

Packaging and food-waste inventories cover only the compiled PAV layer. Home collection, private bins, opening hours, capacity, downtime, slope and PMR access are not modelled. No recycling-minus-residual friction is calculated from the incomplete OM layer. Population is 2021; infrastructure is a 2026 snapshot; this is a temporally mismatched accessibility scenario, not an observed 2021 or 2026 household outcome.
''')
    table='| PAV stream | <250m known share | <500m known share | <750m known share | Unresolved | Median among calculable |\n|---|---:|---:|---:|---:|---:|\n'
    for stream,values in s['metrics'].items():
        m=values[0]
        table+=f"| {stream} | {m['threshold_shares']['250']['known_under_share']*100:.1f}% | {m['threshold_shares']['500']['known_under_share']*100:.1f}% | {m['threshold_shares']['750']['known_under_share']*100:.1f}% | {m['unknown_share']*100:.1f}% | {m['median_m_among_calculable']:.0f}m |\n"
    write('PROGRESS_REPORT.md',f'''# Aix recycling project: implementation delivered

Updated {datetime.now(timezone.utc).date().isoformat()}. **Ready for local exploratory use with caveats.** This is not a validated household-service, causal or social-cost assessment.

## Implemented

1. Baseline QGIS presentation: clearer initial extent, no source text overlaid on the map, native legended export and print layout; pre-change project archived. Original data and distances preserved.
2. Route audit: nine field checks, coordinates and observation fields; four reconstructed calculated routes; excluded destination retained. No arbitrary corrections.
3. New population version: {s['population_cells_intersecting']:,} INSEE 200m cells, imputation flags and boundary uncertainty; {s['ban_address_origins']:,} unweighted BAN address origins. Addresses do not establish residential occupancy.
4. Population-weighted descriptive statistics with unresolved weight in denominators; primary interior-cell scope and separate centroid-assignment / connector sensitivities.
5. Packaging and food-waste PAV-only calculations for both the original 100m grid and new origins; coexistence with home collection documented.
6. Behavioural evidence review; verified local annual tonnage table; empty-parameter cost-accounting tool with explicit missing-input refusal. No invented causal or monetary result.

## Descriptive results

Fiscal individuals in source cells fully inside Aix: **{primary['denominator_fiscal_individuals']:,.0f}**, not all municipal residents. The unresolved share stays in each denominator. Thresholds are descriptive, not normative service standards.

{table}

Do not interpret these rows as a ranking of the complete collection service. Glass <500m known share is {primary['threshold_shares']['500']['known_under_share']*100:.2f}%; unresolved share is {primary['unknown_share']*100:.2f}%. Assigning every unresolved weight below 500m would give {primary['threshold_shares']['500']['upper_bound_if_all_unknown_under']*100:.2f}%, an uncertainty bound, not a measured result. The 25m sensitivity increases unresolved glass weight to {strict['unknown_share']*100:.2f}%.

## Still requires external evidence

- Physical checks of paths, entrances and collection points: sheet ready, none visited.
- Validated residential entrances and occupancy: BAN origins available, occupancy/households unassigned.
- Census-consistent weighting, especially students and collective residences; fiscal coverage is explicitly narrower.
- Exact allocation of {s['fiscal_individuals_boundary_cells_unallocated']:,.0f} fiscal individuals across the {s['boundary_cells']} border cells.
- Address-level home collection and complete residual-bin inventory.
- PAV-level/time-series outcomes and infrastructure changes to identify behaviour; annual commune totals are insufficient.
- Waste-composition and incremental-cost evidence for lost tonnes and social costs.
- AMP compiled-layer reuse licence before public distribution. Nothing has been published or sent.

Open [the v0.2 project](aix_recycling_population_v02.qgz), read [the method](METHOD_AND_COMPARISON.md), use [the field guide](FIELD_GUIDE.md), and consult [behaviour/cost evidence](BEHAVIOUR_AND_COSTS.md). Machine-readable checks are in `qa/`.
''')
    write('README_QGIS_V02.md','''# Open and reconstruct the separate v0.2 project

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
.venv\\Scripts\\python.exe -B scripts/v02/acquire.py
.venv\\Scripts\\python.exe -B scripts/v02/build_analysis.py
.venv\\Scripts\\python.exe -B scripts/v02/build_reports.py
$env:QT_QPA_PLATFORM = 'windows'
& 'C:\\Program Files\\QGIS 4.2.3\\bin\\python-qgis.bat' -B scripts/v02/build_qgis.py
.venv\\Scripts\\python.exe -B scripts/v02/validate.py
& 'C:\\Program Files\\QGIS 4.2.3\\bin\\python-qgis.bat' -B scripts/v02/check_native.py
.venv\\Scripts\\python.exe -B scripts/v02/economic_scenario.py
```

Acquisition reuses verified snapshots rather than redownloading them. A changed source requires a new archive/version. The builder writes the separate v0.2 outputs; the QGIS builder only changes the parent baseline's presentation after archiving it. It does not recalculate or change baseline data. Field observations and economic coefficient sheets are preserved on report rebuild. On Windows use the Windows Qt renderer: its offscreen font engine produced unreadable text in early exports, which were replaced after inspection. Field, behavioural and cost evidence cannot be created by rebuilding.

The portable ZIP contains the viewing package, documentation, checks and construction scripts. Rebuilding still requires the complete repository and source archives; these are deliberately not duplicated in the ZIP. After inspecting rebuilt exports, record the new visual review before running `scripts/v02/package_delivery.py`; a historical review is not evidence of a future render. No public distribution is authorised by this local bundle.
''')
    print('Reports, field-check sheet and evidence tables generated.',flush=True)

if __name__=='__main__':main()
