# v0.2 method and comparison with v0.1

## What changes

The original 100m territory-grid glass results remain the baseline. v0.2 uses inhabited INSEE 200m cell centres as population-weighted origins and BAN address points as **unweighted** inspection origins. It adds packaging and food-waste **PAV-only** routes on the same archived graph. This improves relevance to populated areas, not verified physical route accuracy.

The same 318,941 physical segments, access restrictions, pedestrian direction rules, virtual segment splits, 2km destination margin and 50m maximum connectors are used. The augmented graph reproduces all 18,759 baseline glass cells: maximum difference 9.23142806641e-09 m; identical NULL patterns, classes and reservations. Results are stored separately. No original raw source or baseline-distance value was changed.

## Population geometry and scope

[INSEE Filosofi 2021 documentation](https://www.insee.fr/fr/statistiques/fichier/8735106/documentation_donnees-carroyees_filosofi2021.pdf) describes fiscal-household coverage, geographic precision, student bias, imputation flags and CRS. Collective residences and homeless people are outside this population scope; dependent students may be located with their parents. It is not a census denominator.

The Inspire ID encodes a 200m square in EPSG:3035. Corners and centres are reconstructed in that source CRS, then transformed with PROJ to EPSG:2154. They must not be interpreted as Lambert-93 coordinates. The archived commune is used for intersection/coverage. Four-corner polygons approximate the reprojected square boundary; no demographic split among 100m cells is made. Original `ind`, `men`, `i_est_200`, `i_est_1km`, `idcar_nat` and `lcog_geo` are retained in the source subset. Flags refer to source-cell imputation; they do not mean that every variable, notably total `ind`, is imputed.

There are 2,452 source cells intersecting Aix. 167 cross its boundary; their complete counts total 2,539 fiscal individuals, whose within-Aix allocation is unknown. No uniform-area allocation is applied. The area fraction is a geometric diagnostic only and never a population multiplier.

Primary statistics use only cells **fully inside Aix**, denominator 124,647. An explicitly approximate sensitivity selects cells whose centre lies inside Aix, denominator 126,212. Neither is an exact count of all Aix residents. Source-cell centres are not residential entrances; a centre can lie away from the occupied part of its square.

## Metrics and missing data

For each threshold t, share = sum of original `ind` weights with a calculated distance < t / sum of all selected weights. Uncalculable weights remain in the denominator and are separately displayed. The upper threshold bound assigns every unresolved weight below t solely to show missing-data uncertainty; it is not an estimate. The lower and upper shares refer to modelled cell-centre accessibility, not every individual's actual route.

Means, medians and p90 are conditional on calculable weights and explicitly labelled. The weighted quantile is the first distance whose cumulative weight reaches the requested fraction. Distance colours use full unrounded metres and the original seven intervals; unavailable values stay NULL/grey. Counts weight statistics, not the colour intensity of the map. Blank areas have no selected populated source cell; they are not a missing route or proof of zero physical occupancy.

## Sensitivity and attribution

The 25m diagnostic applies a **stricter** limit to both origins and destinations; it is a separate layer and does not replace the 50m result. Primary glass unresolved share: 13.76%; 25m diagnostic: 31.02%. This demonstrates sensitivity to geometric connection assumptions, not which threshold is correct.

[comparison_origins.csv](comparison_origins.csv) compares each new centroid with the nearest archived 100m centre and records their separation. Differences combine changed origins and their connections, so are not a validation of improved accuracy. Border centres can be more than 100m from a retained baseline centre; no nearest-cell distance is substituted into the new model.

Packaging and food-waste inventories cover only the compiled PAV layer. Home collection, private bins, opening hours, capacity, downtime, slope and PMR access are not modelled. No recycling-minus-residual friction is calculated from the incomplete OM layer. Population is 2021; infrastructure is a 2026 snapshot; this is a temporally mismatched accessibility scenario, not an observed 2021 or 2026 household outcome.
