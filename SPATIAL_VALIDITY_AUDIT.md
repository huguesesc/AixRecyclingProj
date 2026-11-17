# Spatial validity audit

Prepared 15 October 2026; read-only GIS checks and public-source queries executed 14 October. [AI_HANDOFF_CURRENT.md](AI_HANDOFF_CURRENT.md) remains the authoritative delivered-state record. This audit adds findings; it does not change v0.2.

## Saved v0.3 execution ? 21 October 2026

The earlier read-only findings below are now supplemented by a **saved, separately versioned diagnostic**, not a rebuilt population model. See [README and method](qgis/v03/README_V03.md), [416 comparison rows](qgis/v03/scenario_comparison.csv), [disk validation](qgis/v03/validation.json), [field itinerary](qgis/v03/FIELD_GUIDE.md) and [blank observation register](qgis/v03/FIELD_OBSERVATIONS.csv). The producer uses physical-edge endpoint costs; an independent graph-splitting validator checks all saved rows and executes the archived solver at 50/50 m.

There are 104 unique origins: four INSEE population centres, eight baseline centres and 92 candidate BAN addresses. Scenario results (origin/destination metres) reproduce the checkpoints: 50/50 and 50/25 each have 90 calculated, 10 no-route and four origin-cutoff failures; 25/50 and 25/25 each have 87 calculated, nine no-route and eight origin-cutoff failures. Three additional missing distances are P1, P2 and C08. C06 changes missingness reason, not availability. Destination tightening changes no selected route; this is not a citywide conclusion.

At 50/50, all selected statuses, classes and missingness agree with v0.2; maximum distance discrepancy is 5.47e-10 m. All 416 rows independently agree with graph splitting to 5.48e-10 m. Actual producer rerun preserves output bytes and modification times. NULL, French Unicode, source/CRS, connector/component checks and all 42 original plus 31 v0.2 delivery hashes pass. Validation is computational, not field validation.

| Case | Saved evidence | Interpretation / physical check |
|---|---|---|
| P4 / Augustin Fresnel | Centre connector 56.3744 m fails both cutoffs; all eight candidates calculate. | Synthetic-origin artefact is plausible; verify candidate entrances, residential use and legal approaches. Do not move the population automatically. |
| C03 / Philippe Solari | Centre on five-node component with no destination; six nearby candidates calculate. | Inspect private services/footways and gates; geometry alone cannot justify a bridge. |
| P3 / Hector Berlioz | Centre on 11-node component; eight of ten candidates remain unavailable (seven no-route, one origin cutoff at 50 m). | Address substitution does not solve the topology/access issue. Archived private ways, area footway and gates require interpretation and physical evidence. |
| pav129531 | Connector 99.5769 m, excluded at both thresholds. | Confirm PAV presence and actual approach; no arbitrary threshold increase. |
| pav136859 | Connector 32.6968 m, retained at 50 m and excluded at 25 m. | Urban-west Les Estudines/Jas de Bouffan stop; public access unverified. No sample route changes. |

All visits remain NOT_VISITED and legal access UNVERIFIED. The purposive sample supplies neither a citywide error rate nor replacement population weights. The original 13.76%/31.02% unresolved-weight sensitivity and 2021 fiscal coverage limitations remain. Competing glass door-to-door service geography must be obtained before treating PAV distance as complete household-service access. No historical GeoPackage or scientific output has been altered.

## Verdict and evidence boundary

The baseline is reproducible, but residential walking accessibility is not yet validated. A successful route calculation proves connectivity in the selected graph, not a legal, usable journey from an occupied home. Coverage statistics cannot establish recycling behaviour.

Inspected the delivered GeoPackages, QGZ XML, builders, field register and [analytical validation](qgis/v02/qa/validation.json), [native validation](qgis/v02/qa/native_validation.json), [visual review](qgis/v02/qa/visual_review.json) and [spatial diagnostics](qgis/qa/spatial_diagnostics.json). Read-only SQLite integrity checks passed. All 42 protected original-file hashes and 31 v0.2 delivery hashes matched. The v0.2 project contains 34 layers and three layouts.

The 11 October validation reports exhaustive reproduction of 18,759 baseline cells, maximum distance discrepancy 9.23e-9 m, preserved missing values and local relative paths. Native opening/relocation and rendering were checked on that date; they were **not rerun during this audit**. No field visits or occupied-entrance checks have occurred.

