# Behaviour, tonnage and costs: evidence before modelling

This is a targeted starting review, **not a systematic literature review**. Searches covered official service reports, publisher articles and author institutional repositories on 11 October 2026. No message was sent to the Metropole or researchers.

## What the studies establish

- [Berglund, Soderholm and Hage (2022)](https://www.frontiersin.org/journals/sustainable-cities/articles/10.3389/frsc.2022.875811/full): 398 complete Swedish household surveys, self-reported sorting, observational bivariate probit. Property-close collection is associated with plastic/metal sorting; distance coefficients are not statistically significant in the reported models. This provides a reason to distinguish service modes and norms, not an Aix causal coefficient.
- [Li et al. (2020)](https://cris.brighton.ac.uk/ws/portalfiles/portal/15237219/WM_2020_Li_Distance_is_a_barrier_to_recycling.pdf): measured distances and smart-card food-waste deposits in a Chinese community of 1,200 households. Participation shows a small distance association; deposit frequency among participants does not. The distance range, incentives and material differ from Aix glass. Its reported 3% explained variation is **not a 3% recycling loss or an elasticity**.

Both papers caution against a mechanical universal distance-to-recycling conversion. Their identification and external validity do not support assigning an Aix recycling probability to each colour class. The evidence matrix is [literature_evidence.csv](literature_evidence.csv); originals and hashes are archived in `../../data/raw/v02/manifest.json`.

## Local observations now available

The [official 2024 RPQS report](https://plui.ampmetropole.fr/assets/documents/PLUi_CT2_5_2B_RPQS_DECHETS_2024.pdf), annex 6, page 56, reports Aix annual collected tonnages. The complete Aix row was visually inspected: OM 42,020 t; selective home collection 3,647 t; packaging/Biflux drop-off 1,143 t; paper-only drop-off 0 t; glass drop-off 3,014 t; food waste 0 t. These are historical service totals, not material generated, recycling rates or avoidable losses. The 2024 zeros cannot describe the 2026 service. Structured extraction: [observed_tonnages_aix_2024.csv](observed_tonnages_aix_2024.csv).

Annex 5, page 54, records selective home collection for Aix alongside PAV collection. The [current official service description](https://dechets.ampmetropole.fr/particuliers/je-trie-je-recycle/je-trie-en-borne-de-tri/) also describes home collection for equipped homes and condominiums. No address-level service-sector geometry or inventory of residential bins was found in the reviewed sources. A PAV-only packaging distance cannot rank total service quality.

## Next empirical design

Needed observation grain: `pav_id × month × material`, with tonnage, contamination, capacity, emptying frequency, downtime and precise service catchment; infrastructure opening/move dates; residential service modes; comparable periods before and after changes. Join by persistent IDs and dates, not by nearby points alone.

If infrastructure changes become available, study changes in access alongside outcomes, using an event-study / difference-in-differences design only after checking pre-trends, anticipation, concurrent policy changes, spillovers and destination substitution. If only household surveys are available, report associations and account for service mode, car use, storage and sorting norms. One commune annual total cannot identify a household distance effect. No fitted behavioural model has been produced here.

## Cost model prepared, not estimated

`economic_parameters.csv` deliberately leaves empirical inputs empty. `scripts/v02/economic_scenario.py` validates required inputs and refuses to output an estimate if any are absent. It is a conditional accounting tool, not a causal estimator.

For evidence-backed scenarios: avoided mis-sorted tonnes = annual generated material × fraction shifted from residual disposal by the intervention. Net annual social benefit = tonnes shifted × net benefit per shifted tonne − incremental annual collection cost − annualised infrastructure cost. The per-tonne net benefit must use consistent treatment counterfactuals and avoid double-counting material value and avoided virgin-production benefits. Recycling can add collection costs. Average public expenditure is not marginal social cost; household time benefits require a separate, supported treatment.

No lost-tonnage figure, euro benefit, new-site recommendation or truck-routing optimisation is claimed. Missing behavioural response, residual composition and incremental costs block those estimates; the code and evidence schema are ready for verified inputs.
