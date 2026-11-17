# Route and collection-point audit

Nine checks are prepared in [FIELD_CHECKS.csv](FIELD_CHECKS.csv): eight original diagnostic cells plus excluded `pav129531`. All remain **NOT_VISITED**. Coordinates are supplied in WGS84; source routes are in Lambert-93.

In the v0.2 QGIS project, activate **Reconstructed audit routes** and the original **Échantillon de contrôle spatial** / **Raccordements des cas de contrôle** layers. Four calculated cases have reconstructed shortest-path polylines; their lengths match archived distances within 0.000001 m. The four cases without calculation correctly have no fabricated route. The excluded site's geometric connector remains separate.

For each check, record date, observer, collection-point presence, entrance, footpath continuity, crossings, gates, public/private access, photographs and evidence references. Check access from public locations. Do not enter private property. Do not move a coordinate to make the map look plausible.

The weak-component diagnoses explain C03 and C06 as disconnected components with no retained glass destination. They do not establish what physically exists. C02 has a nearer private service way excluded by the baseline rules. C04/C07 carry geographic-margin reservations; C08 carries an excluded-site reservation.

Only an evidenced correction can justify a new routing version. Preserve the original observation, record the changed rule or geometry, rerun the calculation separately and compare status, distance, class and population metrics. Neither a visually nearby point nor better coverage justifies an invented connection.

See the preserved [original spatial diagnosis](../CONTROLE_SPATIAL.md) and [diagnostic panels](../controle_spatial.png). Residential origins remain an open check: BAN address positions are not a validated inventory of occupied homes or building entrances. No residents were assigned to individual addresses or building footprints.
