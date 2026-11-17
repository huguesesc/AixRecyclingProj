# Behavioural data feasibility

Prepared 15 October 2026. Sources and public APIs checked 14 October. Targeted search of the AMP catalogue, official reports, public collection map, BOAMP and empirical literature; not an exhaustive inventory. No municipal contact, publication or new raw-data archive was made. Existing local sources were reused.

## 21 October execution update

The [contact package](MUNICIPAL_DATA_REQUEST_DRAFT.md) now contains a short French email, technical annex, freshly verified routing contacts and a ranked availability register. No request was sent; no local PAV/route outcome panel or verified physical-event ledger was acquired. The VIAL/MINERIS lead is actionable but Aix-specific measured per-lift coverage, retention and export rights remain unconfirmed. Provider capability is not proof of local implementation. Historical door-to-door glass and commercial-service changes make all-channel service histories necessary; the contact package distinguishes direct readings from indexed-only evidence. The [research decision](NEXT_RESEARCH_DECISION.md) defines the eventual area-month outcome and data gate. No additional coefficient is transferred to Aix and no regression is fitted.

## Finding

Public data support a better-documented spatial baseline and aggregate context. **They do not currently identify the causal effect of walking access on household glass recycling.** Collected glass tonnage is not a household participation rate, and a rise at one PAV may merely divert deposits from another.

## Source availability and gaps

