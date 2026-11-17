# v0.3 spatial measurement audit

Created 21 October 2026. This is a **separate tabular diagnostic**, using the archived v0.1/v0.2 network, destinations and origins. It does not replace either QGIS project, change population statistics or establish legal walking access. All field records remain **NOT_VISITED**, with legal access **UNVERIFIED**.

## Files and execution

From the project root, use the existing environment:

```powershell
.venv\Scripts\python.exe -B scripts/audit_v03.py
.venv\Scripts\python.exe -B scripts/validate_v03.py
```

The producer creates five deterministic files in this directory:

| File | Content |
|---|---|
| `audit.json` | Complete results, 104 origins, 350 sites, summaries, provenance and limitations |
| `origins.csv` | 104 origins with cell pairing, source metadata, coordinates, connectors and components |
| `scenario_comparison.csv` | 416 rows: one origin × four origin/destination threshold combinations |
| `glass_sites.csv` | 350 exact-coordinate glass sites, source member IDs and destination connector checks |
| `source_hashes.json` | SHA-256 of the inputs, archived builder and v0.3 producer |

The validator reads those saved files and writes `validation.json`. That report records the current executed checks, timings and artifact hashes; do not substitute an older v0.2 validation report. The validator also invokes the producer again and verifies unchanged bytes **and modification times** for all five outputs.

The producer refuses changed inputs, changed producer code, or differing existing outputs. An identical rerun leaves the files untouched. Substantive changes require a separately named version and documented comparison; there is no overwrite switch. The validator may refresh its own validation report. Neither script writes historical files, field observations or canonical project documents.

First production execution completed in **10.635 seconds**. Detailed validation and rerun timings are recorded in `validation.json`.

## Selection and interpretation

The four INSEE cells are `CRS3035RES200mN2276000E3943600` (P1), `CRS3035RES200mN2278400E3953000` (P2), `CRS3035RES200mN2280800E3951600` (P3), and `CRS3035RES200mN2276800E3944400` (P4). The eight BASE centres come from the historical `qgis/v02/FIELD_CHECKS.csv` C01–C08 records. BAN points are selected with polygon `covers()` against these four 200 m polygons and eight original clipped 100 m polygons, then deduplicated by stable BAN origin ID.

There are **12 centres + 92 BAN records = 104 origins**. BAN counts are C01 55, C03 6, P1 6, P2 7, P3 10 and P4 8; the other six BASE cells contain none. C03's six BAN records refer to its original **100 m cell**, not a surrounding 200 m cell.

Fiscal `cell_fiscal_ind`, household count and source flags are retained only as population-cell metadata. No population is assigned to BAN records. Every `population_allocated_to_origin` is NULL. BAN `entrée` is source positioning metadata, not proof of occupied residential use. Population reference year is 2021; the OSM/PAV snapshots are October 2026. Acquisition timestamps and source URLs are retained separately in JSON provenance.

| Origin cutoff | Destination cutoff | Calculated | No route to retained site | Origin exceeds cutoff |
|---:|---:|---:|---:|---:|
| 50 m | 50 m | 90 | 10 | 4 |
| 25 m | 50 m | 87 | 9 | 8 |
| 50 m | 25 m | 90 | 10 | 4 |
| 25 m | 25 m | 87 | 9 | 8 |

Tightening the origin cutoff adds three missing distances: P1, P2 and C08. C06 changes from no route to an origin-cutoff failure while remaining unknown. Destination tightening causes no change in this selected sample. It excludes `pav136859` (32.6968 m connector) at 25 m; `pav129531` (99.5769 m) is excluded at both cutoffs. This result does not establish destination-threshold insensitivity citywide.

P4 / Augustin Fresnel has a **56.3744 m** centre connector and fails **both** cutoffs. Its eight BAN candidates calculate at both thresholds. P3 / Hector Berlioz remains disconnected despite its 6.3161 m centre connector. These are measurement diagnostics, not grounds to move coordinates, admit private roads or allocate population to more convenient origins.

## Methods, fields and limitations

Production uses a directed physical-edge graph, endpoint-to-destination costs and heap-based reversed Dijkstra traversal. It also tests direct same-segment routes to avoid artificial endpoint detours. The validator independently implements the archived graph-splitting method for all four scenarios and executes the unmodified archived `solve` and `category` function definitions for a 50/50 cross-check. AST extraction is restricted to those two functions; archived top-level directory creation and builder execution are never run.

The physical graph has 301,806 nodes, 637,882 directed edges and 731 weak components. Component IDs use `WCC:` plus the lexicographically smallest physical node ID. They are deterministic for this source hash, but can change after graph edits. Counts exclude inserted origin/destination projection nodes. Membership in a component does not establish access legality or route usability.

Coordinates `x/y` and connector endpoints are EPSG:2154 metres. Longitude/latitude are EPSG:4326. Connector WKT represents the straight geometric projection, **not a verified approach path**. `destination_id` is a selected optimal site; ties may have several equally short destinations. The validator checks it against the independent optimal-destination set.

CSV files use UTF-8 with BOM and literal **NULL** for unknown or inapplicable values. JSON uses native `null`. Neither zero nor a long distance substitutes for missingness. Status values are `ok`, `origin_connector_over_threshold`, and `no_route_to_retained_destination`. The origin and destination thresholds are explicit on every scenario row. Original v0.2 statuses and values are retained; normalized status comparisons remove only the misleading fixed `50m` wording.

`class_code` retains the original boundaries: 0 <100 m; 1 [100,250); 2 [250,500); 3 [500,750); 4 [750,1000); 5 [1000,2000); 6 ≥2000; 7 unknown. Distances are not rounded before classification. `distance_delta_m` is available only when both distances exist. `v02_boundary_uncertain` and `v02_omitted_site_uncertain` are explicitly archived flags, not newly calculated scenario warnings. `archived_v02_included_50m` is separate from `included_50m` and `included_25m` in the site table.

The checks verify 42 protected original-file hashes and 31 v0.2 delivery hashes before and after execution. Mathematical reproduction does not validate occupied entrances, gates, crossings, container presence, PAV capacity, collection modes or behaviour. This purposive sample cannot estimate a citywide error rate. No citywide rebuild, native QGIS reopen, field visit, behavioural estimation or economic valuation is performed by this audit.

Use the separate field guide and observation register for evidence collection. Their blank observations must not be interpreted as negative observations or completed visits.

## Coordinator's legacy cross-check

On 21 October, the coordinator also executed the full historical `scripts/v02/validate.py` in memory, suppressing only its archived-report write and opening SQLite read-only. The source script and old report were preserved. [legacy_validation.json](legacy_validation.json) records PASS, including exhaustive 18,759-cell baseline reproduction (9.23e-9 m maximum error), source population/weighted statistics, geometry, relative project sources and economic-input guards. This supplementary cross-check is distinct from the independently reproducible `validate_v03.py` command above; it does not claim a new native QGIS rendering or field visit.