Historical baseline checkpoints remain: 258 glass records / 257 coordinates in Aix; 350 glass sites with the 2 km margin; 349 retained for routing. Of 18,759 centres, 10,323 have distances, 7,969 exceed the connector threshold, and 467 have no retained destination route. Original grid coverage is an area-grid statistic, not a population percentage.

## Main unresolved issues, in priority order

| Priority / confidence | Finding and implication | Required check / acceptance evidence |
|---|---|---|
| P0 / high | Population-cell centres are synthetic origins. At the 50 m threshold, 13.76% of the primary fiscal population weight has no distance. | Pair centres with actual candidate residential entrances, without allocating residents uniformly to addresses. Inspect legal connectors and record unresolved occupancy. |
| P0 / high | The 25 m test raises missing weight to 31.02%. All additional missing weight comes from origins exceeding 25 m. | Separate origin and destination threshold effects; inspect near-threshold connectors physically. Do not select the threshold to maximise coverage. |
| P0 / high | BAN address routes look much more complete, but address records are not resident counts or proof of legal entrance access. | Verify residential use, entrance location, occupancy scope, gates and public paths. Compare paired origins within cells before weighting any alternative. |
| P0 / high | PAV data omit other collection modes; OM points are a partial inventory. | Obtain dated service sectors, door-to-door/shared-bin coverage and glass exceptions. No cross-stream service ranking from point counts. |
| P1 / high | Fiscal population is 2021; assets/network are 2026. Border-cell population is not allocated to Aix. | Preserve population vintage and denominators; audit new housing, collective residences and non-fiscal groups against appropriate population definitions. |
| P1 / high | Nearest-segment connections can cross fences, divided roads or inaccessible parcels; graph components can be disconnected by tagging or topology. | Inspect both ends of each sampled route, crossings, foot/access tags, barriers, bridges/tunnels and disconnected components. Never connect geometrically without access evidence. |
| P1 / high | Margin and excluded-site flags do not exhaust uncertainty. | Inspect peripheral alternatives and pav129531; distinguish genuine boundary truncation from an inaccessible destination. |
| P1 / high | The 25 m diagnostic reuses a status label saying 50 m. | Correct semantics in a separately versioned release, with unchanged numeric results demonstrated. |

### Connector decomposition: measured, not conjectured

The primary denominator is 2,285 fully interior 200 m cells with **124,647 fiscal population weight**. At 50 m:

| Status | Cells | Fiscal weight |
|---|---:|---:|
| Calculated | 1,411 | 107,491 |
| Origin connector exceeds 50 m | 819 | 11,545 |
| No route to retained destination | 55 | 5,611 |

Exactly **499 previously calculable centres**, representing **21,506.5 weight**, become unavailable at 25 m: an increase of **17.25 percentage points**. No previously calculable interior centre with an origin connector at or below 25 m loses its route or receives a longer route in the existing 25 m diagnostic. This result isolates the additional missingness to the origin cutoff in this comparison; it does not validate either cutoff.

In `scripts/v02/build_analysis.py`, `solve(..., max_snap=...)` emits the literal status `snap_over_50m` whenever origin snapping fails, including when `max_snap=25`. Among all 2,452 diagnostic cells, 1,448 carry that label and **561 have connector lengths at or below 50 m**. The stored threshold and numeric calculation use 25 m; the status text is misleading. Preserve v0.2 and introduce a threshold-neutral status plus explicit threshold in the next version.

### Residential origins and population coverage

All 15,299 BAN records in the delivered layer have source position type `entrée`; this is source metadata, not field validation. Glass distances exist for 15,207 addresses; 25 fail the connector cutoff and 67 have no route. Their 0.60% missing-record share is **not comparable to a population-weighted percentage**. The builder does not establish residential occupancy or residents per address.

Read-only point-in-polygon checks illustrate the origin issue. IDs below use the prefix `CRS3035RES200m`:

| Cell suffix | Fiscal weight | Centre result | BAN addresses inside / calculated | Calculated address distance range |
|---|---:|---|---:|---:|
| N2276000E3943600 | 635 | 103.70 m at 50 m; unavailable at 25 m; connector 25.18 m | 6 / 6 | 58.82–215.43 m |
| N2278400E3953000 | 624 | 423.18 m at 50 m; unavailable at 25 m; connector 25.67 m | 7 / 7 | 248.37–318.71 m |
| N2280800E3951600 | 650 | No route despite a 6.32 m connector | 10 / 2 | 105.91–222.14 m |