| Source and verified access | Usable content / grain | Limitation and required next evidence |
|---|---|---|
| [AMP harmonised PAV inventory](https://data.ampmetropole.fr/explore/dataset/ol-pav-harmonise/information/): metadata and actual Aix records queried | Current containers, IDs, coordinates, flux, volume, selected date/access fields; declared Licence Ouverte 2.0 | No lift weights or complete event history. Clarify field meanings and ID persistence; archive a dated snapshot before use. |
| [AMP 2020–2021 collected tonnage](https://data.ampmetropole.fr/explore/dataset/tonnage-des-dechets-collectes-en-2020-2021/api/): actual Aix rows queried | Commune-year glass, OMR and selective collection; some other territories are aggregated | Aix glass: 2,888 t in 2020 and 3,042 t in 2021. No within-Aix outcomes or link to 2026 access. Updated catalogue dates do not update observation years. |
| [RPQS 2024](https://plui.ampmetropole.fr/assets/documents/PLUi_CT2_5_2B_RPQS_DECHETS_2024.pdf): existing local PDF and extracted text inspected | Municipal annual tonnage, collection modes/operators, metropolitan cost matrix; Aix glass reported as 3,014 t | Annual context, not PAV/route behaviour. Reconcile scope before comparing years. Matrix averages are not avoidable marginal costs. |
| [PMPDMA December 2025 assessment](https://deliberations.ampmetropole.fr/documents/metropole/deliberations/2025/12/15/ANNEXE/151533_151535_13_Annexe_CM_Bilan%20PMPDMA_decembre%202025.pdf): report text inspected | Reports 48 waste characterisations in 2024 across metropolitan sectors, with seasonal sampling; methodology around PDF p.60 | Not 48 Aix samples. Request sampling units, route/stratum results, weights and uncertainty; no local residual-glass share inferred here. |
| [Official collection-day map](https://dechets.ampmetropole.fr/je-consulte-mes-jours-de-collecte/): app configuration and public address service queried | Address-level mode/day fields exist in the service | The tested layer returned zero Aix records. Need Aix-specific sector polygons, modes, exceptions and dates; map availability is not complete service coverage. |
| [BOAMP Pays d'Aix glass procurement, 2021](https://www.boamp.fr/telechargements/PDF/2021/BOAMP-J-AO_2021_127009/21-60777.pdf) and [2025 collection award](https://www.boamp.fr/telechargements/FILES/PDF/2025/05/25-58807.pdf): notices inspected | Public procurement scope, lots and contract context | Estimated/awarded totals are not executed Aix route costs. Need applicable geography, BPU/DPGF, amendments, activity and invoices; do not divide a multi-year lot total by Aix tonnage. |
| [SINOE collection tonnage](https://data.sinoe-dechets.ademe.fr/datasets/indicateurs-collecte-tonnage-des-flux): metadata inspected | Published annual collection indicators; candidate longer aggregate series | Aix-specific extract, stable perimeter and definitions not verified. Not a demonstrated PAV panel. |
| [ADEME cost reference, 2022 data](https://librairie.ademe.fr/societe-et-politiques-publiques/7932-9578-referentiel-des-couts-du-service-public-de-gestion-des-dechets-en-france-metropolitaine.html): metadata inspected | National cost benchmarking by service characteristics | Report download required email verification; not downloaded. Benchmarks cannot supply local marginal costs. |

Public PAV/route lift-weight panels, reliable commissioning/removal histories and route operating-cost records were **not found in the reviewed sources**. This is a search result, not proof that those datasets do not exist. They are the priority municipal/operator requests.

### New PAV inventory: useful, but not yet an event history

The public API returned 670 Aix records: 258 glass, 253 Biflux, 106 biowaste, 39 OM and 14 textiles. All 258 glass `objectid` values match the original in-Aix glass IDs under `pav` + `objectid`. Full geometry and attribute equality was not tested. This provides a candidate crosswalk, not proof of long-term identifier stability.

Among glass records, there are 254 distinct `num_pav` values: container, site and coordinate are different units. Volume is populated for 252 records; access for only three; land-status information for 53. Missing access fields cannot be interpreted as unrestricted public access.

Date fields are especially dangerous: 103 glass records share `date_heure = 2022-12-31`; 257 share a `created_date` on 22 December 2025. Those concentrations make administrative/default or migration dates plausible. They are not verified installation events. Obtain operational dates and reasons before constructing treatments.

The catalogue declares an open licence for this published dataset. That **does not retrospectively settle the licence of the existing compiled AMP extraction**. Preserve the original caveat; a future separately archived official snapshot and explicit provenance comparison could resolve part of the licensing problem.

Reproducibility: metadata at `https://data.ampmetropole.fr/api/explore/v2.1/catalog/datasets/ol-pav-harmonise`; append `/records`, filter `codeinsee='13001'`, and paginate with `limit=100` and `offset`. Glass checks also filter `type_flux='Verre'`. For tonnage, use dataset ID `tonnage-des-dechets-collectes-en-2020-2021` and filter `insee='13001'`. These are live sources, so a later query may differ.

### Collection-mode gap

The map's publicly queryable [address service](https://services3.arcgis.com/w5nAfFDisXZu6D7M/arcgis/rest/services/POINT_ADRESSE_COLLECTE_V2/FeatureServer/0) contained 106,823 records overall, but queries for `insee='13001'` and `commune LIKE '%Aix%'` returned zero. This establishes a gap in that tested layer only, not the absence of internal Aix records or other public services. Public query access also does not establish a redistribution licence.

The RPQS distinguishes door-to-door and PAV operations. The current spatial model does not integrate all of these services. Consequently, comparing glass, packaging and biowaste nearest-PAV distances cannot rank total household service quality. Competing residual-waste disposal convenience must be measured too.

## Empirical literature: what transfers, and what does not

This is a targeted methodological review, not a meta-analysis. No external response coefficient is imported into Aix.

| Study / reading depth | Design and result relevant here | Implication for Aix |
|---|---|---|
| [Berglund, Söderholm & Hage (2022)](https://www.frontiersin.org/journals/sustainable-cities/articles/10.3389/frsc.2022.875811/full), full article | Swedish household survey; 398 complete observations; self-reported effort and norms. Some property-close collection associations, while drop-off distance coefficients were not statistically significant. | Observational evidence; non-significance does not establish no effect. Measure norms, collection mode and housing rather than treating distance as the sole cause. |
| [Li et al. (2020), Distance is a barrier to recycling](https://cris.brighton.ac.uk/ws/portalfiles/portal/15237219/WM_2020_Li_Distance_is_a_barrier_to_recycling.pdf), accepted manuscript | Smartcard food-waste deposits for 1,200 households in 34 Nanjing buildings, one month, with incentives. Distance associated with participation but not frequency among participants. | Observed use is stronger than stated intent, but distance was not randomly assigned. Food waste, incentives and building context do not yield a French glass elasticity. |
| [Rosenthal & Linder (2021)](https://behavior.rare.org/wp-content/uploads/2024/01/Effects-of-bin-proximity-.pdf), published article | Controlled disposal experiment with 272 Singapore undergraduates; relative bin proximity and prompts affected plastic-cup disposal and contamination. | Convenience relative to the residual bin matters. A short experimental disposal choice cannot quantify long-run municipal glass tonnage. |
| [Best & Kneip (2011)](https://www.sciencedirect.com/science/article/abs/pii/S0049089X10002802), publisher abstract/sections only; full text not accessed | Two-wave Cologne survey around a change from drop-off to curbside collection; natural-experiment framing. | Infrastructure/service changes motivate a before/after comparison, but local selection, simultaneous changes and comparison-group credibility still need examination. No effect size is adopted. |

The literature supports testing an access mechanism, not assuming it. Separate participation, deposit frequency, mass, correct sorting and net diversion. Self-reports, smartcard deposits, PAV weights and residual composition measure different outcomes.

## Identification gates

1. **Outcome:** obtain actual lifted weights with units, calibration and missingness, or stable route-level weights. Never allocate truck weights equally to PAVs. Identify household/commercial mixing and container stock between lifts.
2. **Treatment:** verify installation, closure or relocation dates and motives; reconstruct access at those dates. The 2026 network is not automatically historical infrastructure.
3. **Service:** join dated route/sector boundaries, frequency, capacity, outages and competing collection modes. Define a stable observational unit independent of treatment.
4. **Counterfactual:** establish credible comparison areas, enough independent changes and adequate pre/post observations. Annual city totals alone fail this gate.
5. **Net effect:** account for deposits displaced between neighbouring sites and cross-boundary users. Without residual-glass evidence, a tonnage effect remains a collection outcome, not a demonstrated increase in household recycling rates.

The proposed [municipal request](MUNICIPAL_DATA_REQUEST_DRAFT.md) targets these gaps. The [research decision](NEXT_RESEARCH_DECISION.md) makes the preferred design conditional on meeting them.
