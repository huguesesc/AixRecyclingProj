# Aix recycling project: implementation delivered

Updated 2026-10-11. **Ready for local exploratory use with caveats.** This is not a validated household-service, causal or social-cost assessment.

## Implemented

1. Baseline QGIS presentation: clearer initial extent, no source text overlaid on the map, native legended export and print layout; pre-change project archived. Original data and distances preserved.
2. Route audit: nine field checks, coordinates and observation fields; four reconstructed calculated routes; excluded destination retained. No arbitrary corrections.
3. New population version: 2,452 INSEE 200m cells, imputation flags and boundary uncertainty; 15,299 unweighted BAN address origins. Addresses do not establish residential occupancy.
4. Population-weighted descriptive statistics with unresolved weight in denominators; primary interior-cell scope and separate centroid-assignment / connector sensitivities.
5. Packaging and food-waste PAV-only calculations for both the original 100m grid and new origins; coexistence with home collection documented.
6. Behavioural evidence review; verified local annual tonnage table; empty-parameter cost-accounting tool with explicit missing-input refusal. No invented causal or monetary result.

## Descriptive results

Fiscal individuals in source cells fully inside Aix: **124,647**, not all municipal residents. The unresolved share stays in each denominator. Thresholds are descriptive, not normative service standards.

| PAV stream | <250m known share | <500m known share | <750m known share | Unresolved | Median among calculable |
|---|---:|---:|---:|---:|---:|
| Verre | 45.5% | 74.2% | 80.8% | 13.8% | 240m |
| Biflux | 32.6% | 62.4% | 74.8% | 13.8% | 325m |
| Biodechets | 30.2% | 57.8% | 72.4% | 13.8% | 348m |


Do not interpret these rows as a ranking of the complete collection service. Glass <500m known share is 74.21%; unresolved share is 13.76%. Assigning every unresolved weight below 500m would give 87.98%, an uncertainty bound, not a measured result. The 25m sensitivity increases unresolved glass weight to 31.02%.

## Still requires external evidence

- Physical checks of paths, entrances and collection points: sheet ready, none visited.
- Validated residential entrances and occupancy: BAN origins available, occupancy/households unassigned.
- Census-consistent weighting, especially students and collective residences; fiscal coverage is explicitly narrower.
- Exact allocation of 2,539 fiscal individuals across the 167 border cells.
- Address-level home collection and complete residual-bin inventory.
- PAV-level/time-series outcomes and infrastructure changes to identify behaviour; annual commune totals are insufficient.
- Waste-composition and incremental-cost evidence for lost tonnes and social costs.
- AMP compiled-layer reuse licence before public distribution. Nothing has been published or sent.

Open [the v0.2 project](aix_recycling_population_v02.qgz), read [the method](METHOD_AND_COMPARISON.md), use [the field guide](FIELD_GUIDE.md), and consult [behaviour/cost evidence](BEHAVIOUR_AND_COSTS.md). Machine-readable checks are in `qa/`.