These are diagnostic cases, not a representative sample. Do not divide cell population equally among these addresses. Investigate apartment blocks, non-residential addresses, duplicate entrances and missing residential entrances first.

The 167 intersecting border cells contain another 2,539 weight, currently unallocated; all intersecting cells total 127,186. A centre-inside alternative totals 126,212. None is automatically the true municipal population. Do not area-prorate border residents without a justified residential allocation model. Fiscal coverage also needs explicit treatment of collective accommodation, students, visitors and commercial glass producers; census totals and fiscal counts have different scopes.

### Margin and excluded destination

Within the primary population domain, 15 calculated cells / 171 weight carry the excluded-site warning; eight / 44.5 weight carry the geographic-margin warning. Flags are only computed for calculable results: an unflagged missing cell is not cleared of these risks. The original grid has 215 excluded-site and 893 margin warnings.

`pav129531`, at longitude 5.37570280 / latitude 43.58938688, remains excluded with a 99.5769 m connector. Verify the container, its actual public approach and intervening barriers. Do not move it or admit it by increasing the cutoff.

## Prioritized desktop and field work

Reuse [FIELD_CHECKS.csv](qgis/v02/FIELD_CHECKS.csv) as the historical register and [FIELD_GUIDE.md](qgis/v02/FIELD_GUIDE.md) as the protocol; all nine existing cases remain NOT_VISITED. Record new observations separately with version and evidence references.

1. **Desktop, first:** inspect the three population cases above, retaining centre and entrance geometries simultaneously. Add `N2276800E3944400` (444 weight; 56.37 m connector) as an over-50 m residential candidate. Check graph components and access tags before visiting. Establish whether each address is plausibly residential; mark uncertainty explicitly.
2. **First field circuit:** centre cases C01–C03, the 650-weight no-route case and `N2278400E3953000`. Test public walking connections, container presence and actual barriers. C02's nearby private/service way must not be treated as an available shortcut.
3. **Second circuit:** `N2276000E3943600` and C06 for western origin/component sensitivity; C08 and pav129531 for the excluded northern destination. Check connectors and destinations, not just GPS proximity.
4. **Peripheral follow-up:** C04 and C07 for margin effects. Desktop-screen C05 first: its roughly 563 m connector does not by itself imply underserved residents.
5. **After diagnostic fixes:** draw a reproducible stratified random validation sample across centre/periphery, calculated/missing status, connector bands and residential forms. Set precision and sample size before claiming an error rate. The purposive cases above cannot estimate citywide reliability.

For each visit record date, coordinates, mapped and observed entrance, container ID/flux, access legality, barriers/crossings, route trace or annotated segment, and evidence reference. Avoid private entry and identifiable photographs of residents. Outcomes: confirmed, contradicted or unresolved. A failed visit must not become a guessed correction.

## Version and acceptance rules

Any v0.3 origin, network, destination or weighting change must retain v0.2 inputs and results. Compare paired IDs: status transitions, missing weight, distances and seven distance-class transitions; report effects of each change separately. Keep NULL as unavailable and preserve the original classes. Require documented evidence for access edits and separate population reallocations from routing changes. Keep the local vector background.

A useful first acceptance gate is a completed evidence table for the named diagnostic cases, a source-to-container/site crosswalk, and a reproducible origin-versus-destination sensitivity decomposition. This gate improves auditability; field validity still depends on observations.

### Reproducible read-only query

Open `qgis/v02/aix_recycling_population_v02.gpkg` with SQLite URI `mode=ro`. The following reproduces the primary connector transition table without changing files:

```sql
SELECT a.status AS status50, b.status AS status25,
       (a.snap_m > 25) AS origin_over25,
       COUNT(*) AS cells, SUM(p.ind) AS fiscal_weight
FROM population_200m p
JOIN distances_origines a USING(origin_id)
JOIN verre_seuil25_diagnostic b USING(origin_id)
WHERE p.fully_inside = 1 AND a.stream = 'Verre'
GROUP BY 1, 2, 3;
```

See [data feasibility](BEHAVIOURAL_DATA_FEASIBILITY.md) for the newly located official PAV inventory and collection-mode gap, and [decision](NEXT_RESEARCH_DECISION.md) for the next implementation gate.
