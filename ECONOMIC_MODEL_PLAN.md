# Glass economic model specification

15 October 2026. Specification only: **no behavioural response, tonnes diverted, monetary benefit or economic ranking is estimated**. Read alongside [data feasibility](BEHAVIOURAL_DATA_FEASIBILITY.md) and the existing [v0.2 limits](qgis/v02/BEHAVIOUR_AND_COSTS.md).

## Question and boundary

Evaluate a defined glass-access intervention against continued actual service over the same period. Start with household packaging glass; identify commercial deposits separately and exclude unsuitable glass/ceramics. Define geography, affected users, implementation date, capacity and collection-frequency changes before costing anything.

The target physical outcome is **additional correctly sorted glass diverted from residual waste**, not additional tonnes at a newly installed PAV. A neighbouring PAV's loss is not new recycling. Keep municipal budget effects and social resource effects in separate ledgers.

## Physical accounting

For area and period t, a potential residual-glass baseline is:

`G_residual,t = M_OMR,t × s_glass,t`

Here OMR mass must share the sampling perimeter and period of the estimated glass fraction. Use sampling weights and uncertainty; do not apply a metropolitan composition share to Aix as if locally observed. Separate technically recyclable packaging glass from other glass.

Estimate the intervention's effect on total glass collected across the affected network, accounting for neighbouring-site displacement, imports, commercial deposits, outages and stock changes between lifts. Call it `ΔG_collected`; it is not automatically `ΔG_diverted`. Triangulate with residual-glass changes and documented material flows. If that distinction cannot be resolved, report only the collection outcome.

For verified additional correct glass, `Δcullet = processing_yield × ΔG_diverted`. Virgin-material substitution and environmental credits require a separately supported substitution factor and processing counterfactual. Bounds must respect available eligible residual glass and mass balance.

## Required input register

| Input | Unit / level | Current status and acquisition |
|---|---|---|
| Access change and affected population | metres; validated residential origins and service areas | v0.2 distances available; origin/access validity unresolved. No household response supplied by the map. |
| Additional net diverted glass | tonnes/year or tonnes/area-month | Missing; needs identified behavioural/collection effect plus displacement and composition evidence. |
| Residual glass composition | mass fraction with sampling uncertainty | Metropolitan campaign documented; Aix-relevant microdata/weights included in the unsent request; not obtained or requested externally. |
| Container and civil works | euros per installed asset; life; maintenance | Missing local intervention quotes and asset specifications. |
| Collection operations | stops, vehicle-km, hours, fuel, payload and lift frequency | Missing route activity and cost records; public contract notices give context only. |
| Processing/rejects/material value | euros/tonne, yield, reject destination | Request actual contracts and measured yields; establish ownership of sale revenues. |
| Avoidable residual-service cost | euros per genuinely avoided operation/tonne | Missing. Fixed routes, minimum contractual payments and spare capacity may prevent savings. |
| Household travel | incremental minutes/km per trip, mode, trip frequency | Missing. One-way network distance is not annual household travel. |
| Environmental effects | physical impacts per net flow; valuation separately | Require glass-specific life-cycle scope and consistent system boundary. |
| Fiscal transfers / assumptions | subsidies, EPR support, tax treatment, price year, horizon, discounting | Explicitly document sources and scenario choices; no defaults treated as facts. |

Each future parameter record needs source, date, geography, unit, uncertainty and status: measured locally, transferred, assumed or unavailable. Missing essential inputs must block a numeric estimate rather than become zero.

## Two ledgers

**Municipal budget:** incremental investment, maintenance, collection, transport and processing expenditure, less genuinely avoided OMR expenditure and changes in actual revenues/support. State VAT treatment. Show gross and net costs separately. A subsidy can reduce municipal spending without reducing social resource use.

**Social appraisal:** incremental real investment and operating resources, household time/travel, environmental and nuisance effects, and recoverable material/resource benefits. Exclude pure transfers. Avoid counting sale revenue and the same recovered-material resource benefit twice, or counting carbon already embedded in a life-cycle factor twice.

An eventual discounted specification is:

`NPV = -initial investment + Σt[(avoided real OMR costs + recovered-resource benefits + environmental benefits - additional operations - household burden - nuisance costs)t / (1+r)^t] + discounted residual asset value`

Use either discounted capital expenditure or an equivalent annual capital charge, not both. Specify horizon, discount rate and price year with a justified appraisal framework before evaluation. Glass is inert: do not import generic food-waste methane-avoidance factors. Household costs use actual incremental detours and trip purposes, not twice the mapped distance multiplied by every resident.

## Available cost evidence and limits

The existing [AMP RPQS 2024](https://plui.ampmetropole.fr/assets/documents/PLUi_CT2_5_2B_RPQS_DECHETS_2024.pdf), chapter 5.7, includes a glass cost matrix. This is useful for accounting categories and metropolitan average benchmarks; it does not measure the marginal cost of another Aix PAV or the savings from diverting one tonne of glass. The [2021 Pays d'Aix procurement notice](https://www.boamp.fr/telechargements/PDF/2021/BOAMP-J-AO_2021_127009/21-60777.pdf) likewise gives contract context, not executed unit costs. Seek the applicable price schedule, contractual minima and realised route activity.

## Outputs permitted when inputs arrive

First produce physical mass balance and a cost inventory. Then compare bounded scenarios with explicit correlations between response, capacity and collection frequency. Report budget cost and social cost separately, and cost per **additional** tonne only when its denominator is evidenced. A break-even response can be useful even before a point forecast, but only with supported cost ranges. At present, neither a numerical break-even threshold nor a benefit-cost ratio is justified.

## 21 October integration: collection is not net diversion

The preferred future outcome is correctly collected packaging glass across all channels within stable area-months; gross weights remain gross until quality is measured. A service effect on this outcome is not automatically a pure distance effect or a reduction in residual glass. The saved v0.3 diagnostics do not supply a behavioural coefficient or a population allocation to addresses.

For a fixed appraisal period, a conditional simplified model is `W = b*q + H - F - C_shift - N`, where `q` is identified additional net-diverted eligible glass, `b` the non-overlapping net marginal resource/environmental benefit per tonne, `H` independently measured household time/travel savings, `F` incremental infrastructure resource cost, `C_shift` other operating changes not already in `b`, and `N` nuisance costs. All terms must share period, prices and counterfactual; use the discounted model above for multiple periods. Within a supported linear regime and `b > 0`, break-even requires `q >= (F + C_shift + N - H)/b`. This is an algebraic condition, not a numerical appraisal; none of these local response/cost inputs is supplied by v0.3. Capacity or route changes may make costs nonlinear. Time savings can exist even if net diversion is zero.

Next gate: obtain the sample and dictionary specified in [the contact package](MUNICIPAL_DATA_REQUEST_DRAFT.md), then establish collection scope, net diversion and incremental costs before filling a calculator. No correspondence has been sent and historical economic outputs remain `NOT_ESTIMATED`.
